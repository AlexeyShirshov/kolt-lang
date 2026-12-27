#!/usr/bin/env python3
"""Derive late_predicate34.py from accepted step33 race predicate:
old modes unchanged; adds strict mode=late evaluation requiring the
actual CLR continuation delivery after teardown (stage10 retired
refusal bound to the same handle/taskId/token/Task object), teardown
before completion indices, and zero claim/resume/extract/release."""
import hashlib
SRC="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step33/race_predicate33.py"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step34/late_predicate34.py"
t=open(SRC,encoding="utf-8").read()
def must(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n==cnt,(n,cnt,old[:220])
    t=t.replace(old,new,cnt)

must('"""Step 33 race predicate (evidence helper only).',
     '"""Step 34 late-callback predicate (evidence helper only; step33 race/sequential modes retained unchanged).')
must("Usage: race_predicate33.py <cancel|fault|after|race-success|race-cancel> <runner-log-file>",
     "Usage: late_predicate34.py <cancel|fault|after|race-success|race-cancel|late> <runner-log-file>")

LATE_EVAL = '''
def evaluate_late(lines, rl, out):
    reasons = []
    def count(marker):
        return out.count(marker)
    def one(tag):
        lst = [ln for ln in lines if ln.startswith(tag)]
        return lst[0] if lst else ""
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    if "CHECK_FAIL" in out:
        reasons.append("trace contains CHECK_FAIL")
    if "Unhandled exception" in out:
        reasons.append("trace contains Unhandled exception")
    # genuine yield: one pending query, one registration, probe_before only
    q = exactly("TASK_QUERY_COMPLETED", 1)
    if fld(q, "handle") != "1" or fld(q, "taskId") != "1" or fld(q, "completed") != "False":
        reasons.append("single is_completed query does not bind handle=1/taskId=1/completed=False")
    reg = exactly("CONTINUATION_REGISTERED", 1)
    if fld(reg, "handle") != "1" or fld(reg, "taskId") != "1" or fld(reg, "antecedentCompleted") != "False" \
            or fld(reg, "continuationEnterSoFar") != "0" or fld(reg, "registrations") != "1":
        reasons.append("CONTINUATION_REGISTERED does not bind the pending same task/token")
    tok = fld(reg, "token")
    if tok in (None, "0x0"):
        reasons.append("registered token missing")
    before = exactly("CORO_PROBE_BEFORE ", 1)
    if count("CORO_PROBE_AFTER ") != 0:
        reasons.append("CORO_PROBE_AFTER present (resume segment entered despite teardown)")
    if fld(before, "token") != tok or fld(before, "seq") != "1" or fld(before, "childframe") in (None, "0x0"):
        reasons.append("probe_before token/childframe/seq mismatch")
    child = fld(before, "childframe")
    ackret = exactly("HOST_ACK_RETURN", 1)
    if fld(ackret, "ack_result") != DEFERRED or fld(ackret, "acked") != "1" \
            or fld(ackret, "outcome") != "0" or fld(ackret, "claim") != "0":
        reasons.append("HOST_ACK_RETURN does not prove ack-before-outcome")
    loop = [ln for ln in lines if ln.startswith("LOOP_PROGRESS")]
    if len(loop) != 3 or not all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop):
        reasons.append("loop progress while pending not observed exactly 3x with claim=0")
    # teardown while still pending (all before completion request)
    tb = exactly("HOST_LATE_TEARDOWN_BEGIN", 1)
    if fld(tb, "token") != tok or fld(tb, "child") != child or fld(tb, "taskStatusBefore") != "WaitingForActivation" \
            or fld(tb, "acked") != "1" or fld(tb, "outcome") != "0" or fld(tb, "claim") != "0" \
            or fld(tb, "resumeCount") != "0" or fld(tb, "bridgeReleaseBefore") != "0" \
            or fld(tb, "bridgeResultBefore") != "0" or fld(tb, "continuationEnter") != "0" \
            or fld(tb, "invocationId") != "1" or fld(tb, "handle") != "1" or fld(tb, "taskId") != "1":
        reasons.append("HOST_LATE_TEARDOWN_BEGIN does not prove pre-teardown pending/yielded state bound to same token/child")
    task_obj_id = fld(tb, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("teardown_begin taskObjectId missing")
    dc = exactly("HOST_LATE_DESTROY_CHILD", 1)
    dp = exactly("HOST_LATE_DESTROY_PARENT", 1)
    parent = fld(dp, "parent")
    if fld(dc, "token") != tok or fld(dc, "child") != child or fld(dc, "destroyCountAfter") != "1" \
            or fld(dc, "taskStatus") != "WaitingForActivation" or fld(dc, "continuationEnter") != "0":
        reasons.append("HOST_LATE_DESTROY_CHILD does not prove exactly-once child destroy while pending")
    if fld(dp, "token") != tok or fld(dp, "child") != child or fld(dp, "destroyCountAfter") != "2" \
            or fld(dp, "taskStatus") != "WaitingForActivation" or fld(dp, "continuationEnter") != "0" \
            or parent in (None, "0x0", child):
        reasons.append("HOST_LATE_DESTROY_PARENT does not prove exactly-once parent destroy while pending")
    if count("HOST_DESTROY_CHILD") != 0 or count("HOST_DESTROY_PARENT") != 0:
        reasons.append("old-mode destroy markers present in late trace (repeat/ambiguous destroy)")
    trel = exactly("HOST_LATE_TOKEN_RELEASE", 1)
    hrel = exactly("HOST_LATE_HANDLE_RELEASE", 1)
    if fld(trel, "token") != tok or fld(trel, "first") != "1" or fld(trel, "bridgeTokenRelease") != "1" \
            or fld(trel, "bridgeTokenCreate") != "1" or fld(trel, "continuationEnter") != "0":
        reasons.append("HOST_LATE_TOKEN_RELEASE does not prove exactly-once token release in teardown")
    if fld(hrel, "first") != "1" or fld(hrel, "liveRoots") != "0" or fld(hrel, "releaseCount") != "1" \
            or fld(hrel, "retiredClaimAtTeardown") != "0" or fld(hrel, "taskStatusViaFixture") != "WaitingForActivation" \
            or fld(hrel, "sameTaskObject") != "True":
        reasons.append("HOST_LATE_HANDLE_RELEASE does not prove exactly-once handle release while fixture task still pending")
    tc = exactly("HOST_LATE_TEARDOWN_COMPLETE", 1)
    if fld(tc, "token") != tok or fld(tc, "retiredClaim") != "0" or fld(tc, "bridgeTokenCreate") != "1" \
            or fld(tc, "bridgeTokenRelease") != "1" or fld(tc, "bridgeRelease") != "0" or fld(tc, "bridgeResult") != "0" \
            or fld(tc, "bridgeRegister") != "1" or fld(tc, "continuationEnter") != "0" \
            or fld(tc, "taskStatus") != "WaitingForActivation" or fld(tc, "destroys") != "2" \
            or fld(tc, "taskObjectId") != task_obj_id:
        reasons.append("HOST_LATE_TEARDOWN_COMPLETE does not prove teardown finished before completion with retired claim 0")
    cg = exactly("HOST_LATE_COMPLETING_GATE", 1)
    if fld(cg, "taskStatusBefore") != "WaitingForActivation" or fld(cg, "retiredClaim") != "0" \
            or fld(cg, "continuationEnter") != "0" or fld(cg, "token") != tok:
        reasons.append("HOST_LATE_COMPLETING_GATE does not prove completion begins only after teardown")
    gd = exactly("HOST_LATE_GATE_COMPLETED", 1)
    if fld(gd, "completeRet") != "1" or fld(gd, "taskStatus") != "RanToCompletion" \
            or fld(gd, "sameTaskObject") != "True" or fld(gd, "retiredClaim") != "0":
        reasons.append("HOST_LATE_GATE_COMPLETED does not prove same Task terminal RanToCompletion after teardown")
    # actual late continuation delivery (not manual probe, not absence)
    cont = exactly("CLR_CONTINUATION_ENTER", 1)
    if fld(cont, "handle") != "1" or fld(cont, "taskId") != "1" or fld(cont, "token") != tok \
            or fld(cont, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_ENTER is not bound to the same handle/taskId/token with RanToCompletion antecedent")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id \
            or fld(ident, "sameAsLateSnapshot") != "True" or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object identity to the teardown snapshot")
    a_enter = one("THREAD_A_ENTER")
    if fld(cont, "osTid") in (None, fld(a_enter, "osTid")):
        reasons.append("late continuation osTid equals loop owner A (not a distinct CLR delivery thread)")
    alive = one("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")
    if fld(alive, "aThreadAlive") != "True":
        reasons.append("loop owner A not alive at late continuation enter")
    s10 = exactly("RESUME_TRACE stage=10 ", 1)
    if fld(s10, "token") != tok or fld(s10, "retired") != "1" or fld(s10, "entry") != "resume_token":
        reasons.append("stage10 retired trace is not the resume_token entry for the same token")
    if count("RESUME_TRACE stage=1 ") != 0 or count("RESUME_TRACE stage=2") != 0 \
            or count("RESUME_TRACE stage=3") != 0 or count("RESUME_TRACE stage=6") != 0 \
            or count("RESUME_TRACE stage=9") != 0:
        reasons.append("live claim/resume traces present in late trace (resume was granted)")
    if count("RESUME_TRACE stage=5") != 1 or count("RESUME_TRACE stage=4") != 0 or count("RESUME_TRACE stage=11") != 1:
        reasons.append("deferred/ack traces inconsistent (expected stage11=1 stage5=1 stage4=0)")
    aft = exactly("CLR_CONTINUATION_AFTER_TRAMPOLINE", 1)
    if fld(aft, "trampoline_result") != RETIRED or fld(aft, "token") != tok:
        reasons.append("continuation trampoline result is not the retired refusal for the same token")
    if count("CLR_CONTINUATION_RETIRED") != 1:
        reasons.append("CLR_CONTINUATION_RETIRED count != 1 (actual delivery not classified retired)")
    if count("HOST_TRAMPOLINE_REPROBE") != 0 or count("HOST_RETIRED_PROBE") != 0:
        reasons.append("manual trampoline/retired probes present in late trace (credit must come from actual continuation)")
    if count("TASK_RESULT_EXTRACT") != 0 or count("TASK_FAULT_EXTRACT") != 0 or count("TASK_CANCEL_EXTRACT") != 0:
        reasons.append("outcome extraction occurred after teardown (second terminal outcome)")
    if count("BRIDGE_ENTER op=release") != 0 or count("BRIDGE_ENTER op=result_i32") != 0 \
            or count("BRIDGE_ENTER op=is_faulted") != 0 or count("BRIDGE_ENTER op=fault_code") != 0 \
            or count("BRIDGE_ENTER op=is_canceled") != 0 or count("BRIDGE_ENTER op=cancel_code") != 0:
        reasons.append("generated resume segment bridge calls occurred after teardown")
    if count("RACE_ATTEMPT_ENTER") != 0:
        reasons.append("race events present in late trace (mode confusion)")
    wait = exactly("HOST_LATE_OUTCOME_WAIT", 1)
    if fld(wait, "signaled") != "True" or fld(wait, "continuationEnter") != "1" \
            or fld(wait, "continuationAfter") != "1" or fld(wait, "trampolineResult") != RETIRED:
        reasons.append("HOST_LATE_OUTCOME_WAIT does not prove the actual continuation completed the trampoline call")
    obs = exactly("HOST_LATE_OBSERVED", 1)
    if fld(obs, "token") != tok or fld(obs, "taskObjectId") != task_obj_id \
            or fld(obs, "retiredClaimAtTeardown") != "0" or fld(obs, "retiredClaimAfterLate") != "0" \
            or fld(obs, "sameTaskObject") != "True" or fld(obs, "fixtureStatus") != "RanToCompletion" \
            or fld(obs, "destroys") != "2" or fld(obs, "tokenReleaseSecond") != "0" \
            or fld(obs, "handleReleaseSecond") != "0" or fld(obs, "bridgeTokenRelease") != "1" \
            or fld(obs, "releaseCount") != "1" or fld(obs, "liveRoots") != "0" \
            or fld(obs, "trampolineResult") != RETIRED:
        reasons.append("HOST_LATE_OBSERVED does not prove unchanged retired claim and exactly-once teardown after the late callback")
    # bridge token release prints: exactly ret=1 (teardown) then ret=0 (second attempt after callback)
    trel_lines = [ln for ln in lines if ln.startswith("TOKEN_RELEASE ")]
    if len(trel_lines) != 2 or fld(trel_lines[0], "ret") != "1" or fld(trel_lines[1], "ret") != "0" \
            or fld(trel_lines[0], "token") != tok or fld(trel_lines[1], "token") != tok:
        reasons.append(f"TOKEN_RELEASE lines={trel_lines} expected exactly ret=1 then ret=0 for same token")
    # strict causal order (gate_completed excluded: pool continuation may print first)
    order = ["SUPERVISOR_START mode=late", "THREAD_A_ENTER", "HOST_CALLING_GENERATED",
             "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_LATE_TEARDOWN_BEGIN", "HOST_LATE_DESTROY_CHILD", "HOST_LATE_DESTROY_PARENT",
             "HOST_LATE_TOKEN_RELEASE", "HOST_LATE_HANDLE_RELEASE", "HOST_LATE_TEARDOWN_COMPLETE",
             "HOST_LATE_COMPLETING_GATE", "CLR_CONTINUATION_ENTER", "CLR_CONTINUATION_IDENTITY",
             "RESUME_TRACE stage=10 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
             "HOST_LATE_OUTCOME_WAIT", "HOST_LATE_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"late order violated indices={idxs} markers={order}")
    # RESULT binding
    if fld(rl, "result") != "none_retired" or fld(rl, "trampolineResult") != RETIRED \
            or fld(rl, "claim") != "0" or fld(rl, "resume_count") != "0" or fld(rl, "origin") != "0" \
            or fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0" or fld(rl, "handleRelease") != "1/0" \
            or fld(rl, "retiredClaim") != "0" or fld(rl, "continuationEnter") != "1" \
            or fld(rl, "continuationAfter") != "1" or fld(rl, "invocations") != "1" \
            or fld(rl, "bridgeRead") != "1" or fld(rl, "bridgeIsCompleted") != "1" \
            or fld(rl, "bridgeResult") != "0" or fld(rl, "bridgeRelease") != "0" \
            or fld(rl, "bridgeRegister") != "1" or fld(rl, "bridgeIsFaulted") != "0" \
            or fld(rl, "bridgeFaultCode") != "0" or fld(rl, "bridgeIsCanceled") != "0" \
            or fld(rl, "bridgeCancelCode") != "0" or fld(rl, "bridgeTokenCreate") != "1" \
            or fld(rl, "bridgeTokenRelease") != "1" or fld(rl, "allocRoots") != "1" \
            or fld(rl, "releaseCount") != "1" or fld(rl, "loopDispatched") != "3" \
            or fld(rl, "taskObjectId") != task_obj_id or fld(rl, "antecedentStatus") != "RanToCompletion" \
            or fld(rl, "sameTaskObject") != "True" or fld(rl, "aAliveAtContinuationEnter") != "1":
        reasons.append("RESULT late fields inconsistent (claim/resume/destroys/releases/bridges/identity)")
    if fld(rl, "seed") is None:
        reasons.append("RESULT seed missing")
    return reasons

'''

must("\ndef evaluate(mode, out):", LATE_EVAL + "\ndef evaluate(mode, out):")
must('''    if fld(rl, "mode") != mode:
        reasons.append(f"RESULT mode={fld(rl, 'mode')} expected={mode}")''',
'''    if fld(rl, "mode") != mode:
        reasons.append(f"RESULT mode={fld(rl, 'mode')} expected={mode}")
    if mode == "late":
        return evaluate_late(lines, rl, out)''')
must('print("usage: race_predicate33.py <cancel|fault|after|race-success|race-cancel> <runner-log-file>", file=sys.stderr)',
     'print("usage: late_predicate34.py <cancel|fault|after|race-success|race-cancel|late> <runner-log-file>", file=sys.stderr)')

# Instrumentation-order fix (step34, preserved dev failure runner2):
# gate-done prints on loop-owner A race the pool continuation ENTER print
# in stdout; causal order is request-print (before the terminal call) <
# ENTER. Done/returned/completed markers remain field-checked, not ordered.
must('"HOST_CANCEL_REQUESTING ", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",',
     '"HOST_CANCEL_REQUESTING ", "CLR_CONTINUATION_ENTER",')
must('"HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",',
     '"HOST_FAULTING_GATE ", "CLR_CONTINUATION_ENTER",')
must('order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ", "HOST_GATE_COMPLETED ",',
     'order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ",')

open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
