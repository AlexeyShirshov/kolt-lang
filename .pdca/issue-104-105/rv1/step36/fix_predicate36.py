#!/usr/bin/env python3
"""Fix after runner attempt 1 (runtime runs passed; only own predicate
receipts failed):
1) predicate own-resume seq logic: bridge assigns the wait seq at
   wait_resume_done ENTRY, so WAIT_RETURNED carries the same seq as
   WAIT_ENTER; require acq<held<wait_enter<release, wait_returned
   seq == wait_enter seq, and stdout order release<wait_returned
   (already pairwise-checked).
2) host: split the shared outcome-wait print so own-teardown prints
   HOST_OWN_OUTCOME_WAIT instead of the late-mode marker.
Predicate additionally requires exactly one HOST_OWN_OUTCOME_WAIT in
own-teardown traces. Candidate protocol (bridge/compiler) unchanged.
"""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
def patch(rel, old, new):
    p=os.path.join(STEP,rel)
    t=open(p,encoding="utf-8").read()
    assert t.count(old)==1, (rel, t.count(old), old[:160])
    open(p,"w",encoding="utf-8").write(t.replace(old,new,1))
    print(f"patched {rel}")
patch("own_predicate36.py",
    '    if any(v is None for v in seqs) or seqs != sorted(seqs) or len(set(seqs)) != 5:\n        reasons.append(f"ownership seq order violated acq/held/wait_enter/release/wait_returned={seqs} (teardown must enter and wait while held, and return only after release)")',
    '    if any(v is None for v in seqs) or not (seqs[0] < seqs[1] < seqs[2] < seqs[3]) or seqs[4] != seqs[2]:\n        reasons.append(f"ownership seq order violated acq/held/wait_enter/release/wait_returned={seqs} (bridge assigns the wait seq at wait entry, so wait_returned carries the wait_enter seq; teardown must enter and wait while held, and return only after release, which the stdout index order below also checks)")')
patch("own_predicate36.py",
    '    obs = exactly("HOST_OWN_OBSERVED", 1)',
    '    ow = exactly("HOST_OWN_OUTCOME_WAIT", 1)\n    if fld(ow, "signaled") != "True" or fld(ow, "trampolineResult") != RETIRED:\n        reasons.append("HOST_OWN_OUTCOME_WAIT does not prove the refused continuation completed the trampoline call")\n    obs = exactly("HOST_OWN_OBSERVED", 1)')
patch("host/Program.cs",
    '                signaled = _lateEvent.Wait(TimeSpan.FromSeconds(15));\n                Console.WriteLine($"HOST_LATE_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}");',
    '                signaled = _lateEvent.Wait(TimeSpan.FromSeconds(15));\n                Console.WriteLine(lateMode\n                    ? $"HOST_LATE_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}"\n                    : $"HOST_OWN_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}");')
print("fix applied")
