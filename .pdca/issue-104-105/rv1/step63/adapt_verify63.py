#!/usr/bin/env python3
"""Adapt step62 verifier copy to step63: HEAD/PLAN pins, Step62 pins,
faultinline fixture + host checks, faultinline run checks (inline order,
same-thread TID, gate pending->Faulted inside registration, step63 second
message, deferred-inline marker), summary counts 6 accept/18 reject."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step63/verify_step63.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('"""Step 62 independent verifier','"""Step 63 independent verifier')
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step62"','STEP = WT + "/.pdca/issue-104-105/rv1/step63"')
rep('HEAD_EXPECTED = "a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841"','HEAD_EXPECTED = "eada4cf71e53660bdf91300a3c59b50fdcb9e823"')
rep('PLAN_SHA = "8da2aee1c0a9fc83d2c927c20d268e0af3c33ddd7e32e1afcba672e33d16ac60"','PLAN_SHA = "e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955"')
rep('plan-step62-boundary.md','plan-step63-boundary.md')
rep('Writes logs/verify-step62.log.','Writes logs/verify-step63.log.')
# Step62 pins inside PINS dict: insert before closing of step61 entry
rep("""        "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
    }),
}""",
"""        "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
    }),
    "step62": (WT + "/.pdca/issue-104-105/rv1/step62", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step62.md": "d1b180fa984c437e1086fc5074a5f5550106a5d8b4d0af1aed9c39d0c389dbc3",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214",
        "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
        "earlyfault_predicate62.py": "1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c",
        "run_step62.py": "12962e980fe6dd204acc5368d0b66c9e912569e17ceef06be3a9b3d0521723aa",
        "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
    }),
}""")
# metadata faultinline
rep("""                     ("faultdiag", "metadata-inspector-faultdiag.log"),""",
"""                     ("faultdiag", "metadata-inspector-faultdiag.log"),
                     ("faultinline", "metadata-inspector-faultinline.log"),""")
# fixture-faultinline checks after readasync decl check
rep("""check("fixture-readasync-decl", "public static Task<int> ReadAsync()" in fault_fixture)""",
"""check("fixture-readasync-decl", "public static Task<int> ReadAsync()" in fault_fixture)
inline_fixture = read(STEP + "/fixture-faultinline/Reader.cs")
check("fixture-inline-no-rca-step63", "new TaskCompletionSource<int>()" in inline_fixture
      and "RunContinuationsAsynchronously" not in inline_fixture.split("public static Task<int> ReadAsync()")[1].split("CompletePending")[0])
check("fixture-inline-badmessage-step63", "class BadMessageException : Exception" in inline_fixture
      and "public override string Message" in inline_fixture
      and "DIAG_MESSAGE_GETTER_ATTEMPT" in inline_fixture
      and 'throw new InvalidOperationException("second-exception-from-Message-getter-step63-diag")' in inline_fixture)
check("fixture-inline-faultpendingbadmessage", "FaultPendingBadMessage" in inline_fixture
      and "TrySetException(new BadMessageException())" in inline_fixture)
check("fixture-inline-readasync-decl", "public static Task<int> ReadAsync()" in inline_fixture)""")
# host inline check replacing no-inline check
rep("""check("host-no-inline-before-modes", '"before"' not in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and '"inline"' not in host.split("IsPendingMode")[1].split("ThreadId")[0])""",
"""check("host-faultinline-mode-and-gate", 'm == "faultinline"' in host
      and "REGISTER_INLINE_GATE_BEFORE" in host and "REGISTER_INLINE_GATE_DONE" in host
      and "HOST_DEFERRED_OBSERVED_INLINE" in host and "bool inlineFault" in host
      and "expectedOrigin = 2" in host
      and host.find("REGISTER_INLINE_GATE_DONE") < host.find("Task continuation = e.Task.ContinueWith")
      and host.find("Reader.FaultPendingBadMessage()") < host.find("Task continuation = e.Task.ContinueWith"))""")
# faultinline runs section before FAULTREG_ORDER
inline_section = '''INLINE_ORDER = ["TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False", "REGISTER_INLINE_GATE_BEFORE",
                "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
                "RESUME_TRACE stage=1", "RESUME_TRACE stage=4", "CLR_CONTINUATION_DEFERRED",
                "CONTINUATION_REGISTERED", "CORO_PROBE_BEFORE token=", "HOST_YIELD_OBSERVED",
                "HOST_DEFERRED_OBSERVED_INLINE", "HOST_YIELD_ACK", "RESUME_TRACE stage=11",
                "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
                "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
                "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
                "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
                "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultinline-001.log", "run-faultinline-002.log", "run-faultinline-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, INLINE_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    ga = next((ln for ln in out.splitlines() if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
    gb = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_BEFORE ")), "")
    gd = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_DONE ")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    cr = next((ln for ln in out.splitlines() if ln.startswith("CONTINUATION_REGISTERED ")), "")
    yo = next((ln for ln in out.splitlines() if ln.startswith("HOST_YIELD_OBSERVED ")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultinline-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultinline"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31061" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "inlineFault") == "1" and fld(rl, "inlineAlready") == "1"
          and fld(rl, "inlineGateRet") == "1" and fld(rl, "earlyFault") == "0"
          and fld(rl, "deferredBeforeAck") == "0"
          and fld(rl, "continuationResult") == "-2147483647" and fld(rl, "ack_result") == FAULT_RESULT
          and fld(rl, "loopDispatched") == "0"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "InteropProbe.BadMessageException"
          and fld(rl, "faultMessage") == "<message-getter-threw>"
          and fld(rl, "faultMessageDiag") == "caught-threw"
          and fld(rl, "faultSecondType") == "System.InvalidOperationException"
          and fld(rl, "faultSecondMessage") == "second-exception-from-Message-getter-step63-diag", rl[:220])
    check(f"{name}-faultinline-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "InteropProbe.BadMessageException"
          and fld(fe, "innerMessage") == "<message-getter-threw>"
          and fld(fe, "messageDiag") == "caught-threw"
          and fld(fe, "secondType") == "System.InvalidOperationException"
          and fld(fe, "secondMessage") == "second-exception-from-Message-getter-step63-diag"
          and fld(fe, "faultCode") == "31061")
    check(f"{name}-getter-actually-threw-after-ack-on-A",
          out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 1
          and fld(ga, "secondThrowType") == "System.InvalidOperationException"
          and fld(ga, "secondThrowMessage") == "second-exception-from-Message-getter-step63-diag"
          and fld(ga, "thread") == fld(a_enter, "thread")
          and out.find("HOST_YIELD_ACK") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT ") < out.find("TASK_FAULT_EXTRACT ")
          and out.find("CORO_PROBE_AFTER ") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT "))
    check(f"{name}-pending-then-faulted-inside-registration",
          fld(gb, "taskCompletedBeforeGate") == "False"
          and fld(gb, "taskStatusBeforeGate") == "WaitingForActivation"
          and fld(gd, "gateRet") == "1" and fld(gd, "taskCompletedAfterGate") == "True"
          and fld(gd, "taskStatusAfterGate") == "Faulted"
          and fld(gb, "handle") == fld(gd, "handle") == fld(cont, "handle")
          and fld(gb, "token") == fld(gd, "token") == fld(cont, "token")
          and fld(cont, "antecedentStatus") == "Faulted"
          and fld(cr, "continuationEnterSoFar") == "1" and fld(cr, "antecedentCompleted") == "True"
          and out.find("REGISTER_INLINE_GATE_DONE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CONTINUATION_REGISTERED") < out.find("HOST_YIELD_OBSERVED"))
    check(f"{name}-inline-same-thread-tid",
          fld(cont, "osTid") == fld(a_enter, "osTid") == fld(gb, "osTid") == fld(gd, "osTid")
          and fld(s4, "osTid") == fld(a_enter, "osTid")
          and "CHECK_PASS inline continuation osTid=" in out)
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "inlineAlready") == "True" and fld(dob, "inlineGateRet") == "1"
          and fld(dob, "outcome") == "1" and fld(dob, "acked") == "0"
          and fld(dob, "claim") == "0" and fld(dob, "resume_count") == "0"
          and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "bridgeFaultCode") == "0" and fld(dob, "bridgeIsFaulted") == "0"
          and fld(dob, "antecedentStatus") == "Faulted"
          and fld(yo, "taskState") == "Completed" and fld(yo, "outcome") == "1"
          and fld(yo, "acked") == "0" and fld(yo, "claim") == "0"
          and out.count("HOST_FAULTING_GATE_BEFORE_ACK") == 0
          and out.count("HOST_FAULT_GATE_DONE_BEFORE_ACK") == 0
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid") == fld(cont, "osTid"))

'''
rep('FAULTREG_ORDER =', inline_section + 'FAULTREG_ORDER =')
# summaries
rep("""check("fault-summary-runs", fault_summary.count("run=faultbefore-") == 3""",
"""check("fault-summary-runs", fault_summary.count("run=faultinline-") == 3
      and fault_summary.count("run=faultbefore-") == 3""")
rep("""check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 9
      and reg.count("exit=0 expected_exit=0") == 5)""",
"""check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 18
      and reg.count("exit=0 expected_exit=0") == 6)""")
rep('for name in ["compat-step62.log", "task-start-compat-step62.log"]:','for name in ["compat-step63.log", "task-start-compat-step63.log"]:')
rep('ff = os.path.join(LOGS, "first-failed", "verify-step62-firstpass.log")','ff = os.path.join(LOGS, "first-failed", "verify-step63-firstpass.log")')
rep('with open(os.path.join(LOGS, "verify-step62.log"), "w", encoding="utf-8") as fh:','with open(os.path.join(LOGS, "verify-step63.log"), "w", encoding="utf-8") as fh:')
rep('fh.write(f"# verify step62 recorded','fh.write(f"# verify step63 recorded')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted verifier; size",os.path.getsize(P))
