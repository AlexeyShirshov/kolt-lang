#!/usr/bin/env python3
"""Adapt step63 verifier copy to step64: HEAD/PLAN pins, Step63 pins,
host faultmig check, IR in-coroutine probe placement checks
(probe_before immediately before coro.suspend; probe_after first in
resume segment before the is_faulted query), faultmig run checks
(distinct in-coroutine TIDs, A alive, fault extracted on B, ack-before-
fault same Task, loop progress Pending), summary counts 8 accept/31 reject,
sensitivity faultCode 31031 (faultmig call)."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step64/verify_step64.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('"""Step 63 independent verifier','"""Step 64 independent verifier')
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step63"','STEP = WT + "/.pdca/issue-104-105/rv1/step64"')
rep('HEAD_EXPECTED = "eada4cf71e53660bdf91300a3c59b50fdcb9e823"','HEAD_EXPECTED = "0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816"')
rep('PLAN_SHA = "e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955"','PLAN_SHA = "f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2"')
rep('plan-step63-boundary.md','plan-step64-boundary.md')
rep('Writes logs/verify-step63.log.','Writes logs/verify-step64.log.')
# Step63 pins inside PINS dict after step62 entry
rep("""        "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
    }),
}""",
"""        "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
    }),
    "step63": (WT + "/.pdca/issue-104-105/rv1/step63", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step63.md": "0822798237714d04a24166fa6e23fb595615d33589c7356caa60541fedd39186",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac",
        "fixture-faultinline/Reader.cs": "bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd",
        "inlinefault_predicate63.py": "9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5",
        "run_step63.py": "2a3c0bf5e54c311aede08486e82130ded87023938426b1effbdf980e82fe2f6c",
        "verify_step63.py": "0e099034fd1aba262edace9d0f61202c11be74f16482f703f2fa419b4dad52c4",
    }),
}""")
# host faultmig check after host-faultinline check
rep("""      and host.find("Reader.FaultPendingBadMessage()") < host.find("Task continuation = e.Task.ContinueWith"))""",
"""      and host.find("Reader.FaultPendingBadMessage()") < host.find("Task continuation = e.Task.ContinueWith"))
check("host-faultmig-mode-and-distinct-expect", 'm == "faultmig"' in host
      and "bool faultMig" in host and "faultMode = mode == \\"fault\\" || faultMig" in host
      and "_faultExtractOsTid = OsTid();" in host
      and "faultmig probe_after tid=" in host and "faultExtractOsTid={_faultExtractOsTid}" in host
      and "faultMig={(faultMig ? 1 : 0)}" in host)""")
# IR probe placement checks after ir-resume-queries-faulted-first
rep("""check("lowered-single-cmpxchg", cmpxchg_count(lowered) == 1, f"count={cmpxchg_count(lowered)}")""",
"""pb = ir.find("call void @kolt_clr_coro_probe_before")
susp = ir.find("call i8 @llvm.coro.suspend(token %save, i1 false)", pb) if pb >= 0 else -1
check("ir-probe-before-immediately-before-suspend",
      pb >= 0 and susp > pb and susp - pb < 160 and ir.count("call void @kolt_clr_coro_probe_before") == 1,
      f"pb={pb} susp={susp}")
pa = ir.find("call void @kolt_clr_coro_probe_after")
check("ir-probe-after-first-in-resume-segment",
      pa >= 0 and ir.find("resume.after_suspend:") < pa
      and pa < ir.find("call i32 @kolt_clr_task_is_faulted", pa)
      and ir.count("call void @kolt_clr_coro_probe_after") == 1, f"pa={pa}")
check("lowered-single-cmpxchg", cmpxchg_count(lowered) == 1, f"count={cmpxchg_count(lowered)}")""")
# faultmig runs section before INLINE_ORDER
mig_section = '''MIG_ORDER = ["SUPERVISOR_START mode=faultmig", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5 ",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
             "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultmig-001.log", "run-faultmig-002.log", "run-faultmig-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, MIG_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    alive = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    s1 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=1 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultmig-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultmig"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "faultMig") == "1" and fld(rl, "earlyFault") == "0"
          and fld(rl, "inlineFault") == "0"
          and fld(rl, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and fld(rl, "continuationResult") == FAULT_RESULT
          and fld(rl, "loopDispatched") == "3"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault"
          and fld(rl, "faultMessageDiag") == "ok"
          and fld(rl, "faultExtractOsTid") == fld(rl, "afterTid"), rl[:240])
    check(f"{name}-faultmig-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "System.InvalidOperationException"
          and fld(fe, "innerMessage") == "kolt-step31-fixture-fault"
          and fld(fe, "faultCode") == "31031"
          and fld(fe, "osTid") == fld(rl, "afterTid")
          and fld(fe, "handle") == fld(cont, "handle")
          and fld(fe, "taskId") == fld(cont, "taskId"))
    check(f"{name}-faultmig-distinct-in-coroutine-tids",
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
          and "CHECK_PASS faultmig probe_after tid=" in out)
    check(f"{name}-faultmig-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") == "Faulted"
          and fld(gate, "acked") == "1" and fld(gate, "outcome") == "0"
          and fld(gate, "claim") == "0" and fld(gate, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Faulted"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_FAULTING_GATE ")
          < out.find("HOST_FAULT_GATE_DONE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CORO_PROBE_AFTER ") < out.find("TASK_FAULT_EXTRACT "))
    check(f"{name}-faultmig-loop-progress-pending",
          len(loop_lines) == 3
          and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.count("LOOP_DISPATCH_EXECUTED") == 3
          and out.count("TASK_QUERY_COMPLETED") == 1
          and "completed=False" in next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), ""))
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "origin") == "1" and fld(s6, "resume_count") == "1")

'''
rep('INLINE_ORDER =', mig_section + 'INLINE_ORDER =')
# summaries
rep("""check("fault-summary-runs", fault_summary.count("run=faultinline-") == 3""",
"""check("fault-summary-runs", fault_summary.count("run=faultmig-") == 3
      and fault_summary.count("run=faultinline-") == 3""")
rep("""check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 19
      and reg.count("exit=0 expected_exit=0") == 6)""",
"""check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 31
      and reg.count("exit=0 expected_exit=0") == 8)""")
rep("""      "call_variant invocations=1 bridgeRead=1 result=-987654321 faultKind=2 faultCode=31061" in sens""",
"""      "call_variant invocations=1 bridgeRead=1 result=-987654321 faultKind=2 faultCode=31031" in sens""")
rep('for name in ["compat-step63.log", "task-start-compat-step63.log"]:','for name in ["compat-step64.log", "task-start-compat-step64.log"]:')
rep('ff = os.path.join(LOGS, "first-failed", "verify-step63-firstpass.log")','ff = os.path.join(LOGS, "first-failed", "verify-step64-firstpass.log")')
rep('with open(os.path.join(LOGS, "verify-step63.log"), "w", encoding="utf-8") as fh:','with open(os.path.join(LOGS, "verify-step64.log"), "w", encoding="utf-8") as fh:')
rep('fh.write(f"# verify step63 recorded','fh.write(f"# verify step64 recorded')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted verifier faultmig; size",os.path.getsize(P))
