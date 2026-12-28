#!/usr/bin/env python3
"""Adapt step36 own_predicate -> step59: add gc-own-resume mode whose
acceptance requires the step36 own-resume evidence PLUS a completed
forced gen2 collection observed strictly inside the callback/teardown
overlap interval (after OWN_RESUME_INSIDE_ENTER and the teardown
close/wait, before OWN_RESUME_INSIDE_RELEASED and the result), with
ownership/frame/root retention at both overlap snapshots."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/own_predicate59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="161580379a9b44883d91cfe9f50c6948b86fc16af95b916abedc31050f4e3986", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep('"""Step 36 predicate', '"""Step 59 predicate')
assert t.count("own_predicate36.py <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown>")==2
t=t.replace("own_predicate36.py <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown>",
    "own_predicate59.py <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|gc-own-resume>")
rep('''    if fld(td_enter, "token") != tok or fld(td_enter, "mode") != "own-resume" or td_tid in (None, a_tid, cont_tid):''',
    '''    if fld(td_enter, "token") != tok or fld(td_enter, "mode") not in ("own-resume", "gc-own-resume") or td_tid in (None, a_tid, cont_tid):''')
rep('''    if mode != "own-resume" and ("HOST_OWN_" in out or "OWN_TEARDOWN_ATTEMPT" in out''',
    '''    if mode != "own-resume" and mode != "gc-own-resume" and ("HOST_OWN_" in out or "OWN_TEARDOWN_ATTEMPT" in out''')
rep('''reasons.append("step36 own-attempt host markers present in a non-own-resume trace (mode confusion)")''',
    '''reasons.append("own-attempt host markers present in a non-own-resume trace (mode confusion)")''')
gcfn = '''
def evaluate_gc_overlap(lines, rl, out, cont, reasons):
    """Step 59: forced GC strictly inside the callback/teardown overlap.
    Credited only from the observed gen2 CollectionCount rise between
    the two overlap snapshots (both with the callback inside the frame
    under RESUME_HELD and teardown waiting, neither attempt returned),
    never from a GC.Collect call in the source alone."""
    def count(marker):
        return out.count(marker)
    def exactly(tag, n):
        lst = [ln for ln in lines if ln.startswith(tag)]
        if len(lst) != n:
            reasons.append(f"{tag} count={len(lst)} expected={n}")
        return lst[0] if lst else ""
    def iv(line, key):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            return None
    ob = next((ln for ln in lines if ln.startswith("HOST_OWN_BEGIN")), "")
    tok = fld(ob, "token") or fld(cont, "token")
    child = fld(ob, "child")
    parent = fld(ob, "parent")
    task_obj_id = fld(ob, "taskObjectId")
    if tok in (None, "0x0") or child in (None, "0x0") or parent in (None, "0x0", child):
        reasons.append("HOST_OWN_BEGIN token/child/parent missing for gc-overlap binding")
    obs = exactly("HOST_GCOVERLAP_OBSERVED", 1)
    if fld(obs, "token") != tok or fld(obs, "child") != child or fld(obs, "parent") != parent \
            or fld(obs, "taskObjectId") != task_obj_id \
            or fld(obs, "callbackInsideSignaled") != "True" or fld(obs, "teardownWaitingSignaled") != "True" \
            or fld(obs, "teardownReturned") != "0" or fld(obs, "teardownAlive") != "True" \
            or fld(obs, "ownershipState") != "1" or fld(obs, "taskStatus") != "RanToCompletion" \
            or fld(obs, "sameTaskObject") != "True" \
            or fld(obs, "continuationEnter") != "1" or fld(obs, "continuationAfter") != "0" \
            or fld(obs, "liveRoots") != "1" or fld(obs, "rootAllocated") != "True" or fld(obs, "releaseCount") != "0" \
            or fld(obs, "claim") != "1" or fld(obs, "resumeCount") != "1" or fld(obs, "tokenDone") != "0" \
            or fld(obs, "childDone") != "0" or fld(obs, "parentDone") != "0" or fld(obs, "tokenChildSame") != "True" \
            or fld(obs, "bridgeRelease") != "0" or fld(obs, "bridgeResult") != "0":
        reasons.append("HOST_GCOVERLAP_OBSERVED does not prove both attempts inside one operation (callback RESUME_HELD inside the frame, teardown told HELD and waiting, neither returned) bound to the same Task/token/frame with the rooted handle valid")
    garb = exactly("HOST_GCOVERLAP_GARBAGE_ALLOCATED", 1)
    try:
        if int(fld(garb, "garbageBytes")) <= 0:
            reasons.append("HOST_GCOVERLAP_GARBAGE_ALLOCATED garbageBytes not > 0")
    except (TypeError, ValueError):
        reasons.append("HOST_GCOVERLAP_GARBAGE_ALLOCATED garbageBytes missing/unparseable")
    if fld(garb, "token") != tok or fld(garb, "ownershipState") != "1" \
            or fld(garb, "continuationAfter") != "0" or fld(garb, "teardownReturned") != "0":
        reasons.append("garbage allocation did not occur inside the overlap interval (callback still inside, teardown still waiting)")
    forcing = exactly("HOST_GCOVERLAP_FORCING", 1)
    if fld(forcing, "token") != tok or fld(forcing, "generation") != "2" or fld(forcing, "mode") != "Forced" \
            or fld(forcing, "blocking") != "True" or fld(forcing, "compacting") != "True" \
            or fld(forcing, "ownershipState") != "1" or fld(forcing, "continuationAfter") != "0" \
            or fld(forcing, "teardownReturned") != "0":
        reasons.append("HOST_GCOVERLAP_FORCING does not bind a forced blocking compacting gen2 collect inside the overlap")
    ret = exactly("HOST_GCOVERLAP_COLLECT_RETURNED", 1)
    gb2, ga2 = iv(ret, "gen2BeforeCollect"), iv(ret, "gen2After")
    gd2 = iv(ret, "gen2Delta")
    if gb2 is None or ga2 is None or gd2 is None or not (gd2 >= 1 and ga2 - gb2 == gd2):
        reasons.append(f"HOST_GCOVERLAP_COLLECT_RETURNED gen2 delta unparseable/not>=1/inconsistent before={gb2} after={ga2} delta={gd2} (no completed gen2 collection observed inside the overlap)")
    if fld(forcing, "gen2BeforeCollect") != fld(ret, "gen2BeforeCollect") \
            or fld(garb, "gen2BeforeCollect") != fld(ret, "gen2BeforeCollect"):
        reasons.append("gen2BeforeCollect differs among overlap garbage/forcing/returned snapshots")
    if fld(ret, "token") != tok or fld(ret, "child") != child or fld(ret, "parent") != parent \
            or fld(ret, "taskObjectId") != task_obj_id \
            or fld(ret, "ownershipState") != "1" or fld(ret, "teardownReturned") != "0" \
            or fld(ret, "teardownAlive") != "True" or fld(ret, "taskStatusAfterGc") != "RanToCompletion" \
            or fld(ret, "sameTaskObject") != "True" \
            or fld(ret, "liveRoots") != "1" or fld(ret, "rootAllocated") != "True" or fld(ret, "releaseCount") != "0" \
            or fld(ret, "childDone") != "0" or fld(ret, "parentDone") != "0" or fld(ret, "tokenChildSame") != "True" \
            or fld(ret, "tokenDone") != "0" or fld(ret, "claim") != "1" or fld(ret, "resumeCount") != "1" \
            or fld(ret, "continuationEnter") != "1" or fld(ret, "continuationAfter") != "0" \
            or fld(ret, "bridgeRelease") != "0" or fld(ret, "bridgeResult") != "0" or fld(ret, "gcCompleted") != "1":
        reasons.append("HOST_GCOVERLAP_COLLECT_RETURNED does not prove the completed collection happened while the callback still held the frame and teardown still waited, with the same Task/token/rooted handle/frame valid and no cleanup/result yet")
    conf = exactly("HOST_GCOVERLAP_CONFIRMED", 1)
    if fld(conf, "token") != tok or fld(conf, "gcCompleted") != "1" or fld(conf, "gen2Delta") != fld(ret, "gen2Delta") \
            or fld(conf, "ownershipState") != "1" or fld(conf, "continuationAfter") != "0" \
            or fld(conf, "teardownReturned") != "0":
        reasons.append("HOST_GCOVERLAP_CONFIRMED does not confirm the completed collection inside the overlap")
    rel_inside = exactly("OWN_RESUME_INSIDE_RELEASED", 1)
    if fld(rel_inside, "gcOverlapCompleted") != "1" or fld(rel_inside, "gcGen2Delta") != fld(ret, "gen2Delta"):
        reasons.append("OWN_RESUME_INSIDE_RELEASED does not observe the already-completed overlap collection on the callback thread")
    joined = exactly("HOST_OWN_TEARDOWN_JOINED", 1)
    if fld(joined, "mode") != "gc-own-resume" or fld(joined, "gcCompleted") != "1" \
            or fld(joined, "gcGen2Delta") != fld(ret, "gen2Delta"):
        reasons.append("HOST_OWN_TEARDOWN_JOINED does not bind the gc-own-resume completion to the observed collection")
    if fld(rl, "gcCompleted") != "1" or fld(rl, "gcGen2Delta") != fld(ret, "gen2Delta") \
            or fld(rl, "gcGen2BeforeCollect") != fld(ret, "gen2BeforeCollect") \
            or fld(rl, "gcGen2AfterCollect") != fld(ret, "gen2After"):
        reasons.append("RESULT gc fields do not bind to the observed overlap collection")
    if count("HOST_GC_BEGIN") != 0 or count("HOST_GC_COLLECT_RETURNED") != 0:
        reasons.append("step35 gc-before-completion markers present in gc-overlap trace (mode confusion)")
    if count("HOST_GCOVERLAP_OBSERVED") != 1 or count("HOST_GCOVERLAP_FORCING") != 1 \
            or count("HOST_GCOVERLAP_COLLECT_RETURNED") != 1 or count("HOST_GCOVERLAP_CONFIRMED") != 1:
        reasons.append("gc-overlap interval markers are not each exactly once")
    # Causal order: GC strictly inside the overlap, distinguishing GC
    # before the callback (inside-enter would follow it), GC after
    # cleanup (release/destroys would precede it) and sequential attempts.
    order = ["OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_RETURNED",
             "HOST_GCOVERLAP_OBSERVED", "HOST_GCOVERLAP_GARBAGE_ALLOCATED",
             "HOST_GCOVERLAP_FORCING", "HOST_GCOVERLAP_COLLECT_RETURNED",
             "HOST_GCOVERLAP_CONFIRMED", "OWN_RESUME_INSIDE_RELEASED",
             "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=3",
             "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
             "HOST_OWN_TEARDOWN_JOINED", "HOST_DESTROY_CHILD "]
    idxs = [idx(out, m) for m in order]
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        reasons.append(f"gc-overlap order violated indices={idxs} markers={order}")
    if not (idx(out, "HOST_GCOVERLAP_COLLECT_RETURNED") < idx(out, "OWN_RESUME_INSIDE_RELEASED")
            < idx(out, "TASK_RESULT_EXTRACT ")):
        reasons.append("collection/callback-release/result causal order violated (collection must complete before the held callback is released to its single resume)")


'''
rep("\ndef evaluate_gc(lines, rl, out, cont, success_outcome_checks, reasons):",
    gcfn + "\ndef evaluate_gc(lines, rl, out, cont, success_outcome_checks, reasons):")
rep("""    elif mode == "own-resume":
        success_outcome_checks()
        evaluate_own_resume(lines, rl, out, cont, reasons)""",
"""    elif mode == "own-resume":
        success_outcome_checks()
        evaluate_own_resume(lines, rl, out, cont, reasons)
    elif mode == "gc-own-resume":
        success_outcome_checks()
        evaluate_own_resume(lines, rl, out, cont, reasons)
        evaluate_gc_overlap(lines, rl, out, cont, reasons)""")
# usage print already updated by the count-2 replacement above
open(P,"w",encoding="utf-8").write(t)
print(f"adapted predicate pre={pre} post={sha(P)} size={os.path.getsize(P)}")
