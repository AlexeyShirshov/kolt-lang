#!/usr/bin/env python3
"""Step 39 sequential-host patch (recorded, deterministic).
Applies ONLY to host-sequential/Program.cs (a scaffold copy of the
accepted Step 38 canonical host, which itself stays byte-identical
in host/Program.cs). Adds mode=sequential: one process, one bridge
load, one loop-owner thread A, N>128 sequential pending cycles on
the same generated library; per cycle then the predecessor-token
probe during the next live operation; cleanup verification through
bridge live/active counters at every cycle boundary. The managed
Continuation Task list retention is skipped in sequential mode
(the antecedent roots the registration until it runs, and the loop
waits for this cycle's continuation before dropping references).
No new .NET API beyond the canonical host's usage."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/host-sequential/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n>=cnt, (n, old[:200])
    t=t.replace(old,new,cnt)

rep("""// // In every mode the resume segment extracts the result of the same""",
"""//   sequential (step 39, this copy only): N (>128) pending cycles in
//           ONE process on ONE bridge load and one loop-owner thread
//           A. Each cycle: generated caller over a fresh real pending
//           Task<int> (pending fixture), confirmed yield+ack on A, a
//           loop dispatch while pending, gate completion, direct CLR
//           continuation -> native trampoline resume of the same
//           frame exactly once (seed cycle-specific, expected
//           seed+35), then cleanup (destroy child+parent, token
//           release, rooted handle already released by the generated
//           segment) verified through the bridge live/active
//           counters before the next cycle. Before the ack of cycle
//           i+1, the immediately preceding completed token identity
//           (pointer value + generation only, held as an opaque
//           IntPtr by the host, never dereferenced in managed code)
//           is presented to resume/ack/release/ownership-close:
//           every probe must be refused by the bridge pointer-value
//           boundary while the current operation stays untouched.
//           No concurrent/ABA/GC-overlap claim is made by the mode.
// // In every mode the resume segment extracts the result of the same""")

rep("""        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel" || m == "late" || m == "gc"
            || m == "own-resume" || m == "own-teardown" || m == "multi";""",
"""        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel" || m == "late" || m == "gc"
            || m == "own-resume" || m == "own-teardown" || m == "multi" || m == "sequential";""")

rep("""    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();""",
"""    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();

    [DllImport("libc", SetLastError = true)]
    private static extern int getpid();""")

rep("""        e.Continuation = continuation;
        lock (Continuations) { Continuations.Add(continuation); }""",
"""        e.Continuation = continuation;
        if (_mode != "sequential")
        {
            lock (Continuations) { Continuations.Add(continuation); }
        }""")

rep('Console.Error.WriteLine("usage: Host <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|multi|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");',
    'Console.Error.WriteLine("usage: Host <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|multi|sequential|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed] [cycles]");')

rep("""        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        if (needsSeed && args.Length != 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }""",
"""        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        int seqCycles = 0;
        if (mode == "sequential")
        {
            if (args.Length != 4 || !int.TryParse(args[3], out seqCycles) || seqCycles <= 128)
            {
                Console.Error.WriteLine("usage: sequential requires <seed> <cycles> with cycles > 128");
                return 2;
            }
        }
        else if (needsSeed && args.Length != 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }""")

seq_block = r"""            if (mode == "sequential")
            {
                var seqLiveFn = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_bridge_live_token_count"));
                var seqRetiredFn = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_bridge_retired_token_count"));
                var seqRetainedFn = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_bridge_ownership_retained_count"));
                var seqActiveFn = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_bridge_ownership_active_count"));
                var seqPoolSlotsFn = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_bridge_token_pool_slots"));
                var seqGenSeqFn = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_bridge_token_generation_seq"));
                var seqTokenGeneration = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                    NativeLibrary.GetExport(lib, "kolt_clr_token_generation"));
                int seqPoolSlots = (int)seqPoolSlotsFn();
                Console.WriteLine($"SEQ_BEGIN cycles={seqCycles} seedBase={seed} pid={getpid()} mainOsTid={callingOsTid} aOsTid={_aOsTidFromA} poolSlots={seqPoolSlots} liveBefore={seqLiveFn()} retiredBefore={seqRetiredFn()} ownershipActiveBefore={seqActiveFn()} ownershipRetainedBefore={seqRetainedFn()} generationSeqBefore={seqGenSeqFn()}");
                Console.Out.Flush();
                Expect(seqPoolSlots == 8, $"sequential pool slots={seqPoolSlots} expected=8 (bounded static token pool, independent of cycle count)");
                IntPtr seqPrevToken = IntPtr.Zero;
                long seqPrevGeneration = -1;
                long seqPrevHandle = -1;
                int seqCompleted = 0;
                for (int cycle = 0; cycle < seqCycles; cycle++)
                {
                    int cycSeed = seed + cycle;
                    int expected = cycSeed + 35;
                    _doneEvent = new ManualResetEventSlim(false);
                    _deferredEvent = new ManualResetEventSlim(false);
                    _lateEvent = new ManualResetEventSlim(false);
                    long contEnterBefore = _continuationEnterCount;
                    long contAfterBefore = _continuationAfterCount;
                    long bReadBefore = bridgeReadCalls();
                    long bIsBefore = bridgeIsCompletedCalls();
                    long bResBefore = bridgeResultCalls();
                    long bRelBefore = bridgeReleaseCalls();
                    long bRegBefore = bridgeRegisterCalls();
                    long bFaultQBefore = bridgeIsFaultedCalls();
                    long bFaultCodeBefore = bridgeFaultCodeCalls();
                    long bCancelQBefore = bridgeIsCanceledCalls();
                    long bCancelCodeBefore = bridgeCancelCodeCalls();
                    long bCreateBefore = bridgeTokenCreateCalls();
                    long bTokRelBefore = bridgeTokenReleaseCalls();
                    long regBefore = _registerCount;
                    long extractBefore = _resultExtractCount;
                    long allocBefore = _allocRoots;
                    long relCountBefore = _releaseCount;
                    int invBefore = Reader.InvocationCount;
                    Console.WriteLine($"SEQ_CYCLE_BEGIN cycle={cycle + 1}/{seqCycles} seed={cycSeed} expected={expected} prevToken={Ptr(seqPrevToken)} prevGeneration={seqPrevGeneration} prevHandle={seqPrevHandle} liveBefore={seqLiveFn()} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    IntPtr parentHdl = callerCoro(cycSeed);
                    long handle = _lastHandleIssued;
                    IntPtr token = lastToken();
                    IntPtr childHdl = tokenChild(token);
                    long gen = seqTokenGeneration(token);
                    long taskIdVal = QueryTaskId(handle);
                    Task<int> taskObj = null;
                    Entry seqEntry = null;
                    if (Table.TryGetValue(handle, out seqEntry)) { taskObj = seqEntry.Task; }
                    Console.WriteLine($"SEQ_YIELD cycle={cycle + 1} handle={handle} taskId={taskIdVal} token={Ptr(token)} generation={gen} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(parentHdl != IntPtr.Zero && token != IntPtr.Zero && childHdl != IntPtr.Zero && gen >= 1
                        && (seqPrevGeneration < 0 ? gen == 1 : gen == seqPrevGeneration + 1) && token != seqPrevToken,
                        $"sequential yield identity cycle={cycle + 1} parent/token/child/gen={Ptr(parentHdl)}/{Ptr(token)}/{Ptr(childHdl)}/{gen} prevGen={seqPrevGeneration} expected nonzero with the next sequential generation and a distinct token pointer from the predecessor");
                    Expect(QueryStatus(handle) == "WaitingForActivation" && tokenOutcome(token) == 0 && tokenAcked(token) == 0
                        && tokenDone(token) == 0 && tokenClaim(token) == 0 && coroIsDone(parentHdl) == 0 && coroIsDone(childHdl) == 0
                        && Table.Count == 1 && seqLiveFn() == 1 && seqActiveFn() == 1,
                        $"sequential pending cycle={cycle + 1} status={QueryStatus(handle)} outcome/acked/done/claim={tokenOutcome(token)}/{tokenAcked(token)}/{tokenDone(token)}/{tokenClaim(token)} liveRoots={Table.Count} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} expected=WaitingForActivation/0/0/0/0/1/1/1 (genuinely suspended, exactly one active operation)");
                    Expect(tokenBeforeTid(token) == callingOsTid && tokenBeforeSeq(token) == 1 && _registerCount == regBefore + 1
                        && Reader.InvocationCount == invBefore + 1 && taskIdVal == cycle + 1 && taskObj != null && object.ReferenceEquals(taskObj, Reader.LastTask),
                        $"sequential registration cycle={cycle + 1} beforeTid={tokenBeforeTid(token)} beforeSeq={tokenBeforeSeq(token)} registrations={_registerCount} invocations={Reader.InvocationCount} taskId={taskIdVal} expected={callingOsTid}/1/{regBefore + 1}/{invBefore + 1}/{cycle + 1} with the table task the fixture's latest real Task object (one real pending Task per cycle)");
                    if (seqPrevToken != IntPtr.Zero)
                    {
                        int prevResume = _resumeToken(seqPrevToken);
                        int prevAck = _ackYield(seqPrevToken);
                        int prevRelease = tokenRelease(seqPrevToken);
                        int prevClose = _ownershipCloseFn(seqPrevToken);
                        int prevRetiredClaim = tokenRetiredClaim(seqPrevToken);
                        long prevGenObserved = seqTokenGeneration(seqPrevToken);
                        Console.WriteLine($"SEQ_PREV_PROBE cycle={cycle + 1} prevToken={Ptr(seqPrevToken)} prevGeneration={seqPrevGeneration} prevObservedGeneration={prevGenObserved} prevResume={prevResume} prevAck={prevAck} prevRelease={prevRelease} prevCloseForTeardown={prevClose} prevRetiredClaim={prevRetiredClaim} curToken={Ptr(token)} curGeneration={gen} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} curTaskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(prevResume == RetiredSentinel && prevAck == RetiredSentinel && prevRelease == 0 && prevClose == 3
                            && prevRetiredClaim == 1 && prevGenObserved == seqPrevGeneration && seqTokenGeneration(token) == gen
                            && tokenClaim(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 0
                            && coroIsDone(parentHdl) == 0 && coroIsDone(childHdl) == 0 && QueryStatus(handle) == "WaitingForActivation"
                            && seqLiveFn() == 1 && seqActiveFn() == 1,
                            $"sequential predecessor probe cycle={cycle + 1} prevResume/prevAck/prevRelease/prevClose/prevRetiredClaim/prevGen={prevResume}/{prevAck}/{prevRelease}/{prevClose}/{prevRetiredClaim}/{prevGenObserved} expected={RetiredSentinel}/{RetiredSentinel}/0/3/1/{seqPrevGeneration} with the next live operation untouched (claim/outcome/acked 0, frames not done, still WaitingForActivation, one live/active token): the former identity neither resumes nor terminates nor accesses the next operation");
                    }
                    int ackResult = _ackYield(token);
                    Expect(ackResult == DeferredSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,
                        $"sequential ack cycle={cycle + 1} ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={DeferredSentinel}/1/0/0 (yield acknowledged before the gate, claim deferred until outcome)");
                    string seqPayload = "kolt-step39-unrelated-work";
                    long seqWeighted = 0;
                    for (int wi = 0; wi < seqPayload.Length; wi++) { seqWeighted += (long)(wi + 1) * seqPayload[wi]; }
                    Console.WriteLine($"LOOP_DISPATCH_EXECUTED item=1 label=payload-checksum length={seqPayload.Length} weighted={seqWeighted} handle={handle} taskState={QueryState(handle)} taskStatus={QueryStatus(handle)} cycle={cycle + 1} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(QueryState(handle) == "Pending" && tokenClaim(token) == 0 && _continuationEnterCount == contEnterBefore,
                        $"sequential loop dispatch cycle={cycle + 1} taskState={QueryState(handle)} claim={tokenClaim(token)} continuationEnter={_continuationEnterCount} expected=Pending/0/{contEnterBefore} (loop-affine work on A while this cycle is still pending)");
                    int cret = Reader.CompletePending(35);
                    Expect(cret == 1, $"sequential gate cycle={cycle + 1} ret={cret} expected=1 (the same cycle Task completed exactly once after the ack)");
                    bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(20));
                    int tres = tokenResult(token);
                    int tclaim = tokenClaim(token);
                    int tresumeCount = tokenResumeCount(token);
                    int torigin = tokenOrigin(token);
                    int tdone = tokenDone(token);
                    int probeAfterTid = tokenAfterTid(token);
                    int probeAfterSeq = tokenAfterSeq(token);
                    Console.WriteLine($"SEQ_RESUMED cycle={cycle + 1} handle={handle} taskId={taskIdVal} token={Ptr(token)} generation={gen} tokenResult={tres} claim={tclaim} resume_count={tresumeCount} origin={torigin} done={tdone} continuationResult={_lastContinuationResult} continuationOsTid={_continuationOsTid} afterTid={probeAfterTid} afterSeq={probeAfterSeq} loopOsTid={callingOsTid} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(signaled && _continuationEnterCount == contEnterBefore + 1 && _continuationAfterCount == contAfterBefore + 1
                        && _lastContinuationResult == expected && tres == expected && tclaim == 1 && tresumeCount == 1 && torigin == 1 && tdone == 1
                        && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1 && probeAfterSeq == 1 && probeAfterTid == _continuationOsTid
                        && probeAfterTid != callingOsTid && probeAfterTid > 0 && _aAliveAtContinuationEnter == 1,
                        $"sequential resume cycle={cycle + 1} signaled={signaled} continuationEnter/After={_continuationEnterCount}/{_continuationAfterCount} continuationResult/tokenResult={_lastContinuationResult}/{tres} expected={expected} claim/resume/origin={tclaim}/{tresumeCount}/{torigin} expected=1/1/1 with exactly one direct CLR continuation resume of the same frame on a pool thread (afterSeq=1, afterTid={probeAfterTid})");
                    Expect(bridgeReadCalls() == bReadBefore + 1 && bridgeIsCompletedCalls() == bIsBefore + 1 && bridgeRegisterCalls() == bRegBefore + 1
                        && bridgeIsCanceledCalls() == bCancelQBefore + 1 && bridgeIsFaultedCalls() == bFaultQBefore + 1 && bridgeResultCalls() == bResBefore + 1
                        && bridgeReleaseCalls() == bRelBefore + 1 && bridgeFaultCodeCalls() == bFaultCodeBefore && bridgeCancelCodeCalls() == bCancelCodeBefore
                        && bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore + 1 && _resultExtractCount == extractBefore + 1,
                        $"sequential bridge deltas cycle={cycle + 1} read/isCompleted/register/isCanceled/isFaulted/result/release={bridgeReadCalls() - bReadBefore}/{bridgeIsCompletedCalls() - bIsBefore}/{bridgeRegisterCalls() - bRegBefore}/{bridgeIsCanceledCalls() - bCancelQBefore}/{bridgeIsFaultedCalls() - bFaultQBefore}/{bridgeResultCalls() - bResBefore}/{bridgeReleaseCalls() - bRelBefore} expected=1/1/1/1/1/1/1, faultCode/cancelCode deltas 0, token create/release deltas 1/1 (one pending operation through the generated path)");
                    int destroyCount = 0;
                    coroDestroy(childHdl); destroyCount++;
                    coroDestroy(parentHdl); destroyCount++;
                    int trel1 = tokenRelease(token);
                    int trel2 = tokenRelease(token);
                    int retiredClaim = tokenRetiredClaim(token);
                    int retiredResume = _resumeToken(token);
                    int retiredAck = _ackYield(token);
                    int hrel2 = ReleaseHandle(handle);
                    long liveAfter = seqLiveFn();
                    long activeAfter = seqActiveFn();
                    long retiredAfter = seqRetiredFn();
                    long retainedAfter = seqRetainedFn();
                    Console.WriteLine($"SEQ_CLEANUP cycle={cycle + 1} handle={handle} token={Ptr(token)} generation={gen} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredClaim={retiredClaim} retiredResume={retiredResume} retiredAck={retiredAck} handleSecondRelease={hrel2} liveTokensAfter={liveAfter} ownershipActiveAfter={activeAfter} retiredAfter={retiredAfter} ownershipRetainedAfter={retainedAfter} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(destroyCount == 2 && trel1 == 1 && trel2 == 0 && retiredClaim == 1 && retiredResume == RetiredSentinel && retiredAck == RetiredSentinel
                        && hrel2 == 0 && Table.Count == 0 && liveAfter == 0 && activeAfter == 0 && retiredAfter >= 1 && retiredAfter <= 8 && retainedAfter <= 8
                        && seqTokenGeneration(token) == gen && _allocRoots == allocBefore + 1 && _releaseCount == relCountBefore + 1,
                        $"sequential cleanup cycle={cycle + 1} destroys/tokenRelease/retiredClaim/retiredResume/retiredAck/handleSecond={destroyCount}/{trel1}/{trel2}/{retiredClaim}/{retiredResume}/{retiredAck}/{hrel2} expected=2/1/0/1/{RetiredSentinel}/{RetiredSentinel}/0 with liveTokens/ownershipActive/liveRoots 0/0/0 at the cycle boundary (frames, rooted handle and token released exactly once after last use, before the next cycle; completed work leaves no active record)");
                    seqCompleted++;
                    Console.WriteLine($"SEQ_CYCLE_OK cycle={cycle + 1} completed={seqCompleted} seed={cycSeed} expected={expected} result={tres} handle={handle} taskId={taskIdVal} token={Ptr(token)} generation={gen} child={Ptr(childHdl)} parent={Ptr(parentHdl)} claim={tclaim} resume_count={tresumeCount} origin={torigin} continuationOsTid={_continuationOsTid} loopOsTid={callingOsTid} liveAfter={liveAfter} ownershipActiveAfter={activeAfter} retiredAfter={retiredAfter} ownershipRetainedAfter={retainedAfter} allocRoots={_allocRoots} releaseCount={_releaseCount} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} invocations={Reader.InvocationCount}");
                    Console.Out.Flush();
                    seqPrevToken = token;
                    seqPrevGeneration = gen;
                    seqPrevHandle = handle;
                    taskObj = null;
                    seqEntry = null;
                }
                long finalLive = seqLiveFn();
                long finalActive = seqActiveFn();
                long finalRetired = seqRetiredFn();
                long finalRetained = seqRetainedFn();
                long finalGenSeq = seqGenSeqFn();
                Console.WriteLine($"SEQ_SUMMARY cyclesRequested={seqCycles} completed={seqCompleted} pid={getpid()} liveTokens={finalLive} ownershipActive={finalActive} retiredRing={finalRetired} ownershipRetained={finalRetained} generationSeq={finalGenSeq} poolSlots={seqPoolSlots} invocations={Reader.InvocationCount} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(seqCompleted == seqCycles && finalLive == 0 && finalActive == 0 && finalRetired >= 1 && finalRetired <= 8 && finalRetained <= 8
                    && finalGenSeq == seqCycles && bridgeTokenCreateCalls() == seqCycles && bridgeTokenReleaseCalls() == seqCycles
                    && Table.Count == 0 && Reader.InvocationCount == seqCycles,
                    $"sequential summary completed={seqCompleted}/{seqCycles} liveTokens={finalLive} ownershipActive={finalActive} retiredRing={finalRetired} ownershipRetained={finalRetained} generationSeq={finalGenSeq} expected={seqCycles}/0/0/bounded<=8/<=8/{seqCycles} (series finished in this one process with bounded retained service records and no active work records)");
                Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode=sequential cycles={seqCompleted} seedBase={seed} pid={getpid()} invocations={Reader.InvocationCount} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} generations={finalGenSeq} liveRoots={Table.Count} liveTokens={finalLive} retiredRing={finalRetired} ownershipActive={finalActive} ownershipRetained={finalRetained} poolSlots={seqPoolSlots} allocRoots={_allocRoots} releaseCount={_releaseCount}");
                Console.Out.Flush();
                return _failures == 0 ? 0 : 11;
            }
"""
rep("""            Expect(OsTid() == callingOsTid && callingOsTid == _aOsTidFromA,
                $"threadA identity callingOsTid={callingOsTid} aOsTid={_aOsTidFromA} expected equal (generated call runs on loop-owner thread A)");
#if MULTI_FIXTURE""",
"""            Expect(OsTid() == callingOsTid && callingOsTid == _aOsTidFromA,
                $"threadA identity callingOsTid={callingOsTid} aOsTid={_aOsTidFromA} expected equal (generated call runs on loop-owner thread A)");
""" + seq_block + """#if MULTI_FIXTURE""")

assert "sequential" in t and "SEQ_PREV_PROBE" in t
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_host39 OK pre_sha={pre} post_sha={sha(P)} size={os.path.getsize(P)}")
