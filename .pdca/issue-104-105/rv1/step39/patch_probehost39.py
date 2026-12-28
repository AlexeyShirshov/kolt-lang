#!/usr/bin/env python3
"""Probe-harness patch (evidence round 1 only, recorded).
Applies ONLY to round1-probehost/Program.cs, a copy of the frozen
sequential host (sha256 asserted). Adds mode=stalereuse (9 cycles,
probe kind argument): the cycle-1 logical token identity
(pointer+generation as saved by the harness) is presented during
live cycle 9 -- whose token pointer is naturally the same pool
slot -- through one isolated probe kind per process:
stale-query (query entries only), stale-resume, stale-ack,
stale-release, stale-close (state-changing entries isolated in
their own processes; release/close terminate cycle 9 in their
own process by direct factual recording then return).
Frozen bridge/compiler/library/hosts are NOT modified; library
hash is bound by the runner before/after. Expectations that
would mislabel the factual stale-resume outcome (origin/tid/
ack-claim timing) are relaxed only for stalereuse-resume in this
probe copy, with the factual fields recorded in SEQ_RESUMED."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/round1-probehost/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n==cnt, (n, old[:200])
    t=t.replace(old,new,cnt)

rep('|| m == "own-resume" || m == "own-teardown" || m == "multi" || m == "sequential";',
    '|| m == "own-resume" || m == "own-teardown" || m == "multi" || m == "sequential" || m == "stalereuse";')
rep('    private static string _mode = "";',
    '    private static string _mode = "";\n    private static string _probeKind = "";')
rep("""        if (mode == "sequential")
        {
            if (args.Length != 4 || !int.TryParse(args[3], out seqCycles) || seqCycles <= 128)
            {
                Console.Error.WriteLine("usage: sequential requires <seed> <cycles> with cycles > 128");
                return 2;
            }
        }""",
"""        if (mode == "sequential")
        {
            if (args.Length != 4 || !int.TryParse(args[3], out seqCycles) || seqCycles <= 128)
            {
                Console.Error.WriteLine("usage: sequential requires <seed> <cycles> with cycles > 128");
                return 2;
            }
        }
        else if (mode == "stalereuse")
        {
            if (args.Length != 5 || !int.TryParse(args[3], out seqCycles) || seqCycles != 9
                || !(args[4] == "stale-query" || args[4] == "stale-resume" || args[4] == "stale-ack" || args[4] == "stale-release" || args[4] == "stale-close"))
            {
                Console.Error.WriteLine("usage: stalereuse requires <seed> 9 <probeKind>");
                return 2;
            }
            _probeKind = args[4];
        }""")
rep("""            if (mode == "sequential")
            {
                int RunSequential()""",
"""            if (mode == "sequential" || mode == "stalereuse")
            {
                int RunSequential()""")
rep("""                IntPtr seqPrevToken = IntPtr.Zero;
                long seqPrevGeneration = -1;""",
"""                IntPtr seqPrevToken = IntPtr.Zero;
                long seqPrevGeneration = -1;
                IntPtr seqFirstToken = IntPtr.Zero;
                long seqFirstGen = -1;""")
rep("                    long gen = seqTokenGeneration(token);",
    "                    long gen = seqTokenGeneration(token);\n                    if (cycle == 0) { seqFirstToken = token; seqFirstGen = gen; }")
rep("                    if (seqPrevToken != IntPtr.Zero)",
    "                    if (seqPrevToken != IntPtr.Zero && mode != \"stalereuse\")")

probe_block = r"""                    if (mode == "stalereuse" && cycle == 8)
                    {
                        var seqIsRetiredFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                            NativeLibrary.GetExport(lib, "kolt_clr_token_is_retired"));
                        long staleGenObserved = seqTokenGeneration(seqFirstToken);
                        int staleIsRetired = seqIsRetiredFn(seqFirstToken);
                        int staleRetiredClaim = tokenRetiredClaim(seqFirstToken);
                        int staleOwnState = _ownershipStateFn(seqFirstToken);
                        Console.WriteLine($"STALE_BEFORE cycle=9 probe={_probeKind} savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} savedGenObserved={staleGenObserved} genMatchesSaved={staleGenObserved == seqFirstGen} savedIsRetired={staleIsRetired} savedRetiredClaim={staleRetiredClaim} savedOwnershipState={staleOwnState} curToken={Ptr(token)} curGeneration={gen} samePointerAsSaved={seqFirstToken == token} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} curTaskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        if (_probeKind == "stale-query")
                        {
                            Console.WriteLine($"STALE_QUERY_PROBE cycle=9 savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} observedGeneration={staleGenObserved} generationMatchesSaved={staleGenObserved == seqFirstGen} isRetired={staleIsRetired} retiredClaim={staleRetiredClaim} ownershipState={staleOwnState} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} curTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} note=query_only_no_state_changing_entry_presented");
                            Console.Out.Flush();
                        }
                        else if (_probeKind == "stale-resume")
                        {
                            int staleResumeResult = _resumeToken(seqFirstToken);
                            Console.WriteLine($"STALE_RESUME_PROBE cycle=9 savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} abiInput=resume_token(IntPtr_savedToken) result={staleResumeResult} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer");
                            Console.Out.Flush();
                        }
                        else if (_probeKind == "stale-ack")
                        {
                            int staleAckResult = _ackYield(seqFirstToken);
                            Console.WriteLine($"STALE_ACK_PROBE cycle=9 savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} abiInput=ack_yield(IntPtr_savedToken) result={staleAckResult} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer");
                            Console.Out.Flush();
                        }
                        else if (_probeKind == "stale-release")
                        {
                            int staleReleaseResult = tokenRelease(seqFirstToken);
                            int staleClaimField = tokenClaim(token);
                            Console.WriteLine($"STALE_RELEASE_PROBE cycle=9 savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} abiInput=token_release(IntPtr_savedToken) result={staleReleaseResult} afterLiveTokens={seqLiveFn()} afterOwnershipActive={seqActiveFn()} retiredClaimNow={tokenRetiredClaim(seqFirstToken)} generationObservedNow={seqTokenGeneration(seqFirstToken)} claimFieldNow={staleClaimField} curTaskStatus={QueryStatus(handle)} note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer");
                            Console.Out.Flush();
                            int staleGateRet = Reader.CompletePending(35);
                            bool staleLate = _lateEvent.Wait(TimeSpan.FromSeconds(10));
                            Console.WriteLine($"STALE_RELEASE_TERMINATED cycle=9 gateRet={staleGateRet} lateSignaled={staleLate} trampolineResult={_lastContinuationResult} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} taskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()}");
                            Console.Out.Flush();
                            Console.WriteLine($"RESULT_EVIDENCE mode=stalereuse probe=stale-release savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} curGeneration={gen} cycle9Completed=False");
                            Console.Out.Flush();
                            return 0;
                        }
                        else if (_probeKind == "stale-close")
                        {
                            int staleCloseResult = _ownershipCloseFn(seqFirstToken);
                            Console.WriteLine($"STALE_CLOSE_PROBE cycle=9 savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} abiInput=ownership_close_for_teardown(IntPtr_savedToken) result={staleCloseResult} afterOwnershipState={_ownershipStateFn(token)} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer");
                            Console.Out.Flush();
                            int staleGateRet = Reader.CompletePending(35);
                            bool staleLate = _lateEvent.Wait(TimeSpan.FromSeconds(10));
                            Console.WriteLine($"STALE_CLOSE_TERMINATED cycle=9 gateRet={staleGateRet} lateSignaled={staleLate} trampolineResult={_lastContinuationResult} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} taskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipState={_ownershipStateFn(token)}");
                            Console.Out.Flush();
                            Console.WriteLine($"RESULT_EVIDENCE mode=stalereuse probe=stale-close savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} curGeneration={gen} cycle9Completed=False");
                            Console.Out.Flush();
                            return 0;
                        }
                    }
"""
rep("                    int ackResult = _ackYield(token);", probe_block + "                    int ackResult = _ackYield(token);")

rep("""                    Expect(ackResult == DeferredSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,
                        $"sequential ack cycle={cycle + 1} ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={DeferredSentinel}/1/0/0 (yield acknowledged before the gate, claim deferred until outcome)");""",
"""                    Expect((ackResult == DeferredSentinel || (mode == "stalereuse" && _probeKind == "stale-resume" && ackResult == expected)) && tokenAcked(token) == 1 && (tokenOutcome(token) == 0 || (mode == "stalereuse" && _probeKind == "stale-resume" && tokenOutcome(token) == 1)) && tokenClaim(token) == (mode == "stalereuse" && _probeKind == "stale-resume" ? 1 : 0),
                        $"sequential ack cycle={cycle + 1} ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={DeferredSentinel}/1/0/0 normally (stalereuse-resume factual ack-claim recorded in STALE_RESUME_PROBE)");""")
rep("""                    Expect(QueryState(handle) == "Pending" && tokenClaim(token) == 0 && _continuationEnterCount == contEnterBefore,""",
"""                    bool seqDispatchOk = (mode == "stalereuse" && _probeKind == "stale-resume")
                        ? (tokenClaim(token) == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1)
                        : (QueryState(handle) == "Pending" && tokenClaim(token) == 0 && _continuationEnterCount == contEnterBefore);
                    Expect(seqDispatchOk,""")
rep("&& _lastContinuationResult == expected && tres == expected && tclaim == 1 && tresumeCount == 1 && torigin == 1 && tdone == 1",
    "&& _lastContinuationResult == expected && tres == expected && tclaim == 1 && tresumeCount == 1 && (torigin == 1 || (mode == \"stalereuse\" && _probeKind == \"stale-resume\" && torigin == 2)) && tdone == 1")
rep("""&& coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1 && probeAfterSeq == 1 && probeAfterTid == _continuationOsTid
                        && probeAfterTid != callingOsTid && probeAfterTid > 0 && _aAliveAtContinuationEnter == 1,""",
"""&& coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1 && probeAfterSeq == 1 && (probeAfterTid == _continuationOsTid || (mode == "stalereuse" && _probeKind == "stale-resume" && probeAfterTid == callingOsTid))
                        && probeAfterTid > 0 && _aAliveAtContinuationEnter == 1,""")
rep("expected=1/1/1 with exactly one direct CLR continuation resume of the same frame on a pool thread (afterSeq=1, afterTid={probeAfterTid})",
    "expected=1/1/1 normally; stalereuse-resume factual origin/tid in SEQ_RESUMED (afterSeq=1, afterTid={probeAfterTid}, origin={torigin})")

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_probehost39 OK pre_sha={pre} post_sha={sha(P)} size={os.path.getsize(P)}")
