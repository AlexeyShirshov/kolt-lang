#!/usr/bin/env python3
"""Adapt inlinecancel_predicate67.py (copy of step66 earlycancel predicate)
to step67: add mode cancelinline requiring the inline gate inside the
unreturned registration call (REGISTER_INLINE_GATE_BEFORE/DONE between
BRIDGE_ENTER and BRIDGE_EXIT op=register_continuation, continuation
nested on registration thread A before CONTINUATION_REGISTERED),
deferred publication (stage4, no stage5), ack claim origin=2, same-frame
resume on A, exactly one canceled extract on A. cancelbefore logic kept
unchanged; cross-mode rejection via RESULT mode + mode-specific gates."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step67/inlinecancel_predicate67.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep('Usage: earlycancel_predicate66.py <cancel|cancelmig|cancelbefore|fault|after> <runner-log-file>',
    'Usage: inlinecancel_predicate67.py <cancel|cancelmig|cancelbefore|cancelinline|fault|after> <runner-log-file>')
rep("""    mig = (mode == "cancelmig")
    early = (mode == "cancelbefore")""",
    """    mig = (mode == "cancelmig")
    early = (mode == "cancelbefore")
    inline = (mode == "cancelinline")""")
rep("""    if early:
        if count("RESUME_TRACE stage=5 ") != 0 or count("RESUME_TRACE stage=4 ") != 1:
            reasons.append("deferred traces: expected no stage=5 (ack not deferred-first) and exactly one stage=4 (continuation outcome deferred before ack)")""",
    """    if early or inline:
        if count("RESUME_TRACE stage=5 ") != 0 or count("RESUME_TRACE stage=4 ") != 1:
            reasons.append("deferred traces: expected no stage=5 (ack not deferred-first) and exactly one stage=4 (continuation outcome deferred before ack)")""")
rep('    if fld(rl, "origin") != ("2" if early else "1"):',
    '    if fld(rl, "origin") != ("2" if (early or inline) else "1"):')
rep('        reasons.append(f"RESULT origin={fld(rl, \'origin\')} expected={\'2\' if early else \'1\'}")',
    '        reasons.append(f"RESULT origin={fld(rl, \'origin\')} expected={\'2\' if (early or inline) else \'1\'}")')
# ackret block: add inline branch
rep("""    if early:
        if fld(ackret, "ack_result") != CANCEL_RESULT or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack-claim delivery of the deferred canceled outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") == fld(a, "tid"):
            reasons.append("cancelbefore probe_after tid must be the ack thread A, distinct from the continuation thread that published the deferred outcome")
        if fld(a, "tid") != fld(a_enter, "osTid"):
            reasons.append("cancelbefore probe_after tid is not thread A osTid (ack thread)")
        if fld(a, "distinct") != "0":
            reasons.append("cancelbefore CORO_PROBE_AFTER distinct field != 0 (resume on the ack thread)")
    else:""",
    """    if early:
        if fld(ackret, "ack_result") != CANCEL_RESULT or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack-claim delivery of the deferred canceled outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") == fld(a, "tid"):
            reasons.append("cancelbefore probe_after tid must be the ack thread A, distinct from the continuation thread that published the deferred outcome")
        if fld(a, "tid") != fld(a_enter, "osTid"):
            reasons.append("cancelbefore probe_after tid is not thread A osTid (ack thread)")
        if fld(a, "distinct") != "0":
            reasons.append("cancelbefore CORO_PROBE_AFTER distinct field != 0 (resume on the ack thread)")
    elif inline:
        if fld(ackret, "ack_result") != CANCEL_RESULT or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack-claim delivery of the inline-deferred canceled outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("cancelinline probe_after tid is not the inline continuation osTid (publication thread A)")
        if fld(a, "tid") != fld(a_enter, "osTid"):
            reasons.append("cancelinline probe_after tid is not thread A osTid (registration/ack thread)")
        if fld(a, "distinct") != "0":
            reasons.append("cancelinline CORO_PROBE_AFTER distinct field != 0 (resume on the registration thread A)")
    else:""")
# loop block
rep("""    if early:
        if len(loop) != 0 or fld(rl, "loopDispatched") != "0":
            reasons.append("cancelbefore must have no loop dispatch before the deferred publication (ack-first loop not run in this ordering)")""",
    """    if early or inline:
        if len(loop) != 0 or fld(rl, "loopDispatched") != "0":
            reasons.append("early/inline must have no loop dispatch before the deferred publication (ack-first loop not run in this ordering)")""")
# cancel-family condition
rep('    if mode == "cancel" or mode == "cancelmig" or mode == "cancelbefore":',
    '    if mode == "cancel" or mode == "cancelmig" or mode == "cancelbefore" or mode == "cancelinline":')
# append inline-specific checks inside the cancel family: anchor at start of "if early:" gate block (the one after cancel family RESULT checks)
rep("""        if early:
            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_GATE_DONE_BEFORE_ACK")), "")""",
    """        if inline:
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
            if fld(rl, "inlineCancel") != "1" or fld(rl, "inlineAlready") != "1" or fld(rl, "inlineGateRet") != "1" \\
                    or fld(rl, "earlyCancel") != "0" \\
                    or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != CANCEL_RESULT \\
                    or fld(rl, "cancelExtractOsTid") != fld(a, "tid"):
                reasons.append("cancelinline RESULT inlineCancel/inlineAlready/inlineGateRet/continuationResult/ack_result/cancelExtractOsTid inconsistent (inline-deferred publication must precede the ack claim)")
            deferred = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE")), "")
            if fld(deferred, "inlineAlready") != "True" or fld(deferred, "inlineGateRet") != "1" or fld(deferred, "outcome") != "1" or fld(deferred, "acked") != "0" \\
                    or fld(deferred, "claim") != "0" or fld(deferred, "resume_count") != "0" or fld(deferred, "continuationResult") != DEFERRED \\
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
            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_GATE_DONE_BEFORE_ACK")), "")""")
# order list for inline
rep("""        if early:
            order = ["HOST_YIELD_OBSERVED", "HOST_CANCEL_REQUESTING_BEFORE_ACK ",""",
    """        if inline:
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
            order = ["HOST_YIELD_OBSERVED", "HOST_CANCEL_REQUESTING_BEFORE_ACK ",""")
# usage line in main
rep('        print("usage: earlycancel_predicate66.py <cancel|cancelmig|cancelbefore|fault|after> <runner-log-file>", file=sys.stderr)',
    '        print("usage: inlinecancel_predicate67.py <cancel|cancelmig|cancelbefore|cancelinline|fault|after> <runner-log-file>", file=sys.stderr)')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"predicate adapted sha256={sha(P)}")
assert "cancelinline" in t
print("adapt_predicate67 PASS")
