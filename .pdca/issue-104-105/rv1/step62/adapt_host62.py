#!/usr/bin/env python3
"""Step 62 host delta on the accepted step61 host (asserted replacements):
new pending mode faultbefore. Ordering: genuine suspension and ramp
return first (HOST_YIELD_OBSERVED Pending/outcome=0/acked=0), then the
SAME Task is faulted with BadMessageException BEFORE yield ack; the real
CLR continuation calls the native trampoline, publishes outcome=1
(stage=4 deferred, acked=0 claim=0 resume=0, no fault extraction yet),
and only then the host acknowledges yield, whose single claim resumes
the SAME frame on thread A (origin=2): probe_after on A, protected
Message read actually throws and is caught (code 31061), exactly one
terminal native fault. faultdiag/fault/after paths unchanged."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step62/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("// Step 61 managed host + adapter (boundary glue, managed side; step31 fault protocol plus the faultdiag diagnostic-failure mode).",
    "// Step 62 managed host + adapter (boundary glue, managed side; step31 fault protocol plus faultdiag after-ordering and the faultbefore early-fault ordering).")
rep('''//   after : same ack-first ordering with CompletePending(35) -- the''',
    '''//   faultbefore : fault-first ordering (step 62) -- after the ramp
//           returns the SAME task is faulted with BadMessageException
//           BEFORE the yield ack; its CLR continuation publishes the
//           outcome through the trampoline (stage 4 deferred, acked=0,
//           no resume/extraction yet); only then ack claims (origin=2)
//           and resumes the same frame on A, where the protected
//           Message read throws, is caught, and exactly one terminal
//           native fault (code 31061) is delivered.
//   after : same ack-first ordering with CompletePending(35) -- the''')
rep('        return m == "fault" || m == "faultdiag" || m == "after";',
    '        return m == "fault" || m == "faultdiag" || m == "faultbefore" || m == "after";')
rep('Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");',
    'Console.Error.WriteLine("usage: FaultHost <fault|faultdiag|faultbefore|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");')
rep('            if (mode == "fault" || mode == "faultdiag" || mode == "after")',
    '            if (mode == "fault" || mode == "faultdiag" || mode == "faultbefore" || mode == "after")')
# --- restructure ack/gate section: early-fault branch before ack ---
old_decl = """            int ackResult = int.MinValue;
            int expectedOrigin = 1;
            int dispatched = 0;
            bool faultMode = mode == "fault";
            bool diagMode = mode == "faultdiag";
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");"""
early_block = """            int ackResult = int.MinValue;
            int expectedOrigin = 1;
            int dispatched = 0;
            bool faultMode = mode == "fault";
            bool diagMode = mode == "faultdiag";
            bool earlyFault = mode == "faultbefore";
            bool deferredBeforeAck = false;
            int cret;
            bool signaled;
            if (earlyFault)
            {
                expectedOrigin = 2;
                Console.WriteLine($"HOST_FAULTING_GATE_BEFORE_ACK handle={handle} token={Ptr(token)} taskStatusBefore={QueryStatus(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(tokenAcked(token) == 0 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,
                    $"faultbefore pre-gate acked/outcome/claim={tokenAcked(token)}/{tokenOutcome(token)}/{tokenClaim(token)} expected=0/0/0 (ramp returned, yield NOT yet acknowledged)");
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.FaultPendingBadMessage();
#endif
                bool deferredSignaled = _deferredEvent.Wait(TimeSpan.FromSeconds(15));
                deferredBeforeAck = deferredSignaled;
                Console.WriteLine($"HOST_FAULT_GATE_DONE_BEFORE_ACK handle={handle} faultRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} resume_count={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} continuationResult={_lastContinuationResult} faultExtracts={_faultExtractCount} bridgeFaultCode={bridgeFaultCodeCalls()} bridgeIsFaulted={bridgeIsFaultedCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Faulted" && tokenAcked(token) == 0,
                    $"faultbefore gate ret/status/acked={cret}/{QueryStatus(handle)}/{tokenAcked(token)} expected=1/Faulted/0 (the SAME task faulted after ramp return but BEFORE yield acknowledgement)");
                Console.WriteLine($"HOST_DEFERRED_OBSERVED_BEFORE_ACK handle={handle} token={Ptr(token)} deferredSignaled={deferredSignaled} outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} resume_count={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} continuationResult={_lastContinuationResult} faultExtracts={_faultExtractCount} resultExtracts={_resultExtractCount} bridgeFaultCode={bridgeFaultCodeCalls()} bridgeIsFaulted={bridgeIsFaultedCalls()} antecedentStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(deferredSignaled && tokenOutcome(token) == 1 && tokenAcked(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && _faultExtractCount == 0 && _resultExtractCount == 0 && bridgeFaultCodeCalls() == 0 && bridgeIsFaultedCalls() == 0,
                    $"faultbefore deferred outcome/acked/claim/resume/contEnter/contAfter/contResult/faultExtracts/resultExtracts/bridgeFaultCode/bridgeIsFaulted={tokenOutcome(token)}/{tokenAcked(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{_faultExtractCount}/{_resultExtractCount}/{bridgeFaultCodeCalls()}/{bridgeIsFaultedCalls()} expected=1/0/0/0/1/1/{DeferredSentinel}/0/0/0/0 (outcome published and deferred by the continuation trampoline before ack; no premature resume, no frame re-entry, no diagnostic extraction yet)");
                Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                ackResult = _ackYield(token);
                Console.WriteLine(
                    $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ackResult == FaultSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 1 && tokenClaim(token) == 1,
                    $"faultbefore ack_return ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={FaultSentinel}/1/1/1 (single ack claim resumed the same frame and delivered the deferred fault)");
                signaled = deferredSignaled;
            }
            else
            {
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");"""
rep(old_decl, early_block)
rep("""            int cret;
            if (faultMode || diagMode)""",
    """            if (faultMode || diagMode)""")
rep("""            bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");""",
    """            signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            }
            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, earlyFault ? "faultbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");""")
# --- expectations: early fault uses diag extraction expectations ---
rep('            int expectedReprobe = (faultMode || diagMode) ? FaultSentinel : seed + 35;',
    '            int expectedReprobe = (faultMode || diagMode || earlyFault) ? FaultSentinel : seed + 35;')
rep("""            if (diagMode)
            {
                Expect(tres == FaultSentinel, $"faultdiag tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");""",
    """            if (diagMode || earlyFault)
            {
                Expect(tres == FaultSentinel, $"{mode} tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");""")
rep('''                    $"faultdiag kind/code={tfaultKind}/{tfaultCode} expected=2/{ExpectedDiagFaultCode} (status Faulted of the SAME task; diagnostic failure did not substitute the outcome)");''',
    '''                    $"{mode} kind/code={tfaultKind}/{tfaultCode} expected=2/{ExpectedDiagFaultCode} (status Faulted of the SAME task; diagnostic failure did not substitute the outcome)");''')
rep('''                    $"faultdiag extract count/type/message/diag/second/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultMessageDiag}/{_lastSecondType}/{_lastSecondMessage}/{_lastFaultCode} expected=1/InteropProbe.BadMessageException/<message-getter-threw>/caught-threw/System.InvalidOperationException/second-exception-from-Message-getter-step61-diag/{ExpectedDiagFaultCode}");''',
    '''                    $"{mode} extract count/type/message/diag/second/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultMessageDiag}/{_lastSecondType}/{_lastSecondMessage}/{_lastFaultCode} expected=1/InteropProbe.BadMessageException/<message-getter-threw>/caught-threw/System.InvalidOperationException/second-exception-from-Message-getter-step61-diag/{ExpectedDiagFaultCode}");''')
rep('''                    $"faultdiag result extracts managed/bridge={_resultExtractCount}/{bridgeResultCalls()} expected=0/0 (Task.Result never accessed on the faulted task)");''',
    '''                    $"{mode} result extracts managed/bridge={_resultExtractCount}/{bridgeResultCalls()} expected=0/0 (Task.Result never accessed on the faulted task)");''')
# continuation expectation branch
rep("""            if (faultMode || diagMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,""",
    """            if (earlyFault)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == FaultSentinel,
                    $"faultbefore continuation enter/after/deferredResult/ackResult={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{ackResult} expected=1/1/{DeferredSentinel}/{FaultSentinel} (continuation trampoline deferred before ack; ack claim delivered the fault; no managed exception crossed the C ABI)");
            }
            else if (faultMode || diagMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,""")
# probe_after thread expectation branch
rep("""            Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                $"probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");""",
    """            if (earlyFault)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid != _continuationOsTid,
                    $"faultbefore probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} expected ack thread A (ack-path claim resumed the same frame after deferred publication)");
            }
            else
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                    $"probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");
            }""")
rep("""            if (faultMode || diagMode)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bFaultQ == 1 && bFaultCode == 1 && bRel == 1 && bReg == 1,""",
    """            if (faultMode || diagMode || earlyFault)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bFaultQ == 1 && bFaultCode == 1 && bRel == 1 && bReg == 1,""")
rep("faultType={_lastFaultType} faultMessage={_lastFaultMessage} faultMessageDiag={_lastFaultMessageDiag} faultSecondType={_lastSecondType} faultSecondMessage={_lastSecondMessage}\");",
    "faultType={_lastFaultType} faultMessage={_lastFaultMessage} faultMessageDiag={_lastFaultMessageDiag} faultSecondType={_lastSecondType} faultSecondMessage={_lastSecondMessage} earlyFault={(earlyFault ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} continuationResult={_lastContinuationResult}\");")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"host adapted sha256={sha(P)}")
