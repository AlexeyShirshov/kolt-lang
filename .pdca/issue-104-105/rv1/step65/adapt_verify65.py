#!/usr/bin/env python3
"""Adapt step32 verifier copy to step65: HEAD/PLAN pins, Step32+Step64
pins, host cancelmig check, IR in-coroutine probe placement checks
(probe_before immediately before coro.suspend; probe_after first in
resume segment before the is_canceled query), cancelmig run checks
(distinct in-coroutine TIDs, A alive, cancellation extracted on B,
ack-before-cancel same Task, loop progress Pending), summary counts
5 accept/14 reject, sensitivity cancelMig=1 (cancelmig call)."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step65/verify_step65.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('"""Step 32 independent verifier','"""Step 65 independent verifier')
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step32"','STEP = WT + "/.pdca/issue-104-105/rv1/step65"')
rep('HEAD_EXPECTED = "531a2aa4e2dee710e9e758b7106fb40aabcd8e94"','HEAD_EXPECTED = "e82220065b1afc6f9667056ace8cd3b929a48633"')
rep('PLAN_SHA = "df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93"','PLAN_SHA = "9ec6cdd1c1ab54ad0731c23f81c5f4809cb27f86176ff7649197b9a7b680f6e1"')
rep('plan-step32-boundary.md','plan-step65-boundary.md')
rep('Writes logs/verify-step32.log.','Writes logs/verify-step65.log.')
# Step32+Step64 pins inside PINS dict after step31 entry
rep("""        "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
    }),""",
"""        "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
    }),
    "step32": (WT + "/.pdca/issue-104-105/rv1/step32", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
        "cancel_predicate32.py": "473a12053616e94883dea7f7af5d2dbc1a5061778124c928cbf86d776ebd65c9",
        "run_step32.py": "69ef395293aa03717b108d8f0100d76991b2fe34684730af1a6e3c9e9dbd2470",
        "verify_step32.py": "04b8c4866bcb2775bae30d63bf0f885fa22e0682d3a5de31a5629f3f6a7f4306",
    }),
    "step64": (WT + "/.pdca/issue-104-105/rv1/step64", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step64.md": "db707fb1107397a23869e2ee8a545f03cae0dcb5720162a47d315b21ac3c38fc",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5",
        "faultmig_predicate64.py": "c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98",
        "run_step64.py": "1931828cfed23ca9ee70ec83327a4ba824494ffebcbc8f9254d2603b5c7b565f",
        "verify_step64.py": "ddb187d7271dfad8e3df55bb166fa5f16f020fda7964566d0eec5441b5fcf157",
    }),""")
# host cancelmig check after host-cancel-mode-pending check
rep("""check("host-cancel-mode-pending", '"cancel"' in host.split("IsPendingMode")[1].split("ThreadId")[0])""",
"""check("host-cancel-mode-pending", '"cancel"' in host.split("IsPendingMode")[1].split("ThreadId")[0])
check("host-cancelmig-mode-and-distinct-expect", 'm == "cancelmig"' in host
      and "bool cancelMig" in host and "cancelMode = mode == \\"cancel\\" || cancelMig" in host
      and "_cancelExtractOsTid = OsTid();" in host
      and "cancelmig probe_after tid=" in host and "cancelExtractOsTid={_cancelExtractOsTid}" in host
      and "cancelMig={(cancelMig ? 1 : 0)}" in host)""")
# IR probe placement checks before lowered-single-cmpxchg
rep("""lowered = read(BUILD + "/migrationawait-lowered.ll")""",
"""pb = ir.find("call void @kolt_clr_coro_probe_before")
susp = ir.find("call i8 @llvm.coro.suspend(token %save, i1 false)", pb) if pb >= 0 else -1
check("ir-probe-before-immediately-before-suspend",
      pb >= 0 and susp > pb and susp - pb < 160 and ir.count("call void @kolt_clr_coro_probe_before") == 1,
      f"pb={pb} susp={susp}")
pa = ir.find("call void @kolt_clr_coro_probe_after")
check("ir-probe-after-first-in-resume-segment",
      pa >= 0 and ir.find("resume.after_suspend:") < pa
      and pa < ir.find("call i32 @kolt_clr_task_is_canceled", pa)
      and ir.count("call void @kolt_clr_coro_probe_after") == 1, f"pa={pa}")
lowered = read(BUILD + "/migrationawait-lowered.ll")""")
# cancelmig runs section before "# 4b. cancel runs"
mig_section = '''# 4a. cancelmig runs (credited, step 65)
MIG_ORDER = ["SUPERVISOR_START mode=cancelmig", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5 ",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
             "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancelmig-001.log", "run-cancelmig-002.log", "run-cancelmig-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, MIG_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUESTING")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    alive = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    s1 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=1 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancelmig-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancelmig"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "cancelMig") == "1"
          and fld(rl, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and fld(rl, "loopDispatched") == "3"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "retiredClaim") == "1"
          and f"trampoline_result={CANCEL_RESULT}" in out
          and fld(rl, "cancelExtractOsTid") == fld(rl, "afterTid"), rl[:240])
    check(f"{name}-cancelmig-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(ce, "osTid") == fld(rl, "afterTid")
          and fld(ce, "handle") == fld(cont, "handle")
          and fld(ce, "taskId") == fld(cont, "taskId"))
    check(f"{name}-cancelmig-distinct-in-coroutine-tids",
          fld(b, "tid") == fld(a_enter, "osTid") == fld(rl, "aTid") == fld(rl, "beforeTid")
          and fld(a, "tid") == fld(rl, "afterTid")
          and fld(a, "tid") != fld(b, "tid")
          and fld(a, "distinct") == "1" and fld(b, "match_a") == "1"
          and fld(a, "a_alive") == "1" and fld(rl, "aAliveAtAfter") == "1"
          and fld(rl, "aAliveAtContinuationEnter") == "1"
          and fld(cont, "osTid") == fld(a, "tid")
          and fld(s6, "osTid") == fld(a, "tid") and fld(s1, "osTid") == fld(a, "tid")
          and fld(alive, "aThreadAlive") == "True"
          and fld(alive, "aOsTid") == fld(b, "tid")
          and fld(alive, "continuationOsTid") == fld(a, "tid")
          and fld(b, "token") == fld(a, "token") == fld(cont, "token") == fld(s6, "token")
          and fld(b, "childframe") == fld(a, "childframe")
          and fld(b, "seq") == "1" and fld(a, "seq") == "1"
          and fld(rl, "probeBeforeSeq") == "1" and fld(rl, "probeAfterSeq") == "1"
          and "CHECK_PASS cancelmig probe_after tid=" in out)
    check(f"{name}-cancelmig-ack-before-cancel-same-task",
          fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0"
          and fld(req, "handle") == fld(cont, "handle")
          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") == "Canceled"
          and fld(gate, "acked") == "1" and fld(gate, "outcome") == "0"
          and fld(gate, "claim") == "0" and fld(gate, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_CANCEL_REQUESTING")
          < out.find("HOST_CANCEL_REQUEST_RETURNED") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CORO_PROBE_AFTER ") < out.find("TASK_CANCEL_EXTRACT "))
    check(f"{name}-cancelmig-loop-progress-pending",
          len(loop_lines) == 3
          and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.count("LOOP_DISPATCH_EXECUTED") == 3
          and out.count("TASK_QUERY_COMPLETED") == 1
          and "completed=False" in next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), ""))
    check(f"{name}-cancelmig-release-only-after-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "origin") == "1" and fld(s6, "resume_count") == "1")

'''
rep('# 4b. cancel runs', mig_section + '# 4b. cancel runs (step32 regressions)')
# summaries
rep('cancel_summary = read(LOGS + "/cancel-summary.log")','cancel_summary = read(LOGS + "/cancelmig-summary.log")')
rep('reg = read(LOGS + "/regression-cancel-summary.log")','reg = read(LOGS + "/regression-cancelmig-summary.log")')
rep("""check("cancel-summary-runs", cancel_summary.count("run=cancel-") == 4""",
"""check("cancel-summary-runs", cancel_summary.count("run=cancelmig-") == 3
      and cancel_summary.count("run=cancel-") == 4""")
rep("""check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 6
      and reg.count("exit=0 expected_exit=0") == 3)""",
"""check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 14
      and reg.count("exit=0 expected_exit=0") == 5)""")
rep("""      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1" in sens""",
"""      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=1" in sens""")
rep('for name in ["compat-step32.log", "task-start-compat-step32.log"]:','for name in ["compat-step65.log", "task-start-compat-step65.log"]:')
rep('ff = os.path.join(LOGS, "first-failed", "verify-step32-firstpass.log")','ff = os.path.join(LOGS, "first-failed", "verify-step65-firstpass.log")')
rep('"# verify step32 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")','"# verify step65 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")')
rep('with open(os.path.join(LOGS, "verify-step32.log"), "w", encoding="utf-8") as fh:','with open(os.path.join(LOGS, "verify-step65.log"), "w", encoding="utf-8") as fh:')
rep('fh.write(f"# verify step32 recorded','fh.write(f"# verify step65 recorded')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted verifier cancelmig; size",os.path.getsize(P))
