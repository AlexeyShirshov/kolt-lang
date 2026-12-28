#!/usr/bin/env python3
"""Adapt step59 predicate -> step60 predicate: add evaluate_gc_teardown
(clone of evaluate_own_teardown with the forced-GC-inside-overlap interval
checks inserted; state=TEARDOWN_CLOSED snapshots, claim never granted)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step60/own_predicate60.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# global renames
t=t.replace("own_predicate59.py","own_predicate60.py")
t=t.replace("Step 59 predicate (evidence helper only; sequential/late/race/gc modes retained; step36 own-resume/own-teardown modes added).",
            "Step 60 predicate (evidence helper only; sequential/late/race/gc modes retained; step36 own-resume/own-teardown, step59 gc-own-resume and step60 gc-own-teardown modes added).")
t=t.replace("<cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|gc-own-resume>",
            "<cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|gc-own-resume|gc-own-teardown>")
# extract evaluate_own_teardown, clone+transform
start=t.index("def evaluate_own_teardown(lines, rl, out):")
end=t.index("\ndef evaluate_own_resume(lines, rl, out, cont, reasons):", start)
clone=t[start:end].rstrip()+"\n"
clone=clone.replace("def evaluate_own_teardown(lines, rl, out):",
"""def evaluate_gc_teardown(lines, rl, out):
    \"\"\"Step 60: teardown wins under forced GC. Same refusal evidence as
    evaluate_own_teardown (clone below) PLUS the forced-GC interval:
    a gen2 CollectionCount rise between the two HOST_GCTEARDOWN snapshots
    (both with ownershipState=TEARDOWN_CLOSED=2, the callback entered and
    held before the trampoline, teardown not returned, claim never
    granted), strictly after OWNERSHIP_TEARDOWN_WON and before destroys
    and before the callback delivery/refusal. Credited only from the
    observed rise inside the interval, never from a GC.Collect call.\"\"\"""",1)
clone=clone.replace("own-teardown","gc-own-teardown")
# mode-confusion line: allow HOST_GCTEARDOWN_*, forbid step35/step59 GC markers
old_line='    if count("HOST_LATE_") != 0 or count("HOST_GC_") != 0 or count("RACE_ATTEMPT_ENTER") != 0 or count("HOST_RACE_") != 0:'
assert clone.count(old_line)==1, clone.count(old_line)
clone=clone.replace(old_line,
'    if count("HOST_LATE_") != 0 or count("HOST_GC_BEGIN") != 0 or count("HOST_GCOVERLAP_") != 0 or count("RACE_ATTEMPT_ENTER") != 0 or count("HOST_RACE_") != 0:')
clone=clone.replace('reasons.append("late/gc/race markers present in gc-own-teardown trace (mode confusion)")',
'reasons.append("late/step35-gc/step59-gcoverlap/race markers present in gc-own-teardown trace (mode confusion)")')
# order list insertions
old_order='"HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",'
assert clone.count(old_order)==1
clone=clone.replace(old_order,
'"HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_GCTEARDOWN_OBSERVED", "HOST_GCTEARDOWN_GARBAGE_ALLOCATED",\n             "HOST_GCTEARDOWN_FORCING", "HOST_GCTEARDOWN_COLLECT_RETURNED", "HOST_GCTEARDOWN_CONFIRMED",\n             "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",')
old_order2='"OWN_CALLBACK_ATTEMPT_RELEASED", "OWNERSHIP_RESUME_REFUSED_CLOSED",'
assert clone.count(old_order2)==1
clone=clone.replace(old_order2,
'"OWN_CALLBACK_ATTEMPT_RELEASED", "OWN_CALLBACK_GC_OBSERVED", "OWNERSHIP_RESUME_REFUSED_CLOSED",')
# insert GC interval checks before final return reasons of clone
gc_checks = '''    # Step 60 forced-GC interval (teardown-wins): the collection must have
    # actually completed after the teardown close win and before destroys
    # and before the callback delivery, with both attempts still inside
    # the protocol (teardownReturned=0, continuationAfter=0) and the same
    # Task/token/root/frame valid (claim never granted).
    gobs = exactly("HOST_GCTEARDOWN_OBSERVED", 1)
    if fld(gobs, "token") != tok or fld(gobs, "child") != child or fld(gobs, "parent") != parent or fld(gobs, "taskObjectId") != task_obj_id or fld(gobs, "teardownWonSignaled") != "True" or fld(gobs, "closeRet") != "1" or fld(gobs, "teardownReturned") != "0" or fld(gobs, "teardownAlive") != "True" or fld(gobs, "ownershipState") != "2" or fld(gobs, "taskStatus") != "RanToCompletion" or fld(gobs, "sameTaskObject") != "True" or fld(gobs, "continuationEnter") != "1" or fld(gobs, "continuationAfter") != "0" or fld(gobs, "liveRoots") != "1" or fld(gobs, "rootAllocated") != "True" or fld(gobs, "releaseCount") != "0" or fld(gobs, "claim") != "0" or fld(gobs, "resumeCount") != "0" or fld(gobs, "tokenDone") != "0" or fld(gobs, "childDone") != "0" or fld(gobs, "parentDone") != "0" or fld(gobs, "tokenChildSame") != "True" or fld(gobs, "bridgeRelease") != "0" or fld(gobs, "bridgeResult") != "0":
        reasons.append("HOST_GCTEARDOWN_OBSERVED does not prove both attempts inside one operation after the teardown close win (teardown CLOSED and not returned, callback entered and held before the trampoline, neither returned) bound to the same Task/token/frame with the rooted handle valid and claim never granted")
    ggarb = exactly("HOST_GCTEARDOWN_GARBAGE_ALLOCATED", 1)
    try:
        if int(fld(ggarb, "garbageBytes")) <= 0:
            reasons.append("HOST_GCTEARDOWN_GARBAGE_ALLOCATED garbageBytes not > 0")
    except (TypeError, ValueError):
        reasons.append("HOST_GCTEARDOWN_GARBAGE_ALLOCATED garbageBytes missing/unparseable")
    if fld(ggarb, "token") != tok or fld(ggarb, "ownershipState") != "2" or fld(ggarb, "continuationAfter") != "0" or fld(ggarb, "teardownReturned") != "0":
        reasons.append("garbage allocation did not occur inside the teardown-wins overlap interval (teardown CLOSED/not returned, callback still held)")
    gforcing = exactly("HOST_GCTEARDOWN_FORCING", 1)
    if fld(gforcing, "token") != tok or fld(gforcing, "generation") != "2" or fld(gforcing, "mode") != "Forced" or fld(gforcing, "blocking") != "True" or fld(gforcing, "compacting") != "True" or fld(gforcing, "ownershipState") != "2" or fld(gforcing, "continuationAfter") != "0" or fld(gforcing, "teardownReturned") != "0":
        reasons.append("HOST_GCTEARDOWN_FORCING does not bind a forced blocking compacting gen2 collect inside the teardown-wins overlap")
    gret = exactly("HOST_GCTEARDOWN_COLLECT_RETURNED", 1)
    gb2, ga2 = iv(gret, "gen2BeforeCollect"), iv(gret, "gen2After")
    gd2 = iv(gret, "gen2Delta")
    if gb2 is None or ga2 is None or gd2 is None or not (gd2 >= 1 and ga2 - gb2 == gd2):
        reasons.append(f"HOST_GCTEARDOWN_COLLECT_RETURNED gen2 delta unparseable/not>=1/inconsistent before={gb2} after={ga2} delta={gd2} (no completed gen2 collection observed inside the interval)")
    if fld(gforcing, "gen2BeforeCollect") != fld(gret, "gen2BeforeCollect") or fld(ggarb, "gen2BeforeCollect") != fld(gret, "gen2BeforeCollect"):
        reasons.append("gen2BeforeCollect differs among gc-teardown garbage/forcing/returned snapshots")
    if fld(gret, "token") != tok or fld(gret, "child") != child or fld(gret, "parent") != parent or fld(gret, "taskObjectId") != task_obj_id or fld(gret, "ownershipState") != "2" or fld(gret, "teardownReturned") != "0" or fld(gret, "teardownAlive") != "True" or fld(gret, "taskStatusAfterGc") != "RanToCompletion" or fld(gret, "sameTaskObject") != "True" or fld(gret, "liveRoots") != "1" or fld(gret, "rootAllocated") != "True" or fld(gret, "releaseCount") != "0" or fld(gret, "childDone") != "0" or fld(gret, "parentDone") != "0" or fld(gret, "tokenChildSame") != "True" or fld(gret, "tokenDone") != "0" or fld(gret, "claim") != "0" or fld(gret, "resumeCount") != "0" or fld(gret, "continuationEnter") != "1" or fld(gret, "continuationAfter") != "0" or fld(gret, "bridgeRelease") != "0" or fld(gret, "bridgeResult") != "0" or fld(gret, "gcCompleted") != "1":
        reasons.append("HOST_GCTEARDOWN_COLLECT_RETURNED does not prove the completed collection happened after the teardown close win while neither attempt returned, with the same Task/token/rooted handle/frame valid, claim never granted and no cleanup/result yet")
    gconf = exactly("HOST_GCTEARDOWN_CONFIRMED", 1)
    if fld(gconf, "token") != tok or fld(gconf, "gcCompleted") != "1" or fld(gconf, "gen2Delta") != fld(gret, "gen2Delta") or fld(gconf, "ownershipState") != "2" or fld(gconf, "continuationAfter") != "0" or fld(gconf, "teardownReturned") != "0":
        reasons.append("HOST_GCTEARDOWN_CONFIRMED does not confirm the completed collection inside the teardown-wins overlap")
    gcbobs = exactly("OWN_CALLBACK_GC_OBSERVED", 1)
    if fld(gcbobs, "token") != tok or fld(gcbobs, "osTid") != cont_tid or fld(gcbobs, "teardownCompleteSignaled") != "True" or fld(gcbobs, "gcCompleted") != "1" or fld(gcbobs, "gcGen2Delta") != fld(gret, "gen2Delta") or fld(gcbobs, "beforeTrampoline") != "True":
        reasons.append("OWN_CALLBACK_GC_OBSERVED does not prove the actual callback delivery (on the continuation thread, before the trampoline) observed the already-completed overlap collection — safe refusal must be distinguished from absent callback/timeout")
    goutcome = exactly("HOST_GCTEARDOWN_OUTCOME", 1)
    if fld(goutcome, "token") != tok or fld(goutcome, "gcCompleted") != "1" or fld(goutcome, "gcGen2Delta") != fld(gret, "gen2Delta") or fld(goutcome, "gcGen2BeforeCollect") != fld(gret, "gen2BeforeCollect") or fld(goutcome, "gcGen2AfterCollect") != fld(gret, "gen2After") or fld(goutcome, "teardownJoined") != "True" or fld(goutcome, "closeRet") != "1" or fld(goutcome, "ownershipState") != "2" or fld(goutcome, "continuationEnter") != "1" or fld(goutcome, "continuationAfter") != "1" or fld(goutcome, "trampolineResult") != RETIRED or fld(goutcome, "destroys") != "2" or fld(goutcome, "releaseCount") != "1" or fld(goutcome, "liveRoots") != "0":
        reasons.append("HOST_GCTEARDOWN_OUTCOME does not bind both attempt endings (teardown joined, callback refused) and exactly-once cleanup to the observed collection")
    if fld(rl, "mode") != "gc-own-teardown" or fld(rl, "gcCompleted") != "1" or fld(rl, "gcGen2Delta") != fld(gret, "gen2Delta") or fld(rl, "gcGen2BeforeCollect") != fld(gret, "gen2BeforeCollect") or fld(rl, "gcGen2AfterCollect") != fld(gret, "gen2After"):
        reasons.append("RESULT gc fields do not bind to the observed teardown-wins collection")
    if count("HOST_GCTEARDOWN_OBSERVED") != 1 or count("HOST_GCTEARDOWN_GARBAGE_ALLOCATED") != 1 or count("HOST_GCTEARDOWN_FORCING") != 1 or count("HOST_GCTEARDOWN_COLLECT_RETURNED") != 1 or count("HOST_GCTEARDOWN_CONFIRMED") != 1 or count("OWN_CALLBACK_GC_OBSERVED") != 1 or count("HOST_GCTEARDOWN_OUTCOME") != 1:
        reasons.append("gc-teardown interval markers are not each exactly once")
    if count("TASK_RELEASE_CALLBACK_DEFERRED") != 0 or count("HOST_GCOVERLAP_HANDLE_RELEASE") != 0 or count("TASK_RELEASE_CALLBACK ") != 0:
        reasons.append("callback-wins deferred/immediate generated handle-release markers present in gc-teardown trace (release order must be the teardown winner's own exactly-once release, not transferred from callback-wins)")
    if not (idx(out, "OWN_CALLBACK_ATTEMPT_ENTER") < idx(out, "OWNERSHIP_TEARDOWN_WON") < idx(out, "HOST_GCTEARDOWN_OBSERVED") < idx(out, "HOST_GCTEARDOWN_FORCING") < idx(out, "HOST_GCTEARDOWN_COLLECT_RETURNED") < idx(out, "HOST_GCTEARDOWN_CONFIRMED") < idx(out, "HOST_OWN_DESTROY_CHILD") < idx(out, "OWN_CALLBACK_ATTEMPT_RELEASED") < idx(out, "OWN_CALLBACK_GC_OBSERVED") < idx(out, "OWNERSHIP_RESUME_REFUSED_CLOSED")):
        reasons.append("gc-teardown causal order violated (collection must complete after the teardown close win, before destroys and before the callback delivery/refusal; distinguishes GC-then-callback and teardown-completed-then-callback)")
    return reasons
'''
idx_ret = clone.rindex("    return reasons\n")
clone = clone[:idx_ret] + gc_checks + clone[idx_ret + len("    return reasons\n"):]
assert clone.count("def evaluate_gc_teardown") == 1
# insert clone before evaluate_own_resume
insert_at = t.index("\ndef evaluate_own_resume(lines, rl, out, cont, reasons):", start)
t = t[:insert_at] + "\n" + clone + t[insert_at:]
# dispatch + guard
rep("""    if mode == "own-teardown":
        return evaluate_own_teardown(lines, rl, out)""",
"""    if mode == "own-teardown":
        return evaluate_own_teardown(lines, rl, out)
    if mode == "gc-own-teardown":
        return evaluate_gc_teardown(lines, rl, out)""")
rep('    if mode != "own-resume" and mode != "gc-own-resume" and ("HOST_OWN_" in out',
    '    if mode != "own-resume" and mode != "gc-own-resume" and mode != "gc-own-teardown" and ("HOST_OWN_" in out')
open(P,"w",encoding="utf-8").write(t)
print(f"adapted predicate pre={pre} post={sha(P)} size={os.path.getsize(P)}")
