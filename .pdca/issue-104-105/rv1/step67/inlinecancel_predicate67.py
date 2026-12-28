#!/usr/bin/env python3
"""Step 66 early-cancel predicate (evidence helper only).

Usage: inlinecancel_predicate67.py <cancel|cancelmig|cancelbefore|cancelinline|fault|after> <runner-log-file>
Parses the --- stdout --- section and applies step-32 invariants for
the claimed mode: genuine suspension with in-coroutine probes on A,
yield acknowledgement proven before the gate (ack stage11 -> deferred
stage5 -> HOST_ACK_RETURN acked=1/outcome=0/claim=0), loop progress
while Pending, exactly one claimed resume (stage 6, origin=1) after
the gate, one live reprobe refusal (stage 9), then destroys, token
release and two retired refusals (stage 10, INT_MIN). Every pending
mode now queries the canceled state first (bridgeIsCanceled=1).

cancelmig mode additionally requires (on top of the plain cancel
requirements below): probe_after TID distinct from probe_before and
from THREAD_A_ENTER osTid (CORO_PROBE_AFTER distinct=1,
CORO_PROBE_BEFORE match_a=1), RESULT aTid==probe_beforeTid with
cancelMig=1, cancelExtractOsTid (RESULT and TASK_CANCEL_EXTRACT
osTid) == probe_after TID, A alive at continuation enter
(THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True,
aOsTid==probe_before, continuationOsTid==probe_after) and at
probe_after (a_alive=1), stage=6 claim trace osTid==probe_after for
the same token, CLR_CONTINUATION_ENTER token matching the probes
with antecedentStatus=Canceled, and gate/continuation/extract
handle+taskId binding to the same Task.
cancel mode additionally requires: HOST_CANCEL_REQUESTING after the
ack with bridgeReleaseBefore=0, HOST_CANCEL_REQUEST_RETURNED
cancelRet=1 taskStatus=Canceled for the same handle (the request
alone is not credited: terminal Canceled must be observed), CLR
continuation entering after the request with
antecedentStatus=Canceled, exactly one TASK_CANCEL_EXTRACT with
status=Canceled and cancelCode 32031, RESULT
result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1
cancelCode=32031 cancelExtracts=1 faultExtracts=0 resultExtracts=0,
bridgeResult=0, bridgeCancelCode=1, bridgeIsFaulted=0, no
TASK_RESULT_EXTRACT/TASK_FAULT_EXTRACT line, and the first handle
release (BRIDGE_ENTER op=release) strictly after the cancel extract
(105-CANCEL-3: the cancellation request itself releases nothing).

fault mode (retained step-31 regression) additionally requires the
step-31 fault invariants plus bridgeIsCanceled=1/bridgeCancelCode=0.
A success (after) or fault trace must be rejected in cancel mode and
vice versa.
Exit 0 = accepted for the mode; exit 1 = rejected (reasons printed).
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


def stdout_of(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    return m.group(1) if m else text


def idx(out, marker):
    return out.find(marker)


def evaluate(mode, out):
    mig = (mode == "cancelmig")
    early = (mode == "cancelbefore")
    inline = (mode == "cancelinline")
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
    if early or inline:
        if count("RESUME_TRACE stage=5 ") != 0 or count("RESUME_TRACE stage=4 ") != 1:
            reasons.append("deferred traces: expected no stage=5 (ack not deferred-first) and exactly one stage=4 (continuation outcome deferred before ack)")
    elif count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
        reasons.append("deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
    if fld(rl, "origin") != ("2" if (early or inline) else "1"):
        reasons.append(f"RESULT origin={fld(rl, 'origin')} expected={'2' if (early or inline) else '1'}")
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
    if early:
        if fld(ackret, "ack_result") != CANCEL_RESULT or fld(ackret, "acked") != "1" \
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack-claim delivery of the deferred canceled outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") == fld(a, "tid"):
            reasons.append("cancelbefore probe_after tid must be the ack thread A, distinct from the continuation thread that published the deferred outcome")
        if fld(a, "tid") != fld(a_enter, "osTid"):
            reasons.append("cancelbefore probe_after tid is not thread A osTid (ack thread)")
        if fld(a, "distinct") != "0":
            reasons.append("cancelbefore CORO_PROBE_AFTER distinct field != 0 (resume on the ack thread)")
    elif inline:
        if fld(ackret, "ack_result") != CANCEL_RESULT or fld(ackret, "acked") != "1" \
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack-claim delivery of the inline-deferred canceled outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("cancelinline probe_after tid is not the inline continuation osTid (publication thread A)")
        if fld(a, "tid") != fld(a_enter, "osTid"):
            reasons.append("cancelinline probe_after tid is not thread A osTid (registration/ack thread)")
        if fld(a, "distinct") != "0":
            reasons.append("cancelinline CORO_PROBE_AFTER distinct field != 0 (resume on the registration thread A)")
    else:
        if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \
                or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
            reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("probe_after tid is not continuation osTid")
    if mig:
        if fld(a, "tid") == fld(b, "tid"):
            reasons.append("cancelmig probe_after tid is not distinct from probe_before tid (no A->B migration on the cancellation path)")
        if fld(a, "tid") == fld(a_enter, "osTid"):
            reasons.append("cancelmig probe_after tid equals thread A osTid")
        if fld(a, "distinct") != "1":
            reasons.append("cancelmig CORO_PROBE_AFTER distinct field != 1")
        if fld(b, "match_a") != "1":
            reasons.append("cancelmig CORO_PROBE_BEFORE match_a != 1")
        if fld(rl, "aTid") != fld(b, "tid"):
            reasons.append("cancelmig RESULT aTid is not the probe_before tid (thread A)")
        if fld(rl, "cancelMig") != "1":
            reasons.append("cancelmig RESULT cancelMig != 1")
        if fld(rl, "cancelExtractOsTid") != fld(a, "tid"):
            reasons.append("cancelmig RESULT cancelExtractOsTid is not probe_after tid (cancellation not handled on B inside the resumed segment)")
        alive = next((ln for ln in lines if ln.startswith("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")), "")
        if fld(alive, "aThreadAlive") != "True" or fld(alive, "aOsTid") != fld(b, "tid") or fld(alive, "continuationOsTid") != fld(a, "tid"):
            reasons.append("cancelmig THREAD_A_ALIVE_AT_CONTINUATION_ENTER does not bind A alive with distinct B at continuation enter")
        s6 = next((ln for ln in lines if ln.startswith("RESUME_TRACE stage=6 ")), "")
        if fld(s6, "osTid") != fld(a, "tid"):
            reasons.append("cancelmig stage=6 claim trace osTid is not probe_after tid B")
        if fld(s6, "token") != fld(a, "token"):
            reasons.append("cancelmig stage=6 token mismatch with probes")
        if fld(cont, "token") != fld(a, "token") or fld(cont, "antecedentStatus") != "Canceled":
            reasons.append("cancelmig CLR_CONTINUATION_ENTER token/antecedentStatus mismatch")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if early or inline:
        if len(loop) != 0 or fld(rl, "loopDispatched") != "0":
            reasons.append("early/inline must have no loop dispatch before the deferred publication (ack-first loop not run in this ordering)")
    elif len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")

    if mode == "cancel" or mode == "cancelmig" or mode == "cancelbefore" or mode == "cancelinline":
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
        if inline:
            gbc = next((ln for ln in lines if ln.startswith("REGISTER_INLINE_GATE_BEFORE")), "")
            gdc = next((ln for ln in lines if ln.startswith("REGISTER_INLINE_GATE_DONE")), "")
            if count("REGISTER_INLINE_GATE_BEFORE") != 1 or count("REGISTER_INLINE_GATE_DONE") != 1:
                reasons.append("cancelinline inline gate markers not exactly once")
            if fld(gbc, "taskCompletedBeforeGate") != "False" or fld(gbc, "taskStatusBeforeGate") != "WaitingForActivation":
                reasons.append("REGISTER_INLINE_GATE_BEFORE does not prove the SAME Task still pending at gate entry")
            if fld(gdc, "gateRet") != "1" or fld(gdc, "taskCompletedAfterGate") != "True" or fld(gdc, "taskStatusAfterGate") != "Canceled":
                reasons.append("REGISTER_INLINE_GATE_DONE does not prove the SAME Task transitioned to Canceled inside the active registration call")
            if fld(gbc, "handle") != fld(cont, "handle") or fld(gdc, "handle") != fld(cont, "handle"):
                reasons.append("cancelinline gate handle is not the continuation handle (different Task)")
            if fld(gbc, "taskId") != fld(cont, "taskId") or fld(gdc, "taskId") != fld(cont, "taskId"):
                reasons.append("cancelinline gate taskId is not the continuation taskId (different Task)")
            if fld(gbc, "token") != fld(cont, "token") or fld(gdc, "token") != fld(cont, "token") or fld(gbc, "token") != fld(b, "token"):
                reasons.append("cancelinline gate token mismatch with continuation/probe token")
            if fld(gbc, "osTid") != fld(a_enter, "osTid") or fld(gdc, "osTid") != fld(a_enter, "osTid"):
                reasons.append("cancelinline gate osTid is not registration thread A")
            regmark = next((ln for ln in lines if ln.startswith("CONTINUATION_REGISTERED")), "")
            if fld(regmark, "antecedentCompleted") != "True" or fld(regmark, "continuationEnterSoFar") != "1":
                reasons.append("CONTINUATION_REGISTERED does not prove the continuation already entered before registration returned (antecedentCompleted=True continuationEnterSoFar=1)")
            if count("HOST_CANCEL_REQUESTING_BEFORE_ACK") != 0 or count("HOST_CANCEL_GATE_DONE_BEFORE_ACK") != 0 or count("HOST_DEFERRED_OBSERVED_BEFORE_ACK") != 0:
                reasons.append("cancelinline trace contains before-ordering markers (must be inline, not after ramp return)")
            if fld(ce, "handle") != fld(cont, "handle") or fld(ce, "taskId") != fld(cont, "taskId"):
                reasons.append("cancelinline TASK_CANCEL_EXTRACT handle/taskId is not the continuation Task")
            if fld(ce, "osTid") != fld(a, "tid"):
                reasons.append("cancelinline TASK_CANCEL_EXTRACT osTid is not probe_after tid A (cancellation not handled by the ack-claimed resume)")
            if fld(rl, "inlineCancel") != "1" or fld(rl, "inlineAlready") != "1" or fld(rl, "inlineGateRet") != "1" \
                    or fld(rl, "earlyCancel") != "0" \
                    or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != CANCEL_RESULT \
                    or fld(rl, "cancelExtractOsTid") != fld(a, "tid"):
                reasons.append("cancelinline RESULT inlineCancel/inlineAlready/inlineGateRet/continuationResult/ack_result/cancelExtractOsTid inconsistent (inline-deferred publication must precede the ack claim)")
            deferred = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE")), "")
            if fld(deferred, "inlineAlready") != "True" or fld(deferred, "inlineGateRet") != "1" or fld(deferred, "outcome") != "1" or fld(deferred, "acked") != "0" \
                    or fld(deferred, "claim") != "0" or fld(deferred, "resume_count") != "0" or fld(deferred, "continuationResult") != DEFERRED \
                    or fld(deferred, "cancelExtracts") != "0" or fld(deferred, "bridgeCancelCode") != "0" or fld(deferred, "bridgeIsCanceled") != "0" or fld(deferred, "bridgeRelease") != "0" or fld(deferred, "antecedentStatus") != "Canceled":
                reasons.append("HOST_DEFERRED_OBSERVED_INLINE does not prove the inline-deferred canceled outcome with no premature resume/extraction/release")
            if fld(deferred, "continuationOsTid") != fld(a_enter, "osTid"):
                reasons.append("HOST_DEFERRED_OBSERVED_INLINE continuationOsTid is not thread A (inline publication thread)")
            yieldobs = next((ln for ln in lines if ln.startswith("HOST_YIELD_OBSERVED")), "")
            if fld(yieldobs, "taskState") != "Completed" or fld(yieldobs, "outcome") != "1" or fld(yieldobs, "acked") != "0":
                reasons.append("HOST_YIELD_OBSERVED does not prove genuine suspension after inline publication (taskState=Completed outcome=1 acked=0)")
            s4 = next((ln for ln in lines if ln.startswith("RESUME_TRACE stage=4 ")), "")
            if fld(s4, "osTid") != fld(a_enter, "osTid") or fld(s4, "outcome") != "1" or fld(s4, "acked") != "0" or fld(s4, "claim") != "0" or fld(s4, "resume_count") != "0":
                reasons.append("stage=4 inline publication trace not bound to thread A with deferred acked=0 claim=0 resume_count=0")
        elif early:
            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_GATE_DONE_BEFORE_ACK")), "")
            if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") != "Canceled" or fld(gate, "acked") != "0" \
                    or fld(gate, "outcome") != "1" or fld(gate, "claim") != "0" or fld(gate, "resume_count") != "0":
                reasons.append("HOST_CANCEL_GATE_DONE_BEFORE_ACK does not prove same-task terminal Canceled published before ack (acked=0 outcome=1 claim=0 resume_count=0)")
            req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING_BEFORE_ACK")), "")
            if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "acked") != "0" or fld(req, "bridgeReleaseBefore") != "0":
                reasons.append("HOST_CANCEL_REQUESTING_BEFORE_ACK does not prove ramp-returned, unacknowledged pre-request retention (WaitingForActivation acked=0 bridgeReleaseBefore=0)")
            if fld(gate, "handle") != fld(cont, "handle") or fld(req, "handle") != fld(cont, "handle"):
                reasons.append("cancelbefore gate/request handle is not the continuation handle (different Task)")
            if fld(ce, "handle") != fld(cont, "handle") or fld(ce, "taskId") != fld(cont, "taskId"):
                reasons.append("cancelbefore TASK_CANCEL_EXTRACT handle/taskId is not the continuation Task")
            if fld(ce, "osTid") != fld(a, "tid"):
                reasons.append("cancelbefore TASK_CANCEL_EXTRACT osTid is not probe_after tid A (cancellation not handled by the ack-claimed resume)")
            if fld(rl, "earlyCancel") != "1" or fld(rl, "deferredBeforeAck") != "1" \
                    or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != CANCEL_RESULT \
                    or fld(rl, "cancelExtractOsTid") != fld(a, "tid"):
                reasons.append("cancelbefore RESULT earlyCancel/deferredBeforeAck/continuationResult/ack_result/cancelExtractOsTid inconsistent (deferred publication must precede the ack claim)")
            deferred = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
            if fld(deferred, "deferredSignaled") != "True" or fld(deferred, "outcome") != "1" or fld(deferred, "acked") != "0" \
                    or fld(deferred, "claim") != "0" or fld(deferred, "resume_count") != "0" or fld(deferred, "continuationResult") != DEFERRED \
                    or fld(deferred, "cancelExtracts") != "0" or fld(deferred, "bridgeCancelCode") != "0" or fld(deferred, "bridgeIsCanceled") != "0" or fld(deferred, "bridgeRelease") != "0" or fld(deferred, "antecedentStatus") != "Canceled":
                reasons.append("HOST_DEFERRED_OBSERVED_BEFORE_ACK does not prove the deferred canceled outcome before ack with no premature resume/extraction/release")
        else:
            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
            if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") not in ("Canceled", "Missing") or fld(gate, "acked") != "1":
                reasons.append("HOST_CANCEL_REQUEST_RETURNED does not prove same-task terminal Canceled after ack (Canceled, or Missing after the continuation already extracted+released)")
            if fld(gate, "taskStatus") == "Missing" and fld(gate, "bridgeRelease") != "1":
                reasons.append("HOST_CANCEL_REQUEST_RETURNED Missing without the single release (unexplained handle disappearance)")
            req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING")), "")
            if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0":
                reasons.append("HOST_CANCEL_REQUESTING does not prove pre-request retention (WaitingForActivation, bridgeReleaseBefore=0)")
        if mode == "cancelmig":
            if not ((fld(gate, "outcome") == "0" and fld(gate, "claim") == "0" and fld(gate, "taskStatus") == "Canceled")
                    or (fld(gate, "outcome") == "1" and fld(gate, "claim") == "1" and fld(gate, "taskStatus") == "Missing")):
                reasons.append("cancelmig HOST_CANCEL_REQUEST_RETURNED snapshot is neither pre-claim (Canceled outcome=0 claim=0) nor post-release (Missing outcome=1 claim=1) at the cancellation gate after ack")
            if fld(gate, "handle") != fld(cont, "handle") or fld(req, "handle") != fld(cont, "handle"):
                reasons.append("cancelmig gate/request handle is not the continuation handle (different Task)")
            if fld(ce, "osTid") != fld(a, "tid"):
                reasons.append("cancelmig TASK_CANCEL_EXTRACT osTid is not probe_after tid B (cancellation not handled on B)")
            if fld(ce, "handle") != fld(cont, "handle") or fld(ce, "taskId") != fld(cont, "taskId"):
                reasons.append("cancelmig TASK_CANCEL_EXTRACT handle/taskId is not the continuation Task")
        if fld(cont, "antecedentStatus") != "Canceled":
            reasons.append("continuation antecedentStatus is not Canceled")
        if inline:
            order = ["TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
                     "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
                     "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
                     "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
                     "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
                     "HOST_DEFERRED_OBSERVED_INLINE",
                     "HOST_YIELD_ACK ", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
        elif early:
            order = ["HOST_YIELD_OBSERVED", "HOST_CANCEL_REQUESTING_BEFORE_ACK ",
                     "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
                     "CLR_CONTINUATION_DEFERRED", "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
                     "HOST_YIELD_ACK ", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
        else:
            order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                     "HOST_CANCEL_REQUESTING ", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
            if idx(out, "HOST_CANCEL_REQUESTING ") > idx(out, "HOST_CANCEL_REQUEST_RETURNED"):
                reasons.append("HOST_CANCEL_REQUEST_RETURNED precedes HOST_CANCEL_REQUESTING")
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"cancel order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "TASK_CANCEL_EXTRACT ")):
            reasons.append("cancel extraction not after CORO_PROBE_AFTER in the resumed segment")
        # 105-CANCEL-3: the cancellation request itself must not
        # release the handle; the (single) release happens only in
        # the generated cancel segment, after the cancel code was
        # extracted from the terminally canceled task.
        rel_i = idx(out, "BRIDGE_ENTER op=release ")
        canc_i = idx(out, "TASK_CANCEL_EXTRACT ")
        if rel_i < 0 or canc_i < 0 or not (canc_i < rel_i):
            reasons.append("first handle release is not strictly after TASK_CANCEL_EXTRACT")
        if idx(out, "HOST_CANCEL_REQUESTING ") > rel_i:
            reasons.append("handle release precedes the cancellation request")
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
        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") not in ("Faulted", "Missing") or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack (Faulted, or Missing after the continuation already extracted+released)")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_FAULTING_GATE ", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT "]
        if idx(out, "HOST_FAULTING_GATE ") > idx(out, "HOST_FAULT_GATE_DONE"):
            reasons.append("HOST_FAULT_GATE_DONE precedes HOST_FAULTING_GATE")
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"fault order violated indices={idxs} markers={order}")
        # TASK_FAULT_EXTRACT must occur inside the resumed frame, i.e.
        # after probe_after entry of the same resume (probe_after is
        # emitted by the bridge probe called first in the segment;
        # the fault query/extract bridge ops follow it).
        if not (after_i < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("fault extraction not after CORO_PROBE_AFTER in the resumed segment")
    elif mode == "after":
        if count("TASK_FAULT_EXTRACT ") != 0:
            reasons.append("fault extraction occurred on the success regression path")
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
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 "]
        if idx(out, "HOST_COMPLETING_GATE ") > idx(out, "HOST_GATE_COMPLETED "):
            reasons.append("HOST_GATE_COMPLETED precedes HOST_COMPLETING_GATE")
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"after order violated indices={idxs} markers={order}")
    else:
        reasons.append(f"unknown mode {mode!r}")
    return reasons


def main(argv):
    if len(argv) != 3:
        print("usage: inlinecancel_predicate67.py <cancel|cancelmig|cancelbefore|cancelinline|fault|after> <runner-log-file>", file=sys.stderr)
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
