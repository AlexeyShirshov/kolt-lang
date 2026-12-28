#!/usr/bin/env python3
"""Adapt host/Program.cs step66 -> step67: add mode cancelinline only,
mirroring accepted step63 faultinline gate/order on the cancel path:
(1) gate inside OnRegisterContinuationCallback (before ContinueWith)
cancels the SAME pending task via Reader.RequestCancelPending();
(2) after ramp return, HOST_DEFERRED_OBSERVED_INLINE then ack origin=2;
(3) inlineCancel/inlineAlready/inlineGateRet RESULT fields. All other
modes and blocks unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step67/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# header comment: add cancelinline entry after cancelbefore entry (anchor: fault header)
rep("""//   fault : host acknowledges the yield first""",
    """//   cancelinline: inline ordering (step 67) -- mirror of the
//           accepted step-63 faultinline ordering on the cancel path:
//           the generated code already observed this task pending and
//           selected the pending branch (TASK_QUERY_COMPLETED
//           completed=False); inside the still-unreturned registration
//           call (OnRegisterContinuationCallback, thread A, before
//           ContinueWith) the host cancels the SAME task
//           (REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False
//           -> Reader.RequestCancelPending() -> REGISTER_INLINE_GATE_DONE
//           taskStatusAfterGate=Canceled; cancelinline fixture TCS has
//           no RunContinuationsAsynchronously); the
//           ExecuteSynchronously continuation then runs inline nested
//           on thread A during ContinueWith (CLR_CONTINUATION_ENTER
//           osTid=A before CONTINUATION_REGISTERED) and publishes the
//           outcome through the native C ABI trampoline (stage4
//           deferred, acked=0/claim=0/resume=0, no extraction/release);
//           only after genuine suspension and HOST_YIELD_ACK does the
//           single ack claim (origin=2) resume the same frame on A,
//           where the cancel branch extracts the terminal Canceled
//           exactly once (kind=3, code=32031, result=-987654322),
//           distinct from fault and success. Inline TID proves
//           registration ordering, not coroutine transfer/migration.
//   fault : host acknowledges the yield first""")
# field
rep("    private static int _aAliveAtContinuationEnter = -1;",
    "    private static int _aAliveAtContinuationEnter = -1;\n    private static int _inlineGateRet = -1;")
# IsPendingMode
rep('        return m == "cancel" || m == "cancelmig" || m == "cancelbefore" || m == "fault" || m == "after";',
    '        return m == "cancel" || m == "cancelmig" || m == "cancelbefore" || m == "cancelinline" || m == "fault" || m == "after";')
# gate inside registration callback, before ContinueWith
rep("""        int taskId = e.TaskId;
        Task continuation = e.Task.ContinueWith(t =>""",
    """        int taskId = e.TaskId;
        if (_mode == "cancelinline")
        {
            // Controlled inline ordering (step 67): the generated code
            // already observed this task pending and selected the pending
            // branch (TASK_QUERY_COMPLETED completed=False). Canceling
            // the gate here -- inside the still-unreturned registration
            // call, on this same thread A, before ContinueWith -- makes
            // the ExecuteSynchronously continuation below run inline
            // during the ContinueWith registration itself (cancelinline
            // fixture TCS has no RunContinuationsAsynchronously).
            Console.WriteLine(
                $"REGISTER_INLINE_GATE_BEFORE handle={id} taskId={taskId} token={Ptr(token)} " +
                $"taskCompletedBeforeGate={e.Task.IsCompleted} taskStatusBeforeGate={e.Task.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
#if CANCEL_FIXTURE
            int igret = Reader.RequestCancelPending();
#else
            int igret = -1;
#endif
            _inlineGateRet = igret;
            Console.WriteLine(
                $"REGISTER_INLINE_GATE_DONE handle={id} taskId={taskId} token={Ptr(token)} gateRet={igret} " +
                $"taskCompletedAfterGate={e.Task.IsCompleted} taskStatusAfterGate={e.Task.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
        }
        Task continuation = e.Task.ContinueWith(t =>""")
# usage
rep('            Console.Error.WriteLine("usage: CancelHost <cancel|cancelmig|cancelbefore|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");',
    '            Console.Error.WriteLine("usage: CancelHost <cancel|cancelmig|cancelbefore|cancelinline|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");')
# prelim at yield: inline branch
rep("""            Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held until gate)");""",
    """            bool inlineCancelPrelim = mode == "cancelinline";
            if (inlineCancelPrelim)
            {
                Expect(stateAtYield == "Completed" && outcomeAtYield == 1 && ackedAtYield == 0,
                    $"cancelinline taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Completed/1/0 (outcome already published inline inside registration before suspend return; yield not yet acknowledged)");
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel,
                    $"cancelinline continuationEnter/After/result_at_yield={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=1/1/{DeferredSentinel} (continuation already ran inline during registration, before suspend return)");
                Expect(_inlineGateRet == 1 && QueryStatus(handle) == "Canceled",
                    $"cancelinline gateRet/status_at_yield={_inlineGateRet}/{QueryStatus(handle)} expected=1/Canceled (the SAME task canceled inside the active registration call)");
            }
            else
            {
                Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                    $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held until gate)");
            }""")
# continuationEnter==0 expect only for non-inline modes
rep('            if (mode == "cancel" || mode == "cancelmig" || mode == "cancelbefore" || mode == "fault" || mode == "after")',
    '            if (mode == "cancel" || mode == "cancelmig" || mode == "cancelbefore" || mode == "fault" || mode == "after")')
# bool vars
rep("""            bool earlyCancel = mode == "cancelbefore";
            bool cancelMode = mode == "cancel" || cancelMig || earlyCancel;""",
    """            bool earlyCancel = mode == "cancelbefore";
            bool inlineCancel = mode == "cancelinline";
            bool cancelMode = mode == "cancel" || cancelMig || earlyCancel || inlineCancel;""")
# inline branch after earlyCancel branch, before generic else
rep("""                signaled = deferredSignaled;
            }
            else
            {
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");""",
    """                signaled = deferredSignaled;
            }
            else if (inlineCancel)
            {
                expectedOrigin = 2;
                Console.WriteLine($"HOST_DEFERRED_OBSERVED_INLINE handle={handle} token={Ptr(token)} inlineAlready=True inlineGateRet={_inlineGateRet} outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} resume_count={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} continuationResult={_lastContinuationResult} continuationOsTid={_continuationOsTid} cancelExtracts={_cancelExtractCount} resultExtracts={_resultExtractCount} faultExtracts={_faultExtractCount} bridgeCancelCode={bridgeCancelCodeCalls()} bridgeIsCanceled={bridgeIsCanceledCalls()} bridgeRelease={bridgeReleaseCalls()} antecedentStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(_inlineGateRet == 1 && tokenOutcome(token) == 1 && tokenAcked(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && _continuationOsTid == callingOsTid && _continuationThread == callingThread && QueryStatus(handle) == "Canceled" && _cancelExtractCount == 0 && _resultExtractCount == 0 && _faultExtractCount == 0 && bridgeCancelCodeCalls() == 0 && bridgeIsCanceledCalls() == 0 && bridgeReleaseCalls() == 0,
                    $"cancelinline deferred outcome/acked/claim/resume/contEnter/contAfter/contResult/contOsTid/contThread/status/cancelExtracts/resultExtracts/faultExtracts/bridgeCancelCode/bridgeIsCanceled/bridgeRelease={tokenOutcome(token)}/{tokenAcked(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_continuationOsTid}/{_continuationThread}/{QueryStatus(handle)}/{_cancelExtractCount}/{_resultExtractCount}/{_faultExtractCount}/{bridgeCancelCodeCalls()}/{bridgeIsCanceledCalls()}/{bridgeReleaseCalls()} expected=1/0/0/0/1/1/{DeferredSentinel}/{callingOsTid}/{callingThread}/Canceled/0/0/0/0/0/0 (outcome published inline inside registration and deferred; no claim/resume/extraction of the active frame yet)");
                Expect(_continuationOsTid == callingOsTid,
                    $"inline continuation osTid={_continuationOsTid} expected same thread A={callingOsTid} (registration thread; distinguishes inline from another thread's callback between registration marks)");
                Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                ackResult = _ackYield(token);
                Console.WriteLine(
                    $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ackResult == CancelSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 1 && tokenClaim(token) == 1,
                    $"cancelinline ack_return ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={CancelSentinel}/1/1/1 (single ack claim resumed the same frame and delivered the inline-deferred canceled outcome)");
                cret = _inlineGateRet;
                signaled = true;
            }
            else
            {
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");""")
# signaled Expect message
rep('            Expect(signaled, earlyCancel ? "cancelbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");',
    '            Expect(signaled, earlyCancel ? "cancelbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : inlineCancel ? "cancelinline deferred publication observed inline during registration (delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");')
# continuation-result Expect branch for inline (before generic cancelMode branch)
rep("""            else if (cancelMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && ackResult == DeferredSentinel,""",
    """            else if (inlineCancel)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == CancelSentinel,
                    $"cancelinline continuation enter/after/deferredResult/ackResult={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{ackResult} expected=1/1/{DeferredSentinel}/{CancelSentinel} (continuation trampoline deferred inline during registration; ack claim delivered the canceled outcome; no managed exception crossed the C ABI)");
            }
            else if (cancelMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && ackResult == DeferredSentinel,""")
# probe_after Expect branch for inline
rep("""            else if (cancelMig)
            {
                Expect(probeAfterTid != probeBeforeTid""",
    """            else if (inlineCancel)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _cancelExtractOsTid,
                    $"cancelinline probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} cancelExtractOsTid={_cancelExtractOsTid} expected registration/ack thread A (inline publication and ack-claim resume on the same thread, same frame)");
            }
            else if (cancelMig)
            {
                Expect(probeAfterTid != probeBeforeTid""")
# RESULT fields
rep('earlyCancel={(earlyCancel ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} continuationResult={_lastContinuationResult}");',
    'earlyCancel={(earlyCancel ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} inlineCancel={(inlineCancel ? 1 : 0)} inlineAlready={(inlineCancel ? 1 : 0)} inlineGateRet={_inlineGateRet} continuationResult={_lastContinuationResult}");')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"host adapted sha256={sha(P)}")
assert '"cancelinline"' in t and "REGISTER_INLINE_GATE_BEFORE" in t and "HOST_DEFERRED_OBSERVED_INLINE" in t
print("adapt_host67 PASS")
