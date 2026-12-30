#!/usr/bin/env python3
"""Adapt step36 runner -> step59 runner: step59 paths/pins/inspector,
one new gc-own-resume run loop (2 seeds, callback-wins overlap with a
forced gen2 GC inside the interval), gc-overlap order function, and
predicate receipts for the new mode (accept only its own traces)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/run_step59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="73d85b3c573ce31a5fbd082c889e61bf71e1b4fe7c9ddca6584754e7516ede0b", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# docstring: insert step59 paragraph before Late runs paragraph
rep("Late runs (fixture-cancel, mode=late on the CancelHost executable, same",
"""Step 59 gc-own-resume runs (fixture-cancel, CancelHost, same canonical
library; compiler/bridge byte-identical to accepted step36): the
step36 own-resume ordering (teardown attempt entered before the gate,
same Task completes, actual CLR continuation acquires bridge ownership
OPEN->RESUME_HELD and holds inside the resumed frame) PLUS one forced
blocking compacting gen2 GC by loop-owner A strictly INSIDE the genuine
overlap: after OWN_RESUME_INSIDE_ENTER and the teardown close told
RESUME_HELD (ownershipState=1, continuationAfter=0, teardownReturned=0,
roots/frame/token valid at both snapshots), A allocates unreachable
garbage and GC.Collect(2, Forced, blocking, compacting) must actually
complete (CollectionCount(2) rises) before A releases the callback;
exactly one direct resume of the same frame then returns seed+35,
generated release HELD->DONE wakes teardown, teardown joins deferred,
and generic cleanup destroys/releases exactly once (checked
independently by own_predicate59.py receipts). Only this callback-wins
ordering is run; no teardown-wins-under-GC claim.

Late runs (fixture-cancel, mode=late on the CancelHost executable, same""")
# mechanical path/name updates (all occurrences)
for old,new in [
    ('WT + "/.pdca/issue-104-105/rv1/step36"', 'WT + "/.pdca/issue-104-105/rv1/step59"'),
    ("own_predicate36.py", "own_predicate59.py"),
    ("plan-step36-boundary.md", "plan-step59-boundary.md"),
    ("Step36Inspector", "Step59Inspector"),
]:
    assert t.count(old)>=1, old
    t=t.replace(old,new)
# STEP36 var + pins
rep('STEP35 = WT + "/.pdca/issue-104-105/rv1/step35"',
    'STEP36 = WT + "/.pdca/issue-104-105/rv1/step36"\nSTEP35 = WT + "/.pdca/issue-104-105/rv1/step35"')
rep("STEP35_PINS = {",
"""STEP36_PINS = {
    "compiler/kolt_own_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
    "observation-step36.md": "3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73",
    "bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
    "host/Program.cs": "1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP35_PINS = {""")
rep('[("step35-pin", STEP35, STEP35_PINS),',
    '[("step36-pin", STEP36, STEP36_PINS), ("step35-pin", STEP35, STEP35_PINS),')
# gc_overlap_order_ok before own_teardown_order_ok
rep("\ndef own_teardown_order_ok(out):",
'''
def gc_overlap_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=gc-own-resume", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_HELD",
        "OWN_TEARDOWN_CLOSE_RETURNED", "HOST_GCOVERLAP_OBSERVED", "HOST_GCOVERLAP_GARBAGE_ALLOCATED",
        "HOST_GCOVERLAP_FORCING", "HOST_GCOVERLAP_COLLECT_RETURNED", "HOST_GCOVERLAP_CONFIRMED",
        "OWN_RESUME_INSIDE_RELEASED",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
        "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def own_teardown_order_ok(out):''')
# new run loop before own-teardown loop
anchor = '''    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "own-teardown", LIB, seed],'''
loop = '''    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "gc-own-resume", LIB, seed],
                         f"run-gc-own-resume-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"gc-own-resume (callback wins under forced GC) run {label} seed={seed} mode=gc-own-resume expected {expected} ownTeardownRet=2 ownershipStateAfterResume=3 gcCompleted=1 gcGen2Delta>=1 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches and teardown attempt entry, the same Task completes; the actual CLR continuation acquires OPEN->RESUME_HELD and holds inside the resumed frame (OWN_RESUME_INSIDE_ENTER) while teardown close is told RESUME_HELD and waits; loop-owner A then runs ONE forced blocking compacting gen2 GC inside this overlap (HOST_GCOVERLAP_* snapshots: ownershipState=1, continuationAfter=0, teardownReturned=0, liveRoots=1/rootAllocated=True, claim=1, frames not done) and CollectionCount(2) must actually rise before the callback is released; exactly one direct resume of the same frame returns seed+35, generated release HELD->DONE wakes teardown, teardown joins deferred before loop-owner cleanup destroys/releases exactly once; checked independently by own_predicate59.py receipts)")
        rl = result_line_of(out)
        ok_order = gc_overlap_order_ok(out)
        overlap_ret = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCOVERLAP_COLLECT_RETURNED")), "")
        overlap_delta = _fld(overlap_ret, "gen2Delta")
        try:
            overlap_delta_ok = int(overlap_delta) >= 1
        except (TypeError, ValueError):
            overlap_delta_ok = False
        summary.append((f"gc-own-resume-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \\
                or "mode=gc-own-resume" not in rl or "ownTeardownRet=2" not in rl \\
                or "ownTeardownJoined=True" not in rl or "ownershipStateAfterResume=3" not in rl \\
                or "claim=1" not in rl or "resume_count=1" not in rl or "origin=1" not in rl \\
                or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \\
                or "retiredResume=-2147483648" not in rl or "resultExtracts=1" not in rl \\
                or "gcCompleted=1" not in rl or not overlap_delta_ok \\
                or _fld(rl, "gcGen2Delta") != overlap_delta \\
                or _fld(rl, "gcGen2BeforeCollect") != _fld(overlap_ret, "gen2BeforeCollect") \\
                or _fld(rl, "gcGen2AfterCollect") != _fld(overlap_ret, "gen2After") \\
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \\
                or out.count("HOST_GCOVERLAP_OBSERVED") != 1 or out.count("HOST_GCOVERLAP_GARBAGE_ALLOCATED") != 1 \\
                or out.count("HOST_GCOVERLAP_FORCING") != 1 or out.count("HOST_GCOVERLAP_COLLECT_RETURNED") != 1 \\
                or out.count("HOST_GCOVERLAP_CONFIRMED") != 1 \\
                or out.count("HOST_GC_COLLECT_RETURNED") != 0 or out.count("HOST_GC_BEGIN") != 0 \\
                or out.count("OWNERSHIP_RESUME_ACQUIRED") != 1 or out.count("OWNERSHIP_TEARDOWN_HELD") != 1 \\
                or out.count("OWNERSHIP_TEARDOWN_WAIT_ENTER") != 1 or out.count("OWNERSHIP_TEARDOWN_WAIT_RETURNED") != 1 \\
                or out.count("OWNERSHIP_RESUME_RELEASED") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 0 \\
                or out.count("RESUME_TRACE stage=12 ") != 0 or out.count("HOST_OWN_DESTROY_") != 0 \\
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CORO_PROBE_AFTER ") != 1 \\
                or out.count("TASK_RESULT_EXTRACT ") != 1 \\
                or "ownershipState=1" not in overlap_ret or "teardownReturned=0" not in overlap_ret \\
                or "continuationAfter=0" not in overlap_ret or "liveRoots=1" not in overlap_ret \\
                or "rootAllocated=True" not in overlap_ret or "childDone=0" not in overlap_ret \\
                or "claim=1" not in overlap_ret or "gcCompleted=1" not in overlap_ret \\
                or "HOST_RELEASE_PROBE" not in out or "liveRoots=0" not in out \\
                or not (out.find("OWN_RESUME_INSIDE_ENTER") < out.find("HOST_GCOVERLAP_OBSERVED") \\
                        < out.find("HOST_GCOVERLAP_FORCING") < out.find("HOST_GCOVERLAP_COLLECT_RETURNED") \\
                        < out.find("HOST_GCOVERLAP_CONFIRMED") < out.find("OWN_RESUME_INSIDE_RELEASED") \\
                        < out.find("TASK_RESULT_EXTRACT ")):
            failures.append(f"run-gc-own-resume-{label}")
''' + anchor
rep(anchor, loop)
# summary header + note
rep('fh.write(f"# canonical gc + late + cancel/faultreg/after/race-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")',
    'fh.write(f"# canonical gc-own-resume + gc + own-resume/teardown + late + cancel/faultreg/after/race-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")')
rep('"sequential cancel = retained step-32 ack->cancel (no late credit);',
    '"gc-own-resume runs (mode=gc-own-resume, CancelHost) = own-resume ordering PLUS HOST_GCOVERLAP_OBSERVED (callbackInsideSignaled=True teardownWaitingSignaled=True teardownReturned=0 ownershipState=1 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True claim=1 resumeCount=1 frames not done, bridgeRelease=0 bridgeResult=0) < HOST_GCOVERLAP_GARBAGE_ALLOCATED < HOST_GCOVERLAP_FORCING (Forced blocking compacting gen2, still ownershipState=1/teardownReturned=0) < HOST_GCOVERLAP_COLLECT_RETURNED (gen2 CollectionCount strictly increased, gcCompleted=1, same retention snapshot -- the collection actually completed INSIDE the callback/teardown overlap, before OWN_RESUME_INSIDE_RELEASED and before TASK_RESULT_EXTRACT; not GC before the callback (continuationEnter=0 there), not GC after cleanup (roots released there), not two sequential attempts) < HOST_GCOVERLAP_CONFIRMED < released callback < exactly one claimed resume of the same frame returning seed+35 < generated HELD->DONE release < teardown joined deferred < generic exactly-once cleanup < RESULT mode=gc-own-resume claim=1 resume_count=1 destroys=2 gcCompleted=1 gcGen2Delta>=1. Only the callback-wins ordering under forced GC is claimed. "\n             "sequential cancel = retained step-32 ack->cancel (no late credit);')
# predicate receipts
rep('    ("own-teardown-seed0", "own-teardown", "run-own-teardown-seed0.log", 0),',
    '''    ("own-teardown-seed0", "own-teardown", "run-own-teardown-seed0.log", 0),
    ("gc-own-resume-seed7", "gc-own-resume", "run-gc-own-resume-seed7.log", 0),
    ("gc-own-resume-seed0", "gc-own-resume", "run-gc-own-resume-seed0.log", 0),
    ("gc-own-resume-on-own-resume", "gc-own-resume", "run-own-resume-seed7.log", 1),
    ("own-resume-on-gc-own-resume", "own-resume", "run-gc-own-resume-seed7.log", 1),
    ("gc-on-gc-own-resume", "gc", "run-gc-own-resume-seed7.log", 1),
    ("gc-own-resume-on-gc", "gc-own-resume", "run-gc-seed7.log", 1),
    ("gc-own-resume-on-after", "gc-own-resume", "run-after-seed7.log", 1),
    ("gc-own-resume-on-own-teardown", "gc-own-resume", "run-own-teardown-seed7.log", 1),''')
rep("or of the mere absence of a callback.\\n\")",
    "or of the mere absence of a callback; gc-own-resume traces accepted (exit 0) under mode=gc-own-resume only, requiring the step36 own-resume overlap evidence PLUS HOST_GCOVERLAP_OBSERVED/FORCING/COLLECT_RETURNED/CONFIRMED each exactly once with gen2 CollectionCount strictly increasing between the two overlap snapshots (ownershipState=1, callback inside the frame, teardown waiting/not returned, roots/frame/token valid) strictly between OWN_RESUME_INSIDE_ENTER and OWN_RESUME_INSIDE_RELEASED < TASK_RESULT_EXTRACT, with RESULT gc fields bound to the observed delta; own-resume/gc/after/own-teardown traces rejected under gc-own-resume and gc-own-resume traces rejected under own-resume/gc -- acceptance therefore cannot be an artifact of the step35 pre-completion GC interval, the step36 no-GC overlap, or a collection outside the overlap.\\n\")")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted runner pre={pre} post={sha(P)} size={os.path.getsize(P)}")
