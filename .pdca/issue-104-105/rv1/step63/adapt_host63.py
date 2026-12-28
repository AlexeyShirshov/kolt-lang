#!/usr/bin/env python3
"""Adapt step62 host (byte-identical in step63) to step63: add mode
faultinline only. The gate FaultPendingBadMessage() is invoked inside the
still-unreturned registration callback (before ContinueWith), on thread A;
with the faultinline fixture (TCS without RunContinuationsAsynchronously)
the ExecuteSynchronously continuation then runs inline during ContinueWith
and calls the native trampoline (stage4 deferred, no claim/resume/
extraction). After genuine suspension the single ack claim (origin=2)
resumes the same frame; the protected Message read (step61 callback,
unchanged) throws the step63 secondary exception and is caught.
All other modes unchanged."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step63/host/Program.cs"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# 1 header comment
rep("""//   after : same ack-first ordering with CompletePending(35) -- the""",
"""//   faultinline : inline ordering (step 63) -- the generated code
//           has already observed the SAME task pending at its
//           is_completed query; inside the still-unreturned
//           registration callback on thread A the host faults that
//           task with BadMessageException BEFORE ContinueWith. With
//           the faultinline fixture (TCS without
//           RunContinuationsAsynchronously) the ExecuteSynchronously
//           continuation runs inline during ContinueWith on A and
//           calls the native trampoline (stage 4 deferred, acked=0,
//           no claim/resume/extraction of the active frame). Only
//           after the genuine suspension returns and the host
//           acknowledges the yield, the single ack claim (origin=2)
//           resumes the same frame on A, where the protected Message
//           read throws the step63 secondary exception, is caught,
//           and exactly one terminal native fault (code 31061) is
//           delivered.
//   after : same ack-first ordering with CompletePending(35) -- the""")
# 2 const + field
rep("""    private const int ExpectedDiagFaultCode = 31061;       // BadMessageException with caught-throwing Message getter (step 61)""",
"""    private const int ExpectedDiagFaultCode = 31061;       // BadMessageException with caught-throwing Message getter (step 61)
    private const string ExpectedInlineSecondMessage = "second-exception-from-Message-getter-step63-diag"; // step 63 inline fixture secondary""")
rep("""    private static int _aAliveAtContinuationEnter = -1;""",
"""    private static int _aAliveAtContinuationEnter = -1;
    private static int _inlineGateRet = -1;""")
# 3 mode
rep("""        return m == "fault" || m == "faultdiag" || m == "faultbefore" || m == "after";""",
"""        return m == "fault" || m == "faultdiag" || m == "faultbefore" || m == "faultinline" || m == "after";""")
rep("""            Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|faultbefore|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""",
"""            Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|faultbefore|faultinline|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");""")
# 4 registration gate block
rep("""        int taskId = e.TaskId;
        Task continuation = e.Task.ContinueWith(t =>""",
"""        int taskId = e.TaskId;
        if (_mode == "faultinline")
        {
            // Controlled inline ordering (step 63): the generated code
            // already observed this task pending and selected the pending
            // branch (TASK_QUERY_COMPLETED completed=False). Faulting
            // the gate here -- inside the still-unreturned registration
            // call, on this same thread A, before ContinueWith -- makes
            // the ExecuteSynchronously continuation below run inline
            // during the ContinueWith registration itself (faultinline
            // fixture TCS has no RunContinuationsAsynchronously).
            Console.WriteLine(
                $"REGISTER_INLINE_GATE_BEFORE handle={id} taskId={taskId} token={Ptr(token)} " +
                $"taskCompletedBeforeGate={e.Task.IsCompleted} taskStatusBeforeGate={e.Task.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
#if COMPLETED_FIXTURE
            int igret = -1;
#else
            int igret = Reader.FaultPendingBadMessage();
#endif
            _inlineGateRet = igret;
            Console.WriteLine(
                $"REGISTER_INLINE_GATE_DONE handle={id} taskId={taskId} token={Ptr(token)} gateRet={igret} " +
                $"taskCompletedAfterGate={e.Task.IsCompleted} taskStatusAfterGate={e.Task.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
        }
        Task continuation = e.Task.ContinueWith(t =>""")
# 5 yield expectations
rep("""            Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held until gate)");""",
"""            bool inlineFaultPrelim = mode == "faultinline";
            if (inlineFaultPrelim)
            {
                Expect(stateAtYield == "Completed" && outcomeAtYield == 1 && ackedAtYield == 0,
                    $"faultinline taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Completed/1/0 (outcome already published inline inside registration before suspend return; yield not yet acknowledged)");
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel,
                    $"faultinline continuationEnter/After/result_at_yield={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=1/1/{DeferredSentinel} (continuation already ran inline during registration, before suspend return)");
                Expect(_inlineGateRet == 1 && QueryStatus(handle) == "Faulted",
                    $"faultinline gateRet/status_at_yield={_inlineGateRet}/{QueryStatus(handle)} expected=1/Faulted (the SAME task faulted inside the active registration call)");
            }
            else
            {
                Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                    $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held until gate)");
            }""")
# 6 bool decl
rep("""            bool earlyFault = mode == "faultbefore";""",
"""            bool earlyFault = mode == "faultbefore";
            bool inlineFault = mode == "faultinline";""")
# 7 inline branch before else
rep("""                signaled = deferredSignaled;
            }
            else
            {""",
"""                signaled = deferredSignaled;
            }
            else if (inlineFault)
            {
                expectedOrigin = 2;
                Console.WriteLine($"HOST_DEFERRED_OBSERVED_INLINE handle={handle} token={Ptr(token)} inlineAlready=True inlineGateRet={_inlineGateRet} outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} resume_count={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} continuationResult={_lastContinuationResult} continuationOsTid={_continuationOsTid} faultExtracts={_faultExtractCount} resultExtracts={_resultExtractCount} bridgeFaultCode={bridgeFaultCodeCalls()} bridgeIsFaulted={bridgeIsFaultedCalls()} antecedentStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(_inlineGateRet == 1 && tokenOutcome(token) == 1 && tokenAcked(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && _continuationOsTid == callingOsTid && _continuationThread == callingThread && QueryStatus(handle) == "Faulted" && _faultExtractCount == 0 && _resultExtractCount == 0 && bridgeFaultCodeCalls() == 0 && bridgeIsFaultedCalls() == 0,
                    $"faultinline deferred outcome/acked/claim/resume/contEnter/contAfter/contResult/contOsTid/contThread/status/faultExtracts/resultExtracts/bridgeFaultCode/bridgeIsFaulted={tokenOutcome(token)}/{tokenAcked(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_continuationOsTid}/{_continuationThread}/{QueryStatus(handle)}/{_faultExtractCount}/{_resultExtractCount}/{bridgeFaultCodeCalls()}/{bridgeIsFaultedCalls()} expected=1/0/0/0/1/1/{DeferredSentinel}/{callingOsTid}/{callingThread}/Faulted/0/0/0/0 (outcome published inline inside registration and deferred; no claim/resume/extraction of the active frame yet)");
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
                Expect(ackResult == FaultSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 1 && tokenClaim(token) == 1,
                    $"faultinline ack_return ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={FaultSentinel}/1/1/1 (single ack claim resumed the same frame and delivered the inline-deferred fault)");
                cret = _inlineGateRet;
                signaled = true;
            }
            else
            {""")
# 8 signaled message
rep("""            Expect(signaled, earlyFault ? "faultbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");""",
"""            Expect(signaled, earlyFault ? "faultbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : inlineFault ? "faultinline deferred publication observed inline during registration (delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");""")
# 9 diag block second-message variable
rep("""            if (diagMode || earlyFault)
            {
                Expect(tres == FaultSentinel, $"{mode} tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");""",
"""            string expectedSecondMessage = inlineFault ? ExpectedInlineSecondMessage : "second-exception-from-Message-getter-step61-diag";
            if (diagMode || earlyFault || inlineFault)
            {
                Expect(tres == FaultSentinel, $"{mode} tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");""")
rep("""                Expect(_faultExtractCount == 1 && _lastFaultType == "InteropProbe.BadMessageException" && _lastFaultMessage == "<message-getter-threw>" && _lastFaultMessageDiag == "caught-threw" && _lastSecondType == "System.InvalidOperationException" && _lastSecondMessage == "second-exception-from-Message-getter-step61-diag" && _lastFaultCode == ExpectedDiagFaultCode,
                    $"{mode} extract count/type/message/diag/second/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultMessageDiag}/{_lastSecondType}/{_lastSecondMessage}/{_lastFaultCode} expected=1/InteropProbe.BadMessageException/<message-getter-threw>/caught-threw/System.InvalidOperationException/second-exception-from-Message-getter-step61-diag/{ExpectedDiagFaultCode}");""",
"""                Expect(_faultExtractCount == 1 && _lastFaultType == "InteropProbe.BadMessageException" && _lastFaultMessage == "<message-getter-threw>" && _lastFaultMessageDiag == "caught-threw" && _lastSecondType == "System.InvalidOperationException" && _lastSecondMessage == expectedSecondMessage && _lastFaultCode == ExpectedDiagFaultCode,
                    $"{mode} extract count/type/message/diag/second/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultMessageDiag}/{_lastSecondType}/{_lastSecondMessage}/{_lastFaultCode} expected=1/InteropProbe.BadMessageException/<message-getter-threw>/caught-threw/System.InvalidOperationException/{expectedSecondMessage}/{ExpectedDiagFaultCode}");""")
# 10 continuation expected branch
rep("""            else if (faultMode || diagMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,""",
"""            else if (inlineFault)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == FaultSentinel,
                    $"faultinline continuation enter/after/deferredResult/ackResult={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{ackResult} expected=1/1/{DeferredSentinel}/{FaultSentinel} (continuation trampoline deferred inline during registration; ack claim delivered the fault; no managed exception crossed the C ABI)");
            }
            else if (faultMode || diagMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,""")
# 11 probe_after tid branch
rep("""            else
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,""",
"""            else if (inlineFault)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid == _continuationOsTid,
                    $"faultinline probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} expected registration/ack thread A (inline publication and ack-claim resume on the same thread, same frame)");
            }
            else
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,""")
# 12 replaceAll faultMode||diagMode||earlyFault conditions (expectedReprobe, bridges)
assert t.count("faultMode || diagMode || earlyFault")>=2
t=t.replace("faultMode || diagMode || earlyFault","faultMode || diagMode || earlyFault || inlineFault")
# 13 RESULT fields
rep("""earlyFault={(earlyFault ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} continuationResult={_lastContinuationResult}");""",
"""earlyFault={(earlyFault ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} inlineFault={(inlineFault ? 1 : 0)} inlineAlready={(inlineFault ? 1 : 0)} inlineGateRet={_inlineGateRet} continuationResult={_lastContinuationResult}");""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted host faultinline; size",os.path.getsize(P))
