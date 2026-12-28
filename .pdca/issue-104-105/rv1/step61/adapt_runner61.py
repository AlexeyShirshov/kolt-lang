#!/usr/bin/env python3
"""Adapt run_step31 copy to run_step61: step61 paths, faultdiag fixture/host,
two faultdiag runs (31061, caught-threw) + two plain fault regressions
(31031) + after/fastcompleted/obtain on the same library, predicate modes
fault|faultdiag|after, sensitivity on faultdiag, step31 preservation pins."""
import hashlib, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step61/run_step61.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
def repall(old,new,expected):
    global t
    c=t.count(old); assert c==expected,(c,expected,old[:160]); t=t.replace(old,new)
# docstring
newdoc = '''"""Step 61 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (coroutine pre-lowering with the single
synchronized claim protocol + step-31 fault branch in the resume
segment, compiler/bridge unchanged) -> legacy LLVM 14 coroutine
lowering -> native object -> native bridge -> managed adapter ->
real CLR Task<int> awaited from generated code. After the proven
yield acknowledgement the SAME task is faulted with
InteropProbe.BadMessageException (mode=faultdiag): its Message getter
actually throws a second exception on the async callback path, and
the host's protected extraction must still deliver exactly one
native fault (kind=2, code=31061) for the original task with no
result extraction and no managed unwinding through the C ABI.
Plain fault (31031) and after-success regressions run on the same
library; fastcompleted/obtain are controls; integer slice and
unsupported probes as in step 31. Exit 0 iff every required run
behaved as above.
"""'''
t2,n = re.subn(r'"""Step 31 runner:.*?"""', newdoc, t, count=1, flags=re.S)
assert n==1; t=t2
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step31"','STEP = WT + "/.pdca/issue-104-105/rv1/step61"')
rep('PREDICATE = STEP + "/fault_predicate31.py"','PREDICATE = STEP + "/diag_predicate61.py"')
rep('STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"',
    'STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"\nSTEP31 = WT + "/.pdca/issue-104-105/rv1/step31"')
repall("plan-step31-boundary.md","plan-step61-boundary.md",2)
repall("Step31Inspector","Step61Inspector",2)
# step31 pins
rep('''STEP24_PINS = {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
    "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
}''',
'''STEP24_PINS = {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
    "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
}
STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
}''')
rep('''("step24-pin", STEP24, STEP24_PINS)]:''',
    '''("step24-pin", STEP24, STEP24_PINS),
                              ("step31-pin", STEP31, STEP31_PINS)]:''')
# fixtures
rep('("fault", "fixture-fault")]','("faultdiag", "fixture-faultdiag")]')
repall('("completed", "pending", "fault")','("completed", "pending", "faultdiag")',5)
# fault order function with mode
old_fn = """def fault_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=fault", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])"""
new_fn = """def fault_order_ok(out, mode="fault"):
    marks = [
        f"SUPERVISOR_START mode={mode}", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"]
    if mode == "faultdiag":
        i = marks.index("TASK_FAULT_EXTRACT ")
        marks.insert(i, "DIAG_MESSAGE_GETTER_ATTEMPT ")
    return _ordered(out, marks)"""
rep(old_fn,new_fn)
# canonical faultdiag + faultreg loops: replace the original fault loop block
old_loop_start = """    for label, seed in [("seed7-run1", "7"), ("seed7-run2", "7"),
                        ("seed0", "0"), ("seed10", "10")]:"""
assert old_loop_start in t
i0=t.index(old_loop_start)
i1=t.index('    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:', i0)
new_loops = '''    for label, seed, logname in [("seed7-run1", "7", "run-faultdiag-001.log"),
                                 ("seed7-run2", "7", "run-faultdiag-002.log"),
                                 ("seed0", "0", "run-faultdiag-seed0.log")]:
        rc, out, _ = run([FAULT_HOST, "faultdiag", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultdiag run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31061 origin=1 (ack proven before FaultPendingBadMessage on the same task; Message getter throws on the async path and is caught protected)\\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out, "faultdiag")
        ok_loop = loop_progress_pending(out)
        summary.append((f"faultdiag-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \\
                or "faultKind=2" not in rl or "faultCode=31061" not in rl or "origin=1" not in rl \\
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \\
                or "bridgeResult=0" not in rl or "faultMessageDiag=caught-threw" not in rl \\
                or "faultSecondType=System.InvalidOperationException" not in rl \\
                or "faultSecondMessage=second-exception-from-Message-getter-step61-diag" not in rl \\
                or out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1 \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultdiag-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([FAULT_HOST, "fault", LIB, seed],
                         f"run-faultreg-{label}.log", timeout=60,
                         env=ENV_DOTNET,
                         extra=f"plain fault regression (same executable/library) faultreg-{label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31031 origin=1\\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out, "fault")
        ok_loop = loop_progress_pending(out)
        summary.append((f"faultreg-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \\
                or "faultKind=2" not in rl or "faultCode=31031" not in rl or "origin=1" not in rl \\
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \\
                or "bridgeResult=0" not in rl or "DIAG_MESSAGE_GETTER_ATTEMPT" in out \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultreg-{label}")
'''
t=t[:i0]+new_loops+t[i1:]
# summary note
rep('''    fh.write("note: fault order = ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN (acked=1) < loop dispatch x3 "
             "(Pending) < HOST_FAULTING_GATE/HOST_FAULT_GATE_DONE (same task Faulted) < continuation < claim stage6 origin=1 "
             "< probe_after < TASK_FAULT_EXTRACT (fixture InvalidOperationException -> 31031) < stage2/3 < reprobe stage9 "
             "< destroys < token release < retired stage10 x2 < RESULT. after regression = same order with CompletePending "
             "and result extraction (faultKind=0). fastcompleted/obtain controls have no probes/fault queries and earn no "
             "fault or handoff credit; no migration credit is claimed for any step-31 run.\\n")''',
    '''    fh.write("note: faultdiag runs = fault order with DIAG_MESSAGE_GETTER_ATTEMPT between probe_after and "
             "TASK_FAULT_EXTRACT (BadMessageException, caught-threw, code 31061); plain faultreg runs = step31 order "
             "(InvalidOperationException -> 31031, no getter attempt). after regression = CompletePending order "
             "(faultKind=0). fastcompleted/obtain controls earn no fault credit; no migration credit is claimed.\\n")''')
# predicate receipts
old_pred = """for tag, mode, logname, expect_rc in [
    ("fault-001", "fault", "run-fault-001.log", 0),
    ("fault-seed0", "fault", "run-fault-seed0.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("fault-on-after", "fault", "run-after-seed7.log", 1),
    ("after-on-fault", "after", "run-fault-001.log", 1),
    ("fault-on-fastcompleted", "fault", "run-fastcompleted-001.log", 1),
    ("fault-on-obtain", "fault", "run-obtain-001.log", 1),
]:"""
new_pred = """for tag, mode, logname, expect_rc in [
    ("faultdiag-001", "faultdiag", "run-faultdiag-001.log", 0),
    ("faultdiag-seed0", "faultdiag", "run-faultdiag-seed0.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("faultdiag-on-fault", "faultdiag", "run-faultreg-seed7.log", 1),
    ("fault-on-faultdiag", "fault", "run-faultdiag-001.log", 1),
    ("faultdiag-on-after", "faultdiag", "run-after-seed7.log", 1),
    ("after-on-faultdiag", "after", "run-faultdiag-001.log", 1),
    ("faultdiag-on-fastcompleted", "faultdiag", "run-fastcompleted-001.log", 1),
    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
]:"""
rep(old_pred,new_pred)
rep('''    fh.write("note: fault traces accepted (exit 0) under fault; after trace accepted under after; cross-mode traces "
             "and fastcompleted/obtain controls rejected (exit 1) -- the after trace prints result=42 and the fault "
             "trace prints faultKind=2, so acceptance cannot be an artifact of either value alone.\\n")''',
    '''    fh.write("note: faultdiag traces accepted (exit 0) only under faultdiag; plain fault trace only under fault; "
             "after trace only under after; all other cross-mode traces and fastcompleted/obtain controls rejected "
             "(exit 1) -- acceptance cannot be an artifact of the shared fault sentinel alone.\\n")''')
# sensitivity on faultdiag
rep('    expected = "RESULT=OK " if mode == "fault" else "RESULT=OK_NO_CALL "',
    '    expected = "RESULT=OK " if mode in ("fault", "faultdiag") else "RESULT=OK_NO_CALL "')
rep('    if mode == "fault" and f"result={FAULT_RESULT}" not in (out or ""):',
    '    if mode in ("fault", "faultdiag") and f"result={FAULT_RESULT}" not in (out or ""):')
rep('sens_call_out = sens_variant("call", CALL_SRC, "fault")',
    'sens_call_out = sens_variant("call", CALL_SRC, "faultdiag")')
# artifact manifest
rep('("fixture_fault_dll", FIXTURE_DLL["fault"]),','("fixture_faultdiag_dll", FIXTURE_DLL["faultdiag"]),')
rep('"fixture-fault-out",','"fixture-faultdiag-out",')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"runner adapted sha256={sha(P)}")
