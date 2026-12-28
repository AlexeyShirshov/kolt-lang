#!/usr/bin/env python3
"""Step 62 predicate delta on step61 diag predicate (asserted replacements):
adds mode faultbefore -- stage4 deferred (no stage5), origin=2,
HOST_FAULT_GATE_DONE_BEFORE_ACK / HOST_DEFERRED_OBSERVED_BEFORE_ACK with
acked=0 and zero extraction before ack, ack returns the fault sentinel,
probe_after on thread A (not the pool continuation), getter attempt
after ack on thread A, loop dispatches 0. Other modes unchanged."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step62/earlyfault_predicate62.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep('Usage: diag_predicate61.py <fault|faultdiag|after> <runner-log-file>',
    'Usage: earlyfault_predicate62.py <fault|faultdiag|faultbefore|after> <runner-log-file>')
rep('"""Step 61 diag predicate (evidence helper only).',
    '"""Step 62 diag/early-fault predicate (evidence helper only).')
# early flag at start of evaluate
rep("""def evaluate(mode, out):
    reasons = []""",
    """def evaluate(mode, out):
    early = (mode == "faultbefore")
    reasons = []""")
# stage/origin shared checks
rep("""    if count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
        reasons.append("deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
    if fld(rl, "origin") != "1":
        reasons.append(f"RESULT origin={fld(rl, 'origin')} expected=1")""",
    """    if early:
        if count("RESUME_TRACE stage=4 ") != 1 or count("RESUME_TRACE stage=5 ") != 0:
            reasons.append("deferred traces: expected exactly one stage=4 (completion deferred before ack) and no stage=5")
        if fld(rl, "origin") != "2":
            reasons.append(f"RESULT origin={fld(rl, 'origin')} expected=2 (ack-path claim)")
    else:
        if count("RESUME_TRACE stage=5 ") != 1 or count("RESUME_TRACE stage=4 ") != 0:
            reasons.append("deferred traces: expected exactly one stage=5 (ack deferred) and no stage=4")
        if fld(rl, "origin") != "1":
            reasons.append(f"RESULT origin={fld(rl, 'origin')} expected=1")""")
# ackret / continuation-tid / loop shared checks
rep("""    ackret = next((ln for ln in lines if ln.startswith("HOST_ACK_RETURN")), "")
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \\
            or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
    if fld(cont, "osTid") != fld(a, "tid"):
        reasons.append("probe_after tid is not continuation osTid")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")""",
    """    ackret = next((ln for ln in lines if ln.startswith("HOST_ACK_RETURN")), "")
    if early:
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
            reasons.append("Message getter attempt not strictly after HOST_YIELD_ACK on faultbefore path")
    else:
        if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \\
                or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
            reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome (ack_result/acked/outcome/claim)")
        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("probe_after tid is not continuation osTid")
        loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
        if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
            reasons.append("loop progress while pending not observed exactly 3x with claim=0")""")
# faultbefore branch before after branch
early_branch = '''    elif mode == "faultbefore":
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
        if fld(fe, "status") != "Faulted" or fld(fe, "innerType") != BAD_TYPE \\
                or fld(fe, "innerMessage") != "<message-getter-threw>" \\
                or fld(fe, "messageDiag") != "caught-threw" \\
                or fld(fe, "secondType") != SECOND_TYPE or fld(fe, "secondMessage") != SECOND_MESSAGE \\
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
        if fld(rl, "faultType") != BAD_TYPE \\
                or fld(rl, "faultMessage") != "<message-getter-threw>" \\
                or fld(rl, "faultMessageDiag") != "caught-threw" \\
                or fld(rl, "faultSecondType") != SECOND_TYPE \\
                or fld(rl, "faultSecondMessage") != SECOND_MESSAGE:
            reasons.append("RESULT fault diag fields do not bind the caught getter failure to the original exception")
        if fld(rl, "earlyFault") != "1" or fld(rl, "deferredBeforeAck") != "1" \\
                or fld(rl, "continuationResult") != DEFERRED or fld(rl, "ack_result") != FAULT_RESULT \\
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
    elif mode == "after":'''
rep('    elif mode == "after":', early_branch)
rep('        print("usage: diag_predicate61.py <fault|faultdiag|after> <runner-log-file>", file=sys.stderr)',
    '        print("usage: earlyfault_predicate62.py <fault|faultdiag|faultbefore|after> <runner-log-file>", file=sys.stderr)')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"predicate adapted sha256={sha(P)}")
