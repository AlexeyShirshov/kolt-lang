#!/usr/bin/env python3
"""Isolated Step 40 prototype: synchronous .kolt subset -> LLVM IR (text).

This is a new, separate compiler for the mixed synchronous sample. It
does not modify or replace the accepted Step 26-39 async compilers.
It compiles exactly one new expressive shape and rejects everything
else (exit 1, 'unsupported', no output written):

  import InteropProbe.SyncProbe            # the ONLY supported import;
                                           # required for SyncProbe.Adjust
  fun NAME(p: Int, ...): Int {             # 0..8 Int params, Int result
      val x = EXPR                         # Int local
      return EXPR                          # final Int result
  }
  EXPR := i32 literals, Int params/locals, + - * ( ) unary -, calls to
          other Int functions defined in the same program (acyclic),
          and SyncProbe.Adjust(EXPR) factors.

SyncProbe.Adjust(EXPR) is the ONE explicit managed-adapter call in this
sample boundary. A call node is emitted only when a metadata descriptor
produced by the inspector from the actual InteropProbe.dll verifies
InteropProbe.SyncProbe.Adjust(int): int (public static, 0 generic
params, signature blob 00010808). Every Adjust call site generates a
call to the generated transition stub @kolt_mixed_adjust_transition in
the same module; the stub loads the callback pointer registered through
the generated @kolt_mixed_set_adjust_callback entry point and calls it.
The handwritten bridge (bridge/bridge.c) provides only logging/correlation
context (kolt_mixed_trace / kolt_mixed_begin_call); it does not implement
the kernel arithmetic or the callback linkage.

Admissible native region for this sample (105-MIXED-SYNC-3): straight-line
Int arithmetic over params/locals/literals, calls to same-program Int
functions, and explicit SyncProbe.Adjust factorizations. Everything else
is outside the region and rejected: await/suspend/coroutines, Task types,
managed objects/references, allocation, exceptions, control flow, string/
IO, lend/lend mutable, and any other managed member. Those managed
operations are available only through an explicit adapter declaration
such as SyncProbe.Adjust bound by metadata; this compiler makes no
general automatic-partitioner or eligibility claim.

Generated native calls to @kolt_mixed_trace(i32 stage, i32 value) mark,
in runtime order, caller entry (stage 4), kernel entry (stage 1), the
transition-stub entry/exit around the reverse callback (stages 10/11),
the kernel continuation after the callback returns (stage 2, before the
multiply that consumes the returned value), the kernel result (stage 3),
and the caller result after the kernel returns (stage 5).

Usage: kolt_mixed_native.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
On success writes the IR module (x86_64-pc-linux-gnu, LLVM 14 text form),
exit 0. Output is written only after the whole program parsed, checked,
bound, and its call graph validated acyclic.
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
    r"|(?P<punct>[(){}.,:=+\-*;<>])"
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

    def peek3(self):
        return self.toks[min(self.i + 2, len(self.toks) - 1)]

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
                         "outside the synchronous Step 40 subset; the "
                         "mixed sample is a single synchronous call")
        if self.peek()[1] != "fun":
            raise Reject(
                f"unsupported construct: expected a 'fun' declaration, "
                f"found {self.describe(self.peek())!r}")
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
                        f"'Int' parameters are in the native region")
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
                         f"results are in the native region")
        if len(params) > MAX_PARAMS:
            raise Reject("unsupported signature: more than 8 parameters")
        self.expect_punct("{", "starting the function body")
        body = self.parse_body(params)
        self.skip_semicolons()
        return (name, params, rtype, body)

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
                f"'return' are in the synchronous native region")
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
            # e.g. SyncProbe.Adjust(seed).await() : member after the call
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
                    f"{name!r} is outside the synchronous subset (no "
                    f"await/Task/managed members in the native region)")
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
    table = {name: (params, rtype) for name, params, rtype, _ in funcs}
    graph = {}
    for name, params, rtype, (stmts, returned) in funcs:
        acc = set()
        adapters = []
        for _lname, expr in stmts:
            callees_of(expr, acc, adapters)
        callees_of(returned, acc, adapters)
        for callee in acc:
            if callee not in table:
                raise Reject(f"unsupported call: {callee!r} is not a "
                             f"function defined in this program")
            cparams, crtype = table[callee]
            if crtype != "Int":
                raise Reject(f"unsupported call: {callee!r} does not "
                             f"return Int")

        def check(node):
            if node[0] == "call":
                cparams, _ = table[node[1]]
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
    return graph


def build_report(funcs, graph):
    report = {}
    for name, _params, _rtype, (stmts, returned) in funcs:
        adapters = []
        acc = set()
        for _lname, expr in stmts:
            callees_of(expr, acc, adapters)
        callees_of(returned, acc, adapters)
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
    lines = []
    lines.append("; ModuleID = 'kolt-step40.mixedsync'")
    lines.append(f"; generated by isolated kolt_mixed_native.py "
                 f"from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b in funcs:
        rep = report[name]
        lines.append(
            f"; kolt.step40.function {name}: region={rep['region']} "
            f"callees={','.join(rep['callees']) if rep['callees'] else '-'} "
            f"adapterCalls={rep['adapterCalls']} "
            f"adapter=\"{rep['adapter'] or '-'}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")
    lines.append("; Bridge logging/correlation adapter (handwritten bridge.c):")
    lines.append("; stages 1=kernel-enter 2=kernel-continuation-after-adjust")
    lines.append("; 3=kernel-result 4=caller-enter 5=caller-result")
    lines.append("; 10=transition-enter 11=transition-return")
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
    lines.append("define i32 @kolt_mixed_adjust_transition(i32 %arg) {")
    lines.append("entry:")
    lines.append("  call void @kolt_mixed_trace(i32 10, i32 %arg)")
    lines.append("  %cb = load i32 (i32)*, i32 (i32)** @kolt_mixed_adjust_cb, align 8")
    lines.append("  %has.cb = icmp ne i32 (i32)* %cb, null")
    lines.append("  br i1 %has.cb, label %call.cb, label %missing.cb")
    lines.append("missing.cb:")
    lines.append("  ret i32 -2147483648")
    lines.append("call.cb:")
    lines.append("  %r = call i32 %cb(i32 %arg)")
    lines.append("  call void @kolt_mixed_trace(i32 11, i32 %r)")
    lines.append("  ret i32 %r")
    lines.append("}")
    lines.append("")

    for name, params, _rtype, (stmts, returned) in funcs:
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
        # Entry trace: stage 4 for a function named caller, stage 1 for
        # every other function entry (the sample kernel). The trace call
        # is first, before any argument computation, with the first
        # parameter (or 0 for a no-parameter function) as the value.
        if params:
            entry_stage = 4 if name == "caller" else 1
            lines.append(f"  call void @kolt_mixed_trace(i32 {entry_stage}, i32 %p0)")
        # Body: for a function containing an Adjust call, emit the
        # continuation trace (stage 2) immediately after each Adjust
        # transition returns and before any following arithmetic uses
        # the bound local. Straight-line locals: gen() inlines the
        # transition call at the val initializer, so trace there.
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
        if name == "caller":
            lines.append(f"  call void @kolt_mixed_trace(i32 5, i32 {result})")
        elif params:
            lines.append(f"  call void @kolt_mixed_trace(i32 3, i32 {result})")
        lines.append(f"  ret i32 {result}")
        lines.append("}")
        lines.append("")
    return "\n".join(lines)


def main(argv):
    if len(argv) < 3:
        print("usage: kolt_mixed_native.py <source.kolt> <out.ll> "
              "[--metadata <descriptor.json>] "
              "[--capability-report <report.json>]", file=sys.stderr)
        return 2
    src, out = argv[1], argv[2]
    metadata = None
    capreport = None
    rest = argv[3:]
    i = 0
    while i < len(rest):
        if rest[i] == "--metadata" and i + 1 < len(rest):
            metadata = rest[i + 1]
            i += 2
        elif rest[i] == "--capability-report" and i + 1 < len(rest):
            capreport = rest[i + 1]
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
        graph = validate_calls(funcs)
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
        ir = emit_ir(funcs, report, basename)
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
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
