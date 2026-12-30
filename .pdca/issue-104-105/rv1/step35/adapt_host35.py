#!/usr/bin/env python3
"""Adapt pristine step34 host (sha256 3a633d03...e8421) into step35 host:
adds mode=gc. After the proven yield ack and 3 pending loop dispatches,
on loop-owner A while the SAME Task is still WaitingForActivation:
snapshot task/handle/frame identity, allocate unreachable garbage,
capture GC.CollectionCount(0/1/2)+GetTotalMemory(false), run ONE forced
blocking compacting generation-2 GC.Collect + WaitForPendingFinalizers,
then re-observe (counts increased, same Task object pending, rooted
handle alive in Table/GCHandle, child/parent frames not done, token
fields zero) BEFORE any completion. Only then the shared success gate
completes the same Task (CompletePending(35)); the direct CLR
continuation -> native trampoline resumes the same frame exactly once
(claim/resume_count=1, seed+35) and the existing generic cleanup destroys
frames, releases token/handle exactly once and refuses retired probes.
No step34 mode logic is changed; gc fields are added to RESULT (0 when
not gc mode) and CLR_CONTINUATION_IDENTITY gains sameAsGcSnapshot."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step35/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
assert sha(P)=="3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421", sha(P)
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:200]
    t=t.replace(old,new,cnt)

# header comment: prepend gc description before closing of late comment
rep("""// // In every mode the resume segment extracts the result of the same""",
"""//   gc (step 35): same ack-first pending ordering as after, but between
//           the proven yield acknowledgement / loop dispatches and the
//           completion gate, loop-owner A runs ONE forced blocking
//           compacting generation-2 collection while the SAME task is
//           still WaitingForActivation: unreachable garbage is allocated,
//           GC.CollectionCount(0/1/2) and GetTotalMemory(false) are read
//           before and after GC.Collect(2, Forced, blocking:true,
//           compacting:true) + WaitForPendingFinalizers, and the same
//           Task object (still pending), the opaque rooted handle
//           (Table entry + allocated GCHandle, liveRoots=1) and the
//           suspended child/parent frames (not done, token claim=0)
//           are re-observed after the collection completed and before
//           any gate/result/cleanup. Only then the SAME task completes
//           (CompletePending(35)) and the direct CLR continuation ->
//           native trampoline resumes the same frame exactly once with
//           the preserved seed (seed+35); generic cleanup then releases
//           frames/token/handle exactly once and refuses retired probes.
//           No overlap/ABA/migration/general-GC-stress claim is made.
// // In every mode the resume segment extracts the result of the same""")

rep("""    private static Task _lateAntecedent;
    private static Task<int> _lateTaskObj;""",
"""    private static Task _lateAntecedent;
    private static Task<int> _lateTaskObj;
    private static Task<int> _gcTaskObj;""")

rep("""        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel" || m == "late";""",
"""        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel" || m == "late" || m == "gc";""")

rep("""            $"antecedentTaskObjectId={t.Id} sameAsLateSnapshot={object.ReferenceEquals(t, _lateTaskObj)} " +""",
"""            $"antecedentTaskObjectId={t.Id} sameAsLateSnapshot={object.ReferenceEquals(t, _lateTaskObj)} sameAsGcSnapshot={object.ReferenceEquals(t, _gcTaskObj)} " +""")

rep("""    private static int ReleaseHandle(long id)""",
"""    private static long AllocateGcGarbage()
    {
        long total = 0;
        byte[] chunk = null;
        for (int i = 0; i < 128; i++)
        {
            chunk = new byte[65536];
            chunk[0] = (byte)i;
            total += chunk.Length;
        }
        GC.KeepAlive(chunk);
        return total;
    }

    private static int ReleaseHandle(long id)""")

rep("""            Console.Error.WriteLine("usage: Host <cancel|fault|after|race-success|race-cancel|late|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""",
"""            Console.Error.WriteLine("usage: Host <cancel|fault|after|race-success|race-cancel|late|gc|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""")

rep("""            if (mode == "cancel" || mode == "fault" || mode == "after" || mode == "race-success" || mode == "race-cancel" || mode == "late")""",
"""            if (mode == "cancel" || mode == "fault" || mode == "after" || mode == "race-success" || mode == "race-cancel" || mode == "late" || mode == "gc")""")

rep("""            bool lateMode = mode == "late";""",
"""            bool lateMode = mode == "late";
            bool gcMode = mode == "gc";
            int gcCompletedFlag = 0;
            int gcGen0Delta = 0;
            int gcGen1Delta = 0;
            int gcGen2Delta = 0;
            long gcGen2BeforeCollect = -1;
            long gcGen2AfterCollect = -1;""")

gc_block=r"""            else if (gcMode)
            {
                // Step 35 forced-GC lifetime interval: the SAME task is
                // still WaitingForActivation, control was confirmed yielded
                // (HOST_ACK_RETURN acked=1), and NO gate/result/cleanup has
                // run yet. A forced blocking compacting gen2 collection
                // must actually COMPLETE here (CollectionCount rises,
                // Collect returns only when finished) while the same task
                // stays pending and the rooted handle/suspended frames
                // stay valid; only afterwards does the shared success
                // gate below complete the same task.
                _gcTaskObj = Reader.LastTask;
                int gcTaskObjectId = _gcTaskObj != null ? _gcTaskObj.Id : -1;
                bool gcRootAllocated = false;
                if (handle != 0 && Table.TryGetValue(handle, out Entry gcEntry))
                {
                    gcRootAllocated = gcEntry.Root.IsAllocated;
                }
                int gc0Before = GC.CollectionCount(0);
                int gc1Before = GC.CollectionCount(1);
                int gc2Before = GC.CollectionCount(2);
                long gcMemBefore = GC.GetTotalMemory(false);
                Console.WriteLine($"HOST_GC_BEGIN handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={gcTaskObjectId} taskStatusBefore={QueryStatus(handle)} invocationId={Reader.LastInvocationId} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} bridgeReleaseBefore={bridgeReleaseCalls()} bridgeResultBefore={bridgeResultCalls()} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenReleaseBefore={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} rootAllocated={gcRootAllocated} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} gen0Before={gc0Before} gen1Before={gc1Before} gen2Before={gc2Before} totalMemoryBefore={gcMemBefore} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0 && _continuationEnterCount == 0 && object.ReferenceEquals(_gcTaskObj, Reader.LastTask) && gcTaskObjectId > 0 && Table.Count == 1 && gcRootAllocated && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl,
                    $"gc begin pre-state status/acked/outcome/claim/resumeCount/bridgeRelease/bridgeResult/continuationEnter/taskObjectId/liveRoots/rootAllocated/childDone/parentDone={QueryStatus(handle)}/{tokenAcked(token)}/{tokenOutcome(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()}/{_continuationEnterCount}/{gcTaskObjectId}/{Table.Count}/{gcRootAllocated}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)} expected=WaitingForActivation/1/0/0/0/0/0/0/>0/1/True/0/0 (race-free ordered interval start: genuinely yielded pending operation, rooted handle and suspended frames valid, nothing claimed/released/resumed before GC)");
                long gcGarbageBytes = AllocateGcGarbage();
                int gc0BeforeCollect = GC.CollectionCount(0);
                int gc1BeforeCollect = GC.CollectionCount(1);
                int gc2BeforeCollect = GC.CollectionCount(2);
                long gcMemBeforeCollect = GC.GetTotalMemory(false);
                Console.WriteLine($"HOST_GC_GARBAGE_ALLOCATED handle={handle} token={Ptr(token)} garbageBytes={gcGarbageBytes} taskStatus={QueryStatus(handle)} continuationEnter={_continuationEnterCount} gen0BeforeCollect={gc0BeforeCollect} gen1BeforeCollect={gc1BeforeCollect} gen2BeforeCollect={gc2BeforeCollect} totalMemoryBeforeCollect={gcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_GC_FORCING handle={handle} token={Ptr(token)} generation=2 mode=Forced blocking=True compacting=True taskStatusBeforeCollect={QueryStatus(handle)} gen2BeforeCollect={gc2BeforeCollect} totalMemoryBeforeCollect={gcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                GC.Collect(2, GCCollectionMode.Forced, true, true);
                GC.WaitForPendingFinalizers();
                int gc0After = GC.CollectionCount(0);
                int gc1After = GC.CollectionCount(1);
                int gc2After = GC.CollectionCount(2);
                long gcMemAfter = GC.GetTotalMemory(false);
                gcCompletedFlag = 1;
                gcGen0Delta = gc0After - gc0BeforeCollect;
                gcGen1Delta = gc1After - gc1BeforeCollect;
                gcGen2Delta = gc2After - gc2BeforeCollect;
                gcGen2BeforeCollect = gc2BeforeCollect;
                gcGen2AfterCollect = gc2After;
                bool gcRootAllocatedAfter = false;
                if (handle != 0 && Table.TryGetValue(handle, out Entry gcEntryAfter))
                {
                    gcRootAllocatedAfter = gcEntryAfter.Root.IsAllocated;
                }
                Console.WriteLine($"HOST_GC_COLLECT_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={gcTaskObjectId} taskStatusAfterGc={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} rootAllocated={gcRootAllocatedAfter} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} tokenDone={tokenDone(token)} outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} gen0BeforeCollect={gc0BeforeCollect} gen1BeforeCollect={gc1BeforeCollect} gen2BeforeCollect={gc2BeforeCollect} gen0After={gc0After} gen1After={gc1After} gen2After={gc2After} gen0Delta={gcGen0Delta} gen1Delta={gcGen1Delta} gen2Delta={gcGen2Delta} totalMemoryBeforeCollect={gcMemBeforeCollect} totalMemoryAfter={gcMemAfter} gcCompleted={gcCompletedFlag} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(gcGen2Delta >= 1,
                    $"gc completed collection gen2Delta={gcGen2Delta} (beforeCollect={gc2BeforeCollect} after={gc2After}) expected>=1 (a generation-2 collection actually occurred and finished inside the suspension interval; GC.CollectionCount is documented to report collections since process start, and blocking Forced Collect returns when finished -- a source call alone or a collection outside the interval would not move this count here)");
                Expect(QueryStatus(handle) == "WaitingForActivation" && object.ReferenceEquals(_gcTaskObj, Reader.LastTask) && Table.Count == 1 && gcRootAllocatedAfter && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 1 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && _continuationEnterCount == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                    $"gc after-collect retention status/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/outcome/acked/claim/resumeCount/continuationEnter/bridgeRelease/bridgeResult={QueryStatus(handle)}/{object.ReferenceEquals(_gcTaskObj, Reader.LastTask)}/{Table.Count}/{gcRootAllocatedAfter}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenOutcome(token)}/{tokenAcked(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{_continuationEnterCount}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=WaitingForActivation/True/1/True/0/0/0/True/0/0/1/0/0/0/0/0 (same Task still pending, opaque rooted handle and suspended frame still valid after the completed collection, gate/result/cleanup not yet run)");
                Console.WriteLine($"HOST_GC_COMPLETE_CONFIRMED handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} liveRoots={Table.Count} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_GC_COMPLETING_GATE handle={handle} token={Ptr(token)} taskObjectId={gcTaskObjectId} taskStatusBefore={QueryStatus(handle)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(35);
#endif
                Console.WriteLine($"HOST_GC_GATE_COMPLETED handle={handle} token={Ptr(token)} completeRet={cret} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} gcCompleted={gcCompletedFlag} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && object.ReferenceEquals(_gcTaskObj, Reader.LastTask),
                    $"gc completion ret/sameObject={cret}/{object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} expected=1/True (the SAME Task terminally completes only after the completed collection; this TrySetResult invokes the earlier registered continuation)");
            }
"""
rep("""            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");""",
gc_block+"""            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");""")

# RESULT line: append gc fields (generic branch only)
rep("""raceSuccessOsTid={_raceSuccessOsTid} raceCancelOsTid={_raceCancelOsTid} raceSuccessRet={_raceSuccessRet} raceCancelRet={_raceCancelRet}");""" if False else """raceSuccessRet={_raceSuccessRet} raceCancelRet={_raceCancelRet} raceSuccessOsTid={_raceSuccessOsTid} raceCancelOsTid={_raceCancelOsTid}");""",
"""raceSuccessRet={_raceSuccessRet} raceCancelRet={_raceCancelRet} raceSuccessOsTid={_raceSuccessOsTid} raceCancelOsTid={_raceCancelOsTid} gcCompleted={gcCompletedFlag} gcGen0Delta={gcGen0Delta} gcGen1Delta={gcGen1Delta} gcGen2Delta={gcGen2Delta} gcGen2BeforeCollect={gcGen2BeforeCollect} gcGen2AfterCollect={gcGen2AfterCollect}");""")

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"adapted host sha256={sha(P)}")
