#!/usr/bin/env python3
"""Adapt verify_step31 copy to verify_step61: step61 identity/plan/head,
step31 preservation pins, faultdiag fixture/host protected-read checks,
faultdiag (31061) + faultreg (31031) runtime sections recomputed from
saved logs, predicate/sensitivity summaries, first-pass preservation."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step61/verify_step61.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep('"""Step 31 independent verifier:', '"""Step 61 independent verifier:')
rep("Writes logs/verify-step31.log.", "Writes logs/verify-step61.log.")
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step31"','STEP = WT + "/.pdca/issue-104-105/rv1/step61"')
rep('HEAD_EXPECTED = "2b7842d99d3b11150af07331fc7fc73db97de8f4"','HEAD_EXPECTED = "0581d61c0bc48ada74bfc9733b536a8ae54c5013"')
rep('PLAN_SHA = "bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63"','PLAN_SHA = "455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214"')
rep('sha(WT + "/.pdca/issue-104-105/rv1/plan-step31-boundary.md")','sha(WT + "/.pdca/issue-104-105/rv1/plan-step61-boundary.md")')
# pins: add step31 set before step30 entry
rep('''PINS = {
    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {''',
    '''PINS = {
    "step31": (WT + "/.pdca/issue-104-105/rv1/step31", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
        "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
    }),
    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {''')
rep('''for tag, logname in [("completed", "metadata-inspector-completed.log"),
                     ("pending", "metadata-inspector-pending.log"),
                     ("fault", "metadata-inspector-fault.log"),''',
    '''for tag, logname in [("completed", "metadata-inspector-completed.log"),
                     ("pending", "metadata-inspector-pending.log"),
                     ("faultdiag", "metadata-inspector-faultdiag.log"),''')
# fixture checks
rep('''fault_fixture = read(STEP + "/fixture-fault/Reader.cs")
check("fixture-faultpending", "FaultPending" in fault_fixture
      and "TrySetException" in fault_fixture
      and 'InvalidOperationException("kolt-step31-fixture-fault")' in fault_fixture
      and "RunContinuationsAsynchronously" in fault_fixture)''',
    '''fault_fixture = read(STEP + "/fixture-faultdiag/Reader.cs")
check("fixture-faultpending", "FaultPending" in fault_fixture
      and "TrySetException" in fault_fixture
      and 'InvalidOperationException("kolt-step31-fixture-fault")' in fault_fixture
      and "RunContinuationsAsynchronously" in fault_fixture)
check("fixture-badmessage-getter", "class BadMessageException : Exception" in fault_fixture
      and "public override string Message" in fault_fixture
      and "DIAG_MESSAGE_GETTER_ATTEMPT" in fault_fixture
      and 'throw new InvalidOperationException("second-exception-from-Message-getter-step61-diag")' in fault_fixture)
check("fixture-faultpendingbadmessage", "FaultPendingBadMessage" in fault_fixture
      and "TrySetException(new BadMessageException())" in fault_fixture)''')
rep('check("host-fault-sentinel", "FaultSentinel = -987654321" in host and "ExpectedFaultCode = 31031" in host)',
    'check("host-fault-sentinel", "FaultSentinel = -987654321" in host and "ExpectedFaultCode = 31031" in host and "ExpectedDiagFaultCode = 31061" in host)')
rep('''check("host-faultcode-never-result", "TASK_FAULT_EXTRACT" in fc_region and "e.Task.Result" not in fc_region)''',
    '''check("host-faultcode-never-result", "TASK_FAULT_EXTRACT" in fc_region and "e.Task.Result" not in fc_region)
check("host-faultcode-protected-message", "try { innerMessage = inner.Message; }" in fc_region
      and "catch (Exception msgEx)" in fc_region
      and 'messageDiag = "caught-threw"' in fc_region
      and '"<message-getter-threw>"' in fc_region
      and "ExpectedDiagFaultCode" in fc_region
      and fc_region.find("try { innerMessage = inner.Message; }") < fc_region.find("TASK_FAULT_EXTRACT"))
check("host-faultdiag-mode-and-gate", 'm == "faultdiag"' in host and "Reader.FaultPendingBadMessage()" in host)''')
# section 4 replacement between markers
i0=t.index("# 4. fault runs")
i1=t.index("# 5. success regression + controls", i0)
newsec = '''# 4. faultdiag runs (credited) + plain fault regressions
FAULT_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
               "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
               "TASK_FAULT_EXTRACT ",
               "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultdiag-001.log", "run-faultdiag-002.log", "run-faultdiag-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, FAULT_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    ga = next((ln for ln in out.splitlines() if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultdiag-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultdiag"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31061" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "InteropProbe.BadMessageException"
          and fld(rl, "faultMessage") == "<message-getter-threw>"
          and fld(rl, "faultMessageDiag") == "caught-threw"
          and fld(rl, "faultSecondType") == "System.InvalidOperationException"
          and fld(rl, "faultSecondMessage") == "second-exception-from-Message-getter-step61-diag", rl[:220])
    check(f"{name}-faultdiag-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "InteropProbe.BadMessageException"
          and fld(fe, "innerMessage") == "<message-getter-threw>"
          and fld(fe, "messageDiag") == "caught-threw"
          and fld(fe, "secondType") == "System.InvalidOperationException"
          and fld(fe, "secondMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(fe, "faultCode") == "31061")
    check(f"{name}-getter-actually-threw-on-async-path",
          out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 1
          and fld(ga, "secondThrowType") == "System.InvalidOperationException"
          and fld(ga, "secondThrowMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(ga, "thread") == fld(cont, "thread")
          and out.find("CORO_PROBE_AFTER ") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT ") < out.find("TASK_FAULT_EXTRACT "))
    check(f"{name}-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") == "Faulted"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Faulted")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

FAULTREG_ORDER = [m for m in FAULT_ORDER if m != "DIAG_MESSAGE_GETTER_ATTEMPT "]
for name in ["run-faultreg-seed7.log", "run-faultreg-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, FAULTREG_ORDER)
    check(f"{name}-faultreg-result",
          rc == 0 and err.strip() == "" and rl.startswith("RESULT=OK ")
          and fld(rl, "mode") == "fault" and fld(rl, "result") == FAULT_RESULT
          and fld(rl, "faultKind") == "2" and fld(rl, "faultCode") == "31031"
          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault"
          and fld(rl, "faultMessageDiag") == "ok"
          and out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 0
          and "CHECK_FAIL" not in out, rl[:200])
    check(f"{name}-order", ok_order, detail)

'''
t=t[:i0]+newsec+t[i1:]
# summaries
rep('''check("fault-summary-runs", fault_summary.count("run=fault-") == 4
      and fault_summary.count("run=after-") == 2 and "order_ok=True" in fault_summary
      and "order_ok=False" not in fault_summary and "loop_pending_ok=False" not in fault_summary)''',
    '''check("fault-summary-runs", fault_summary.count("run=faultdiag-") == 3
      and fault_summary.count("run=faultreg-") == 2
      and fault_summary.count("run=after-") == 2 and "order_ok=True" in fault_summary
      and "order_ok=False" not in fault_summary and "loop_pending_ok=False" not in fault_summary)''')
rep('''check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 4
      and reg.count("exit=0 expected_exit=0") == 3)''',
    '''check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 6
      and reg.count("exit=0 expected_exit=0") == 4)''')
rep('''      "call_variant invocations=1 bridgeRead=1 result=-987654321 faultKind=2 faultCode=31031" in sens''',
    '''      "call_variant invocations=1 bridgeRead=1 result=-987654321 faultKind=2 faultCode=31061" in sens''')
rep('''for name in ["compat-step31.log", "task-start-compat-step31.log"]:''',
    '''for name in ["compat-step61.log", "task-start-compat-step61.log"]:''')
rep('''ff = os.path.join(LOGS, "first-failed", "verify-step31-firstpass.log")
check("first-verifier-pass-preserved", os.path.isfile(ff) and "89/91" in read(ff),
      "first runner run exited 0; first verifier pass (89/91, region-extraction defect in the verifier only) preserved")''',
    '''ff = os.path.join(LOGS, "first-failed", "verify-step61-firstpass.log")
check("first-verifier-pass-preserved", os.path.isfile(ff) and "FAIL first-verifier-pass-preserved" in read(ff),
      "first runner pass exit 0 failures=[]; first verifier pass preserved (sole failure: this preservation check before its snapshot existed)")''')
rep('with open(os.path.join(LOGS, "verify-step31.log"), "w", encoding="utf-8") as fh:',
    'with open(os.path.join(LOGS, "verify-step61.log"), "w", encoding="utf-8") as fh:')
rep('fh.write(f"# verify step31 recorded checks={len(results)} passed={passed} failed={len(failed)}\\n")',
    'fh.write(f"# verify step61 recorded checks={len(results)} passed={passed} failed={len(failed)}\\n")')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"verifier adapted sha256={sha(P)}")
