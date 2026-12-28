#!/usr/bin/env python3
"""Adapt the pristine step65 cancelmig predicate (copied to
earlycancel_predicate66.py by scaffold66.py) by adding the
cancelbefore early-cancel mode (step 66). cancel/cancelmig/fault/
after invariants are preserved; only the ack-first common checks
(stage5/origin=1/ackret/loop/cont-tid) become conditional."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/earlycancel_predicate66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

rep('''"""Step 65 cancel-migration predicate (evidence helper only).

Usage: cancelmig_predicate65.py <cancel|cancelmig|fault|after> <runner-log-file>''',
'''"""Step 66 early-cancel predicate (evidence helper only).

Usage: earlycancel_predicate66.py <cancel|cancelmig|cancelbefore|fault|after> <runner-log-file>''')

rep('''    mig = (mode == "cancelmig")''',
'''    mig = (mode == "cancelmig")
    early = (mode == "cancelbefore")''')

rep('''    if count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
        reasons.append("deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
    if fld(rl, "origin") != "1":
        reasons.append(f"RESULT origin={fld(rl, 'origin')} expected=1")''',
'''    if early:
        if count("RESUME_TRACE stage=5 ") != 0 or count("RESUME_TRACE stage=4 ") != 1:
            reasons.append("deferred traces: expected no stage=5 (ack not deferred-first) and exactly one stage=4 (continuation outcome deferred before ack)")
    elif count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
        reasons.append("deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
    if fld(rl, "origin") != ("2" if early else "1"):
        reasons.append(f"RESULT origin={fld(rl, 'origin')} expected={'2' if early else '1'}")''')

rep('''    ackret = next((ln for ln in lines if ln.startswith("HOST_ACK_RETURN")), "")
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \\
            or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
    if fld(cont, "osTid") != fld(a, "tid"):
        reasons.append("probe_after tid is not continuation osTid")''',
'''    ackret = next((ln for ln in lines if ln.startswith("HOST_ACK_RETURN")), "")
    if early:
        if fld(ackret, "ack_result") != CANCEL_RESULT or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack-claim delivery of the deferred canceled outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") == fld(a, "tid"):
            reasons.append("cancelbefore probe_after tid must be the ack thread A, distinct from the continuation thread that published the deferred outcome")
        if fld(a, "tid") != fld(a_enter, "osTid"):
            reasons.append("cancelbefore probe_after tid is not thread A osTid (ack thread)")
        if fld(a, "distinct") != "0":
            reasons.append("cancelbefore CORO_PROBE_AFTER distinct field != 0 (resume on the ack thread)")
    else:
        if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
            reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("probe_after tid is not continuation osTid")''')

rep('''    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")''',
'''    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if early:
        if len(loop) != 0 or fld(rl, "loopDispatched") != "0":
            reasons.append("cancelbefore must have no loop dispatch before the deferred publication (ack-first loop not run in this ordering)")
    elif len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")''')

rep('''    if mode == "cancel" or mode == "cancelmig":''',
'''    if mode == "cancel" or mode == "cancelmig" or mode == "cancelbefore":''')

# gate/req/order conditional inside the cancel branch: replace the
# ack-first gate checks and order list with conditional forms.
rep('''        gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
        if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") != "Canceled" or fld(gate, "acked") != "1":
            reasons.append("HOST_CANCEL_REQUEST_RETURNED does not prove same-task terminal Canceled after ack")
        req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING")), "")
        if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0":
            reasons.append("HOST_CANCEL_REQUESTING does not prove pre-request retention (WaitingForActivation, bridgeReleaseBefore=0)")''',
'''        if early:
            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_GATE_DONE_BEFORE_ACK")), "")
            if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") != "Canceled" or fld(gate, "acked") != "0" \\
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
            if fld(rl, "earlyCancel") != "1" or fld(rl, "deferredBeforeAck") != "1" \\
                    or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != CANCEL_RESULT \\
                    or fld(rl, "cancelExtractOsTid") != fld(a, "tid"):
                reasons.append("cancelbefore RESULT earlyCancel/deferredBeforeAck/continuationResult/ack_result/cancelExtractOsTid inconsistent (deferred publication must precede the ack claim)")
            deferred = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
            if fld(deferred, "deferredSignaled") != "True" or fld(deferred, "outcome") != "1" or fld(deferred, "acked") != "0" \\
                    or fld(deferred, "claim") != "0" or fld(deferred, "resume_count") != "0" or fld(deferred, "continuationResult") != DEFERRED \\
                    or fld(deferred, "cancelExtracts") != "0" or fld(deferred, "bridgeCancelCode") != "0" or fld(deferred, "bridgeIsCanceled") != "0" or fld(deferred, "bridgeRelease") != "0" or fld(deferred, "antecedentStatus") != "Canceled":
                reasons.append("HOST_DEFERRED_OBSERVED_BEFORE_ACK does not prove the deferred canceled outcome before ack with no premature resume/extraction/release")
        else:
            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
            if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") != "Canceled" or fld(gate, "acked") != "1":
                reasons.append("HOST_CANCEL_REQUEST_RETURNED does not prove same-task terminal Canceled after ack")
            req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING")), "")
            if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0":
                reasons.append("HOST_CANCEL_REQUESTING does not prove pre-request retention (WaitingForActivation, bridgeReleaseBefore=0)")''')

rep('''        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_CANCEL_REQUESTING ", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]''',
'''        if early:
            order = ["HOST_YIELD_OBSERVED", "HOST_CANCEL_REQUESTING_BEFORE_ACK ", "HOST_CANCEL_GATE_DONE_BEFORE_ACK",
                     "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
                     "CLR_CONTINUATION_DEFERRED", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
                     "HOST_YIELD_ACK ", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
        else:
            order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                     "HOST_CANCEL_REQUESTING ", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]''')

# the idx-vs-release check at the end of the cancel branch references
# HOST_CANCEL_REQUESTING generically; keep it (early line contains it).

rep('''        print("usage: cancelmig_predicate65.py <cancel|cancelmig|fault|after> <runner-log-file>", file=sys.stderr)''',
'''        print("usage: earlycancel_predicate66.py <cancel|cancelmig|cancelbefore|fault|after> <runner-log-file>", file=sys.stderr)''')

open(P,"w",encoding="utf-8").write(t)
print("adapt_predicate66 PASS sha256="+sha(P))
assert "cancelbefore" in t
