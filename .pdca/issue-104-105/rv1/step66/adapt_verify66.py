#!/usr/bin/env python3
"""Adapt step65 verifier (pristine copy in verify_step66.py) to step 66:
step66 identity/pins (step65 added), cancelbefore host checks, a new
credited cancelbefore section (mirror of step62 faultbefore checks),
updated summary/predicate/sensitivity/compat expectations."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/verify_step66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

rep('"""Step 65 independent verifier:', '"""Step 66 independent verifier:')
rep("logs/verify-step65.log.", "logs/verify-step66.log.")
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step65"',
    'STEP = WT + "/.pdca/issue-104-105/rv1/step66"')
rep('HEAD_EXPECTED = "e82220065b1afc6f9667056ace8cd3b929a48633"',
    'HEAD_EXPECTED = "62a382e34a12277bc9cb7db3db72636b308337cc"')
rep('PLAN_SHA = "9ec6cdd1c1ab54ad0731c23f81c5f4809cb27f86176ff7649197b9a7b680f6e1"',
    'PLAN_SHA = "1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb"')
rep('check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step65-boundary.md") == PLAN_SHA)',
    'check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step66-boundary.md") == PLAN_SHA)')

rep('''    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {''',
'''    "step65": (WT + "/.pdca/issue-104-105/rv1/step65", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step65.md": "63c408641f868742e42297e0a3382002b21b168ce18b68edabf9bd7690b44155",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
        "cancelmig_predicate65.py": "82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b",
        "run_step65.py": "f74496bade22323acd4110d21de1fe56b1d6c64acec52d98d4b4b02c0530abdb",
        "verify_step65.py": "1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84",
    }),
    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {''')

rep('''check("host-cancelmig-mode-and-distinct-expect", 'm == "cancelmig"' in host
      and "bool cancelMig" in host and "cancelMode = mode == \\"cancel\\" || cancelMig" in host
      and "_cancelExtractOsTid = OsTid();" in host
      and "cancelmig probe_after tid=" in host and "cancelExtractOsTid={_cancelExtractOsTid}" in host
      and "cancelMig={(cancelMig ? 1 : 0)}" in host)''',
'''check("host-cancelmig-mode-and-distinct-expect", 'm == "cancelmig"' in host
      and "bool cancelMig" in host and "cancelMode = mode == \\"cancel\\" || cancelMig || earlyCancel" in host
      and "_cancelExtractOsTid = OsTid();" in host
      and "cancelmig probe_after tid=" in host and "cancelExtractOsTid={_cancelExtractOsTid}" in host
      and "cancelMig={(cancelMig ? 1 : 0)}" in host)
check("host-cancelbefore-mode-and-gate", 'm == "cancelbefore"' in host
      and "bool earlyCancel" in host and "HOST_CANCEL_REQUESTING_BEFORE_ACK" in host
      and "HOST_CANCEL_GATE_DONE_BEFORE_ACK" in host and "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in host
      and "cancelbefore probe_after tid=" in host and "cancelbefore deferred outcome/acked/claim/resume" in host
      and "earlyCancel={(earlyCancel ? 1 : 0)}" in host and "deferredBeforeAck={(deferredBeforeAck ? 1 : 0)}" in host
      and "expectedOrigin = 2" in host)''')

cancelbefore_section = '''# 4c. cancelbefore runs (credited, step 66: Canceled published after ramp return, before ack)
EARLY_CANCEL_ORDER = ["SUPERVISOR_START mode=cancelbefore", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_CANCEL_REQUESTING_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
             "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
             "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancelbefore-001.log", "run-cancelbefore-002.log", "run-cancelbefore-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, EARLY_CANCEL_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gateb = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_GATE_DONE_BEFORE_ACK")), "")
    reqb = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUESTING_BEFORE_ACK")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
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
    check(f"{name}-cancelbefore-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancelbefore"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "earlyCancel") == "1" and fld(rl, "deferredBeforeAck") == "1"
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
    check(f"{name}-cancelbefore-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(ce, "osTid") == fld(rl, "afterTid")
          and fld(ce, "handle") == fld(cont, "handle")
          and fld(ce, "taskId") == fld(cont, "taskId"))
    check(f"{name}-cancel-published-before-ack-same-task",
          fld(reqb, "taskStatusBefore") == "WaitingForActivation"
          and fld(reqb, "acked") == "0" and fld(reqb, "bridgeReleaseBefore") == "0"
          and fld(reqb, "handle") == fld(cont, "handle")
          and fld(gateb, "cancelRet") == "1" and fld(gateb, "taskStatus") == "Canceled"
          and fld(gateb, "acked") == "0" and fld(gateb, "outcome") == "1"
          and fld(gateb, "claim") == "0" and fld(gateb, "resume_count") == "0"
          and fld(gateb, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_YIELD_OBSERVED") < out.find("HOST_CANCEL_REQUESTING_BEFORE_ACK")
          < out.find("HOST_DEFERRED_OBSERVED_BEFORE_ACK") < out.find("HOST_YIELD_ACK"))
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "deferredSignaled") == "True" and fld(dob, "outcome") == "1"
          and fld(dob, "acked") == "0" and fld(dob, "claim") == "0"
          and fld(dob, "resume_count") == "0" and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "cancelExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "bridgeCancelCode") == "0"
          and fld(dob, "bridgeIsCanceled") == "0" and fld(dob, "bridgeRelease") == "0"
          and fld(dob, "antecedentStatus") == "Canceled"
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0"
          and out.find("HOST_YIELD_ACK") < out.find("CORO_PROBE_AFTER ")
          and out.find("HOST_YIELD_ACK") < out.find("TASK_CANCEL_EXTRACT "))
    check(f"{name}-cancelbefore-ackthread-resume",
          fld(b, "tid") == fld(a_enter, "osTid") == fld(rl, "aTid") == fld(rl, "beforeTid")
          and fld(a, "tid") == fld(rl, "afterTid") == fld(b, "tid")
          and fld(a, "distinct") == "0" and fld(b, "match_a") == "1"
          and fld(a, "a_alive") == "1" and fld(rl, "aAliveAtAfter") == "1"
          and fld(rl, "aAliveAtContinuationEnter") == "1"
          and fld(cont, "osTid") != fld(a, "tid")
          and fld(s6, "osTid") == fld(a, "tid") and fld(s6, "origin") == "2"
          and fld(b, "token") == fld(a, "token") == fld(cont, "token") == fld(s6, "token")
          and fld(b, "childframe") == fld(a, "childframe")
          and fld(b, "seq") == "1" and fld(a, "seq") == "1"
          and "CHECK_PASS cancelbefore probe_after tid=" in out)
    check(f"{name}-early-outcome-release-only-after-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1
          and out.find("HOST_DEFERRED_OBSERVED_BEFORE_ACK") < canc_i)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "resume_count") == "1"
          and out.count("LOOP_PROGRESS") == 0)

'''
rep("# 5. success regression + controls", cancelbefore_section + "# 5. success regression + controls")

rep('''cancel_summary = read(LOGS + "/cancelmig-summary.log")
check("cancel-summary-runs", cancel_summary.count("run=cancelmig-") == 3''',
'''cancel_summary = read(LOGS + "/earlycancel-summary.log")
check("cancel-summary-runs", cancel_summary.count("run=cancelbefore-") == 3
      and cancel_summary.count("run=cancelmig-") == 3''')
rep('''reg = read(LOGS + "/regression-cancelmig-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 14
      and reg.count("exit=0 expected_exit=0") == 5)''',
'''reg = read(LOGS + "/regression-earlycancel-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 23
      and reg.count("exit=0 expected_exit=0") == 7)''')
rep('''check("sensitivity-call-cancel",
      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=1" in sens''',
'''check("sensitivity-call-cancel",
      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=0" in sens
      and "earlyCancel=1 deferredBeforeAck=1" in sens''')
rep('for name in ["compat-step65.log", "task-start-compat-step65.log"]:',
    'for name in ["compat-step66.log", "task-start-compat-step66.log"]:')
rep('ff = os.path.join(LOGS, "first-failed", "verify-step65-firstpass.log")',
    'ff = os.path.join(LOGS, "first-failed", "verify-step66-firstpass.log")')
rep('ff_ok = os.path.isfile(ff) and "# verify step65 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")',
    'ff_ok = os.path.isfile(ff) and "# verify step66 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")')
rep('with open(os.path.join(LOGS, "verify-step65.log"), "w", encoding="utf-8") as fh:',
    'with open(os.path.join(LOGS, "verify-step66.log"), "w", encoding="utf-8") as fh:')
rep('fh.write(f"# verify step65 recorded checks={len(results)} passed={passed} failed={len(failed)}\\n")',
    'fh.write(f"# verify step66 recorded checks={len(results)} passed={passed} failed={len(failed)}\\n")')

open(P,"w",encoding="utf-8").write(t)
print("adapt_verify66 PASS sha256="+sha(P))
assert "cancelbefore" in t
