#!/usr/bin/env python3
"""Derive step34 host/Program.cs from pristine step33 host:
adds mode=late teardown-before-completion lifecycle only.
Compiler/bridge unchanged; all other modes byte-preserved logic."""
import hashlib
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step34/host/Program.cs"
t=open(P,encoding="utf-8").read()
def must(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n==cnt,(n,cnt,old[:220])
    t=t.replace(old,new,cnt)

# H1 header comment
must("// // In every mode the resume segment extracts",
"""//   late (step 34): same ack-first pending ordering, but after the
//           proven yield acknowledgement and the loop dispatches the
//           loop owner performs TEARDOWN while the SAME task is still
//           WaitingForActivation: it destroys the suspended child and
//           parent frames exactly once, releases the opaque token
//           (bridge snapshots ptr/claim/result into its separate
//           retired registry, then frees the token allocation) and
//           releases the adapter GCHandle/Table entry exactly once.
//           Only THEN does the same Task terminally complete
//           (CompletePending(35)); the earlier registered CLR
//           continuation is actually invoked on a pool thread, passes
//           the same token value to @kolt_resume_token, and the
//           generated trampoline refuses it via the bridge retired
//           registry (stage 10, INT_MIN) BEFORE dereferencing the
//           freed token or touching the destroyed frames: no claim,
//           no resume, no result/fault/cancel extraction, no second
//           terminal outcome, no repeat destroy. Callback-needed data
//           lives separately from the destroyed frame/token: the
//           managed continuation closure (captured handle/taskId/token
//           values + antecedent Task object) and the bridge retired
//           registry records (pointer value + claim snapshot), both
//           outliving the freed native token/frames in this ordered
//           scenario. No simultaneous-race/ABA/GC claim is made.
// // In every mode the resume segment extracts""")

# H2 statics
must("    private static int _raceCancelOsTid = -1;",
"""    private static int _raceCancelOsTid = -1;
    private static ManualResetEventSlim _lateEvent;
    private static Task _lateAntecedent;
    private static Task<int> _lateTaskObj;""")

# H3 IsPendingMode
must('''        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel";''',
'''        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel" || m == "late";''')

# H4 usage
must("<cancel|fault|after|race-success|race-cancel|fastcompleted|obtain|nocall>",
     "<cancel|fault|after|race-success|race-cancel|late|fastcompleted|obtain|nocall>")

# H5 continuation delegate: store antecedent + identity line + late event on retired
must("            Interlocked.Increment(ref _continuationEnterCount);",
"""            Interlocked.Increment(ref _continuationEnterCount);
            _lateAntecedent = t;""")
must('''            Console.WriteLine(
                $"THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive={aAliveAtEnter} " +
                $"aOsTid={_aOsTidFromA} continuationOsTid={OsTid()} thread={ThreadId}");
            Console.Out.Flush();''',
'''            Console.WriteLine(
                $"THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive={aAliveAtEnter} " +
                $"aOsTid={_aOsTidFromA} continuationOsTid={OsTid()} thread={ThreadId}");
            Console.Out.Flush();
            Console.WriteLine(
                $"CLR_CONTINUATION_IDENTITY handle={id} taskId={taskId} token={Ptr(token)} " +
                $"antecedentTaskObjectId={t.Id} sameAsLateSnapshot={object.ReferenceEquals(t, _lateTaskObj)} " +
                $"antecedentStatus={t.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();''')
must('''                Console.WriteLine($"CLR_CONTINUATION_RETIRED handle={id} token={Ptr(token)} trampoline_result={r}");
                Console.Out.Flush();''',
'''                Console.WriteLine($"CLR_CONTINUATION_RETIRED handle={id} token={Ptr(token)} trampoline_result={r}");
                Console.Out.Flush();
                _lateEvent?.Set();''')

# H6 events init
must('''            _doneEvent = new ManualResetEventSlim(false);
            _deferredEvent = new ManualResetEventSlim(false);''',
'''            _doneEvent = new ManualResetEventSlim(false);
            _deferredEvent = new ManualResetEventSlim(false);
            _lateEvent = new ManualResetEventSlim(false);''')

# H7 continuation-enter-before-completion expectation covers late
must('if (mode == "cancel" || mode == "fault" || mode == "after" || mode == "race-success" || mode == "race-cancel")',
     'if (mode == "cancel" || mode == "fault" || mode == "after" || mode == "race-success" || mode == "race-cancel" || mode == "late")')

# H8 flags/locals
must('''            bool raceMode = raceSuccessMode || raceCancelMode;
            bool cancelOutcomeMode = cancelMode || raceCancelMode;''',
'''            bool raceMode = raceSuccessMode || raceCancelMode;
            bool cancelOutcomeMode = cancelMode || raceCancelMode;
            bool lateMode = mode == "late";
            int lateDestroyCount = 0;
            int lateRetiredClaimAtTeardown = -999;
            int lateTaskObjectId = -1;
            long lateHandleTaskId = -1;''')

LATE_GATE = r'''                // Step 34 controlled late-callback teardown: destroy/release
                // EVERYTHING while the SAME task is still pending, and only
                // then complete it. No token/frame dereference after release:
                // snapshots below are taken while live; after token release
                // only pointer-value bridge retired queries are used.
                _lateTaskObj = Reader.LastTask;
                lateTaskObjectId = _lateTaskObj != null ? _lateTaskObj.Id : -1;
                int claimBeforeTeardown = tokenClaim(token);
                int resumeCountBeforeTeardown = tokenResumeCount(token);
                int outcomeBeforeTeardown = tokenOutcome(token);
                int ackedBeforeTeardown = tokenAcked(token);
                Console.WriteLine($"HOST_LATE_TEARDOWN_BEGIN handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={lateTaskObjectId} taskStatusBefore={QueryStatus(handle)} invocationId={Reader.LastInvocationId} acked={ackedBeforeTeardown} outcome={outcomeBeforeTeardown} claim={claimBeforeTeardown} resumeCount={resumeCountBeforeTeardown} bridgeReleaseBefore={bridgeReleaseCalls()} bridgeResultBefore={bridgeResultCalls()} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenReleaseBefore={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && ackedBeforeTeardown == 1 && outcomeBeforeTeardown == 0 && claimBeforeTeardown == 0 && resumeCountBeforeTeardown == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0 && _continuationEnterCount == 0 && object.ReferenceEquals(_lateTaskObj, Reader.LastTask) && lateTaskObjectId > 0,
                    $"late teardown pre-state status/acked/outcome/claim/resumeCount/bridgeRelease/bridgeResult/continuationEnter/taskObjectId={QueryStatus(handle)}/{ackedBeforeTeardown}/{outcomeBeforeTeardown}/{claimBeforeTeardown}/{resumeCountBeforeTeardown}/{bridgeReleaseCalls()}/{bridgeResultCalls()}/{_continuationEnterCount}/{lateTaskObjectId} expected=WaitingForActivation/1/0/0/0/0/0/0/>0 (genuinely yielded pending operation, nothing claimed/released/resumed before teardown)");
                coroDestroy(childHdl); lateDestroyCount++;
                Console.WriteLine($"HOST_LATE_DESTROY_CHILD handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} destroyCountAfter={lateDestroyCount} taskStatus={QueryStatus(handle)} continuationEnter={_continuationEnterCount} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                coroDestroy(parentHdl); lateDestroyCount++;
                Console.WriteLine($"HOST_LATE_DESTROY_PARENT handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} destroyCountAfter={lateDestroyCount} taskStatus={QueryStatus(handle)} continuationEnter={_continuationEnterCount} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(lateDestroyCount == 2 && QueryStatus(handle) == "WaitingForActivation" && _continuationEnterCount == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                    $"late destroys count/status/continuationEnter/bridgeRelease/bridgeResult={lateDestroyCount}/{QueryStatus(handle)}/{_continuationEnterCount}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=2/WaitingForActivation/0/0/0 (frames destroyed exactly once each while the same Task is still pending; destroying a suspended frame resumes nothing)");
                // From here token/child/parent are never dereferenced again.
                // tokenRelease frees the token allocation after snapshotting
                // (ptr,claim,result) into the bridge retired registry, whose
                // storage is separate from the freed token/frames.
                lateHandleTaskId = QueryTaskId(handle);
                int trelLate = tokenRelease(token);
                Console.WriteLine($"HOST_LATE_TOKEN_RELEASE handle={handle} taskId={lateHandleTaskId} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} first={trelLate} bridgeTokenRelease={bridgeTokenReleaseCalls()} bridgeTokenCreate={bridgeTokenCreateCalls()} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                lateRetiredClaimAtTeardown = tokenRetiredClaim(token);
                int hrelLate = ReleaseHandle(handle);
                Console.WriteLine($"HOST_LATE_HANDLE_RELEASE handle={handle} taskId={lateHandleTaskId} token={Ptr(token)} first={hrelLate} liveRoots={Table.Count} releaseCount={_releaseCount} retiredClaimAtTeardown={lateRetiredClaimAtTeardown} taskStatusViaFixture={Reader.LastTask.Status} sameTaskObject={object.ReferenceEquals(_lateTaskObj, Reader.LastTask)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(trelLate == 1 && hrelLate == 1 && lateRetiredClaimAtTeardown == 0 && Table.Count == 0 && _releaseCount == 1 && _lateTaskObj.Status == TaskStatus.WaitingForActivation && object.ReferenceEquals(_lateTaskObj, Reader.LastTask),
                    $"late token/handle release firsts/retiredClaim/liveRoots/releaseCount/snapshotStatus={trelLate}/{hrelLate}/{lateRetiredClaimAtTeardown}/{Table.Count}/{_releaseCount}/{_lateTaskObj.Status} expected=1/1/0/0/1/WaitingForActivation (operation state freed while the same fixture Task is still pending; retired snapshot is pointer-value-only bridge registry data, claim still 0)");
                Console.WriteLine($"HOST_LATE_TEARDOWN_COMPLETE handle={handle} taskId={lateHandleTaskId} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={lateTaskObjectId} retiredClaim={lateRetiredClaimAtTeardown} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} bridgeRegister={bridgeRegisterCalls()} continuationEnter={_continuationEnterCount} taskStatus={_lateTaskObj.Status} destroys={lateDestroyCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_LATE_COMPLETING_GATE handle={handle} taskId={lateHandleTaskId} token={Ptr(token)} taskObjectId={lateTaskObjectId} taskStatusBefore={_lateTaskObj.Status} retiredClaim={lateRetiredClaimAtTeardown} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(35);
#endif
                Console.WriteLine($"HOST_LATE_GATE_COMPLETED handle={handle} taskId={lateHandleTaskId} token={Ptr(token)} completeRet={cret} taskStatus={_lateTaskObj.Status} sameTaskObject={object.ReferenceEquals(_lateTaskObj, Reader.LastTask)} continuationEnter={_continuationEnterCount} retiredClaim={tokenRetiredClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && _lateTaskObj.Status == TaskStatus.RanToCompletion && object.ReferenceEquals(_lateTaskObj, Reader.LastTask),
                    $"late completion ret/status/sameObject={cret}/{_lateTaskObj.Status}/{object.ReferenceEquals(_lateTaskObj, Reader.LastTask)} expected=1/RanToCompletion/True (the SAME Task terminally completes only after teardown; this TrySetResult is what will invoke the earlier registered continuation)");'''

# H9 gate branch
must('''            }
            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE''',
'''            }
            else if (lateMode)
            {
''' + LATE_GATE + '''
            }
            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE''')

# H10 wait branch
must('''            bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");''',
'''            bool signaled;
            if (lateMode)
            {
                signaled = _lateEvent.Wait(TimeSpan.FromSeconds(15));
                Console.WriteLine($"HOST_LATE_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            else
            {
                signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            }
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");''')
must("(continuation claimed and ran trampoline)", "(continuation ran the trampoline)")

LATE_BLOCK = r'''            if (lateMode)
            {
                // Actual late continuation already delivered (signaled via
                // _lateEvent from the retired branch). Token/frames are
                // freed; only pointer-value bridge queries from here.
                int retiredClaimAfterLate = tokenRetiredClaim(token);
                int trelLateSecond = tokenRelease(token);
                int hrelLateSecond = ReleaseHandle(handle);
                long bReadL = bridgeReadCalls();
                long bIsL = bridgeIsCompletedCalls();
                long bResL = bridgeResultCalls();
                long bRegL = bridgeRegisterCalls();
                long bFaultQL = bridgeIsFaultedCalls();
                long bFaultCodeL = bridgeFaultCodeCalls();
                long bCancelQL = bridgeIsCanceledCalls();
                long bCancelCodeL = bridgeCancelCodeCalls();
                long bRelL = bridgeReleaseCalls();
                Console.WriteLine($"HOST_LATE_OBSERVED handle={handle} taskId={lateHandleTaskId} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={lateTaskObjectId} retiredClaimAtTeardown={lateRetiredClaimAtTeardown} retiredClaimAfterLate={retiredClaimAfterLate} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} continuationOsTid={_continuationOsTid} loopOsTid={callingOsTid} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} antecedentStatus={(_lateAntecedent == null ? "null" : _lateAntecedent.Status.ToString())} sameTaskObject={object.ReferenceEquals(_lateAntecedent, _lateTaskObj)} fixtureStatus={Reader.LastTask.Status} destroys={lateDestroyCount} tokenReleaseSecond={trelLateSecond} handleReleaseSecond={hrelLateSecond} bridgeTokenRelease={bridgeTokenReleaseCalls()} releaseCount={_releaseCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(signaled && _continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == RetiredSentinel,
                    $"late continuation delivered exactly once signaled/enter/after/trampoline={signaled}/{_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=True/1/1/{RetiredSentinel} (the actual CLR continuation registered before teardown was invoked by the later completion and the trampoline returned the retired refusal, not a resume result)");
                Expect(_lateAntecedent != null && object.ReferenceEquals(_lateAntecedent, _lateTaskObj) && _lateAntecedent.Status == TaskStatus.RanToCompletion && Reader.LastTask.Status == TaskStatus.RanToCompletion,
                    $"late identity antecedentSameObject/status={object.ReferenceEquals(_lateAntecedent, _lateTaskObj)}/{(_lateAntecedent == null ? "null" : _lateAntecedent.Status.ToString())} fixtureStatus={Reader.LastTask.Status} expected=True/RanToCompletion/RanToCompletion (continuation antecedent is the identical Task object completed after teardown)");
                Expect(lateRetiredClaimAtTeardown == 0 && retiredClaimAfterLate == 0,
                    $"late retired claim snapshot before/after callback={lateRetiredClaimAtTeardown}/{retiredClaimAfterLate} expected=0/0 (pointer-value bridge snapshot unchanged by the late callback; no claim was granted)");
                Expect(bReadL == 1 && bIsL == 1 && bResL == 0 && bRegL == 1 && bFaultQL == 0 && bFaultCodeL == 0 && bCancelQL == 0 && bCancelCodeL == 0 && bRelL == 0,
                    $"late bridge counts read/isCompleted/result/register/isFaulted/faultCode/isCanceled/cancelCode/release={bReadL}/{bIsL}/{bResL}/{bRegL}/{bFaultQL}/{bFaultCodeL}/{bCancelQL}/{bCancelCodeL}/{bRelL} expected=1/1/0/1/0/0/0/0/0 (generated resume segment never ran: no result/fault/cancel extraction and no generated handle release after teardown)");
                Expect(_resultExtractCount == 0 && _faultExtractCount == 0 && _cancelExtractCount == 0 && _bridgeReleaseCallbackCount == 0,
                    $"late extracts result/fault/cancel/bridgeReleaseCallbacks={_resultExtractCount}/{_faultExtractCount}/{_cancelExtractCount}/{_bridgeReleaseCallbackCount} expected=0/0/0/0 (no second terminal outcome was produced by the late callback)");
                Expect(lateDestroyCount == 2 && trelLateSecond == 0 && hrelLateSecond == 0 && bridgeTokenReleaseCalls() == 1 && _releaseCount == 1 && Table.Count == 0,
                    $"late exactly-once destroys/tokenReleaseSecond/handleReleaseSecond/bridgeTokenRelease/releaseCount/liveRoots={lateDestroyCount}/{trelLateSecond}/{hrelLateSecond}/{bridgeTokenReleaseCalls()}/{_releaseCount}/{Table.Count} expected=2/0/0/1/1/0 (frames destroyed once in teardown, token and handle released once in teardown, late callback repeated neither)");
                Expect(_continuationOsTid > 0 && _continuationOsTid != callingOsTid && _aAliveAtContinuationEnter == 1,
                    $"late continuation thread osTid/loopOsTid/aAlive={_continuationOsTid}/{callingOsTid}/{_aAliveAtContinuationEnter} expected distinct/1 (actual continuation ran on a CLR pool thread after teardown while loop owner A was alive)");
                Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode=late result=none_retired seed={seed} invocations={Reader.InvocationCount} bridgeRead={bReadL} bridgeIsCompleted={bIsL} bridgeResult={bResL} bridgeRelease={bRelL} bridgeRegister={bRegL} bridgeIsFaulted={bFaultQL} bridgeFaultCode={bFaultCodeL} bridgeIsCanceled={bCancelQL} bridgeCancelCode={bCancelCodeL} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} claim=0 resume_count=0 origin=0 destroys={lateDestroyCount} tokenRelease=1/0 handleRelease=1/0 retiredClaim={retiredClaimAfterLate} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} taskObjectId={lateTaskObjectId} antecedentStatus={(_lateAntecedent == null ? "null" : _lateAntecedent.Status.ToString())} sameTaskObject={object.ReferenceEquals(_lateAntecedent, _lateTaskObj)} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} continuationOsTid={_continuationOsTid} aTid={callingOsTid}");
            }
            else
            {
'''

# H11 post-wait branch wrapper (pending tres anchor includes preceding Expect)
must('''            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation ran the trampoline)");

            int tres = tokenResult(token);''',
'''            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation ran the trampoline)");

''' + LATE_BLOCK + '''            int tres = tokenResult(token);''')
must('''raceCancelOsTid={_raceCancelOsTid}");
        }
        else if (mode == "fastcompleted")''',
'''raceCancelOsTid={_raceCancelOsTid}");
            }
        }
        else if (mode == "fastcompleted")''')

# H12 race joined/gate status via fixture LastTask (instrumentation only):
# the winner continuation may release the adapter handle on a pool thread
# before loop-owner A joins/prints, so Table QueryStatus can legitimately
# read Missing there; Reader.LastTask is the identical Task object.
must("loopOwnerOsTid={callingOsTid} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)}",
     "loopOwnerOsTid={callingOsTid} taskStatus={Reader.LastTask.Status} taskState={(Reader.LastTask.IsCompleted ? \"Completed\" : \"Pending\")} acked={tokenAcked(token)}")
must('Expect(QueryStatus(handle) == (raceSuccessMode ? "RanToCompletion" : "Canceled"),',
     'Expect(Reader.LastTask.Status.ToString() == (raceSuccessMode ? "RanToCompletion" : "Canceled"),')
must('$"race terminal status={QueryStatus(handle)} expected=',
     '$"race terminal status={Reader.LastTask.Status} expected=')
must('taskStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");\n                Console.Out.Flush();\n            }\n            else if (lateMode)',
     'taskStatus={Reader.LastTask.Status} thread={ThreadId} osTid={OsTid()}");\n                Console.Out.Flush();\n            }\n            else if (lateMode)')

open(P,"w",encoding="utf-8",newline="\n").write(t)
print("host adapted sha256", hashlib.sha256(open(P,'rb').read()).hexdigest(), "lines", len(t.splitlines()))
