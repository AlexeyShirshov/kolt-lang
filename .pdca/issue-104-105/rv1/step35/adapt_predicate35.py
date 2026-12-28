#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step35/gc_predicate35.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
assert sha(P)=="9a738857a106a1f838f85a4255a79152f78a0b4222874a0124401ad8bf9d7f66", sha(P)
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:200]
    t=t.replace(old,new,cnt)
rep('"""Step 34 late-callback predicate (evidence helper only; step33 race/sequential modes retained unchanged).',
    '"""Step 35 predicate (evidence helper only; step33/34 race/sequential/late modes retained unchanged; step35 gc mode added).')
rep('Usage: late_predicate34.py <cancel|fault|after|race-success|race-cancel|late> <runner-log-file>',
    'Usage: gc_predicate35.py <cancel|fault|after|race-success|race-cancel|late|gc> <runner-log-file>')
rep('        print("usage: late_predicate34.py <cancel|fault|after|race-success|race-cancel|late> <runner-log-file>", file=sys.stderr)',
    '        print("usage: gc_predicate35.py <cancel|fault|after|race-success|race-cancel|late|gc> <runner-log-file>", file=sys.stderr)')

gc_fn = '''
def evaluate_gc(lines, rl, out, cont, success_outcome_checks, reasons):
    """Step 35 forced-GC interval. Called after the common pending-mode
    checks and success_outcome_checks have run; appends gc-specific
    reasons. Actual completion is credited only from the observed
    CollectionCount increase inside the interval, never from the mere
    presence of a GC.Collect call in the source."""
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    gb = exactly("HOST_GC_BEGIN", 1)
    tok = fld(gb, "token")
    if tok in (None, "0x0"):
        reasons.append("HOST_GC_BEGIN token missing")
        tok = fld(next((ln for ln in lines if ln.startswith("CONTINUATION_REGISTERED")), ""), "token")
    if fld(gb, "taskStatusBefore") != "WaitingForActivation" or fld(gb, "acked") != "1" \\
            or fld(gb, "outcome") != "0" or fld(gb, "claim") != "0" or fld(gb, "resumeCount") != "0" \\
            or fld(gb, "bridgeReleaseBefore") != "0" or fld(gb, "bridgeResultBefore") != "0" \\
            or fld(gb, "continuationEnter") != "0" or fld(gb, "liveRoots") != "1" \\
            or fld(gb, "rootAllocated") != "True" or fld(gb, "sameTaskObject") != "True" \\
            or fld(gb, "invocationId") != "1" or fld(gb, "handle") != "1" or fld(gb, "taskId") != "1":
        reasons.append("HOST_GC_BEGIN does not prove pre-GC pending/yielded state bound to same token/handle/Task object")
    task_obj_id = fld(gb, "taskObjectId")
    if task_obj_id in (None, "-1"):
        reasons.append("HOST_GC_BEGIN taskObjectId missing")
    child = fld(gb, "child")
    if child in (None, "0x0"):
        reasons.append("HOST_GC_BEGIN child missing")
    garb = exactly("HOST_GC_GARBAGE_ALLOCATED", 1)
    try:
        if int(fld(garb, "garbageBytes")) <= 0:
            reasons.append("HOST_GC_GARBAGE_ALLOCATED garbageBytes not > 0")
    except (TypeError, ValueError):
        reasons.append("HOST_GC_GARBAGE_ALLOCATED garbageBytes missing/unparseable")
    if fld(garb, "taskStatus") != "WaitingForActivation" or fld(garb, "continuationEnter") != "0":
        reasons.append("garbage allocation did not occur while still pending before any continuation")
    forcing = exactly("HOST_GC_FORCING", 1)
    if fld(forcing, "generation") != "2" or fld(forcing, "mode") != "Forced" \\
            or fld(forcing, "blocking") != "True" or fld(forcing, "compacting") != "True" \\
            or fld(forcing, "taskStatusBeforeCollect") != "WaitingForActivation":
        reasons.append("HOST_GC_FORCING does not bind a forced blocking compacting gen2 collect while pending")
    ret = exactly("HOST_GC_COLLECT_RETURNED", 1)
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    gb2, ga2 = iv(ret, "gen2BeforeCollect"), iv(ret, "gen2After")
    gd2 = iv(ret, "gen2Delta")
    if gb2 is None or ga2 is None or gd2 is None or not (gd2 >= 1 and ga2 - gb2 == gd2):
        reasons.append(f"HOST_GC_COLLECT_RETURNED gen2 delta unparseable/not>=1/inconsistent before={gb2} after={ga2} delta={gd2} (no completed gen2 collection observed inside the interval)")
    if fld(forcing, "gen2BeforeCollect") != fld(ret, "gen2BeforeCollect"):
        reasons.append("gen2BeforeCollect differs between HOST_GC_FORCING and HOST_GC_COLLECT_RETURNED")
    if fld(ret, "token") != tok or fld(ret, "child") != child or fld(ret, "taskStatusAfterGc") != "WaitingForActivation" \\
            or fld(ret, "sameTaskObject") != "True" or fld(ret, "taskObjectId") != task_obj_id \\
            or fld(ret, "liveRoots") != "1" or fld(ret, "rootAllocated") != "True" or fld(ret, "releaseCount") != "0" \\
            or fld(ret, "childDone") != "0" or fld(ret, "parentDone") != "0" or fld(ret, "tokenChildSame") != "True" \\
            or fld(ret, "tokenDone") != "0" or fld(ret, "outcome") != "0" or fld(ret, "acked") != "1" \\
            or fld(ret, "claim") != "0" or fld(ret, "resumeCount") != "0" or fld(ret, "continuationEnter") != "0" \\
            or fld(ret, "bridgeRelease") != "0" or fld(ret, "bridgeResult") != "0" or fld(ret, "gcCompleted") != "1":
        reasons.append("HOST_GC_COLLECT_RETURNED does not prove same Task still pending after the completed collection with rooted handle and suspended frame valid and gate/result/cleanup not yet run")
    conf = exactly("HOST_GC_COMPLETE_CONFIRMED", 1)
    if fld(conf, "gcCompleted") != "1" or fld(conf, "gen2Delta") != fld(ret, "gen2Delta") \\
            or fld(conf, "taskStatus") != "WaitingForActivation" or fld(conf, "sameTaskObject") != "True" \\
            or fld(conf, "liveRoots") != "1" or fld(conf, "continuationEnter") != "0":
        reasons.append("HOST_GC_COMPLETE_CONFIRMED does not confirm the completed collection inside the interval")
    cg = exactly("HOST_GC_COMPLETING_GATE", 1)
    if fld(cg, "taskStatusBefore") != "WaitingForActivation" or fld(cg, "gcCompleted") != "1" \\
            or fld(cg, "continuationEnter") != "0" or fld(cg, "token") != tok:
        reasons.append("HOST_GC_COMPLETING_GATE does not prove completion begins only after the completed collection")
    gd = exactly("HOST_GC_GATE_COMPLETED", 1)
    if fld(gd, "completeRet") != "1" or fld(gd, "sameTaskObject") != "True" or fld(gd, "gcCompleted") != "1":
        reasons.append("HOST_GC_GATE_COMPLETED does not prove the same Task completed after the collection")
    ident = exactly("CLR_CONTINUATION_IDENTITY", 1)
    if fld(ident, "token") != tok or fld(ident, "antecedentTaskObjectId") != task_obj_id \\
            or fld(ident, "sameAsGcSnapshot") != "True" or fld(ident, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_IDENTITY does not bind antecedent Task object to the pre-GC snapshot")
    if fld(cont, "token") != tok or fld(cont, "antecedentStatus") != "RanToCompletion":
        reasons.append("CLR_CONTINUATION_ENTER is not bound to the same token with RanToCompletion antecedent")
    if count("HOST_LATE_") != 0 or count("RACE_ATTEMPT_ENTER") != 0 or count("HOST_RACE_") != 0:
        reasons.append("gc trace contains late/race markers (mode confusion)")
    if count("HOST_GC_BEGIN") != 1 or count("HOST_GC_FORCING") != 1 or count("HOST_GC_COLLECT_RETURNED") != 1 \\
            or count("HOST_GC_COMPLETE_CONFIRMED") != 1:
        reasons.append("gc interval markers are not each exactly once")
    # cleanup exactly once, observed before exit (generic success cleanup)
    rel_probe = exactly("HOST_RELEASE_PROBE", 1)
    if fld(rel_probe, "second_ret") != "0" or fld(rel_probe, "liveRoots") != "0" \\
            or fld(rel_probe, "releaseCount") != "1" or fld(rel_probe, "state_after_release") != "Missing":
        reasons.append("HOST_RELEASE_PROBE does not prove exactly-one handle release with no live roots before exit")
    if fld(rl, "gcCompleted") != "1" or fld(rl, "gcGen2Delta") != fld(ret, "gen2Delta") \\
            or fld(rl, "gcGen2BeforeCollect") != fld(ret, "gen2BeforeCollect") \\
            or fld(rl, "gcGen2AfterCollect") != fld(ret, "gen2After"):
        reasons.append("RESULT gc fields do not bind to the observed completed collection")
    if fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0" \\
            or fld(rl, "retiredResume") != RETIRED or fld(rl, "retiredAck") != RETIRED \\
            or fld(rl, "releaseCount") != "1" or fld(rl, "allocRoots") != "1":
        reasons.append("RESULT cleanup/retired fields inconsistent for gc mode")
    order = ["SUPERVISOR_START mode=gc", "THREAD_A_ENTER", "HOST_CALLING_GENERATED",
             "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_GC_BEGIN", "HOST_GC_GARBAGE_ALLOCATED", "HOST_GC_FORCING",
             "HOST_GC_COLLECT_RETURNED", "HOST_GC_COMPLETE_CONFIRMED",
             "HOST_GC_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
             "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
             "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"gc order violated indices={idxs} markers={order}")
    # the completed collection strictly precedes gate, continuation and result
    if not (idx(out, "HOST_GC_COLLECT_RETURNED") < idx(out, "HOST_GC_COMPLETING_GATE")
            < idx(out, "CLR_CONTINUATION_ENTER") < idx(out, "TASK_RESULT_EXTRACT ")):
        reasons.append("gc-collect/gate/continuation/result causal order violated")

'''
rep("\n\ndef evaluate(mode, out):", gc_fn + "\ndef evaluate(mode, out):")

# dispatch: gc branch before unknown-mode else; also reject gc markers in after mode
rep("""    elif mode == "after":
        success_outcome_checks()""",
"""    elif mode == "gc":
        success_outcome_checks()
        evaluate_gc(lines, rl, out, cont, success_outcome_checks, reasons)
    elif mode == "after":
        success_outcome_checks()
        if "HOST_GC_" in out:
            reasons.append("after trace contains HOST_GC_ markers (mode confusion; gc credit requires mode=gc)")""")

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"adapted predicate sha256={sha(P)}")
