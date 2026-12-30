#!/usr/bin/env python3
"""Adapt verify_step61 copy to verify_step62: step62 paths/HEAD/PLAN,
step61 pins, host faultbefore checks, credited faultbefore run checks
(deferred stage4 before ack, ack origin=2 delivery, getter after ack on
thread A), faultdiag/fault/after regressions retained, updated summary
counts (predicate 5 accept/9 reject) and first-pass snapshot path."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step62/verify_step62.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="7a3af1cd04dda2a16d79a4cdcbed147ae1e2f72650993ccad06b2f172c317e61", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
def repall(old,new,expected):
    global t
    c=t.count(old); assert c==expected,(c,expected,old[:160]); t=t.replace(old,new)
rep('"""Step 61 independent verifier:', '"""Step 62 independent verifier:')
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step61"','STEP = WT + "/.pdca/issue-104-105/rv1/step62"')
rep('HEAD_EXPECTED = "0581d61c0bc48ada74bfc9733b536a8ae54c5013"','HEAD_EXPECTED = "a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841"')
rep('PLAN_SHA = "455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214"','PLAN_SHA = "8da2aee1c0a9fc83d2c927c20d268e0af3c33ddd7e32e1afcba672e33d16ac60"')
repall("plan-step61-boundary.md","plan-step62-boundary.md",1)
repall("logs/verify-step61.log","logs/verify-step62.log",1)
rep('"verify-step61.log"','"verify-step62.log"')
repall("compat-step61.log","compat-step62.log",2)
rep("verify-step61-firstpass.log","verify-step62-firstpass.log")
rep("# verify step61 recorded","# verify step62 recorded")
# step61 pins in PINS dict (insert before closing of step24 entry block end)
rep('''    "step24": (WT + "/.pdca/issue-104-105/rv1/step24", {
        "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
        "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
    }),
}''',
    '''    "step24": (WT + "/.pdca/issue-104-105/rv1/step24", {
        "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
        "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
    }),
    "step61": (WT + "/.pdca/issue-104-105/rv1/step61", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step61.md": "e57213bb52ad3ecf1e4347c2a9ea593666d0edfd14deb3af17872638f7da5379",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d",
        "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
        "diag_predicate61.py": "c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec",
        "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
    }),
}''')
# host faultbefore static check after faultdiag-mode check
rep('''check("host-faultdiag-mode-and-gate", 'm == "faultdiag"' in host and "Reader.FaultPendingBadMessage()" in host)''',
    '''check("host-faultdiag-mode-and-gate", 'm == "faultdiag"' in host and "Reader.FaultPendingBadMessage()" in host)
check("host-faultbefore-mode-and-gate", 'm == "faultbefore"' in host
      and "HOST_FAULTING_GATE_BEFORE_ACK" in host
      and "HOST_FAULT_GATE_DONE_BEFORE_ACK" in host
      and "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in host
      and host.find("HOST_FAULTING_GATE_BEFORE_ACK") < host.find("HOST_YIELD_ACK")
      and "bool earlyFault" in host and "expectedOrigin = 2" in host)''')
# credited faultbefore section inserted before FAULTREG_ORDER line
early_section = '''EARLY_ORDER = ["HOST_YIELD_OBSERVED", "HOST_FAULTING_GATE_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=1", "RESUME_TRACE stage=4", "CLR_CONTINUATION_DEFERRED",
               "HOST_FAULT_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
               "HOST_YIELD_ACK", "RESUME_TRACE stage=11", "RESUME_TRACE stage=6",
               "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
               "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
               "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultbefore-001.log", "run-faultbefore-002.log", "run-faultbefore-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, EARLY_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    ga = next((ln for ln in out.splitlines() if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
    gateb = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE_BEFORE_ACK")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultbefore-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultbefore"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31061" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "earlyFault") == "1" and fld(rl, "deferredBeforeAck") == "1"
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
          and fld(rl, "faultSecondMessage") == "second-exception-from-Message-getter-step61-diag", rl[:220])
    check(f"{name}-faultbefore-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "InteropProbe.BadMessageException"
          and fld(fe, "innerMessage") == "<message-getter-threw>"
          and fld(fe, "messageDiag") == "caught-threw"
          and fld(fe, "secondType") == "System.InvalidOperationException"
          and fld(fe, "secondMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(fe, "faultCode") == "31061")
    check(f"{name}-getter-actually-threw-after-ack-on-A",
          out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 1
          and fld(ga, "secondThrowType") == "System.InvalidOperationException"
          and fld(ga, "secondThrowMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(ga, "thread") == fld(a_enter, "thread")
          and out.find("HOST_YIELD_ACK") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT ") < out.find("TASK_FAULT_EXTRACT ")
          and out.find("CORO_PROBE_AFTER ") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT "))
    check(f"{name}-fault-published-before-ack-same-task",
          fld(gateb, "faultRet") == "1" and fld(gateb, "taskStatus") == "Faulted"
          and fld(gateb, "acked") == "0" and fld(gateb, "outcome") == "1"
          and fld(gateb, "claim") == "0" and fld(gateb, "resume_count") == "0"
          and fld(gateb, "faultExtracts") == "0" and fld(gateb, "bridgeFaultCode") == "0"
          and fld(cont, "antecedentStatus") == "Faulted"
          and out.find("HOST_FAULT_GATE_DONE_BEFORE_ACK") < out.find("HOST_YIELD_ACK"))
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "deferredSignaled") == "True" and fld(dob, "outcome") == "1"
          and fld(dob, "acked") == "0" and fld(dob, "claim") == "0"
          and fld(dob, "resume_count") == "0" and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "bridgeFaultCode") == "0" and fld(dob, "bridgeIsFaulted") == "0"
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid")
          and fld(rl, "afterTid") != fld(cont, "osTid"))

'''
rep("FAULTREG_ORDER = [m for m in FAULT_ORDER if m != \"DIAG_MESSAGE_GETTER_ATTEMPT \"]",
    early_section + "FAULTREG_ORDER = [m for m in FAULT_ORDER if m != \"DIAG_MESSAGE_GETTER_ATTEMPT \"]")
# summary counts
rep('''check("fault-summary-runs", fault_summary.count("run=faultdiag-") == 3''',
    '''check("fault-summary-runs", fault_summary.count("run=faultbefore-") == 3
      and fault_summary.count("run=faultdiag-") == 3''')
rep('''check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 6
      and reg.count("exit=0 expected_exit=0") == 4)''',
    '''check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 9
      and reg.count("exit=0 expected_exit=0") == 5)''')
# compat names already repall step61->step62 (8 occurrences includes compat-step61.log x2 and verify-step61.log x2 etc)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"verifier adapted sha256={sha(P)}")
