#!/usr/bin/env python3
"""Step 64 fault-migration predicate (evidence helper only).

Usage: faultmig_predicate64.py <fault|faultdiag|faultbefore|faultinline|faultmig|after> <runner-log-file>
Parses the --- stdout --- section and applies step-31/61 invariants for
the claimed mode: genuine suspension with in-coroutine probes on A,
yield acknowledgement proven before the gate (ack stage11 -> deferred
stage5 -> HOST_ACK_RETURN acked=1/outcome=0/claim=0), loop progress
while Pending, exactly one claimed resume (stage 6, origin=1) after
the gate, one live reprobe refusal (stage 9), then destroys, token
release and two retired refusals (stage 10, INT_MIN).

faultmig mode additionally requires (on top of the plain fault
requirements below): probe_after TID distinct from probe_before and
from THREAD_A_ENTER osTid (CORO_PROBE_AFTER distinct=1,
CORO_PROBE_BEFORE match_a=1), RESULT aTid==probe_beforeTid with
faultMig=1 and earlyFault=inlineFault=0, faultExtractOsTid (RESULT
and TASK_FAULT_EXTRACT osTid) == probe_after TID, A alive at
continuation enter (THREAD_A_ALIVE_AT_CONTINUATION_ENTER
aThreadAlive=True, aOsTid==probe_before, continuationOsTid==
probe_after) and at probe_after (a_alive=1), stage=6 claim trace
osTid==probe_after for the same token, CLR_CONTINUATION_ENTER
token matching the probes with antecedentStatus=Faulted, and
gate/continuation/extract handle+taskId binding to the same Task.
fault mode additionally requires: HOST_FAULTING_GATE after the ack,
HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted for the same
handle, CLR continuation entering after the fault gate, exactly one
TASK_FAULT_EXTRACT with innerType System.InvalidOperationException,
innerMessage kolt-step31-fixture-fault and faultCode 31031, RESULT
result=-987654321 faultKind=2 faultCode=31031 faultExtracts=1
resultExtracts=0, bridgeResult=0, bridgeIsFaulted=1,
bridgeFaultCode=1, and no TASK_RESULT_EXTRACT line. A success (after)
trace must be rejected in fault mode and vice versa.
Exit 0 = accepted for the mode; exit 1 = rejected (reasons printed).
"""
import re
import sys

DEFERRED = "-2147483647"
RETIRED = "-2147483648"
FAULT_RESULT = "-987654321"
FAULT_CODE = "31031"
DIAG_CODE = "31061"
BAD_TYPE = "InteropProbe.BadMessageException"
SECOND_TYPE = "System.InvalidOperationException"
SECOND_MESSAGE = "second-exception-from-Message-getter-step61-diag"
SECOND_MESSAGE_INLINE = "second-exception-from-Message-getter-step63-diag"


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
    early = (mode == "faultbefore")
    inline = (mode == "faultinline")
    mig = (mode == "faultmig")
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
        if count("RESUME_TRACE stage=4 ") != 1 or count("RESUME_TRACE stage=5 ") != 0:
            reasons.append("deferred traces: expected exactly one stage=4 (completion deferred before ack) and no stage=5")
        if fld(rl, "origin") != "2":
            reasons.append(f"RESULT origin={fld(rl, 'origin')} expected=2 (ack-path claim)")
    else:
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
            or fld(rl, "bridgeIsFaulted") != "1":
        reasons.append("bridge counts read/isCompleted/release/register/isFaulted not 1/1/1/1/1")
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
    if early or inline:
        if fld(ackret, "ack_result") != FAULT_RESULT or fld(ackret, "acked") != "1" \
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack delivered the deferred fault (ack_result/acked/outcome/claim)")
        if early and (fld(cont, "osTid") == fld(a, "tid") or fld(cont, "osTid") == fld(b, "tid")):
            reasons.append("faultbefore continuation osTid must differ from probe_after/before (ack) thread A")
        if inline and fld(cont, "osTid") != fld(b, "tid"):
            reasons.append("faultinline continuation osTid must equal probe_before thread A (registration thread)")
        if inline and fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("faultinline continuation osTid must equal probe_after ack thread A")
        if fld(a, "tid") != fld(b, "tid"):
            reasons.append("probe_after tid is not thread A (ack-path resume)")
        loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
        if len(loop) != 0:
            reasons.append("loop progress lines present on early path (expected none: fault precedes ack, no pending loop dispatch)")
        if early:
            dob = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
            if fld(dob, "deferredSignaled") != "True" or fld(dob, "outcome") != "1" \
                    or fld(dob, "acked") != "0" or fld(dob, "claim") != "0" \
                    or fld(dob, "resume_count") != "0" or fld(dob, "continuationResult") != DEFERRED \
                    or fld(dob, "faultExtracts") != "0" or fld(dob, "resultExtracts") != "0" \
                    or fld(dob, "bridgeFaultCode") != "0" or fld(dob, "bridgeIsFaulted") != "0":
                reasons.append("HOST_DEFERRED_OBSERVED_BEFORE_ACK does not prove deferred-before-ack with zero extraction/resume")
            gateb = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE_BEFORE_ACK")), "")
            if fld(gateb, "faultRet") != "1" or fld(gateb, "taskStatus") != "Faulted" \
                    or fld(gateb, "acked") != "0" or fld(gateb, "outcome") != "1" \
                    or fld(gateb, "claim") != "0" or fld(gateb, "resume_count") != "0" \
                    or fld(gateb, "faultExtracts") != "0" or fld(gateb, "bridgeFaultCode") != "0":
                reasons.append("HOST_FAULT_GATE_DONE_BEFORE_ACK does not prove same-task Faulted published before ack with no extraction")
        if inline:
            dob = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE")), "")
            if fld(dob, "inlineAlready") != "True" or fld(dob, "inlineGateRet") != "1" \
                    or fld(dob, "outcome") != "1" or fld(dob, "acked") != "0" or fld(dob, "claim") != "0" \
                    or fld(dob, "resume_count") != "0" or fld(dob, "continuationResult") != DEFERRED \
                    or fld(dob, "continuationOsTid") != fld(b, "tid") \
                    or fld(dob, "faultExtracts") != "0" or fld(dob, "resultExtracts") != "0" \
                    or fld(dob, "bridgeFaultCode") != "0" or fld(dob, "bridgeIsFaulted") != "0" \
                    or fld(dob, "antecedentStatus") != "Faulted":
                reasons.append("HOST_DEFERRED_OBSERVED_INLINE does not prove inline-deferred with zero extraction/resume on thread A")
            gb = next((ln for ln in lines if ln.startswith("REGISTER_INLINE_GATE_BEFORE ")), "")
            if fld(gb, "taskCompletedBeforeGate") != "False" or fld(gb, "taskStatusBeforeGate") != "WaitingForActivation":
                reasons.append("REGISTER_INLINE_GATE_BEFORE does not prove the same Task still pending at gate entry inside registration")
            gd = next((ln for ln in lines if ln.startswith("REGISTER_INLINE_GATE_DONE ")), "")
            if fld(gd, "gateRet") != "1" or fld(gd, "taskCompletedAfterGate") != "True" or fld(gd, "taskStatusAfterGate") != "Faulted":
                reasons.append("REGISTER_INLINE_GATE_DONE does not prove the same Task Faulted inside the active registration call")
            if fld(gb, "osTid") != fld(b, "tid") or fld(gd, "osTid") != fld(b, "tid"):
                reasons.append("inline gate osTid is not registration thread A")
            cr = next((ln for ln in lines if ln.startswith("CONTINUATION_REGISTERED ")), "")
            if fld(cr, "continuationEnterSoFar") != "1" or fld(cr, "antecedentCompleted") != "True":
                reasons.append("CONTINUATION_REGISTERED does not prove the continuation entered before registration returned (inline)")
            yo = next((ln for ln in lines if ln.startswith("HOST_YIELD_OBSERVED ")), "")
            if fld(yo, "taskState") != "Completed" or fld(yo, "outcome") != "1" or fld(yo, "acked") != "0" or fld(yo, "claim") != "0":
                reasons.append("HOST_YIELD_OBSERVED does not prove genuine suspension return after inline publication with yield unacknowledged")
            if count("HOST_FAULTING_GATE_BEFORE_ACK") != 0 or count("HOST_FAULT_GATE_DONE_BEFORE_ACK") != 0:
                reasons.append("faultbefore gate markers present on faultinline path (distinction from before ordering lost)")
            order_inline = ["REGISTER_INLINE_GATE_BEFORE ", "REGISTER_INLINE_GATE_DONE ",
                            "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=4 ",
                            "CONTINUATION_REGISTERED", "CORO_PROBE_BEFORE token=",
                            "HOST_YIELD_OBSERVED", "HOST_DEFERRED_OBSERVED_INLINE",
                            "HOST_YIELD_ACK "]
            idxs_inline = [idx(out, m) for m in order_inline]
            if any(i < 0 for i in idxs_inline) or idxs_inline != sorted(idxs_inline):
                reasons.append(f"faultinline order violated indices={idxs_inline} markers={order_inline}")
        s4 = next((ln for ln in lines if ln.startswith("RESUME_TRACE stage=4 ")), "")
        if fld(s4, "outcome") != "1" or fld(s4, "acked") != "0" or fld(s4, "claim") != "0" or fld(s4, "resume_count") != "0":
            reasons.append("stage=4 deferred trace does not show outcome=1 acked=0 claim=0 resume_count=0")
        if inline and fld(s4, "osTid") != fld(b, "tid"):
            reasons.append("stage=4 inline deferred trace osTid is not registration thread A")
        if idx(out, "DIAG_MESSAGE_GETTER_ATTEMPT ") < ack_i:
            reasons.append("Message getter attempt not strictly after HOST_YIELD_ACK on early path")
    else:
        if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \
                or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
            reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("probe_after tid is not continuation osTid")
        if mig:
            if fld(a, "tid") == fld(b, "tid"):
                reasons.append("faultmig probe_after tid is not distinct from probe_before tid (no A->B migration on the fault path)")
            if fld(a, "tid") == fld(a_enter, "osTid"):
                reasons.append("faultmig probe_after tid equals thread A osTid")
            if fld(a, "distinct") != "1":
                reasons.append("faultmig CORO_PROBE_AFTER distinct field != 1")
            if fld(b, "match_a") != "1":
                reasons.append("faultmig CORO_PROBE_BEFORE match_a != 1")
            if fld(rl, "aTid") != fld(b, "tid"):
                reasons.append("faultmig RESULT aTid is not the probe_before tid (thread A)")
            if fld(rl, "faultMig") != "1":
                reasons.append("faultmig RESULT faultMig != 1")
            if fld(rl, "earlyFault") != "0" or fld(rl, "inlineFault") != "0":
                reasons.append("faultmig RESULT earlyFault/inlineFault not 0/0 (before/inline must not count as migration)")
            if fld(rl, "faultExtractOsTid") != fld(a, "tid"):
                reasons.append("faultmig RESULT faultExtractOsTid is not probe_after tid (fault not extracted on B inside the resumed segment)")
            alive = next((ln for ln in lines if ln.startswith("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")), "")
            if fld(alive, "aThreadAlive") != "True" or fld(alive, "aOsTid") != fld(b, "tid") or fld(alive, "continuationOsTid") != fld(a, "tid"):
                reasons.append("faultmig THREAD_A_ALIVE_AT_CONTINUATION_ENTER does not bind A alive with distinct B at continuation enter")
            s6 = next((ln for ln in lines if ln.startswith("RESUME_TRACE stage=6 ")), "")
            if fld(s6, "osTid") != fld(a, "tid"):
                reasons.append("faultmig stage=6 claim trace osTid is not probe_after tid B")
            if fld(s6, "token") != fld(a, "token"):
                reasons.append("faultmig stage=6 token mismatch with probes")
            if fld(cont, "token") != fld(a, "token") or fld(cont, "antecedentStatus") != "Faulted":
                reasons.append("faultmig CLR_CONTINUATION_ENTER token/antecedentStatus mismatch")
        loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
        if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
            reasons.append("loop progress while pending not observed exactly 3x with claim=0")

    if mode == "fault" or mode == "faultmig":
        if count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 0:
            reasons.append("Message getter attempt occurred on the plain fault path")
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
        if fld(rl, "faultType") != "System.InvalidOperationException" \
                or fld(rl, "faultMessage") != "kolt-step31-fixture-fault":
            reasons.append("RESULT faultType/faultMessage do not bind the fixture exception")
        gate = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE")), "")
        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") != "Faulted" or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack")
        if mode == "faultmig":
            if fld(gate, "outcome") != "0" or fld(gate, "claim") != "0":
                reasons.append("faultmig HOST_FAULT_GATE_DONE does not prove outcome held (outcome=0 claim=0) at the fault gate after ack")
            if fld(gate, "handle") != fld(cont, "handle"):
                reasons.append("faultmig gate handle is not the continuation handle (different Task)")
            if fld(fe, "osTid") != fld(a, "tid"):
                reasons.append("faultmig TASK_FAULT_EXTRACT osTid is not probe_after tid B (fault not handled on B)")
            if fld(fe, "handle") != fld(cont, "handle") or fld(fe, "taskId") != fld(cont, "taskId"):
                reasons.append("faultmig TASK_FAULT_EXTRACT handle/taskId is not the continuation Task")
            if fld(cont, "antecedentStatus") != "Faulted":
                reasons.append("faultmig CLR continuation did not observe antecedent Faulted")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"fault order violated indices={idxs} markers={order}")
        # TASK_FAULT_EXTRACT must occur inside the resumed frame, i.e.
        # after probe_after entry of the same resume (probe_after is
        # emitted by the bridge probe called first in the segment;
        # the fault query/extract bridge ops follow it).
        if not (after_i < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("fault extraction not after CORO_PROBE_AFTER in the resumed segment")
    elif mode == "faultdiag":
        if count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1:
            reasons.append(f"DIAG_MESSAGE_GETTER_ATTEMPT count={count('DIAG_MESSAGE_GETTER_ATTEMPT ')} expected=1 (getter actually read on the async path, not presumed)")
        ga = next((ln for ln in lines if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
        if fld(ga, "secondThrowType") != SECOND_TYPE or fld(ga, "secondThrowMessage") != SECOND_MESSAGE:
            reasons.append("DIAG_MESSAGE_GETTER_ATTEMPT does not identify the second exception")
        if count("TASK_FAULT_EXTRACT ") != 1:
            reasons.append(f"TASK_FAULT_EXTRACT count={count('TASK_FAULT_EXTRACT ')} expected=1")
        fe = next((ln for ln in lines if ln.startswith("TASK_FAULT_EXTRACT ")), "")
        if fld(fe, "status") != "Faulted" or fld(fe, "innerType") != BAD_TYPE \
                or fld(fe, "innerMessage") != "<message-getter-threw>" \
                or fld(fe, "messageDiag") != "caught-threw" \
                or fld(fe, "secondType") != SECOND_TYPE or fld(fe, "secondMessage") != SECOND_MESSAGE \
                or fld(fe, "faultCode") != DIAG_CODE:
            reasons.append("TASK_FAULT_EXTRACT does not bind Faulted+BAD_TYPE to a caught Message-getter failure and code 31061")
        if count("TASK_RESULT_EXTRACT ") != 0:
            reasons.append("result extraction occurred on the faultdiag path (Task.Result must not be accessed)")
        if fld(rl, "result") != FAULT_RESULT:
            reasons.append(f"RESULT result={fld(rl, 'result')} expected={FAULT_RESULT}")
        if fld(rl, "faultKind") != "2" or fld(rl, "faultCode") != DIAG_CODE:
            reasons.append("RESULT faultKind/faultCode not 2/31061")
        if fld(rl, "faultExtracts") != "1" or fld(rl, "resultExtracts") != "0":
            reasons.append("RESULT faultExtracts/resultExtracts not 1/0")
        if fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeFaultCode") != "1":
            reasons.append("RESULT bridgeResult/bridgeFaultCode not 0/1")
        if fld(rl, "faultType") != BAD_TYPE \
                or fld(rl, "faultMessage") != "<message-getter-threw>" \
                or fld(rl, "faultMessageDiag") != "caught-threw" \
                or fld(rl, "faultSecondType") != SECOND_TYPE \
                or fld(rl, "faultSecondMessage") != SECOND_MESSAGE:
            reasons.append("RESULT fault diag fields do not bind the caught getter failure to the original exception")
        gate = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE")), "")
        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") != "Faulted" or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack")
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
                 "TASK_FAULT_EXTRACT "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"faultdiag order violated indices={idxs} markers={order}")
        if not (after_i < idx(out, "DIAG_MESSAGE_GETTER_ATTEMPT ") < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("getter attempt/extraction not inside the resumed segment after CORO_PROBE_AFTER")
    elif mode == "faultbefore":
        if count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1:
            reasons.append(f"DIAG_MESSAGE_GETTER_ATTEMPT count={count('DIAG_MESSAGE_GETTER_ATTEMPT ')} expected=1 (getter actually read after ack on thread A, not presumed)")
        ga = next((ln for ln in lines if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
        if fld(ga, "secondThrowType") != SECOND_TYPE or fld(ga, "secondThrowMessage") != SECOND_MESSAGE:
            reasons.append("DIAG_MESSAGE_GETTER_ATTEMPT does not identify the second exception")
        if fld(ga, "thread") != fld(a_enter, "thread"):
            reasons.append("DIAG_MESSAGE_GETTER_ATTEMPT thread is not thread A (ack-path resume thread)")
        if count("TASK_FAULT_EXTRACT ") != 1:
            reasons.append(f"TASK_FAULT_EXTRACT count={count('TASK_FAULT_EXTRACT ')} expected=1")
        fe = next((ln for ln in lines if ln.startswith("TASK_FAULT_EXTRACT ")), "")
        if fld(fe, "status") != "Faulted" or fld(fe, "innerType") != BAD_TYPE \
                or fld(fe, "innerMessage") != "<message-getter-threw>" \
                or fld(fe, "messageDiag") != "caught-threw" \
                or fld(fe, "secondType") != SECOND_TYPE or fld(fe, "secondMessage") != SECOND_MESSAGE \
                or fld(fe, "faultCode") != DIAG_CODE:
            reasons.append("TASK_FAULT_EXTRACT does not bind Faulted+BAD_TYPE to a caught Message-getter failure and code 31061")
        if count("TASK_RESULT_EXTRACT ") != 0:
            reasons.append("result extraction occurred on the faultbefore path (Task.Result must not be accessed)")
        if fld(rl, "result") != FAULT_RESULT:
            reasons.append(f"RESULT result={fld(rl, 'result')} expected={FAULT_RESULT}")
        if fld(rl, "faultKind") != "2" or fld(rl, "faultCode") != DIAG_CODE:
            reasons.append("RESULT faultKind/faultCode not 2/31061")
        if fld(rl, "faultExtracts") != "1" or fld(rl, "resultExtracts") != "0":
            reasons.append("RESULT faultExtracts/resultExtracts not 1/0")
        if fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeFaultCode") != "1":
            reasons.append("RESULT bridgeResult/bridgeFaultCode not 0/1")
        if fld(rl, "faultType") != BAD_TYPE \
                or fld(rl, "faultMessage") != "<message-getter-threw>" \
                or fld(rl, "faultMessageDiag") != "caught-threw" \
                or fld(rl, "faultSecondType") != SECOND_TYPE \
                or fld(rl, "faultSecondMessage") != SECOND_MESSAGE:
            reasons.append("RESULT fault diag fields do not bind the caught getter failure to the original exception")
        if fld(rl, "earlyFault") != "1" or fld(rl, "deferredBeforeAck") != "1" \
                or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != FAULT_RESULT \
                or fld(rl, "loopDispatched") != "0":
            reasons.append("RESULT early/deferred/continuation/ack fields do not bind the before ordering")
        gate = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE_BEFORE_ACK")), "")
        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") != "Faulted" or fld(gate, "acked") != "0":
            reasons.append("HOST_FAULT_GATE_DONE_BEFORE_ACK does not prove same-task Faulted before ack")
        if fld(cont, "antecedentStatus") != "Faulted":
            reasons.append("CLR continuation did not observe antecedent Faulted")
        order = ["HOST_YIELD_OBSERVED", "HOST_FAULTING_GATE_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
                 "CLR_CONTINUATION_DEFERRED", "HOST_FAULT_GATE_DONE_BEFORE_ACK",
                 "HOST_DEFERRED_OBSERVED_BEFORE_ACK", "HOST_YIELD_ACK ",
                 "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
                 "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
                 "HOST_ACK_RETURN "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"faultbefore order violated indices={idxs} markers={order}")
        if not (idx(out, "HOST_YIELD_ACK ") < idx(out, "DIAG_MESSAGE_GETTER_ATTEMPT ") < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("getter attempt/extraction not after ack in the resumed segment")
    elif mode == "faultinline":
        if count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1:
            reasons.append(f"DIAG_MESSAGE_GETTER_ATTEMPT count={count('DIAG_MESSAGE_GETTER_ATTEMPT ')} expected=1 (getter actually read after ack on thread A, not presumed)")
        ga = next((ln for ln in lines if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
        if fld(ga, "secondThrowType") != SECOND_TYPE or fld(ga, "secondThrowMessage") != SECOND_MESSAGE_INLINE:
            reasons.append("DIAG_MESSAGE_GETTER_ATTEMPT does not identify the step63 second exception")
        if fld(ga, "thread") != fld(a_enter, "thread"):
            reasons.append("DIAG_MESSAGE_GETTER_ATTEMPT thread is not thread A (ack-path resume thread)")
        if count("TASK_FAULT_EXTRACT ") != 1:
            reasons.append(f"TASK_FAULT_EXTRACT count={count('TASK_FAULT_EXTRACT ')} expected=1")
        fe = next((ln for ln in lines if ln.startswith("TASK_FAULT_EXTRACT ")), "")
        if fld(fe, "status") != "Faulted" or fld(fe, "innerType") != BAD_TYPE \
                or fld(fe, "innerMessage") != "<message-getter-threw>" \
                or fld(fe, "messageDiag") != "caught-threw" \
                or fld(fe, "secondType") != SECOND_TYPE or fld(fe, "secondMessage") != SECOND_MESSAGE_INLINE \
                or fld(fe, "faultCode") != DIAG_CODE:
            reasons.append("TASK_FAULT_EXTRACT does not bind Faulted+BAD_TYPE to a caught Message-getter failure and code 31061 (inline)")
        if count("TASK_RESULT_EXTRACT ") != 0:
            reasons.append("result extraction occurred on the faultinline path (Task.Result must not be accessed)")
        if fld(rl, "result") != FAULT_RESULT:
            reasons.append(f"RESULT result={fld(rl, 'result')} expected={FAULT_RESULT}")
        if fld(rl, "faultKind") != "2" or fld(rl, "faultCode") != DIAG_CODE:
            reasons.append("RESULT faultKind/faultCode not 2/31061")
        if fld(rl, "faultExtracts") != "1" or fld(rl, "resultExtracts") != "0":
            reasons.append("RESULT faultExtracts/resultExtracts not 1/0")
        if fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeFaultCode") != "1":
            reasons.append("RESULT bridgeResult/bridgeFaultCode not 0/1")
        if fld(rl, "faultType") != BAD_TYPE \
                or fld(rl, "faultMessage") != "<message-getter-threw>" \
                or fld(rl, "faultMessageDiag") != "caught-threw" \
                or fld(rl, "faultSecondType") != SECOND_TYPE \
                or fld(rl, "faultSecondMessage") != SECOND_MESSAGE_INLINE:
            reasons.append("RESULT fault diag fields do not bind the caught getter failure to the original exception (inline)")
        if fld(rl, "inlineFault") != "1" or fld(rl, "inlineAlready") != "1" \
                or fld(rl, "inlineGateRet") != "1" or fld(rl, "earlyFault") != "0" \
                or fld(rl, "deferredBeforeAck") != "0" \
                or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != FAULT_RESULT \
                or fld(rl, "loopDispatched") != "0":
            reasons.append("RESULT inline/continuation/ack fields do not bind the inline ordering")
        if fld(cont, "antecedentStatus") != "Faulted":
            reasons.append("CLR continuation did not observe antecedent Faulted")
        order = ["TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
                 "REGISTER_INLINE_GATE_BEFORE ", "REGISTER_INLINE_GATE_DONE ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
                 "CLR_CONTINUATION_DEFERRED", "CONTINUATION_REGISTERED",
                 "CORO_PROBE_BEFORE token=", "HOST_YIELD_OBSERVED",
                 "HOST_DEFERRED_OBSERVED_INLINE", "HOST_YIELD_ACK ",
                 "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
                 "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
                 "HOST_ACK_RETURN "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"faultinline order violated indices={idxs} markers={order}")
        if not (idx(out, "HOST_YIELD_ACK ") < idx(out, "DIAG_MESSAGE_GETTER_ATTEMPT ") < idx(out, "TASK_FAULT_EXTRACT ")):
            reasons.append("getter attempt/extraction not after ack in the resumed segment (inline)")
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
        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ", "HOST_GATE_COMPLETED ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 "]
        idxs = [idx(out, m) for m in order]
        if any(i < 0 for i in idxs) or idxs != sorted(idxs):
            reasons.append(f"after order violated indices={idxs} markers={order}")
    else:
        reasons.append(f"unknown mode {mode!r}")
    return reasons


def main(argv):
    if len(argv) != 3:
        print("usage: faultmig_predicate64.py <fault|faultdiag|faultbefore|faultinline|faultmig|after> <runner-log-file>", file=sys.stderr)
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
