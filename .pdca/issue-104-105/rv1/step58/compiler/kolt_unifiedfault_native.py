#!/usr/bin/env python3
"""Isolated Step 58 compiler: eligibility rule 105-S4 (unchanged from
Steps 48/49/52) applied to a two-region synchronous .kolt subset -> LLVM IR
(native region) + generated C# managed caller/adapter, with the Step 58
separate-channel outcome ABI unchanged (successor of the Step 57
kolt_otherfault_native.py; Steps 49/52/57 compilers preserved unchanged in
step49/, step52/ and step57/).

OUTCOME ABI (unchanged from Step 52/57). Former Steps 47/49 encoded callback-fault
and missing-callback as particular payload Int values returned in the same
channel as a successful result; such a value can coincide with a legitimate
payload. Steps 52/57 separate the channels on BOTH boundaries:
  - reverse callback (managed -> native stub): the generated adapter
    returns an i32 outcome code (0=success, 1=callback-fault) and writes
    the Int payload through a separate out-slot; the generated stub
    returns outcome 2 (missing-callback) itself, before any call, when no
    callback pointer is registered;
  - final return (native kernel -> managed caller): the kernel is
    void(params, i32* code_out, i32* payload_out); code_out carries the
    outcome code (0/1/2), payload_out carries the result Int on success
    (dummy 0 on refusal, never delivered as a result).
Every branch in the stub, kernel and generated caller compares ONLY the
outcome code channel; the payload is never compared with any code or
sentinel value, and no payload value is excluded from success. Discrimination
therefore follows from the representation over the whole Int range, not from
the exercised values.

CONTAINMENT (the Step 58 change, scope explicit): the generated adapter
has ONE common handler, catch (System.Exception ex), around the body
call on the managed side of the reverse boundary. ANY ordinary catchable
managed exception escaping the supported callback body is converted to
dummy payload 0 + outcome CallbackFault=1 BEFORE returning through the
C ABI. The conversion does NOT match on any fixture exception type name:
the handler names no concrete exception type and only logs the runtime
type and protected message of whatever was caught. The Message
diagnostic read is protected by its own try/catch: if the Message
getter itself throws a second ordinary exception, the diagnostic falls
back to "<message-getter-threw>" and conversion to fault proceeds --
diagnostic handling can never interrupt conversion. The two fixture
exception types
exercised on this one build (Step 58 seeds 29 and 30) are ordinary BCL
exceptions deriving from System.Exception; no other type is claimed.
Fatal process failures, other ABI paths and general CLR exception
lowering are outside this scope and are not exercised or claimed.

Subset (Step 58 shape, checked before emission): exactly one @native kernel
and one @managed caller; the kernel contains exactly one whole-val adapter
call ``val x = SyncProbe.Adjust(...)`` and no direct native-to-native calls;
the managed caller is a single whole-return forwarding call. Eligibility
rule 105-S4 (types/regions/adapter route, see ../eligibility-rule doc in
step49) is unchanged and runs before metadata binding and shape checks.

Usage: kolt_unifiedfault_native.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
         [--managed-out <dir>]
Exit 0 on success (outputs written only after parse, eligibility, shape,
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
OUTCOME_SUCCESS = 0
OUTCOME_CALLBACK_FAULT = 1
OUTCOME_MISSING_CALLBACK = 2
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


def has_direct_call(node):
    if node[0] == "call":
        return True
    for part in node[1:]:
        if isinstance(part, tuple):
            if has_direct_call(part):
                return True
        elif isinstance(part, list):
            for item in part:
                if isinstance(item, tuple) and has_direct_call(item):
                    return True
    return False


def check_step58_shape(funcs):
    natives = [f for f in funcs if f[4] == "native"]
    manageds = [f for f in funcs if f[4] == "managed"]
    if len(natives) != 1 or len(manageds) != 1:
        raise Reject("unsupported program shape: the Step 58 outcome subset "
                     "supports exactly one @native kernel and one @managed "
                     "caller")
    for name, _p, _r, (stmts, returned), ann in funcs:
        if ann != "native":
            continue
        found = []
        for _lname, expr in stmts:
            find_mcalls(expr, found)
        find_mcalls(returned, found)
        if len(found) != 1:
            raise Reject(f"unsupported program shape: @native function "
                         f"{name!r} must contain exactly one whole-val "
                         f"SyncProbe.Adjust adapter call in the Step 58 "
                         f"outcome subset, found {len(found)}")
        for _lname, expr in stmts:
            if has_direct_call(expr):
                raise Reject(f"unsupported program shape: @native function "
                             f"{name!r} direct native calls are outside the "
                             f"Step 58 outcome subset")
        if has_direct_call(returned):
            raise Reject(f"unsupported program shape: @native function "
                         f"{name!r} direct native calls are outside the "
                         f"Step 58 outcome subset")


def build_report(funcs, graph, descriptor=None):
    report = {
        "ruleId": RULE_ID,
        "outcomeAbi": {"success": OUTCOME_SUCCESS, "callbackFault": OUTCOME_CALLBACK_FAULT, "missingCallback": OUTCOME_MISSING_CALLBACK, "containmentRule": "ONE common handler catch (System.Exception) in generated CallbackAdapter.ContainedAdjust on the managed side of the reverse boundary, before return through the C ABI; dummy payload 0 + outcome CallbackFault=1 on the separate channel; conversion does not match any fixture exception type name; Message diagnostic read is protected (try/catch around ex.Message, fallback <message-getter-threw>) so a throwing Message getter cannot interrupt conversion", "exceptionTypesExercisedOnThisBuild": ["System.FormatException", "System.InvalidOperationException"], "containmentScope": "ordinary catchable managed exceptions escaping the supported synchronous callback body only; fatal process failures, other ABI paths and general CLR exception lowering outside scope and not exercised or claimed", "payloadChannel": "separate out-parameter on both boundaries; payload never compared with outcome codes; no successful payload value is excluded"},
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
                "generatedManaged": f"UnifiedFaultGenerated.ManagedCaller.{name}",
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
    lines.append("; ModuleID = 'kolt-step58.unifiedfault'")
    lines.append(f"; generated by isolated kolt_unifiedfault_native.py "
                 f"from {basename} (rule {RULE_ID})")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b, ann in funcs:
        rep = report["functions"][name]
        routes = rep.get("adapterRoutes") or []
        route_desc = ",".join(
            f"ADAPTER_ROUTE:{r['boundDeclaration']} via {r['stub']}"
            for r in routes) or "-"
        lines.append(
            f"; kolt.step58.function {name}: region={rep['region']} "
            f"decision={rep['decision']} adapterCalls={rep['adapterCalls']} "
            f"adapterRoute=\"{route_desc}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")
    lines.append("; Bridge logging/correlation adapter (handwritten bridge.c):")
    lines.append("; stages 1=kernel-enter 2=kernel-continuation-after-adapter")
    lines.append("; 3=kernel-result 10=transition-enter 11=transition-return-ok")
    lines.append("; 12=transition-fault-detected 13=kernel-fault-return")
    lines.append("; 14=transition-missing-callback-detected (before any call)")
    lines.append("; 15=kernel-missing-callback-return")
    lines.append("; Outcome ABI (separate channel, never the payload): the")
    lines.append("; transition stub returns an i32 outcome code (0=success,")
    lines.append("; 1=callback-fault, 2=missing-callback) and delivers the")
    lines.append("; Int payload through a separate out-slot (i32*). The kernel")
    lines.append("; signature is void @kernel(params, i32* %code_out,")
    lines.append("; i32* %payload_out): code_out carries the outcome code,")
    lines.append("; payload_out carries the result Int on success (dummy 0 on")
    lines.append("; refusal). No comparison ever applies an outcome code to")
    lines.append("; the payload value, so every Int in the full range is a")
    lines.append("; permitted successful payload.")
    lines.append("declare void @kolt_mixed_trace(i32, i32)")
    lines.append("")
    lines.append("; Generated transition stub: the ONLY native->managed path")
    lines.append("; in this module (labelled ADAPTER_ROUTE in the capability")
    lines.append("; report; the managed operation itself is not native-eligible).")
    lines.append("; It loads the callback pointer registered by the managed host")
    lines.append("; through the generated setter below and calls it with Cdecl;")
    lines.append("; the callback returns an outcome code and writes the payload")
    lines.append("; through the out-slot. On a null callback pointer it returns")
    lines.append("; outcome 2 without calling, writing dummy payload 0.")
    lines.append("@kolt_mixed_adjust_cb = global i32 (i32, i32*)* null, align 8")
    lines.append("")
    lines.append("define void @kolt_mixed_set_adjust_callback(i32 (i32, i32*)* %cb) {")
    lines.append("entry:")
    lines.append("  store i32 (i32, i32*)* %cb, i32 (i32, i32*)** @kolt_mixed_adjust_cb, align 8")
    lines.append("  ret void")
    lines.append("}")
    lines.append("")
    lines.append("define i32 @kolt_mixed_adjust_transition(i32 %arg, i32* %payload_out) {")
    lines.append("entry:")
    lines.append("  call void @kolt_mixed_trace(i32 10, i32 %arg)")
    lines.append("  %slot = alloca i32")
    lines.append("  store i32 0, i32* %slot")
    lines.append("  %cb = load i32 (i32, i32*)*, i32 (i32, i32*)** @kolt_mixed_adjust_cb, align 8")
    lines.append("  %has.cb = icmp ne i32 (i32, i32*)* %cb, null")
    lines.append("  br i1 %has.cb, label %call.cb, label %missing.cb")
    lines.append("missing.cb:")
    lines.append("  call void @kolt_mixed_trace(i32 14, i32 %arg)")
    lines.append("  store i32 0, i32* %payload_out")
    lines.append(f"  ret i32 {OUTCOME_MISSING_CALLBACK}")
    lines.append("call.cb:")
    lines.append("  %code = call i32 %cb(i32 %arg, i32* %slot)")
    lines.append("  %payload = load i32, i32* %slot")
    lines.append("  store i32 %payload, i32* %payload_out")
    lines.append(f"  %is.ok = icmp eq i32 %code, {OUTCOME_SUCCESS}")
    lines.append("  br i1 %is.ok, label %ok.cb, label %fault.cb")
    lines.append("ok.cb:")
    lines.append("  call void @kolt_mixed_trace(i32 11, i32 %payload)")
    lines.append(f"  ret i32 {OUTCOME_SUCCESS}")
    lines.append("fault.cb:")
    lines.append("  call void @kolt_mixed_trace(i32 12, i32 %payload)")
    lines.append("  ret i32 %code")
    lines.append("}")
    lines.append("")

    for name, params, _rtype, (stmts, returned), _ann in native_funcs:
        sig_parts = [f"i32 %p{i}" for i in range(len(params))]
        sig_parts.append("i32* %code_out")
        sig_parts.append("i32* %payload_out")
        sig = ", ".join(sig_parts)
        lines.append(f"define void @{name}({sig}) {{")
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
            raise Reject(f"internal: node {kind!r} has no Step 58 outcome-ABI "
                         f"emission (shape check should have rejected it)")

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
                slot = fresh()
                lines.append(f"  {slot} = alloca i32")
                lines.append(f"  store i32 0, i32* {slot}")
                code = fresh()
                lines.append(f"  {code} = call i32 @kolt_mixed_adjust_transition(i32 {argval}, i32* {slot})")
                mid = fresh()
                lines.append(f"  {mid} = load i32, i32* {slot}")
                ismiss = fresh()
                lines.append(f"  {ismiss} = icmp eq i32 {code}, {OUTCOME_MISSING_CALLBACK}")
                lines.append(f"  br i1 {ismiss}, label %kernel.missing{fi}, label %kernel.checkfault{fi}")
                lines.append(f"kernel.missing{fi}:")
                lines.append(f"  call void @kolt_mixed_trace(i32 15, i32 {mid})")
                lines.append(f"  store i32 {OUTCOME_MISSING_CALLBACK}, i32* %code_out")
                lines.append(f"  store i32 {mid}, i32* %payload_out")
                lines.append(f"  ret void")
                lines.append(f"kernel.checkfault{fi}:")
                isok = fresh()
                lines.append(f"  {isok} = icmp eq i32 {code}, {OUTCOME_SUCCESS}")
                lines.append(f"  br i1 {isok}, label %kernel.ok{fi}, label %kernel.fault{fi}")
                lines.append(f"kernel.fault{fi}:")
                lines.append(f"  call void @kolt_mixed_trace(i32 13, i32 {mid})")
                lines.append(f"  store i32 {code}, i32* %code_out")
                lines.append(f"  store i32 {mid}, i32* %payload_out")
                lines.append(f"  ret void")
                lines.append(f"kernel.ok{fi}:")
                lines.append(f"  call void @kolt_mixed_trace(i32 2, i32 {mid})")
                env[lname] = mid
            else:
                env[lname] = gen(expr, env, fresh)
        result = gen(returned, env, fresh)
        if params:
            lines.append(f"  call void @kolt_mixed_trace(i32 3, i32 {result})")
        lines.append(f"  store i32 {OUTCOME_SUCCESS}, i32* %code_out")
        lines.append(f"  store i32 {result}, i32* %payload_out")
        lines.append("  ret void")
        lines.append("}")
        lines.append("")
    return "\n".join(lines)

def emit_managed(funcs, table, basename):
    managed_funcs = [f for f in funcs if f[4] == "managed"]
    lines = []
    lines.append("// Generated by isolated kolt_unifiedfault_native.py from "
                 f"{basename} (@managed functions + ADAPTER_ROUTE adapter).")
    lines.append("// Handwritten host code must not replace this file: the")
    lines.append("// generated CallbackAdapter below is the managed side of")
    lines.append("// the single labelled ADAPTER_ROUTE to the bound declaration")
    lines.append("// InteropProbe.SyncProbe.Adjust(int): int; when a callback is")
    lines.append("// registered it calls the registered body delegate inside")
    lines.append("// try/catch (System.Exception -- Step 58 common handler; no fixture type-name matching) and reports")
    lines.append("// the outcome on a SEPARATE channel from the payload:")
    lines.append("// ContainedAdjust returns an outcome code (0=success,")
    lines.append("// 1=callback-fault) and writes the Int payload through the")
    lines.append("// out parameter (dummy 0 on fault). The adapter NEVER")
    lines.append("// Containment scope: ONE common handler catches")
    lines.append("// System.Exception (any ordinary catchable managed exception")
    lines.append("// escaping the supported callback body), on the managed side,")
    lines.append("// before any return through the C ABI; it names no fixture type.")
    lines.append("// The Message diagnostic read is protected: a throwing getter")
    lines.append("// falls back to a marker and cannot interrupt conversion.")
    lines.append("// returns the missing outcome: code 2 is produced only by")
    lines.append("// the generated native stub, before any call, when no")
    lines.append("// callback pointer is registered. The managed caller below")
    lines.append("// is generated from the Kolt sample's @managed functions and")
    lines.append("// invokes the native kernel through ordinary P/Invoke")
    lines.append("// (DllImport EntryPoint + CallingConvention and")
    lines.append("// UnmanagedCallConv CallConvCdecl) with separate out")
    lines.append("// parameters for the outcome code and the payload. No")
    lines.append("// suppress-GC-transition callconv is applied, and no such")
    lines.append("// DllImport argument is claimed (DllImportAttribute has no")
    lines.append("// SuppressGCTransition named argument). After the native")
    lines.append("// call has normally returned, the caller branches ONLY on")
    lines.append("// the outcome code: missing (2) throws exactly one")
    lines.append("// MixedMissingCallbackException, fault (1) throws exactly")
    lines.append("// one MixedFaultException, and only success (0) returns")
    lines.append("// the payload Int. The payload value is never compared")
    lines.append("// with any outcome code, so every Int value is a permitted")
    lines.append("// successful result.")
    lines.append("using System;")
    lines.append("using System.Diagnostics;")
    lines.append("using System.Runtime.CompilerServices;")
    lines.append("using System.Runtime.InteropServices;")
    lines.append("using System.Threading;")
    lines.append("")
    lines.append("namespace UnifiedFaultGenerated")
    lines.append("{")
    lines.append("    public static class AbiOutcome")
    lines.append("    {")
    lines.append(f"        public const int Success = {OUTCOME_SUCCESS};")
    lines.append(f"        public const int CallbackFault = {OUTCOME_CALLBACK_FAULT};")
    lines.append(f"        public const int MissingCallback = {OUTCOME_MISSING_CALLBACK};")
    lines.append("    }")
    lines.append("")
    lines.append("    public sealed class MixedFaultException : Exception")
    lines.append("    {")
    lines.append("        public int Code { get; }")
    lines.append("        public int Payload { get; }")
    lines.append('        public MixedFaultException(int code, int payload) : base("mixed-native-callback-fault") { Code = code; Payload = payload; }')
    lines.append("    }")
    lines.append("")
    lines.append("    public sealed class MixedMissingCallbackException : Exception")
    lines.append("    {")
    lines.append("        public int Code { get; }")
    lines.append("        public int Payload { get; }")
    lines.append('        public MixedMissingCallbackException(int code, int payload) : base("mixed-native-missing-callback") { Code = code; Payload = payload; }')
    lines.append("    }")
    lines.append("")
    lines.append("    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]")
    lines.append("    public delegate int AdjustCallback(int value, out int payload);")
    lines.append("")
    lines.append("    public static class CallbackAdapter")
    lines.append("    {")
    lines.append("        public static Func<int, int> Body;")
    lines.append("        private static int _invocations;")
    lines.append('        [DllImport("libc", SetLastError = true)]')
    lines.append("        private static extern int gettid();")
    lines.append("        public static int InvocationCount { get { return Volatile.Read(ref _invocations); } }")
    lines.append("        public static int ContainedAdjust(int value, out int payload)")
    lines.append("        {")
    lines.append("            int invocation = Interlocked.Increment(ref _invocations);")
    lines.append('            Console.WriteLine($"CALLBACK_ADAPTER_ENTER invocation={invocation} arg={value} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
    lines.append("            Console.Out.Flush();")
    lines.append("            try")
    lines.append("            {")
    lines.append("                int result = Body(value);")
    lines.append("                payload = result;")
    lines.append('                Console.WriteLine($"CALLBACK_ADAPTER_RETURN invocation={invocation} arg={value} outcome={AbiOutcome.Success} payload={result} result={result} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
    lines.append("                Console.Out.Flush();")
    lines.append("                return AbiOutcome.Success;")
    lines.append("            }")
    lines.append("            catch (Exception ex)")
    lines.append("            {")
    lines.append("                payload = 0;")
    lines.append("                string message;")
    lines.append("                try { message = ex.Message; }")
    lines.append("                catch (Exception) { message = \"<message-getter-threw>\"; }")
    lines.append('                Console.WriteLine($"CALLBACK_ADAPTER_CATCH invocation={invocation} arg={value} exceptionType={ex.GetType().FullName} exceptionMessage={message} outcome={AbiOutcome.CallbackFault} payload={payload} pid={System.Diagnostics.Process.GetCurrentProcess().Id} thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
    lines.append("                Console.Out.Flush();")
    lines.append("                return AbiOutcome.CallbackFault;")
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
        sig_parts = [f"int {p}" for p, _t in cparams]
        sig_parts.append("out int outcomeCode")
        sig_parts.append("out int outcomePayload")
        sig = ", ".join(sig_parts)
        lines.append(
            f'        [DllImport("libunifiedfault.so", EntryPoint = "{callee}", '
            f'CallingConvention = CallingConvention.Cdecl)]')
        lines.append(
            "        [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]")
        lines.append(f"        private static extern void Native_{callee}({sig});")
        lines.append("")
    lines.append(
        '        [DllImport("libunifiedfault.so", EntryPoint = "kolt_mixed_bridge_call_id", '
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
        call_args = (arglist + ", " if arglist else "") + "out int outcomeCode, out int outcomePayload"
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
        lines.append(f"            Native_{callee}({call_args});")
        lines.append("            if (outcomeCode == AbiOutcome.MissingCallback)")
        lines.append("            {")
        lines.append(
            '                Console.WriteLine($"LINK5_MANAGED_CALLER_MISSING_RETURN callId={callId} '
            f'seed={{{seed_expr}}} outcome={{outcomeCode}} code={{outcomeCode}} payload={{outcomePayload}} '
            'pid={Process.GetCurrentProcess().Id} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()} nativeReturned=true");')
        lines.append("                Console.Out.Flush();")
        lines.append("                throw new MixedMissingCallbackException(outcomeCode, outcomePayload);")
        lines.append("            }")
        lines.append("            if (outcomeCode == AbiOutcome.CallbackFault)")
        lines.append("            {")
        lines.append(
            '                Console.WriteLine($"LINK5_MANAGED_CALLER_ERROR_RETURN callId={callId} '
            f'seed={{{seed_expr}}} outcome={{outcomeCode}} code={{outcomeCode}} payload={{outcomePayload}} '
            'pid={Process.GetCurrentProcess().Id} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()} nativeReturned=true");')
        lines.append("                Console.Out.Flush();")
        lines.append("                throw new MixedFaultException(outcomeCode, outcomePayload);")
        lines.append("            }")
        lines.append("            if (outcomeCode != AbiOutcome.Success)")
        lines.append("            {")
        lines.append(
            '                Console.WriteLine($"LINK5_MANAGED_CALLER_ERROR_RETURN callId={callId} '
            f'seed={{{seed_expr}}} outcome={{outcomeCode}} code={{outcomeCode}} payload={{outcomePayload}} '
            'pid={Process.GetCurrentProcess().Id} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()} nativeReturned=true");')
        lines.append("                Console.Out.Flush();")
        lines.append("                throw new MixedFaultException(outcomeCode, outcomePayload);")
        lines.append("            }")
        lines.append(
            '            Console.WriteLine($"LINK5_MANAGED_CALLER_RETURN callId={callId} '
            f'seed={{{seed_expr}}} outcome={{outcomeCode}} payload={{outcomePayload}} result={{outcomePayload}} pid={{Process.GetCurrentProcess().Id}} '
            'thread={Thread.CurrentThread.ManagedThreadId} osTid={gettid()}");')
        lines.append("            Console.Out.Flush();")
        lines.append("            return outcomePayload;")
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
        '    <AssemblyName>UnifiedFaultGenerated</AssemblyName>',
        '    <RootNamespace>UnifiedFaultGenerated</RootNamespace>',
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
        print("usage: kolt_unifiedfault_native.py <source.kolt> <out.ll> "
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
        check_step58_shape(funcs)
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
        with open(os.path.join(managed_out, "UnifiedFaultGenerated.csproj"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(managed_csproj)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
