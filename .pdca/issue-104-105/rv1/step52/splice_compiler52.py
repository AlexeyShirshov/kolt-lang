#!/usr/bin/env python3
"""Splice Step 52 outcome-ABI emission into successor compiler (copy of Step 49)."""
import os
STEP = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step52"
COMP = STEP + "/compiler/kolt_outcome_native.py"
src = open(COMP, encoding="utf-8").read()

def must(old, new, cnt=1):
    global src
    assert src.count(old) >= cnt, old[:200]
    src = src.replace(old, new, cnt)

# docstring: replace whole triple-quoted header
i0 = src.index('"""')
i1 = src.index('"""', i0 + 3) + 3
new_doc = '''"""Isolated Step 52 compiler: eligibility rule 105-S4 (unchanged from
Step 48/49) applied to a two-region synchronous .kolt subset -> LLVM IR
(native region) + generated C# managed caller/adapter, with an outcome
ABI that is unambiguous over the full Int range (successor of the Step 49
compiler; the Step 49 compiler and its payload-sentinel ABI are preserved
unchanged in step49/).

OUTCOME ABI (the Step 52 change). Former Steps 47/49 encoded callback-fault
and missing-callback as particular payload Int values returned in the same
channel as a successful result; such a value can coincide with a legitimate
payload. Step 52 separates the channels on BOTH boundaries:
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

Subset (Step 52 shape, checked before emission): exactly one @native kernel
and one @managed caller; the kernel contains exactly one whole-val adapter
call ``val x = SyncProbe.Adjust(...)`` and no direct native-to-native calls;
the managed caller is a single whole-return forwarding call. Eligibility
rule 105-S4 (types/regions/adapter route, see ../eligibility-rule doc in
step49) is unchanged and runs before metadata binding and shape checks.

Usage: kolt_outcome_native.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
         [--managed-out <dir>]
Exit 0 on success (outputs written only after parse, eligibility, shape,
metadata binding and call-graph validation); exit 1 on rejection;
exit 2 on usage errors.
"""'''
src = src[:i0] + new_doc + src[i1:]

must("ABI_MISSING_CALLBACK = -2147483648\nABI_CALLBACK_FAULT = -2147483647",
     "OUTCOME_SUCCESS = 0\nOUTCOME_CALLBACK_FAULT = 1\nOUTCOME_MISSING_CALLBACK = 2")

# shape check function inserted before build_report
shape_fn = '''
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


def check_step52_shape(funcs):
    natives = [f for f in funcs if f[4] == "native"]
    manageds = [f for f in funcs if f[4] == "managed"]
    if len(natives) != 1 or len(manageds) != 1:
        raise Reject("unsupported program shape: the Step 52 outcome subset "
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
                         f"SyncProbe.Adjust adapter call in the Step 52 "
                         f"outcome subset, found {len(found)}")
        for _lname, expr in stmts:
            if has_direct_call(expr):
                raise Reject(f"unsupported program shape: @native function "
                             f"{name!r} direct native calls are outside the "
                             f"Step 52 outcome subset")
        if has_direct_call(returned):
            raise Reject(f"unsupported program shape: @native function "
                         f"{name!r} direct native calls are outside the "
                         f"Step 52 outcome subset")


'''
must("\ndef build_report(", shape_fn + "def build_report(")

# report: generated name + outcome ABI field
must('"generatedManaged": f"MissingGenerated.ManagedCaller.{name}"',
     '"generatedManaged": f"OutcomeGenerated.ManagedCaller.{name}"')
must('    report = {\n        "ruleId": RULE_ID,',
     '    report = {\n        "ruleId": RULE_ID,\n        "outcomeAbi": {"success": OUTCOME_SUCCESS, "callbackFault": OUTCOME_CALLBACK_FAULT, "missingCallback": OUTCOME_MISSING_CALLBACK, "payloadChannel": "separate out-parameter on both boundaries; payload never compared with outcome codes; no successful payload value is excluded"},')

# splice emit_ir
ir_new = open(STEP + "/emit_ir52.txt", encoding="utf-8").read()
a = src.index("def emit_ir(funcs, report, basename):")
b = src.index("\ndef emit_managed(funcs, table, basename):", a)
src = src[:a] + ir_new.rstrip() + "\n" + src[b:]

# splice emit_managed
mg_new = open(STEP + "/emit_managed52.txt", encoding="utf-8").read()
a = src.index("def emit_managed(funcs, table, basename):")
b = src.index("\ndef main(argv):", a)
src = src[:a] + mg_new.rstrip() + "\n" + src[b:]

# main: usage name, csproj name, shape call
must('print("usage: kolt_missing_native.py <source.kolt> <out.ll> "',
     'print("usage: kolt_outcome_native.py <source.kolt> <out.ll> "')
src = src.replace("MissingGenerated.csproj", "OutcomeGenerated.csproj")
must("        graph, table = validate_calls(funcs)\n",
     "        graph, table = validate_calls(funcs)\n        check_step52_shape(funcs)\n")

# stale sentinel literals/names must be gone from compiler except docstring history wording (no literals kept)
for bad in ["-2147483648", "-2147483647", "ABI_MISSING_CALLBACK = ", "ABI_CALLBACK_FAULT = ",
            "libmissing", "MissingGenerated"]:
    assert bad not in src, bad
open(COMP, "w", encoding="utf-8", newline="\n").write(src)
print("spliced", COMP, os.path.getsize(COMP))
