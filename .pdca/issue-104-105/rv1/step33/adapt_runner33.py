#!/usr/bin/env python3
"""Derive run_step33.py from the pristine accepted step32 runner."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/issue-104-105/rv1/step32/run_step32.py"
DST=WT+"/.pdca/issue-104-105/rv1/step33/run_step33.py"
t=open(SRC,encoding="utf-8").read()
def must(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n>=cnt,(n,old[:200])
    t=t.replace(old,new) if cnt<0 else t.replace(old,new,cnt)
def must_all(old,new,expected):
    global t
    n=t.count(old)
    assert n==expected,(n,expected,old[:200])
    t=t.replace(old,new)
def slice_replace(start,end,new,incl_end=True):
    global t
    i=t.find(start); assert i>=0,start[:120]
    j=t.find(end,i); assert j>=0,end[:120]
    if incl_end: j+=len(end)
    t=t[:i]+new+t[j:]

# 1. global renames
must_all("step32","step33",t.count("step32"))
must_all("Step32","Step33",t.count("Step32"))
must("kolt_cancel_native.py","kolt_race_native.py",1)
must("cancel_predicate32.py","race_predicate33.py",1)
must_all("libcancelawait.so","libraceawait.so",t.count("libcancelawait.so"))
must("cancelawait-capability.json","raceawait-capability.json",1)
must("cancel-summary.log","race-summary.log",-1)

# 2. docstring
slice_replace('"""Step 32 runner:','"""\nimport datetime','''"""Step 33 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (accepted step-32 compiler segment: synchronized
claim protocol + cancel branch + retained fault branch + success
branch in the resume segment; compiler file identical to step 32)
-> legacy LLVM 14 coroutine lowering -> native object -> native
bridge -> managed adapter -> real CLR Task<int> awaited from
generated code, with controlled overlapping success/cancellation
race attempts after the proven yield acknowledgement.

Race runs (fixture-race, mode=race-success / race-cancel on the
RaceHost executable, same canonical library): after HOST_ACK_RETURN
(acked=1) and three pending loop dispatches, two dedicated OS
threads ENTER terminal attempts for the SAME pending task
(RaceCompletePending TrySetResult vs RaceCancelPending ->
CTS.Cancel callback TrySetCanceled). Fixture gates make the losing
attempt active/blocked inside its attempt while the winner's
terminal transition returns; both ENTER seqs precede the winner
TRY_RETURN seq (checked independently by race_predicate33.py).
Exactly one TrySet wins; the same generated frame resumes exactly
once via the single claim point with the winner outcome
(seed+35 success with result extraction, or pure canceled
-987654322/32031 without result/fault extraction). Sequential
step-32 cancel runs (mode=cancel on CancelHost), fault regression
(mode=fault on FaultHost, same library) and after success
regression (mode=after on CancelHost, same library) are preserved
without race credit; fastcompleted/obtain controls exit 0 without
claim/race paths. The race predicate accepts race traces under
their race modes and sequential traces under their sequential
modes, and rejects cross-mode traces and controls. Unsupported
samples exit 1 with no output file. Exit 0 iff every required run
behaved as above. Every run gets its own log under step33/logs/
with argv/cwd/exit/stdout/stderr and UTC start/end; pinned
user-local LLVM 14 by absolute path with the recorded
LD_LIBRARY_PATH.
"""
import datetime''')

# 3. constants: STEP32 root + RACE_HOST + step32 pins
must('STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"',
     'STEP32 = WT + "/.pdca/issue-104-105/rv1/step32"\nSTEP31 = WT + "/.pdca/issue-104-105/rv1/step31"',1)
must('CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"',
     'CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"\nRACE_HOST = BUILD + "/host-race-out/RaceHost"',1)
must("STEP31_PINS = {",
     '''STEP32_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP31_PINS = {''',1)
must('for label, base, pins in [("step31-pin", STEP31, STEP31_PINS),',
     'for label, base, pins in [("step32-pin", STEP32, STEP32_PINS),\n                              ("step31-pin", STEP31, STEP31_PINS),',1)

# 4. fixture tags: add race everywhere the 4-tag tuple appears
must_all('("completed", "pending", "fault", "cancel")',
         '("completed", "pending", "fault", "cancel", "race")',
         t.count('("completed", "pending", "fault", "cancel")'))
# fixture build loop tag list (multiline form)
must('for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),\n                ("fault", "fixture-fault"), ("cancel", "fixture-cancel")]:',
     'for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),\n                ("fault", "fixture-fault"), ("cancel", "fixture-cancel"), ("race", "fixture-race")]:',1)
# all_eq comprehension must include cancel+race identities
must('all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)\n                 for t in ("completed", "pending", "fault"))',
     'all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)\n                 for t in ("completed", "pending", "fault", "cancel", "race"))',1)

# 5. host-race build after host-cancel build
must('''if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \\
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")''',
     '''if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \\
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")
if dotnet_build(STEP + "/host-race/RaceHost.csproj",
                BUILD + "/host-race-out", "build-host-race.log") != 0 \\
        or not os.path.isfile(RACE_HOST):
    failures.append("build-host-race")''',1)

# 6. race order helpers before canonical build section
must("# --- canonical cancel build + runs ----------------------------------------------",
'''def race_success_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=race-success", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def race_cancel_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=race-cancel", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------''',1)

# 7. canonical runs: sequential cancel x2 (regression) + race-success x2 + race-cancel x2
slice_replace('    for label, seed in [("seed7-run1", "7"), ("seed7-run2", "7"),',
              '    for label, seed in [("seed7", "7"), ("seed0", "0")]:\n        rc, out, _ = run([FAULT_HOST, "fault", LIB, seed],',
'''    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "cancel", LIB, seed],
                         f"run-cancel-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"sequential Step32 cancel regression (no race credit) cancel-{label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 (ack proven before the cancellation request on the same task; terminal Canceled observed)")
        rl = result_line_of(out)
        ok_order = cancel_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"cancel-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \\
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \\
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \\
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \\
                or "RACE_ATTEMPT_ENTER" in out:
            failures.append(f"run-cancel-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([RACE_HOST, "race-success", LIB, seed],
                         f"run-race-success-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"race-success run {label} seed={seed} expected {expected} outcomeKind=0 cancelFlag=0 raceSuccessRet=1 raceCancelRet=0 (both attempts ENTER after ack on distinct OS threads; success wins; overlap seq predicate checked by race_predicate33 receipts)")
        rl = result_line_of(out)
        ok_order = race_success_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"race-success-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_RESULT_EXTRACT ") >= 0
                             and out.find("TASK_RESULT_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \\
                or "outcomeKind=0" not in rl or "cancelFlag=0" not in rl or "cancelCode=0" not in rl \\
                or "raceSuccessRet=1" not in rl or "raceCancelRet=0" not in rl or "origin=1" not in rl \\
                or "resultExtracts=1" not in rl or "cancelExtracts=0" not in rl or "faultExtracts=0" not in rl \\
                or "bridgeResult=1" not in rl or "bridgeCancelCode=0" not in rl or "bridgeIsFaulted=1" not in rl \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_RESULT_EXTRACT ") != 1 or "TASK_CANCEL_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=RanToCompletion" not in out \\
                or out.count("RACE_ATTEMPT_ENTER who=success") != 1 or out.count("RACE_ATTEMPT_ENTER who=cancel") != 1 \\
                or out.count("RACE_SUCCESS_TRY_RETURN") != 1 or out.count("RACE_CANCEL_TRY_RETURN") != 1:
            failures.append(f"run-race-success-{label}")
    for label, seed in [("seed7", "7"), ("seed10", "10")]:
        rc, out, _ = run([RACE_HOST, "race-cancel", LIB, seed],
                         f"run-race-cancel-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"race-cancel run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 raceSuccessRet=0 raceCancelRet=1 (both attempts ENTER after ack on distinct OS threads; cancel wins; overlap seq predicate checked by race_predicate33 receipts)")
        rl = result_line_of(out)
        ok_order = race_cancel_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"race-cancel-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \\
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \\
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \\
                or "raceSuccessRet=0" not in rl or "raceCancelRet=1" not in rl \\
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \\
                or out.count("RACE_ATTEMPT_ENTER who=success") != 1 or out.count("RACE_ATTEMPT_ENTER who=cancel") != 1 \\
                or out.count("RACE_SUCCESS_TRY_RETURN") != 1 or out.count("RACE_CANCEL_TRY_RETURN") != 1:
            failures.append(f"run-race-cancel-{label}")
''',incl_end=False)

# 8. race summary note block
slice_replace('    fh.write("note: cancel order =',
              'print("race-summary.log: written")',
'''    fh.write("note: sequential cancel regression (mode=cancel, CancelHost) = accepted step-32 ack->cancel ordering on the same library, no race credit. "
             "race-success/race-cancel (RaceHost, fixture-race, same library) = ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN (acked=1) < loop dispatch x3 (Pending) "
             "< HOST_RACE_REQUESTING (WaitingForActivation, bridgeReleaseBefore=0) < two dedicated-thread RACE_ATTEMPT_ENTER events on distinct OS tids "
             "< winner TRY_RETURN (tryOk=True) < loser TRY_RETURN (tryOk=False) with the overlap seq predicate in race_predicate33 < continuation (antecedentStatus = winner) "
             "< claim stage6 origin=1 < probe_after < winner extraction (TASK_RESULT_EXTRACT result=35 for success / TASK_CANCEL_EXTRACT 32031 for cancel) < single handle release < stage2/3 < reprobe stage9 < destroys < token release < retired stage10 x2 < RESULT. "
             "faultreg = retained step-31 ack->fault ordering on the same library (faultKind=2, cancel query negative). after regression = sequential CompletePending success on CancelHost (outcomeKind=0). "
             "fastcompleted/obtain controls have no probes/fault-or-cancel queries and earn no race credit; no migration credit is claimed for any step-33 run.\\n")
''')

# 9. predicate receipts block
slice_replace("# --- cancel predicate receipts ----------------------------------------------------",
              'print("regression-race-summary.log: written")',
'''# --- race predicate receipts ----------------------------------------------------
regression_summary = []
for tag, mode, logname, expect_rc in [
    ("race-success-seed7", "race-success", "run-race-success-seed7.log", 0),
    ("race-cancel-seed7", "race-cancel", "run-race-cancel-seed7.log", 0),
    ("cancel-seed7", "cancel", "run-cancel-seed7.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("race-success-on-race-cancel", "race-success", "run-race-cancel-seed7.log", 1),
    ("race-cancel-on-race-success", "race-cancel", "run-race-success-seed7.log", 1),
    ("cancel-on-race-cancel", "cancel", "run-race-cancel-seed7.log", 1),
    ("race-success-on-cancel", "race-success", "run-cancel-seed7.log", 1),
    ("race-cancel-on-after", "race-cancel", "run-after-seed7.log", 1),
    ("fault-on-race-cancel", "fault", "run-race-cancel-seed7.log", 1),
    ("after-on-race-success", "after", "run-race-success-seed7.log", 1),
    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
]:
    rc, out, _ = run(["python3", PREDICATE, mode, LOGS + "/" + logname],
                     f"regression-{tag}.log", timeout=60,
                     extra=f"race predicate mode={mode} trace={logname} expected_exit={expect_rc}\\n")
    line = (out or "").strip().splitlines()[0] if (out or "").strip() else ""
    regression_summary.append((tag, mode, logname, rc, expect_rc, line))
    if rc != expect_rc:
        failures.append(f"predicate-{tag}")
with open(os.path.join(LOGS, "regression-race-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# race predicate receipts recorded_utc={now()}\\n")
    for tag, mode, logname, rc, expect_rc, line in regression_summary:
        fh.write(f"case={tag} mode={mode} trace={logname} exit={rc} expected_exit={expect_rc} {line}\\n")
    fh.write("note: race traces accepted (exit 0) under race-success/race-cancel only; sequential cancel/fault/after traces accepted under their own modes only; "
             "cross-mode traces and the fastcompleted control rejected (exit 1) -- race modes additionally require both ENTER seqs before the winner TRY_RETURN seq on distinct OS tids, "
             "so acceptance cannot be an artifact of a single outcome value or of a sequential second call.\\n")
print("regression-race-summary.log: written")''')

open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"len",len(t))
