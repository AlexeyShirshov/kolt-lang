#!/usr/bin/env python3
"""Adapt step63 inlinefault predicate copy to step64 faultmig predicate:
adds mode faultmig = plain ack-first fault path PLUS the migration
binding the step63 predicate lacked for the fault path: probe_after
TID distinct from probe_before/A TID (distinct=1, match_a=1), RESULT
aTid==probe_before, faultMig=1 with earlyFault=inlineFault=0,
faultExtractOsTid==probe_after TID, THREAD_A_ALIVE_AT_CONTINUATION_ENTER
binding A alive at continuation enter on B, stage=6 claim trace on B
for the same token, and continuation/gate/extract handle-taskId-token
binding. faultmig shares the plain-fault block (31031) with these
extra migration checks; faultbefore/faultinline same-thread fault
traces are rejected under faultmig by mode, origin/stage and TID
distinctness. Other modes unchanged."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step64/faultmig_predicate64.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('"""Step 62 diag/early-fault predicate (evidence helper only).',
    '"""Step 64 fault-migration predicate (evidence helper only).')
rep("Usage: inlinefault_predicate63.py <fault|faultdiag|faultbefore|faultinline|after> <runner-log-file>",
    "Usage: faultmig_predicate64.py <fault|faultdiag|faultbefore|faultinline|faultmig|after> <runner-log-file>")
rep("""fault mode additionally requires: HOST_FAULTING_GATE after the ack,""",
"""faultmig mode additionally requires (on top of the plain fault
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
fault mode additionally requires: HOST_FAULTING_GATE after the ack,""")
rep("""    inline = (mode == "faultinline")""",
"""    inline = (mode == "faultinline")
    mig = (mode == "faultmig")""")
# mig distinctness inside the else (ack-first) branch, after cont osTid check
rep("""        if fld(cont, "osTid") != fld(a, "tid"):
            reasons.append("probe_after tid is not continuation osTid")""",
"""        if fld(cont, "osTid") != fld(a, "tid"):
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
                reasons.append("faultmig CLR_CONTINUATION_ENTER token/antecedentStatus mismatch")""")
# faultmig shares plain-fault block; add mig-only bindings after gate check
rep("""    if mode == "fault":""",
"""    if mode == "fault" or mode == "faultmig":""")
rep("""        gate = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE")), "")
        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") != "Faulted" or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack")""",
"""        gate = next((ln for ln in lines if ln.startswith("HOST_FAULT_GATE_DONE")), "")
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
                reasons.append("faultmig CLR continuation did not observe antecedent Faulted")""")
rep("""        print("usage: inlinefault_predicate63.py <fault|faultdiag|faultbefore|faultinline|after> <runner-log-file>", file=sys.stderr)""",
"""        print("usage: faultmig_predicate64.py <fault|faultdiag|faultbefore|faultinline|faultmig|after> <runner-log-file>", file=sys.stderr)""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted predicate faultmig; size",os.path.getsize(P))
