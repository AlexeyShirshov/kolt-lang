#!/usr/bin/env python3
"""Transform the copied Step 47 compiler into the Step 48 eligibility
compiler (rule 105-S4). Span replacements with asserted anchors; the
copied source is step47/compiler/kolt_fault_native.py (preserved
unchanged there). Writes compiler/kolt_eligibility_native.py."""
import os, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step48"
SRC = STEP + "/compiler/kolt_eligibility_native.py"
t = open(SRC, encoding="utf-8").read()
orig_len = len(t)

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:200])
    t = t.replace(old, new, cnt)

def span(start, end, new):
    global t
    i = t.index(start)
    j = t.index(end, i)
    t = t[:i] + new + t[j:]

# ---- 1. module docstring (up to closing triple quote of module doc) ----
doc = '''#!/usr/bin/env python3
"""Isolated Step 48 compiler: eligibility rule 105-S4 applied to a
two-region synchronous .kolt subset -> LLVM IR (native region) +
generated C# managed caller/adapter (successor of the Step 47
compiler, preserved unchanged there).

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
Step 47 fault containment is NOT reused or generalized here.

Usage: kolt_eligibility_native.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
         [--managed-out <dir>]
Exit 0 on success (outputs written only after parse, eligibility,
metadata binding and call-graph validation); exit 1 on rejection;
exit 2 on usage errors.
"""
'''
i = t.index('"""')
j = t.index('"""', i + 3) + 3
t = doc + t[j:]

# ---- 2. callees_of / contains_mcall span ----
span("def callees_of", "class Parser:", '''def callees_of(node, acc, adapters):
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


''')

# ---- 3. parse_fun targeted changes (eligibility, not parser, decides) ----
rep('''            if annotation not in ("managed", "native"):
                raise Reject(
                    f"unsupported annotation @{annotation}: only "
                    f"@managed and @native region annotations are "
                    f"supported")''',
'''            # Region validity is an eligibility decision (R4), not a
            # parser rejection: check_eligibility() classifies it.''')
rep('''        if annotation is None:
            raise Reject("unsupported function: every function must "
                         "declare its region with an @managed or "
                         "@native annotation in this subset")''',
'''        # Absent region marking is likewise classified by
        # check_eligibility() (R4), not by the parser.''')
rep('''                ptype = self.expect_ident("parameter type")
                if ptype != "Int":
                    raise Reject(
                        f"unsupported parameter type {ptype!r}: only "
                        f"'Int' parameters are supported")''',
'''                ptype = self.expect_ident("parameter type")
                if self.is_punct("<"):
                    self.next()
                    inner = self.expect_ident("generic type argument")
                    self.expect_punct(">", "ending the generic type")
                    ptype = f"{ptype}<{inner}>"
                # Non-Int types parse here; check_eligibility() rejects
                # them under R1.''')
rep('''        rtype = self.expect_ident("return type")
        if self.is_punct("<"):
            raise Reject("unsupported return type with generic arguments")
        if rtype != "Int":
            raise Reject(f"unsupported return type {rtype!r}: only 'Int' "
                         f"results are supported")''',
'''        rtype = self.expect_ident("return type")
        if self.is_punct("<"):
            self.next()
            inner = self.expect_ident("generic type argument")
            self.expect_punct(">", "ending the generic type")
            rtype = f"{rtype}<{inner}>"
        # Non-Int result types are rejected by check_eligibility() (R1).''')

# ---- 4. parse_factor span (qualified calls parse; eligibility decides) ----
span("    def parse_factor", "\n\ndef validate_calls", '''    def parse_factor(self, env):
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
''')

# ---- 5. globals: identifiers/wording leftovers from Step 47 spans kept ----
for old, new in [
    ("contains_adjust", "contains_mcall"),
    ('"adjust"', '"mcall"'),
    ("saw_adjust", "saw_mcall"),
    ("the Step 47 ", "the Step 48 eligibility rule "),
    ("fault boundary supports", "supports"),
    ("Step 47 ", "Step 48 "),
]:
    assert old in t, old
    t = t.replace(old, new)

rep('''            if node[0] == "mcall":
                check(node[1])
                return''',
'''            if node[0] == "mcall":
                if len(node[2]) != 1:
                    raise Reject(
                        f"unsupported call: qualified call {node[1]!r} "
                        f"in this subset takes exactly one argument")
                for a in node[2]:
                    check(a)
                return''')

# ---- 6. constants ----
rep('ABI_CALLBACK_FAULT = -2147483647\n', '')
rep('ABI_MISSING_CALLBACK = -2147483648\n',
    'ABI_MISSING_CALLBACK = -2147483648\nRULE_ID = "105-S4"\nBOUND_ADAPTER = "SyncProbe.Adjust"\nBOUND_DECLARATION = "InteropProbe.SyncProbe.Adjust(int):int"\n')

# ---- 7. eligibility pass inserted before validate_calls ----
elig = '''def find_mcalls(node, acc):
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


'''
assert "def validate_calls" in t and "def check_eligibility" not in t
t = t.replace("\ndef validate_calls", "\n" + elig + "def validate_calls", 1)

# ---- 8. build_report span ----
span("def build_report", "\n\ndef check_metadata", '''def build_report(funcs, graph, descriptor=None):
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
                "generatedManaged": f"EligibilityGenerated.ManagedCaller.{name}",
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
''')

# ---- 9. main reordering: report built after metadata binding ----
rep('''        graph, table = validate_calls(funcs)
        report = build_report(funcs, graph)
        descriptor = None
        if parser.saw_mcall:''',
'''        check_eligibility(funcs, parser.has_import)
        graph, table = validate_calls(funcs)
        descriptor = None
        if parser.saw_mcall:''')
rep('''            check_metadata(descriptor, parser.saw_mcall)''',
'''            check_metadata(descriptor, parser.saw_mcall)
        report = build_report(funcs, graph, descriptor)''')

open(SRC, "w", encoding="utf-8", newline="\n").write(t)
print(f"transformed compiler skeleton: {orig_len} -> {len(t)} bytes")
print("note: emit_ir/emit_managed spans are replaced by a second pass script" if "emit_ir" in t else "emit spans pending")
