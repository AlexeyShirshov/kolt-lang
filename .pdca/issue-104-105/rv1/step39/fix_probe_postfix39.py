#!/usr/bin/env python3
"""Post-fix probe-harness expectation update (recorded).
Probe copy only: revert the stalereuse-resume expectation
relaxations to the original frozen-sequential expectations (the
generation-aware boundary now refuses the stale resume before
ack, so cycle 9 completes normally), and remove the release/
close early-termination tails (those probes now refuse without
state change and the cycle completes normally). Probe
presentation lines unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/round1-probehost/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff", pre
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    n=t.count(old); assert n==1,(n,old[:180]); t=t.replace(old,new,1)
rep("""                    Expect((ackResult == DeferredSentinel || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && ackResult == int.MinValue + cycSeed)) && tokenAcked(token) == 1 && (tokenOutcome(token) == 0 || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && tokenOutcome(token) == 1)) && tokenClaim(token) == (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 ? 1 : 0),
                        $"sequential ack cycle={cycle + 1} ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={DeferredSentinel}/1/0/0 normally (stalereuse-resume factual ack-claim recorded in STALE_RESUME_PROBE)");""",
"""                    Expect(ackResult == DeferredSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,
                        $"sequential ack cycle={cycle + 1} ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={DeferredSentinel}/1/0/0 (yield acknowledged before the gate, claim deferred until outcome)");""")
rep("""                    bool seqDispatchOk = (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8)
                        ? (tokenClaim(token) == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1)
                        : (QueryState(handle) == "Pending" && tokenClaim(token) == 0 && _continuationEnterCount == contEnterBefore);
                    Expect(seqDispatchOk,""",
"""                    Expect(QueryState(handle) == "Pending" && tokenClaim(token) == 0 && _continuationEnterCount == contEnterBefore,""")
rep('&& ((_lastContinuationResult == expected && tres == expected) || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && tres == int.MinValue + cycSeed && _lastContinuationResult == tres)) && tclaim == 1 && tresumeCount == 1 && (torigin == 1 || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && torigin == 2)) && tdone == 1',
    '&& _lastContinuationResult == expected && tres == expected && tclaim == 1 && tresumeCount == 1 && torigin == 1 && tdone == 1')
rep('(probeAfterTid == _continuationOsTid || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && probeAfterTid == callingOsTid))',
    'probeAfterTid == _continuationOsTid')
rep("expected=1/1/1 normally; stalereuse-resume factual origin/tid in SEQ_RESUMED (afterSeq=1, afterTid={probeAfterTid}, origin={torigin})",
    "expected=1/1/1 with exactly one direct CLR continuation resume of the same frame on a pool thread (afterSeq=1, afterTid={probeAfterTid})")
rep('&& bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore && (_resultExtractCount == extractBefore + 1 || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && _resultExtractCount == extractBefore)),',
    '&& bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore && _resultExtractCount == extractBefore + 1,')
rep("""                            int staleGateRet = Reader.CompletePending(35);
                            bool staleLate = _lateEvent.Wait(TimeSpan.FromSeconds(10));
                            Console.WriteLine($"STALE_RELEASE_TERMINATED cycle=9 gateRet={staleGateRet} lateSignaled={staleLate} trampolineResult={_lastContinuationResult} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} taskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()}");
                            Console.Out.Flush();
                            Console.WriteLine($"RESULT_EVIDENCE mode=stalereuse probe=stale-release savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} curGeneration={gen} cycle9Completed=False");
                            Console.Out.Flush();
                            return 0;
""",
"""""")
rep("""                            int staleGateRet = Reader.CompletePending(35);
                            bool staleLate = _lateEvent.Wait(TimeSpan.FromSeconds(10));
                            Console.WriteLine($"STALE_CLOSE_TERMINATED cycle=9 gateRet={staleGateRet} lateSignaled={staleLate} trampolineResult={_lastContinuationResult} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} taskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipState={_ownershipStateFn(token)}");
                            Console.Out.Flush();
                            Console.WriteLine($"RESULT_EVIDENCE mode=stalereuse probe=stale-close savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} curGeneration={gen} cycle9Completed=False");
                            Console.Out.Flush();
                            return 0;
""",
"""""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_probe_postfix39 OK post_sha={sha(P)}")
