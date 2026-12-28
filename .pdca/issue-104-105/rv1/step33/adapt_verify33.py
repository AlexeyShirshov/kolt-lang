#!/usr/bin/env python3
"""Derive verify_step33.py from the pristine accepted step32 verifier."""
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/issue-104-105/rv1/step32/verify_step32.py"
DST=WT+"/.pdca/issue-104-105/rv1/step33/verify_step33.py"
t=open(SRC,encoding="utf-8").read()
def must(old,new,cnt=1):
    global t
    n=t.count(old); assert n>=cnt,(n,old[:200])
    t=t.replace(old,new) if cnt<0 else t.replace(old,new,cnt)
def must_all(old,new):
    global t
    n=t.count(old); assert n>=1,old[:200]
    t=t.replace(old,new)

# globals first
must_all("step32","step33")
t=t.replace("Step32","Step33")
must_all("cancel-summary.log","race-summary.log")
must("531a2aa4e2dee710e9e758b7106fb40aabcd8e94","fd42fd405389a8f172eee8d33a83ee6b0423d242",1)
must("df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93","11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba",1)
must("cancelawait-capability.json","raceawait-capability.json",1)

# step32 pins entry at head of PINS
must('PINS = {\n    "step31": (WT + "/.pdca/issue-104-105/rv1/step31", {',
'''PINS = {
    "step32": (WT + "/.pdca/issue-104-105/rv1/step32", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    }),
    "step31": (WT + "/.pdca/issue-104-105/rv1/step31", {''',1)

# metadata race tag
must('                     ("cancel", "metadata-inspector-cancel.log"),\n                     ("step24", "metadata-inspector-step24.log")]:',
     '                     ("cancel", "metadata-inspector-cancel.log"),\n                     ("race", "metadata-inspector-race.log"),\n                     ("step24", "metadata-inspector-step24.log")]:',1)

# race fixture/host source checks after fixture-cancel-no-result-access
must('check("fixture-cancel-no-result-access", ".Result" not in cancel_fixture)',
'''check("fixture-cancel-no-result-access", ".Result" not in cancel_fixture)
race_fixture = read(STEP + "/fixture-race/Reader.cs")
check("fixture-race-readasync-decl", "public static Task<int> ReadAsync()" in race_fixture)
check("fixture-race-attempts",
      "RaceCompletePending" in race_fixture and "RaceCancelPending" in race_fixture
      and "ArmRace" in race_fixture and "TrySetResult" in race_fixture
      and "TrySetCanceled(cts.Token)" in race_fixture and "cts.Cancel()" in race_fixture
      and "RunContinuationsAsynchronously" in race_fixture)
check("fixture-race-gates",
      "_successEntered" in race_fixture and "_cancelCallbackEntered" in race_fixture
      and "_cancelCallbackRelease" in race_fixture and "_successGateRelease" in race_fixture
      and "RACE_ATTEMPT_ENTER" in race_fixture and "Interlocked.Increment(ref _raceSeq)" in race_fixture
      and 'gate=blocked_before_try' in race_fixture)
check("fixture-race-no-result-access", ".Result" not in race_fixture)''',1)

# host race checks (append after host-cancel-mode-pending check)
must('check("host-cancel-mode-pending", \'"cancel"\' in host.split("IsPendingMode")[1].split("ThreadId")[0])',
'''check("host-cancel-mode-pending", '"cancel"' in host.split("IsPendingMode")[1].split("ThreadId")[0])
check("host-race-modes", '"race-success"' in host and '"race-cancel"' in host
      and "HOST_RACE_REQUESTING" in host and "HOST_RACE_JOINED" in host
      and "Reader.RaceCompletePending(35)" in host and "Reader.RaceCancelPending()" in host
      and "#if RACE_FIXTURE" in host and "race-success-thread" in host and "race-cancel-thread" in host)''',1)

# sequential cancel run list (step33 logs: seed7/seed0)
must('for name in ["run-cancel-001.log", "run-cancel-002.log", "run-cancel-seed0.log", "run-cancel-seed10.log"]:',
     'for name in ["run-cancel-seed7.log", "run-cancel-seed0.log"]:',1)

# race section before section 5
must("# 5. success regression + controls",
'''# 4c. race runs (step 33 credited runs)
def _race_overlap(out, winner, loser):
    lines = out.splitlines()
    bad = []
    def get(tag, who):
        lst = [ln for ln in lines if ln.startswith(tag + " ") and fld(ln, "who") == who]
        if len(lst) != 1:
            bad.append(f"{tag} who={who} count={len(lst)}")
        return lst[0] if lst else ""
    es = get("RACE_ATTEMPT_ENTER", "success")
    ec = get("RACE_ATTEMPT_ENTER", "cancel")
    ws = get("RACE_SUCCESS_TRY_RETURN" if winner == "success" else "RACE_CANCEL_TRY_RETURN", winner)
    ls = get("RACE_CANCEL_TRY_RETURN" if winner == "success" else "RACE_SUCCESS_TRY_RETURN", loser)
    def iv(line, key, tag):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            bad.append(f"{tag} {key} unparseable")
            return -1
    seq_es, seq_ec = iv(es, "seq", "enter-success"), iv(ec, "seq", "enter-cancel")
    seq_w, seq_l = iv(ws, "seq", "winner-try"), iv(ls, "seq", "loser-try")
    if not (seq_es < seq_w and seq_ec < seq_w):
        bad.append(f"both ENTER seqs ({seq_es},{seq_ec}) not < winner TRY_RETURN seq {seq_w}")
    if not (seq_l > seq_w):
        bad.append(f"loser TRY_RETURN seq {seq_l} not > winner seq {seq_w}")
    if fld(ws, "tryOk") != "True" or fld(ls, "tryOk") != "False":
        bad.append(f"tryOk winner={fld(ws, 'tryOk')} loser={fld(ls, 'tryOk')}")
    a_line = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    a_tid = fld(a_line, "osTid")
    tid_s, tid_c = fld(es, "osTid"), fld(ec, "osTid")
    if len({tid_s, tid_c, a_tid}) != 3:
        bad.append(f"ENTER tids success/cancel/A={tid_s}/{tid_c}/{a_tid} not pairwise distinct")
    if fld(ws, "osTid") != fld(es if winner == "success" else ec, "osTid"):
        bad.append("winner TRY_RETURN tid != winner ENTER tid")
    if fld(ls, "osTid") != fld(ec if winner == "success" else es, "osTid"):
        bad.append("loser TRY_RETURN tid != loser ENTER tid")
    req_i = out.find("HOST_RACE_REQUESTING ")
    if req_i < 0 or out.find(es) < req_i or out.find(ec) < req_i:
        bad.append("a race ENTER precedes HOST_RACE_REQUESTING")
    return (not bad), ("; ".join(bad) if bad else f"enterSeqs={seq_es}/{seq_ec} winnerSeq={seq_w} loserSeq={seq_l} tids={tid_s}/{tid_c} aTid={a_tid}")

RACE_SUCCESS_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
                      "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
                      "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_RESULT_EXTRACT ",
                      "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
                      "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
                      "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-race-success-seed7.log", 7), ("run-race-success-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, RACE_SUCCESS_ORDER)
    ok_ov, ov_detail = _race_overlap(out, "success", "cancel")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_REQUESTING")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    ae = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    res_i = out.find("TASK_RESULT_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-success-win-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "race-success"
          and fld(rl, "result") == str(seed + 35) and fld(rl, "outcomeKind") == "0"
          and fld(rl, "outcomeCode") == "0" and fld(rl, "cancelFlag") == "0" and fld(rl, "cancelCode") == "0"
          and fld(rl, "raceSuccessRet") == "1" and fld(rl, "raceCancelRet") == "0"
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "resultExtracts") == "1" and fld(rl, "cancelExtracts") == "0" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "bridgeResult") == "1" and fld(rl, "bridgeCancelCode") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648", rl[:220])
    check(f"{name}-race-overlap", ok_ov, ov_detail)
    check(f"{name}-ack-before-race-same-task",
          fld(ae, "acked") == "1" and fld(ae, "outcome") == "0" and fld(ae, "claim") == "0"
          and fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0" and fld(req, "acked") == "1"
          and fld(req, "intendedWinner") == "success"
          and fld(gate, "winnerRet") == "1" and fld(gate, "loserRet") == "0"
          and fld(gate, "taskStatus") == "RanToCompletion"
          and fld(cont, "antecedentStatus") == "RanToCompletion")
    check(f"{name}-cancel-callback-gate-evidence",
          out.count("RACE_CANCEL_CALLBACK_ENTER ") == 1
          and "callbackReleased=True" in out
          and out.count("RACE_SUCCESS_GATE_RELEASED ") == 1)
    check(f"{name}-result-extract-binding",
          out.count("TASK_RESULT_EXTRACT ") == 1 and "result=35" in out
          and out.count("TASK_CANCEL_EXTRACT ") == 0 and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(rl, "raceSuccessOsTid") not in (None, fld(rl, "raceCancelOsTid"), fld(rl, "aTid")))
    check(f"{name}-release-only-after-result-extract",
          0 <= res_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

RACE_CANCEL_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
                     "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
                     "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
                     "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
                     "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-race-cancel-seed7.log", 7), ("run-race-cancel-seed10.log", 10)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, RACE_CANCEL_ORDER)
    ok_ov, ov_detail = _race_overlap(out, "cancel", "success")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_REQUESTING")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    ae = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancel-win-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "race-cancel"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3" and fld(rl, "faultCode") == "32031"
          and fld(rl, "cancelFlag") == "1" and fld(rl, "cancelCode") == "32031"
          and fld(rl, "raceSuccessRet") == "0" and fld(rl, "raceCancelRet") == "1"
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648", rl[:220])
    check(f"{name}-race-overlap", ok_ov, ov_detail)
    check(f"{name}-ack-before-race-same-task",
          fld(ae, "acked") == "1" and fld(ae, "outcome") == "0" and fld(ae, "claim") == "0"
          and fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0" and fld(req, "acked") == "1"
          and fld(req, "intendedWinner") == "cancel"
          and fld(gate, "winnerRet") == "1" and fld(gate, "loserRet") == "0"
          and fld(gate, "taskStatus") == "Canceled"
          and fld(cont, "antecedentStatus") == "Canceled")
    check(f"{name}-success-gate-evidence",
          out.count("RACE_SUCCESS_GATE_RELEASED ") == 1
          and "gateReleased=True" in out
          and out.count("RACE_CANCEL_GATE_RELEASED ") == 1
          and "successEntered=True" in out)
    check(f"{name}-cancel-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(rl, "raceSuccessOsTid") not in (None, fld(rl, "raceCancelOsTid"), fld(rl, "aTid")))
    check(f"{name}-release-only-after-cancel-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1
          and out.find("HOST_RACE_REQUESTING ") < rel_i)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

# 5. success regression + controls''',1)

# summaries counts
must('check("cancel-summary-runs", cancel_summary.count("run=cancel-") == 4',
     'check("race-summary-runs", cancel_summary.count("run=cancel-") == 2\n      and cancel_summary.count("run=race-success-") == 2\n      and cancel_summary.count("run=race-cancel-") == 2',1)
must('check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 6\n      and reg.count("exit=0 expected_exit=0") == 3)',
     'check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 8\n      and reg.count("exit=0 expected_exit=0") == 5)',1)

open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"len",len(t))
