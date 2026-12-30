#!/usr/bin/env python3
"""Isolated Step 43 compiler (successor of accepted Step 40 n=2
kolt_mixed_native2.py): two-region synchronous .kolt subset -> LLVM IR
(native region) + generated C# managed caller, with two measurement
changes for the callback-entry-delay series and no semantic change:
the generated transition stub stamps CLOCK_MONOTONIC (bridge @stamp)
immediately before the reverse callback call into @kolt_cb_attempt,
and the generated managed caller is quiet (direct P/Invoke return, no
Console/gettid/BridgeCallId logging) so repeated measured calls carry
no IO/allocation in the caller. Library name is libcallbacksync.so.

Successor of the accepted n=1 compiler kolt_mixed_native.py, preserved
unchanged in n1-snapshots; this is a separate file. n=1 compiled only
the native kernel and left the managed caller to a handwritten C#
host, which CHECK did not accept (105-mixed-sync-managed-caller-
not-from-kolt). This successor makes the region of every function
explicit in the Kolt source and generates BOTH sides from it:

  import InteropProbe.SyncProbe            # the ONLY supported import;
                                           # required for SyncProbe.Adjust
  @native
  fun NAME(p: Int, ...): Int {             # native region (LLVM IR)
      val x = EXPR
      return EXPR
  }
  @managed
  fun NAME(p: Int, ...): Int {             # managed region (generated IL)
      return nativeFn(p, ...)              # whole-return call to a
  }                                        # @native function only

Native-region EXPR := i32 literals, Int params/locals, + - * ( ) unary -,
calls to other @native Int functions (acyclic), and
SyncProbe.Adjust(EXPR) factors. Each Adjust call site generates a call
to the generated transition stub @kolt_mixed_adjust_transition; the
stub loads the callback pointer registered through the generated
@kolt_mixed_set_adjust_callback entry point and calls it. A call node
is emitted only when a metadata descriptor produced by the inspector
from the actual InteropProbe.dll verifies
InteropProbe.SyncProbe.Adjust(int): int (public static, 0 generic
params, 1 parameter, signature blob 00010808).

Managed-region functions are emitted as C# source (and a csproj) for
assembly MixedGenerated: each @managed function becomes a public
static method MixedGenerated.ManagedCaller.<name> that traces the
managed-caller entry (LINK1) / return (LINK5) around an ordinary
P/Invoke of the native callee (DllImport EntryPoint=<native name>,
CallingConvention=Cdecl, plus UnmanagedCallConv(CallConvCdecl); no
suppress-GC-transition callconv is applied -- and no such argument is
claimed, DllImportAttribute has no SuppressGCTransition named
argument). The handwritten host only loads/invokes the generated
managed entry and registers the adapter callback; it does not
implement the managed caller. A @managed body must be exactly one
whole-return call to a @native function whose arguments are the
managed function's own parameters in order; SyncProbe.Adjust and
locals inside @managed are rejected.

Everything else is rejected exit 1 'unsupported' with no output:
unannotated functions, await/suspend/coroutines, Task types, managed
objects, allocation, exceptions, control flow, string/IO,
lend/lend mutable, and any managed member other than the one
metadata-bound adapter declaration. This proves the sample region
boundary only; no general automatic partitioner or eligibility claim.

Generated native calls to @kolt_mixed_trace(i32 stage, i32 value) mark,
in runtime order, kernel entry (stage 1), the transition-stub
entry/exit around the reverse callback (stages 10/11), the kernel
continuation after the callback returns (stage 2, before the
arithmetic that consumes the returned value), and the kernel
result (stage 3). The generated managed caller marks LINK1/LINK5
around the P/Invoke.

Usage: kolt_mixed_native2.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
         [--managed-out <dir>]
On success writes the IR module (x86_64-pc-linux-gnu, LLVM 14 text
form), the capability report and the generated managed sources,
exit 0. Outputs are written only after the whole program parsed,
checked, bound, and its call graph validated acyclic.
"""
import json
import os
import re
import sys

KEYWORDS = {
    "fun", "val", "var", "return", "suspend", "await", "import", "class",
    "object", "interface", "if", "else", "while", "for", "when", "try",
    "throw", "package", "public", "private", "internal", "open", "final",
    "inline", "external", "operator", "infix", "data", "sealed", "valof",
}
MAX_PARAMS = 8
MAX_LITERAL = 2147483647
EXPECTED_DESCRIPTOR = {
    "assemblyName": "InteropProbe",
    "type": "InteropProbe.SyncProbe",
    "method": "Adjust",
    "isStatic": True,
    "genericParameterCount": 0,
    "parameterCount": 1,
    "signatureBlobHex": "00010808",
}
ONLY_IMPORT = ["InteropProbe", "SyncProbe"]

TOKEN_RE = re.compile(
    r"(?P<ws>\s+)"
    r"|(?P<num>[0-9]+)"
    r"|(?P<ident>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<punct>[(){}.,:=+\-*;<>@])"
    r"|(?P<other>.)"
)


class Reject(Exception):
    pass


def tokenize(text, basename):
    toks = []
    for m in TOKEN_RE.finditer(text):
        kind, val = m.lastgroup, m.group()
        if kind == "ws":
            continue
        if kind == "other":
            raise Reject(
                f"unsupported character {val!r} at offset {m.start()} "
                f"in {basename}")
        toks.append((kind, val, m.start()))
    toks.append(("eof", "", len(text)))
    return toks


def callees_of(node, acc, adapters):
    if node[0] == "call":
        acc.add(node[1])
        for arg in node[2]:
            callees_of(arg, acc, adapters)
        return
    if node[0] == "adjust":
        adapters.append(node)
        callees_of(node[1], acc, adapters)
        return
    for part in node[1:]:
        if isinstance(part, tuple):
            callees_of(part, acc, adapters)
        elif isinstance(part, list):
            for item in part:
                if isinstance(item, tuple):
                    callees_of(item, acc, adapters)


class Parser:
    def __init__(self, toks, basename):
        self.toks = toks
        self.i = 0
        self.basename = basename
        self.has_import = False
        self.saw_adjust = False

    def peek(self):
        return self.toks[self.i]

    def peek2(self):
        return self.toks[min(self.i + 1, len(self.toks) - 1)]

    def next(self):
        tok = self.toks[self.i]
        self.i += 1
        return tok

    def describe(self, tok):
        return tok[1] if tok[1] else "end of file"

    def is_punct(self, ch):
        return self.peek()[1] == ch and self.peek()[0] == "punct"

    def expect_punct(self, ch, what):
        if not self.is_punct(ch):
            raise Reject(
                f"unsupported syntax: expected {ch!r} {what}, "
                f"found {self.describe(self.peek())!r}")
        self.next()

    def expect_ident(self, what):
        tok = self.peek()
        if tok[0] != "ident":
            raise Reject(
                f"unsupported syntax: expected {what}, "
                f"found {self.describe(tok)!r}")
        self.next()
        return tok[1]

    def skip_semicolons(self):
        while self.is_punct(";"):
            self.next()

    def parse_program(self):
        self.skip_semicolons()
        if self.peek()[1] == "import":
            self.next()
            parts = [self.expect_ident("imported name")]
            while self.is_punct("."):
                self.next()
                parts.append(self.expect_ident("imported name segment"))
            if parts != ONLY_IMPORT:
                raise Reject(
                    f"unsupported import {'.'.join(parts)!r}: only the "
                    f"exact import InteropProbe.SyncProbe is supported")
            self.has_import = True
            self.skip_semicolons()
        funcs = []
        while self.peek()[0] != "eof":
            funcs.append(self.parse_fun())
            self.skip_semicolons()
        if not funcs:
            raise Reject("unsupported program: no fun declaration")
        names = [f[0] for f in funcs]
        if len(set(names)) != len(names):
            raise Reject("unsupported program: duplicate function name")
        return funcs

    def parse_fun(self):
        if self.peek()[1] in ("suspend", "await"):
            raise Reject("unsupported construct: 'suspend'/'await' are "
                         "outside the synchronous Step 40 subset")
        annotation = None
        if self.is_punct("@"):
            self.next()
            annotation = self.expect_ident("region annotation after '@'")
            if annotation not in ("managed", "native"):
                raise Reject(
                    f"unsupported annotation @{annotation}: only "
                    f"@managed and @native region annotations are "
                    f"supported")
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: the 'suspend' modifier "
                         "is outside the synchronous subset")
        if self.peek()[1] != "fun":
            raise Reject(
                f"unsupported construct: expected a 'fun' declaration, "
                f"found {self.describe(self.peek())!r}")
        if annotation is None:
            raise Reject("unsupported function: every function must "
                         "declare its region with an @managed or "
                         "@native annotation in this subset")
        self.next()
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: the 'suspend' modifier "
                         "is outside the synchronous subset")
        name = self.expect_ident("function name")
        if name in KEYWORDS:
            raise Reject(f"unsupported function name {name!r}")
        self.expect_punct("(", "starting the parameter list")
        params = []
        if not self.is_punct(")"):
            while True:
                pname = self.expect_ident("parameter name")
                if pname in KEYWORDS:
                    raise Reject(f"unsupported parameter name {pname!r}")
                if any(p == pname for p, _ in params):
                    raise Reject(f"duplicate parameter name {pname!r}")
                self.expect_punct(":", "before a parameter type")
                ptype = self.expect_ident("parameter type")
                if ptype != "Int":
                    raise Reject(
                        f"unsupported parameter type {ptype!r}: only "
                        f"'Int' parameters are supported")
                params.append((pname, ptype))
                if self.is_punct(","):
                    self.next()
                    continue
                break
        self.expect_punct(")", "ending the parameter list")
        self.expect_punct(":", "before the return type")
        rtype = self.expect_ident("return type")
        if self.is_punct("<"):
            raise Reject("unsupported return type with generic arguments")
        if rtype != "Int":
            raise Reject(f"unsupported return type {rtype!r}: only 'Int' "
                         f"results are supported")
        if len(params) > MAX_PARAMS:
            raise Reject("unsupported signature: more than 8 parameters")
        self.expect_punct("{", "starting the function body")
        body = self.parse_body(params)
        self.skip_semicolons()
        return (name, params, rtype, body, annotation)

    def parse_body(self, params):
        env = {p: "Int" for p, _ in params}
        stmts = []
        returned = None
        while True:
            self.skip_semicolons()
            tok = self.peek()
            if tok[0] == "punct" and tok[1] == "}":
                self.next()
                if returned is None:
                    raise Reject("unsupported body: missing 'return'")
                break
            if returned is not None:
                raise Reject("unsupported body: statements after 'return'")
            if tok[1] == "val":
                self.next()
                lname = self.expect_ident("local name")
                if lname in KEYWORDS:
                    raise Reject(f"unsupported local name {lname!r}")
                if lname in env:
                    raise Reject(f"duplicate or shadowing name {lname!r}")
                self.expect_punct("=", "in a local declaration")
                expr = self.parse_expr(env)
                env[lname] = "Int"
                stmts.append((lname, expr))
                continue
            if tok[1] == "return":
                self.next()
                returned = self.parse_expr(env)
                continue
            raise Reject(
                f"unsupported statement starting with "
                f"{self.describe(tok)!r}: only 'val' locals and a final "
                f"'return' are supported")
        return (stmts, returned)

    def at_adjust_call(self):
        return (self.peek()[0] == "ident" and self.peek()[1] == "SyncProbe"
                and self.peek2()[1] == ".")

    def parse_adjust_call(self, env):
        self.next()  # SyncProbe
        self.next()  # .
        member = self.expect_ident("member name after 'SyncProbe.'")
        if member != "Adjust":
            raise Reject(
                f"unsupported member {member!r} of SyncProbe: only the "
                f"exact bound adapter declaration SyncProbe.Adjust(int) "
                f"is supported")
        self.expect_punct("(", "starting the Adjust argument list")
        if self.is_punct(")"):
            raise Reject("unsupported call: SyncProbe.Adjust takes "
                         "exactly one Int argument")
        arg = self.parse_expr(env)
        self.expect_punct(")", "ending the Adjust argument list")
        if self.is_punct("."):
            raise Reject("unsupported construct: member access after "
                         "SyncProbe.Adjust(...) (e.g. await) is outside "
                         "the synchronous subset")
        self.saw_adjust = True
        return ("adjust", arg)

    def parse_expr(self, env):
        node = self.parse_term(env)
        while self.peek()[0] == "punct" and self.peek()[1] in "+-":
            op = self.next()[1]
            rhs = self.parse_term(env)
            node = ("bin", op, node, rhs)
        return node

    def parse_term(self, env):
        node = self.parse_factor(env)
        while self.is_punct("*"):
            self.next()
            rhs = self.parse_factor(env)
            node = ("bin", "*", node, rhs)
        return node

    def parse_factor(self, env):
        tok = self.peek()
        if tok[0] == "punct" and tok[1] == "-":
            self.next()
            return ("neg", self.parse_factor(env))
        if tok[0] == "punct" and tok[1] == "+":
            self.next()
            return self.parse_factor(env)
        if tok[0] == "punct" and tok[1] == "(":
            self.next()
            node = self.parse_expr(env)
            self.expect_punct(")", "closing a parenthesised expression")
            if self.is_punct("."):
                raise Reject("unsupported construct: member access after "
                             "a parenthesised expression is outside the "
                             "synchronous subset")
            return node
        if tok[0] == "num":
            self.next()
            value = int(tok[1])
            if value > MAX_LITERAL:
                raise Reject(f"unsupported integer literal {tok[1]}")
            return ("lit", value)
        if tok[0] == "ident":
            name = tok[1]
            if name in KEYWORDS:
                raise Reject(f"unsupported construct {name!r} in an "
                             f"expression")
            if name == "SyncProbe":
                if not self.at_adjust_call():
                    raise Reject("unsupported expression: qualified call "
                                 "must be SyncProbe.Adjust(...)")
                if not self.has_import:
                    raise Reject("unsupported expression: SyncProbe.Adjust "
                                 "requires the exact import "
                                 "InteropProbe.SyncProbe")
                return self.parse_adjust_call(env)
            self.next()
            if self.is_punct("."):
                raise Reject(
                    f"unsupported construct: member access after "
                    f"{name!r} is outside the synchronous subset")
            if self.is_punct("("):
                self.next()
                args = []
                if not self.is_punct(")"):
                    while True:
                        args.append(self.parse_expr(env))
                        if self.is_punct(","):
                            self.next()
                            continue
                        break
                self.expect_punct(")", "ending the argument list")
                if self.is_punct("."):
                    raise Reject("unsupported construct: member access "
                                 "after a call is outside the subset")
                return ("call", name, args)
            if self.is_punct("<"):
                raise Reject("unsupported construct: generic arguments")
            if name not in env:
                raise Reject(f"unsupported name {name!r}: not a "
                             f"parameter or an earlier local")
            return ("var", name)
        raise Reject(f"unsupported expression starting with "
                     f"{self.describe(tok)!r}")


def validate_calls(funcs):
    table = {name: (params, rtype, ann)
             for name, params, rtype, _b, ann in funcs}
    graph = {}
    for name, params, rtype, (stmts, returned), ann in funcs:
        acc = set()
        adapters = []
        for _lname, expr in stmts:
            callees_of(expr, acc, adapters)
        callees_of(returned, acc, adapters)
        for callee in acc:
            if callee not in table:
                raise Reject(f"unsupported call: {callee!r} is not a "
                             f"function defined in this program")
            _cparams, crtype, cann = table[callee]
            if crtype != "Int":
                raise Reject(f"unsupported call: {callee!r} does not "
                             f"return Int")
            if ann == "native" and cann != "native":
                raise Reject(
                    f"unsupported call: @native function {name!r} calls "
                    f"@managed function {callee!r}; the native region "
                    f"may call only @native functions")
            if ann == "managed" and cann != "native":
                raise Reject(
                    f"unsupported call: @managed function {name!r} calls "
                    f"{callee!r} which is not @native; the managed "
                    f"caller may invoke only the native kernel through "
                    f"P/Invoke in this subset")
        if ann == "managed":
            if adapters:
                raise Reject(
                    f"unsupported call: @managed function {name!r} uses "
                    f"SyncProbe.Adjust; the adapter call belongs to the "
                    f"native kernel in this sample boundary")
            if stmts:
                raise Reject(
                    f"unsupported body: @managed function {name!r} must "
                    f"be a single whole-return call to a @native "
                    f"function with no locals in this subset")
            if not (isinstance(returned, tuple) and returned[0] == "call"):
                raise Reject(
                    f"unsupported body: @managed function {name!r} must "
                    f"return a whole call to a @native function in this "
                    f"subset")
            callee = returned[1]
            cparams, _cr, _cann = table[callee]
            if len(returned[2]) != len(params) or len(cparams) != len(params):
                raise Reject(
                    f"unsupported call: @managed function {name!r} must "
                    f"forward exactly its own parameters to {callee!r}")
            for arg, (pname, _t) in zip(returned[2], params):
                if arg != ("var", pname):
                    raise Reject(
                        f"unsupported argument in @managed function "
                        f"{name!r}: only forwarding its own parameters "
                        f"in order is supported")

        def check(node):
            if node[0] == "call":
                cparams, _rt, _an = table[node[1]]
                if len(node[2]) != len(cparams):
                    raise Reject(
                        f"unsupported call: {node[1]!r} takes "
                        f"{len(cparams)} argument(s), found "
                        f"{len(node[2])}")
                for a in node[2]:
                    check(a)
                return
            if node[0] == "adjust":
                check(node[1])
                return
            for part in node[1:]:
                if isinstance(part, tuple):
                    check(part)
                elif isinstance(part, list):
                    for it in part:
                        if isinstance(it, tuple):
                            check(it)

        for _lname, expr in stmts:
            check(expr)
        check(returned)
        graph[name] = acc
    if not any(ann == "managed" for _n, _p, _r, _b, ann in funcs):
        raise Reject("unsupported program: no @managed caller function")
    if not any(ann == "native" for _n, _p, _r, _b, ann in funcs):
        raise Reject("unsupported program: no @native kernel function")
    state = {}

    def visit(n):
        state[n] = 1
        for g in graph.get(n, ()):
            if state.get(g) == 1:
                raise Reject(f"unsupported call graph: cycle through {g!r}")
            if state.get(g, 0) == 0:
                visit(g)
        state[n] = 2

    for n in graph:
        if state.get(n, 0) == 0:
            visit(n)
    return graph, table


def build_report(funcs, graph):
    report = {}
    for name, _params, _rtype, (stmts, returned), ann in funcs:
        adapters = []
        acc = set()
        for _lname, expr in stmts:
            callees_of(expr, acc, adapters)
        callees_of(returned, acc, adapters)
        if ann == "managed":
            report[name] = {
                "region": "managed-caller",
                "callsNative": sorted(acc),
                "adapterCalls": 0,
                "adapter": None,
                "generatedManaged": f"MixedGenerated.ManagedCaller.{name}",
                "reason": "managed caller generated from this @managed function; invokes the native kernel through ordinary P/Invoke",
            }
        else:
            report[name] = {
                "region": "synchronous-native",
                "callees": sorted(acc),
                "adapterCalls": len(adapters),
                "adapter": "InteropProbe.SyncProbe.Adjust(int):int via generated @kolt_mixed_adjust_transition" if adapters else None,
                "reason": ("native Int arithmetic plus explicit SyncProbe.Adjust adapter call(s)"
                           if adapters else
                           "native Int arithmetic / same-program calls only"),
            }
    return report


def check_metadata(descriptor, saw_adjust):
    if not saw_adjust:
        return
    if descriptor is None:
        raise Reject(
            "unsupported: SyncProbe.Adjust() call requires a verified "
            "CLR metadata descriptor (--metadata) for the exact "
            "declaration InteropProbe.SyncProbe.Adjust(int): int")
    for key, expected in EXPECTED_DESCRIPTOR.items():
        actual = descriptor.get(key)
        if isinstance(expected, str) and isinstance(actual, str):
            ok = actual.lower() == expected.lower()
        else:
            ok = actual == expected
        if not ok:
            raise Reject(
                f"unsupported: metadata descriptor mismatch for {key}: "
                f"expected {expected!r}, found {actual!r}; the call "
                f"binds only to the exact verified declaration")


def emit_ir(funcs, report, basename):
    native_funcs = [f for f in funcs if f[4] == "native"]
    lines = []
    lines.append("; ModuleID = 'kolt-step43.mixedsync'")
    lines.append(f"; generated by isolated kolt_callback_native.py "
                 f"from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b, ann in funcs:
        rep = report[name]
        lines.append(
            f"; kolt.step40.function {name}: region={rep['region']} "
            f"adapterCalls={rep['adapterCalls']} "
            f"detail=\"{rep.get('adapter') or ','.join(rep.get('callsNative') or rep.get('callees') or []) or '-'}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")
    lines.append("; Bridge logging/correlation adapter (handwritten bridge.c):")
    lines.append("; stages 1=kernel-enter 2=kernel-continuation-after-adjust")
    lines.append("; 3=kernel-result 10=transition-enter 11=transition-return")
    lines.append("declare void @kolt_mixed_trace(i32, i32)")
    lines.append("")
    lines.append("; Generated transition stub for this scenario: the ONLY")
    lines.append("; native->managed path in this module. It loads the callback")
    lines.append("; pointer registered by the managed host through the generated")
    lines.append("; setter below and calls it with Cdecl. No handwritten C++")
    lines.append("; kernel or linkage replaces this stub.")
    lines.append("@kolt_mixed_adjust_cb = global i32 (i32)* null, align 8")
    lines.append("")
    lines.append("define void @kolt_mixed_set_adjust_callback(i32 (i32)* %cb) {")
    lines.append("entry:")
    lines.append("  store i32 (i32)* %cb, i32 (i32)** @kolt_mixed_adjust_cb, align 8")
    lines.append("  ret void")
    lines.append("}")
    lines.append("")
    lines.append("; Step 43 measurement: attempt stamp taken by the generated")
    lines.append("; stub immediately before the reverse callback call into a")
    lines.append("; per-thread slot (bridge @kolt_cb_slot assigns slots by")
    lines.append("; OS tid), plus a per-slot transition sequence counter.")
    lines.append("; @stamp is the bridge CLOCK_MONOTONIC nanosecond clock.")
    lines.append("declare i64 @stamp()")
    lines.append("declare i32 @kolt_cb_slot()")
    lines.append("@kolt_cb_attempts = global [64 x i64] zeroinitializer, align 8")
    lines.append("@kolt_cb_seqs = global [64 x i64] zeroinitializer, align 8")
    lines.append("")
    lines.append("define i64 @kolt_cb_get_attempt(i32 %slot) {")
    lines.append("entry:")
    lines.append("  %slot64 = zext i32 %slot to i64")
    lines.append("  %p = getelementptr [64 x i64], [64 x i64]* @kolt_cb_attempts, i64 0, i64 %slot64")
    lines.append("  %v = load i64, i64* %p, align 8")
    lines.append("  ret i64 %v")
    lines.append("}")
    lines.append("")
    lines.append("define i64 @kolt_cb_get_seq(i32 %slot) {")
    lines.append("entry:")
    lines.append("  %slot64 = zext i32 %slot to i64")
    lines.append("  %p = getelementptr [64 x i64], [64 x i64]* @kolt_cb_seqs, i64 0, i64 %slot64")
    lines.append("  %v = load i64, i64* %p, align 8")
    lines.append("  ret i64 %v")
    lines.append("}")
    lines.append("")
    lines.append("define i32 @kolt_mixed_adjust_transition(i32 %arg) {")
    lines.append("entry:")
    lines.append("  call void @kolt_mixed_trace(i32 10, i32 %arg)")
    lines.append("  %cb = load i32 (i32)*, i32 (i32)** @kolt_mixed_adjust_cb, align 8")
    lines.append("  %has.cb = icmp ne i32 (i32)* %cb, null")
    lines.append("  br i1 %has.cb, label %call.cb, label %missing.cb")
    lines.append("missing.cb:")
    lines.append("  ret i32 -2147483648")
    lines.append("call.cb:")
    lines.append("  %slot = call i32 @kolt_cb_slot()")
    lines.append("  %att = call i64 @stamp()")
    lines.append("  %slot64 = zext i32 %slot to i64")
    lines.append("  %ap = getelementptr [64 x i64], [64 x i64]* @kolt_cb_attempts, i64 0, i64 %slot64")
    lines.append("  store i64 %att, i64* %ap, align 8")
    lines.append("  %sp = getelementptr [64 x i64], [64 x i64]* @kolt_cb_seqs, i64 0, i64 %slot64")
    lines.append("  %seq = load i64, i64* %sp, align 8")
    lines.append("  %seq.next = add i64 %seq, 1")
    lines.append("  store i64 %seq.next, i64* %sp, align 8")
    lines.append("  %r = call i32 %cb(i32 %arg)")
    lines.append("  call void @kolt_mixed_trace(i32 11, i32 %r)")
    lines.append("  ret i32 %r")
    lines.append("}")
    lines.append("")

    for name, params, _rtype, (stmts, returned), _ann in native_funcs:
        sig = ", ".join(f"i32 %p{i}" for i in range(len(params)))
        lines.append(f"define i32 @{name}({sig}) {{")
        lines.append("entry:")
        counter = [0]

        def fresh(counter=counter):
            counter[0] += 1
            return f"%v{counter[0]}"

        def gen(node, env, fresh=fresh, lines=lines):
            kind = node[0]
            if kind == "lit":
                return str(node[1])
            if kind == "var":
                return env[node[1]]
            if kind == "neg":
                operand = gen(node[1], env, fresh, lines)
                dest = fresh()
                lines.append(f"  {dest} = sub i32 0, {operand}")
                return dest
            if kind == "bin":
                _, op, lhs, rhs = node
                left = gen(lhs, env, fresh, lines)
                right = gen(rhs, env, fresh, lines)
                dest = fresh()
                mnemonic = {"+": "add", "-": "sub", "*": "mul"}[op]
                lines.append(f"  {dest} = {mnemonic} i32 {left}, {right}")
                return dest
            if kind == "adjust":
                arg = gen(node[1], env, fresh, lines)
                dest = fresh()
                lines.append(f"  {dest} = call i32 @kolt_mixed_adjust_transition(i32 {arg})")
                return dest
            if kind == "call":
                argvals = [gen(a, env, fresh, lines) for a in node[2]]
                dest = fresh()
                args = ", ".join(f"i32 {a}" for a in argvals)
                lines.append(f"  {dest} = call i32 @{node[1]}({args})")
                return dest
            raise Reject(f"internal: unknown node {kind!r}")

        env = {}
        for i, (pname, _t) in enumerate(params):
            env[pname] = f"%p{i}"
        if params:
            lines.append(f"  call void @kolt_mixed_trace(i32 1, i32 %p0)")
        for lname, expr in stmts:
            if expr[0] == "adjust":
                argval = gen(expr[1], env, fresh)
                mid = fresh()
                lines.append(f"  {mid} = call i32 @kolt_mixed_adjust_transition(i32 {argval})")
                lines.append(f"  call void @kolt_mixed_trace(i32 2, i32 {mid})")
                env[lname] = mid
            else:
                env[lname] = gen(expr, env, fresh)
        result = gen(returned, env, fresh)
        if params:
            lines.append(f"  call void @kolt_mixed_trace(i32 3, i32 {result})")
        lines.append(f"  ret i32 {result}")
        lines.append("}")
        lines.append("")
    return "\n".join(lines)


def emit_managed(funcs, table, basename):
    managed_funcs = [f for f in funcs if f[4] == "managed"]
    lines = []
    lines.append("// Generated by isolated kolt_mixed_native2.py from "
                 f"{basename} (@managed functions).")
    lines.append("// Handwritten host code must not replace this file: the")
    lines.append("// managed caller below is generated from the Kolt sample's")
    lines.append("// @managed functions and invokes the native kernel through")
    lines.append("// ordinary P/Invoke (DllImport EntryPoint + CallingConvention")
    lines.append("// and UnmanagedCallConv CallConvCdecl). No suppress-GC-")
    lines.append("// transition callconv is applied, and no such DllImport")
    lines.append("// argument is claimed (DllImportAttribute has none).")
    lines.append("using System;")
    lines.append("using System.Diagnostics;")
    lines.append("using System.Runtime.CompilerServices;")
    lines.append("using System.Runtime.InteropServices;")
    lines.append("using System.Threading;")
    lines.append("")
    lines.append("namespace MixedGenerated")
    lines.append("{")
    lines.append("    public static class ManagedCaller")
    lines.append("    {")
    # One P/Invoke declaration per distinct native callee.
    callees = []
    for _name, _params, _rtype, (_stmts, returned), _ann in managed_funcs:
        callee = returned[1]
        if callee not in callees:
            callees.append(callee)
    for callee in callees:
        cparams, _cr, _cann = table[callee]
        sig = ", ".join(f"int {p}" for p, _t in cparams)
        lines.append(
            f'        [DllImport("libcallbacksync.so", EntryPoint = "{callee}", '
            f'CallingConvention = CallingConvention.Cdecl)]')
        lines.append(
            "        [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]")
        lines.append(f"        private static extern int Native_{callee}({sig});")
        lines.append("")
    lines.append("        // Step 43 quiet generated caller: no Console/gettid/")
    lines.append("        // BridgeCallId logging in measured repeated calls.")
    for name, params, _rtype, (_stmts, returned), _ann in managed_funcs:
        callee = returned[1]
        csig = ", ".join(f"int {p}" for p, _t in params)
        arglist = ", ".join(p for p, _t in params)
        seed_expr = params[0][0] if params else "0"
        lines.append(f"        public static int {name}({csig})")
        lines.append("        {")
        lines.append(f"            return Native_{callee}({arglist});")
        lines.append("        }")
        lines.append("")
    lines.append("    }")
    lines.append("}")
    lines.append("")
    cs = "\n".join(lines)
    csproj = "\n".join([
        '<Project Sdk="Microsoft.NET.Sdk">',
        '  <PropertyGroup>',
        '    <TargetFramework>net10.0</TargetFramework>',
        '    <AssemblyName>MixedGenerated</AssemblyName>',
        '    <RootNamespace>MixedGenerated</RootNamespace>',
        '    <Nullable>disable</Nullable>',
        '    <ImplicitUsings>disable</ImplicitUsings>',
        '    <Deterministic>true</Deterministic>',
        '    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>',
        '  </PropertyGroup>',
        '  <ItemGroup>',
        '    <Compile Include="ManagedCaller.cs" />',
        '  </ItemGroup>',
        '</Project>',
        '',
    ])
    return cs, csproj


def main(argv):
    if len(argv) < 3:
        print("usage: kolt_mixed_native2.py <source.kolt> <out.ll> "
              "[--metadata <descriptor.json>] "
              "[--capability-report <report.json>] "
              "[--managed-out <dir>]", file=sys.stderr)
        return 2
    src, out = argv[1], argv[2]
    metadata = None
    capreport = None
    managed_out = None
    rest = argv[3:]
    i = 0
    while i < len(rest):
        if rest[i] == "--metadata" and i + 1 < len(rest):
            metadata = rest[i + 1]
            i += 2
        elif rest[i] == "--capability-report" and i + 1 < len(rest):
            capreport = rest[i + 1]
            i += 2
        elif rest[i] == "--managed-out" and i + 1 < len(rest):
            managed_out = rest[i + 1]
            i += 2
        else:
            print(f"unsupported argument {rest[i]!r}", file=sys.stderr)
            return 2
    basename = os.path.basename(src)
    try:
        with open(src, encoding="utf-8") as fh:
            text = fh.read()
        toks = tokenize(text, basename)
        parser = Parser(toks, basename)
        funcs = parser.parse_program()
        if parser.saw_adjust and not parser.has_import:
            raise Reject("unsupported: SyncProbe.Adjust requires the "
                         "exact import InteropProbe.SyncProbe")
        graph, table = validate_calls(funcs)
        report = build_report(funcs, graph)
        descriptor = None
        if parser.saw_adjust:
            if metadata is None:
                raise Reject(
                    "unsupported: SyncProbe.Adjust() call requires a "
                    "verified CLR metadata descriptor (--metadata) for "
                    "the exact declaration "
                    "InteropProbe.SyncProbe.Adjust(int): int")
            with open(metadata, encoding="utf-8") as fh:
                descriptor = json.load(fh)
            check_metadata(descriptor, parser.saw_adjust)
        if any(f[4] == "managed" for f in funcs) and managed_out is None:
            raise Reject("unsupported: @managed functions require "
                         "--managed-out <dir> for the generated managed "
                         "caller sources")
        ir = emit_ir(funcs, report, basename)
        managed_cs = managed_csproj = None
        if managed_out is not None:
            managed_cs, managed_csproj = emit_managed(funcs, table, basename)
    except Reject as e:
        print(f"unsupported: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f"unsupported: missing input: {e}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"unsupported: invalid metadata descriptor: {e}",
              file=sys.stderr)
        return 1
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ir)
    if capreport is not None:
        cparent = os.path.dirname(os.path.abspath(capreport))
        os.makedirs(cparent, exist_ok=True)
        with open(capreport, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2, sort_keys=True)
            fh.write("\n")
    if managed_out is not None:
        os.makedirs(managed_out, exist_ok=True)
        with open(os.path.join(managed_out, "ManagedCaller.cs"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(managed_cs)
        with open(os.path.join(managed_out, "MixedGenerated.csproj"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(managed_csproj)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
