#!/usr/bin/env python3
"""Adapt step32 runner copy to step65 runner: credited mode cancelmig
(3 runs on the cancel host: ack-first cancel 32031 with in-coroutine
probe_before on A / probe_after distinct on B, A alive, cancellation
extracted on B), cancel/faultreg/after regressions, predicate
5 accept / 14 reject receipts (cancelmig rejects the original step32
cancel traces lacking cancelMig fields), sensitivity call in cancelmig
mode on the cancel host, Step32+Step64 pins, Step65 inspector."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step65/run_step65.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('"""Step 32 runner: actual .kolt','"""Step 65 runner (cancelmig credited; step32 cancel protocol byte-identical): actual .kolt')
rep("Every run gets its own log under step32/logs/","Every run gets its own log under step65/logs/")
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step32"','STEP = WT + "/.pdca/issue-104-105/rv1/step65"')
rep('PREDICATE = STEP + "/cancel_predicate32.py"','PREDICATE = STEP + "/cancelmig_predicate65.py"')
rep("""STEP31 = WT + "/.pdca/issue-104-105/rv1/step31\"""",
"""STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"
STEP32 = WT + "/.pdca/issue-104-105/rv1/step32"
STEP64 = WT + "/.pdca/issue-104-105/rv1/step64\"""")
# Step32+Step64 pins after STEP31_PINS
rep("""STEP30_PINS = {""",
"""STEP32_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "cancel_predicate32.py": "473a12053616e94883dea7f7af5d2dbc1a5061778124c928cbf86d776ebd65c9",
    "run_step32.py": "69ef395293aa03717b108d8f0100d76991b2fe34684730af1a6e3c9e9dbd2470",
    "verify_step32.py": "04b8c4866bcb2775bae30d63bf0f885fa22e0682d3a5de31a5629f3f6a7f4306",
}
STEP64_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step64.md": "db707fb1107397a23869e2ee8a545f03cae0dcb5720162a47d315b21ac3c38fc",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5",
    "faultmig_predicate64.py": "c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98",
    "run_step64.py": "1931828cfed23ca9ee70ec83327a4ba824494ffebcbc8f9254d2603b5c7b565f",
    "verify_step64.py": "ddb187d7271dfad8e3df55bb166fa5f16f020fda7964566d0eec5441b5fcf157",
}
STEP30_PINS = {""")
rep("""                              ("step24-pin", STEP24, STEP24_PINS)]:""",
"""                              ("step24-pin", STEP24, STEP24_PINS),
                               ("step32-pin", STEP32, STEP32_PINS),
                               ("step64-pin", STEP64, STEP64_PINS)]:""")
assert t.count("plan-step32-boundary.md")>=1
t=t.replace("plan-step32-boundary.md","plan-step65-boundary.md")
t=t.replace("Step32Inspector","Step65Inspector")
# cancelmig order function before canonical build section
rep("""# --- canonical cancel build + runs ----------------------------------------------""",
"""def cancelmig_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancelmig", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------""")
# credited cancelmig loop before cancel loop
rep("""    for label, seed in [("seed7-run1", "7"), ("seed7-run2", "7"),
                        ("seed0", "0"), ("seed10", "10")]:""",
"""    for label, seed, logname in [("seed7-run1", "7", "run-cancelmig-001.log"),
                                 ("seed7-run2", "7", "run-cancelmig-002.log"),
                                 ("seed0", "0", "run-cancelmig-seed0.log")]:
        rc, out, _ = run([CANCEL_HOST, "cancelmig", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancelmig run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=1 origin=1 (probe_before TID A -> suspend return -> ack stage5 deferred -> loop Pending -> same Task Canceled after ack -> continuation on distinct B stage1/stage6 -> probe_after distinct B same frame A alive -> cancellation extracted on B exactly once)\\n")
        rl = result_line_of(out)
        ok_order = cancelmig_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"cancelmig-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        m_bt = re.search(r"\\bbeforeTid=(\\d+)", rl)
        m_at = re.search(r"\\bafterTid=(\\d+)", rl)
        m_cx = re.search(r"\\bcancelExtractOsTid=(\\d+)", rl)
        tids_ok = bool(m_bt and m_at and m_cx and m_at.group(1) != m_bt.group(1) and m_at.group(1) == m_cx.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \\
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \\
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \\
                or "cancelMig=1" not in rl \\
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "aAliveAtAfter=1" not in rl or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \\
                or out.count("RESUME_TRACE stage=5 ") != 1 or out.count("RESUME_TRACE stage=4 ") != 0:
            failures.append(f"run-cancelmig-{label}")
    for label, seed in [("seed7-run1", "7"), ("seed7-run2", "7"),
                        ("seed0", "0"), ("seed10", "10")]:""")
# summary file rename + notes
assert t.count("cancel-summary.log")>=2
t=t.replace("cancel-summary.log","cancelmig-summary.log")
t=t.replace("# canonical cancel + faultreg/after-regression + fastcompleted/obtain runs",
            "# canonical cancelmig (credited) + cancel/faultreg/after-regression + fastcompleted/obtain runs")
rep("""             "no cancel, fault or handoff credit; no migration credit is claimed for any step-32 run.\\n")""",
"""             "no cancel, fault or handoff credit; cancelmig runs are the only credited migration runs of step 65 (step-32 cancel runs earn no migration credit).\\n")""")
rep("""    fh.write("note: cancel order = ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN (acked=1) < loop dispatch x3 \"""",
"""    fh.write("note: cancelmig order = probe_before on A < suspend return < ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN (acked=1) < loop dispatch x3 "
             "(Pending) < HOST_CANCEL_REQUESTING < HOST_CANCEL_REQUEST_RETURNED (same task terminally Canceled) < continuation on B "
             "(antecedentStatus=Canceled) < claim stage6 origin=1 < probe_after distinct B A alive < TASK_CANCEL_EXTRACT on B "
             "(32031) < single handle release < stage2/3 < reprobe stage9 < destroys < token release "
             "< retired stage10 x2 < RESULT (cancelMig=1). cancel order = ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN (acked=1) < loop dispatch x3 \"""")
# predicate cases
rep("""for tag, mode, logname, expect_rc in [
    ("cancel-001", "cancel", "run-cancel-001.log", 0),""",
"""for tag, mode, logname, expect_rc in [
    ("cancelmig-001", "cancelmig", "run-cancelmig-001.log", 0),
    ("cancelmig-seed0", "cancelmig", "run-cancelmig-seed0.log", 0),
    ("cancel-001", "cancel", "run-cancel-001.log", 0),""")
rep("""    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
    ("cancel-on-obtain", "cancel", "run-obtain-001.log", 1),
]:""",
"""    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
    ("cancel-on-obtain", "cancel", "run-obtain-001.log", 1),
    ("cancelmig-on-cancel", "cancelmig", "run-cancel-001.log", 1),
    ("cancelmig-on-fault", "cancelmig", "run-faultreg-seed7.log", 1),
    ("cancelmig-on-after", "cancelmig", "run-after-seed7.log", 1),
    ("cancelmig-on-fastcompleted", "cancelmig", "run-fastcompleted-001.log", 1),
    ("cancelmig-on-obtain", "cancelmig", "run-obtain-001.log", 1),
    ("cancel-on-cancelmig", "cancel", "run-cancelmig-001.log", 1),
    ("fault-on-cancelmig", "fault", "run-cancelmig-001.log", 1),
    ("after-on-cancelmig", "after", "run-cancelmig-001.log", 1),
]:""")
rep("""    fh.write("note: cancel traces accepted (exit 0) under cancel; faultreg trace accepted under fault; after trace \"""",
"""    fh.write("note: cancelmig traces accepted (exit 0) only under cancelmig (distinct in-coroutine TIDs A->B on the cancellation path required; the original step32 cancel traces are rejected under cancelmig for missing cancelMig fields); cancel traces accepted under cancel; faultreg trace accepted under fault; after trace \"""")
rep("""             "three traces print result=-987654322/outcomeKind=3, result=-987654321/faultKind=2 and result=42 \"""",
"""             "the traces print result=-987654322/outcomeKind=3 (cancel/cancelmig), result=-987654321/faultKind=2 and result=42 \"""")
# sensitivity in cancelmig mode on cancel host
rep("""    expected = "RESULT=OK " if mode == "cancel" else "RESULT=OK_NO_CALL \"""",
"""    expected = "RESULT=OK " if mode in ("cancel", "cancelmig") else "RESULT=OK_NO_CALL \"""")
rep("""    if mode == "cancel" and f"result={CANCEL_RESULT}" not in (out or ""):""",
"""    if mode in ("cancel", "cancelmig") and f"result={CANCEL_RESULT}" not in (out or ""):""")
rep('sens_call_out = sens_variant("call", CALL_SRC, "cancel")','sens_call_out = sens_variant("call", CALL_SRC, "cancelmig")')
rep("""             f"cancelFlag={grab(sens_call_out, 'cancelFlag')}\\n")""",
"""             f"cancelFlag={grab(sens_call_out, 'cancelFlag')} cancelMig={grab(sens_call_out, 'cancelMig')} cancelExtractOsTid={grab(sens_call_out, 'cancelExtractOsTid')}\\n")""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted runner cancelmig; size",os.path.getsize(P))
