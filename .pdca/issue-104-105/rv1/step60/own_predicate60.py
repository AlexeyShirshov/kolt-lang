#!/usr/bin/env python3
"""Step 60 predicate (evidence helper only; sequential/late/race/gc modes retained; step36 own-resume/own-teardown, step59 gc-own-resume and step60 gc-own-teardown modes added).

Usage: own_predicate60.py <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|gc-own-resume|gc-own-teardown> <runner-log-file>
Parses the --- stdout --- section. Common pending-mode invariants are
the accepted step-32 predicate (genuine suspension with in-coroutine
probes on A, yield ack proven before any gate, loop progress while
Pending, exactly one claimed resume origin=1, live reprobe refusal
stage 9, destroys/token release/retired stage 10).

race-success additionally requires the genuine overlap evidence:
  - HOST_RACE_REQUESTING after HOST_ACK_RETURN (acked=1) with
    bridgeReleaseBefore=0 and taskStatusBefore=WaitingForActivation;
  - exactly one RACE_ATTEMPT_ENTER per side (success/cancel), on
    pairwise distinct OS tids, both distinct from loop owner A;
  - both ENTER seqs strictly precede the winner's TRY_RETURN seq
    (both attempts had entered before either terminal transition
    returned), and the loser's TRY_RETURN seq follows the winner's
    (loser attempt was active, not begun after termination);
  - winner tryOk=True, loser tryOk=False, RESULT raceSuccessRet/
    raceCancelRet match, HOST_RACE_GATE_DONE winner/loser match;
  - success-intended gate evidence (cancel callback entered and
    blocked, then released after the success try) / cancel-intended
    gate evidence symmetric;
  - terminal outcome exactly the winner's: RanToCompletion result
    extraction seed+35 (race-success) or Canceled cancel extraction
    32031 (race-cancel), continuation antecedentStatus matching,
    exactly one claimed resume of the same frame.

A sequential cancel/after/fault trace must be rejected in a race
mode and vice versa. Exit 0 = accepted for the mode; exit 1 = rejected.
"""
import re
import sys

DEFERRED = "-2147483647"
RETIRED = "-2147483648"
FAULT_RESULT = "-987654321"
FAULT_CODE = "31031"
CANCEL_RESULT = "-987654322"
CANCEL_CODE = "32031"


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def fld_int(line, key):
    v = fld(line, key)
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def stdout_of(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    return m.group(1) if m else text


def idx(out, marker):
    return out.find(marker)


def race_events(lines, tag):
    return [ln for ln in lines if ln.startswith(tag + " ")]


def evaluate_late(lines, rl, out):
    reasons = []
    def count(marker):
        return out.count(marker)
    def one(tag):
        lst = [ln for ln in lines if ln.startswith(tag)]
        return lst[0] if lst else ""
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    if "CHECK_FAIL" in out:
        reasons.append("trace contains CHECK_FAIL")
    if "Unhandled exception" in out:
        reasons.append("trace contains Unhandled exception")
    # genuine yield: one pending query, one registration, probe_before only
    q = exactly("TASK_QUERY_COMPLETED", 1)
    if fld(q, "handle") != "1" or fld(q, "taskId") != "1" or fld(q, "completed") != "False":
        reasons.append("single is_completed query does not bind handle=1/taskId=1/completed=False")
    reg = exactly("CONTINUATION_REGISTERED", 1)
    if fld(reg, "handle") != "1" or fld(reg, "taskId") != "1" or fld(reg, "antecedentCompleted") != "False"             or fld(reg, "continuationEnterSoFar") != "0" or fld(reg, "registrations") != "1":
        reasons.append("CONTINUATION_REGISTERED does not bind the pending same task/token")
    tok = fld(reg, "token")
    if tok in (None, "0x0"):
        reasons.append("registered token missing")
    before = exactly("CORO_PROBE_BEFORE ", 1)
    if count("CORO_PROBE_AFTER ") != 0:
        reasons.append("CORO_PROBE_AFTER present (resume segment entered despite teardown)")
    if fld(before, "token") != tok or fld(before, "seq") != "1" or fld(before, "childframe") in (None, "0x0"):
        reasons.append("probe_before token/childframe/seq mismatch")
    child = fld(before, "childframe")
    ackret = exactly("HOST_ACK_RETURN", 1)
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1"             or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")
    # teardown while still pending (all before completion request)
    tb = exactly("HOST_LATE_TEARDOWN_BEGIN", 1)
    if fld(tb, "token") != tok or fld(tb, "child") != child or fld(tb, "taskStatusBefore") != "WaitingForActivation"             or fld(tb, "acked") != "1" or fld(tb, "outcome") != "0" or fld(tb, "claim") != "0"             or fld(tb, "resumeCount") != "0" or fld(tb, "bridgeReleaseBefore") != "0"             or fld(tb, "bridgeResultBefore") != "0" or fld(tb, "continuationEnter") != "0"             or fld(tb, "invocationId") != "1" or fld(tb, "handle") != "1" or fld(tb, "taskId") != "1":
        reasons.append("HOST_LATE_TEARDOWN_BEGIN does not prove pre-teardown pending/yielded state bound to same token/child")
    task_obj_id = fld(tb, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("teardown_begin taskObjectId missing")
    dc = exactly("HOST_LATE_DESTROY_CHILD", 1)
    dp = exactly("HOST_LATE_DESTROY_PARENT", 1)
    parent = fld(dp, "parent")
    if fld(dc, "token") != tok or fld(dc, "child") != child or fld(dc, "destroyCountAfter") != "1"             or fld(dc, "taskStatus") != "WaitingForActivation" or fld(dc, "continuationEnter") != "0":
        reasons.append("HOST_LATE_DESTROY_CHILD does not prove exactly-once child destroy while pending")
    if fld(dp, "token") != tok or fld(dp, "child") != child or fld(dp, "destroyCountAfter") != "2"             or fld(dp, "taskStatus") != "WaitingForActivation" or fld(dp, "continuationEnter") != "0"             or parent in (None, "0x0", child):
        reasons.append("HOST_LATE_DESTROY_PARENT does not prove exactly-once parent destroy while pending")
    if count("HOST_DESTROY_CHILD") != 0 or count("HOST_DESTROY_PARENT") != 0:
        reasons.append("old-mode destroy markers present in late trace (repeat/ambiguous destroy)")
    trel = exactly("HOST_LATE_TOKEN_RELEASE", 1)
    hrel = exactly("HOST_LATE_HANDLE_RELEASE", 1)
    if fld(trel, "token") != tok or fld(trel, "first") != "1" or fld(trel, "bridgeTokenRelease") != "1"             or fld(trel, "bridgeTokenCreate") != "1" or fld(trel, "continuationEnter") != "0":
        reasons.append("HOST_LATE_TOKEN_RELEASE does not prove exactly-once token release in teardown")
    if fld(hrel, "first") != "1" or fld(hrel, "liveRoots") != "0" or fld(hrel, "releaseCount") != "1"             or fld(hrel, "retiredClaimAtTeardown") != "0" or fld(hrel, "taskStatusViaFixture") != "WaitingForActivation"             or fld(hrel, "sameTaskObject") != "True":
        reasons.append("HOST_LATE_HANDLE_RELEASE does not prove exactly-once handle release while fixture task still pending")
    tc = exactly("HOST_LATE_TEARDOWN_COMPLETE", 1)
    if fld(tc, "token") != tok or fld(tc, "retiredClaim") != "0" or fld(tc, "bridgeTokenCreate") != "1"             or fld(tc, "bridgeTokenRelease") != "1" or fld(tc, "bridgeRelease") != "0" or fld(tc, "bridgeResult") != "0"             or fld(tc, "bridgeRegister") != "1" or fld(tc, "continuationEnter") != "0"             or fld(tc, "taskStatus") != "WaitingForActivation" or fld(tc, "destroys") != "2"             or fld(tc, "taskObjectId") != task_obj_id:
        reasons.append("HOST_LATE_TEARDOWN_COMPLETE does not prove teardown finished before completion with retired claim 0")
    cg = exactly("HOST_LATE_COMPLETING_GATE", 1)
    if fld(cg, "taskStatusBefore") != "WaitingForActivation" or fld(cg, "retiredClaim") != "0"             or fld(cg, "continuationEnter") != "0" or fld(cg, "token") != tok:
        reasons.append("HOST_LATE_COMPLETING_GATE does not prove completion begins only after teardown")
    gd = exactly("HOST_LATE_GATE_COMPLETED", 1)
    if fld(gd, "completeRet") != "1" or fld(gd, "taskStatus") != "RanToCompletion"             or fld(gd, "sameTaskObject") != "True" or fld(gd, "retiredClaim") != "0":
        reasons.append("HOST_LATE_GATE_COMPLETED does not prove same Task terminal RanToCompletion after teardown")
    # actual late continuation delivery (not manual probe, not absence)
    cont = exactly("CLR_CONTINUATION_ENTER", 1)
    if fld(cont, "handle") != "1" or fld(cont, "taskId") != "1" or fld(cont, "token") != tok             or fld(cont, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_ENTER is not bound to the same handle/taskId/token with RanToCompletion antecedent")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id             or fld(ident, "sameAsLateSnapshot") != "True" or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object identity to the teardown snapshot")
    a_enter = one("THREAD_A_ENTER")
    if fld(cont, "osTid") in (None, fld(a_enter, "osTid")):
        reasons.append("late continuation osTid equals loop owner A (not a distinct CLR delivery thread)")
    alive = one("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")
    if fld(alive, "aThreadAlive") != "True":
        reasons.append("loop owner A not alive at late continuation enter")
    s10 = exactly("RESUME_TRACE stage=10 ", 1)
    if fld(s10, "token") != tok or fld(s10, "retired") != "1" or fld(s10, "entry") != "resume_token":
        reasons.append("stage10 retired trace is not the resume_token entry for the same token")
    if count("RESUME_TRACE stage=1 ") != 0 or count("RESUME_TRACE stage=2") != 0             or count("RESUME_TRACE stage=3") != 0 or count("RESUME_TRACE stage=6") != 0             or count("RESUME_TRACE stage=9") != 0:
        reasons.append("live claim/resume traces present in late trace (resume was granted)")
    if count("RESUME_TRACE stage=5") != 1 or count("RESUME_TRACE stage=4") != 0 or count("RESUME_TRACE stage=11") != 1:
        reasons.append("deferred/ack traces inconsistent (expected stage11=1 stage5=1 stage4=0)")
    aft = exactly("CLR_CONTINUATION_AFTER_TRAMPOLINE", 1)
    if fld(aft, "trampoline_result") != RETIRED or fld(aft, "token") != tok:
        reasons.append("continuation trampoline result is not the retired refusal for the same token")
    if count("CLR_CONTINUATION_RETIRED") != 1:
        reasons.append("CLR_CONTINUATION_RETIRED count != 1 (actual delivery not classified retired)")
    if count("HOST_TRAMPOLINE_REPROBE") != 0 or count("HOST_RETIRED_PROBE") != 0:
        reasons.append("manual trampoline/retired probes present in late trace (credit must come from actual continuation)")
    if count("TASK_RESULT_EXTRACT") != 0 or count("TASK_FAULT_EXTRACT") != 0 or count("TASK_CANCEL_EXTRACT") != 0:
        reasons.append("outcome extraction occurred after teardown (second terminal outcome)")
    if count("BRIDGE_ENTER op=release") != 0 or count("BRIDGE_ENTER op=result_i32") != 0             or count("BRIDGE_ENTER op=is_faulted") != 0 or count("BRIDGE_ENTER op=fault_code") != 0             or count("BRIDGE_ENTER op=is_canceled") != 0 or count("BRIDGE_ENTER op=cancel_code") != 0:
        reasons.append("generated resume segment bridge calls occurred after teardown")
    if count("RACE_ATTEMPT_ENTER") != 0:
        reasons.append("race events present in late trace (mode confusion)")
    wait = exactly("HOST_LATE_OUTCOME_WAIT", 1)
    if fld(wait, "signaled") != "True" or fld(wait, "continuationEnter") != "1"             or fld(wait, "continuationAfter") != "1" or fld(wait, "trampolineResult") != RETIRED:
        reasons.append("HOST_LATE_OUTCOME_WAIT does not prove the actual continuation completed the trampoline call")
    obs = exactly("HOST_LATE_OBSERVED", 1)
    if fld(obs, "token") != tok or fld(obs, "taskObjectId") != task_obj_id             or fld(obs, "retiredClaimAtTeardown") != "0" or fld(obs, "retiredClaimAfterLate") != "0"             or fld(obs, "sameTaskObject") != "True" or fld(obs, "fixtureStatus") != "RanToCompletion"             or fld(obs, "destroys") != "2" or fld(obs, "tokenReleaseSecond") != "0"             or fld(obs, "handleReleaseSecond") != "0" or fld(obs, "bridgeTokenRelease") != "1"             or fld(obs, "releaseCount") != "1" or fld(obs, "liveRoots") != "0"             or fld(obs, "trampolineResult") != RETIRED:
        reasons.append("HOST_LATE_OBSERVED does not prove unchanged retired claim and exactly-once teardown after the late callback")
    # bridge token release prints: exactly ret=1 (teardown) then ret=0 (second attempt after callback)
    trel_lines = [ln for ln in lines if ln.startswith("TOKEN_RELEASE ")]
    if len(trel_lines) != 2 or fld(trel_lines[0], "ret") != "1" or fld(trel_lines[1], "ret") != "0"             or fld(trel_lines[0], "token") != tok or fld(trel_lines[1], "token") != tok:
        reasons.append(f"TOKEN_RELEASE lines={trel_lines} expected exactly ret=1 then ret=0 for same token")
    # strict causal order (gate_completed excluded: pool continuation may print first)
    order = ["SUPERVISOR_START mode=late", "THREAD_A_ENTER", "HOST_CALLING_GENERATED",
             "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_LATE_TEARDOWN_BEGIN", "HOST_LATE_DESTROY_CHILD", "HOST_LATE_DESTROY_PARENT",
             "HOST_LATE_TOKEN_RELEASE", "HOST_LATE_HANDLE_RELEASE", "HOST_LATE_TEARDOWN_COMPLETE",
             "HOST_LATE_COMPLETING_GATE", "CLR_CONTINUATION_ENTER", "CLR_CONTINUATION_IDENTITY",
             "RESUME_TRACE stage=10 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
             "HOST_LATE_OUTCOME_WAIT", "HOST_LATE_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"late order violated indices={idxs} markers={order}")
    # RESULT binding
    if fld(rl, "result") != "none_retired" or fld(rl, "trampolineResult") != RETIRED             or fld(rl, "claim") != "0" or fld(rl, "resume_count") != "0" or fld(rl, "origin") != "0"             or fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0" or fld(rl, "handleRelease") != "1/0"             or fld(rl, "retiredClaim") != "0" or fld(rl, "continuationEnter") != "1"             or fld(rl, "continuationAfter") != "1" or fld(rl, "invocations") != "1"             or fld(rl, "bridgeRead") != "1" or fld(rl, "bridgeIsCompleted") != "1"             or fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeRelease") != "0"             or fld(rl, "bridgeRegister") != "1" or fld(rl, "bridgeIsFaulted") != "0"             or fld(rl, "bridgeFaultCode") != "0" or fld(rl, "bridgeIsCanceled") != "0"             or fld(rl, "bridgeCancelCode") != "0" or fld(rl, "bridgeTokenCreate") != "1"             or fld(rl, "bridgeTokenRelease") != "1" or fld(rl, "allocRoots") != "1"             or fld(rl, "releaseCount") != "1" or fld(rl, "loopDispatched") != "3"             or fld(rl, "taskObjectId") != task_obj_id or fld(rl, "antecedentStatus") != "RanToCompletion"             or fld(rl, "sameTaskObject") != "True" or fld(rl, "aAliveAtContinuationEnter") != "1":
        reasons.append("RESULT late fields inconsistent (claim/resume/destroys/releases/bridges/identity)")
    if fld(rl, "seed") is None:
        reasons.append("RESULT seed missing")
    return reasons

def evaluate_own_teardown(lines, rl, out):
    reasons = []
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    if "CHECK_FAIL" in out:
        reasons.append("trace contains CHECK_FAIL")
    if "Unhandled exception" in out:
        reasons.append("trace contains Unhandled exception")
    q = exactly("TASK_QUERY_COMPLETED", 1)
    if fld(q, "handle") != "1" or fld(q, "taskId") != "1" or fld(q, "completed") != "False":
        reasons.append("single is_completed query does not bind handle=1/taskId=1/completed=False")
    reg = exactly("CONTINUATION_REGISTERED", 1)
    if fld(reg, "handle") != "1" or fld(reg, "taskId") != "1" or fld(reg, "antecedentCompleted") != "False" or fld(reg, "continuationEnterSoFar") != "0" or fld(reg, "registrations") != "1":
        reasons.append("CONTINUATION_REGISTERED does not bind the pending same task/token")
    tok = fld(reg, "token")
    if tok in (None, "0x0"):
        reasons.append("registered token missing")
    before = exactly("CORO_PROBE_BEFORE ", 1)
    if count("CORO_PROBE_AFTER ") != 0:
        reasons.append("CORO_PROBE_AFTER present (resume segment entered despite teardown winning)")
    if fld(before, "token") != tok or fld(before, "seq") != "1" or fld(before, "childframe") in (None, "0x0"):
        reasons.append("probe_before token/childframe/seq mismatch")
    child = fld(before, "childframe")
    ackret = exactly("HOST_ACK_RETURN", 1)
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    a_tid = fld(a_enter, "osTid")
    ob = exactly("HOST_OWN_BEGIN", 1)
    if fld(ob, "token") != tok or fld(ob, "child") != child or fld(ob, "taskStatusBefore") != "WaitingForActivation" or fld(ob, "acked") != "1" or fld(ob, "outcome") != "0" or fld(ob, "claim") != "0" or fld(ob, "resumeCount") != "0" or fld(ob, "bridgeReleaseBefore") != "0" or fld(ob, "bridgeResultBefore") != "0" or fld(ob, "continuationEnter") != "0" or fld(ob, "liveRoots") != "1" or fld(ob, "ownershipState") != "0" or fld(ob, "intendedWinner") != "teardown" or fld(ob, "handle") != "1" or fld(ob, "taskId") != "1":
        reasons.append("HOST_OWN_BEGIN does not prove post-yield pending state bound to same token/child with ownership OPEN and teardown intended")
    task_obj_id = fld(ob, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("HOST_OWN_BEGIN taskObjectId missing")
    parent = fld(ob, "parent")
    td_enter = exactly("OWN_TEARDOWN_ATTEMPT_ENTER", 1)
    td_tid = fld(td_enter, "osTid")
    if fld(td_enter, "token") != tok or fld(td_enter, "mode") != "own-teardown" or td_tid in (None, a_tid):
        reasons.append("OWN_TEARDOWN_ATTEMPT_ENTER not bound to same token on a thread distinct from A")
    cont = exactly("CLR_CONTINUATION_ENTER", 1)
    cont_tid = fld(cont, "osTid")
    if fld(cont, "handle") != "1" or fld(cont, "taskId") != "1" or fld(cont, "token") != tok or fld(cont, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_ENTER is not bound to the same handle/taskId/token with RanToCompletion antecedent")
    if cont_tid in (None, a_tid, td_tid):
        reasons.append("continuation osTid is not distinct from A and teardown attempt thread")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object identity to the HOST_OWN_BEGIN snapshot")
    cb = exactly("OWN_CALLBACK_ATTEMPT_ENTER", 1)
    if fld(cb, "token") != tok or fld(cb, "beforeTrampoline") != "True" or fld(cb, "osTid") != cont_tid:
        reasons.append("OWN_CALLBACK_ATTEMPT_ENTER is not the same actual continuation held before the trampoline")
    if not (idx(out, td_enter) < idx(out, cb)):
        reasons.append("teardown attempt did not enter before the callback attempt (attempt intervals do not overlap in the required order)")
    if not (idx(out, cb) < idx(out, "OWN_TEARDOWN_CLOSE_CALLING")):
        reasons.append("callback attempt was not already entered when teardown called the ownership gate")
    won = exactly("OWNERSHIP_TEARDOWN_WON", 1)
    cc = exactly("OWN_TEARDOWN_CLOSE_RETURNED", 1)
    if fld(won, "token") != tok or fld(won, "osTid") != td_tid or fld(won, "ret") != "1" or fld(won, "state_after") != "TEARDOWN_CLOSED":
        reasons.append("OWNERSHIP_TEARDOWN_WON does not prove the teardown thread closed ownership OPEN->CLOSED for the same token")
    if fld(cc, "closeRet") != "1" or fld(cc, "ownershipState") != "2" or fld(cc, "callbackEnteredSignaled") != "True":
        reasons.append("OWN_TEARDOWN_CLOSE_RETURNED does not bind closeRet=1/state=2 to the already-entered callback attempt")
    if count("OWNERSHIP_RESUME_ACQUIRED") != 0 or count("OWNERSHIP_TEARDOWN_HELD") != 0 or count("OWNERSHIP_RESUME_RELEASED") != 0:
        reasons.append("callback-won ownership events present in own-teardown trace (mode confusion / wrong winner)")
    refused = exactly("OWNERSHIP_RESUME_REFUSED_CLOSED", 1)
    if fld(refused, "token") != tok or fld(refused, "osTid") != cont_tid or fld(refused, "result") != "refused_closed":
        reasons.append("OWNERSHIP_RESUME_REFUSED_CLOSED is not the same token refused on the continuation thread")
    won_seq, ref_seq = iv(won, "seq"), iv(refused, "seq")
    if won_seq is None or ref_seq is None or not (won_seq < ref_seq):
        reasons.append(f"ownership seq order violated won={won_seq} refused={ref_seq} (refusal must be decided after the teardown close)")
    s12 = exactly("RESUME_TRACE stage=12 ", 1)
    if fld(s12, "token") != tok or fld(s12, "entry") != "resume_token" or fld(s12, "ownership") != "teardown_closed":
        reasons.append("stage12 trace is not the resume_token teardown-closed refusal for the same token")
    if count("RESUME_TRACE stage=1 ") != 0 or count("RESUME_TRACE stage=2") != 0 or count("RESUME_TRACE stage=3") != 0 or count("RESUME_TRACE stage=6") != 0 or count("RESUME_TRACE stage=9") != 0 or count("RESUME_TRACE stage=10 ") != 0:
        reasons.append("live/retired claim traces present in own-teardown trace (resume or wrong refusal path was taken)")
    if count("RESUME_TRACE stage=5") != 1 or count("RESUME_TRACE stage=11") != 1 or count("RESUME_TRACE stage=4") != 0:
        reasons.append("deferred/ack traces inconsistent (expected stage11=1 stage5=1 stage4=0)")
    aft = exactly("CLR_CONTINUATION_AFTER_TRAMPOLINE", 1)
    if fld(aft, "trampoline_result") != RETIRED or fld(aft, "token") != tok:
        reasons.append("continuation trampoline result is not the refusal sentinel for the same token")
    if count("CLR_CONTINUATION_RETIRED") != 1:
        reasons.append("CLR_CONTINUATION_RETIRED count != 1 (actual delivery not classified refused)")
    if count("HOST_TRAMPOLINE_REPROBE") != 0 or count("HOST_RETIRED_PROBE") != 0:
        reasons.append("manual trampoline/retired probes present (credit must come from actual continuation)")
    if count("TASK_RESULT_EXTRACT") != 0 or count("TASK_FAULT_EXTRACT") != 0 or count("TASK_CANCEL_EXTRACT") != 0:
        reasons.append("outcome extraction occurred after teardown won (second terminal outcome)")
    if count("BRIDGE_ENTER op=release") != 0 or count("BRIDGE_ENTER op=result_i32") != 0 or count("BRIDGE_ENTER op=is_faulted") != 0 or count("BRIDGE_ENTER op=fault_code") != 0 or count("BRIDGE_ENTER op=is_canceled") != 0 or count("BRIDGE_ENTER op=cancel_code") != 0:
        reasons.append("generated resume segment bridge calls occurred in own-teardown trace")
    if count("HOST_LATE_") != 0 or count("HOST_GC_") != 0 or count("RACE_ATTEMPT_ENTER") != 0 or count("HOST_RACE_") != 0:
        reasons.append("late/gc/race markers present in own-teardown trace (mode confusion)")
    dc = exactly("HOST_OWN_DESTROY_CHILD", 1)
    dp = exactly("HOST_OWN_DESTROY_PARENT", 1)
    if fld(dc, "token") != tok or fld(dc, "child") != child or fld(dc, "destroyCountAfter") != "1" or fld(dc, "osTid") != a_tid:
        reasons.append("HOST_OWN_DESTROY_CHILD does not prove exactly-once child destroy on loop owner A after the gate win")
    if fld(dp, "token") != tok or fld(dp, "parent") != parent or fld(dp, "destroyCountAfter") != "2" or fld(dp, "osTid") != a_tid:
        reasons.append("HOST_OWN_DESTROY_PARENT does not prove exactly-once parent destroy on loop owner A")
    if count("HOST_DESTROY_CHILD ") != 0 or count("HOST_DESTROY_PARENT ") != 0:
        reasons.append("generic success destroys present in own-teardown trace (repeat/ambiguous destroy)")
    trel = exactly("HOST_OWN_TOKEN_RELEASE", 1)
    hrel = exactly("HOST_OWN_HANDLE_RELEASE", 1)
    if fld(trel, "token") != tok or fld(trel, "first") != "1" or fld(trel, "retiredClaimAtTeardown") != "0":
        reasons.append("HOST_OWN_TOKEN_RELEASE does not prove exactly-once token release in teardown")
    if fld(hrel, "first") != "1" or fld(hrel, "liveRoots") != "0" or fld(hrel, "releaseCount") != "1":
        reasons.append("HOST_OWN_HANDLE_RELEASE does not prove exactly-once handle release")
    tc = exactly("HOST_OWN_TEARDOWN_COMPLETE", 1)
    if fld(tc, "token") != tok or fld(tc, "retiredClaim") != "0" or fld(tc, "ownershipState") != "2" or fld(tc, "destroys") != "2":
        reasons.append("HOST_OWN_TEARDOWN_COMPLETE does not prove teardown finished with ownership CLOSED before the callback was released")
    rel_cb = exactly("OWN_CALLBACK_ATTEMPT_RELEASED", 1)
    if fld(rel_cb, "token") != tok or fld(rel_cb, "teardownCompleteSignaled") != "True" or fld(rel_cb, "osTid") != cont_tid:
        reasons.append("OWN_CALLBACK_ATTEMPT_RELEASED does not prove the held continuation was released only after teardown complete")
    ow = exactly("HOST_OWN_OUTCOME_WAIT", 1)
    if fld(ow, "signaled") != "True" or fld(ow, "trampolineResult") != RETIRED:
        reasons.append("HOST_OWN_OUTCOME_WAIT does not prove the refused continuation completed the trampoline call")
    obs = exactly("HOST_OWN_OBSERVED", 1)
    if fld(obs, "token") != tok or fld(obs, "taskObjectId") != task_obj_id or fld(obs, "teardownRet") != "1" or fld(obs, "teardownJoined") != "True" or fld(obs, "teardownOsTid") != td_tid or fld(obs, "retiredClaimAtTeardown") != "0" or fld(obs, "retiredClaimAfterRefusal") != "0" or fld(obs, "ownershipStateAtTeardown") != "2" or fld(obs, "ownershipStateAfterRefusal") != "2" or fld(obs, "sameTaskObject") != "True" or fld(obs, "destroys") != "2" or fld(obs, "tokenReleaseSecond") != "0" or fld(obs, "handleReleaseSecond") != "0" or fld(obs, "bridgeTokenRelease") != "1" or fld(obs, "releaseCount") != "1" or fld(obs, "liveRoots") != "0" or fld(obs, "trampolineResult") != RETIRED:
        reasons.append("HOST_OWN_OBSERVED does not prove unchanged retired claim, persistent TEARDOWN_CLOSED, joined teardown thread and exactly-once teardown after the refusal")
    trel_lines = [ln for ln in lines if ln.startswith("TOKEN_RELEASE ")]
    if len(trel_lines) != 2 or fld(trel_lines[0], "ret") != "1" or fld(trel_lines[1], "ret") != "0" or fld(trel_lines[0], "token") != tok or fld(trel_lines[1], "token") != tok:
        reasons.append(f"TOKEN_RELEASE lines={trel_lines} expected exactly ret=1 then ret=0 for same token")
    order = ["SUPERVISOR_START mode=own-teardown", "THREAD_A_ENTER", "HOST_CALLING_GENERATED",
             "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
             "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
             "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
             "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
             "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
             "OWN_CALLBACK_ATTEMPT_RELEASED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
             "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
             "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"own-teardown order violated indices={idxs} markers={order}")
    if fld(rl, "result") != "none_closed" or fld(rl, "trampolineResult") != RETIRED or fld(rl, "claim") != "0" or fld(rl, "resume_count") != "0" or fld(rl, "origin") != "0" or fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0" or fld(rl, "handleRelease") != "1/0" or fld(rl, "retiredClaim") != "0" or fld(rl, "ownershipState") != "2" or fld(rl, "ownTeardownRet") != "1" or fld(rl, "ownTeardownJoined") != "True" or fld(rl, "continuationEnter") != "1" or fld(rl, "continuationAfter") != "1" or fld(rl, "invocations") != "1" or fld(rl, "bridgeRead") != "1" or fld(rl, "bridgeIsCompleted") != "1" or fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeRegister") != "1" or fld(rl, "bridgeIsFaulted") != "0" or fld(rl, "bridgeFaultCode") != "0" or fld(rl, "bridgeIsCanceled") != "0" or fld(rl, "bridgeCancelCode") != "0" or fld(rl, "bridgeTokenCreate") != "1" or fld(rl, "bridgeTokenRelease") != "1" or fld(rl, "allocRoots") != "1" or fld(rl, "releaseCount") != "1" or fld(rl, "loopDispatched") != "3" or fld(rl, "taskObjectId") != task_obj_id or fld(rl, "antecedentStatus") != "RanToCompletion" or fld(rl, "sameTaskObject") != "True" or fld(rl, "aAliveAtContinuationEnter") != "1" or fld(rl, "teardownOsTid") != td_tid or fld(rl, "continuationOsTid") != cont_tid:
        reasons.append("RESULT own-teardown fields inconsistent (claim/resume/destroys/releases/bridges/ownership/identity/tids)")
    if fld(rl, "seed") is None:
        reasons.append("RESULT seed missing")
    return reasons


def evaluate_gc_teardown(lines, rl, out):
    """Step 60: teardown wins under forced GC. Same refusal evidence as
    evaluate_own_teardown (clone below) PLUS the forced-GC interval:
    a gen2 CollectionCount rise between the two HOST_GCTEARDOWN snapshots
    (both with ownershipState=TEARDOWN_CLOSED=2, the callback entered and
    held before the trampoline, teardown not returned, claim never
    granted), strictly after OWNERSHIP_TEARDOWN_WON and before destroys
    and before the callback delivery/refusal. Credited only from the
    observed rise inside the interval, never from a GC.Collect call."""
    reasons = []
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    if "CHECK_FAIL" in out:
        reasons.append("trace contains CHECK_FAIL")
    if "Unhandled exception" in out:
        reasons.append("trace contains Unhandled exception")
    q = exactly("TASK_QUERY_COMPLETED", 1)
    if fld(q, "handle") != "1" or fld(q, "taskId") != "1" or fld(q, "completed") != "False":
        reasons.append("single is_completed query does not bind handle=1/taskId=1/completed=False")
    reg = exactly("CONTINUATION_REGISTERED", 1)
    if fld(reg, "handle") != "1" or fld(reg, "taskId") != "1" or fld(reg, "antecedentCompleted") != "False" or fld(reg, "continuationEnterSoFar") != "0" or fld(reg, "registrations") != "1":
        reasons.append("CONTINUATION_REGISTERED does not bind the pending same task/token")
    tok = fld(reg, "token")
    if tok in (None, "0x0"):
        reasons.append("registered token missing")
    before = exactly("CORO_PROBE_BEFORE ", 1)
    if count("CORO_PROBE_AFTER ") != 0:
        reasons.append("CORO_PROBE_AFTER present (resume segment entered despite teardown winning)")
    if fld(before, "token") != tok or fld(before, "seq") != "1" or fld(before, "childframe") in (None, "0x0"):
        reasons.append("probe_before token/childframe/seq mismatch")
    child = fld(before, "childframe")
    ackret = exactly("HOST_ACK_RETURN", 1)
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    a_tid = fld(a_enter, "osTid")
    ob = exactly("HOST_OWN_BEGIN", 1)
    if fld(ob, "token") != tok or fld(ob, "child") != child or fld(ob, "taskStatusBefore") != "WaitingForActivation" or fld(ob, "acked") != "1" or fld(ob, "outcome") != "0" or fld(ob, "claim") != "0" or fld(ob, "resumeCount") != "0" or fld(ob, "bridgeReleaseBefore") != "0" or fld(ob, "bridgeResultBefore") != "0" or fld(ob, "continuationEnter") != "0" or fld(ob, "liveRoots") != "1" or fld(ob, "ownershipState") != "0" or fld(ob, "intendedWinner") != "teardown" or fld(ob, "handle") != "1" or fld(ob, "taskId") != "1":
        reasons.append("HOST_OWN_BEGIN does not prove post-yield pending state bound to same token/child with ownership OPEN and teardown intended")
    task_obj_id = fld(ob, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("HOST_OWN_BEGIN taskObjectId missing")
    parent = fld(ob, "parent")
    td_enter = exactly("OWN_TEARDOWN_ATTEMPT_ENTER", 1)
    td_tid = fld(td_enter, "osTid")
    if fld(td_enter, "token") != tok or fld(td_enter, "mode") != "gc-own-teardown" or td_tid in (None, a_tid):
        reasons.append("OWN_TEARDOWN_ATTEMPT_ENTER not bound to same token on a thread distinct from A")
    cont = exactly("CLR_CONTINUATION_ENTER", 1)
    cont_tid = fld(cont, "osTid")
    if fld(cont, "handle") != "1" or fld(cont, "taskId") != "1" or fld(cont, "token") != tok or fld(cont, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_ENTER is not bound to the same handle/taskId/token with RanToCompletion antecedent")
    if cont_tid in (None, a_tid, td_tid):
        reasons.append("continuation osTid is not distinct from A and teardown attempt thread")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object identity to the HOST_OWN_BEGIN snapshot")
    cb = exactly("OWN_CALLBACK_ATTEMPT_ENTER", 1)
    if fld(cb, "token") != tok or fld(cb, "beforeTrampoline") != "True" or fld(cb, "osTid") != cont_tid:
        reasons.append("OWN_CALLBACK_ATTEMPT_ENTER is not the same actual continuation held before the trampoline")
    if not (idx(out, td_enter) < idx(out, cb)):
        reasons.append("teardown attempt did not enter before the callback attempt (attempt intervals do not overlap in the required order)")
    if not (idx(out, cb) < idx(out, "OWN_TEARDOWN_CLOSE_CALLING")):
        reasons.append("callback attempt was not already entered when teardown called the ownership gate")
    won = exactly("OWNERSHIP_TEARDOWN_WON", 1)
    cc = exactly("OWN_TEARDOWN_CLOSE_RETURNED", 1)
    if fld(won, "token") != tok or fld(won, "osTid") != td_tid or fld(won, "ret") != "1" or fld(won, "state_after") != "TEARDOWN_CLOSED":
        reasons.append("OWNERSHIP_TEARDOWN_WON does not prove the teardown thread closed ownership OPEN->CLOSED for the same token")
    if fld(cc, "closeRet") != "1" or fld(cc, "ownershipState") != "2" or fld(cc, "callbackEnteredSignaled") != "True":
        reasons.append("OWN_TEARDOWN_CLOSE_RETURNED does not bind closeRet=1/state=2 to the already-entered callback attempt")
    if count("OWNERSHIP_RESUME_ACQUIRED") != 0 or count("OWNERSHIP_TEARDOWN_HELD") != 0 or count("OWNERSHIP_RESUME_RELEASED") != 0:
        reasons.append("callback-won ownership events present in gc-own-teardown trace (mode confusion / wrong winner)")
    refused = exactly("OWNERSHIP_RESUME_REFUSED_CLOSED", 1)
    if fld(refused, "token") != tok or fld(refused, "osTid") != cont_tid or fld(refused, "result") != "refused_closed":
        reasons.append("OWNERSHIP_RESUME_REFUSED_CLOSED is not the same token refused on the continuation thread")
    won_seq, ref_seq = iv(won, "seq"), iv(refused, "seq")
    if won_seq is None or ref_seq is None or not (won_seq < ref_seq):
        reasons.append(f"ownership seq order violated won={won_seq} refused={ref_seq} (refusal must be decided after the teardown close)")
    s12 = exactly("RESUME_TRACE stage=12 ", 1)
    if fld(s12, "token") != tok or fld(s12, "entry") != "resume_token" or fld(s12, "ownership") != "teardown_closed":
        reasons.append("stage12 trace is not the resume_token teardown-closed refusal for the same token")
    if count("RESUME_TRACE stage=1 ") != 0 or count("RESUME_TRACE stage=2") != 0 or count("RESUME_TRACE stage=3") != 0 or count("RESUME_TRACE stage=6") != 0 or count("RESUME_TRACE stage=9") != 0 or count("RESUME_TRACE stage=10 ") != 0:
        reasons.append("live/retired claim traces present in gc-own-teardown trace (resume or wrong refusal path was taken)")
    if count("RESUME_TRACE stage=5") != 1 or count("RESUME_TRACE stage=11") != 1 or count("RESUME_TRACE stage=4") != 0:
        reasons.append("deferred/ack traces inconsistent (expected stage11=1 stage5=1 stage4=0)")
    aft = exactly("CLR_CONTINUATION_AFTER_TRAMPOLINE", 1)
    if fld(aft, "trampoline_result") != RETIRED or fld(aft, "token") != tok:
        reasons.append("continuation trampoline result is not the refusal sentinel for the same token")
    if count("CLR_CONTINUATION_RETIRED") != 1:
        reasons.append("CLR_CONTINUATION_RETIRED count != 1 (actual delivery not classified refused)")
    if count("HOST_TRAMPOLINE_REPROBE") != 0 or count("HOST_RETIRED_PROBE") != 0:
        reasons.append("manual trampoline/retired probes present (credit must come from actual continuation)")
    if count("TASK_RESULT_EXTRACT") != 0 or count("TASK_FAULT_EXTRACT") != 0 or count("TASK_CANCEL_EXTRACT") != 0:
        reasons.append("outcome extraction occurred after teardown won (second terminal outcome)")
    if count("BRIDGE_ENTER op=release") != 0 or count("BRIDGE_ENTER op=result_i32") != 0 or count("BRIDGE_ENTER op=is_faulted") != 0 or count("BRIDGE_ENTER op=fault_code") != 0 or count("BRIDGE_ENTER op=is_canceled") != 0 or count("BRIDGE_ENTER op=cancel_code") != 0:
        reasons.append("generated resume segment bridge calls occurred in gc-own-teardown trace")
    if count("HOST_LATE_") != 0 or count("HOST_GC_BEGIN") != 0 or count("HOST_GCOVERLAP_") != 0 or count("RACE_ATTEMPT_ENTER") != 0 or count("HOST_RACE_") != 0:
        reasons.append("late/step35-gc/step59-gcoverlap/race markers present in gc-own-teardown trace (mode confusion)")
    dc = exactly("HOST_OWN_DESTROY_CHILD", 1)
    dp = exactly("HOST_OWN_DESTROY_PARENT", 1)
    if fld(dc, "token") != tok or fld(dc, "child") != child or fld(dc, "destroyCountAfter") != "1" or fld(dc, "osTid") != a_tid:
        reasons.append("HOST_OWN_DESTROY_CHILD does not prove exactly-once child destroy on loop owner A after the gate win")
    if fld(dp, "token") != tok or fld(dp, "parent") != parent or fld(dp, "destroyCountAfter") != "2" or fld(dp, "osTid") != a_tid:
        reasons.append("HOST_OWN_DESTROY_PARENT does not prove exactly-once parent destroy on loop owner A")
    if count("HOST_DESTROY_CHILD ") != 0 or count("HOST_DESTROY_PARENT ") != 0:
        reasons.append("generic success destroys present in gc-own-teardown trace (repeat/ambiguous destroy)")
    trel = exactly("HOST_OWN_TOKEN_RELEASE", 1)
    hrel = exactly("HOST_OWN_HANDLE_RELEASE", 1)
    if fld(trel, "token") != tok or fld(trel, "first") != "1" or fld(trel, "retiredClaimAtTeardown") != "0":
        reasons.append("HOST_OWN_TOKEN_RELEASE does not prove exactly-once token release in teardown")
    if fld(hrel, "first") != "1" or fld(hrel, "liveRoots") != "0" or fld(hrel, "releaseCount") != "1":
        reasons.append("HOST_OWN_HANDLE_RELEASE does not prove exactly-once handle release")
    tc = exactly("HOST_OWN_TEARDOWN_COMPLETE", 1)
    if fld(tc, "token") != tok or fld(tc, "retiredClaim") != "0" or fld(tc, "ownershipState") != "2" or fld(tc, "destroys") != "2":
        reasons.append("HOST_OWN_TEARDOWN_COMPLETE does not prove teardown finished with ownership CLOSED before the callback was released")
    rel_cb = exactly("OWN_CALLBACK_ATTEMPT_RELEASED", 1)
    if fld(rel_cb, "token") != tok or fld(rel_cb, "teardownCompleteSignaled") != "True" or fld(rel_cb, "osTid") != cont_tid:
        reasons.append("OWN_CALLBACK_ATTEMPT_RELEASED does not prove the held continuation was released only after teardown complete")
    ow = exactly("HOST_OWN_OUTCOME_WAIT", 1)
    if fld(ow, "signaled") != "True" or fld(ow, "trampolineResult") != RETIRED:
        reasons.append("HOST_OWN_OUTCOME_WAIT does not prove the refused continuation completed the trampoline call")
    obs = exactly("HOST_OWN_OBSERVED", 1)
    if fld(obs, "token") != tok or fld(obs, "taskObjectId") != task_obj_id or fld(obs, "teardownRet") != "1" or fld(obs, "teardownJoined") != "True" or fld(obs, "teardownOsTid") != td_tid or fld(obs, "retiredClaimAtTeardown") != "0" or fld(obs, "retiredClaimAfterRefusal") != "0" or fld(obs, "ownershipStateAtTeardown") != "2" or fld(obs, "ownershipStateAfterRefusal") != "2" or fld(obs, "sameTaskObject") != "True" or fld(obs, "destroys") != "2" or fld(obs, "tokenReleaseSecond") != "0" or fld(obs, "handleReleaseSecond") != "0" or fld(obs, "bridgeTokenRelease") != "1" or fld(obs, "releaseCount") != "1" or fld(obs, "liveRoots") != "0" or fld(obs, "trampolineResult") != RETIRED:
        reasons.append("HOST_OWN_OBSERVED does not prove unchanged retired claim, persistent TEARDOWN_CLOSED, joined teardown thread and exactly-once teardown after the refusal")
    trel_lines = [ln for ln in lines if ln.startswith("TOKEN_RELEASE ")]
    if len(trel_lines) != 2 or fld(trel_lines[0], "ret") != "1" or fld(trel_lines[1], "ret") != "0" or fld(trel_lines[0], "token") != tok or fld(trel_lines[1], "token") != tok:
        reasons.append(f"TOKEN_RELEASE lines={trel_lines} expected exactly ret=1 then ret=0 for same token")
    order = ["SUPERVISOR_START mode=gc-own-teardown", "THREAD_A_ENTER", "HOST_CALLING_GENERATED",
             "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
             "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
             "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
             "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_GCTEARDOWN_OBSERVED", "HOST_GCTEARDOWN_GARBAGE_ALLOCATED",
             "HOST_GCTEARDOWN_FORCING", "HOST_GCTEARDOWN_COLLECT_RETURNED", "HOST_GCTEARDOWN_CONFIRMED",
             "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
             "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
             "OWN_CALLBACK_ATTEMPT_RELEASED", "OWN_CALLBACK_GC_OBSERVED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
             "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
             "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"gc-own-teardown order violated indices={idxs} markers={order}")
    if fld(rl, "result") != "none_closed" or fld(rl, "trampolineResult") != RETIRED or fld(rl, "claim") != "0" or fld(rl, "resume_count") != "0" or fld(rl, "origin") != "0" or fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0" or fld(rl, "handleRelease") != "1/0" or fld(rl, "retiredClaim") != "0" or fld(rl, "ownershipState") != "2" or fld(rl, "ownTeardownRet") != "1" or fld(rl, "ownTeardownJoined") != "True" or fld(rl, "continuationEnter") != "1" or fld(rl, "continuationAfter") != "1" or fld(rl, "invocations") != "1" or fld(rl, "bridgeRead") != "1" or fld(rl, "bridgeIsCompleted") != "1" or fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeRegister") != "1" or fld(rl, "bridgeIsFaulted") != "0" or fld(rl, "bridgeFaultCode") != "0" or fld(rl, "bridgeIsCanceled") != "0" or fld(rl, "bridgeCancelCode") != "0" or fld(rl, "bridgeTokenCreate") != "1" or fld(rl, "bridgeTokenRelease") != "1" or fld(rl, "allocRoots") != "1" or fld(rl, "releaseCount") != "1" or fld(rl, "loopDispatched") != "3" or fld(rl, "taskObjectId") != task_obj_id or fld(rl, "antecedentStatus") != "RanToCompletion" or fld(rl, "sameTaskObject") != "True" or fld(rl, "aAliveAtContinuationEnter") != "1" or fld(rl, "teardownOsTid") != td_tid or fld(rl, "continuationOsTid") != cont_tid:
        reasons.append("RESULT gc-own-teardown fields inconsistent (claim/resume/destroys/releases/bridges/ownership/identity/tids)")
    if fld(rl, "seed") is None:
        reasons.append("RESULT seed missing")
    # Step 60 forced-GC interval (teardown-wins): the collection must have
    # actually completed after the teardown close win and before destroys
    # and before the callback delivery, with both attempts still inside
    # the protocol (teardownReturned=0, continuationAfter=0) and the same
    # Task/token/root/frame valid (claim never granted).
    gobs = exactly("HOST_GCTEARDOWN_OBSERVED", 1)
    if fld(gobs, "token") != tok or fld(gobs, "child") != child or fld(gobs, "parent") != parent or fld(gobs, "taskObjectId") != task_obj_id or fld(gobs, "teardownWonSignaled") != "True" or fld(gobs, "closeRet") != "1" or fld(gobs, "teardownReturned") != "0" or fld(gobs, "teardownAlive") != "True" or fld(gobs, "ownershipState") != "2" or fld(gobs, "taskStatus") != "RanToCompletion" or fld(gobs, "sameTaskObject") != "True" or fld(gobs, "continuationEnter") != "1" or fld(gobs, "continuationAfter") != "0" or fld(gobs, "liveRoots") != "1" or fld(gobs, "rootAllocated") != "True" or fld(gobs, "releaseCount") != "0" or fld(gobs, "claim") != "0" or fld(gobs, "resumeCount") != "0" or fld(gobs, "tokenDone") != "0" or fld(gobs, "childDone") != "0" or fld(gobs, "parentDone") != "0" or fld(gobs, "tokenChildSame") != "True" or fld(gobs, "bridgeRelease") != "0" or fld(gobs, "bridgeResult") != "0":
        reasons.append("HOST_GCTEARDOWN_OBSERVED does not prove both attempts inside one operation after the teardown close win (teardown CLOSED and not returned, callback entered and held before the trampoline, neither returned) bound to the same Task/token/frame with the rooted handle valid and claim never granted")
    ggarb = exactly("HOST_GCTEARDOWN_GARBAGE_ALLOCATED", 1)
    try:
        if int(fld(ggarb, "garbageBytes")) <= 0:
            reasons.append("HOST_GCTEARDOWN_GARBAGE_ALLOCATED garbageBytes not > 0")
    except (TypeError, ValueError):
        reasons.append("HOST_GCTEARDOWN_GARBAGE_ALLOCATED garbageBytes missing/unparseable")
    if fld(ggarb, "token") != tok or fld(ggarb, "ownershipState") != "2" or fld(ggarb, "continuationAfter") != "0" or fld(ggarb, "teardownReturned") != "0":
        reasons.append("garbage allocation did not occur inside the teardown-wins overlap interval (teardown CLOSED/not returned, callback still held)")
    gforcing = exactly("HOST_GCTEARDOWN_FORCING", 1)
    if fld(gforcing, "token") != tok or fld(gforcing, "generation") != "2" or fld(gforcing, "mode") != "Forced" or fld(gforcing, "blocking") != "True" or fld(gforcing, "compacting") != "True" or fld(gforcing, "ownershipState") != "2" or fld(gforcing, "continuationAfter") != "0" or fld(gforcing, "teardownReturned") != "0":
        reasons.append("HOST_GCTEARDOWN_FORCING does not bind a forced blocking compacting gen2 collect inside the teardown-wins overlap")
    gret = exactly("HOST_GCTEARDOWN_COLLECT_RETURNED", 1)
    gb2, ga2 = iv(gret, "gen2BeforeCollect"), iv(gret, "gen2After")
    gd2 = iv(gret, "gen2Delta")
    if gb2 is None or ga2 is None or gd2 is None or not (gd2 >= 1 and ga2 - gb2 == gd2):
        reasons.append(f"HOST_GCTEARDOWN_COLLECT_RETURNED gen2 delta unparseable/not>=1/inconsistent before={gb2} after={ga2} delta={gd2} (no completed gen2 collection observed inside the interval)")
    if fld(gforcing, "gen2BeforeCollect") != fld(gret, "gen2BeforeCollect") or fld(ggarb, "gen2BeforeCollect") != fld(gret, "gen2BeforeCollect"):
        reasons.append("gen2BeforeCollect differs among gc-teardown garbage/forcing/returned snapshots")
    if fld(gret, "token") != tok or fld(gret, "child") != child or fld(gret, "parent") != parent or fld(gret, "taskObjectId") != task_obj_id or fld(gret, "ownershipState") != "2" or fld(gret, "teardownReturned") != "0" or fld(gret, "teardownAlive") != "True" or fld(gret, "taskStatusAfterGc") != "RanToCompletion" or fld(gret, "sameTaskObject") != "True" or fld(gret, "liveRoots") != "1" or fld(gret, "rootAllocated") != "True" or fld(gret, "releaseCount") != "0" or fld(gret, "childDone") != "0" or fld(gret, "parentDone") != "0" or fld(gret, "tokenChildSame") != "True" or fld(gret, "tokenDone") != "0" or fld(gret, "claim") != "0" or fld(gret, "resumeCount") != "0" or fld(gret, "continuationEnter") != "1" or fld(gret, "continuationAfter") != "0" or fld(gret, "bridgeRelease") != "0" or fld(gret, "bridgeResult") != "0" or fld(gret, "gcCompleted") != "1":
        reasons.append("HOST_GCTEARDOWN_COLLECT_RETURNED does not prove the completed collection happened after the teardown close win while neither attempt returned, with the same Task/token/rooted handle/frame valid, claim never granted and no cleanup/result yet")
    gconf = exactly("HOST_GCTEARDOWN_CONFIRMED", 1)
    if fld(gconf, "token") != tok or fld(gconf, "gcCompleted") != "1" or fld(gconf, "gen2Delta") != fld(gret, "gen2Delta") or fld(gconf, "ownershipState") != "2" or fld(gconf, "continuationAfter") != "0" or fld(gconf, "teardownReturned") != "0":
        reasons.append("HOST_GCTEARDOWN_CONFIRMED does not confirm the completed collection inside the teardown-wins overlap")
    gcbobs = exactly("OWN_CALLBACK_GC_OBSERVED", 1)
    if fld(gcbobs, "token") != tok or fld(gcbobs, "osTid") != cont_tid or fld(gcbobs, "teardownCompleteSignaled") != "True" or fld(gcbobs, "gcCompleted") != "1" or fld(gcbobs, "gcGen2Delta") != fld(gret, "gen2Delta") or fld(gcbobs, "beforeTrampoline") != "True":
        reasons.append("OWN_CALLBACK_GC_OBSERVED does not prove the actual callback delivery (on the continuation thread, before the trampoline) observed the already-completed overlap collection — safe refusal must be distinguished from absent callback/timeout")
    goutcome = exactly("HOST_GCTEARDOWN_OUTCOME", 1)
    if fld(goutcome, "token") != tok or fld(goutcome, "gcCompleted") != "1" or fld(goutcome, "gcGen2Delta") != fld(gret, "gen2Delta") or fld(goutcome, "gcGen2BeforeCollect") != fld(gret, "gen2BeforeCollect") or fld(goutcome, "gcGen2AfterCollect") != fld(gret, "gen2After") or fld(goutcome, "teardownJoined") != "True" or fld(goutcome, "closeRet") != "1" or fld(goutcome, "ownershipState") != "2" or fld(goutcome, "continuationEnter") != "1" or fld(goutcome, "continuationAfter") != "1" or fld(goutcome, "trampolineResult") != RETIRED or fld(goutcome, "destroys") != "2" or fld(goutcome, "releaseCount") != "1" or fld(goutcome, "liveRoots") != "0":
        reasons.append("HOST_GCTEARDOWN_OUTCOME does not bind both attempt endings (teardown joined, callback refused) and exactly-once cleanup to the observed collection")
    if fld(rl, "mode") != "gc-own-teardown" or fld(rl, "gcCompleted") != "1" or fld(rl, "gcGen2Delta") != fld(gret, "gen2Delta") or fld(rl, "gcGen2BeforeCollect") != fld(gret, "gen2BeforeCollect") or fld(rl, "gcGen2AfterCollect") != fld(gret, "gen2After"):
        reasons.append("RESULT gc fields do not bind to the observed teardown-wins collection")
    if count("HOST_GCTEARDOWN_OBSERVED") != 1 or count("HOST_GCTEARDOWN_GARBAGE_ALLOCATED") != 1 or count("HOST_GCTEARDOWN_FORCING") != 1 or count("HOST_GCTEARDOWN_COLLECT_RETURNED") != 1 or count("HOST_GCTEARDOWN_CONFIRMED") != 1 or count("OWN_CALLBACK_GC_OBSERVED") != 1 or count("HOST_GCTEARDOWN_OUTCOME") != 1:
        reasons.append("gc-teardown interval markers are not each exactly once")
    if count("TASK_RELEASE_CALLBACK_DEFERRED") != 0 or count("HOST_GCOVERLAP_HANDLE_RELEASE") != 0 or count("TASK_RELEASE_CALLBACK ") != 0:
        reasons.append("callback-wins deferred/immediate generated handle-release markers present in gc-teardown trace (release order must be the teardown winner's own exactly-once release, not transferred from callback-wins)")
    if not (idx(out, "OWN_CALLBACK_ATTEMPT_ENTER") < idx(out, "OWNERSHIP_TEARDOWN_WON") < idx(out, "HOST_GCTEARDOWN_OBSERVED") < idx(out, "HOST_GCTEARDOWN_FORCING") < idx(out, "HOST_GCTEARDOWN_COLLECT_RETURNED") < idx(out, "HOST_GCTEARDOWN_CONFIRMED") < idx(out, "HOST_OWN_DESTROY_CHILD") < idx(out, "OWN_CALLBACK_ATTEMPT_RELEASED") < idx(out, "OWN_CALLBACK_GC_OBSERVED") < idx(out, "OWNERSHIP_RESUME_REFUSED_CLOSED")):
        reasons.append("gc-teardown causal order violated (collection must complete after the teardown close win, before destroys and before the callback delivery/refusal; distinguishes GC-then-callback and teardown-completed-then-callback)")
    return reasons

def evaluate_own_resume(lines, rl, out, cont, reasons):
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    a_tid = fld(a_enter, "osTid")
    cont_tid = fld(cont, "osTid")
    ob = exactly("HOST_OWN_BEGIN", 1)
    tok = fld(ob, "token")
    if tok in (None, "0x0"):
        reasons.append("HOST_OWN_BEGIN token missing")
        tok = fld(cont, "token")
    if fld(ob, "taskStatusBefore") != "WaitingForActivation" or fld(ob, "acked") != "1" or fld(ob, "outcome") != "0" or fld(ob, "claim") != "0" or fld(ob, "resumeCount") != "0" or fld(ob, "bridgeReleaseBefore") != "0" or fld(ob, "bridgeResultBefore") != "0" or fld(ob, "continuationEnter") != "0" or fld(ob, "liveRoots") != "1" or fld(ob, "ownershipState") != "0" or fld(ob, "intendedWinner") != "callback" or fld(ob, "handle") != "1" or fld(ob, "taskId") != "1":
        reasons.append("HOST_OWN_BEGIN does not prove post-yield pending state with ownership OPEN and callback intended")
    task_obj_id = fld(ob, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("HOST_OWN_BEGIN taskObjectId missing")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object to the HOST_OWN_BEGIN snapshot")
    td_enter = exactly("OWN_TEARDOWN_ATTEMPT_ENTER", 1)
    td_tid = fld(td_enter, "osTid")
    if fld(td_enter, "token") != tok or fld(td_enter, "mode") not in ("own-resume", "gc-own-resume") or td_tid in (None, a_tid, cont_tid):
        reasons.append("OWN_TEARDOWN_ATTEMPT_ENTER not bound to same token on a thread distinct from A and the continuation")
    acq = exactly("OWNERSHIP_RESUME_ACQUIRED", 1)
    if fld(acq, "token") != tok or fld(acq, "osTid") != cont_tid or fld(acq, "state_before") != "OPEN" or fld(acq, "state_after") != "RESUME_HELD":
        reasons.append("OWNERSHIP_RESUME_ACQUIRED is not the same token acquired OPEN->RESUME_HELD on the continuation thread")
    inside = exactly("OWN_RESUME_INSIDE_ENTER", 1)
    if fld(inside, "token") != tok or fld(inside, "osTid") != cont_tid or fld(inside, "ownershipState") != "1":
        reasons.append("OWN_RESUME_INSIDE_ENTER does not prove the resumed frame executing under RESUME_HELD on the continuation thread")
    held = exactly("OWNERSHIP_TEARDOWN_HELD", 1)
    if fld(held, "token") != tok or fld(held, "osTid") != td_tid or fld(held, "ret") != "2" or fld(held, "state") != "RESUME_HELD":
        reasons.append("OWNERSHIP_TEARDOWN_HELD does not prove the teardown thread was told RESUME_HELD (ret=2) for the same token while the resume was in flight")
    wait_enter = exactly("OWNERSHIP_TEARDOWN_WAIT_ENTER", 1)
    if fld(wait_enter, "token") != tok or fld(wait_enter, "osTid") != td_tid or fld(wait_enter, "state") != "RESUME_HELD":
        reasons.append("OWNERSHIP_TEARDOWN_WAIT_ENTER does not prove teardown waiting on the bridge condition while RESUME_HELD")
    released_inside = exactly("OWN_RESUME_INSIDE_RELEASED", 1)
    if fld(released_inside, "token") != tok or fld(released_inside, "teardownWaitingSignaled") != "True" or fld(released_inside, "osTid") != cont_tid:
        reasons.append("OWN_RESUME_INSIDE_RELEASED does not prove the in-frame hold was released only after teardown was waiting")
    rel = exactly("OWNERSHIP_RESUME_RELEASED", 1)
    if fld(rel, "token") != tok or fld(rel, "osTid") != cont_tid or fld(rel, "ret") != "1" or fld(rel, "state_after") != "RESUME_DONE":
        reasons.append("OWNERSHIP_RESUME_RELEASED does not prove the generated claimed path released HELD->DONE on the continuation thread")
    wait_ret = exactly("OWNERSHIP_TEARDOWN_WAIT_RETURNED", 1)
    if fld(wait_ret, "token") != tok or fld(wait_ret, "osTid") != td_tid or fld(wait_ret, "waited") != "1":
        reasons.append("OWNERSHIP_TEARDOWN_WAIT_RETURNED does not prove teardown waited (waited=1) until ownership release")
    seqs = [iv(acq, "seq"), iv(held, "seq"), iv(wait_enter, "seq"), iv(rel, "seq"), iv(wait_ret, "seq")]
    if any(v is None for v in seqs) or not (seqs[0] < seqs[1] < seqs[2] < seqs[3]) or seqs[4] != seqs[2]:
        reasons.append(f"ownership seq order violated acq/held/wait_enter/release/wait_returned={seqs} (bridge assigns the wait seq at wait entry, so wait_returned carries the wait_enter seq; teardown must enter and wait while held, and return only after release, which the stdout index order below also checks)")
    if count("OWNERSHIP_TEARDOWN_WON") != 0 or count("OWNERSHIP_RESUME_REFUSED_CLOSED") != 0 or count("RESUME_TRACE stage=12 ") != 0:
        reasons.append("teardown-won refusal events present in own-resume trace (wrong winner)")
    if count("OWN_CALLBACK_ATTEMPT_ENTER") != 0 or count("HOST_OWN_DESTROY_") != 0 or count("HOST_OWN_TEARDOWN_WON_OBSERVED") != 0:
        reasons.append("own-teardown hold/destroy markers present in own-resume trace (mode confusion)")
    joined = exactly("HOST_OWN_TEARDOWN_JOINED", 1)
    if fld(joined, "joined") != "True" or fld(joined, "closeRet") != "2" or fld(joined, "ownershipState") != "3" or fld(joined, "teardownOsTid") != td_tid or fld(joined, "token") != tok or fld(joined, "taskId") != task_obj_id:
        reasons.append("HOST_OWN_TEARDOWN_JOINED does not prove the deferred teardown thread joined with state DONE before generic cleanup")
    if fld(rl, "ownTeardownRet") != "2" or fld(rl, "ownTeardownJoined") != "True" or fld(rl, "ownTeardownOsTid") != td_tid or fld(rl, "ownershipStateAfterResume") != "3":
        reasons.append("RESULT own fields do not bind the deferred teardown outcome (ret=2/joined/state=DONE)")
    # Overlap order by stdout indices (bridge seq above is authoritative
    # for the gate decisions; these indices bind the host attempts).
    order_pairs = [
        ("OWN_TEARDOWN_ATTEMPT_ENTER", "OWNERSHIP_RESUME_ACQUIRED"),
        ("OWNERSHIP_RESUME_ACQUIRED", "OWN_RESUME_INSIDE_ENTER"),
        ("OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING"),
        ("OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_HELD"),
        ("OWNERSHIP_TEARDOWN_HELD", "OWNERSHIP_TEARDOWN_WAIT_ENTER"),
        ("OWNERSHIP_TEARDOWN_WAIT_ENTER", "OWN_RESUME_INSIDE_RELEASED"),
        ("TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=3"),
        ("RESUME_TRACE stage=3", "OWNERSHIP_RESUME_RELEASED"),
        ("OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED"),
        ("OWNERSHIP_TEARDOWN_WAIT_RETURNED", "HOST_OWN_TEARDOWN_JOINED"),
        ("HOST_OWN_TEARDOWN_JOINED", "HOST_DESTROY_CHILD "),
    ]
    for a, b in order_pairs:
        if not (0 <= idx(out, a) < idx(out, b)):
            reasons.append(f"own-resume overlap order violated: {a} !< {b}")
    if idx(out, "HOST_ACK_RETURN ") > idx(out, "HOST_OWN_BEGIN") or idx(out, "HOST_OWN_BEGIN") > idx(out, "OWN_TEARDOWN_ATTEMPT_ENTER"):
        reasons.append("own-resume begin/attempt not strictly after the proven yield acknowledgement")
    if count("HOST_DESTROY_CHILD ") != 1 or count("HOST_DESTROY_PARENT ") != 1:
        reasons.append("generic destroys are not exactly once each in own-resume trace")


def evaluate_gc_overlap(lines, rl, out, cont, reasons):
    """Step 59: forced GC strictly inside the callback/teardown overlap.
    Credited only from the observed gen2 CollectionCount rise between
    the two overlap snapshots (both with the callback inside the frame
    under RESUME_HELD and teardown waiting, neither attempt returned),
    never from a GC.Collect call in the source alone."""
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    ob = next((ln for ln in lines if ln.startswith("HOST_OWN_BEGIN")), "")
    tok = fld(ob, "token") or fld(cont, "token")
    child = fld(ob, "child")
    parent = fld(ob, "parent")
    task_obj_id = fld(ob, "taskObjectId")
    if tok in (None, "0x0") or child in (None, "0x0") or parent in (None, "0x0", child):
        reasons.append("HOST_OWN_BEGIN token/child/parent missing for gc-overlap binding")
    obs = exactly("HOST_GCOVERLAP_OBSERVED", 1)
    if fld(obs, "token") != tok or fld(obs, "child") != child or fld(obs, "parent") != parent             or fld(obs, "taskObjectId") != task_obj_id             or fld(obs, "callbackInsideSignaled") != "True" or fld(obs, "teardownWaitingSignaled") != "True"             or fld(obs, "teardownReturned") != "0" or fld(obs, "teardownAlive") != "True"             or fld(obs, "ownershipState") != "1" or fld(obs, "taskStatus") != "RanToCompletion"             or fld(obs, "sameTaskObject") != "True"             or fld(obs, "continuationEnter") != "1" or fld(obs, "continuationAfter") != "0"             or fld(obs, "liveRoots") != "1" or fld(obs, "rootAllocated") != "True" or fld(obs, "releaseCount") != "0"             or fld(obs, "claim") != "1" or fld(obs, "resumeCount") != "1" or fld(obs, "tokenDone") != "0"             or fld(obs, "childDone") != "0" or fld(obs, "parentDone") != "0" or fld(obs, "tokenChildSame") != "True"             or fld(obs, "bridgeRelease") != "0" or fld(obs, "bridgeResult") != "0":
        reasons.append("HOST_GCOVERLAP_OBSERVED does not prove both attempts inside one operation (callback RESUME_HELD inside the frame, teardown told HELD and waiting, neither returned) bound to the same Task/token/frame with the rooted handle valid")
    garb = exactly("HOST_GCOVERLAP_GARBAGE_ALLOCATED", 1)
    try:
        if int(fld(garb, "garbageBytes")) <= 0:
            reasons.append("HOST_GCOVERLAP_GARBAGE_ALLOCATED garbageBytes not > 0")
    except (TypeError, ValueError):
        reasons.append("HOST_GCOVERLAP_GARBAGE_ALLOCATED garbageBytes missing/unparseable")
    if fld(garb, "token") != tok or fld(garb, "ownershipState") != "1"             or fld(garb, "continuationAfter") != "0" or fld(garb, "teardownReturned") != "0":
        reasons.append("garbage allocation did not occur inside the overlap interval (callback still inside, teardown still waiting)")
    forcing = exactly("HOST_GCOVERLAP_FORCING", 1)
    if fld(forcing, "token") != tok or fld(forcing, "generation") != "2" or fld(forcing, "mode") != "Forced"             or fld(forcing, "blocking") != "True" or fld(forcing, "compacting") != "True"             or fld(forcing, "ownershipState") != "1" or fld(forcing, "continuationAfter") != "0"             or fld(forcing, "teardownReturned") != "0":
        reasons.append("HOST_GCOVERLAP_FORCING does not bind a forced blocking compacting gen2 collect inside the overlap")
    ret = exactly("HOST_GCOVERLAP_COLLECT_RETURNED", 1)
    gb2, ga2 = iv(ret, "gen2BeforeCollect"), iv(ret, "gen2After")
    gd2 = iv(ret, "gen2Delta")
    if gb2 is None or ga2 is None or gd2 is None or not (gd2 >= 1 and ga2 - gb2 == gd2):
        reasons.append(f"HOST_GCOVERLAP_COLLECT_RETURNED gen2 delta unparseable/not>=1/inconsistent before={gb2} after={ga2} delta={gd2} (no completed gen2 collection observed inside the overlap)")
    if fld(forcing, "gen2BeforeCollect") != fld(ret, "gen2BeforeCollect")             or fld(garb, "gen2BeforeCollect") != fld(ret, "gen2BeforeCollect"):
        reasons.append("gen2BeforeCollect differs among overlap garbage/forcing/returned snapshots")
    if fld(ret, "token") != tok or fld(ret, "child") != child or fld(ret, "parent") != parent             or fld(ret, "taskObjectId") != task_obj_id             or fld(ret, "ownershipState") != "1" or fld(ret, "teardownReturned") != "0"             or fld(ret, "teardownAlive") != "True" or fld(ret, "taskStatusAfterGc") != "RanToCompletion"             or fld(ret, "sameTaskObject") != "True"             or fld(ret, "liveRoots") != "1" or fld(ret, "rootAllocated") != "True" or fld(ret, "releaseCount") != "0"             or fld(ret, "childDone") != "0" or fld(ret, "parentDone") != "0" or fld(ret, "tokenChildSame") != "True"             or fld(ret, "tokenDone") != "0" or fld(ret, "claim") != "1" or fld(ret, "resumeCount") != "1"             or fld(ret, "continuationEnter") != "1" or fld(ret, "continuationAfter") != "0"             or fld(ret, "bridgeRelease") != "0" or fld(ret, "bridgeResult") != "0" or fld(ret, "gcCompleted") != "1":
        reasons.append("HOST_GCOVERLAP_COLLECT_RETURNED does not prove the completed collection happened while the callback still held the frame and teardown still waited, with the same Task/token/rooted handle/frame valid and no cleanup/result yet")
    conf = exactly("HOST_GCOVERLAP_CONFIRMED", 1)
    if fld(conf, "token") != tok or fld(conf, "gcCompleted") != "1" or fld(conf, "gen2Delta") != fld(ret, "gen2Delta")             or fld(conf, "ownershipState") != "1" or fld(conf, "continuationAfter") != "0"             or fld(conf, "teardownReturned") != "0":
        reasons.append("HOST_GCOVERLAP_CONFIRMED does not confirm the completed collection inside the overlap")
    rel_inside = exactly("OWN_RESUME_INSIDE_RELEASED", 1)
    if fld(rel_inside, "gcOverlapCompleted") != "1" or fld(rel_inside, "gcGen2Delta") != fld(ret, "gen2Delta"):
        reasons.append("OWN_RESUME_INSIDE_RELEASED does not observe the already-completed overlap collection on the callback thread")
    joined = exactly("HOST_OWN_TEARDOWN_JOINED", 1)
    if fld(joined, "mode") != "gc-own-resume" or fld(joined, "gcCompleted") != "1"             or fld(joined, "gcGen2Delta") != fld(ret, "gen2Delta"):
        reasons.append("HOST_OWN_TEARDOWN_JOINED does not bind the gc-own-resume completion to the observed collection")
    if fld(rl, "gcCompleted") != "1" or fld(rl, "gcGen2Delta") != fld(ret, "gen2Delta")             or fld(rl, "gcGen2BeforeCollect") != fld(ret, "gen2BeforeCollect")             or fld(rl, "gcGen2AfterCollect") != fld(ret, "gen2After"):
        reasons.append("RESULT gc fields do not bind to the observed overlap collection")
    if count("HOST_GC_BEGIN") != 0 or count("HOST_GC_COLLECT_RETURNED") != 0:
        reasons.append("step35 gc-before-completion markers present in gc-overlap trace (mode confusion)")
    if count("HOST_GCOVERLAP_OBSERVED") != 1 or count("HOST_GCOVERLAP_FORCING") != 1             or count("HOST_GCOVERLAP_COLLECT_RETURNED") != 1 or count("HOST_GCOVERLAP_CONFIRMED") != 1:
        reasons.append("gc-overlap interval markers are not each exactly once")
    deferred = exactly("TASK_RELEASE_CALLBACK_DEFERRED", 1)
    if fld(deferred, "handle") != "1" or fld(deferred, "ret") != "1" or fld(deferred, "deferred") != "true" \
            or fld(deferred, "bridge_release_callbacks") != "1" or fld(deferred, "liveRoots") != "1" \
            or fld(deferred, "releaseCount") != "0":
        reasons.append("TASK_RELEASE_CALLBACK_DEFERRED does not prove the generated release request was recorded while the rooted handle stayed live (liveRoots=1 releaseCount=0)")
    if count("TASK_RELEASE_CALLBACK ") != 0:
        reasons.append("immediate TASK_RELEASE_CALLBACK present in gc-own trace (rooted handle freed before both attempts ended — the n=1 defect)")
    hrel = exactly("HOST_GCOVERLAP_HANDLE_RELEASE", 1)
    if fld(hrel, "handle") != "1" or fld(hrel, "taskId") != task_obj_id or fld(hrel, "token") != tok \
            or fld(hrel, "first") != "1" or fld(hrel, "deferredCallbackSeen") != "1" \
            or fld(hrel, "joined") != "True" or fld(hrel, "closeRet") != "2" \
            or fld(hrel, "ownershipState") != "3" \
            or fld(hrel, "continuationEnter") != "1" or fld(hrel, "continuationAfter") != "1" \
            or fld(hrel, "liveRoots") != "0" or fld(hrel, "releaseCount") != "1":
        reasons.append("HOST_GCOVERLAP_HANDLE_RELEASE does not prove the single actual rooted-handle release after trampoline return (continuationAfter=1) and teardown join, bound to the same handle/task/token")
    if fld(rl, "releaseCount") != "1":
        reasons.append("RESULT releaseCount != 1 (rooted handle not released exactly once)")
    # Causal order: GC strictly inside the overlap, distinguishing GC
    # before the callback (inside-enter would follow it), GC after
    # cleanup (release/destroys would precede it) and sequential attempts.
    order = ["OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_RETURNED",
             "HOST_GCOVERLAP_OBSERVED", "HOST_GCOVERLAP_GARBAGE_ALLOCATED",
             "HOST_GCOVERLAP_FORCING", "HOST_GCOVERLAP_COLLECT_RETURNED",
             "HOST_GCOVERLAP_CONFIRMED", "OWN_RESUME_INSIDE_RELEASED",
             "TASK_RESULT_EXTRACT ", "TASK_RELEASE_CALLBACK_DEFERRED", "RESUME_TRACE stage=3",
             "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
             "HOST_OWN_TEARDOWN_JOINED", "HOST_GCOVERLAP_HANDLE_RELEASE", "HOST_DESTROY_CHILD "]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"gc-overlap order violated indices={idxs} markers={order}")
    if not (idx(out, "TASK_RELEASE_CALLBACK_DEFERRED") < idx(out, "OWNERSHIP_RESUME_RELEASED")
            < idx(out, "OWNERSHIP_TEARDOWN_WAIT_RETURNED") < idx(out, "HOST_OWN_TEARDOWN_JOINED")
            < idx(out, "HOST_GCOVERLAP_HANDLE_RELEASE") < idx(out, "HOST_DESTROY_CHILD ")):
        reasons.append("deferred-release order violated (actual handle release must follow both attempt boundaries: trampoline return and teardown wait/join, and precede frame destroys)")
    if not (idx(out, "HOST_GCOVERLAP_COLLECT_RETURNED") < idx(out, "OWN_RESUME_INSIDE_RELEASED")
            < idx(out, "TASK_RESULT_EXTRACT ")):
        reasons.append("collection/callback-release/result causal order violated (collection must complete before the held callback is released to its single resume)")



def evaluate_gc(lines, rl, out, cont, success_outcome_checks, reasons):
    """Step 35 forced-GC interval. Called after the common pending-mode
    checks and success_outcome_checks have run; appends gc-specific
    reasons. Actual completion is credited only from the observed
    CollectionCount increase inside the interval, never from the mere
    presence of a GC.Collect call in the source."""
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    gb = exactly("HOST_GC_BEGIN", 1)
    tok = fld(gb, "token")
    if tok in (None, "0x0"):
        reasons.append("HOST_GC_BEGIN token missing")
        tok = fld(next((ln for ln in lines if ln.startswith("CONTINUATION_REGISTERED")), ""), "token")
    if fld(gb, "taskStatusBefore") != "WaitingForActivation" or fld(gb, "acked") != "1" \
            or fld(gb, "outcome") != "0" or fld(gb, "claim") != "0" or fld(gb, "resumeCount") != "0" \
            or fld(gb, "bridgeReleaseBefore") != "0" or fld(gb, "bridgeResultBefore") != "0" \
            or fld(gb, "continuationEnter") != "0" or fld(gb, "liveRoots") != "1" \
            or fld(gb, "rootAllocated") != "True" or fld(gb, "sameTaskObject") != "True" \
            or fld(gb, "invocationId") != "1" or fld(gb, "handle") != "1" or fld(gb, "taskId") != "1":
        reasons.append("HOST_GC_BEGIN does not prove pre-GC pending/yielded state bound to same token/handle/Task object")
    task_obj_id = fld(gb, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("HOST_GC_BEGIN taskObjectId missing")
    child = fld(gb, "child")
    if child in (None, "0x0"):
        reasons.append("HOST_GC_BEGIN child missing")
    garb = exactly("HOST_GC_GARBAGE_ALLOCATED", 1)
    try:
        if int(fld(garb, "garbageBytes")) <= 0:
            reasons.append("HOST_GC_GARBAGE_ALLOCATED garbageBytes not > 0")
    except (TypeError, ValueError):
        reasons.append("HOST_GC_GARBAGE_ALLOCATED garbageBytes missing/unparseable")
    if fld(garb, "taskStatus") != "WaitingForActivation" or fld(garb, "continuationEnter") != "0":
        reasons.append("garbage allocation did not occur while still pending before any continuation")
    forcing = exactly("HOST_GC_FORCING", 1)
    if fld(forcing, "generation") != "2" or fld(forcing, "mode") != "Forced" \
            or fld(forcing, "blocking") != "True" or fld(forcing, "compacting") != "True" \
            or fld(forcing, "taskStatusBeforeCollect") != "WaitingForActivation":
        reasons.append("HOST_GC_FORCING does not bind a forced blocking compacting gen2 collect while pending")
    ret = exactly("HOST_GC_COLLECT_RETURNED", 1)
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    gb2, ga2 = iv(ret, "gen2BeforeCollect"), iv(ret, "gen2After")
    gd2 = iv(ret, "gen2Delta")
    if gb2 is None or ga2 is None or gd2 is None or not (gd2 >= 1 and ga2 - gb2 == gd2):
        reasons.append(f"HOST_GC_COLLECT_RETURNED gen2 delta unparseable/not>=1/inconsistent before={gb2} after={ga2} delta={gd2} (no completed gen2 collection observed inside the interval)")
    if fld(forcing, "gen2BeforeCollect") != fld(ret, "gen2BeforeCollect"):
        reasons.append("gen2BeforeCollect differs between HOST_GC_FORCING and HOST_GC_COLLECT_RETURNED")
    if fld(ret, "token") != tok or fld(ret, "child") != child or fld(ret, "taskStatusAfterGc") != "WaitingForActivation" \
            or fld(ret, "sameTaskObject") != "True" or fld(ret, "taskObjectId") != task_obj_id \
            or fld(ret, "liveRoots") != "1" or fld(ret, "rootAllocated") != "True" or fld(ret, "releaseCount") != "0" \
            or fld(ret, "childDone") != "0" or fld(ret, "parentDone") != "0" or fld(ret, "tokenChildSame") != "True" \
            or fld(ret, "tokenDone") != "0" or fld(ret, "outcome") != "0" or fld(ret, "acked") != "1" \
            or fld(ret, "claim") != "0" or fld(ret, "resumeCount") != "0" or fld(ret, "continuationEnter") != "0" \
            or fld(ret, "bridgeRelease") != "0" or fld(ret, "bridgeResult") != "0" or fld(ret, "gcCompleted") != "1":
        reasons.append("HOST_GC_COLLECT_RETURNED does not prove same Task still pending after the completed collection with rooted handle and suspended frame valid and gate/result/cleanup not yet run")
    conf = exactly("HOST_GC_COMPLETE_CONFIRMED", 1)
    if fld(conf, "gcCompleted") != "1" or fld(conf, "gen2Delta") != fld(ret, "gen2Delta") \
            or fld(conf, "taskStatus") != "WaitingForActivation" or fld(conf, "sameTaskObject") != "True" \
            or fld(conf, "liveRoots") != "1" or fld(conf, "continuationEnter") != "0":
        reasons.append("HOST_GC_COMPLETE_CONFIRMED does not confirm the completed collection inside the interval")
    cg = exactly("HOST_GC_COMPLETING_GATE", 1)
    if fld(cg, "taskStatusBefore") != "WaitingForActivation" or fld(cg, "gcCompleted") != "1" \
            or fld(cg, "continuationEnter") != "0" or fld(cg, "token") != tok:
        reasons.append("HOST_GC_COMPLETING_GATE does not prove completion begins only after the completed collection")
    gd = exactly("HOST_GC_GATE_COMPLETED", 1)
    if fld(gd, "completeRet") != "1" or fld(gd, "sameTaskObject") != "True" or fld(gd, "gcCompleted") != "1":
        reasons.append("HOST_GC_GATE_COMPLETED does not prove the same Task completed after the collection")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id \
            or fld(ident, "sameAsGcSnapshot") != "True" or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object to the pre-GC snapshot")
    if fld(cont, "token") != tok or fld(cont, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_ENTER is not bound to the same token with RanToCompletion antecedent")
    if count("HOST_LATE_") != 0 or count("RACE_ATTEMPT_ENTER") != 0 or count("HOST_RACE_") != 0:
        reasons.append("gc trace contains late/race markers (mode confusion)")
    if count("HOST_GC_BEGIN") != 1 or count("HOST_GC_FORCING") != 1 or count("HOST_GC_COLLECT_RETURNED") != 1 \
            or count("HOST_GC_COMPLETE_CONFIRMED") != 1:
        reasons.append("gc interval markers are not each exactly once")
    # cleanup exactly once, observed before exit (generic success cleanup)
    rel_probe = exactly("HOST_RELEASE_PROBE", 1)
    if fld(rel_probe, "second_ret") != "0" or fld(rel_probe, "liveRoots") != "0" \
            or fld(rel_probe, "releaseCount") != "1" or fld(rel_probe, "state_after_release") != "Missing":
        reasons.append("HOST_RELEASE_PROBE does not prove exactly-one handle release with no live roots before exit")
    if fld(rl, "gcCompleted") != "1" or fld(rl, "gcGen2Delta") != fld(ret, "gen2Delta") \
            or fld(rl, "gcGen2BeforeCollect") != fld(ret, "gen2BeforeCollect") \
            or fld(rl, "gcGen2AfterCollect") != fld(ret, "gen2After"):
        reasons.append("RESULT gc fields do not bind to the observed completed collection")
    if fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0" \
            or fld(rl, "retiredResume") != RETIRED or fld(rl, "retiredAck") != RETIRED \
            or fld(rl, "releaseCount") != "1" or fld(rl, "allocRoots") != "1":
        reasons.append("RESULT cleanup/retired fields inconsistent for gc mode")
    order = ["SUPERVISOR_START mode=gc", "THREAD_A_ENTER", "HOST_CALLING_GENERATED",
             "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_GC_BEGIN", "HOST_GC_GARBAGE_ALLOCATED", "HOST_GC_FORCING",
             "HOST_GC_COLLECT_RETURNED", "HOST_GC_COMPLETE_CONFIRMED",
             "HOST_GC_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
             "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
             "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"gc order violated indices={idxs} markers={order}")
    # the completed collection strictly precedes gate, continuation and result
    if not (idx(out, "HOST_GC_COLLECT_RETURNED") < idx(out, "HOST_GC_COMPLETING_GATE")
            < idx(out, "CLR_CONTINUATION_ENTER") < idx(out, "TASK_RESULT_EXTRACT ")):
        reasons.append("gc-collect/gate/continuation/result causal order violated")


def evaluate(mode, out):
    reasons = []
    lines = out.splitlines()
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not rl.startswith("RESULT=OK "):
        reasons.append("result line is not RESULT=OK")
    if fld(rl, "mode") != mode:
        reasons.append(f"RESULT mode={fld(rl, 'mode')} expected={mode}")
    if mode == "late":
        return evaluate_late(lines, rl, out)
    if mode == "own-teardown":
        return evaluate_own_teardown(lines, rl, out)
    if mode == "gc-own-teardown":
        return evaluate_gc_teardown(lines, rl, out)
    if mode != "own-resume" and mode != "gc-own-resume" and mode != "gc-own-teardown" and ("HOST_OWN_" in out or "OWN_TEARDOWN_ATTEMPT" in out
                                 or "OWN_CALLBACK_ATTEMPT" in out or "OWN_RESUME_INSIDE" in out):
        reasons.append("own-attempt host markers present in a non-own-resume trace (mode confusion)")
    before = [ln for ln in lines if ln.startswith("CORO_PROBE_BEFORE ")]
    after = [ln for ln in lines if ln.startswith("CORO_PROBE_AFTER ")]
    if len(before) != 1 or len(after) != 1:
        reasons.append(f"probes before/after={len(before)}/{len(after)} expected=1/1")
        b = before[0] if before else ""
        a = after[0] if after else ""
    else:
        b, a = before[0], after[0]
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    cont = next((ln for ln in lines if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    if fld(b, "token") != fld(a, "token") or fld(b, "token") in (None, "0x0"):
        reasons.append("probe token mismatch")
    if fld(b, "childframe") in (None, "0x0") or fld(b, "childframe") != fld(a, "childframe"):
        reasons.append("probe childframe mismatch")
    if fld(b, "seq") != "1" or fld(a, "seq") != "1":
        reasons.append("probe seqs not 1/1")
    if fld(b, "tid") != fld(a_enter, "osTid"):
        reasons.append("beforeTid is not thread A osTid")
    if fld(a, "a_alive") != "1":
        reasons.append("A not alive at probe_after")
    if fld(rl, "aAliveAtContinuationEnter") != "1":
        reasons.append("A not alive at continuation enter")
    if fld(rl, "beforeTid") != fld(b, "tid") or fld(rl, "afterTid") != fld(a, "tid"):
        reasons.append("RESULT probe tids inconsistent")
    if fld(rl, "probeBeforeSeq") != "1" or fld(rl, "probeAfterSeq") != "1":
        reasons.append("RESULT probe seqs not 1/1")

    def count(marker):
        return out.count(marker)

    if count("RESUME_TRACE stage=6 ") != 1:
        reasons.append(f"claimed stage6 count={count('RESUME_TRACE stage=6 ')} expected=1")
    if count("RESUME_TRACE stage=9 ") != 1:
        reasons.append(f"refused stage9 count={count('RESUME_TRACE stage=9 ')} expected=1 (live reprobe)")
    if count("RESUME_TRACE stage=10 ") != 2:
        reasons.append(f"retired stage10 count={count('RESUME_TRACE stage=10 ')} expected=2 (resume+ack entries)")
    if count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
        reasons.append("deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
    if fld(rl, "origin") != "1":
        reasons.append(f"RESULT origin={fld(rl, 'origin')} expected=1")
    if fld(rl, "claim") != "1" or fld(rl, "resume_count") != "1":
        reasons.append("RESULT claim/resume_count not 1/1")
    if fld(rl, "retiredResume") != RETIRED or fld(rl, "retiredAck") != RETIRED or fld(rl, "retiredClaim") != "1":
        reasons.append("RESULT retired fields inconsistent")
    if fld(rl, "bridgeRead") != "1" or fld(rl, "bridgeIsCompleted") != "1" \
            or fld(rl, "bridgeRelease") != "1" or fld(rl, "bridgeRegister") != "1" \
            or fld(rl, "bridgeIsCanceled") != "1":
        reasons.append("bridge counts read/isCompleted/release/register/isCanceled not 1/1/1/1/1")
    if count("TASK_QUERY_COMPLETED") != 1:
        reasons.append("is_completed query count != 1")
    if "completed=False" not in next((ln for ln in lines if ln.startswith("TASK_QUERY_COMPLETED")), ""):
        reasons.append("the single is_completed query did not observe completed=False (pending branch)")

    ack_i = idx(out, "HOST_YIELD_ACK ")
    claim_i = idx(out, "RESUME_TRACE stage=6 ")
    after_i = idx(out, "CORO_PROBE_AFTER ")
    if ack_i < 0 or claim_i < ack_i or after_i < ack_i:
        reasons.append("claim/probe_after not strictly after HOST_YIELD_ACK")
    ackret = next((ln for ln in lines if ln.startswith("HOST_ACK_RETURN")), "")
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \
            or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
    if fld(cont, "osTid") != fld(a, "tid"):
        reasons.append("probe_after tid is not continuation osTid")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")

    def cancel_outcome_checks():
        if count("TASK_CANCEL_EXTRACT ") != 1:
            reasons.append(f"TASK_CANCEL_EXTRACT count={count('TASK_CANCEL_EXTRACT ')} expected=1")
        ce = next((ln for ln in lines if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
        if fld(ce, "status") != "Canceled" or fld(ce, "isCanceled") != "True" \
                or fld(ce, "cancelCode") != CANCEL_CODE:
            reasons.append("TASK_CANCEL_EXTRACT does not bind terminal Canceled status to the cancel code")
        if count("TASK_RESULT_EXTRACT ") != 0:
            reasons.append("result extraction occurred on the cancel path (Task.Result must not be accessed)")
        if count("TASK_FAULT_EXTRACT ") != 0:
            reasons.append("fault extraction occurred on the cancel path (canceled is not faulted)")
        if fld(rl, "result") != CANCEL_RESULT:
            reasons.append(f"RESULT result={fld(rl, 'result')} expected={CANCEL_RESULT}")
        if fld(rl, "outcomeKind") != "3" or fld(rl, "outcomeCode") != CANCEL_CODE \
                or fld(rl, "faultKind") != "3" or fld(rl, "faultCode") != CANCEL_CODE:
            reasons.append("RESULT outcomeKind/outcomeCode (faultKind/faultCode aliases) not 3/32031")
        if fld(rl, "cancelFlag") != "1" or fld(rl, "cancelCode") != CANCEL_CODE:
            reasons.append("RESULT cancelFlag/cancelCode not 1/32031")
        if fld(rl, "cancelExtracts") != "1" or fld(rl, "faultExtracts") != "0" or fld(rl, "resultExtracts") != "0":
            reasons.append("RESULT cancelExtracts/faultExtracts/resultExtracts not 1/0/0")
        if fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeCancelCode") != "1" \
                or fld(rl, "bridgeIsFaulted") != "0" or fld(rl, "bridgeFaultCode") != "0":
            reasons.append("RESULT bridgeResult/bridgeCancelCode/bridgeIsFaulted/bridgeFaultCode not 0/1/0/0")
        if fld(cont, "antecedentStatus") != "Canceled":
            reasons.append("continuation antecedentStatus is not Canceled")
        rel_i = idx(out, "BRIDGE_ENTER op=release ")
        canc_i = idx(out, "TASK_CANCEL_EXTRACT ")
        if rel_i < 0 or canc_i < 0 or not (canc_i < rel_i):
            reasons.append("first handle release is not strictly after TASK_CANCEL_EXTRACT")

    def success_outcome_checks():
        if count("TASK_FAULT_EXTRACT ") != 0:
            reasons.append("fault extraction occurred on the success path")
        if count("TASK_RESULT_EXTRACT ") != 1 or "result=35" not in out:
            reasons.append("result extraction not exactly once with 35")
        try:
            seed = int(fld(rl, "seed"))
            if fld(rl, "result") != str(seed + 35):
                reasons.append(f"RESULT result={fld(rl, 'result')} expected seed+35={seed + 35}")
        except (TypeError, ValueError):
            reasons.append("RESULT seed missing/unparseable")
        if fld(rl, "faultKind") != "0" or fld(rl, "faultCode") != "0" \
                or fld(rl, "faultExtracts") != "0" or fld(rl, "resultExtracts") != "1" \
                or fld(rl, "bridgeResult") != "1" or fld(rl, "bridgeFaultCode") != "0":
            reasons.append("success RESULT fault fields/extraction counts inconsistent")
        if fld(rl, "bridgeCancelCode") != "0" or fld(rl, "cancelExtracts") != "0" \
                or fld(rl, "cancelFlag") != "0" or fld(rl, "outcomeKind") != "0" \
                or count("TASK_CANCEL_EXTRACT ") != 0:
            reasons.append("success trace shows cancel outcome leakage")
        if fld(cont, "antecedentStatus") != "RanToCompletion":
            reasons.append("continuation antecedentStatus is not RanToCompletion")

    def race_overlap_checks(winner, loser):
        # HOST_RACE_REQUESTING after ack, before attempts; retention.
        req = next((ln for ln in lines if ln.startswith("HOST_RACE_REQUESTING")), "")
        if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0" \
                or fld(req, "acked") != "1" or fld(req, "claim") != "0":
            reasons.append("HOST_RACE_REQUESTING does not prove post-ack pre-race retention")
        if fld(req, "intendedWinner") != winner:
            reasons.append(f"HOST_RACE_REQUESTING intendedWinner={fld(req, 'intendedWinner')} expected={winner}")
        req_i = idx(out, "HOST_RACE_REQUESTING ")
        if req_i < 0 or req_i < idx(out, "HOST_ACK_RETURN ") or req_i < idx(out, "LOOP_DISPATCH_EXECUTED item=1"):
            reasons.append("race requesting is not strictly after ack and loop dispatches")
        # ENTER events: exactly one per side, distinct tids, distinct from A.
        enters = race_events(lines, "RACE_ATTEMPT_ENTER")
        by_who = {}
        for ln in enters:
            by_who.setdefault(fld(ln, "who"), []).append(ln)
        enter = {}
        for who in ("success", "cancel"):
            lst = by_who.get(who, [])
            if len(lst) != 1:
                reasons.append(f"RACE_ATTEMPT_ENTER who={who} count={len(lst)} expected=1")
            else:
                enter[who] = lst[0]
        a_tid = fld(a_enter, "osTid")
        if len(enter) == 2:
            tids = {w: fld(enter[w], "osTid") for w in enter}
            if tids["success"] == tids["cancel"]:
                reasons.append("race ENTER osTids are not distinct")
            if a_tid in tids.values():
                reasons.append("a race ENTER osTid equals loop owner A osTid")
            for w in ("success", "cancel"):
                if idx(out, enter[w]) < req_i:
                    reasons.append(f"RACE_ATTEMPT_ENTER who={w} precedes HOST_RACE_REQUESTING")
                if fld(enter[w], "taskId") != fld(rl, "invocations") and fld(enter[w], "taskId") is None:
                    reasons.append(f"RACE_ATTEMPT_ENTER who={w} has no taskId")
            seqs = {w: fld_int(enter[w], "seq") for w in enter}
            if any(v is None for v in seqs.values()):
                reasons.append("race ENTER seq missing/unparseable")
        else:
            seqs = {}
        # TRY_RETURN events.
        tryret = {}
        for who, tag in (("success", "RACE_SUCCESS_TRY_RETURN"), ("cancel", "RACE_CANCEL_TRY_RETURN")):
            lst = race_events(lines, tag)
            if len(lst) != 1:
                reasons.append(f"{tag} count={len(lst)} expected=1")
            else:
                tryret[who] = lst[0]
        if len(enter) == 2 and len(tryret) == 2:
            wseq = fld_int(tryret[winner], "seq")
            lseq = fld_int(tryret[loser], "seq")
            if wseq is None or lseq is None:
                reasons.append("race TRY_RETURN seq missing/unparseable")
            else:
                # THE overlap predicate: both attempts entered before
                # the winner's terminal transition returned; the
                # loser's transition returned only after the winner's.
                # A sequential second call (ENTER after the winner's
                # return) fails seqs[loser] < wseq.
                if not (seqs["success"] < wseq and seqs["cancel"] < wseq):
                    reasons.append(f"overlap violated: ENTER seqs={seqs} not both < winner TRY_RETURN seq={wseq}")
                if not (lseq > wseq):
                    reasons.append(f"loser TRY_RETURN seq={lseq} not after winner seq={wseq}")
            if fld(tryret[winner], "tryOk") != "True":
                reasons.append(f"winner TRY_RETURN tryOk={fld(tryret[winner], 'tryOk')} expected=True")
            if fld(tryret[loser], "tryOk") != "False":
                reasons.append(f"loser TRY_RETURN tryOk={fld(tryret[loser], 'tryOk')} expected=False")
            if fld(tryret[winner], "osTid") != fld(enter[winner], "osTid") \
                    or fld(tryret[loser], "osTid") != fld(enter[loser], "osTid"):
                reasons.append("TRY_RETURN osTid does not match its ENTER osTid (attempt thread changed)")
        # Attempt returns + RESULT race fields.
        aret = {}
        for who_ret in race_events(lines, "RACE_ATTEMPT_RETURN"):
            aret[fld(who_ret, "who")] = who_ret
        if fld(aret.get("success", ""), "ret") != ("1" if winner == "success" else "0"):
            reasons.append("RACE_ATTEMPT_RETURN success ret does not match intended winner")
        if fld(aret.get("cancel", ""), "ret") != ("1" if winner == "cancel" else "0"):
            reasons.append("RACE_ATTEMPT_RETURN cancel ret does not match intended winner")
        if fld(rl, "raceSuccessRet") != ("1" if winner == "success" else "0") \
                or fld(rl, "raceCancelRet") != ("1" if winner == "cancel" else "0"):
            reasons.append("RESULT raceSuccessRet/raceCancelRet do not match intended winner (exactly one win)")
        gate = next((ln for ln in lines if ln.startswith("HOST_RACE_GATE_DONE")), "")
        if fld(gate, "winnerRet") != "1" or fld(gate, "loserRet") != "0" \
                or fld(gate, "taskStatus") != ("RanToCompletion" if winner == "success" else "Canceled"):
            reasons.append("HOST_RACE_GATE_DONE does not prove exactly one winner/loser and terminal status")
        joined = next((ln for ln in lines if ln.startswith("HOST_RACE_JOINED")), "")
        if fld(joined, "joinedSuccess") != "True" or fld(joined, "joinedCancel") != "True":
            reasons.append("race threads did not both join (possible lost wakeup)")
        # Mode-specific gate evidence inside the attempts.
        if winner == "success":
            cb = race_events(lines, "RACE_CANCEL_CALLBACK_ENTER")
            if len(cb) != 1:
                reasons.append(f"RACE_CANCEL_CALLBACK_ENTER count={len(cb)} expected=1 (cancel attempt active inside Cancel)")
            cret = race_events(lines, "RACE_CANCEL_TRY_RETURN")
            if cret and fld(cret[0], "callbackReleased") != "True":
                reasons.append("cancel callback was not released after the success transition")
            sg = race_events(lines, "RACE_SUCCESS_GATE_RELEASED")
            if len(sg) != 1 or fld(sg[0], "gateReleased") != "True":
                reasons.append("success gate (waiting for cancel callback) not released")
        else:
            sg = race_events(lines, "RACE_SUCCESS_GATE_RELEASED")
            if len(sg) != 1 or fld(sg[0], "gateReleased") != "True":
                reasons.append("success gate (blocked inside attempt) not released after cancel transition")
            cg = race_events(lines, "RACE_CANCEL_GATE_RELEASED")
            if len(cg) != 1 or fld(cg[0], "successEntered") != "True":
                reasons.append("cancel gate (waiting for success ENTER) not released by success ENTER")

    if mode == "cancel":
        cancel_outcome_checks()
        gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
        if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") != "Canceled" or fld(gate, "acked") != "1":
            reasons.append("HOST_CANCEL_REQUEST_RETURNED does not prove same-task terminal Canceled after ack")
        req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING")), "")
        if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0":
            reasons.append("HOST_CANCEL_REQUESTING does not prove pre-request retention (WaitingForActivation, bridgeReleaseBefore=0)")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_CANCEL_REQUESTING ", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"cancel order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "TASK_CANCEL_EXTRACT ")):
            reasons.append("cancel extraction not after CORO_PROBE_AFTER in the resumed segment")
        rel_i = idx(out, "BRIDGE_ENTER op=release ")
        if idx(out, "HOST_CANCEL_REQUESTING ") > rel_i:
            reasons.append("handle release precedes the cancellation request")
        if race_events(lines, "RACE_ATTEMPT_ENTER"):
            reasons.append("sequential cancel trace contains race attempts (mode confusion)")
    elif mode == "fault":
        if count("TASK_FAULT_EXTRACT ") != 1:
            reasons.append(f"TASK_FAULT_EXTRACT count={count('TASK_FAULT_EXTRACT ')} expected=1")
        fe = next((ln for ln in lines if ln.startswith("TASK_FAULT_EXTRACT ")), "")
        if fld(fe, "status") != "Faulted" or fld(fe, "innerType") != "System.InvalidOperationException" \
                or fld(fe, "innerMessage") != "kolt-step31-fixture-fault" or fld(fe, "faultCode") != FAULT_CODE:
            reasons.append("TASK_FAULT_EXTRACT does not bind Faulted status to the controlled fixture exception/code")
        if count("TASK_RESULT_EXTRACT ") != 0:
            reasons.append("result extraction occurred on the fault path (Task.Result must not be accessed)")
        if fld(rl, "result") != FAULT_RESULT:
            reasons.append(f"RESULT result={fld(rl, 'result')} expected={FAULT_RESULT}")
        if fld(rl, "faultKind") != "2" or fld(rl, "faultCode") != FAULT_CODE:
            reasons.append("RESULT faultKind/faultCode not 2/31031")
        if fld(rl, "faultExtracts") != "1" or fld(rl, "resultExtracts") != "0":
            reasons.append("RESULT faultExtracts/resultExtracts not 1/0")
        if fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeFaultCode") != "1":
            reasons.append("RESULT bridgeResult/bridgeFaultCode not 0/1")
        if fld(rl, "bridgeCancelCode") != "0" or fld(rl, "cancelExtracts") != "0" \
                or fld(rl, "cancelFlag") != "0" or fld(rl, "outcomeKind") != "2" \
                or count("TASK_CANCEL_EXTRACT ") != 0:
            reasons.append("fault trace shows cancel outcome leakage (bridgeCancelCode/cancelExtracts/cancelFlag/outcomeKind)")
        if fld(rl, "bridgeIsCanceled") != "1":
            reasons.append("fault trace bridgeIsCanceled not 1 (cancel query precedes fault query)")
        if fld(rl, "faultType") != "System.InvalidOperationException" \
                or fld(rl, "faultMessage") != "kolt-step31-fixture-fault":
            reasons.append("RESULT faultType/faultMessage do not bind the fixture exception")
        gate = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE")), "")
        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") != "Faulted" or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_FAULTING_GATE ", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"fault order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("fault extraction not after CORO_PROBE_AFTER in the resumed segment")
    elif mode == "own-resume":
        success_outcome_checks()
        evaluate_own_resume(lines, rl, out, cont, reasons)
    elif mode == "gc-own-resume":
        success_outcome_checks()
        evaluate_own_resume(lines, rl, out, cont, reasons)
        evaluate_gc_overlap(lines, rl, out, cont, reasons)
    elif mode == "gc":
        success_outcome_checks()
        evaluate_gc(lines, rl, out, cont, success_outcome_checks, reasons)
    elif mode == "after":
        success_outcome_checks()
        if "HOST_GC_" in out:
            reasons.append("after trace contains HOST_GC_ markers (mode confusion; gc credit requires mode=gc)")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"after order violated indices={idxs} markers={order}")
        if race_events(lines, "RACE_ATTEMPT_ENTER"):
            reasons.append("sequential after trace contains race attempts (mode confusion)")
    elif mode == "race-success":
        success_outcome_checks()
        race_overlap_checks("success", "cancel")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_RACE_REQUESTING ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_RESULT_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"race-success order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "TASK_RESULT_EXTRACT ")):
            reasons.append("result extraction not after CORO_PROBE_AFTER in the resumed segment")
    elif mode == "race-cancel":
        cancel_outcome_checks()
        race_overlap_checks("cancel", "success")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_RACE_REQUESTING ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"race-cancel order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "TASK_CANCEL_EXTRACT ")):
            reasons.append("cancel extraction not after CORO_PROBE_AFTER in the resumed segment")
        if idx(out, "HOST_RACE_REQUESTING ") > idx(out, "BRIDGE_ENTER op=release "):
            reasons.append("handle release precedes the race requesting")
    else:
        reasons.append(f"unknown mode {mode!r}")
    return reasons


def main(argv):
    if len(argv) != 3:
        print("usage: own_predicate60.py <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|gc-own-resume|gc-own-teardown> <runner-log-file>", file=sys.stderr)
        return 2
    mode, path = argv[1], argv[2]
    reasons = evaluate(mode, stdout_of(path))
    if reasons:
        print(f"FAIL mode={mode} trace={path} reasons={reasons}")
        return 1
    print(f"PASS mode={mode} trace={path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
