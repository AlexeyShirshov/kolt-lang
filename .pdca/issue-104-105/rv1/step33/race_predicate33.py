#!/usr/bin/env python3
"""Step 33 race predicate (evidence helper only).

Usage: race_predicate33.py <cancel|fault|after|race-success|race-cancel> <runner-log-file>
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


def evaluate(mode, out):
    reasons = []
    lines = out.splitlines()
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not rl.startswith("RESULT=OK "):
        reasons.append("result line is not RESULT=OK")
    if fld(rl, "mode") != mode:
        reasons.append(f"RESULT mode={fld(rl, 'mode')} expected={mode}")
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
                 "HOST_CANCEL_REQUESTING ", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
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
                 "HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"fault order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("fault extraction not after CORO_PROBE_AFTER in the resumed segment")
    elif mode == "after":
        success_outcome_checks()
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ", "HOST_GATE_COMPLETED ",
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
        print("usage: race_predicate33.py <cancel|fault|after|race-success|race-cancel> <runner-log-file>", file=sys.stderr)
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
