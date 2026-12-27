#!/usr/bin/env python3
"""Adapt the pristine step35 runner copy to step36: rename paths/pins,
add STEP35 pins (hashes computed from the accepted step35 tree), add
own-resume / own-teardown order predicates and runs, extend predicate
receipts. Functional edits only; the step35 copy is the base."""
import hashlib, os, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S35=WT+"/.pdca/issue-104-105/rv1/step35"
P=WT+"/.pdca/issue-104-105/rv1/step36/run_step36.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
def repall(old,new):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new)
repall("/rv1/step35", "/rv1/step36")
repall("kolt_gc_native.py", "kolt_own_native.py")
repall("gc_predicate35.py", "own_predicate36.py")
repall("gcawait", "ownawait")
repall("Step35Inspector", "Step36Inspector")
repall("plan-step35-boundary.md", "plan-step36-boundary.md")
repall("gc-summary.log", "own-summary.log")
# STEP35 pins computed from accepted tree
pins = {
    "compiler/kolt_gc_native.py": sha(S35+"/compiler/kolt_gc_native.py"),
    "observation-step35.md": sha(S35+"/observation-step35.md"),
    "bridge/bridge.c": sha(S35+"/bridge/bridge.c"),
    "host/Program.cs": sha(S35+"/host/Program.cs"),
    "fixture-cancel/Reader.cs": sha(S35+"/fixture-cancel/Reader.cs"),
}
pin_lines = "\n".join(f'    "{k}": "{v}",' for k,v in pins.items())
step35_block = 'STEP35 = WT + "/.pdca/issue-104-105/rv1/step35"\n'
rep('STEP34 = WT + "/.pdca/issue-104-105/rv1/step34"\n',
    step35_block + 'STEP34 = WT + "/.pdca/issue-104-105/rv1/step34"\n')
rep("STEP34_PINS = {",
    "STEP35_PINS = {\n"+pin_lines+"\n}\nSTEP34_PINS = {")
rep('for label, base, pins in [("step34-pin", STEP34, STEP34_PINS),',
    'for label, base, pins in [("step35-pin", STEP35, STEP35_PINS), ("step34-pin", STEP34, STEP34_PINS),')
# own order predicates after gc_order_ok definition
own_orders = '''

def own_resume_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=own-resume", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_HELD",
        "OWNERSHIP_TEARDOWN_WAIT_ENTER", "OWN_RESUME_INSIDE_RELEASED",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
        "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def own_teardown_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=own-teardown", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
        "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
        "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
        "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
        "OWN_CALLBACK_ATTEMPT_RELEASED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
        "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
        "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"])
'''
anchor = '\n\ndef _fld(line, key):'
rep(anchor, own_orders + anchor)
# own runs before late runs loop
own_runs = '''    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "own-resume", LIB, seed],
                         f"run-own-resume-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"own-resume (callback wins) run {label} seed={seed} mode=own-resume expected {expected} ownTeardownRet=2 ownershipStateAfterResume=3 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches, teardown attempt thread entered before the gate; the same Task then completes and the actual CLR continuation acquires bridge ownership OPEN->RESUME_HELD and holds inside the resumed frame (OWN_RESUME_INSIDE) while the teardown close is told RESUME_HELD and waits on the bridge condition; exactly one direct resume of the same frame returns seed+35, generated release HELD->DONE wakes teardown, teardown joins deferred before loop-owner cleanup; checked independently by own_predicate36.py receipts)")
        rl = result_line_of(out)
        ok_order = own_resume_order_ok(out)
        own_begin = next((ln for ln in out.splitlines() if ln.startswith("HOST_OWN_BEGIN")), "")
        ident_line = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_IDENTITY")), "")
        summary.append((f"own-resume-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \\
                or "mode=own-resume" not in rl or "ownTeardownRet=2" not in rl \\
                or "ownTeardownJoined=True" not in rl or "ownershipStateAfterResume=3" not in rl \\
                or "claim=1" not in rl or "resume_count=1" not in rl or "origin=1" not in rl \\
                or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \\
                or "retiredResume=-2147483648" not in rl or "resultExtracts=1" not in rl \\
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \\
                or out.count("OWNERSHIP_RESUME_ACQUIRED") != 1 or out.count("OWNERSHIP_TEARDOWN_HELD") != 1 \\
                or out.count("OWNERSHIP_TEARDOWN_WAIT_ENTER") != 1 or out.count("OWNERSHIP_TEARDOWN_WAIT_RETURNED") != 1 \\
                or out.count("OWNERSHIP_RESUME_RELEASED") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 0 \\
                or out.count("RESUME_TRACE stage=12 ") != 0 or out.count("HOST_OWN_DESTROY_") != 0 \\
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CORO_PROBE_AFTER ") != 1 \\
                or out.count("TASK_RESULT_EXTRACT ") != 1 \\
                or "OWN_RESUME_INSIDE_ENTER" not in out or "OWN_TEARDOWN_ATTEMPT_ENTER" not in out \\
                or _fld(ident_line, "antecedentTaskObjectId") != _fld(own_begin, "taskObjectId") \\
                or "HOST_RELEASE_PROBE" not in out or "liveRoots=0" not in out \\
                or not (out.find("OWNERSHIP_RESUME_ACQUIRED") < out.find("OWNERSHIP_TEARDOWN_HELD") < out.find("OWNERSHIP_RESUME_RELEASED") < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED") < out.find("HOST_DESTROY_CHILD ")):
            failures.append(f"run-own-resume-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "own-teardown", LIB, seed],
                         f"run-own-teardown-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"own-teardown (teardown wins) run {label} seed={seed} mode=own-teardown expected result=none_closed trampolineResult=-2147483648 claim=0 ownershipState=2 ownTeardownRet=1 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches, teardown attempt thread entered before the gate; the same Task then completes and the actual CLR continuation enters and holds before the trampoline (OWN_CALLBACK_ATTEMPT_ENTER) while the teardown close wins OPEN->TEARDOWN_CLOSED in the bridge gate; loop owner A destroys/releases exactly once and only then releases the continuation, whose trampoline entry is refused stage12 before any freed-state access: no resume/second outcome/repeat destroy; checked independently by own_predicate36.py receipts)")
        rl = result_line_of(out)
        ok_order = own_teardown_order_ok(out)
        own_begin_td = next((ln for ln in out.splitlines() if ln.startswith("HOST_OWN_BEGIN")), "")
        ident_td = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_IDENTITY")), "")
        summary.append((f"own-teardown-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=none_closed" not in rl \\
                or "trampolineResult=-2147483648" not in rl or "mode=own-teardown" not in rl or "claim=0" not in rl \\
                or "resume_count=0" not in rl or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \\
                or "handleRelease=1/0" not in rl or "retiredClaim=0" not in rl or "ownershipState=2" not in rl \\
                or "ownTeardownRet=1" not in rl or "ownTeardownJoined=True" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeRelease=0" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "bridgeIsCanceled=0" not in rl or "sameTaskObject=True" not in rl \\
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \\
                or out.count("RESUME_TRACE stage=12 ") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 1 \\
                or out.count("OWNERSHIP_RESUME_REFUSED_CLOSED") != 1 or out.count("OWNERSHIP_RESUME_ACQUIRED") != 0 \\
                or out.count("RESUME_TRACE stage=6") != 0 or out.count("RESUME_TRACE stage=1 ") != 0 \\
                or out.count("CORO_PROBE_AFTER ") != 0 or out.count("TASK_RESULT_EXTRACT") != 0 \\
                or out.count("TASK_FAULT_EXTRACT") != 0 or out.count("TASK_CANCEL_EXTRACT") != 0 \\
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CLR_CONTINUATION_RETIRED") != 1 \\
                or out.count("HOST_OWN_DESTROY_CHILD") != 1 or out.count("HOST_OWN_DESTROY_PARENT") != 1 \\
                or out.count("HOST_DESTROY_CHILD ") != 0 or out.count("HOST_DESTROY_PARENT ") != 0 \\
                or "HOST_TRAMPOLINE_REPROBE" in out or "HOST_RETIRED_PROBE" in out \\
                or "OWN_CALLBACK_ATTEMPT_ENTER" not in out or "OWN_RESUME_INSIDE" in out \\
                or _fld(ident_td, "antecedentTaskObjectId") != _fld(own_begin_td, "taskObjectId") \\
                or "antecedentStatus=RanToCompletion" not in out:
            failures.append(f"run-own-teardown-{label}")
'''
late_anchor = '''    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],'''
rep(late_anchor, own_runs + late_anchor)
# predicate receipts: add own cases
rep('    ("late-on-gc", "late", "run-gc-seed7.log", 1),',
    '''    ("late-on-gc", "late", "run-gc-seed7.log", 1),
    ("own-resume-seed7", "own-resume", "run-own-resume-seed7.log", 0),
    ("own-resume-seed0", "own-resume", "run-own-resume-seed0.log", 0),
    ("own-teardown-seed7", "own-teardown", "run-own-teardown-seed7.log", 0),
    ("own-teardown-seed0", "own-teardown", "run-own-teardown-seed0.log", 0),
    ("own-resume-on-own-teardown", "own-resume", "run-own-teardown-seed7.log", 1),
    ("own-teardown-on-own-resume", "own-teardown", "run-own-resume-seed7.log", 1),
    ("own-teardown-on-late", "own-teardown", "run-late-seed7.log", 1),
    ("own-teardown-on-after", "own-teardown", "run-after-seed7.log", 1),
    ("after-on-own-teardown", "after", "run-own-teardown-seed7.log", 1),
    ("gc-on-own-resume", "gc", "run-own-resume-seed7.log", 1),
    ("own-resume-on-gc", "own-resume", "run-gc-seed7.log", 1),
    ("late-on-own-teardown", "late", "run-own-teardown-seed7.log", 1),''')
# summary header/note filename updates already replaced; fix print label
rep('print("late-summary.log: written")', 'print("own-summary.log: written")')
rep('print("regression-late-summary.log: written")', 'print("regression-own-summary.log: written")')
open(P,"w",encoding="utf-8").write(t)
print(f"adapted runner36 pins35={pins}")
