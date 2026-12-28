#!/usr/bin/env python3
"""Adapt verify_step67.py (copy of step66 verifier) to step67: HEAD/PLAN,
step66 pins (incl. step66 host/predicate/runner/verifier), cancelinline
metadata + fixture checks, host inline-gate checks, new section 4d for
the credited cancelinline runs (step66 cancelbefore section retained as
regression), summary/sensitivity counts for the new runner."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step67/verify_step67.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
t=t.replace("step66", "step67")
t=t.replace("Step 66", "Step 67")
rep('HEAD_EXPECTED = "62a382e34a12277bc9cb7db3db72636b308337cc"',
    'HEAD_EXPECTED = "fe57954d0e035feb68ee924eb078132fcbfe22a4"')
rep('PLAN_SHA = "1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb"',
    'PLAN_SHA = "e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c"')
rep("# 4c. cancelbefore runs (credited, step 66: Canceled published after ramp return, before ack)",
    "# 4c. cancelbefore runs (step 66 regression, retained: Canceled published after ramp return, before ack)")
# step66 pins (inserted after global step66->step67 replace, explicit step66 paths)
rep('    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {',
    '''    "step66": (WT + "/.pdca/issue-104-105/rv1/step66", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step66.md": "81ad68263913728bd32a5686a122ee136231d9b5f0d4622ed29a0532dbe12d2a",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
        "earlycancel_predicate66.py": "3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49",
        "run_step66.py": "eaadfb3d0193df46f23e18b7c14366830f4521c5ff59e3bc587dc25f05935464",
        "verify_step66.py": "fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262",
    }),
    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {''')
# metadata: cancelinline entry
rep('                     ("cancel", "metadata-inspector-cancel.log"),',
    '                     ("cancel", "metadata-inspector-cancel.log"),\n                     ("cancelinline", "metadata-inspector-cancelinline.log"),')
# fixture-cancelinline checks after fixture-cancel-no-result-access
rep('check("fixture-cancel-no-result-access", ".Result" not in cancel_fixture)',
    '''check("fixture-cancel-no-result-access", ".Result" not in cancel_fixture)
inline_fixture = read(STEP + "/fixture-cancelinline/Reader.cs")
check("fixture-cancelinline-request", "RequestCancelPending" in inline_fixture
      and "cts.Cancel()" in inline_fixture
      and "TrySetCanceled(cts.Token)" in inline_fixture
      and "IsCanceled" in inline_fixture
      and "new TaskCompletionSource<int>()" in inline_fixture
      and "TaskCreationOptions.RunContinuationsAsynchronously" not in inline_fixture)
check("fixture-cancelinline-readasync-decl", "public static Task<int> ReadAsync()" in inline_fixture)
check("fixture-cancelinline-no-result-access", ".Result" not in inline_fixture)''')
# host cancelMode expectation string updated for inlineCancel
rep('and "bool cancelMig" in host and "cancelMode = mode == \\"cancel\\" || cancelMig || earlyCancel" in host',
    'and "bool cancelMig" in host and "cancelMode = mode == \\"cancel\\" || cancelMig || earlyCancel || inlineCancel" in host')
# host-cancelinline check after cancelbefore check
rep('      and "expectedOrigin = 2" in host)',
    '''      and "expectedOrigin = 2" in host)
check("host-cancelinline-mode-and-gate", 'm == "cancelinline"' in host
      and "bool inlineCancel" in host and "REGISTER_INLINE_GATE_BEFORE" in host
      and "REGISTER_INLINE_GATE_DONE" in host and "HOST_DEFERRED_OBSERVED_INLINE" in host
      and "inline continuation osTid=" in host and "cancelinline deferred outcome/acked/claim/resume" in host
      and "cancelinline probe_after tid=" in host
      and "inlineCancel={(inlineCancel ? 1 : 0)}" in host and "inlineAlready={(inlineCancel ? 1 : 0)}" in host
      and "inlineGateRet={_inlineGateRet}" in host)''')
# section 4d cancelinline before section 5
sec4d = '''# 4d. cancelinline runs (credited, step 67: Canceled inside the still-unreturned registration call)
INLINE_CANCEL_ORDER = ["SUPERVISOR_START mode=cancelinline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
             "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
             "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_DEFERRED_OBSERVED_INLINE",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
             "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancelinline-001.log", "run-cancelinline-002.log", "run-cancelinline-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, INLINE_CANCEL_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gateb = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_BEFORE")), "")
    gated = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_DONE")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE")), "")
    yieldobs = next((ln for ln in out.splitlines() if ln.startswith("HOST_YIELD_OBSERVED")), "")
    regmark = next((ln for ln in out.splitlines() if ln.startswith("CONTINUATION_REGISTERED")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancelinline-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancelinline"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "inlineCancel") == "1" and fld(rl, "inlineAlready") == "1"
          and fld(rl, "inlineGateRet") == "1" and fld(rl, "earlyCancel") == "0"
          and fld(rl, "deferredBeforeAck") == "0"
          and fld(rl, "continuationResult") == "-2147483647" and fld(rl, "ack_result") == CANCEL_RESULT
          and fld(ackret, "acked") == "1" and fld(ackret, "outcome") == "1" and fld(ackret, "claim") == "1"
          and fld(rl, "loopDispatched") == "0"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "retiredClaim") == "1"
          and "trampoline_result=-2147483647" in out
          and fld(rl, "cancelExtractOsTid") == fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid"), rl[:240])
    check(f"{name}-cancelinline-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(ce, "osTid") == fld(rl, "afterTid")
          and fld(ce, "handle") == fld(cont, "handle")
          and fld(ce, "taskId") == fld(cont, "taskId"))
    check(f"{name}-inline-pending-to-canceled-same-task",
          fld(gateb, "taskCompletedBeforeGate") == "False"
          and fld(gateb, "taskStatusBeforeGate") == "WaitingForActivation"
          and fld(gated, "gateRet") == "1" and fld(gated, "taskCompletedAfterGate") == "True"
          and fld(gated, "taskStatusAfterGate") == "Canceled"
          and fld(gateb, "handle") == fld(cont, "handle") == fld(gated, "handle")
          and fld(gateb, "taskId") == fld(cont, "taskId") == fld(gated, "taskId")
          and fld(gateb, "token") == fld(cont, "token") == fld(gated, "token")
          and fld(gateb, "osTid") == fld(a_enter, "osTid") == fld(gated, "osTid")
          and fld(cont, "antecedentStatus") == "Canceled"
          and fld(regmark, "antecedentCompleted") == "True"
          and fld(regmark, "continuationEnterSoFar") == "1"
          and out.find("BRIDGE_ENTER op=register_continuation") < out.find("REGISTER_INLINE_GATE_BEFORE")
          < out.find("REGISTER_INLINE_GATE_DONE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("RESUME_TRACE stage=4 ") < out.find("CONTINUATION_REGISTERED")
          < out.find("BRIDGE_EXIT op=register_continuation"))
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "inlineAlready") == "True" and fld(dob, "inlineGateRet") == "1"
          and fld(dob, "outcome") == "1" and fld(dob, "acked") == "0"
          and fld(dob, "claim") == "0" and fld(dob, "resume_count") == "0"
          and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "cancelExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "bridgeCancelCode") == "0"
          and fld(dob, "bridgeIsCanceled") == "0" and fld(dob, "bridgeRelease") == "0"
          and fld(dob, "antecedentStatus") == "Canceled"
          and fld(dob, "continuationOsTid") == fld(a_enter, "osTid")
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0"
          and fld(s4, "osTid") == fld(a_enter, "osTid")
          and fld(yieldobs, "taskState") == "Completed" and fld(yieldobs, "outcome") == "1"
          and fld(yieldobs, "acked") == "0"
          and out.count("HOST_CANCEL_REQUESTING_BEFORE_ACK") == 0
          and out.count("HOST_CANCEL_GATE_DONE_BEFORE_ACK") == 0
          and out.count("HOST_DEFERRED_OBSERVED_BEFORE_ACK") == 0
          and out.find("HOST_YIELD_ACK") < out.find("CORO_PROBE_AFTER ")
          and out.find("HOST_YIELD_ACK") < out.find("TASK_CANCEL_EXTRACT "))
    check(f"{name}-registrationthread-resume",
          fld(b, "tid") == fld(a_enter, "osTid") == fld(rl, "aTid") == fld(rl, "beforeTid")
          and fld(a, "tid") == fld(rl, "afterTid") == fld(b, "tid")
          and fld(cont, "osTid") == fld(a, "tid")
          and fld(a, "distinct") == "0" and fld(b, "match_a") == "1"
          and fld(a, "a_alive") == "1" and fld(rl, "aAliveAtAfter") == "1"
          and fld(rl, "aAliveAtContinuationEnter") == "1"
          and fld(s6, "osTid") == fld(a, "tid") and fld(s6, "origin") == "2"
          and fld(b, "token") == fld(a, "token") == fld(cont, "token") == fld(s6, "token")
          and fld(b, "childframe") == fld(a, "childframe")
          and fld(b, "seq") == "1" and fld(a, "seq") == "1"
          and "CHECK_PASS inline continuation osTid=" in out
          and "CHECK_PASS cancelinline probe_after tid=" in out)
    check(f"{name}-inline-outcome-release-only-after-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1
          and out.find("HOST_DEFERRED_OBSERVED_INLINE") < canc_i)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "resume_count") == "1"
          and out.count("LOOP_PROGRESS") == 0)

'''
rep("# 5. success regression + controls", sec4d + "# 5. success regression + controls")
# summaries
rep('cancel_summary = read(LOGS + "/earlycancel-summary.log")',
    'cancel_summary = read(LOGS + "/inlinecancel-summary.log")')
rep('''check("cancel-summary-runs", cancel_summary.count("run=cancelbefore-") == 3''',
    '''check("cancel-summary-runs", cancel_summary.count("run=cancelinline-") == 3
      and cancel_summary.count("run=cancelbefore-") == 3''')
rep('reg = read(LOGS + "/regression-earlycancel-summary.log")',
    'reg = read(LOGS + "/regression-inlinecancel-summary.log")')
rep('''check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 23
      and reg.count("exit=0 expected_exit=0") == 7)''',
    '''check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 34
      and reg.count("exit=0 expected_exit=0") == 9)''')
rep('''      and "earlyCancel=1 deferredBeforeAck=1" in sens''',
    '''      and "earlyCancel=0 deferredBeforeAck=0 inlineCancel=1 inlineAlready=1 inlineGateRet=1" in sens''')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"verifier adapted sha256={sha(P)}")
assert "cancelinline" in t and "INLINE_CANCEL_ORDER" in t
print("adapt_verify67 PASS")
