#!/usr/bin/env python3
"""Adapt step62 predicate copy to step63 inline-fault predicate:
adds mode faultinline (stage4 deferred inside registration on thread A,
inlineAlready, gate markers, origin=2, step63 second message), keeps
fault/faultdiag/faultbefore/after branches unchanged. Cross-mode traces
(inline<->before/diag/fault/after/controls) must be rejected."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step63/inlinefault_predicate63.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep('SECOND_MESSAGE = "second-exception-from-Message-getter-step61-diag"',
    'SECOND_MESSAGE = "second-exception-from-Message-getter-step61-diag"\nSECOND_MESSAGE_INLINE = "second-exception-from-Message-getter-step63-diag"')
rep('    early = (mode == "faultbefore")',
    '    early = (mode == "faultbefore")\n    inline = (mode == "faultinline")')
rep("""    if early:
        if count("RESUME_TRACE stage=4 ") != 1 or count("RESUME_TRACE stage=5 ") != 0:""",
"""    if early or inline:
        if count("RESUME_TRACE stage=4 ") != 1 or count("RESUME_TRACE stage=5 ") != 0:""")
old_block = """    if early:
        if fld(ackret, "ack_result") != FAULT_RESULT or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "1" or fld(ackret, "claim") != "1":
            reasons.append("HOST_ACK_RETURN does not prove ack delivered the deferred fault (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") == fld(a, "tid") or fld(cont, "osTid") == fld(b, "tid"):
            reasons.append("faultbefore continuation osTid must differ from probe_after/before (ack) thread A")
        if fld(a, "tid") != fld(b, "tid"):
            reasons.append("faultbefore probe_after tid is not thread A (ack-path resume)")
        loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
        if len(loop) != 0:
            reasons.append("loop progress lines present on faultbefore path (expected none: fault precedes ack, no pending loop dispatch)")
        dob = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
        if fld(dob, "deferredSignaled") != "True" or fld(dob, "outcome") != "1" \\
                or fld(dob, "acked") != "0" or fld(dob, "claim") != "0" \\
                or fld(dob, "resume_count") != "0" or fld(dob, "continuationResult") != DEFERRED \\
                or fld(dob, "faultExtracts") != "0" or fld(dob, "resultExtracts") != "0" \\
                or fld(dob, "bridgeFaultCode") != "0" or fld(dob, "bridgeIsFaulted") != "0":
            reasons.append("HOST_DEFERRED_OBSERVED_BEFORE_ACK does not prove deferred-before-ack with zero extraction/resume")
        gateb = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE_BEFORE_ACK")), "")
        if fld(gateb, "faultRet") != "1" or fld(gateb, "taskStatus") != "Faulted" \\
                or fld(gateb, "acked") != "0" or fld(gateb, "outcome") != "1" \\
                or fld(gateb, "claim") != "0" or fld(gateb, "resume_count") != "0" \\
                or fld(gateb, "faultExtracts") != "0" or fld(gateb, "bridgeFaultCode") != "0":
            reasons.append("HOST_FAULT_GATE_DONE_BEFORE_ACK does not prove same-task Faulted published before ack with no extraction")
        s4 = next((ln for ln in lines if ln.startswith("RESUME_TRACE stage=4 ")), "")
        if fld(s4, "outcome") != "1" or fld(s4, "acked") != "0" or fld(s4, "claim") != "0" or fld(s4, "resume_count") != "0":
            reasons.append("stage=4 deferred trace does not show outcome=1 acked=0 claim=0 resume_count=0")
        if idx(out, "DIAG_MESSAGE_GETTER_ATTEMPT ") < ack_i:
            reasons.append("Message getter attempt not strictly after HOST_YIELD_ACK on faultbefore path")"""
new_block = """    if early or inline:
        if fld(ackret, "ack_result") != FAULT_RESULT or fld(ackret, "acked") != "1" \\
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
            if fld(dob, "deferredSignaled") != "True" or fld(dob, "outcome") != "1" \\
                    or fld(dob, "acked") != "0" or fld(dob, "claim") != "0" \\
                    or fld(dob, "resume_count") != "0" or fld(dob, "continuationResult") != DEFERRED \\
                    or fld(dob, "faultExtracts") != "0" or fld(dob, "resultExtracts") != "0" \\
                    or fld(dob, "bridgeFaultCode") != "0" or fld(dob, "bridgeIsFaulted") != "0":
                reasons.append("HOST_DEFERRED_OBSERVED_BEFORE_ACK does not prove deferred-before-ack with zero extraction/resume")
            gateb = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE_BEFORE_ACK")), "")
            if fld(gateb, "faultRet") != "1" or fld(gateb, "taskStatus") != "Faulted" \\
                    or fld(gateb, "acked") != "0" or fld(gateb, "outcome") != "1" \\
                    or fld(gateb, "claim") != "0" or fld(gateb, "resume_count") != "0" \\
                    or fld(gateb, "faultExtracts") != "0" or fld(gateb, "bridgeFaultCode") != "0":
                reasons.append("HOST_FAULT_GATE_DONE_BEFORE_ACK does not prove same-task Faulted published before ack with no extraction")
        if inline:
            dob = next((ln for ln in lines if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE")), "")
            if fld(dob, "inlineAlready") != "True" or fld(dob, "inlineGateRet") != "1" \\
                    or fld(dob, "outcome") != "1" or fld(dob, "acked") != "0" or fld(dob, "claim") != "0" \\
                    or fld(dob, "resume_count") != "0" or fld(dob, "continuationResult") != DEFERRED \\
                    or fld(dob, "continuationOsTid") != fld(b, "tid") \\
                    or fld(dob, "faultExtracts") != "0" or fld(dob, "resultExtracts") != "0" \\
                    or fld(dob, "bridgeFaultCode") != "0" or fld(dob, "bridgeIsFaulted") != "0" \\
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
            reasons.append("Message getter attempt not strictly after HOST_YIELD_ACK on early path")"""
rep(old_block, new_block)
# faultinline mode branch inserted before after branch
inline_branch = """    elif mode == "faultinline":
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
        if fld(fe, "status") != "Faulted" or fld(fe, "innerType") != BAD_TYPE \\
                or fld(fe, "innerMessage") != "<message-getter-threw>" \\
                or fld(fe, "messageDiag") != "caught-threw" \\
                or fld(fe, "secondType") != SECOND_TYPE or fld(fe, "secondMessage") != SECOND_MESSAGE_INLINE \\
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
        if fld(rl, "faultType") != BAD_TYPE \\
                or fld(rl, "faultMessage") != "<message-getter-threw>" \\
                or fld(rl, "faultMessageDiag") != "caught-threw" \\
                or fld(rl, "faultSecondType") != SECOND_TYPE \\
                or fld(rl, "faultSecondMessage") != SECOND_MESSAGE_INLINE:
            reasons.append("RESULT fault diag fields do not bind the caught getter failure to the original exception (inline)")
        if fld(rl, "inlineFault") != "1" or fld(rl, "inlineAlready") != "1" \\
                or fld(rl, "inlineGateRet") != "1" or fld(rl, "earlyFault") != "0" \\
                or fld(rl, "deferredBeforeAck") != "0" \\
                or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != FAULT_RESULT \\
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
"""
rep('    elif mode == "after":', inline_branch + '    elif mode == "after":')
rep('        print("usage: earlyfault_predicate62.py <fault|faultdiag|faultbefore|after> <runner-log-file>", file=sys.stderr)',
    '        print("usage: inlinefault_predicate63.py <fault|faultdiag|faultbefore|faultinline|after> <runner-log-file>", file=sys.stderr)')
rep('Usage: earlyfault_predicate62.py <fault|faultdiag|faultbefore|after> <runner-log-file>',
    'Usage: inlinefault_predicate63.py <fault|faultdiag|faultbefore|faultinline|after> <runner-log-file>')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted predicate faultinline; size",os.path.getsize(P))
