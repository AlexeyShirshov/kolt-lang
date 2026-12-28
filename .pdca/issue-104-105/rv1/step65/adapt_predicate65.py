#!/usr/bin/env python3
"""Adapt step32 cancel predicate copy to step65 cancelmig predicate:
adds mode cancelmig = step32 ack-first cancel path PLUS the migration
binding the step32 predicate lacked for the cancellation path:
probe_after TID distinct from probe_before/A TID (distinct=1,
match_a=1), RESULT aTid==probe_before, cancelMig=1,
cancelExtractOsTid==probe_after TID, THREAD_A_ALIVE_AT_CONTINUATION_ENTER
binding A alive at continuation enter on B, stage=6 claim trace on B
for the same token, and continuation/gate/extract handle-taskId-token
binding. cancelmig shares the plain-cancel block (32031) with these
extra migration checks; the original cancel traces (no cancelMig
fields) are rejected under cancelmig, and a callback/resume on the
same thread A is rejected by TID distinctness. Other modes unchanged."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step65/cancelmig_predicate65.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep('"""Step 32 cancel predicate (evidence helper only).',
    '"""Step 65 cancel-migration predicate (evidence helper only).')
rep("Usage: cancel_predicate32.py <cancel|fault|after> <runner-log-file>",
    "Usage: cancelmig_predicate65.py <cancel|cancelmig|fault|after> <runner-log-file>")
rep("""cancel mode additionally requires: HOST_CANCEL_REQUESTING after the""",
"""cancelmig mode additionally requires (on top of the plain cancel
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
cancel mode additionally requires: HOST_CANCEL_REQUESTING after the""")
rep("""    reasons = []
    lines = out.splitlines()""",
"""    mig = (mode == "cancelmig")
    reasons = []
    lines = out.splitlines()""")
# mig distinctness in the common section, after cont osTid check
rep("""    if fld(cont, "osTid") != fld(a, "tid"):
        reasons.append("probe_after tid is not continuation osTid")""",
"""    if fld(cont, "osTid") != fld(a, "tid"):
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
            reasons.append("cancelmig CLR_CONTINUATION_ENTER token/antecedentStatus mismatch")""")
# cancelmig shares plain-cancel block; add mig-only bindings after gate check
rep("""    if mode == "cancel":""",
"""    if mode == "cancel" or mode == "cancelmig":""")
rep("""        req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING")), "")
        if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0":
            reasons.append("HOST_CANCEL_REQUESTING does not prove pre-request retention (WaitingForActivation, bridgeReleaseBefore=0)")""",
"""        req = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUESTING")), "")
        if fld(req, "taskStatusBefore") != "WaitingForActivation" or fld(req, "bridgeReleaseBefore") != "0":
            reasons.append("HOST_CANCEL_REQUESTING does not prove pre-request retention (WaitingForActivation, bridgeReleaseBefore=0)")
        if mode == "cancelmig":
            if fld(gate, "outcome") != "0" or fld(gate, "claim") != "0":
                reasons.append("cancelmig HOST_CANCEL_REQUEST_RETURNED does not prove outcome held (outcome=0 claim=0) at the cancellation gate after ack")
            if fld(gate, "handle") != fld(cont, "handle") or fld(req, "handle") != fld(cont, "handle"):
                reasons.append("cancelmig gate/request handle is not the continuation handle (different Task)")
            if fld(ce, "osTid") != fld(a, "tid"):
                reasons.append("cancelmig TASK_CANCEL_EXTRACT osTid is not probe_after tid B (cancellation not handled on B)")
            if fld(ce, "handle") != fld(cont, "handle") or fld(ce, "taskId") != fld(cont, "taskId"):
                reasons.append("cancelmig TASK_CANCEL_EXTRACT handle/taskId is not the continuation Task")""")
rep("""        print("usage: cancel_predicate32.py <cancel|fault|after> <runner-log-file>", file=sys.stderr)""",
"""        print("usage: cancelmig_predicate65.py <cancel|cancelmig|fault|after> <runner-log-file>", file=sys.stderr)""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted predicate cancelmig; size",os.path.getsize(P))
