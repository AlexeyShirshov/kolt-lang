#!/usr/bin/env python3
"""Adapt fault_predicate31 copy to diag_predicate61: modes
fault|faultdiag|after; faultdiag requires the protected Message-read
failure evidence (DIAG_MESSAGE_GETTER_ATTEMPT exactly once on the
async callback path, caught-threw fallback, second exception identity,
code 31061 bound to the original BadMessageException type)."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step61/diag_predicate61.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="98ff5de9f3130a4ccff52b90e0574abb9fdc4484483967d826c5fa96595659ee", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:240]
    t=t.replace(old,new,1)
rep('''"""Step 31 fault predicate (evidence helper only).

Usage: fault_predicate31.py <fault|after> <runner-log-file>
Parses the --- stdout --- section and applies step-31 invariants for''',
    '''"""Step 61 diag predicate (evidence helper only).

Usage: diag_predicate61.py <fault|faultdiag|after> <runner-log-file>
Parses the --- stdout --- section and applies step-31/61 invariants for''')
rep('FAULT_CODE = "31031"',
    'FAULT_CODE = "31031"\nDIAG_CODE = "31061"\nBAD_TYPE = "InteropProbe.BadMessageException"\nSECOND_TYPE = "System.InvalidOperationException"\nSECOND_MESSAGE = "second-exception-from-Message-getter-step61-diag"')
# fault mode must have no getter attempt
rep("""    if mode == "fault":
        if count("TASK_FAULT_EXTRACT ") != 1:""",
    """    if mode == "fault":
        if count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 0:
            reasons.append("Message getter attempt occurred on the plain fault path")
        if count("TASK_FAULT_EXTRACT ") != 1:""")
diag_branch = '''    elif mode == "faultdiag":
        if count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1:
            reasons.append(f"DIAG_MESSAGE_GETTER_ATTEMPT count={count('DIAG_MESSAGE_GETTER_ATTEMPT ')} expected=1 (getter actually read on the async path, not presumed)")
        ga = next((ln for ln in lines if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
        if fld(ga, "secondThrowType") != SECOND_TYPE or fld(ga, "secondThrowMessage") != SECOND_MESSAGE:
            reasons.append("DIAG_MESSAGE_GETTER_ATTEMPT does not identify the second exception")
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
            reasons.append("result extraction occurred on the faultdiag path (Task.Result must not be accessed)")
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
    elif mode == "after":'''
rep('    elif mode == "after":', diag_branch)
rep('        print("usage: fault_predicate31.py <fault|after> <runner-log-file>", file=sys.stderr)',
    '        print("usage: diag_predicate61.py <fault|faultdiag|after> <runner-log-file>", file=sys.stderr)')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"predicate adapted sha256={sha(P)}")
