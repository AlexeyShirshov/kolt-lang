#!/usr/bin/env python3
"""Adapt step65 host (pristine copy in step66/host/Program.cs) by adding
only the cancelbefore early-cancel ordering (step 66), mirroring the
accepted step62 faultbefore host block on the cancel path. Compiler,
bridge and fixture-cancel are untouched (byte-identical to step32/65);
cancel/cancelmig/fault/after ack-first orderings are preserved."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

# 1 header comment
rep("""//   fault : host acknowledges the yield first (kolt_token_ack_yield""",
"""//   cancelbefore: early-cancel ordering (step 66) -- mirror of the
//           step-62 faultbefore ordering on the cancel path: after
//           the ramp returns (HOST_YIELD_OBSERVED Pending/outcome=0/
//           acked=0), the SAME task is canceled BEFORE yield
//           acknowledgement (HOST_CANCEL_REQUESTING_BEFORE_ACK,
//           acked=0, bridgeReleaseBefore=0); its CLR continuation
//           publishes the outcome through the native C ABI
//           trampoline (stage4 deferred, acked=0/claim=0/
//           resume_count=0, no extraction); only then ack claims
//           (origin=2) and resumes the same frame on loop-owner A,
//           where the cancel branch extracts the terminal Canceled
//           state exactly once (cancelExtractOsTid == probe_after
//           TID == A) and the native caller receives exactly one
//           canceled outcome (kind=3, code=32031), distinct from
//           fault (-987654321/2/31031) and success (seed+35). The
//           bench wait on _deferredEvent synchronises observation
//           of the deferred trampoline return only; delivery is
//           the ack claim, not a wait on the awaited Task.
//   fault : host acknowledges the yield first (kolt_token_ack_yield""")

# 2 mode lists / usage
rep('return m == "cancel" || m == "cancelmig" || m == "fault" || m == "after";',
    'return m == "cancel" || m == "cancelmig" || m == "cancelbefore" || m == "fault" || m == "after";')
rep('Console.Error.WriteLine("usage: CancelHost <cancel|cancelmig|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");',
    'Console.Error.WriteLine("usage: CancelHost <cancel|cancelmig|cancelbefore|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");')
rep('if (mode == "cancel" || mode == "cancelmig" || mode == "fault" || mode == "after")',
    'if (mode == "cancel" || mode == "cancelmig" || mode == "cancelbefore" || mode == "fault" || mode == "after")')

# 3 early branch before ack-first flow
rep("""            bool cancelMig = mode == "cancelmig";
            bool cancelMode = mode == "cancel" || cancelMig;
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");""",
"""            bool cancelMig = mode == "cancelmig";
            bool earlyCancel = mode == "cancelbefore";
            bool cancelMode = mode == "cancel" || cancelMig || earlyCancel;
            bool deferredBeforeAck = false;
            int cret;
            bool signaled;
            if (earlyCancel)
            {
                expectedOrigin = 2;
                Console.WriteLine($"HOST_CANCEL_REQUESTING_BEFORE_ACK handle={handle} token={Ptr(token)} taskStatusBefore={QueryStatus(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} bridgeReleaseBefore={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && tokenAcked(token) == 0 && tokenOutcome(token) == 0 && tokenClaim(token) == 0 && bridgeReleaseCalls() == 0,
                    $"cancelbefore pre-gate status/acked/outcome/claim/bridgeRelease={QueryStatus(handle)}/{tokenAcked(token)}/{tokenOutcome(token)}/{tokenClaim(token)}/{bridgeReleaseCalls()} expected=WaitingForActivation/0/0/0/0 (ramp returned, yield NOT yet acknowledged, nothing released)");
#if COMPLETED_FIXTURE
                cret = -1;
#elif CANCEL_FIXTURE
                cret = Reader.RequestCancelPending();
#else
                cret = -1;
#endif
                bool deferredSignaled = _deferredEvent.Wait(TimeSpan.FromSeconds(15));
                deferredBeforeAck = deferredSignaled;
                Console.WriteLine($"HOST_CANCEL_GATE_DONE_BEFORE_ACK handle={handle} cancelRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} resume_count={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} continuationResult={_lastContinuationResult} cancelExtracts={_cancelExtractCount} bridgeCancelCode={bridgeCancelCodeCalls()} bridgeIsCanceled={bridgeIsCanceledCalls()} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Canceled" && tokenAcked(token) == 0,
                    $"cancelbefore gate ret/status/acked={cret}/{QueryStatus(handle)}/{tokenAcked(token)} expected=1/Canceled/0 (the SAME task terminally Canceled after ramp return but BEFORE yield acknowledgement; the request alone without the observed terminal Canceled state would not be credited)");
                Console.WriteLine($"HOST_DEFERRED_OBSERVED_BEFORE_ACK handle={handle} token={Ptr(token)} deferredSignaled={deferredSignaled} outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} resume_count={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} continuationResult={_lastContinuationResult} cancelExtracts={_cancelExtractCount} resultExtracts={_resultExtractCount} faultExtracts={_faultExtractCount} bridgeCancelCode={bridgeCancelCodeCalls()} bridgeIsCanceled={bridgeIsCanceledCalls()} bridgeRelease={bridgeReleaseCalls()} antecedentStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(deferredSignaled && tokenOutcome(token) == 1 && tokenAcked(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && _cancelExtractCount == 0 && _resultExtractCount == 0 && _faultExtractCount == 0 && bridgeCancelCodeCalls() == 0 && bridgeIsCanceledCalls() == 0 && bridgeReleaseCalls() == 0,
                    $"cancelbefore deferred outcome/acked/claim/resume/contEnter/contAfter/contResult/cancelExtracts/resultExtracts/faultExtracts/bridgeCancelCode/bridgeIsCanceled/bridgeRelease={tokenOutcome(token)}/{tokenAcked(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_cancelExtractCount}/{_resultExtractCount}/{_faultExtractCount}/{bridgeCancelCodeCalls()}/{bridgeIsCanceledCalls()}/{bridgeReleaseCalls()} expected=1/0/0/0/1/1/{DeferredSentinel}/0/0/0/0/0/0 (Canceled outcome published by the continuation trampoline and deferred before ack; no premature resume, no frame re-entry, no cancel extraction yet, early outcome alone released nothing)");
                Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                ackResult = _ackYield(token);
                Console.WriteLine(
                    $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ackResult == CancelSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 1 && tokenClaim(token) == 1,
                    $"cancelbefore ack_return ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={CancelSentinel}/1/1/1 (single ack claim resumed the same frame and delivered the deferred canceled outcome)");
                signaled = deferredSignaled;
            }
            else
            {
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");""")

# 4 remove later cret declaration, reuse signaled, close else
rep("""            int cret;
            if (cancelMode)""",
"""            if (cancelMode)""")
rep("""            bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));""",
"""            signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));""")
rep("""            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");""",
"""            }
            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, earlyCancel ? "cancelbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");""")

# 5 continuation expectation: early branch first
rep("""            if (cancelMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && ackResult == DeferredSentinel,""",
"""            if (earlyCancel)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == CancelSentinel,
                    $"cancelbefore continuation enter/after/deferredResult/ackResult={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{ackResult} expected=1/1/{DeferredSentinel}/{CancelSentinel} (continuation trampoline deferred before ack; ack claim delivered the canceled outcome; no managed exception crossed the C ABI)");
            }
            else if (cancelMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && ackResult == DeferredSentinel,""")

# 6 probe_after expectation: early branch first
rep("""            if (cancelMig)
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _cancelExtractOsTid && _cancelExtractOsTid != callingOsTid,""",
"""            if (earlyCancel)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid != _continuationOsTid && probeAfterTid == _cancelExtractOsTid,
                    $"cancelbefore probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} cancelExtractOsTid={_cancelExtractOsTid} expected ack thread A (ack-path claim resumed the same frame after deferred publication; cancel extraction on A)");
            }
            else if (cancelMig)
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _cancelExtractOsTid && _cancelExtractOsTid != callingOsTid,""")

# 7 RESULT fields
rep("""cancelMig={(cancelMig ? 1 : 0)} cancelExtractOsTid={_cancelExtractOsTid}");""",
"""cancelMig={(cancelMig ? 1 : 0)} cancelExtractOsTid={_cancelExtractOsTid} earlyCancel={(earlyCancel ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} continuationResult={_lastContinuationResult}");""")

open(P,"w",encoding="utf-8").write(t)
print("adapt_host66 PASS host sha256="+sha(P))
assert "cancelbefore" in t and "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in t
