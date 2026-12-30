#!/usr/bin/env python3
"""Adapt step59 runner -> step60 runner: step60 paths/predicate/inspector,
plus gc-own-teardown canonical runs (seeds 7/0) and predicate cross-mode
receipts. Retained gc-own-resume/own/gc/late/etc runs unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step60/run_step60.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="a15ebe97f9e21e9f784c492ac76f7af7e8950bbbd7b76346847316d9a82258fb", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# global path/name renames
t=t.replace("/.pdca/issue-104-105/rv1/step59", "/.pdca/issue-104-105/rv1/step60")
t=t.replace("plan-step59-boundary.md", "plan-step60-boundary.md")
t=t.replace("Step59Inspector", "Step60Inspector")
t=t.replace("own_predicate59.py", "own_predicate60.py")
# header paragraph for step60 runs
rep("ordering is run; no teardown-wins-under-GC claim.\n",
"""ordering is run; no teardown-wins-under-GC claim.

Step 60 gc-own-teardown runs (fixture-cancel, CancelHost, same canonical
library; compiler/bridge byte-identical to accepted step36/59): the
step36 own-teardown ordering (teardown attempt entered before the gate,
same Task completes, actual CLR continuation entered and held BEFORE the
trampoline) PLUS one forced blocking compacting gen2 GC by loop-owner A
strictly INSIDE the genuine overlap after the teardown close win:
OWNERSHIP_TEARDOWN_WON OPEN->TEARDOWN_CLOSED (ownershipState=2,
continuationEnter=1, continuationAfter=0, teardownReturned=0,
roots/frame/token valid, claim=0 at both snapshots), then A allocates
unreachable garbage and GC.Collect(2, Forced, blocking, compacting) must
actually complete (CollectionCount(2) rises) before any destroy/release;
only then A destroys/releases exactly once (per-resource last uses are
the GC retention snapshots; after token release only pointer-value
bridge queries remain and the CLOSED control record persists separately
from the freed token/frames) and releases the continuation, whose
trampoline entry is refused stage12 before any closed-state access: no
resume, no extraction, no second outcome, no repeat destroy, one
documented closure outcome result=none_closed (checked independently
by own_predicate60.py receipts). Only this teardown-wins ordering under
forced GC is run; no ABA/general-registry/arbitrary-GC-order claim.
""")
# order-ok function after own_teardown_order_ok
rep("\n\ndef _fld(line, key):",
"""

def gc_teardown_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=gc-own-teardown", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
        "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
        "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_GCTEARDOWN_OBSERVED", "HOST_GCTEARDOWN_GARBAGE_ALLOCATED",
        "HOST_GCTEARDOWN_FORCING", "HOST_GCTEARDOWN_COLLECT_RETURNED", "HOST_GCTEARDOWN_CONFIRMED",
        "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
        "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
        "OWN_CALLBACK_ATTEMPT_RELEASED", "OWN_CALLBACK_GC_OBSERVED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
        "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
        "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "HOST_GCTEARDOWN_OUTCOME", "RESULT=", "SUPERVISOR_JOINED"])


def _fld(line, key):""")
# canonical gc-own-teardown run loop after own-teardown loop, before late loop
rep("""            failures.append(f"run-own-teardown-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],""",
"""            failures.append(f"run-own-teardown-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "gc-own-teardown", LIB, seed],
                         f"run-gc-own-teardown-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"gc-own-teardown (teardown wins under forced GC) run {label} seed={seed} mode=gc-own-teardown expected result=none_closed trampolineResult=-2147483648 claim=0 ownershipState=2 ownTeardownRet=1 gcCompleted=1 gcGen2Delta>=1 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches and teardown attempt entry, the same Task completes; the actual CLR continuation enters and holds before the trampoline (OWN_CALLBACK_ATTEMPT_ENTER) while the teardown close wins OPEN->TEARDOWN_CLOSED; loop-owner A then runs ONE forced blocking compacting gen2 GC inside this overlap (HOST_GCTEARDOWN_* snapshots: ownershipState=2, continuationEnter=1, continuationAfter=0, teardownReturned=0, liveRoots=1/rootAllocated=True, claim=0, frames not done) and CollectionCount(2) must actually rise before any destroy/release; only then A destroys/releases exactly once (per-resource last uses are the GC retention snapshots; after token release only pointer-value bridge queries remain and the CLOSED control record persists separately from the freed token/frames) and releases the continuation, whose trampoline entry is refused stage12 before any closed-state access: no resume/second outcome/repeat destroy, the actual callback delivery observing gcCompleted=1 at OWN_CALLBACK_GC_OBSERVED; checked independently by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = gc_teardown_order_ok(out)
        td_begin = next((ln for ln in out.splitlines() if ln.startswith("HOST_OWN_BEGIN")), "")
        td_ident = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_IDENTITY")), "")
        td_ret = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCTEARDOWN_COLLECT_RETURNED")), "")
        td_cbobs = next((ln for ln in out.splitlines() if ln.startswith("OWN_CALLBACK_GC_OBSERVED")), "")
        td_delta = _fld(td_ret, "gen2Delta")
        try:
            td_delta_ok = int(td_delta) >= 1
        except (TypeError, ValueError):
            td_delta_ok = False
        summary.append((f"gc-own-teardown-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=none_closed" not in rl \\
                or "trampolineResult=-2147483648" not in rl or "mode=gc-own-teardown" not in rl or "claim=0" not in rl \\
                or "resume_count=0" not in rl or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \\
                or "handleRelease=1/0" not in rl or "retiredClaim=0" not in rl or "ownershipState=2" not in rl \\
                or "ownTeardownRet=1" not in rl or "ownTeardownJoined=True" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeRelease=0" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "bridgeIsCanceled=0" not in rl or "sameTaskObject=True" not in rl \\
                or "gcCompleted=1" not in rl or not td_delta_ok \\
                or _fld(rl, "gcGen2Delta") != td_delta \\
                or _fld(rl, "gcGen2BeforeCollect") != _fld(td_ret, "gen2BeforeCollect") \\
                or _fld(rl, "gcGen2AfterCollect") != _fld(td_ret, "gen2After") \\
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \\
                or out.count("RESUME_TRACE stage=12 ") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 1 \\
                or out.count("OWNERSHIP_RESUME_REFUSED_CLOSED") != 1 or out.count("OWNERSHIP_RESUME_ACQUIRED") != 0 \\
                or out.count("RESUME_TRACE stage=6") != 0 or out.count("RESUME_TRACE stage=1 ") != 0 \\
                or out.count("CORO_PROBE_AFTER ") != 0 or out.count("TASK_RESULT_EXTRACT") != 0 \\
                or out.count("TASK_FAULT_EXTRACT") != 0 or out.count("TASK_CANCEL_EXTRACT") != 0 \\
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CLR_CONTINUATION_RETIRED") != 1 \\
                or out.count("HOST_OWN_DESTROY_CHILD") != 1 or out.count("HOST_OWN_DESTROY_PARENT") != 1 \\
                or out.count("HOST_DESTROY_CHILD ") != 0 or out.count("HOST_DESTROY_PARENT ") != 0 \\
                or "HOST_TRAMPOLINE_REPROBE" in out or "HOST_RETIRED_PROBE" in out \\
                or out.count("HOST_GCTEARDOWN_OBSERVED") != 1 or out.count("HOST_GCTEARDOWN_GARBAGE_ALLOCATED") != 1 \\
                or out.count("HOST_GCTEARDOWN_FORCING") != 1 or out.count("HOST_GCTEARDOWN_COLLECT_RETURNED") != 1 \\
                or out.count("HOST_GCTEARDOWN_CONFIRMED") != 1 or out.count("HOST_GCTEARDOWN_OUTCOME") != 1 \\
                or out.count("OWN_CALLBACK_GC_OBSERVED") != 1 \\
                or out.count("HOST_GCOVERLAP_") != 0 or out.count("HOST_GC_BEGIN") != 0 \\
                or out.count("HOST_GC_COLLECT_RETURNED") != 0 or out.count("TASK_RELEASE_CALLBACK_DEFERRED") != 0 \\
                or out.count("TASK_RELEASE_CALLBACK ") != 0 \\
                or "ownershipState=2" not in td_ret or "teardownReturned=0" not in td_ret \\
                or "continuationAfter=0" not in td_ret or "liveRoots=1" not in td_ret \\
                or "rootAllocated=True" not in td_ret or "childDone=0" not in td_ret \\
                or "claim=0" not in td_ret or "gcCompleted=1" not in td_ret \\
                or "gcCompleted=1" not in td_cbobs or _fld(td_cbobs, "gcGen2Delta") != td_delta \\
                or "teardownCompleteSignaled=True" not in td_cbobs \\
                or "OWN_CALLBACK_ATTEMPT_ENTER" not in out or "OWN_RESUME_INSIDE" in out \\
                or _fld(td_ident, "antecedentTaskObjectId") != _fld(td_begin, "taskObjectId") \\
                or "antecedentStatus=RanToCompletion" not in out \\
                or not (out.find("OWN_CALLBACK_ATTEMPT_ENTER") < out.find("OWNERSHIP_TEARDOWN_WON") \\
                        < out.find("HOST_GCTEARDOWN_OBSERVED") < out.find("HOST_GCTEARDOWN_FORCING") \\
                        < out.find("HOST_GCTEARDOWN_COLLECT_RETURNED") < out.find("HOST_GCTEARDOWN_CONFIRMED") \\
                        < out.find("HOST_OWN_DESTROY_CHILD") < out.find("OWN_CALLBACK_ATTEMPT_RELEASED") \\
                        < out.find("OWN_CALLBACK_GC_OBSERVED") < out.find("OWNERSHIP_RESUME_REFUSED_CLOSED")):
            failures.append(f"run-gc-own-teardown-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],""")
# predicate regression entries
rep('    ("gc-own-resume-on-own-teardown", "gc-own-resume", "run-own-teardown-seed7.log", 1),',
"""    ("gc-own-resume-on-own-teardown", "gc-own-resume", "run-own-teardown-seed7.log", 1),
    ("gc-own-teardown-seed7", "gc-own-teardown", "run-gc-own-teardown-seed7.log", 0),
    ("gc-own-teardown-seed0", "gc-own-teardown", "run-gc-own-teardown-seed0.log", 0),
    ("gc-own-teardown-on-own-teardown", "gc-own-teardown", "run-own-teardown-seed7.log", 1),
    ("own-teardown-on-gc-own-teardown", "own-teardown", "run-gc-own-teardown-seed7.log", 1),
    ("gc-own-teardown-on-gc-own-resume", "gc-own-teardown", "run-gc-own-resume-seed7.log", 1),
    ("gc-own-resume-on-gc-own-teardown", "gc-own-resume", "run-gc-own-teardown-seed7.log", 1),
    ("gc-own-teardown-on-gc", "gc-own-teardown", "run-gc-seed7.log", 1),
    ("gc-own-teardown-on-after", "gc-own-teardown", "run-after-seed7.log", 1),""")
# summary texts
t=t.replace("# canonical gc-own-resume + gc + own-resume/teardown + late",
            "# canonical gc-own-teardown + gc-own-resume + gc + own-resume/teardown + late")
rep("Only the callback-wins ordering under forced GC is claimed. \"",
"""Only the callback-wins ordering under forced GC is claimed for gc-own-resume. "
             "gc-own-teardown runs (mode=gc-own-teardown, CancelHost) = own-teardown ordering PLUS HOST_GCTEARDOWN_OBSERVED (teardownWonSignaled=True closeRet=1 teardownReturned=0 teardownAlive=True ownershipState=2 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True claim=0 resumeCount=0 frames not done, bridgeRelease=0 bridgeResult=0) < HOST_GCTEARDOWN_GARBAGE_ALLOCATED < HOST_GCTEARDOWN_FORCING (Forced blocking compacting gen2, still ownershipState=2/teardownReturned=0) < HOST_GCTEARDOWN_COLLECT_RETURNED (gen2 CollectionCount strictly increased, gcCompleted=1, same retention snapshot -- the collection actually completed INSIDE the callback/teardown overlap after the teardown close win and before destroys/callback delivery; not GC before the callback (continuationEnter=0 and no close win there), not GC after teardown completed (teardownReturned=1/joined and destroys done there), not two sequential attempts) < HOST_GCTEARDOWN_CONFIRMED < exactly-once destroys/releases < released callback (OWN_CALLBACK_GC_OBSERVED gcCompleted=1 on the callback thread) < OWNERSHIP_RESUME_REFUSED_CLOSED stage12 INT_MIN with no resume/extraction/second outcome < RESULT mode=gc-own-teardown result=none_closed claim=0 destroys=2 gcCompleted=1 gcGen2Delta>=1. Only the teardown-wins ordering under forced GC is claimed for gc-own-teardown. \"""")
rep("cannot be an artifact of the step35 pre-completion GC interval, the step36 no-GC overlap, or a collection outside the overlap.\\n",
"""cannot be an artifact of the step35 pre-completion GC interval, the step36 no-GC overlap, or a collection outside the overlap; gc-own-teardown traces accepted (exit 0) under mode=gc-own-teardown only, requiring the step36 own-teardown refusal evidence PLUS exactly-once HOST_GCTEARDOWN_OBSERVED/GARBAGE_ALLOCATED/FORCING/COLLECT_RETURNED/CONFIRMED with a gen2 CollectionCount rise between the two teardown-wins snapshots (ownershipState=2, callback entered/held before the trampoline, teardown not returned, claim never granted) strictly between OWNERSHIP_TEARDOWN_WON and HOST_OWN_DESTROY_CHILD, and OWN_CALLBACK_GC_OBSERVED gcCompleted=1 strictly between the callback release and OWNERSHIP_RESUME_REFUSED_CLOSED, with RESULT gc fields bound to the observed delta; own-teardown/gc-own-resume/gc/after traces rejected under gc-own-teardown and gc-own-teardown traces rejected under own-teardown/gc-own-resume -- acceptance therefore cannot be an artifact of the step36 no-GC teardown win, the step59 callback-wins GC interval, a GC before the callback entered, or a GC after teardown completed.\\n""")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted runner pre={pre} post={sha(P)} size={os.path.getsize(P)}")
