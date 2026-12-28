#!/usr/bin/env python3
"""Adapt run_step61 copy to run_step62: step62 paths/predicate/inspector,
three faultbefore runs (31061, deferred stage4 before ack, origin=2) +
faultdiag/plain-fault/after regressions on the same library,
fastcompleted/obtain controls, predicate modes incl. faultbefore,
sensitivity on faultbefore, step31+step61 preservation pins."""
import hashlib, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step62/run_step62.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
def repall(old,new,expected):
    global t
    c=t.count(old); assert c==expected,(c,expected,old[:160]); t=t.replace(old,new)
newdoc = '''"""Step 62 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (coroutine pre-lowering with the single
synchronized claim protocol + step-31 fault branch in the resume
segment, compiler/bridge byte-identical to accepted steps 31/61) ->
legacy LLVM 14 coroutine lowering -> native object -> native bridge ->
managed adapter -> real CLR Task<int> awaited from generated code.
Credited ordering (mode=faultbefore): after native ramp return but
BEFORE yield acknowledgement the SAME task is faulted with
InteropProbe.BadMessageException; its CLR continuation publishes the
outcome through the native C ABI trampoline (stage=4 deferred,
ack=0/claim=0/resume=0, no extraction yet); only then yield ack claims
(origin=2) and resumes the same frame on thread A, where the
protected Message read actually throws, is caught, and exactly one
terminal native fault (kind=2, code=31061) is delivered with no result
extraction and no managed unwinding through the C ABI.
faultdiag/plain-fault/after regressions run on the same library;
fastcompleted/obtain are controls; integer slice and unsupported
probes as in step 31/61. Exit 0 iff every required run behaved as above.
"""'''
t2,n = re.subn(r'"""Step 61 runner:.*?"""', newdoc, t, count=1, flags=re.S)
assert n==1; t=t2
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step61"','STEP = WT + "/.pdca/issue-104-105/rv1/step62"')
rep('PREDICATE = STEP + "/diag_predicate61.py"','PREDICATE = STEP + "/earlyfault_predicate62.py"')
repall("plan-step61-boundary.md","plan-step62-boundary.md",2)
repall("Step61Inspector","Step62Inspector",2)
# step61 var + pins
rep('STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"',
    'STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"\nSTEP61 = WT + "/.pdca/issue-104-105/rv1/step61"')
rep('''STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
}''',
    '''STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
}
STEP61_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step61.md": "e57213bb52ad3ecf1e4347c2a9ea593666d0edfd14deb3af17872638f7da5379",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d",
    "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
    "diag_predicate61.py": "c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec",
    "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
}''')
rep('''("step31-pin", STEP31, STEP31_PINS)]:''',
    '''("step31-pin", STEP31, STEP31_PINS),
                              ("step61-pin", STEP61, STEP61_PINS)]:''')
# early order function after after_order_ok function (insert before canonical build comment)
rep('# --- canonical fault build + runs ----------------------------------------------',
    '''def faultbefore_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=faultbefore", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_FAULTING_GATE_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
        "HOST_FAULT_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical fault build + runs ----------------------------------------------''')
# credited faultbefore runs inserted before faultdiag loop
old_loop = '''    for label, seed, logname in [("seed7-run1", "7", "run-faultdiag-001.log"),'''
new_loop = '''    for label, seed, logname in [("seed7-run1", "7", "run-faultbefore-001.log"),
                                 ("seed7-run2", "7", "run-faultbefore-002.log"),
                                 ("seed0", "0", "run-faultbefore-seed0.log")]:
        rc, out, _ = run([FAULT_HOST, "faultbefore", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultbefore run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31061 origin=2 deferredBeforeAck=1 (FAULT published after ramp return before yield ack via stage4 deferred; ack claim then resumes same frame; Message getter throws after ack and is caught protected)\\n")
        rl = result_line_of(out)
        ok_order = faultbefore_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"faultbefore-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \\
                or "faultKind=2" not in rl or "faultCode=31061" not in rl or "origin=2" not in rl \\
                or "earlyFault=1" not in rl or "deferredBeforeAck=1" not in rl \\
                or "continuationResult=-2147483647" not in rl or "ack_result=-987654321" not in rl \\
                or "loopDispatched=0" not in rl \\
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \\
                or "bridgeResult=0" not in rl or "faultMessageDiag=caught-threw" not in rl \\
                or "faultSecondType=System.InvalidOperationException" not in rl \\
                or "faultSecondMessage=second-exception-from-Message-getter-step61-diag" not in rl \\
                or out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1 \\
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0 \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultbefore-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-faultdiag-001.log"),'''
rep(old_loop, new_loop)
# summary note
rep('''    fh.write("note: faultdiag runs = fault order with DIAG_MESSAGE_GETTER_ATTEMPT between probe_after and "
             "TASK_FAULT_EXTRACT (BadMessageException, caught-threw, code 31061); plain faultreg runs = step31 order "
             "(InvalidOperationException -> 31031, no getter attempt). after regression = CompletePending order "
             "(faultKind=0). fastcompleted/obtain controls earn no fault credit; no migration credit is claimed.\\n")''',
    '''    fh.write("note: faultbefore runs (credited) = ramp return -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted "
             "-> continuation stage1/stage4 deferred (ack=0 claim=0 resume=0, no extraction) -> "
             "HOST_DEFERRED_OBSERVED_BEFORE_ACK -> ack stage11/stage6 origin=2 -> probe_after on A -> "
             "DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> ack returns fault. "
             "faultdiag runs = accepted step61 after-ordering regression (origin=1); plain faultreg = step31 order "
             "(31031, no getter attempt). after regression = CompletePending order (faultKind=0). "
             "fastcompleted/obtain controls earn no fault credit; no migration credit is claimed.\\n")''')
# predicate receipts
old_pred_start = '''for tag, mode, logname, expect_rc in [
    ("faultdiag-001", "faultdiag", "run-faultdiag-001.log", 0),'''
assert old_pred_start in t
i0=t.index(old_pred_start)
i1=t.index(']:', i0)+3
new_pred = '''for tag, mode, logname, expect_rc in [
    ("faultbefore-001", "faultbefore", "run-faultbefore-001.log", 0),
    ("faultbefore-seed0", "faultbefore", "run-faultbefore-seed0.log", 0),
    ("faultdiag-001", "faultdiag", "run-faultdiag-001.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("faultbefore-on-faultdiag", "faultbefore", "run-faultdiag-001.log", 1),
    ("faultdiag-on-faultbefore", "faultdiag", "run-faultbefore-001.log", 1),
    ("faultbefore-on-after", "faultbefore", "run-after-seed7.log", 1),
    ("faultdiag-on-fault", "faultdiag", "run-faultreg-seed7.log", 1),
    ("fault-on-faultdiag", "fault", "run-faultdiag-001.log", 1),
    ("faultdiag-on-after", "faultdiag", "run-after-seed7.log", 1),
    ("after-on-faultdiag", "after", "run-faultdiag-001.log", 1),
    ("faultdiag-on-fastcompleted", "faultdiag", "run-fastcompleted-001.log", 1),
    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
]:'''
t=t[:i0]+new_pred+"\n"+t[i1:]
rep('''    fh.write("note: faultdiag traces accepted (exit 0) only under faultdiag; plain fault trace only under fault; "
             "after trace only under after; all other cross-mode traces and fastcompleted/obtain controls rejected "
             "(exit 1) -- acceptance cannot be an artifact of the shared fault sentinel alone.\\n")''',
    '''    fh.write("note: faultbefore traces accepted (exit 0) only under faultbefore; faultdiag traces only under faultdiag; "
             "plain fault trace only under fault; after trace only under after; all other cross-mode traces and "
             "fastcompleted/obtain controls rejected (exit 1) -- acceptance cannot be an artifact of the shared "
             "fault sentinel alone, and after/faultbefore orderings are distinguished by stage4/stage5 and origin.\\n")''')
# sensitivity on faultbefore
rep('    expected = "RESULT=OK " if mode in ("fault", "faultdiag") else "RESULT=OK_NO_CALL "',
    '    expected = "RESULT=OK " if mode in ("fault", "faultdiag", "faultbefore") else "RESULT=OK_NO_CALL "')
rep('    if mode in ("fault", "faultdiag") and f"result={FAULT_RESULT}" not in (out or ""):',
    '    if mode in ("fault", "faultdiag", "faultbefore") and f"result={FAULT_RESULT}" not in (out or ""):')
rep('sens_call_out = sens_variant("call", CALL_SRC, "faultdiag")',
    'sens_call_out = sens_variant("call", CALL_SRC, "faultbefore")')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"runner adapted sha256={sha(P)}")
