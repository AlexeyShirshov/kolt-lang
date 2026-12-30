#!/usr/bin/env python3
"""Adapt step59 (n=2) host -> step60 host: add gc-own-teardown mode
(teardown-wins overlap with a forced gen2 GC by loop-owner A after teardown
closed the resume right (OPEN->TEARDOWN_CLOSED) and before A destroys/
releases and before the held callback is released to its refusal).
Compiler/bridge byte-identical to accepted step36/59; only host
orchestration changes. No new .NET APIs (GC calls reused verbatim from
accepted step35/59 host; semantics reconfirmed via Context7 before coding)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step60/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# 1 header comment
rep("""//           ordering is claimed; no teardown-wins-under-GC, ABA,
//           simultaneous resume/destroy, or migration claim.
// // In every mode the resume segment extracts the result of the same""",
"""//           ordering is claimed; no teardown-wins-under-GC, ABA,
//           simultaneous resume/destroy, or migration claim.
//   gc-own-teardown (step 60): the own-teardown ordering of step 36 plus
//           ONE forced blocking compacting generation-2 collection by
//           loop owner A INSIDE the genuine overlap interval, after the
//           teardown attempt has closed the resume right in the bridge
//           gate (OPEN->TEARDOWN_CLOSED, ret=1) while the actual CLR
//           continuation attempt is already entered and held BEFORE the
//           trampoline (neither attempt returned): A snapshots both
//           attempts (ownershipState=2, continuationEnter=1,
//           continuationAfter=0, teardownReturned=0, roots live, claim=0),
//           allocates unreachable garbage and runs
//           GC.Collect(2, Forced, blocking:true, compacting:true) +
//           WaitForPendingFinalizers; CollectionCount(2) must actually
//           rise here. Only afterwards does A destroy/release exactly
//           once (per-resource last uses are the GC retention snapshots;
//           after token release only pointer-value bridge queries remain
//           and the TEARDOWN_CLOSED control record persists by pointer
//           value separately from the freed token/frames) and only then
//           release the continuation, whose trampoline entry is refused
//           by the ownership gate (stage 12, INT_MIN) before any access
//           to the closed state: no resume, no extraction, no second
//           outcome, no repeat destroy, one documented closure outcome
//           (result=none_closed). Only the teardown-wins ordering under
//           forced GC is claimed; no callback-wins-under-GC extension,
//           ABA, general registry thread safety, arbitrary GC orderings,
//           simultaneous resume/destroy, or migration claim.
// // In every mode the resume segment extracts the result of the same""")
# 2 pending mode list
rep('|| m == "own-resume" || m == "own-teardown" || m == "gc-own-resume";',
    '|| m == "own-resume" || m == "own-teardown" || m == "gc-own-resume" || m == "gc-own-teardown";')
# 3 usage
rep("late|gc|own-resume|own-teardown|gc-own-resume|fastcompleted",
    "late|gc|own-resume|own-teardown|gc-own-resume|gc-own-teardown|fastcompleted")
# 4 continuation hold-before-trampoline condition + GC observed line
rep('            if (_mode == "own-teardown")',
    '            if (_mode == "own-teardown" || _mode == "gc-own-teardown")')
rep("""                Console.WriteLine(
                    $"OWN_CALLBACK_ATTEMPT_RELEASED handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"teardownCompleteSignaled={ownTdComplete} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();""",
"""                Console.WriteLine(
                    $"OWN_CALLBACK_ATTEMPT_RELEASED handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"teardownCompleteSignaled={ownTdComplete} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                if (_mode == "gc-own-teardown")
                {
                    // Step 60: the actual callback delivery observes, on
                    // the callback thread and before the trampoline, that
                    // the forced GC already completed inside the overlap
                    // (after the teardown close, before destroys and
                    // before this release) — distinguishing the safe
                    // refusal from an absent callback or a timeout.
                    Console.WriteLine(
                        $"OWN_CALLBACK_GC_OBSERVED handle={id} taskId={taskId} token={Ptr(token)} " +
                        $"teardownCompleteSignaled={ownTdComplete} gcCompleted={_overlapGcCompleted} gcGen2Delta={_overlapGcGen2Delta} beforeTrampoline=True thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                }""")
# 5 event init
rep('            if (mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume")',
    '            if (mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume" || mode == "gc-own-teardown")')
# 6 continuationEnter pre-gate list
rep('mode == "late" || mode == "gc" || mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume")',
    'mode == "late" || mode == "gc" || mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume" || mode == "gc-own-teardown")')
# 7 bools
rep("""            bool gcOverlapMode = mode == "gc-own-resume";
            bool ownResumeMode = mode == "own-resume" || gcOverlapMode;
            bool ownTeardownMode = mode == "own-teardown";""",
"""            bool gcOverlapMode = mode == "gc-own-resume";
            bool gcTeardownMode = mode == "gc-own-teardown";
            bool ownResumeMode = mode == "own-resume" || gcOverlapMode;
            bool ownTeardownMode = mode == "own-teardown" || gcTeardownMode;""")
# 8 teardown-returned flag in teardown-wins thread branch (before ATTEMPT_RETURN)
rep("""                        bool complete = _ownTeardownComplete != null && _ownTeardownComplete.Wait(TimeSpan.FromSeconds(20));
                        Console.WriteLine($"OWN_TEARDOWN_ATTEMPT_RETURN""",
"""                        bool complete = _ownTeardownComplete != null && _ownTeardownComplete.Wait(TimeSpan.FromSeconds(20));
                        _ownTeardownReturned = 1;
                        Console.WriteLine($"OWN_TEARDOWN_ATTEMPT_RETURN""")
# 9 forced-GC block after won observed, before destroys (gc-own-teardown only)
anchor = """                    Expect(ownWon && _ownTeardownRet == 1 && ownOwnershipStateAtTeardown == 2 && _continuationEnterCount == 1,
                        $"own teardown-won signaled/closeRet/ownershipState/continuationEnter={ownWon}/{_ownTeardownRet}/{ownOwnershipStateAtTeardown}/{_continuationEnterCount} expected=True/1/2/1 (teardown closed the resume right in the bridge gate while the actual continuation attempt was already entered (enter count 1) and held before the trampoline)");
                    coroDestroy(childHdl); ownDestroyCount++;"""
gcblock = """                    Expect(ownWon && _ownTeardownRet == 1 && ownOwnershipStateAtTeardown == 2 && _continuationEnterCount == 1,
                        $"own teardown-won signaled/closeRet/ownershipState/continuationEnter={ownWon}/{_ownTeardownRet}/{ownOwnershipStateAtTeardown}/{_continuationEnterCount} expected=True/1/2/1 (teardown closed the resume right in the bridge gate while the actual continuation attempt was already entered (enter count 1) and held before the trampoline)");
                    if (gcTeardownMode)
                    {
                        // Step 60 forced-GC teardown-wins interval: the
                        // teardown attempt has WON the bridge ownership
                        // gate (OPEN->TEARDOWN_CLOSED ret=1, state=2) and
                        // waits for teardown-complete; the actual CLR
                        // continuation attempt is already entered and held
                        // BEFORE the trampoline (continuationAfter=0).
                        // Neither attempt has returned. Loop owner A now
                        // runs ONE forced blocking compacting gen2
                        // collection; its CollectionCount(2) must actually
                        // rise here while the same Task/token/frame/root
                        // stay valid (claim=0, never granted) and before
                        // any destroy/release below. The retention
                        // snapshots in this block are the last
                        // dereferences of token/frames/rooted handle by
                        // every participant: after the token release
                        // below, only pointer-value bridge queries
                        // (ownershipState/retiredClaim) are used, and the
                        // TEARDOWN_CLOSED control record persists by
                        // pointer value separately from the freed
                        // token/frame allocations.
                        bool tdGcRootAllocated = false;
                        if (handle != 0 && Table.TryGetValue(handle, out Entry tdGcEntry))
                        {
                            tdGcRootAllocated = tdGcEntry.Root.IsAllocated;
                        }
                        Console.WriteLine($"HOST_GCTEARDOWN_OBSERVED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} teardownWonSignaled={ownWon} closeRet={_ownTeardownRet} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} ownershipState={_ownershipStateFn(token)} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} liveRoots={Table.Count} rootAllocated={tdGcRootAllocated} releaseCount={_releaseCount} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} tokenDone={tokenDone(token)} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOwnerOsTid={callingOsTid} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(ownWon && _ownTeardownRet == 1 && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _ownershipStateFn(token) == 2 && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && tdGcRootAllocated && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                            $"gc-teardown observed won/closeRet/teardownReturned/teardownAlive/ownershipState/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={ownWon}/{_ownTeardownRet}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_ownershipStateFn(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{tdGcRootAllocated}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=True/1/0/True/2/1/0/RanToCompletion/True/1/True/0/0/0/True/0/0/0/0/0 (both attempts are inside ONE operation protocol with genuinely overlapping intervals on distinct OS threads: teardown already closed ownership OPEN->CLOSED and has not returned, the actual callback attempt is entered and held before the trampoline and has not been delivered, and the same Task/token/root/frame are still valid — this distinguishes the interval from GC before the callback entered (continuationEnter=0, no close win yet), GC after teardown completed (teardownReturned=1/joined, destroys done) or teardown completed then callback, and two sequential attempts)");
                        long tdGcGarbageBytes = AllocateGcGarbage();
                        int tdGc0BeforeCollect = GC.CollectionCount(0);
                        int tdGc1BeforeCollect = GC.CollectionCount(1);
                        int tdGc2BeforeCollect = GC.CollectionCount(2);
                        long tdGcMemBeforeCollect = GC.GetTotalMemory(false);
                        Console.WriteLine($"HOST_GCTEARDOWN_GARBAGE_ALLOCATED handle={handle} token={Ptr(token)} garbageBytes={tdGcGarbageBytes} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen0BeforeCollect={tdGc0BeforeCollect} gen1BeforeCollect={tdGc1BeforeCollect} gen2BeforeCollect={tdGc2BeforeCollect} totalMemoryBeforeCollect={tdGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Console.WriteLine($"HOST_GCTEARDOWN_FORCING handle={handle} token={Ptr(token)} generation=2 mode=Forced blocking=True compacting=True ownershipState={_ownershipStateFn(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen2BeforeCollect={tdGc2BeforeCollect} totalMemoryBeforeCollect={tdGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        GC.Collect(2, GCCollectionMode.Forced, true, true);
                        GC.WaitForPendingFinalizers();
                        int tdGc0After = GC.CollectionCount(0);
                        int tdGc1After = GC.CollectionCount(1);
                        int tdGc2After = GC.CollectionCount(2);
                        long tdGcMemAfter = GC.GetTotalMemory(false);
                        gcCompletedFlag = 1;
                        gcGen0Delta = tdGc0After - tdGc0BeforeCollect;
                        gcGen1Delta = tdGc1After - tdGc1BeforeCollect;
                        gcGen2Delta = tdGc2After - tdGc2BeforeCollect;
                        gcGen2BeforeCollect = tdGc2BeforeCollect;
                        gcGen2AfterCollect = tdGc2After;
                        _overlapGcCompleted = 1;
                        _overlapGcGen2Delta = gcGen2Delta;
                        bool tdGcRootAllocatedAfter = false;
                        if (handle != 0 && Table.TryGetValue(handle, out Entry tdGcEntryAfter))
                        {
                            tdGcRootAllocatedAfter = tdGcEntryAfter.Root.IsAllocated;
                        }
                        Console.WriteLine($"HOST_GCTEARDOWN_COLLECT_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} ownershipState={_ownershipStateFn(token)} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} taskStatusAfterGc={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} liveRoots={Table.Count} releaseCount={_releaseCount} rootAllocated={tdGcRootAllocatedAfter} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} tokenDone={tokenDone(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} gen0BeforeCollect={tdGc0BeforeCollect} gen1BeforeCollect={tdGc1BeforeCollect} gen2BeforeCollect={tdGc2BeforeCollect} gen0After={tdGc0After} gen1After={tdGc1After} gen2After={tdGc2After} gen0Delta={gcGen0Delta} gen1Delta={gcGen1Delta} gen2Delta={gcGen2Delta} totalMemoryBeforeCollect={tdGcMemBeforeCollect} totalMemoryAfter={tdGcMemAfter} gcCompleted={gcCompletedFlag} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(gcGen2Delta >= 1,
                            $"gc-teardown completed collection gen2Delta={gcGen2Delta} (beforeCollect={tdGc2BeforeCollect} after={tdGc2After}) expected>=1 (a generation-2 collection actually occurred and finished INSIDE the callback/teardown overlap interval, after the teardown close win and before the callback delivery; GC.CollectionCount reports collections of that generation since process start and the blocking Forced Collect returns when finished — a source call alone, a collection before the callback entered/closed, or one after teardown completed/destroys would not move this count between the two overlap snapshots with ownershipState=2 and neither attempt returned)");
                        Expect(_ownershipStateFn(token) == 2 && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && tdGcRootAllocatedAfter && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                            $"gc-teardown after-collect retention ownershipState/teardownReturned/teardownAlive/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={_ownershipStateFn(token)}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{tdGcRootAllocatedAfter}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=2/0/True/1/0/RanToCompletion/True/1/True/0/0/0/True/0/0/0/0/0 (the completed collection happened while teardown held ownership CLOSED and had not returned and the callback still waited before the trampoline; the same Task/token/rooted handle/frame remain valid, claim was never granted, and no destroy/result has run yet)");
                        Console.WriteLine($"HOST_GCTEARDOWN_CONFIRMED handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                    }
                    coroDestroy(childHdl); ownDestroyCount++;"""
rep(anchor, gcblock)
# 10 validation: gc-specific expect + outcome line before RESULT
rep("""                Expect(_continuationOsTid > 0 && _continuationOsTid != callingOsTid && _ownTeardownOsTid > 0 && _ownTeardownOsTid != callingOsTid && _ownTeardownOsTid != _continuationOsTid && _aAliveAtContinuationEnter == 1,
                    $"own-teardown thread osTids continuation/teardown/loop={_continuationOsTid}/{_ownTeardownOsTid}/{callingOsTid} aAliveAtContinuation={_aAliveAtContinuationEnter} expected pairwise distinct/1 (callback and teardown attempts overlapped on distinct OS threads, neither is loop owner A)");""",
"""                Expect(_continuationOsTid > 0 && _continuationOsTid != callingOsTid && _ownTeardownOsTid > 0 && _ownTeardownOsTid != callingOsTid && _ownTeardownOsTid != _continuationOsTid && _aAliveAtContinuationEnter == 1,
                    $"own-teardown thread osTids continuation/teardown/loop={_continuationOsTid}/{_ownTeardownOsTid}/{callingOsTid} aAliveAtContinuation={_aAliveAtContinuationEnter} expected pairwise distinct/1 (callback and teardown attempts overlapped on distinct OS threads, neither is loop owner A)");
                if (gcTeardownMode)
                {
                    Expect(gcCompletedFlag == 1 && gcGen2Delta >= 1 && _ownTeardownReturned == 1 && _continuationAfterCount == 1,
                        $"gc-teardown joined after GC-inside-overlap teardown-wins refusal gcCompleted/gcGen2Delta/teardownReturned/continuationAfter={gcCompletedFlag}/{gcGen2Delta}/{_ownTeardownReturned}/{_continuationAfterCount} expected=1/>=1/1/1 (the forced collection completed inside the overlap after teardown closed the resume right and before destroys; both attempts then ended and were observed before exit — teardown returned and joined, the callback trampoline refused — with no resume, no repeated destroy and no second outcome)");
                    Console.WriteLine($"HOST_GCTEARDOWN_OUTCOME handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gcGen2Delta={gcGen2Delta} gcGen2BeforeCollect={gcGen2BeforeCollect} gcGen2AfterCollect={gcGen2AfterCollect} teardownJoined={ownJoined} closeRet={_ownTeardownRet} ownershipState={ownStateAfter} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} destroys={ownDestroyCount} releaseCount={_releaseCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                }""")
# 11 RESULT line: mode from variable + gc fields (own-teardown regression gains neutral gc fields)
rep("mode=own-teardown result=none_closed", "mode={mode} result=none_closed")
rep("ownTeardownJoined={ownJoined} loopDispatched={dispatched}",
    "ownTeardownJoined={ownJoined} gcCompleted={gcCompletedFlag} gcGen2Delta={gcGen2Delta} gcGen2BeforeCollect={gcGen2BeforeCollect} gcGen2AfterCollect={gcGen2AfterCollect} loopDispatched={dispatched}")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted host pre={pre} post={sha(P)} size={os.path.getsize(P)}")
