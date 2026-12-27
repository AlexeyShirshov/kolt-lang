#!/usr/bin/env python3
"""Step31 host adaptation from the accepted step30 host copy (marker-based)."""
import os
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step31/host/Program.cs"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt,(t.count(old),old[:200])
    t=t.replace(old,new,cnt)
def slice_rep(start,new,end):
    global t
    i=t.find(start); assert i>=0,start[:120]
    j=t.find(end,i); assert j>i,end[:120]
    t=t[:i]+new+t[j:]

# header mode description
slice_rep("//   after : host acknowledges the yield first",
"""//   fault : host acknowledges the yield first (kolt_token_ack_yield
//           records the ack and defers, no outcome yet), executes
//           loop-affine work while pending, then faults the SAME task
//           via Reader.FaultPending() (TrySetException with the
//           controlled fixture InvalidOperationException
//           "kolt-step31-fixture-fault"). The CLR continuation on a
//           threadpool worker calls the native C ABI trampoline
//           @kolt_resume_token with the opaque token; it publishes the
//           outcome and claims the single resume. The generated resume
//           segment branches on kolt_clr_task_is_faulted BEFORE any
//           result extraction: on the fault branch it maps the stored
//           exception via kolt_clr_task_fault_code (managed callback
//           that never throws), releases the handle, and stores the
//           terminal native fault outcome result=-987654321,
//           fault_kind=2, fault_code=31031. No Task.Result access, no
//           managed exception unwinding through the C ABI, no seed+35.
//   after : same ack-first ordering with CompletePending(35) -- the
//           success regression on the same executable/library; the
//           resume segment takes the success branch (fault_kind=0).
// """,
"// In every mode the resume segment extracts")

rep("// Step 30 managed host + adapter (boundary glue, managed side).",
    "// Step 31 managed host + adapter (boundary glue, managed side).")
rep("""    private const int DeferredSentinel = int.MinValue + 1; // -2147483647
    private const int RetiredSentinel = int.MinValue;      // -2147483648""",
"""    private const int DeferredSentinel = int.MinValue + 1; // -2147483647
    private const int RetiredSentinel = int.MinValue;      // -2147483648
    private const int FaultSentinel = -987654321;          // terminal native fault outcome (step 31)
    private const int ExpectedFaultCode = 31031;           // controlled fixture exception mapping""")

rep("    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb);",
    "    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb, IntPtr isFaultedCb, IntPtr faultCodeCb);")

rep("    private static int _lastExtractedValue;",
"""    private static int _lastExtractedValue;
    private static long _faultExtractCount;
    private static string _lastFaultType = "";
    private static string _lastFaultMessage = "";
    private static int _lastFaultCode;""")

rep("    private static readonly RegisterCallbackFn RegisterDelegate = OnRegisterContinuationCallback;",
"""    private static readonly RegisterCallbackFn RegisterDelegate = OnRegisterContinuationCallback;
    private static readonly HandleIntCallbackFn IsFaultedDelegate = OnIsFaultedCallback;
    private static readonly HandleIntCallbackFn FaultCodeDelegate = OnFaultCodeCallback;""")

rep('        return m == "after" || m == "before" || m == "inline";',
    '        return m == "fault" || m == "after";')

# result callback: never access .Result on a faulted task; never throw across reverse P/Invoke
rep("""        int value = e.Task.Result;
        _resultExtractCount++;""",
"""        if (e.Task.Status == TaskStatus.Faulted)
        {
            Console.WriteLine(
                $"TASK_RESULT_FAULTED_GUARD handle={id} taskId={e.TaskId} status={e.Task.Status} " +
                $"thread={ThreadId} osTid={OsTid()} note=result_extraction_skipped_on_faulted_task");
            Console.Out.Flush();
            return FaultSentinel;
        }
        int value;
        try
        {
            value = e.Task.Result;
        }
        catch (Exception decodeEx)
        {
            // Never let a managed exception unwind through the native
            // bridge/C ABI frames: report a fault outcome instead.
            Console.WriteLine(
                $"TASK_RESULT_EXTRACT_THREW handle={id} taskId={e.TaskId} status={e.Task.Status} " +
                $"exceptionType={decodeEx.GetType().FullName} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return FaultSentinel;
        }
        _resultExtractCount++;""")

# fault callbacks inserted before OnReleaseCallback
rep("    private static int OnReleaseCallback(long id)",
"""    private static int OnIsFaultedCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"TASK_FAULT_QUERY_MISSING handle={id} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 0;
        }
        int faulted = 0;
        try
        {
            faulted = e.Task.Status == TaskStatus.Faulted ? 1 : 0;
        }
        catch (Exception decodeEx)
        {
            Console.WriteLine($"TASK_FAULT_QUERY_THREW handle={id} taskId={e.TaskId} exceptionType={decodeEx.GetType().FullName} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 0;
        }
        Console.WriteLine(
            $"TASK_FAULT_QUERY handle={id} taskId={e.TaskId} status={e.Task.Status} " +
            $"isFaulted={faulted} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return faulted;
    }

    private static int OnFaultCodeCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"TASK_FAULT_CODE_MISSING handle={id} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 31039;
        }
        try
        {
            TaskStatus status = e.Task.Status;
            if (status != TaskStatus.Faulted)
            {
                Console.WriteLine(
                    $"TASK_FAULT_CODE_NOT_FAULTED handle={id} taskId={e.TaskId} status={status} " +
                    $"thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                return 0;
            }
            // Task.Exception is a safe getter (returns the stored
            // AggregateException); .Result is never accessed here.
            Exception stored = e.Task.Exception;
            Exception inner = stored == null ? null : (stored.InnerException ?? stored);
            string innerType = inner == null ? "" : inner.GetType().FullName;
            string innerMessage = inner == null ? "" : inner.Message;
            int code = (innerType == "System.InvalidOperationException"
                        && innerMessage.Contains("kolt-step31-fixture-fault"))
                ? ExpectedFaultCode
                : 31030;
            _faultExtractCount++;
            _lastFaultType = innerType;
            _lastFaultMessage = innerMessage;
            _lastFaultCode = code;
            Console.WriteLine(
                $"TASK_FAULT_EXTRACT handle={id} taskId={e.TaskId} status={status} " +
                $"storedType={(stored == null ? "" : stored.GetType().FullName)} " +
                $"innerType={innerType} innerMessage={innerMessage} faultCode={code} " +
                $"fault_extracts={_faultExtractCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return code;
        }
        catch (Exception decodeEx)
        {
            Console.WriteLine(
                $"TASK_FAULT_CODE_THREW handle={id} taskId={e.TaskId} " +
                $"exceptionType={decodeEx.GetType().FullName} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 31039;
        }
    }

    private static int OnReleaseCallback(long id)""")

# remove inline register block
slice_rep('        if (_mode == "inline")\n        {\n            // Controlled inline ordering:',
"", "        Task continuation = e.Task.ContinueWith(t =>")

# QueryStatus helper before QueryTaskId
rep("    private static long QueryTaskId(long id)",
"""    private static string QueryStatus(long id)
    {
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            return "Missing";
        }
        return e.Task.Status.ToString();
    }

    private static long QueryTaskId(long id)""")

rep('Console.Error.WriteLine("usage: HandoffHost <after|before|inline|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");',
    'Console.Error.WriteLine("usage: FaultHost <fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");')

# bridge fault counters
rep("""        var bridgeRegisterCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_register_calls"));""",
"""        var bridgeRegisterCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_register_calls"));
        var bridgeIsFaultedCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_faulted_calls"));
        var bridgeFaultCodeCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_fault_code_calls"));""")

rep("        IntPtrIntFn tokenAAliveAtAfter = null;",
"""        IntPtrIntFn tokenAAliveAtAfter = null;
        IntPtrIntFn tokenFaultKind = null;
        IntPtrIntFn tokenFaultCode = null;""")

rep("""            tokenRetiredClaim = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_retired_claim"));""",
"""            tokenRetiredClaim = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_retired_claim"));
            tokenFaultKind = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_fault_kind"));
            tokenFaultCode = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_fault_code"));""")

rep("""        IntPtr registerPtr = Marshal.GetFunctionPointerForDelegate(RegisterDelegate);
        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr);""",
"""        IntPtr registerPtr = Marshal.GetFunctionPointerForDelegate(RegisterDelegate);
        IntPtr isFaultedPtr = Marshal.GetFunctionPointerForDelegate(IsFaultedDelegate);
        IntPtr faultCodePtr = Marshal.GetFunctionPointerForDelegate(FaultCodeDelegate);
        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr, isFaultedPtr, faultCodePtr);""")

# yield expectation: pending modes are fault/after, both Pending at yield
slice_rep('            if (mode == "inline")\n            {\n                Expect(stateAtYield == "Completed"',
"""            Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held until gate)");
""",
"            Expect(tokenDone(token) == 0")

rep("""            if (mode == "after")
            {
                Expect(_continuationEnterCount == 0,""",
"""            if (mode == "fault" || mode == "after")
            {
                Expect(_continuationEnterCount == 0,""")

# unified ack -> loop -> gate segment
GATE = r'''            int ackResult = int.MinValue;
            int expectedOrigin = 1;
            int dispatched = 0;
            bool faultMode = mode == "fault";
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            ackResult = _ackYield(token);
            Console.WriteLine(
                $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} " +
                $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                $"thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(ackResult == DeferredSentinel && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,
                $"ack_return ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={DeferredSentinel}/1/0/0 (yield acknowledgement proven BEFORE any gate; claim deferred until outcome)");

            // Loop-affine work unrelated to resume delivery is pumped
            // on this loop-owner thread while the Task is pending.
            var workQueue = new Queue<(int Id, string Label)>();
            workQueue.Enqueue((1, "lib-bytes"));
            workQueue.Enqueue((2, "lib-text"));
            workQueue.Enqueue((3, "payload-checksum"));
            while (workQueue.Count > 0)
            {
                (int itemId, string label) = workQueue.Dequeue();
                string workResult;
                if (label == "lib-bytes")
                {
                    byte[] bytes = File.ReadAllBytes(libPath);
                    long sum = 0;
                    foreach (byte b in bytes)
                    {
                        sum += b;
                    }
                    workResult = $"length={bytes.Length} checksum={sum}";
                }
                else if (label == "lib-text")
                {
                    string text = File.ReadAllText(libPath);
                    workResult = $"chars={text.Length} lines={text.Split('\n').Length}";
                }
                else
                {
                    string payload = "kolt-step31-unrelated-work";
                    long weighted = 0;
                    for (int i = 0; i < payload.Length; i++)
                    {
                        weighted += (long)(i + 1) * payload[i];
                    }
                    workResult = $"length={payload.Length} weighted={weighted}";
                }
                dispatched++;
                string st = QueryState(handle);
                Console.WriteLine(
                    $"LOOP_DISPATCH_EXECUTED item={itemId} label={label} {workResult} " +
                    $"handle={handle} taskState={st} taskStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine(
                    $"LOOP_PROGRESS iter={itemId} handle={handle} taskState={st} taskStatus={QueryStatus(handle)} tokenDone={tokenDone(token)} " +
                    $"claim={tokenClaim(token)} continuationEnter={_continuationEnterCount} dispatched={dispatched} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(st == "Pending" && tokenDone(token) == 0 && tokenClaim(token) == 0 && _continuationEnterCount == 0,
                    $"loop dispatch iter={itemId} taskState={st} tokenDone={tokenDone(token)} claim={tokenClaim(token)} expected=Pending/0/0 (unrelated work executed on loop owner while still pending, outcome held)");
            }
            Expect(dispatched == 3, $"loop dispatch count={dispatched} expected=3 (all queued unrelated work processed before gate)");

            int cret;
            if (faultMode)
            {
                Console.WriteLine($"HOST_FAULTING_GATE handle={handle} token={Ptr(token)} taskStatusBefore={QueryStatus(handle)} acked={tokenAcked(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.FaultPending();
#endif
                Console.WriteLine($"HOST_FAULT_GATE_DONE handle={handle} faultRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Faulted",
                    $"fault gate ret/status={cret}/{QueryStatus(handle)} expected=1/Faulted (the SAME task faulted only after the yield acknowledgement above)");
            }
            else
            {
                Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(35);
#endif
                Console.WriteLine($"HOST_GATE_COMPLETED completeRet={cret} taskStatus={QueryStatus(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");

'''
slice_rep("            int ackResult = int.MinValue;", GATE, "            int tres = tokenResult(token);")

# post-resume expectations
POST = r'''            Expect(tokenDone(token) == 0 || faultMode || tres != 0 || true,
                $"pending resume observed tokenDone={tokenDone(token)} (placeholder removed below)");
'''
# (placeholder intentionally unused; real block follows in a second slice)
slice_rep('            Expect(tres == seed + 35, $"pending tokenResult=',
r'''            int tfaultKind = tokenFaultKind(token);
            int tfaultCode = tokenFaultCode(token);
            int expectedReprobe = faultMode ? FaultSentinel : seed + 35;
            if (faultMode)
            {
                Expect(tres == FaultSentinel, $"fault tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");
                Expect(tfaultKind == 2 && tfaultCode == ExpectedFaultCode,
                    $"fault kind/code={tfaultKind}/{tfaultCode} expected=2/{ExpectedFaultCode}");
                Expect(_faultExtractCount == 1 && _lastFaultType == "System.InvalidOperationException" && _lastFaultMessage == "kolt-step31-fixture-fault" && _lastFaultCode == ExpectedFaultCode,
                    $"fault extract count/type/message/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultCode} expected=1/System.InvalidOperationException/kolt-step31-fixture-fault/{ExpectedFaultCode}");
                Expect(_resultExtractCount == 0 && bridgeResultCalls() == 0,
                    $"fault result extracts managed/bridge={_resultExtractCount}/{bridgeResultCalls()} expected=0/0 (Task.Result never accessed on the faulted task)");
            }
            else
            {
                Expect(tres == seed + 35, $"pending tokenResult={tres} expected=seed+35={seed + 35}");
                Expect(tfaultKind == 0 && tfaultCode == 0,
                    $"after fault kind/code={tfaultKind}/{tfaultCode} expected=0/0 (success branch records no fault)");
                Expect(_faultExtractCount == 0,
                    $"after fault extracts={_faultExtractCount} expected=0");
            }
            Expect(tdone == 1 && pdone2 == 1 && cdone2 == 1 && tchilddone == 1,
                $"pending done flags tokenDone={tdone} parentDone={pdone2} childDone={cdone2} childDoneField={tchilddone} expected=1/1/1/1");
            Expect(tclaim == 1 && tresumeCount == 1,
                $"pending trampoline claim={tclaim} resume_count={tresumeCount} expected=1/1 (exactly one resume)");
            Expect(torigin == expectedOrigin && tokenOutcome(token) == 1 && tokenAcked(token) == 1,
                $"pending claim origin={torigin} expected={expectedOrigin} outcome={tokenOutcome(token)} acked={tokenAcked(token)} expected=1/1 (single synchronized claim point arbitrated both flags)");
            if (faultMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == FaultSentinel && ackResult == DeferredSentinel,
                    $"fault continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} ackResult={ackResult} expected=1/1/{FaultSentinel}/{DeferredSentinel} (trampoline returned the native fault outcome; no managed exception crossed the C ABI)");
            }
            else
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + 35 && ackResult == DeferredSentinel,
                    $"after continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} ackResult={ackResult} expected=1/1/{seed + 35}/{DeferredSentinel}");
            }
            probeAfterTid = tokenAfterTid(token);
            probeAfterSeq = tokenAfterSeq(token);
            probeAAliveAtAfter = tokenAAliveAtAfter(token);
            Console.WriteLine(
                $"CORO_PROBE_AFTER_OBSERVED handle={handle} token={Ptr(token)} child={Ptr(childHdl)} " +
                $"beforeTid={probeBeforeTid} afterTid={probeAfterTid} aTid={probeATid} " +
                $"beforeSeq={probeBeforeSeq} afterSeq={probeAfterSeq} aAliveAtAfter={probeAAliveAtAfter} " +
                $"aAliveAtContinuationEnter={_aAliveAtContinuationEnter} continuationOsTid={_continuationOsTid} " +
                $"tokenChildNow={Ptr(tokenChild(token))} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(probeAfterSeq == 1 && probeBeforeSeq == 1,
                $"probe_after seq={probeAfterSeq} beforeSeq={probeBeforeSeq} expected=1/1 (resume segment entered exactly once)");
            Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                $"probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");
            Expect(probeAAliveAtAfter == 1 && _aAliveAtContinuationEnter == 1,
                $"probe A alive aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} expected=1/1");
            Expect(tokenChild(token) == childHdl && probeATid == callingOsTid,
                $"same-frame tokenChild={Ptr(tokenChild(token))} equals pre-suspension child={Ptr(childHdl)} and probe aTid={probeATid} equals A={callingOsTid}");
            int reprobe = _resumeToken(token);
            int claimAfterReprobe = tokenClaim(token);
            int resumeCountAfterReprobe = tokenResumeCount(token);
            Console.WriteLine($"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} claim_after={claimAfterReprobe} resume_count_after={resumeCountAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(reprobe == expectedReprobe && claimAfterReprobe == 1 && resumeCountAfterReprobe == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1,
                $"pending trampoline reprobe result={reprobe} claim={claimAfterReprobe} resume_count={resumeCountAfterReprobe} expected={expectedReprobe}/1/1 (claim guard refuses second resume, no re-entry)");
            long bRead = bridgeReadCalls();
            long bIs = bridgeIsCompletedCalls();
            long bRes = bridgeResultCalls();
            long bRel = bridgeReleaseCalls();
            long bReg = bridgeRegisterCalls();
            long bFaultQ = bridgeIsFaultedCalls();
            long bFaultCode = bridgeFaultCodeCalls();
            Console.WriteLine($"HOST_AFTER_RESUME_COUNTS bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} bridgeIsFaulted={bFaultQ} bridgeFaultCode={bFaultCode} queries={_isCompletedQueryCount} extracts={_resultExtractCount} faultExtracts={_faultExtractCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (faultMode)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bFaultQ == 1 && bFaultCode == 1 && bRel == 1 && bReg == 1,
                    $"fault bridges read/isCompleted/result/release/register/isFaulted/faultCode={bRead}/{bIs}/{bRes}/{bRel}/{bReg}/{bFaultQ}/{bFaultCode} expected=1/1/0/1/1/1/1 (single query, fault mapped instead of result extraction)");
                Expect(_resultExtractCount == 0 && _faultExtractCount == 1,
                    $"fault extracts result/fault={_resultExtractCount}/{_faultExtractCount} expected=0/1");
            }
            else
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 1 && bFaultQ == 1 && bFaultCode == 0 && bRel == 1 && bReg == 1,
                    $"after bridges read/isCompleted/result/release/register/isFaulted/faultCode={bRead}/{bIs}/{bRes}/{bRel}/{bReg}/{bFaultQ}/{bFaultCode} expected=1/1/1/1/1/1/0 (single query, success extraction)");
                Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == 35,
                    $"after extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/35");
            }

''',
"            int destroyCount = 0;")

# pending RESULT line fault-aware
i=t.find('            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres}')
assert i>=0
j=t.find("\n",i)
newline = ('            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} ' +
 'invocations={Reader.InvocationCount} bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} ' +
 'bridgeIsFaulted={bFaultQ} bridgeFaultCode={bFaultCode} continuationEnter={_continuationEnterCount} claim={tclaim} origin={torigin} resume_count={tresumeCount} ' +
 'ack_result={ackResult} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredAck={retiredAck} retiredClaim={retiredClaimAfter} ' +
 'loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} aTid={probeATid} beforeTid={probeBeforeTid} afterTid={probeAfterTid} ' +
 'probeBeforeSeq={probeBeforeSeq} probeAfterSeq={probeAfterSeq} aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} ' +
 'faultKind={tfaultKind} faultCode={tfaultCode} faultExtracts={_faultExtractCount} resultExtracts={_resultExtractCount} ' +
 'faultType={_lastFaultType} faultMessage={_lastFaultMessage} taskStatus={QueryStatus(handle)}");')
t=t[:i]+newline+t[j:]

# fastcompleted: fault fields stay zero
rep("""            Expect(tokenOutcome(token) == 0 && tokenAcked(token) == 0,
                $"fastcompleted outcome/acked={tokenOutcome(token)}/{tokenAcked(token)} expected=0/0 (claim protocol never engaged)");""",
"""            Expect(tokenOutcome(token) == 0 && tokenAcked(token) == 0,
                $"fastcompleted outcome/acked={tokenOutcome(token)}/{tokenAcked(token)} expected=0/0 (claim protocol never engaged)");
            Expect(tokenFaultKind(token) == 0 && tokenFaultCode(token) == 0 && bridgeIsFaultedCalls() == 0 && bridgeFaultCodeCalls() == 0,
                $"fastcompleted faultKind/code/queries={tokenFaultKind(token)}/{tokenFaultCode(token)}/{bridgeIsFaultedCalls()}/{bridgeFaultCodeCalls()} expected=0/0/0/0 (no fault query on the completed fast path)");""")

# keepalive new delegates
rep("""        GC.KeepAlive(RegisterDelegate);""",
"""        GC.KeepAlive(RegisterDelegate);
        GC.KeepAlive(IsFaultedDelegate);
        GC.KeepAlive(FaultCodeDelegate);""")

assert '"before"' not in t.split("private static bool IsPendingMode")[1].split("private static int ThreadId")[0], "before mode remains"
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("host adapted, bytes", os.path.getsize(P))
