using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using InteropProbe;

// Step 32 managed host + adapter (boundary glue, managed side).
//
// Pending modes run the generated coroutine on a dedicated loop-owner
// thread A (supervisor main thread spawns and joins A). On A the
// generated coroutine obtains the real Reader task, registers a CLR
// continuation on the opaque token through the bridge, records its
// actual OS TID inside the coroutine immediately before suspending,
// and suspends -- the caller returns the parent frame handle. Three
// controlled outcome-publication orderings then exercise the single
// synchronized claim point in the generated code (@kolt_token_try_claim_resume):
//
//   cancel: host acknowledges the yield first (kolt_token_ack_yield
//           records the ack and defers, no outcome yet), executes
//           loop-affine work while pending, then REQUESTS cancellation
//           of the SAME task via Reader.RequestCancelPending()
//           (CancellationTokenSource.Cancel(); the fixture token
//           callback transitions the same TCS to terminal Canceled and
//           the method returns 1 only when IsCanceled is observed --
//           the request alone is never credited). The CLR continuation
//           on a threadpool worker calls the native C ABI trampoline
//           @kolt_resume_token with the opaque token; it publishes the
//           outcome and claims the single resume. The generated resume
//           segment branches on kolt_clr_task_is_canceled BEFORE the
//           faulted query and before any result extraction: on the
//           cancel branch it maps the terminal Canceled state via
//           kolt_clr_task_cancel_code (managed callback that reads
//           Status/IsCanceled only and never throws), releases the
//           handle, and stores the terminal native canceled outcome
//           result=-987654322, outcome_kind=3, outcome_code=32031,
//           cancel_flag=1. No Task.Result access, no managed exception
//           unwinding through the C ABI, no seed+35. The cancellation
//           request itself releases nothing: the handle is released
//           only by the generated cancel segment, after the cancel
//           code has been extracted, and it is released exactly once.
//   cancelmig: cancellation-path migration (step 65) -- the step-32
//           cancel ack-first ordering credited for A->B transfer: the
//           generated coroutine suspends on loop-owner A (probe_before
//           TID A), yield is acknowledged (stage5 deferred, loop
//           progress while Pending), only then the SAME task is
//           canceled (RequestCancelPending, code 32031); its CLR
//           continuation runs on a distinct thread-pool thread B
//           (fixture TCS with RunContinuationsAsynchronously), calls
//           the native C ABI trampoline (stage1/stage6 origin=1), and
//           the SAME frame resumes on B -- probe_after, the first
//           resume-segment instruction inside the generated coroutine,
//           records TID B != A with A still alive -- where the cancel
//           branch extracts the terminal Canceled state exactly once
//           (recorded cancelExtractOsTid == probe_after TID) and the
//           native caller receives exactly one canceled outcome
//           (kind=3, code=32031), distinct from fault and success.
//   cancelbefore: early-cancel ordering (step 66) -- mirror of the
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
//   cancelinline: inline ordering (step 67) -- mirror of the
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
//   fault : host acknowledges the yield first (kolt_token_ack_yield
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
// // In every mode the resume segment extracts the result of the same
// rooted handle, adds the frame-reloaded seed, and the claiming entry
// returns exactly one result. A live reprobe is refused by the claim
// guard (stage 9); after the token is released, both entries are
// refused by the bridge retired registry (stage 10, INT_MIN sentinel)
// without dereferencing the retired token. Fastcompleted mode is the
// completed fast-path control (no registration, no claim); obtain is
// the Task-only control; nocall is the source-sensitivity control.
internal static class Program
{
    private const int DeferredSentinel = int.MinValue + 1; // -2147483647
    private const int RetiredSentinel = int.MinValue;      // -2147483648
    private const int FaultSentinel = -987654321;          // terminal native fault outcome (step 31)
    private const int ExpectedFaultCode = 31031;           // controlled fixture exception mapping
    private const int CancelSentinel = -987654322;         // terminal native canceled outcome (step 32)
    private const int ExpectedCancelCode = 32031;          // controlled fixture cancellation mapping

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr CallerCoroFn(int seed);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int CallerIntFn(int seed);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ObtainTaskFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int ResumeTokenFn(IntPtr token);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int IntPtrIntFn(IntPtr p);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr IntPtrPtrFn(IntPtr p);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void PtrVoidFn(IntPtr p);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr NoArgPtrFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ReadCallbackFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int HandleIntCallbackFn(long handle);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int RegisterCallbackFn(long handle, IntPtr token);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb, IntPtr isFaultedCb, IntPtr faultCodeCb, IntPtr isCanceledCb, IntPtr cancelCodeCb);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void SetATidFn(int tid);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long BridgeCountFn();

    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();

    private sealed class Entry
    {
        public GCHandle Root;
        public Task<int> Task;
        public int TaskId;
        public Task Continuation;
    }

    private static readonly Dictionary<long, Entry> Table = new Dictionary<long, Entry>();
    private static readonly List<Task> Continuations = new List<Task>();
    private static long _nextId;
    private static long _lastHandleIssued;
    private static long _allocRoots;
    private static long _releaseCount;
    private static long _isCompletedQueryCount;
    private static bool _lastQueryCompleted;
    private static long _resultExtractCount;
    private static int _lastExtractedValue;
    private static long _faultExtractCount;
    private static string _lastFaultType = "";
    private static string _lastFaultMessage = "";
    private static int _lastFaultCode;
    private static long _cancelExtractCount;
    private static int _cancelExtractOsTid = -1;
    private static int _lastCancelCode;
    private static bool _extractCompletedBefore;
    private static long _bridgeReleaseCallbackCount;
    private static long _registerCount;
    private static long _continuationEnterCount;
    private static long _continuationAfterCount;
    private static int _lastContinuationResult;
    private static int _continuationThread = -1;
    private static int _continuationOsTid = -1;
    private static int _callbackThread = -1;
    private static int _failures;
    private static ManualResetEventSlim _doneEvent;
    private static ManualResetEventSlim _deferredEvent;
    private static ResumeTokenFn _resumeToken;
    private static ResumeTokenFn _ackYield;
    private static string _mode = "";
    private static bool _supervisorLaunchedA;
    private static Thread _loopThreadA;
    private static int _aOsTidFromA = -1;
    private static int _aAliveAtContinuationEnter = -1;
    private static int _inlineGateRet = -1;

    // Delegate instances are rooted in static fields for the process
    // lifetime (native function pointers do not root them).
    private static readonly ReadCallbackFn ReadDelegate = OnReadAsyncCallback;
    private static readonly HandleIntCallbackFn IsCompletedDelegate = OnIsCompletedCallback;
    private static readonly HandleIntCallbackFn ResultDelegate = OnResultCallback;
    private static readonly HandleIntCallbackFn ReleaseDelegate = OnReleaseCallback;
    private static readonly RegisterCallbackFn RegisterDelegate = OnRegisterContinuationCallback;
    private static readonly HandleIntCallbackFn IsFaultedDelegate = OnIsFaultedCallback;
    private static readonly HandleIntCallbackFn FaultCodeDelegate = OnFaultCodeCallback;
    private static readonly HandleIntCallbackFn IsCanceledDelegate = OnIsCanceledCallback;
    private static readonly HandleIntCallbackFn CancelCodeDelegate = OnCancelCodeCallback;

    private static bool IsPendingMode(string m)
    {
        return m == "cancel" || m == "cancelmig" || m == "cancelbefore" || m == "cancelinline" || m == "fault" || m == "after";
    }

    private static int ThreadId
    {
        get { return Thread.CurrentThread.ManagedThreadId; }
    }

    private static int OsTid()
    {
        try { return gettid(); } catch { return -1; }
    }

    private static string Ptr(IntPtr p)
    {
        return "0x" + p.ToInt64().ToString("x");
    }

    private static void Expect(bool condition, string label)
    {
        Console.WriteLine((condition ? "CHECK_PASS " : "CHECK_FAIL ") + label);
        Console.Out.Flush();
        if (!condition)
        {
            _failures++;
        }
    }

    private static void NoteCallbackThread()
    {
        if (_callbackThread < 0)
        {
            _callbackThread = ThreadId;
        }
    }

    private static long OnReadAsyncCallback()
    {
        NoteCallbackThread();
        Console.WriteLine($"CALLBACK_ENTER invocations_before={Reader.InvocationCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        Task<int> task = Reader.ReadAsync();
        int taskId = Reader.LastInvocationId;
        long id = ++_nextId;
        _lastHandleIssued = id;
        GCHandle root = GCHandle.Alloc(task, GCHandleType.Normal);
        Table[id] = new Entry { Root = root, Task = task, TaskId = taskId };
        _allocRoots++;
        Console.WriteLine(
            $"CALLBACK_AFTER_READER invocations={Reader.InvocationCount} handle={id} " +
            $"taskId={taskId} completed={task.IsCompleted} status={task.Status} " +
            $"sameAsLast={object.ReferenceEquals(task, Reader.LastTask)} " +
            $"liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return id;
    }

    private static int OnIsCompletedCallback(long id)
    {
        NoteCallbackThread();
        _isCompletedQueryCount++;
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            _lastQueryCompleted = false;
            Console.WriteLine($"TASK_QUERY_MISSING handle={id} queries={_isCompletedQueryCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 0;
        }
        _lastQueryCompleted = e.Task.IsCompleted;
        Console.WriteLine(
            $"TASK_QUERY_COMPLETED handle={id} taskId={e.TaskId} " +
            $"completed={e.Task.IsCompleted} status={e.Task.Status} " +
            $"queries={_isCompletedQueryCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return e.Task.IsCompleted ? 1 : 0;
    }

    private static int OnResultCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"TASK_RESULT_MISSING handle={id} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return int.MinValue;
        }
        bool completedBefore = e.Task.IsCompleted;
        _extractCompletedBefore = completedBefore;
        Console.WriteLine(
            $"TASK_RESULT_ENTER handle={id} taskId={e.TaskId} " +
            $"completed_before_extract={completedBefore} status={e.Task.Status} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        if (!completedBefore)
        {
            Console.WriteLine($"TASK_RESULT_WHILE_PENDING handle={id} taskId={e.TaskId}");
            Console.Out.Flush();
            return int.MinValue;
        }
        if (e.Task.Status == TaskStatus.Canceled)
        {
            Console.WriteLine(
                $"TASK_RESULT_CANCELED_GUARD handle={id} taskId={e.TaskId} status={e.Task.Status} " +
                $"thread={ThreadId} osTid={OsTid()} note=result_extraction_skipped_on_canceled_task");
            Console.Out.Flush();
            return CancelSentinel;
        }
        if (e.Task.Status == TaskStatus.Faulted)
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
        _resultExtractCount++;
        _lastExtractedValue = value;
        Console.WriteLine(
            $"TASK_RESULT_EXTRACT handle={id} taskId={e.TaskId} " +
            $"completed_before_extract=True result={value} " +
            $"path=direct_completed_extraction extraction_count={_resultExtractCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return value;
    }

    private static int OnIsFaultedCallback(long id)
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

    private static int OnIsCanceledCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"TASK_CANCEL_QUERY_MISSING handle={id} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 0;
        }
        int canceled = 0;
        try
        {
            canceled = e.Task.Status == TaskStatus.Canceled ? 1 : 0;
        }
        catch (Exception decodeEx)
        {
            Console.WriteLine($"TASK_CANCEL_QUERY_THREW handle={id} taskId={e.TaskId} exceptionType={decodeEx.GetType().FullName} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 0;
        }
        Console.WriteLine(
            $"TASK_CANCEL_QUERY handle={id} taskId={e.TaskId} status={e.Task.Status} " +
            $"isCanceled={canceled} taskIsCanceled={e.Task.IsCanceled} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return canceled;
    }

    private static int OnCancelCodeCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"TASK_CANCEL_CODE_MISSING handle={id} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 32039;
        }
        try
        {
            TaskStatus status = e.Task.Status;
            bool isCanceled = e.Task.IsCanceled;
            if (status != TaskStatus.Canceled || !isCanceled)
            {
                Console.WriteLine(
                    $"TASK_CANCEL_CODE_NOT_CANCELED handle={id} taskId={e.TaskId} status={status} " +
                    $"isCanceled={isCanceled} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                return 0;
            }
            // Reads Status/IsCanceled only: .Result (which would throw
            // on a canceled task) and .Exception are never accessed
            // here, and this callback never throws, so no managed
            // exception can unwind through the C ABI.
            int code = ExpectedCancelCode;
            _cancelExtractCount++;
            _lastCancelCode = code;
            _cancelExtractOsTid = OsTid();
            Console.WriteLine(
                $"TASK_CANCEL_EXTRACT handle={id} taskId={e.TaskId} status={status} " +
                $"isCanceled={isCanceled} cancelCode={code} " +
                $"cancel_extracts={_cancelExtractCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return code;
        }
        catch (Exception decodeEx)
        {
            Console.WriteLine(
                $"TASK_CANCEL_CODE_THREW handle={id} taskId={e.TaskId} " +
                $"exceptionType={decodeEx.GetType().FullName} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 32039;
        }
    }

    private static int OnReleaseCallback(long id)
    {
        NoteCallbackThread();
        _bridgeReleaseCallbackCount++;
        int ret = ReleaseHandle(id);
        Console.WriteLine($"TASK_RELEASE_CALLBACK handle={id} ret={ret} bridge_release_callbacks={_bridgeReleaseCallbackCount} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return ret;
    }

    private static int OnRegisterContinuationCallback(long id, IntPtr token)
    {
        NoteCallbackThread();
        _registerCount++;
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"CONTINUATION_REGISTER_MISSING handle={id} token={Ptr(token)} registrations={_registerCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 0;
        }
        int taskId = e.TaskId;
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
        Task continuation = e.Task.ContinueWith(t =>
        {
            Interlocked.Increment(ref _continuationEnterCount);
            _continuationThread = ThreadId;
            _continuationOsTid = OsTid();
            Console.WriteLine(
                $"CLR_CONTINUATION_ENTER handle={id} taskId={taskId} token={Ptr(token)} " +
                $"antecedentStatus={t.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            bool aAliveAtEnter = _loopThreadA != null && _loopThreadA.IsAlive;
            _aAliveAtContinuationEnter = aAliveAtEnter ? 1 : 0;
            Console.WriteLine(
                $"THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive={aAliveAtEnter} " +
                $"aOsTid={_aOsTidFromA} continuationOsTid={OsTid()} thread={ThreadId}");
            Console.Out.Flush();
            int r = _resumeToken(token);
            _lastContinuationResult = r;
            Interlocked.Increment(ref _continuationAfterCount);
            Console.WriteLine(
                $"CLR_CONTINUATION_AFTER_TRAMPOLINE handle={id} taskId={taskId} token={Ptr(token)} " +
                $"trampoline_result={r} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (r == DeferredSentinel)
            {
                Console.WriteLine(
                    $"CLR_CONTINUATION_DEFERRED handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"trampoline_result={r} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                _deferredEvent?.Set();
            }
            else if (r == RetiredSentinel)
            {
                Console.WriteLine($"CLR_CONTINUATION_RETIRED handle={id} token={Ptr(token)} trampoline_result={r}");
                Console.Out.Flush();
            }
            else
            {
                _doneEvent?.Set();
            }
        }, CancellationToken.None, TaskContinuationOptions.ExecuteSynchronously, TaskScheduler.Default);
        e.Continuation = continuation;
        lock (Continuations) { Continuations.Add(continuation); }
        Console.WriteLine(
            $"CONTINUATION_REGISTERED handle={id} taskId={taskId} token={Ptr(token)} " +
            $"registrations={_registerCount} antecedentCompleted={e.Task.IsCompleted} " +
            $"continuationEnterSoFar={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 1;
    }

    private static string QueryState(long id)
    {
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            return "Missing";
        }
        return e.Task.IsCompleted ? "Completed" : "Pending";
    }

    private static string QueryStatus(long id)
    {
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            return "Missing";
        }
        return e.Task.Status.ToString();
    }

    private static long QueryTaskId(long id)
    {
        return (id != 0 && Table.TryGetValue(id, out Entry e)) ? e.TaskId : -1;
    }

    private static int ReleaseHandle(long id)
    {
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            return 0;
        }
        Table.Remove(id);
        e.Root.Free();
        _releaseCount++;
        return 1;
    }

    private static int Main(string[] args)
    {
        if (args.Length < 2 || !(IsPendingMode(args[0]) || args[0] == "fastcompleted" || args[0] == "obtain" || args[0] == "nocall"))
        {
            Console.Error.WriteLine("usage: CancelHost <cancel|cancelmig|cancelbefore|cancelinline|fault|after|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");
            return 2;
        }
        string mode = args[0];
        _mode = mode;
        bool pending = IsPendingMode(mode);
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        if (needsSeed && args.Length != 3)
        {
            Console.Error.WriteLine("usage: mode requires a seed argument");
            return 2;
        }
        if (!needsSeed && args.Length != 2)
        {
            Console.Error.WriteLine("usage: mode takes no seed argument");
            return 2;
        }
        if (needsSeed && !int.TryParse(args[2], out seed))
        {
            Console.Error.WriteLine("usage: seed must be an integer");
            return 2;
        }
        if (pending && !_supervisorLaunchedA)
        {
            _supervisorLaunchedA = true;
            Console.WriteLine($"SUPERVISOR_START mode={mode} seed={seed} mainThread={ThreadId} mainManagedId={Thread.CurrentThread.ManagedThreadId} mainOsTid={OsTid()} lib={libPath}");
            Console.Out.Flush();
            int innerExit = 11;
            _loopThreadA = new Thread(() => { innerExit = Main(args); });
            _loopThreadA.Name = "loop-owner-A";
            _loopThreadA.IsBackground = false;
            _loopThreadA.Start();
            bool joined = _loopThreadA.Join(TimeSpan.FromSeconds(30));
            Console.WriteLine($"SUPERVISOR_JOINED joined={joined} aThreadAliveAfterJoin={_loopThreadA.IsAlive} aOsTid={_aOsTidFromA} innerExit={innerExit}");
            Console.Out.Flush();
            return joined ? innerExit : 12;
        }
        if (pending)
        {
            _aOsTidFromA = OsTid();
            Console.WriteLine($"THREAD_A_ENTER name={Thread.CurrentThread.Name} thread={ThreadId} osTid={OsTid()} managedId={Thread.CurrentThread.ManagedThreadId}");
            Console.Out.Flush();
            Expect(Thread.CurrentThread.Name == "loop-owner-A", $"threadA name={Thread.CurrentThread.Name} expected=loop-owner-A");
        }
        Console.WriteLine($"HOST_START mode={mode} lib={libPath} seed={seed} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();

        IntPtr lib = NativeLibrary.Load(libPath);
        var setCallbacks = Marshal.GetDelegateForFunctionPointer<SetCallbacksFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_set_callbacks"));
        var bridgeReadCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_read_calls"));
        var bridgeIsCompletedCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_completed_calls"));
        var bridgeResultCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_result_calls"));
        var bridgeReleaseCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_release_calls"));
        var bridgeRegisterCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_register_calls"));
        var bridgeIsFaultedCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_faulted_calls"));
        var bridgeFaultCodeCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_fault_code_calls"));
        var bridgeIsCanceledCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_canceled_calls"));
        var bridgeCancelCodeCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_cancel_code_calls"));
        var bridgeTokenCreateCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_token_create_calls"));
        var bridgeTokenReleaseCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_token_release_calls"));

        CallerCoroFn callerCoro = null;
        CallerIntFn callerInt = null;
        ObtainTaskFn obtainTask = null;
        IntPtrIntFn coroIsDone = null;
        PtrVoidFn coroDestroy = null;
        NoArgPtrFn lastToken = null;
        IntPtrIntFn tokenResult = null;
        IntPtrIntFn tokenDone = null;
        IntPtrIntFn tokenClaim = null;
        IntPtrIntFn tokenChildDone = null;
        IntPtrPtrFn tokenChild = null;
        IntPtrPtrFn tokenParent = null;
        IntPtrIntFn tokenRelease = null;
        IntPtrIntFn tokenOutcome = null;
        IntPtrIntFn tokenAcked = null;
        IntPtrIntFn tokenOrigin = null;
        IntPtrIntFn tokenResumeCount = null;
        IntPtrIntFn tokenRetiredClaim = null;
        SetATidFn setATid = null;
        IntPtrIntFn tokenBeforeTid = null;
        IntPtrIntFn tokenAfterTid = null;
        IntPtrIntFn tokenATid = null;
        IntPtrIntFn tokenBeforeSeq = null;
        IntPtrIntFn tokenAfterSeq = null;
        IntPtrIntFn tokenAAliveAtAfter = null;
        IntPtrIntFn tokenFaultKind = null;
        IntPtrIntFn tokenFaultCode = null;
        IntPtrIntFn tokenOutcomeKind = null;
        IntPtrIntFn tokenOutcomeCode = null;
        IntPtrIntFn tokenCancelFlag = null;
        IntPtrIntFn tokenCancelCode = null;
        if (pending)
        {
            setATid = Marshal.GetDelegateForFunctionPointer<SetATidFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_set_a_tid"));
            tokenBeforeTid = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_before_tid"));
            tokenAfterTid = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_after_tid"));
            tokenATid = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_a_tid"));
            tokenBeforeSeq = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_before_seq"));
            tokenAfterSeq = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_after_seq"));
            tokenAAliveAtAfter = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_a_alive_at_after"));
        }
        if (pending || mode == "fastcompleted")
        {
            callerCoro = Marshal.GetDelegateForFunctionPointer<CallerCoroFn>(
                NativeLibrary.GetExport(lib, "caller"));
            _resumeToken = Marshal.GetDelegateForFunctionPointer<ResumeTokenFn>(
                NativeLibrary.GetExport(lib, "kolt_resume_token"));
            _ackYield = Marshal.GetDelegateForFunctionPointer<ResumeTokenFn>(
                NativeLibrary.GetExport(lib, "kolt_token_ack_yield"));
            coroIsDone = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_coro_is_done"));
            coroDestroy = Marshal.GetDelegateForFunctionPointer<PtrVoidFn>(
                NativeLibrary.GetExport(lib, "kolt_coro_destroy"));
        }
        if (pending || mode == "fastcompleted" || mode == "obtain")
        {
            obtainTask = Marshal.GetDelegateForFunctionPointer<ObtainTaskFn>(
                NativeLibrary.GetExport(lib, "obtainTask"));
        }
        if (mode == "nocall")
        {
            callerInt = Marshal.GetDelegateForFunctionPointer<CallerIntFn>(
                NativeLibrary.GetExport(lib, "caller"));
        }
        if (pending || mode == "fastcompleted")
        {
            lastToken = Marshal.GetDelegateForFunctionPointer<NoArgPtrFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_last_token"));
            tokenResult = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_result"));
            tokenDone = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_done"));
            tokenClaim = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_claim_count"));
            tokenChildDone = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_child_done"));
            tokenChild = Marshal.GetDelegateForFunctionPointer<IntPtrPtrFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_child"));
            tokenParent = Marshal.GetDelegateForFunctionPointer<IntPtrPtrFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_parent"));
            tokenRelease = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_release"));
            tokenOutcome = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_outcome_ready"));
            tokenAcked = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_yield_acked"));
            tokenOrigin = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_claim_origin"));
            tokenResumeCount = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_resume_count"));
            tokenRetiredClaim = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_retired_claim"));
            tokenFaultKind = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_fault_kind"));
            tokenFaultCode = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_fault_code"));
            tokenOutcomeKind = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_outcome_kind"));
            tokenOutcomeCode = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_outcome_code"));
            tokenCancelFlag = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_cancel_flag"));
            tokenCancelCode = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_cancel_code"));
        }
        Console.WriteLine("HOST_LIB_LOADED exports_resolved=True");
        Console.Out.Flush();

        int callingThread = ThreadId;
        int callingOsTid = OsTid();
        Expect(Reader.InvocationCount == 0, $"before_generated invocations={Reader.InvocationCount} expected=0");
        Console.WriteLine($"HOST_BEFORE_GENERATED invocations={Reader.InvocationCount} liveRoots={Table.Count} thread={callingThread} osTid={callingOsTid}");
        Console.Out.Flush();

        IntPtr readPtr = Marshal.GetFunctionPointerForDelegate(ReadDelegate);
        IntPtr isCompletedPtr = Marshal.GetFunctionPointerForDelegate(IsCompletedDelegate);
        IntPtr resultPtr = Marshal.GetFunctionPointerForDelegate(ResultDelegate);
        IntPtr releasePtr = Marshal.GetFunctionPointerForDelegate(ReleaseDelegate);
        IntPtr registerPtr = Marshal.GetFunctionPointerForDelegate(RegisterDelegate);
        IntPtr isFaultedPtr = Marshal.GetFunctionPointerForDelegate(IsFaultedDelegate);
        IntPtr faultCodePtr = Marshal.GetFunctionPointerForDelegate(FaultCodeDelegate);
        IntPtr isCanceledPtr = Marshal.GetFunctionPointerForDelegate(IsCanceledDelegate);
        IntPtr cancelCodePtr = Marshal.GetFunctionPointerForDelegate(CancelCodeDelegate);
        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr, isFaultedPtr, faultCodePtr, isCanceledPtr, cancelCodePtr);
        Console.WriteLine($"HOST_CALLBACKS_REGISTERED invocations_after_register={Reader.InvocationCount}");
        Console.Out.Flush();
        Expect(Reader.InvocationCount == 0, $"after_register invocations={Reader.InvocationCount} expected=0 (no pre-created Task)");

        if (pending)
        {
            _doneEvent = new ManualResetEventSlim(false);
            _deferredEvent = new ManualResetEventSlim(false);
            int probeBeforeTid = -1;
            int probeBeforeSeq = -1;
            int probeATid = -1;
            int probeAfterTid = -1;
            int probeAfterSeq = -1;
            int probeAAliveAtAfter = -1;
            setATid(OsTid());
            Console.WriteLine($"HOST_A_TID_REGISTERED a_tid={OsTid()} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(OsTid() == callingOsTid && callingOsTid == _aOsTidFromA,
                $"threadA identity callingOsTid={callingOsTid} aOsTid={_aOsTidFromA} expected equal (generated call runs on loop-owner thread A)");
            Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed} thread={callingThread} osTid={callingOsTid}");
            Console.Out.Flush();
            IntPtr parentHdl = callerCoro(seed);
            Console.WriteLine($"HOST_AFTER_YIELD_RETURN parent={Ptr(parentHdl)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            long handle = _lastHandleIssued;
            IntPtr token = lastToken();
            IntPtr childHdl = tokenChild(token);
            IntPtr tokenParentHdl = tokenParent(token);
            int parentDone = coroIsDone(parentHdl);
            string stateAtYield = QueryState(handle);
            int outcomeAtYield = tokenOutcome(token);
            int ackedAtYield = tokenAcked(token);
            Console.WriteLine(
                $"HOST_YIELD_OBSERVED handle={handle} taskId={QueryTaskId(handle)} parent={Ptr(parentHdl)} " +
                $"token={Ptr(token)} child={Ptr(childHdl)} tokenParent={Ptr(tokenParentHdl)} parentDone={parentDone} " +
                $"taskState={stateAtYield} outcome={outcomeAtYield} acked={ackedAtYield} tokenResult={tokenResult(token)} tokenDone={tokenDone(token)} " +
                $"claim={tokenClaim(token)} registrations={_registerCount} invocations={Reader.InvocationCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(parentHdl != IntPtr.Zero && token != IntPtr.Zero && childHdl != IntPtr.Zero,
                $"pending yield handles parent/token/child={Ptr(parentHdl)}/{Ptr(token)}/{Ptr(childHdl)} expected all nonzero");
            Expect(parentDone == 0 && coroIsDone(childHdl) == 0,
                $"pending yield parentDone={parentDone} childDone={coroIsDone(childHdl)} expected=0/0 (genuinely suspended)");
            Expect(tokenParentHdl == parentHdl, $"pending tokenParent={Ptr(tokenParentHdl)} equals parent={Ptr(parentHdl)}");
            bool inlineCancelPrelim = mode == "cancelinline";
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
            }
            Expect(tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResult(token) == 0,
                $"pending before completion tokenDone={tokenDone(token)} claim={tokenClaim(token)} result={tokenResult(token)} expected=0/0/0 (no resume yet)");
            Expect(_registerCount == 1 && bridgeRegisterCalls() == 1,
                $"pending registrations={_registerCount} bridgeRegister={bridgeRegisterCalls()} expected=1/1");
            if (mode == "cancel" || mode == "cancelmig" || mode == "cancelbefore" || mode == "fault" || mode == "after")
            {
                Expect(_continuationEnterCount == 0, $"after continuationEnter_before_completion={_continuationEnterCount} expected=0");
            }
            probeBeforeTid = tokenBeforeTid(token);
            probeBeforeSeq = tokenBeforeSeq(token);
            probeATid = tokenATid(token);
            Console.WriteLine(
                $"CORO_PROBE_BEFORE_OBSERVED handle={handle} token={Ptr(token)} child={Ptr(childHdl)} " +
                $"beforeTid={probeBeforeTid} beforeSeq={probeBeforeSeq} aTidField={probeATid} " +
                $"expectedA={callingOsTid} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(probeBeforeSeq == 1 && probeBeforeTid == callingOsTid && probeATid == callingOsTid,
                $"probe_before seq={probeBeforeSeq} tid={probeBeforeTid} aTidField={probeATid} expected=1/{callingOsTid}/{callingOsTid} (TID recorded inside the generated coroutine on thread A immediately before suspension, same token/child frame)");
            Expect(tokenChild(token) == childHdl,
                $"probe_before frame tokenChild={Ptr(tokenChild(token))} equals child={Ptr(childHdl)}");

            int ackResult = int.MinValue;
            int expectedOrigin = 1;
            int dispatched = 0;
            bool faultMode = mode == "fault";
            bool cancelMig = mode == "cancelmig";
            bool earlyCancel = mode == "cancelbefore";
            bool inlineCancel = mode == "cancelinline";
            bool cancelMode = mode == "cancel" || cancelMig || earlyCancel || inlineCancel;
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
                    string payload = "kolt-step32-unrelated-work";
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
                    $"claim={tokenClaim(token)} bridgeRelease={bridgeReleaseCalls()} continuationEnter={_continuationEnterCount} dispatched={dispatched} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(st == "Pending" && tokenDone(token) == 0 && tokenClaim(token) == 0 && _continuationEnterCount == 0,
                    $"loop dispatch iter={itemId} taskState={st} tokenDone={tokenDone(token)} claim={tokenClaim(token)} expected=Pending/0/0 (unrelated work executed on loop owner while still pending, outcome held)");
            }
            Expect(dispatched == 3, $"loop dispatch count={dispatched} expected=3 (all queued unrelated work processed before gate)");

            if (cancelMode)
            {
                Console.WriteLine($"HOST_CANCEL_REQUESTING handle={handle} token={Ptr(token)} taskStatusBefore={QueryStatus(handle)} acked={tokenAcked(token)} tokenDone={tokenDone(token)} claim={tokenClaim(token)} bridgeReleaseBefore={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && tokenAcked(token) == 1 && tokenDone(token) == 0 && tokenClaim(token) == 0 && bridgeReleaseCalls() == 0,
                    $"cancel request pre-state status/acked/tokenDone/claim/bridgeRelease={QueryStatus(handle)}/{tokenAcked(token)}/{tokenDone(token)}/{tokenClaim(token)}/{bridgeReleaseCalls()} expected=WaitingForActivation/1/0/0/0 (nothing released or resumed before the cancellation request)");
#if COMPLETED_FIXTURE
                cret = -1;
#elif CANCEL_FIXTURE
                cret = Reader.RequestCancelPending();
#else
                cret = -1;
#endif
                string cancelStatusAfter = QueryStatus(handle);
                string cancelStateAfter = QueryState(handle);
                Console.WriteLine($"HOST_CANCEL_REQUEST_RETURNED handle={handle} cancelRet={cret} taskStatus={cancelStatusAfter} taskState={cancelStateAfter} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && (cancelStatusAfter == "Canceled" || cancelStatusAfter == "Missing"),
                    $"cancel gate ret/status={cret}/{cancelStatusAfter} expected=1/Canceled-or-Missing (fixture RequestCancelPending returned 1 only after observing IsCanceled on the SAME task after the yield acknowledgement; Missing means the continuation thread already extracted the canceled outcome and released the handle before this observation -- terminal binding is then by antecedentStatus=Canceled and the cancel-extract line below)");
            }
            else if (faultMode)
            {
                Console.WriteLine($"HOST_FAULTING_GATE handle={handle} token={Ptr(token)} taskStatusBefore={QueryStatus(handle)} acked={tokenAcked(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.FaultPending();
#endif
                string faultStatusAfter = QueryStatus(handle);
                string faultStateAfter = QueryState(handle);
                Console.WriteLine($"HOST_FAULT_GATE_DONE handle={handle} faultRet={cret} taskStatus={faultStatusAfter} taskState={faultStateAfter} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && (faultStatusAfter == "Faulted" || faultStatusAfter == "Missing"),
                    $"fault gate ret/status={cret}/{faultStatusAfter} expected=1/Faulted-or-Missing (the SAME task faulted only after the yield acknowledgement above; Missing means the continuation thread already extracted the fault and released the handle before this observation -- terminal binding is then by antecedentStatus=Faulted and the fault-extract line below)");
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
            signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            }
            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, earlyCancel ? "cancelbefore deferred publication observed before ack (bench synchronisation on the deferred trampoline return only; delivery is the ack claim, not a wait on the awaited Task)" : inlineCancel ? "cancelinline deferred publication observed inline during registration (delivery is the ack claim, not a wait on the awaited Task)" : "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");

            int tres = tokenResult(token);
            int tdone = tokenDone(token);
            int tclaim = tokenClaim(token);
            int tchilddone = tokenChildDone(token);
            int torigin = tokenOrigin(token);
            int tresumeCount = tokenResumeCount(token);
            int pdone2 = coroIsDone(parentHdl);
            int cdone2 = coroIsDone(childHdl);
            Console.WriteLine(
                $"HOST_RESUME_OBSERVED handle={handle} token={Ptr(token)} tokenResult={tres} tokenDone={tdone} " +
                $"claim={tclaim} origin={torigin} resume_count={tresumeCount} ack_result={ackResult} " +
                $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} childDoneField={tchilddone} parentDone={pdone2} childDone={cdone2} " +
                $"continuationResult={_lastContinuationResult} continuationThread={_continuationThread} continuationOsTid={_continuationOsTid} " +
                $"loopThread={callingThread} loopOsTid={callingOsTid}");
            Console.Out.Flush();
            int tfaultKind = tokenFaultKind(token);
            int tfaultCode = tokenFaultCode(token);
            int toutcomeKind = tokenOutcomeKind(token);
            int toutcomeCode = tokenOutcomeCode(token);
            int tcancelFlag = tokenCancelFlag(token);
            int tcancelCode = tokenCancelCode(token);
            int expectedReprobe = cancelMode ? CancelSentinel : (faultMode ? FaultSentinel : seed + 35);
            if (cancelMode)
            {
                Expect(tres == CancelSentinel, $"cancel tokenResult={tres} expected={CancelSentinel} (terminal native canceled outcome, not seed+35={seed + 35} and not the fault sentinel {FaultSentinel})");
                Expect(toutcomeKind == 3 && toutcomeCode == ExpectedCancelCode && tfaultKind == 3 && tfaultCode == ExpectedCancelCode,
                    $"cancel outcome kind/code={toutcomeKind}/{toutcomeCode} faultKind/faultCode aliases={tfaultKind}/{tfaultCode} expected=3/{ExpectedCancelCode} (distinct from success 0/0 and fault 2/{ExpectedFaultCode})");
                Expect(tcancelFlag == 1 && tcancelCode == ExpectedCancelCode,
                    $"cancel flag/code={tcancelFlag}/{tcancelCode} expected=1/{ExpectedCancelCode}");
                Expect(_cancelExtractCount == 1 && _lastCancelCode == ExpectedCancelCode,
                    $"cancel extract count/code={_cancelExtractCount}/{_lastCancelCode} expected=1/{ExpectedCancelCode}");
                Expect(_resultExtractCount == 0 && bridgeResultCalls() == 0,
                    $"cancel result extracts managed/bridge={_resultExtractCount}/{bridgeResultCalls()} expected=0/0 (Task.Result never accessed on the canceled task)");
                Expect(_faultExtractCount == 0,
                    $"cancel fault extracts={_faultExtractCount} expected=0 (canceled is not faulted)");
            }
            else if (faultMode)
            {
                Expect(tres == FaultSentinel, $"fault tokenResult={tres} expected={FaultSentinel} (terminal native fault outcome, not seed+35={seed + 35})");
                Expect(tfaultKind == 2 && tfaultCode == ExpectedFaultCode,
                    $"fault kind/code={tfaultKind}/{tfaultCode} expected=2/{ExpectedFaultCode}");
                Expect(_faultExtractCount == 1 && _lastFaultType == "System.InvalidOperationException" && _lastFaultMessage == "kolt-step31-fixture-fault" && _lastFaultCode == ExpectedFaultCode,
                    $"fault extract count/type/message/code={_faultExtractCount}/{_lastFaultType}/{_lastFaultMessage}/{_lastFaultCode} expected=1/System.InvalidOperationException/kolt-step31-fixture-fault/{ExpectedFaultCode}");
                Expect(_resultExtractCount == 0 && bridgeResultCalls() == 0,
                    $"fault result extracts managed/bridge={_resultExtractCount}/{bridgeResultCalls()} expected=0/0 (Task.Result never accessed on the faulted task)");
                Expect(toutcomeKind == 2 && tcancelFlag == 0 && tcancelCode == 0 && _cancelExtractCount == 0,
                    $"fault outcomeKind/cancelFlag/cancelCode/cancelExtracts={toutcomeKind}/{tcancelFlag}/{tcancelCode}/{_cancelExtractCount} expected=2/0/0/0 (fault retained and distinct from canceled)");
            }
            else
            {
                Expect(tres == seed + 35, $"pending tokenResult={tres} expected=seed+35={seed + 35}");
                Expect(tfaultKind == 0 && tfaultCode == 0,
                    $"after fault kind/code={tfaultKind}/{tfaultCode} expected=0/0 (success branch records no fault)");
                Expect(_faultExtractCount == 0,
                    $"after fault extracts={_faultExtractCount} expected=0");
                Expect(toutcomeKind == 0 && toutcomeCode == 0 && tcancelFlag == 0 && tcancelCode == 0 && _cancelExtractCount == 0,
                    $"after outcomeKind/outcomeCode/cancelFlag/cancelCode/cancelExtracts={toutcomeKind}/{toutcomeCode}/{tcancelFlag}/{tcancelCode}/{_cancelExtractCount} expected=0/0/0/0/0 (success branch records no cancel)");
            }
            Expect(tdone == 1 && pdone2 == 1 && cdone2 == 1 && tchilddone == 1,
                $"pending done flags tokenDone={tdone} parentDone={pdone2} childDone={cdone2} childDoneField={tchilddone} expected=1/1/1/1");
            Expect(tclaim == 1 && tresumeCount == 1,
                $"pending trampoline claim={tclaim} resume_count={tresumeCount} expected=1/1 (exactly one resume)");
            Expect(torigin == expectedOrigin && tokenOutcome(token) == 1 && tokenAcked(token) == 1,
                $"pending claim origin={torigin} expected={expectedOrigin} outcome={tokenOutcome(token)} acked={tokenAcked(token)} expected=1/1 (single synchronized claim point arbitrated both flags)");
            if (earlyCancel)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == CancelSentinel,
                    $"cancelbefore continuation enter/after/deferredResult/ackResult={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{ackResult} expected=1/1/{DeferredSentinel}/{CancelSentinel} (continuation trampoline deferred before ack; ack claim delivered the canceled outcome; no managed exception crossed the C ABI)");
            }
            else if (inlineCancel)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == DeferredSentinel && ackResult == CancelSentinel,
                    $"cancelinline continuation enter/after/deferredResult/ackResult={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult}/{ackResult} expected=1/1/{DeferredSentinel}/{CancelSentinel} (continuation trampoline deferred inline during registration; ack claim delivered the canceled outcome; no managed exception crossed the C ABI)");
            }
            else if (cancelMode)
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == CancelSentinel && ackResult == DeferredSentinel,
                    $"cancel continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} ackResult={ackResult} expected=1/1/{CancelSentinel}/{DeferredSentinel} (trampoline returned the native canceled outcome; no managed exception crossed the C ABI)");
            }
            else if (faultMode)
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
            if (earlyCancel)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid != _continuationOsTid && probeAfterTid == _cancelExtractOsTid,
                    $"cancelbefore probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} cancelExtractOsTid={_cancelExtractOsTid} expected ack thread A (ack-path claim resumed the same frame after deferred publication; cancel extraction on A)");
            }
            else if (inlineCancel)
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _cancelExtractOsTid,
                    $"cancelinline probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} cancelExtractOsTid={_cancelExtractOsTid} expected registration/ack thread A (inline publication and ack-claim resume on the same thread, same frame)");
            }
            else if (cancelMig)
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid && probeAfterTid == _cancelExtractOsTid && _cancelExtractOsTid != callingOsTid,
                    $"cancelmig probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} callingOsTid={callingOsTid} continuationOsTid={_continuationOsTid} cancelExtractOsTid={_cancelExtractOsTid} expected distinct continuation thread B (cancellation-path migration: in-coroutine probe_after on B and cancel extraction on B, thread A distinct)");
            }
            else
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                    $"probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");
            }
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
            long bCancelQ = bridgeIsCanceledCalls();
            long bCancelCode = bridgeCancelCodeCalls();
            Console.WriteLine($"HOST_AFTER_RESUME_COUNTS bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} bridgeIsFaulted={bFaultQ} bridgeFaultCode={bFaultCode} bridgeIsCanceled={bCancelQ} bridgeCancelCode={bCancelCode} queries={_isCompletedQueryCount} extracts={_resultExtractCount} faultExtracts={_faultExtractCount} cancelExtracts={_cancelExtractCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (cancelMode)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bCancelQ == 1 && bCancelCode == 1 && bFaultQ == 0 && bFaultCode == 0 && bRel == 1 && bReg == 1,
                    $"cancel bridges read/isCompleted/result/release/register/isCanceled/cancelCode/isFaulted/faultCode={bRead}/{bIs}/{bRes}/{bRel}/{bReg}/{bCancelQ}/{bCancelCode}/{bFaultQ}/{bFaultCode} expected=1/1/0/1/1/1/1/0/0 (single query, canceled mapped instead of result extraction; fault query not reached on the cancel branch)");
                Expect(_resultExtractCount == 0 && _cancelExtractCount == 1 && _faultExtractCount == 0,
                    $"cancel extracts result/cancel/fault={_resultExtractCount}/{_cancelExtractCount}/{_faultExtractCount} expected=0/1/0");
            }
            else if (faultMode)
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 0 && bCancelQ == 1 && bCancelCode == 0 && bFaultQ == 1 && bFaultCode == 1 && bRel == 1 && bReg == 1,
                    $"fault bridges read/isCompleted/result/release/register/isCanceled/cancelCode/isFaulted/faultCode={bRead}/{bIs}/{bRes}/{bRel}/{bReg}/{bCancelQ}/{bCancelCode}/{bFaultQ}/{bFaultCode} expected=1/1/0/1/1/1/0/1/1 (single query, canceled query negative then fault mapped instead of result extraction)");
                Expect(_resultExtractCount == 0 && _faultExtractCount == 1,
                    $"fault extracts result/fault={_resultExtractCount}/{_faultExtractCount} expected=0/1");
            }
            else
            {
                Expect(bRead == 1 && bIs == 1 && bRes == 1 && bCancelQ == 1 && bCancelCode == 0 && bFaultQ == 1 && bFaultCode == 0 && bRel == 1 && bReg == 1,
                    $"after bridges read/isCompleted/result/release/register/isCanceled/cancelCode/isFaulted/faultCode={bRead}/{bIs}/{bRes}/{bRel}/{bReg}/{bCancelQ}/{bCancelCode}/{bFaultQ}/{bFaultCode} expected=1/1/1/1/1/1/0/1/0 (single query, success extraction)");
                Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == 35,
                    $"after extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/35");
            }

            int destroyCount = 0;
            coroDestroy(childHdl); destroyCount++;
            Console.WriteLine($"HOST_DESTROY_CHILD child={Ptr(childHdl)} destroy_count={destroyCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Console.WriteLine($"HOST_DESTROY_CHILD_REFUSED child={Ptr(childHdl)} second=guarded destroy_count={destroyCount}");
            Console.Out.Flush();
            coroDestroy(parentHdl); destroyCount++;
            Console.WriteLine($"HOST_DESTROY_PARENT parent={Ptr(parentHdl)} destroy_count={destroyCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Console.WriteLine($"HOST_DESTROY_PARENT_REFUSED parent={Ptr(parentHdl)} second=guarded destroy_count={destroyCount}");
            Console.Out.Flush();
            Expect(destroyCount == 2, $"pending destroy count={destroyCount} expected=2 (child+parent, each once, repeats refused)");
            Expect(ThreadId == callingThread && OsTid() == callingOsTid,
                $"pending loop thread preserved thread={ThreadId}/{callingThread} osTid={OsTid()}/{callingOsTid} (loop-affine cleanup on owner)");

            int trel1 = tokenRelease(token);
            int trel2 = tokenRelease(token);
            Console.WriteLine($"HOST_TOKEN_RELEASE token={Ptr(token)} first={trel1} second={trel2} bridgeTokenRelease={bridgeTokenReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(trel1 == 1 && trel2 == 0 && bridgeTokenReleaseCalls() == 1,
                $"pending token release first/second/bridge={trel1}/{trel2}/{bridgeTokenReleaseCalls()} expected=1/0/1");

            int retiredClaimBefore = tokenRetiredClaim(token);
            int retiredResume = _resumeToken(token);
            int retiredAck = _ackYield(token);
            int retiredClaimAfter = tokenRetiredClaim(token);
            Console.WriteLine(
                $"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} ack_result={retiredAck} " +
                $"retired_claim_before={retiredClaimBefore} retired_claim_after={retiredClaimAfter} " +
                $"bridgeTokenRelease={bridgeTokenReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(retiredResume == RetiredSentinel && retiredAck == RetiredSentinel && retiredClaimBefore == 1 && retiredClaimAfter == 1,
                $"retired probe resume/ack/claimBefore/claimAfter={retiredResume}/{retiredAck}/{retiredClaimBefore}/{retiredClaimAfter} expected={RetiredSentinel}/{RetiredSentinel}/1/1 (retired token refused without dereference, claim state unchanged)");

            int rel2 = ReleaseHandle(handle);
            string stateAfterRelease = QueryState(handle);
            Console.WriteLine($"HOST_RELEASE_PROBE handle={handle} second_ret={rel2} liveRoots={Table.Count} releaseCount={_releaseCount} state_after_release={stateAfterRelease} bridgeTokenCreate={bridgeTokenCreateCalls()}");
            Console.Out.Flush();
            Expect(rel2 == 0 && _releaseCount == 1 && stateAfterRelease == "Missing",
                $"pending handle second_release ret={rel2} releaseCount={_releaseCount} state={stateAfterRelease} expected=0/1/Missing (generated release was the one release)");
            Expect(Reader.InvocationCount == 1 && bRead == 1, $"pending invocations={Reader.InvocationCount} bridgeRead={bRead} expected=1/1");

            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} invocations={Reader.InvocationCount} bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} bridgeIsFaulted={bFaultQ} bridgeFaultCode={bFaultCode} continuationEnter={_continuationEnterCount} claim={tclaim} origin={torigin} resume_count={tresumeCount} ack_result={ackResult} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredAck={retiredAck} retiredClaim={retiredClaimAfter} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} aTid={probeATid} beforeTid={probeBeforeTid} afterTid={probeAfterTid} probeBeforeSeq={probeBeforeSeq} probeAfterSeq={probeAfterSeq} aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} faultKind={tfaultKind} faultCode={tfaultCode} faultExtracts={_faultExtractCount} resultExtracts={_resultExtractCount} faultType={_lastFaultType} faultMessage={_lastFaultMessage} bridgeIsCanceled={bCancelQ} bridgeCancelCode={bCancelCode} outcomeKind={toutcomeKind} outcomeCode={toutcomeCode} cancelFlag={tcancelFlag} cancelCode={tcancelCode} cancelExtracts={_cancelExtractCount} cancelMig={(cancelMig ? 1 : 0)} cancelExtractOsTid={_cancelExtractOsTid} earlyCancel={(earlyCancel ? 1 : 0)} deferredBeforeAck={(deferredBeforeAck ? 1 : 0)} inlineCancel={(inlineCancel ? 1 : 0)} inlineAlready={(inlineCancel ? 1 : 0)} inlineGateRet={_inlineGateRet} continuationResult={_lastContinuationResult}");
        }
        else if (mode == "fastcompleted")
        {
            Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed} thread={callingThread} osTid={callingOsTid}");
            Console.Out.Flush();
            IntPtr parentHdl = callerCoro(seed);
            Console.WriteLine($"HOST_AFTER_GENERATED_RETURN parent={Ptr(parentHdl)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            long handle = _lastHandleIssued;
            IntPtr token = lastToken();
            IntPtr childHdl = tokenChild(token);
            int tres = tokenResult(token);
            Console.WriteLine(
                $"HOST_FASTCOMPLETED_OBSERVED handle={handle} parent={Ptr(parentHdl)} token={Ptr(token)} child={Ptr(childHdl)} " +
                $"parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} tokenDone={tokenDone(token)} " +
                $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} bridgeRegister={bridgeRegisterCalls()} continuationEnter={_continuationEnterCount} tokenResult={tres}");
            Console.Out.Flush();
            Expect(tres == seed + 35, $"fastcompleted tokenResult={tres} expected=seed+35={seed + 35}");
            Expect(coroIsDone(parentHdl) == 1 && tokenDone(token) == 1 && tokenClaim(token) == 0,
                $"fastcompleted parentDone={coroIsDone(parentHdl)} tokenDone={tokenDone(token)} claim={tokenClaim(token)} expected=1/1/0 (no trampoline claim)");
            Expect(tokenOutcome(token) == 0 && tokenAcked(token) == 0,
                $"fastcompleted outcome/acked={tokenOutcome(token)}/{tokenAcked(token)} expected=0/0 (claim protocol never engaged)");
            Expect(tokenFaultKind(token) == 0 && tokenFaultCode(token) == 0 && bridgeIsFaultedCalls() == 0 && bridgeFaultCodeCalls() == 0 && tokenCancelFlag(token) == 0 && tokenCancelCode(token) == 0 && bridgeIsCanceledCalls() == 0 && bridgeCancelCodeCalls() == 0,
                $"fastcompleted faultKind/code/queries={tokenFaultKind(token)}/{tokenFaultCode(token)}/{bridgeIsFaultedCalls()}/{bridgeFaultCodeCalls()} cancelFlag/code/queries={tokenCancelFlag(token)}/{tokenCancelCode(token)}/{bridgeIsCanceledCalls()}/{bridgeCancelCodeCalls()} expected=0/0/0/0/0/0/0/0 (no fault or cancel query on the completed fast path)");
            Expect(bridgeRegisterCalls() == 0 && _registerCount == 0 && _continuationEnterCount == 0,
                $"fastcompleted register bridge/managed/continuation={bridgeRegisterCalls()}/{_registerCount}/{_continuationEnterCount} expected=0/0/0");
            Expect(bridgeReadCalls() == 1 && bridgeIsCompletedCalls() == 1 && bridgeResultCalls() == 1 && bridgeReleaseCalls() == 1,
                $"fastcompleted bridges read/is/result/release={bridgeReadCalls()}/{bridgeIsCompletedCalls()}/{bridgeResultCalls()}/{bridgeReleaseCalls()} expected=1/1/1/1");
            int claimBefore = tokenClaim(token);
            int destroyCount = 0;
            coroDestroy(childHdl); destroyCount++;
            coroDestroy(parentHdl); destroyCount++;
            Console.WriteLine($"HOST_DESTROY_BOTH child={Ptr(childHdl)} parent={Ptr(parentHdl)} destroy_count={destroyCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            int trel1 = tokenRelease(token);
            int trel2 = tokenRelease(token);
            Console.WriteLine($"HOST_TOKEN_RELEASE token={Ptr(token)} first={trel1} second={trel2} bridgeTokenRelease={bridgeTokenReleaseCalls()}");
            Console.Out.Flush();
            Expect(destroyCount == 2 && trel1 == 1 && trel2 == 0,
                $"fastcompleted destroys/tokenRelease={destroyCount}/{trel1}/{trel2} expected=2/1/0");
            int retiredClaimBefore = tokenRetiredClaim(token);
            int retiredResume = _resumeToken(token);
            int retiredAck = _ackYield(token);
            int retiredClaimAfter = tokenRetiredClaim(token);
            Console.WriteLine(
                $"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} ack_result={retiredAck} " +
                $"retired_claim_before={retiredClaimBefore} retired_claim_after={retiredClaimAfter} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(retiredResume == RetiredSentinel && retiredAck == RetiredSentinel && retiredClaimBefore == 0 && retiredClaimAfter == 0,
                $"fastcompleted retired probe resume/ack/claimBefore/claimAfter={retiredResume}/{retiredAck}/{retiredClaimBefore}/{retiredClaimAfter} expected={RetiredSentinel}/{RetiredSentinel}/0/0");
            int rel2 = ReleaseHandle(handle);
            Expect(rel2 == 0 && _releaseCount == 1, $"fastcompleted second handle release ret={rel2} releaseCount={_releaseCount} expected=0/1");
            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} invocations={Reader.InvocationCount} bridgeRead={bridgeReadCalls()} bridgeRegister={bridgeRegisterCalls()} claim={claimBefore} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredAck={retiredAck} retiredClaim={retiredClaimAfter}");
        }
        else if (mode == "nocall")
        {
            Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed} thread={callingThread} osTid={callingOsTid}");
            Console.Out.Flush();
            int result = callerInt(seed);
            Console.WriteLine($"HOST_AFTER_GENERATED_RETURN result={result} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            long invocations = Reader.InvocationCount;
            long bRead = bridgeReadCalls();
            Expect(result == seed + 35, $"nocall result={result} expected=seed+35={seed + 35} (generated const body)");
            Expect(invocations == 0, $"nocall invocations={invocations} expected=0");
            Expect(bRead == 0 && bridgeIsCompletedCalls() == 0 && bridgeResultCalls() == 0 && bridgeReleaseCalls() == 0 && bridgeRegisterCalls() == 0,
                $"nocall bridges read/is/result/release/register={bRead}/{bridgeIsCompletedCalls()}/{bridgeResultCalls()}/{bridgeReleaseCalls()}/{bridgeRegisterCalls()} expected=0/0/0/0/0");
            Expect(Table.Count == 0 && _allocRoots == 0, $"nocall roots liveRoots={Table.Count} allocRoots={_allocRoots} expected=0/0");
            Console.WriteLine($"RESULT={(_failures == 0 ? "OK_NO_CALL" : "FAIL")} mode={mode} result={result} seed={seed} invocations={invocations} bridgeRead={bRead}");
        }
        else // obtain
        {
            Console.WriteLine($"HOST_CALLING_GENERATED obtainTask thread={callingThread} osTid={callingOsTid}");
            Console.Out.Flush();
            long handle = obtainTask();
            Console.WriteLine($"HOST_AFTER_GENERATED_RETURN handle={handle} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            long invocations = Reader.InvocationCount;
            long bRead = bridgeReadCalls();
            Console.WriteLine($"HOST_AFTER_RETURN invocations={invocations} bridgeRead={bRead} bridgeIsCompleted={bridgeIsCompletedCalls()} bridgeResult={bridgeResultCalls()} bridgeRelease={bridgeReleaseCalls()} bridgeRegister={bridgeRegisterCalls()} tokenCreate={bridgeTokenCreateCalls()}");
            Console.Out.Flush();
            Expect(handle != 0 && handle == _lastHandleIssued, $"obtain handle={handle} lastIssued={_lastHandleIssued}");
            Expect(invocations == 1, $"obtain invocations={invocations} expected=1");
            Expect(bRead == 1 && bridgeIsCompletedCalls() == 0 && bridgeResultCalls() == 0 && bridgeReleaseCalls() == 0 && bridgeRegisterCalls() == 0 && bridgeTokenCreateCalls() == 0,
                $"obtain bridges read/isCompleted/result/release/register/tokenCreate={bRead}/{bridgeIsCompletedCalls()}/{bridgeResultCalls()}/{bridgeReleaseCalls()}/{bridgeRegisterCalls()}/{bridgeTokenCreateCalls()} expected=1/0/0/0/0/0 (Task-only: no query, no extraction, no token)");
            string state = QueryState(handle);
            Console.WriteLine($"HOST_STATE_AFTER_RETURN state={state} taskId={QueryTaskId(handle)} lastTaskId={Reader.LastInvocationId} lastTaskCompleted={Reader.LastTask != null && Reader.LastTask.IsCompleted} lastTaskStatus={(Reader.LastTask == null ? "null" : Reader.LastTask.Status.ToString())}");
            Console.Out.Flush();
            Expect(QueryTaskId(handle) == Reader.LastInvocationId,
                $"obtain handle_taskId={QueryTaskId(handle)} equals_last_invocation={Reader.LastInvocationId}");

            GC.Collect(2, GCCollectionMode.Forced, true, true);
            GC.WaitForPendingFinalizers();
            string stateAfterGc = QueryState(handle);
            Console.WriteLine($"HOST_AFTER_GC state={stateAfterGc} liveRoots={Table.Count} allocRoots={_allocRoots}");
            Console.Out.Flush();
            Expect(Table.Count == 1, $"obtain after_gc liveRoots={Table.Count} expected=1 (handle still rooted)");

            int rel1 = ReleaseHandle(handle);
            Console.WriteLine($"HOST_RELEASE_FIRST ret={rel1} liveRoots={Table.Count} releaseCount={_releaseCount}");
            Console.Out.Flush();
            Expect(rel1 == 1 && Table.Count == 0 && _releaseCount == 1,
                $"obtain release_first ret={rel1} liveRoots={Table.Count} releaseCount={_releaseCount} expected=1/0/1");
            int rel2 = ReleaseHandle(handle);
            Console.WriteLine($"HOST_RELEASE_SECOND ret={rel2} liveRoots={Table.Count} releaseCount={_releaseCount}");
            Console.Out.Flush();
            Expect(rel2 == 0 && _releaseCount == 1, $"obtain release_second ret={rel2} releaseCount={_releaseCount} expected=0/1 (exactly-once)");
            string stateAfterRelease = QueryState(handle);
            Console.WriteLine($"HOST_STATE_AFTER_RELEASE state={stateAfterRelease}");
            Console.Out.Flush();
            Expect(stateAfterRelease == "Missing", $"obtain state_after_release={stateAfterRelease} expected=Missing");
            int rel0 = ReleaseHandle(0);
            Expect(rel0 == 0 && _releaseCount == 1, $"obtain release_zero ret={rel0} releaseCount={_releaseCount} expected=0/1");

            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} handle={handle} invocations={invocations} bridgeRead={bRead} allocRoots={_allocRoots} releaseCount={_releaseCount}");
        }
        GC.KeepAlive(ReadDelegate);
        GC.KeepAlive(IsCompletedDelegate);
        GC.KeepAlive(ResultDelegate);
        GC.KeepAlive(ReleaseDelegate);
        GC.KeepAlive(RegisterDelegate);
        GC.KeepAlive(IsFaultedDelegate);
        GC.KeepAlive(FaultCodeDelegate);
        GC.KeepAlive(IsCanceledDelegate);
        GC.KeepAlive(CancelCodeDelegate);
        Console.Out.Flush();
        return _failures == 0 ? 0 : 11;
    }
}
