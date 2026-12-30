#!/usr/bin/env python3
"""Adapt step36 host -> step59 host: add gc-own-resume mode (callback-wins
overlap with a forced gen2 GC by loop-owner A while the callback is held
inside the resumed frame and teardown waits in the bridge gate). Compiler/
bridge byte-identical to accepted step36; only host orchestration changes."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# 1 header comment
rep("// // In every mode the resume segment extracts the result of the same",
"""//   gc-own-resume (step 59): the own-resume ordering of step 36 plus ONE
//           forced blocking compacting generation-2 collection by loop
//           owner A INSIDE the genuine overlap interval: the actual CLR
//           continuation has acquired bridge ownership (RESUME_HELD) and
//           is held inside the resumed frame (OWN_RESUME_INSIDE, gated
//           on _gcOverlapRelease instead of the teardown-waiting event)
//           while the teardown attempt has been told RESUME_HELD and is
//           waiting on the bridge condition (neither attempt returned).
//           A then allocates unreachable garbage and runs
//           GC.Collect(2, Forced, blocking:true, compacting:true) +
//           WaitForPendingFinalizers; CollectionCount(2) must actually
//           rise while ownership stays HELD, the callback remains inside
//           (continuationAfter=0), teardown has not returned, and the
//           same Task/rooted handle/token/frame stay valid (claim=1,
//           frames not done, roots live). Only then A releases the
//           callback: exactly one direct resume of the same frame
//           returns seed+35, generated release HELD->DONE wakes
//           teardown, teardown joins deferred, and loop-owner cleanup
//           destroys/releases exactly once. Only the callback-wins
//           ordering is claimed; no teardown-wins-under-GC, ABA,
//           simultaneous resume/destroy, or migration claim.
// // In every mode the resume segment extracts the result of the same""")
# 2 fields
rep("    private static bool _ownTeardownJoined;\n",
"""    private static bool _ownTeardownJoined;
    // Step 59: loop-owner A releases the held callback only after the
    // forced GC completed inside the callback/teardown overlap; the
    // teardown-returned flag and overlap GC observation are read by
    // the callback thread and by A after the resume.
    private static ManualResetEventSlim _gcOverlapRelease;
    private static int _ownTeardownReturned;
    private static int _overlapGcCompleted;
    private static int _overlapGcGen2Delta = -1;
""")
# 3 pending mode list
rep('|| m == "own-resume" || m == "own-teardown";',
    '|| m == "own-resume" || m == "own-teardown" || m == "gc-own-resume";')
# 4 usage
rep("late|gc|own-resume|own-teardown|fastcompleted",
    "late|gc|own-resume|own-teardown|gc-own-resume|fastcompleted")
# 5 callback gate
rep('        if (_mode == "own-resume")',
    '        if (_mode == "own-resume" || _mode == "gc-own-resume")')
rep("""            bool ownTdWaiting = _ownTeardownWaiting != null
                && _ownTeardownWaiting.Wait(TimeSpan.FromSeconds(20));""",
"""            bool ownTdWaiting = _mode == "gc-own-resume"
                ? (_gcOverlapRelease != null && _gcOverlapRelease.Wait(TimeSpan.FromSeconds(20)))
                : (_ownTeardownWaiting != null
                && _ownTeardownWaiting.Wait(TimeSpan.FromSeconds(20)));""")
rep('''                $"teardownWaitingSignaled={ownTdWaiting} isCanceled={canceled} thread={ThreadId} osTid={OsTid()}");''',
    '''                $"teardownWaitingSignaled={ownTdWaiting} gcOverlapCompleted={_overlapGcCompleted} gcGen2Delta={_overlapGcGen2Delta} isCanceled={canceled} thread={ThreadId} osTid={OsTid()}");''')
# 6 event init
rep('            if (mode == "own-resume" || mode == "own-teardown")',
    '            if (mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume")')
rep("                _ownTeardownComplete = new ManualResetEventSlim(false);\n",
    "                _ownTeardownComplete = new ManualResetEventSlim(false);\n                _gcOverlapRelease = new ManualResetEventSlim(false);\n")
# 7 continuationEnter pre-gate list
rep('mode == "late" || mode == "gc" || mode == "own-resume" || mode == "own-teardown")',
    'mode == "late" || mode == "gc" || mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume")')
# 8 bools
rep("""            bool ownResumeMode = mode == "own-resume";
            bool ownTeardownMode = mode == "own-teardown";""",
"""            bool gcOverlapMode = mode == "gc-own-resume";
            bool ownResumeMode = mode == "own-resume" || gcOverlapMode;
            bool ownTeardownMode = mode == "own-teardown";""")
# 9 teardown returned flag
rep("                        int waitRet = closeRet == 2 ? _ownershipWaitFn(token) : 0;",
    "                        int waitRet = closeRet == 2 ? _ownershipWaitFn(token) : 0;\n                        _ownTeardownReturned = 1;")
# 10 GC block after own gate completed, before ownTeardownMode branch
anchor = """                Expect(cret == 1 && _ownTaskObj.Status == TaskStatus.RanToCompletion && object.ReferenceEquals(_ownTaskObj, Reader.LastTask),
                    $"own completion ret/status/sameObject={cret}/{_ownTaskObj.Status}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} expected=1/RanToCompletion/True (the SAME Task terminally completes after the confirmed yield and after the teardown attempt entered; this TrySetResult invokes the earlier registered continuation into the ownership protocol)");
                if (ownTeardownMode)"""
gcblock = """                Expect(cret == 1 && _ownTaskObj.Status == TaskStatus.RanToCompletion && object.ReferenceEquals(_ownTaskObj, Reader.LastTask),
                    $"own completion ret/status/sameObject={cret}/{_ownTaskObj.Status}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} expected=1/RanToCompletion/True (the SAME Task terminally completes after the confirmed yield and after the teardown attempt entered; this TrySetResult invokes the earlier registered continuation into the ownership protocol)");
                if (gcOverlapMode)
                {
                    // Step 59 forced-GC overlap interval: the actual CLR
                    // continuation is inside the resumed frame holding
                    // bridge ownership RESUME_HELD (gated on
                    // _gcOverlapRelease) and the teardown attempt has
                    // been told RESUME_HELD and is waiting on the bridge
                    // condition. Loop owner A now runs ONE forced
                    // blocking compacting gen2 collection; its
                    // CollectionCount(2) must actually rise here while
                    // neither attempt has returned and the same
                    // Task/token/frame/root stay valid. Only afterwards
                    // is the callback released to the single resume.
                    bool overlapCallbackInside = _ownCallbackInside != null && _ownCallbackInside.Wait(TimeSpan.FromSeconds(20));
                    bool overlapTeardownWaiting = _ownTeardownWaiting != null && _ownTeardownWaiting.Wait(TimeSpan.FromSeconds(20));
                    bool overlapRootAllocated = false;
                    if (handle != 0 && Table.TryGetValue(handle, out Entry overlapEntry))
                    {
                        overlapRootAllocated = overlapEntry.Root.IsAllocated;
                    }
                    Console.WriteLine($"HOST_GCOVERLAP_OBSERVED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} callbackInsideSignaled={overlapCallbackInside} teardownWaitingSignaled={overlapTeardownWaiting} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} ownershipState={_ownershipStateFn(token)} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} liveRoots={Table.Count} rootAllocated={overlapRootAllocated} releaseCount={_releaseCount} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} tokenDone={tokenDone(token)} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOwnerOsTid={callingOsTid} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(overlapCallbackInside && overlapTeardownWaiting && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _ownershipStateFn(token) == 1 && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && overlapRootAllocated && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 1 && tokenResumeCount(token) == 1 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                        $"gc-overlap observed callbackInside/teardownWaiting/teardownReturned/teardownAlive/ownershipState/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={overlapCallbackInside}/{overlapTeardownWaiting}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_ownershipStateFn(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{overlapRootAllocated}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=True/True/0/True/1/1/0/RanToCompletion/True/1/True/0/0/0/True/0/1/1/0/0 (both attempts are inside ONE operation protocol with genuinely overlapping intervals on distinct OS threads: the callback holds RESUME_HELD inside the frame, teardown close was told HELD and waits, neither attempt returned, and the same Task/token/root/frame are still valid — this distinguishes the interval from GC before the callback (continuationEnter=0), GC after cleanup (roots released), or two sequential attempts)");
                    long overlapGarbageBytes = AllocateGcGarbage();
                    int overlapGc0BeforeCollect = GC.CollectionCount(0);
                    int overlapGc1BeforeCollect = GC.CollectionCount(1);
                    int overlapGc2BeforeCollect = GC.CollectionCount(2);
                    long overlapGcMemBeforeCollect = GC.GetTotalMemory(false);
                    Console.WriteLine($"HOST_GCOVERLAP_GARBAGE_ALLOCATED handle={handle} token={Ptr(token)} garbageBytes={overlapGarbageBytes} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen0BeforeCollect={overlapGc0BeforeCollect} gen1BeforeCollect={overlapGc1BeforeCollect} gen2BeforeCollect={overlapGc2BeforeCollect} totalMemoryBeforeCollect={overlapGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Console.WriteLine($"HOST_GCOVERLAP_FORCING handle={handle} token={Ptr(token)} generation=2 mode=Forced blocking=True compacting=True ownershipState={_ownershipStateFn(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen2BeforeCollect={overlapGc2BeforeCollect} totalMemoryBeforeCollect={overlapGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    GC.Collect(2, GCCollectionMode.Forced, true, true);
                    GC.WaitForPendingFinalizers();
                    int overlapGc0After = GC.CollectionCount(0);
                    int overlapGc1After = GC.CollectionCount(1);
                    int overlapGc2After = GC.CollectionCount(2);
                    long overlapGcMemAfter = GC.GetTotalMemory(false);
                    gcCompletedFlag = 1;
                    gcGen0Delta = overlapGc0After - overlapGc0BeforeCollect;
                    gcGen1Delta = overlapGc1After - overlapGc1BeforeCollect;
                    gcGen2Delta = overlapGc2After - overlapGc2BeforeCollect;
                    gcGen2BeforeCollect = overlapGc2BeforeCollect;
                    gcGen2AfterCollect = overlapGc2After;
                    _overlapGcCompleted = 1;
                    _overlapGcGen2Delta = gcGen2Delta;
                    bool overlapRootAllocatedAfter = false;
                    if (handle != 0 && Table.TryGetValue(handle, out Entry overlapEntryAfter))
                    {
                        overlapRootAllocatedAfter = overlapEntryAfter.Root.IsAllocated;
                    }
                    Console.WriteLine($"HOST_GCOVERLAP_COLLECT_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} ownershipState={_ownershipStateFn(token)} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} taskStatusAfterGc={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} liveRoots={Table.Count} releaseCount={_releaseCount} rootAllocated={overlapRootAllocatedAfter} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} tokenDone={tokenDone(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} gen0BeforeCollect={overlapGc0BeforeCollect} gen1BeforeCollect={overlapGc1BeforeCollect} gen2BeforeCollect={overlapGc2BeforeCollect} gen0After={overlapGc0After} gen1After={overlapGc1After} gen2After={overlapGc2After} gen0Delta={gcGen0Delta} gen1Delta={gcGen1Delta} gen2Delta={gcGen2Delta} totalMemoryBeforeCollect={overlapGcMemBeforeCollect} totalMemoryAfter={overlapGcMemAfter} gcCompleted={gcCompletedFlag} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(gcGen2Delta >= 1,
                        $"gc-overlap completed collection gen2Delta={gcGen2Delta} (beforeCollect={overlapGc2BeforeCollect} after={overlapGc2After}) expected>=1 (a generation-2 collection actually occurred and finished INSIDE the callback/teardown overlap interval; GC.CollectionCount reports collections of that generation since process start and the blocking Forced Collect returns when finished — a source call alone, a collection before the callback began, or one after cleanup would not move this count between the two overlap snapshots)");
                    Expect(_ownershipStateFn(token) == 1 && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && overlapRootAllocatedAfter && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 1 && tokenResumeCount(token) == 1 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                        $"gc-overlap after-collect retention ownershipState/teardownReturned/teardownAlive/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={_ownershipStateFn(token)}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{overlapRootAllocatedAfter}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=1/0/True/1/0/RanToCompletion/True/1/True/0/0/0/True/0/1/1/0/0 (the completed collection happened while the callback still held the frame and teardown still waited; the same Task/token/rooted handle/suspended-in-resume frame remain valid and no cleanup/result has run yet — destruction was not yet permissible)");
                    Console.WriteLine($"HOST_GCOVERLAP_CONFIRMED handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    _gcOverlapRelease?.Set();
                }
                if (ownTeardownMode)"""
rep(anchor, gcblock)
# 11 joined print fields + gc expect
rep("ownershipState={ownStateAfterResume} continuationEnter=",
    "mode={mode} gcCompleted={gcCompletedFlag} gcGen2Delta={gcGen2Delta} ownershipState={ownStateAfterResume} continuationEnter=")
rep("""                Expect(ownJoined && _ownTeardownRet == 2 && ownStateAfterResume == 3 && _continuationEnterCount == 1 && _continuationAfterCount == 1,
                    $"own-resume teardown joined/closeRet/ownershipState/continuation counts={ownJoined}/{_ownTeardownRet}/{ownStateAfterResume}/{_continuationEnterCount}/{_continuationAfterCount} expected=True/2/3/1/1 (teardown close was told RESUME_HELD, waited on the bridge condition until the generated claimed resume released ownership (DONE), and joined before loop-owner cleanup destroys anything)");""",
"""                Expect(ownJoined && _ownTeardownRet == 2 && ownStateAfterResume == 3 && _continuationEnterCount == 1 && _continuationAfterCount == 1,
                    $"own-resume teardown joined/closeRet/ownershipState/continuation counts={ownJoined}/{_ownTeardownRet}/{ownStateAfterResume}/{_continuationEnterCount}/{_continuationAfterCount} expected=True/2/3/1/1 (teardown close was told RESUME_HELD, waited on the bridge condition until the generated claimed resume released ownership (DONE), and joined before loop-owner cleanup destroys anything)");
                if (gcOverlapMode)
                {
                    Expect(gcCompletedFlag == 1 && gcGen2Delta >= 1 && _ownTeardownReturned == 1,
                        $"gc-overlap teardown joined after GC-inside-overlap callback-wins resume gcCompleted/gcGen2Delta/teardownReturned={gcCompletedFlag}/{gcGen2Delta}/{_ownTeardownReturned} expected=1/>=1/1 (the forced collection completed inside the overlap before the single resume released ownership DONE; teardown returned only after that release and joined before loop-owner cleanup, publishing no second outcome)");
                }""")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted host pre={pre} post={sha(P)} size={os.path.getsize(P)}")
