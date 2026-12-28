#!/usr/bin/env python3
"""Isolated Step 49 compiler: eligibility rule 105-S4 (unchanged
from Step 48) applied to a two-region synchronous .kolt subset ->
LLVM IR (native region) + generated C# managed caller/adapter
(successor of the Step 48 eligibility compiler and, for the called-
callback fault path, of the Step 47 compiler; both preserved
unchanged in their own step directories).

RULE 105-S4 (see ../eligibility-rule-105-S4.md). The parser accepts
qualified calls ``Name.Member(args)`` and arbitrary type names as
syntax; check_eligibility() then classifies every function before
metadata binding or emission, so a semantically unsupported managed
operation reaches the eligibility check instead of failing to parse:

  import InteropProbe.SyncProbe            # bound-adapter import
  @native
  fun NAME(p: Int, ...): Int {             # native region (LLVM IR)
      val x = EXPR
      return EXPR
  }
  @managed
  fun NAME(p: Int, ...): Int {             # managed region (generated IL)
      return nativeFn(p, ...)              # whole-return call to a
  }                                        # @native function only

- R1 types: only Int params/locals/result are native-eligible.
- R2 native operations: Int arithmetic (+ - * unary - parentheses),
  val locals, final return, calls to other @native functions in the
  same program (acyclic). Decision label: NATIVE.
- R3 managed calls: allowed only as the explicit ADAPTER_ROUTE
  ``val x = SyncProbe.Adjust(<Int expr>)`` in a @native body, bound to
  the exact verified CLR declaration InteropProbe.SyncProbe.Adjust
  (int): int (blob 00010808) via the generated transition stub
  @kolt_mixed_adjust_transition. Any other managed member (even a real
  declaration such as SyncProbe.Triple) is rejected with
  ELIGIBILITY_REJECT reason=no-applicable-adapter; nested adapter
  calls, managed-region adapter calls, missing exact import and wrong
  arity are likewise ELIGIBILITY_REJECT. Region marking alone never
  authorizes a managed operation.
- R4 boundaries: native->native direct; native->managed only via R3;
  managed->native exactly one whole-return forwarding call generated
  as ordinary Cdecl P/Invoke (no suppress-GC-transition callconv is
  applied or claimed); every function must declare @native/@managed.

On any rejection nothing is written (no IR, no capability report, no
generated managed source), so no executable native path bypasses the
rule. On success the capability report labels each function
native-eligible / managed-caller-entry and each adapter call
ADAPTER_ROUTE with its bound declaration; the adapter operation
itself is never presented as native-eligible.

Generated native calls to @kolt_mixed_trace(i32 stage, i32 value) mark
kernel entry (1), transition-stub entry/ok-return around the reverse
callback (10/11), kernel continuation after a successful callback
return (2, before consuming arithmetic) and kernel result (3).
Two designed refusal paths branch BEFORE any consuming arithmetic
and return distinct ABI sentinels to the generated managed caller,
which throws exactly one distinct exception after the native call
has normally returned: (a) missing callback - the generated stub
loads the registered callback pointer, and on null traces stage 14
and returns -2147483648 without calling the absent pointer; the
kernel traces stage 15 and returns it; the caller throws
MixedMissingCallbackException. No callback body executes. (b) called
callback fault (Step 47 preserved) - the generated adapter catches
the controlled InvalidOperationException on the managed side and
returns -2147483647; stub stage 12 / kernel stage 13 return it; the
caller throws MixedFaultException. The sentinels are distinct from
each other and from computed success results on the exercised
seeds; whole-Int non-collision is NOT claimed.

Usage: kolt_missing_native.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
         [--managed-out <dir>]
Exit 0 on success (outputs written only after parse, eligibility,
metadata binding and call-graph validation); exit 1 on rejection;
exit 2 on usage errors.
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
ABI_MISSING_CALLBACK = -2147483648
ABI_CALLBACK_FAULT = -2147483647
RULE_ID = "105-S4"
BOUND_ADAPTER = "SyncProbe.Adjust"
BOUND_DECLARATION = "InteropProbe.SyncProbe.Adjust(int):int"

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
    if node[0] == "mcall":
        adapters.append(node)
        for arg in node[2]:
            callees_of(arg, acc, adapters)
        return
    for part in node[1:]:
        if isinstance(part, tuple):
            callees_of(part, acc, adapters)
        elif isinstance(part, list):
            for item in part:
                if isinstance(item, tuple):
                    callees_of(item, acc, adapters)


def contains_mcall(node):
    if node[0] == "mcall":
        return True
    for part in node[1:]:
        if isinstance(part, tuple):
            if contains_mcall(part):
                return True
        elif isinstance(part, list):
            for item in part:
                if isinstance(item, tuple) and contains_mcall(item):
                    return True
    return False


class Parser:
    def __init__(self, toks, basename):
        self.toks = toks
        self.i = 0
        self.basename = basename
        self.has_import = False
        self.saw_mcall = False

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
            # Region validity is an eligibility decision (R4), not a
            # parser rejection: check_eligibility() classifies it.
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: the 'suspend' modifier "
                         "is outside the synchronous subset")
        if self.peek()[1] != "fun":
            raise Reject(
                f"unsupported construct: expected a 'fun' declaration, "
                f"found {self.describe(self.peek())!r}")
        # Absent region marking is likewise classified by
        # check_eligibility() (R4), not by the parser.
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
                if self.is_punct("<"):
                    self.next()
                    inner = self.expect_ident("generic type argument")
                    self.expect_punct(">", "ending the generic type")
                    ptype = f"{ptype}<{inner}>"
                # Non-Int types parse here; check_eligibility() rejects
                # them under R1.
                params.append((pname, ptype))
                if self.is_punct(","):
                    self.next()
                    continue
                break
        self.expect_punct(")", "ending the parameter list")
        self.expect_punct(":", "before the return type")
        rtype = self.expect_ident("return type")
        if self.is_punct("<"):
            self.next()
            inner = self.expect_ident("generic type argument")
            self.expect_punct(">", "ending the generic type")
            rtype = f"{rtype}<{inner}>"
        # Non-Int result types are rejected by check_eligibility() (R1).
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
            self.next()
            if self.is_punct("."):
                # Qualified call Name.Member(args): parsed as syntax for
                # ANY qualifier/member. check_eligibility() decides
                # whether it is the one bound ADAPTER_ROUTE (R3) or an
                # ELIGIBILITY_REJECT; parser failure must not substitute
                # for the eligibility check on such inputs.
                self.next()
                member = self.expect_ident("member name after '.'")
                self.expect_punct("(", "starting the qualified call argument list")
                args = []
                if not self.is_punct(")"):
                    while True:
                        args.append(self.parse_expr(env))
                        if self.is_punct(","):
                            self.next()
                            continue
                        break
                self.expect_punct(")", "ending the qualified call argument list")
                if self.is_punct("."):
                    raise Reject("unsupported construct: member access "
                                 "after a qualified call is outside the "
                                 "synchronous subset")
                self.saw_mcall = True
                return ("mcall", f"{name}.{member}", args)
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


def find_mcalls(node, acc):
    if node[0] == "mcall":
        acc.append(node)
        for arg in node[2]:
            find_mcalls(arg, acc)
        return
    for part in node[1:]:
        if isinstance(part, tuple):
            find_mcalls(part, acc)
        elif isinstance(part, list):
            for item in part:
                if isinstance(item, tuple):
                    find_mcalls(item, acc)


def eligibility_reject(operation, reason, function, detail=""):
    raise Reject(f"ELIGIBILITY_REJECT operation={operation} "
                 f"reason={reason} function={function}{detail}")


def check_eligibility(funcs, has_import):
    # Rule 105-S4 (eligibility-rule-105-S4.md), applied to the parsed
    # program before metadata binding or any emission. Raises Reject
    # with an ELIGIBILITY_REJECT diagnostic naming the operation and
    # reason; main() writes nothing on rejection.
    table = {name: ann for name, _p, _r, _b, ann in funcs}
    for name, params, rtype, (stmts, returned), ann in funcs:
        if ann not in ("native", "managed"):
            eligibility_reject(
                "function-region", "missing-or-unknown-region-marking",
                name, f" region={ann}")
        for pname, ptype in params:
            if ptype != "Int":
                eligibility_reject(
                    ptype, "non-Int-type-not-native-eligible", name,
                    f" parameter={pname}")
        if rtype != "Int":
            eligibility_reject(
                rtype, "non-Int-type-not-native-eligible", name,
                " position=result")

        def visit_mcalls(expr, whole_val):
            found = []
            find_mcalls(expr, found)
            for _tag, qualified, args in found:
                if ann == "managed":
                    eligibility_reject(
                        qualified, "managed-region-adapter-call-forbidden",
                        name)
                if qualified != BOUND_ADAPTER:
                    eligibility_reject(
                        qualified, "no-applicable-adapter", name,
                        f" boundDeclaration={BOUND_DECLARATION}")
                if not has_import:
                    eligibility_reject(
                        qualified, "missing-exact-import", name,
                        " requiredImport=InteropProbe.SyncProbe")
                if len(args) != 1:
                    eligibility_reject(
                        qualified, "adapter-arity-not-one", name,
                        f" found={len(args)}")
                if not whole_val:
                    eligibility_reject(
                        qualified, "adapter-route-shape-not-whole-val",
                        name)

        for _lname, expr in stmts:
            visit_mcalls(expr, expr[0] == "mcall")
        visit_mcalls(returned, False)
        acc = set()
        adapters = []
        for _lname, expr in stmts:
            callees_of(expr, acc, adapters)
        callees_of(returned, acc, adapters)
        for callee in acc:
            if callee not in table:
                continue  # unknown callee: validate_calls rejects it
            if ann == "native" and table[callee] != "native":
                eligibility_reject(
                    f"call:{callee}",
                    "native-to-managed-direct-call-forbidden", name)
            if ann == "managed" and table[callee] != "native":
                eligibility_reject(
                    f"call:{callee}",
                    "managed-caller-may-call-only-native", name)
    return table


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
        if ann == "native":
            for _lname, expr in stmts:
                if contains_mcall(expr) and expr[0] != "mcall":
                    raise Reject(
                        f"unsupported call: @native function {name!r} uses "
                        f"SyncProbe.Adjust nested inside a statement; the Step 48 eligibility rule "
                        f"supports Adjust only as a whole "
                        f"'val x = SyncProbe.Adjust(...)' statement")
            if contains_mcall(returned):
                raise Reject(
                    f"unsupported call: @native function {name!r} uses "
                    f"SyncProbe.Adjust in its return expression; the Step 48 eligibility rule "
                    f"supports Adjust only as a whole "
                    f"'val x = SyncProbe.Adjust(...)' statement")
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
            if node[0] == "mcall":
                if len(node[2]) != 1:
                    raise Reject(
                        f"unsupported call: qualified call {node[1]!r} "
                        f"in this subset takes exactly one argument")
                for a in node[2]:
                    check(a)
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


def build_report(funcs, graph, descriptor=None):
    report = {
        "ruleId": RULE_ID,
        "boundAdapterDeclaration": BOUND_DECLARATION if descriptor else None,
        "functions": {},
    }
    for name, _params, _rtype, (stmts, returned), ann in funcs:
        adapters = []
        acc = set()
        for _lname, expr in stmts:
            callees_of(expr, acc, adapters)
        callees_of(returned, acc, adapters)
        if ann == "managed":
            report["functions"][name] = {
                "region": "managed",
                "decision": "managed-caller-entry-not-native",
                "callsNative": sorted(acc),
                "adapterCalls": 0,
                "adapterRoutes": [],
                "generatedManaged": f"MissingGenerated.ManagedCaller.{name}",
                "reason": "managed caller generated from this @managed function; invokes the native kernel through ordinary P/Invoke (ADAPTER_ROUTE is the native->managed direction only)",
            }
        else:
            routes = [{
                "operation": BOUND_ADAPTER,
                "route": "ADAPTER_ROUTE",
                "boundDeclaration": BOUND_DECLARATION,
                "stub": "@kolt_mixed_adjust_transition",
                "setter": "@kolt_mixed_set_adjust_callback",
            } for _a in adapters]
            report["functions"][name] = {
                "region": "native",
                "decision": "native-eligible",
                "callees": sorted(acc),
                "adapterCalls": len(adapters),
                "adapterRoutes": routes,
                "reason": ("native Int arithmetic / same-program calls execute natively; "
                           "the managed Adjust call is NOT native-eligible and runs only "
                           "through the labelled ADAPTER_ROUTE to the bound declaration"
                           if adapters else
                           "native Int arithmetic / same-program calls only"),
            }
    return report


def check_metadata(descriptor, saw_mcall):
    if not saw_mcall:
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
    lines.append("; ModuleID = 'kolt-step49.missing'")
    lines.append(f"; generated by isolated kolt_missing_native.py "
                 f"from {basename} (rule {RULE_ID})")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b, ann in funcs:
        rep = report["functions"][name]
        routes = rep.get("adapterRoutes") or []
        route_desc = ",".join(
            f"ADAPTER_ROUTE:{r['boundDeclaration']} via {r['stub']}"
            for r in routes) or "-"
        lines.append(
            f"; kolt.step49.function {name}: region={rep['region']} "
            f"decision={rep['decision']} adapterCalls={rep['adapterCalls']} "
            f"adapterRoute=\"{route_desc}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")
    lines.append("; Bridge logging/correlation adapter (handwritten bridge.c):")
    lines.append("; stages 1=kernel-enter 2=kernel-continuation-after-adapter")
    lines.append("; 3=kernel-result 10=transition-enter 11=transition-return-ok")
    lines.append("; 12=transition-fault-detected 13=kernel-fault-return")
    lines.append("; 14=transition-missing-callback-detected (before any call)")
    lines.append("; 15=kernel-missing-callback-return")
    lines.append("declare void @kolt_mixed_trace(i32, i32)")
    lines.append("")
    lines.append("; Generated transition stub: the ONLY native->managed path")
    lines.append("; in this module (labelled ADAPTER_ROUTE in the capability")
    lines.append("; report; the managed operation itself is not native-eligible).")
    lines.append("; It loads the callback pointer registered by the managed host")
    lines.append("; through the generated setter below and calls it with Cdecl.")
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
    lines.append("  call void @kolt_mixed_trace(i32 14, i32 %arg)")
    lines.append("  ret i32 -2147483648")
    lines.append("call.cb:")
    lines.append("  %r = call i32 %cb(i32 %arg)")
    lines.append(f"  %is.fault = icmp eq i32 %r, {ABI_CALLBACK_FAULT}")
    lines.append("  br i1 %is.fault, label %fault.cb, label %ok.cb")
    lines.append("ok.cb:")
    lines.append("  call void @kolt_mixed_trace(i32 11, i32 %r)")
    lines.append("  ret i32 %r")
    lines.append("fault.cb:")
    lines.append("  call void @kolt_mixed_trace(i32 12, i32 %r)")
    lines.append(f"  ret i32 {ABI_CALLBACK_FAULT}")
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
            if kind == "mcall":
                # Only the bound adapter reaches emission (eligibility
                # R3); nested positions were already rejected.
                arg = gen(node[2][0], env, fresh, lines)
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
        fault_index = [0]
        for lname, expr in stmts:
            if expr[0] == "mcall":
                fault_index[0] += 1
                fi = fault_index[0]
                lines.append(f"  ; ADAPTER_ROUTE {BOUND_DECLARATION} via "
                             f"@kolt_mixed_adjust_transition (not native-eligible)")
                argval = gen(expr[2][0], env, fresh)
                mid = fresh()
                lines.append(f"  {mid} = call i32 @kolt_mixed_adjust_transition(i32 {argval})")
                ismiss = fresh()
                lines.append(f"  {ismiss} = icmp eq i32 {mid}, {ABI_MISSING_CALLBACK}")
                lines.append(f"  br i1 {ismiss}, label %kernel.missing{fi}, label %kernel.checkfault{fi}")
                lines.append(f"kernel.missing{fi}:")
                lines.append(f"  call void @kolt_mixed_trace(i32 15, i32 {mid})")
                lines.append(f"  ret i32 {mid}")
                lines.append(f"kernel.checkfault{fi}:")
                isfault = fresh()
                lines.append(f"  {isfault} = icmp eq i32 {mid}, {ABI_CALLBACK_FAULT}")
                lines.append(f"  br i1 {isfault}, label %kernel.fault{fi}, label %kernel.ok{fi}")
                lines.append(f"kernel.fault{fi}:")
                lines.append(f"  call void @kolt_mixed_trace(i32 13, i32 {mid})")
                lines.append(f"  ret i32 {mid}")
                lines.append(f"kernel.ok{fi}:")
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
    lines.append("// Generated by isolated kolt_missing_native.py from "
                 f"{basename} (@managed functions + ADAPTER_ROUTE adapter).")
    lines.append("// Handwritten host code must not replace this file: the")
    lines.append("// generated CallbackAdapter below is the managed side of")
    lines.append("// the single labelled ADAPTER_ROUTE to the bound declaration")
    lines.append("// InteropProbe.SyncProbe.Adjust(int): int; when a callback is")
    lines.append("// registered it calls the registered body delegate inside")
    lines.append("// try/catch (InvalidOperationException only) and returns ABI")
    lines.append("// sentinel -2147483647 on the controlled fault, preserving")
    lines.append("// the Step 47 containment for a called callback. The adapter")
    lines.append("// NEVER returns the missing sentinel: -2147483648 is produced")
    lines.append("// only by the generated native stub, before any call, when no")
    lines.append("// callback pointer is registered. The managed caller below")
    lines.append("// is generated from the Kolt sample's @managed functions and")
    lines.append("// invokes the native kernel through ordinary P/Invoke")
    lines.append("// (DllImport EntryPoint + CallingConvention and")
    lines.append("// UnmanagedCallConv CallConvCdecl). No suppress-GC-transition")
    lines.append("// callconv is applied, and no such DllImport argument is")
    lines.append("// claimed (DllImportAttribute has no SuppressGCTransition")
    lines.append("// named argument). After the native call returns, the caller")
    lines.append("// throws exactly one distinct exception per ABI sentinel:")
    lines.append("// MixedMissingCallbackException for -2147483648 and")
    lines.append("// MixedFaultException for -2147483647.")
    lines.append("using System;")
    lines.append("using System.Diagnostics;")
    lines.append("using System.Runtime.CompilerServices;")
    lines.append("using System.Runtime.InteropServices;")
    lines.append("using System.Threading;")
    lines.append("")
    lines.append("namespace MissingGenerated")
    lines.append("{")
    lines.append("    public sealed class MixedFaultException : Exception")
    lines.append("    {")
    lines.append("        public int Code { get; }")
    lines.append('        public MixedFaultException(int code) : base("mixed-native-callback-fault") { Code = code; }')
    lines.append("    }")
    lines.append("")
    lines.append("    public sealed class MixedMissingCallbackException : Exception")
    lines.append("    {")
    lines.append("        public int Code { get; }")
    lines.append('        public MixedMissingCallbackException(int code) : base("mixed-native-missing-callback") { Code = code; }')
    lines.append("    }")
    lines.append("")
    lines.append("    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]")
    lines.append("    public delegate int AdjustCallback(int value);")
    lines.append("")
    lines.append("    public static class CallbackAdapter")
    lines.append("    {")
    lines.append("        public const int AbiCallbackFault = -2147483647;")
    lines.append("        public const int AbiMissingCallback = -2147483648;")
    lines.append("        public static Func<int, int> Body;")
    lines.append("        private static int _invocations;")
    lines.append('        [DllImport("libc", SetLastError = true)]')
    lines.append("        private static extern int gettid();")
    lines.append("        public static int InvocationCount { get { return Volatile.Read(ref _invocations); } }")
    lines.append("        public static int ContainedAdjust(int value)")
    lines.append("        {")
    lines.append("            int invocation = Interlocked.Increment(ref _invocations);")
    lines.append('            Console.WriteLine($"CALLBACK_ADAPTER_ENTER invocation={invocation} arg={value} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
    lines.append("            Console.Out.Flush();")
    lines.append("            try")
    lines.append("            {")
    lines.append("                int result = Body(value);")
    lines.append('                Console.WriteLine($"CALLBACK_ADAPTER_RETURN invocation={invocation} arg={value} result={result} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
    lines.append("                Console.Out.Flush();")
    lines.append("                return result;")
    lines.append("            }")
    lines.append("            catch (InvalidOperationException ex)")
    lines.append("            {")
    lines.append('                Console.WriteLine($"CALLBACK_ADAPTER_CATCH invocation={invocation} arg={value} exceptionType={ex.GetType().FullName} exceptionMessage={ex.Message} abiError={AbiCallbackFault} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
    lines.append("                Console.Out.Flush();")
    lines.append("                return AbiCallbackFault;")
    lines.append("            }")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    lines.append("    public static class ManagedCaller")
    lines.append("    {")
    callees = []
    for _name, _params, _rtype, (_stmts, returned), _ann in managed_funcs:
        callee = returned[1]
        if callee not in callees:
            callees.append(callee)
    for callee in callees:
        cparams, _cr, _cann = table[callee]
        sig = ", ".join(f"int {p}" for p, _t in cparams)
        lines.append(
            f'        [DllImport("libmissing.so", EntryPoint = "{callee}", '
            f'CallingConvention = CallingConvention.Cdecl)]')
        lines.append(
            "        [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]")
        lines.append(f"        private static extern int Native_{callee}({sig});")
        lines.append("")
    lines.append(
        '        [DllImport("libmissing.so", EntryPoint = "kolt_mixed_bridge_call_id", '
        'CallingConvention = CallingConvention.Cdecl)]')
    lines.append(
        "        [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]")
    lines.append("        private static extern int BridgeCallId();")
    lines.append("")
    lines.append('        [DllImport("libc", SetLastError = true)]')
    lines.append("        private static extern int gettid();")
    lines.append("")
    for name, params, _rtype, (_stmts, returned), _ann in managed_funcs:
        callee = returned[1]
        csig = ", ".join(f"int {p}" for p, _t in params)
        arglist = ", ".join(p for p, _t in params)
        seed_expr = params[0][0] if params else "0"
        lines.append(f"        public static int {name}({csig})")
        lines.append("        {")
        lines.append("            int callId = BridgeCallId();")
        lines.append(
            f'            Console.WriteLine($"LINK1_MANAGED_CALLER_ENTER callId={{callId}} '
            f'seed={{{seed_expr}}} pid={{Process.GetCurrentProcess().Id}} '
            f'thread={{Thread.CurrentThread.ManagedThreadId}} osTid={{gettid()}} '
            f'path=ordinary_pinvoke_cdecl_no_suppress_callconv");')
        lines.append("            Console.Out.Flush();")
        lines.append(f"            int result = Native_{callee}({arglist});")
        lines.append("            if (result == CallbackAdapter.AbiMissingCallback)")
        lines.append("            {")
        lines.append(
            '                Console.WriteLine($"LINK5_MANAGED_CALLER_MISSING_RETURN callId={callId} '
            f'seed={{{seed_expr}}} abiCode={{result}} pid={{Process.GetCurrentProcess().Id}} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()} nativeReturned=true");')
        lines.append("                Console.Out.Flush();")
        lines.append("                throw new MixedMissingCallbackException(result);")
        lines.append("            }")
        lines.append("            if (result == CallbackAdapter.AbiCallbackFault)")
        lines.append("            {")
        lines.append(
            '                Console.WriteLine($"LINK5_MANAGED_CALLER_ERROR_RETURN callId={callId} '
            f'seed={{{seed_expr}}} abiCode={{result}} pid={{Process.GetCurrentProcess().Id}} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()} nativeReturned=true");')
        lines.append("                Console.Out.Flush();")
        lines.append("                throw new MixedFaultException(result);")
        lines.append("            }")
        lines.append(
            '            Console.WriteLine($"LINK5_MANAGED_CALLER_RETURN callId={callId} '
            f'seed={{{seed_expr}}} result={{result}} pid={{Process.GetCurrentProcess().Id}} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
        lines.append("            Console.Out.Flush();")
        lines.append("            return result;")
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
        '    <AssemblyName>MissingGenerated</AssemblyName>',
        '    <RootNamespace>MissingGenerated</RootNamespace>',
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
        print("usage: kolt_missing_native.py <source.kolt> <out.ll> "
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
        # Eligibility first (missing exact import is an R3
        # ELIGIBILITY_REJECT here, not a parser/metadata rejection).
        check_eligibility(funcs, parser.has_import)
        graph, table = validate_calls(funcs)
        descriptor = None
        if parser.saw_mcall:
            if metadata is None:
                raise Reject(
                    "unsupported: SyncProbe.Adjust() call requires a "
                    "verified CLR metadata descriptor (--metadata) for "
                    "the exact declaration "
                    "InteropProbe.SyncProbe.Adjust(int): int")
            with open(metadata, encoding="utf-8") as fh:
                descriptor = json.load(fh)
            check_metadata(descriptor, parser.saw_mcall)
        report = build_report(funcs, graph, descriptor)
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
        with open(os.path.join(managed_out, "MissingGenerated.csproj"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(managed_csproj)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
