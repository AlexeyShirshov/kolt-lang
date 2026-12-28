#!/usr/bin/env python3
"""Derive verify_step32.py from the accepted step31 verifier copy in step32
(asserted textual transforms; step31 verifier preserved unchanged)."""
import hashlib
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step32/verify_step32.py"
t=open(DST,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new,cnt)
def repall(old,new):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new)
repall("step31","step32")
repall("Step 31","Step 32")
repall("faultawait","cancelawait")
repall("kolt-step32-fixture-fault","kolt-step31-fixture-fault")
rep('HEAD_EXPECTED = "2b7842d99d3b11150af07331fc7fc73db97de8f4"','HEAD_EXPECTED = "531a2aa4e2dee710e9e758b7106fb40aabcd8e94"')
rep('PLAN_SHA = "bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63"','PLAN_SHA = "df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93"')
rep('FAULT_RESULT = "-987654321"','FAULT_RESULT = "-987654321"\nCANCEL_RESULT = "-987654322"')
# pins: add step31 set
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
# metadata tags add cancel
rep('''for tag, logname in [("completed", "metadata-inspector-completed.log"),
                     ("pending", "metadata-inspector-pending.log"),
                     ("fault", "metadata-inspector-fault.log"),
                     ("step24", "metadata-inspector-step24.log")]:''',
    '''for tag, logname in [("completed", "metadata-inspector-completed.log"),
                     ("pending", "metadata-inspector-pending.log"),
                     ("fault", "metadata-inspector-fault.log"),
                     ("cancel", "metadata-inspector-cancel.log"),
                     ("step24", "metadata-inspector-step24.log")]:''')
rep('# 2. metadata: resolved identity across completed/pending/fault/step24 assemblies',
    '# 2. metadata: resolved identity across completed/pending/fault/cancel/step24 assemblies')
# fixture-cancel source checks after fault fixture checks
rep('''check("fixture-readasync-decl", "public static Task<int> ReadAsync()" in fault_fixture)''',
    '''check("fixture-readasync-decl", "public static Task<int> ReadAsync()" in fault_fixture)
cancel_fixture = read(STEP + "/fixture-cancel/Reader.cs")
check("fixture-cancel-request", "RequestCancelPending" in cancel_fixture
      and "cts.Cancel()" in cancel_fixture
      and "TrySetCanceled(cts.Token)" in cancel_fixture
      and "IsCanceled" in cancel_fixture
      and "RunContinuationsAsynchronously" in cancel_fixture)
check("fixture-cancel-readasync-decl", "public static Task<int> ReadAsync()" in cancel_fixture)
check("fixture-cancel-no-result-access", ".Result" not in cancel_fixture)''')
# host checks
rep('''check("host-fault-sentinel", "FaultSentinel = -987654321" in host and "ExpectedFaultCode = 31031" in host)''',
    '''check("host-fault-sentinel", "FaultSentinel = -987654321" in host and "ExpectedFaultCode = 31031" in host)
check("host-cancel-sentinel", "CancelSentinel = -987654322" in host and "ExpectedCancelCode = 32031" in host)''')
rep('''check("host-result-guard-before-result",
      "TASK_RESULT_FAULTED_GUARD" in res_region
      and res_region.find("TASK_RESULT_FAULTED_GUARD") < res_region.find("e.Task.Result"))''',
    '''check("host-result-guard-before-result",
      "TASK_RESULT_FAULTED_GUARD" in res_region
      and res_region.find("TASK_RESULT_FAULTED_GUARD") < res_region.find("e.Task.Result"))
check("host-result-cancel-guard-before-result",
      "TASK_RESULT_CANCELED_GUARD" in res_region
      and res_region.find("TASK_RESULT_CANCELED_GUARD") < res_region.find("e.Task.Result"))''')
rep('''check("host-faultcode-never-result", "TASK_FAULT_EXTRACT" in fc_region and "e.Task.Result" not in fc_region)''',
    '''check("host-faultcode-never-result", "TASK_FAULT_EXTRACT" in fc_region and "e.Task.Result" not in fc_region)
i_cc = host.find("private static int OnCancelCodeCallback", i_fc)
cc_region = host[i_cc:i_rel] if 0 <= i_fc < i_cc < i_rel else ""
check("host-cancelcode-never-result", "TASK_CANCEL_EXTRACT" in cc_region and "e.Task.Result" not in cc_region and "e.Task.Exception" not in cc_region)''')
rep('''check("host-no-inline-before-modes", '"before"' not in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and '"inline"' not in host.split("IsPendingMode")[1].split("ThreadId")[0])''',
    '''check("host-no-inline-before-modes", '"before"' not in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and '"inline"' not in host.split("IsPendingMode")[1].split("ThreadId")[0])
check("host-cancel-mode-pending", '"cancel"' in host.split("IsPendingMode")[1].split("ThreadId")[0])''')
# IR section
rep('''check("ir-declares-fault-ops",
      "declare i32 @kolt_clr_task_is_faulted(i64)" in ir
      and "declare i32 @kolt_clr_task_fault_code(i64)" in ir)''',
    '''check("ir-declares-fault-ops",
      "declare i32 @kolt_clr_task_is_faulted(i64)" in ir
      and "declare i32 @kolt_clr_task_fault_code(i64)" in ir)
check("ir-declares-cancel-ops",
      "declare i32 @kolt_clr_task_is_canceled(i64)" in ir
      and "declare i32 @kolt_clr_task_cancel_code(i64)" in ir)''')
rep('''i_succ = ir.find("resume.after_success:")
i_fault = ir.find("resume.after_fault:")
i_final = ir.find("final_suspend:", i_fault)
succ_block = ir[i_succ:i_fault] if 0 <= i_succ < i_fault else ""
fault_block = ir[i_fault:i_final] if 0 <= i_fault < i_final else ""''',
    '''i_succ = ir.find("resume.after_success:")
i_fault = ir.find("resume.after_fault:")
i_cancel = ir.find("resume.after_cancel:")
i_final = ir.find("final_suspend:", i_cancel)
succ_block = ir[i_succ:i_fault] if 0 <= i_succ < i_fault else ""
fault_block = ir[i_fault:i_cancel] if 0 <= i_fault < i_cancel else ""
cancel_block = ir[i_cancel:i_final] if 0 <= i_cancel < i_final else ""''')
rep('''check("ir-fault-outcome-stores",
      "store i32 2," in fault_block and "store i32 -987654321," in fault_block
      and "i64 72" in fault_block and "i64 76" in fault_block and "i64 16" in fault_block)
check("ir-fault-branch-before-final", 0 < i_succ < i_fault < i_final)
check("ir-resume-queries-faulted-first",
      ir.find("@kolt_clr_task_is_faulted(i64", ir.find("resume.after_suspend:"))
      < ir.find("@kolt_clr_task_result_i32(i64", i_succ))''',
    '''check("ir-fault-outcome-stores",
      "store i32 2," in fault_block and "store i32 -987654321," in fault_block
      and "i64 72" in fault_block and "i64 76" in fault_block and "i64 80" in fault_block and "i64 16" in fault_block)
check("ir-cancel-branch-no-result", "@kolt_clr_task_cancel_code" in cancel_block
      and "@kolt_clr_task_result_i32" not in cancel_block
      and "@kolt_clr_task_fault_code" not in cancel_block
      and "@kolt_clr_task_release" in cancel_block)
check("ir-cancel-outcome-stores",
      "store i32 3," in cancel_block and "store i32 -987654322," in cancel_block
      and "store i32 1," in cancel_block
      and "i64 72" in cancel_block and "i64 76" in cancel_block
      and "i64 80" in cancel_block and "i64 16" in cancel_block)
check("ir-fault-branch-before-final", 0 < i_succ < i_fault < i_cancel < i_final)
check("ir-resume-queries-canceled-first",
      ir.find("@kolt_clr_task_is_canceled(i64", ir.find("resume.after_suspend:"))
      < ir.find("@kolt_clr_task_is_faulted(i64", ir.find("resume.after_suspend:"))
      < ir.find("@kolt_clr_task_result_i32(i64", i_succ))''')
rep('''check("lowered-fault-ops-and-sentinel",
      "@kolt_clr_task_is_faulted" in lowered and "@kolt_clr_task_fault_code" in lowered
      and "-987654321" in lowered)''',
    '''check("lowered-fault-ops-and-sentinel",
      "@kolt_clr_task_is_faulted" in lowered and "@kolt_clr_task_fault_code" in lowered
      and "-987654321" in lowered)
check("lowered-cancel-ops-and-sentinel",
      "@kolt_clr_task_is_canceled" in lowered and "@kolt_clr_task_cancel_code" in lowered
      and "-987654322" in lowered)''')
# fault runs -> faultreg 2 runs: replace loop list and extend checks
rep('for name in ["run-fault-001.log", "run-fault-002.log", "run-fault-seed0.log", "run-fault-seed10.log"]:',
    'for name in ["run-faultreg-seed7.log", "run-faultreg-seed0.log"]:')
rep('''          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault", rl[:220])''',
    '''          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault"
          and fld(rl, "outcomeKind") == "2" and fld(rl, "cancelFlag") == "0"
          and fld(rl, "cancelExtracts") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "0", rl[:220])''')
# insert cancel runs section before "# 5. success regression + controls"
CANCELSEC='''# 4b. cancel runs
CANCEL_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
               "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
               "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancel-001.log", "run-cancel-002.log", "run-cancel-seed0.log", "run-cancel-seed10.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, CANCEL_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUESTING")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancel-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancel"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648", rl[:220])
    check(f"{name}-cancel-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031")
    check(f"{name}-ack-before-cancel-same-task",
          fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0"
          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") == "Canceled"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Canceled")
    check(f"{name}-loop-retention-before-request",
          len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln
          and "claim=0" in ln and "bridgeRelease=0" in ln for ln in loop_lines))
    check(f"{name}-release-only-after-cancel-extract",
          0 <= canc_i < rel_i and out.find("HOST_CANCEL_REQUESTING") < rel_i
          and out.count("BRIDGE_ENTER op=release ") == 1)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

'''
rep("# 5. success regression + controls", CANCELSEC+"# 5. success regression + controls")
# success regression fields
rep('''          and fld(rl, "resultExtracts") == "1" and fld(rl, "bridgeFaultCode") == "0"
          and out.count("TASK_FAULT_EXTRACT ") == 0 and out.count("TASK_RESULT_EXTRACT ") == 1''',
    '''          and fld(rl, "resultExtracts") == "1" and fld(rl, "bridgeFaultCode") == "0"
          and fld(rl, "outcomeKind") == "0" and fld(rl, "cancelFlag") == "0"
          and fld(rl, "cancelExtracts") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "0"
          and out.count("TASK_FAULT_EXTRACT ") == 0 and out.count("TASK_RESULT_EXTRACT ") == 1
          and out.count("TASK_CANCEL_EXTRACT ") == 0''')
# fastcompleted / obtain
rep('''      and "fastcompleted faultKind/code/queries=0/0/0/0" in out and "CHECK_FAIL" not in out)''',
    '''      and "fastcompleted faultKind/code/queries=0/0/0/0" in out
      and "cancelFlag/code/queries=0/0/0/0" in out
      and "TASK_CANCEL_EXTRACT" not in out and "CHECK_FAIL" not in out)''')
rep('''check("obtain-control", rc == 0 and "RESULT=OK " in out and "CORO_PROBE" not in out
      and "TASK_FAULT" not in out and "CHECK_FAIL" not in out)''',
    '''check("obtain-control", rc == 0 and "RESULT=OK " in out and "CORO_PROBE" not in out
      and "TASK_FAULT" not in out and "TASK_CANCEL_EXTRACT" not in out and "CHECK_FAIL" not in out)''')
# summaries
rep('''fault_summary = read(LOGS + "/fault-summary.log")
check("fault-summary-runs", fault_summary.count("run=fault-") == 4
      and fault_summary.count("run=after-") == 2 and "order_ok=True" in fault_summary
      and "order_ok=False" not in fault_summary and "loop_pending_ok=False" not in fault_summary)
reg = read(LOGS + "/regression-fault-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 4
      and reg.count("exit=0 expected_exit=0") == 3)''',
    '''cancel_summary = read(LOGS + "/cancel-summary.log")
check("cancel-summary-runs", cancel_summary.count("run=cancel-") == 4
      and cancel_summary.count("run=faultreg-") == 2
      and cancel_summary.count("run=after-") == 2 and "order_ok=True" in cancel_summary
      and "order_ok=False" not in cancel_summary and "loop_pending_ok=False" not in cancel_summary)
reg = read(LOGS + "/regression-cancel-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 6
      and reg.count("exit=0 expected_exit=0") == 3)''')
rep('''check("sensitivity-call-fault",
      "call_variant invocations=1 bridgeRead=1 result=-987654321 faultKind=2 faultCode=31031" in sens
      and "nocall_variant invocations=0 bridgeRead=0 result=42" in sens)''',
    '''check("sensitivity-call-cancel",
      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1" in sens
      and "nocall_variant invocations=0 bridgeRead=0 result=42" in sens)''')
# first-failed check generalized
rep('''ff = os.path.join(LOGS, "first-failed", "verify-step32-firstpass.log")
check("first-verifier-pass-preserved", os.path.isfile(ff) and "89/91" in read(ff),
      "first runner run exited 0; first verifier pass (89/91, region-extraction defect in the verifier only) preserved")''',
    '''ff = os.path.join(LOGS, "first-failed", "verify-step32-firstpass.log")
ff_ok = os.path.isfile(ff) and "# verify step32 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")
check("first-verifier-pass-preserved", ff_ok,
      "first verifier pass of this dispatch preserved verbatim under logs/first-failed/ (whatever its recorded outcome; final pass is the RESULT line of this log)")''')
open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
