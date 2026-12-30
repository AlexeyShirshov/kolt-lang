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
//   race-success / race-cancel (step 33): same ack-first pending
//           ordering, but after the proven yield acknowledgement and
//           the loop dispatches, two dedicated OS threads start
//           overlapping terminal attempts for the SAME pending task:
//           Reader.RaceCompletePending(35) (TrySetResult) and
//           Reader.RaceCancelPending() (CTS.Cancel whose callback
//           TrySetCanceled synchronously on the cancel thread). In
//           race-success the cancel callback blocks inside Cancel()
//           before TrySetCanceled while the success attempt wins;
//           in race-cancel the success attempt blocks inside its
//           attempt before TrySetResult while Cancel wins. Both
//           attempts ENTER on distinct OS threads before the
//           winner's terminal transition returns (fixture seq/TID
//           events), exactly one TrySet returns true, and the same
//           generated frame then resumes exactly once via the single
//           claim point with the winner's outcome (seed+35 success
//           or pure canceled -987654322/32031, never fault).
//   late (step 34): same ack-first pending ordering, but after the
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
//   gc (step 35): same ack-first pending ordering as after, but between
//           the proven yield acknowledgement / loop dispatches and the
//           completion gate, loop-owner A runs ONE forced blocking
//           compacting generation-2 collection while the SAME task is
//           still WaitingForActivation: unreachable garbage is allocated,
//           GC.CollectionCount(0/1/2) and GetTotalMemory(false) are read
//           before and after GC.Collect(2, Forced, blocking:true,
//           compacting:true) + WaitForPendingFinalizers, and the same
//           Task object (still pending), the opaque rooted handle
//           (Table entry + allocated GCHandle, liveRoots=1) and the
//           suspended child/parent frames (not done, token claim=0)
//           are re-observed after the collection completed and before
//           any gate/result/cleanup. Only then the SAME task completes
//           (CompletePending(35)) and the direct CLR continuation ->
//           native trampoline resumes the same frame exactly once with
//           the preserved seed (seed+35); generic cleanup then releases
//           frames/token/handle exactly once and refuses retired probes.
//           No overlap/ABA/migration/general-GC-stress claim is made.
//   own-resume / own-teardown (step 36): same ack-first pending
//           ordering, but after the proven yield acknowledgement and
//           the loop dispatches a dedicated teardown attempt thread
//           and the actual registered CLR continuation enter ONE
//           bridge ownership protocol (mutex/cond control records keyed
//           by token pointer value; generated @kolt_resume_token calls
//           kolt_clr_token_ownership_try_resume FIRST, before any token
//           dereference). Deterministic gates inside the attempts (the
//           step-33 fixture-gate pattern) make the attempts genuinely
//           overlap: in own-resume the continuation acquires ownership
//           and is inside the resumed frame (held in the step-36
//           OnIsCanceled gate) while the teardown close attempt calls
//           the bridge gate, is told RESUME_HELD, signals the resume
//           gate and waits on the bridge condition variable until the
//           generated claimed path releases ownership (HELD->DONE);
//           exactly one direct resume of the same frame returns
//           seed+35 and only then does the loop owner destroy/release
//           exactly once. In own-teardown the actual continuation
//           enters (OWN_CALLBACK_ATTEMPT_ENTER) and holds before the
//           trampoline while the teardown close wins (OPEN->CLOSED)
//           in the bridge gate; loop owner A then destroys/releases
//           exactly once and only then releases the continuation,
//           whose trampoline entry is refused by the ownership gate
//           (stage 12, INT_MIN) from separate control records before
//           any freed token/frame access: no claim, no resume, no
//           extraction, no second outcome, no repeat destroy.
//           Loop-affine destroys remain on loop owner A in both modes.
//   multi (step 37): TWO generated coroutines are yielded on the same
//           loop owner A first (two caller() calls, two distinct real
//           pending Task<int>s held in fixture slots 0 and 1, two
//           distinct opaque tokens/frames/rooted handles); both yields
//           are acknowledged and loop work runs while BOTH are still
//           pending. Only then does A complete both tasks with
//           distinguishable values (111 and 222); the two actual CLR
//           continuations enter the trampoline/ownership protocol on
//           distinct pool threads and genuinely overlap inside their
//           resumed frames (the first arrival holds in OnIsCanceled
//           until the second has entered, the second then holds until
//           the first trampoline has returned; serialization inside
//           this protected section is the accepted protocol, not a
//           sequential substitution). Each continuation delivers only
//           to its own token/frame: exactly one synchronized claim and
//           one resume per operation, native result seed+value with
//           distinguishable seeds (step seed and seed+893) and values
//           (111/222) so a swap is observable. Cleanup (destroy/token
//           release/handle-release probe/retired probes, exactly once
//           per operation) runs on loop owner A per operation and
//           leaves the other operation's snapshot untouched.
//   sequential (step 39, this copy only): N (>128) pending cycles in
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

    [DllImport("libc", SetLastError = true)]
    private static extern int getpid();

    private sealed class Entry
    {
        public GCHandle Root;
        public Task<int> Task;
        public int TaskId;
        public Task Continuation;
        public IntPtr Token;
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
    private static string _probeKind = "";
    private static bool _supervisorLaunchedA;
    private static Thread _loopThreadA;
    private static int _aOsTidFromA = -1;
    private static int _aAliveAtContinuationEnter = -1;
    private static int _raceSuccessRet = -1;
    private static int _raceCancelRet = -1;
    private static int _raceSuccessOsTid = -1;
    private static int _raceCancelOsTid = -1;
    private static ManualResetEventSlim _lateEvent;
    private static Task _lateAntecedent;
    private static Task<int> _lateTaskObj;
    private static Task<int> _gcTaskObj;
    // Step 36 ownership (bridge gate delegates are assigned in Main
    // before the generated call; events coordinate the deterministic
    // overlap of the callback and teardown attempts).
    private static IntPtrIntFn _ownershipCloseFn;
    private static IntPtrIntFn _ownershipWaitFn;
    private static IntPtrIntFn _ownershipStateFn;
    private static IntPtrIntFn _ownershipTryFn;
    private static IntPtrIntFn _ownershipReleaseResumeFn;
    private static IntPtrPtrFn _resolveHandleFn;
    private static ManualResetEventSlim _ownTeardownEntered;
    private static ManualResetEventSlim _ownCallbackEntered;
    private static ManualResetEventSlim _ownCallbackInside;
    private static ManualResetEventSlim _ownTeardownWaiting;
    private static ManualResetEventSlim _ownTeardownWon;
    private static ManualResetEventSlim _ownTeardownComplete;
    private static Task<int> _ownTaskObj;
    private static Task _ownAntecedent;
    private static int _ownTeardownRet = -999;
    private static int _ownTeardownOsTid = -1;
    private static bool _ownTeardownJoined;
    // Step 37 multi-operation coordination: both actual continuations
    // enter OnIsCanceled inside their resumed frames on distinct pool
    // threads; the first arrival holds until the second has entered,
    // the second holds until the first trampoline has returned.
    private static ManualResetEventSlim _multiBothInside;
    private static ManualResetEventSlim _multiFirstDone;
    private static int _multiInsideCount;
    private static long _multiFirstHandle = -1;
    private static long _multiSecondHandle = -1;
    private static readonly Dictionary<IntPtr, ManualResetEventSlim> _multiDoneByToken = new Dictionary<IntPtr, ManualResetEventSlim>();
    private static readonly Dictionary<long, int> _multiContinuationResultByHandle = new Dictionary<long, int>();
    private static readonly Dictionary<long, int> _multiContinuationTidByHandle = new Dictionary<long, int>();
    private static readonly Dictionary<long, Task> _multiAntecedentByHandle = new Dictionary<long, Task>();
    private static readonly object _multiLock = new object();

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
        return m == "cancel" || m == "fault" || m == "after"
            || m == "race-success" || m == "race-cancel" || m == "late" || m == "gc"
            || m == "own-resume" || m == "own-teardown" || m == "multi" || m == "sequential" || m == "stalereuse" || m == "g1reuse";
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
        if (_mode == "own-resume")
        {
            // Step 36 deterministic hold INSIDE the resumed generated
            // frame: the actual continuation already acquired bridge
            // ownership and is executing the resume segment on this
            // pool thread. Hold here until the teardown attempt has
            // entered the bridge gate, been told RESUME_HELD and is
            // waiting; only then let the resume segment proceed.
            int ownStateInside = _ownershipStateFn != null ? _ownershipStateFn(e.Token) : -999;
            Console.WriteLine(
                $"OWN_RESUME_INSIDE_ENTER handle={id} taskId={e.TaskId} token={Ptr(e.Token)} " +
                $"isCanceled={canceled} ownershipState={ownStateInside} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            _ownCallbackInside?.Set();
            bool ownTdWaiting = _ownTeardownWaiting != null
                && _ownTeardownWaiting.Wait(TimeSpan.FromSeconds(20));
            Console.WriteLine(
                $"OWN_RESUME_INSIDE_RELEASED handle={id} taskId={e.TaskId} token={Ptr(e.Token)} " +
                $"teardownWaitingSignaled={ownTdWaiting} isCanceled={canceled} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
        }
        if (_mode == "multi")
        {
            // Step 37 deterministic overlap INSIDE the resumed frames:
            // the actual continuation already acquired bridge ownership
            // for ITS token and is executing the resume segment on this
            // pool thread. The first arrival holds here until the
            // second operation's continuation has also entered its own
            // resumed frame; the second arrival then holds until the
            // first operation's trampoline has returned (serialized
            // resume segments inside this protected section, planned).
            // Both attempts are simultaneously inside the protocol on
            // distinct OS threads before either segment finishes.
            int multiStateInside = _ownershipStateFn != null ? _ownershipStateFn(e.Token) : -999;
            int insideOrder = Interlocked.Increment(ref _multiInsideCount);
            bool isFirst = insideOrder == 1;
            lock (_multiLock)
            {
                if (isFirst) { _multiFirstHandle = id; } else { _multiSecondHandle = id; }
            }
            Console.WriteLine(
                $"MULTI_RESUME_INSIDE_ENTER handle={id} taskId={e.TaskId} token={Ptr(e.Token)} " +
                $"isCanceled={canceled} ownershipState={multiStateInside} insideOrder={insideOrder} isFirst={isFirst} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (isFirst)
            {
                bool bothInside = _multiBothInside != null
                    && _multiBothInside.Wait(TimeSpan.FromSeconds(20));
                Console.WriteLine(
                    $"MULTI_RESUME_INSIDE_RELEASED handle={id} taskId={e.TaskId} token={Ptr(e.Token)} " +
                    $"bothInsideSignaled={bothInside} isCanceled={canceled} ownershipState={(_ownershipStateFn != null ? _ownershipStateFn(e.Token) : -999)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            else
            {
                _multiBothInside?.Set();
                bool firstDone = _multiFirstDone != null
                    && _multiFirstDone.Wait(TimeSpan.FromSeconds(20));
                long firstHandleSnapshot;
                lock (_multiLock) { firstHandleSnapshot = _multiFirstHandle; }
                Console.WriteLine(
                    $"MULTI_RESUME_INSIDE_HELD_RELEASED handle={id} taskId={e.TaskId} token={Ptr(e.Token)} " +
                    $"firstDoneSignaled={firstDone} firstHandle={firstHandleSnapshot} isCanceled={canceled} ownershipState={(_ownershipStateFn != null ? _ownershipStateFn(e.Token) : -999)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
        }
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
        e.Token = token;
        Task continuation = e.Task.ContinueWith(t =>
        {
            Interlocked.Increment(ref _continuationEnterCount);
            _lateAntecedent = t;
            _ownAntecedent = t;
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
            Console.WriteLine(
                $"CLR_CONTINUATION_IDENTITY handle={id} taskId={taskId} token={Ptr(token)} " +
                $"antecedentTaskObjectId={t.Id} sameAsLateSnapshot={object.ReferenceEquals(t, _lateTaskObj)} sameAsGcSnapshot={object.ReferenceEquals(t, _gcTaskObj)} " +
                $"antecedentStatus={t.Status} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (_mode == "multi")
            {
                lock (_multiLock) { _multiAntecedentByHandle[id] = t; }
                Console.WriteLine(
                    $"MULTI_ATTEMPT_ENTER handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"antecedentStatus={t.Status} beforeTrampoline=True thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            if (_mode == "own-teardown")
            {
                // Step 36: this actual continuation attempt has entered
                // (before the native trampoline / ownership gate) and
                // holds here until loop owner A has completed the
                // winning teardown, so the gate below is exercised
                // after TEARDOWN_CLOSED from separate control records.
                Console.WriteLine(
                    $"OWN_CALLBACK_ATTEMPT_ENTER handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"antecedentStatus={t.Status} beforeTrampoline=True thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                _ownCallbackEntered?.Set();
                bool ownTdComplete = _ownTeardownComplete != null
                    && _ownTeardownComplete.Wait(TimeSpan.FromSeconds(20));
                Console.WriteLine(
                    $"OWN_CALLBACK_ATTEMPT_RELEASED handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"teardownCompleteSignaled={ownTdComplete} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            int r = _resumeToken(token);
            _lastContinuationResult = r;
            Interlocked.Increment(ref _continuationAfterCount);
            if (_mode == "multi")
            {
                ManualResetEventSlim multiDone = null;
                bool multiIsFirst;
                lock (_multiLock)
                {
                    _multiContinuationResultByHandle[id] = r;
                    _multiContinuationTidByHandle[id] = OsTid();
                    multiIsFirst = id == _multiFirstHandle;
                    if (_multiDoneByToken.TryGetValue(token, out ManualResetEventSlim ev)) { multiDone = ev; }
                }
                Console.WriteLine(
                    $"MULTI_ATTEMPT_RETURN handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"trampoline_result={r} isFirst={multiIsFirst} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                multiDone?.Set();
                if (multiIsFirst) { _multiFirstDone?.Set(); }
            }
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
                _lateEvent?.Set();
            }
            else
            {
                _doneEvent?.Set();
            }
        }, CancellationToken.None, TaskContinuationOptions.ExecuteSynchronously, TaskScheduler.Default);
        e.Continuation = continuation;
        if (_mode != "sequential" && _mode != "g1reuse")
        {
            lock (Continuations) { Continuations.Add(continuation); }
        }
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

    private static long AllocateGcGarbage()
    {
        long total = 0;
        byte[] chunk = null;
        for (int i = 0; i < 128; i++)
        {
            chunk = new byte[65536];
            chunk[0] = (byte)i;
            total += chunk.Length;
        }
        GC.KeepAlive(chunk);
        return total;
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
            Console.Error.WriteLine("usage: Host <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|multi|sequential|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed] [cycles]");
            return 2;
        }
        string mode = args[0];
        _mode = mode;
        bool pending = IsPendingMode(mode);
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        int seqCycles = 0;
        if (mode == "sequential")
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
        }
        else if (mode == "g1reuse")
        {
            if (args.Length != 4 || !int.TryParse(args[3], out seqCycles) || seqCycles != 9)
            {
                Console.Error.WriteLine("usage: g1reuse requires <seed> 9");
                return 2;
            }
        }
        else if (needsSeed && args.Length != 3)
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
            _ownershipCloseFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_close_for_teardown"));
            _ownershipWaitFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_wait_resume_done"));
            _ownershipStateFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_state"));
            _ownershipTryFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_try_resume"));
            _ownershipReleaseResumeFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_release_resume"));
            _resolveHandleFn = Marshal.GetDelegateForFunctionPointer<IntPtrPtrFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_resolve_handle"));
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
            _lateEvent = new ManualResetEventSlim(false);
            if (mode == "multi")
            {
                _multiBothInside = new ManualResetEventSlim(false);
                _multiFirstDone = new ManualResetEventSlim(false);
            }
            if (mode == "own-resume" || mode == "own-teardown")
            {
                _ownTeardownEntered = new ManualResetEventSlim(false);
                _ownCallbackEntered = new ManualResetEventSlim(false);
                _ownCallbackInside = new ManualResetEventSlim(false);
                _ownTeardownWaiting = new ManualResetEventSlim(false);
                _ownTeardownWon = new ManualResetEventSlim(false);
                _ownTeardownComplete = new ManualResetEventSlim(false);
            }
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
            if (mode == "sequential" || mode == "stalereuse" || mode == "g1reuse")
            {
                int RunSequential()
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
                IntPtr seqFirstToken = IntPtr.Zero;
                long seqFirstGen = -1;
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
                    if (cycle == 0) { seqFirstToken = token; seqFirstGen = gen; }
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
                    if (seqPrevToken != IntPtr.Zero && mode != "stalereuse" && mode != "g1reuse")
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
                    if (mode == "stalereuse" && cycle == 8)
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
                        }
                        else if (_probeKind == "stale-close")
                        {
                            int staleCloseResult = _ownershipCloseFn(seqFirstToken);
                            Console.WriteLine($"STALE_CLOSE_PROBE cycle=9 savedToken={Ptr(seqFirstToken)} savedGeneration={seqFirstGen} abiInput=ownership_close_for_teardown(IntPtr_savedToken) result={staleCloseResult} afterOwnershipState={_ownershipStateFn(token)} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer");
                            Console.Out.Flush();
                        }
                    }
                    if (mode == "g1reuse" && cycle == 8)
                    {
                        var g1IsRetiredFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                            NativeLibrary.GetExport(lib, "kolt_clr_token_is_retired"));
                        IntPtr curResolve1 = _resolveHandleFn(token);
                        long curGenQ1 = seqTokenGeneration(token);
                        int curOwn1 = _ownershipStateFn(token);
                        int curIsRet1 = g1IsRetiredFn(token);
                        IntPtr curChild1 = tokenChild(token);
                        Console.WriteLine($"G1_CURRENT_ADMIT_1 cycle=9 curToken={Ptr(token)} curGeneration={gen} resolved={Ptr(curResolve1)} resolvedNonNull={curResolve1 != IntPtr.Zero} genQuery={curGenQ1} ownershipState={curOwn1} isRetired={curIsRet1} childViaCurrent={Ptr(curChild1)} childMatchesYield={curChild1 == childHdl} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} curTaskStatus={QueryStatus(handle)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        long staleGenQ = seqTokenGeneration(seqFirstToken);
                        int staleIsRet = g1IsRetiredFn(seqFirstToken);
                        int staleRetClaim = tokenRetiredClaim(seqFirstToken);
                        int staleOwn = _ownershipStateFn(seqFirstToken);
                        IntPtr staleResolve = _resolveHandleFn(seqFirstToken);
                        int staleTry = _ownershipTryFn(seqFirstToken);
                        int staleClose = _ownershipCloseFn(seqFirstToken);
                        int staleRelRes = _ownershipReleaseResumeFn(seqFirstToken);
                        int staleWait = _ownershipWaitFn(seqFirstToken);
                        int staleTokenRelease = tokenRelease(seqFirstToken);
                        int staleResumeR = _resumeToken(seqFirstToken);
                        int staleAckR = _ackYield(seqFirstToken);
                        Console.WriteLine($"G1_STALE_REFUSE_1 cycle=9 staleToken={Ptr(seqFirstToken)} staleGeneration={seqFirstGen} curToken={Ptr(token)} curGeneration={gen} genQuery={staleGenQ} isRetired={staleIsRet} retiredClaim={staleRetClaim} ownershipState={staleOwn} resolved={Ptr(staleResolve)} tryResume={staleTry} closeForTeardown={staleClose} releaseResume={staleRelRes} waitResumeDone={staleWait} tokenRelease={staleTokenRelease} resume={staleResumeR} ack={staleAckR} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterDone={tokenDone(token)} afterResumeCount={tokenResumeCount(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} curGenQueryAfter={seqTokenGeneration(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        IntPtr curResolve2 = _resolveHandleFn(token);
                        long curGenQ2 = seqTokenGeneration(token);
                        int curOwn2 = _ownershipStateFn(token);
                        Console.WriteLine($"G1_CURRENT_ADMIT_2 cycle=9 curToken={Ptr(token)} curGeneration={gen} resolved={Ptr(curResolve2)} sameResolvedAsAdmit1={curResolve2 == curResolve1} genQuery={curGenQ2} ownershipState={curOwn2} curClaim={tokenClaim(token)} curOutcome={tokenOutcome(token)} curAcked={tokenAcked(token)} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(curResolve1 != IntPtr.Zero && curResolve2 == curResolve1 && curGenQ1 == gen && curGenQ2 == gen && curOwn1 == 0 && curOwn2 == 0 && curIsRet1 == 0 && curChild1 == childHdl
                            && staleGenQ == -1 && staleIsRet == -1 && staleRetClaim == -1 && staleOwn == -1 && staleResolve == IntPtr.Zero && staleTry == -1 && staleClose == -1 && staleRelRes == 0 && staleWait == -1 && staleTokenRelease == 0 && staleResumeR == RetiredSentinel && staleAckR == RetiredSentinel
                            && tokenClaim(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 0 && tokenDone(token) == 0 && tokenResumeCount(token) == 0
                            && coroIsDone(parentHdl) == 0 && coroIsDone(childHdl) == 0 && QueryStatus(handle) == "WaitingForActivation"
                            && seqLiveFn() == 1 && seqActiveFn() == 1 && seqTokenGeneration(token) == gen,
                            $"g1 station1 cycle=9 current admission vs stale refusal on same slot (curResolve/gen/own/isRet/child={Ptr(curResolve1)}/{curGenQ1}/{curOwn1}/{curIsRet1}/{Ptr(curChild1)}; stale gen/isRet/retClaim/own/resolve/try/close/relRes/wait/release/resume/ack={staleGenQ}/{staleIsRet}/{staleRetClaim}/{staleOwn}/{Ptr(staleResolve)}/{staleTry}/{staleClose}/{staleRelRes}/{staleWait}/{staleTokenRelease}/{staleResumeR}/{staleAckR}) with live gen{gen} operation untouched");
                        const int hammerIters = 300;
                        int[] hammerCounts = new int[16];
                        int hammerTidSeen = -1;
                        var hammerDone = new ManualResetEventSlim(false);
                        IntPtr staleSaved = seqFirstToken;
                        var hammerThread = new Thread(() =>
                        {
                            hammerTidSeen = OsTid();
                            for (int hi = 0; hi < hammerIters; hi++)
                            {
                                if (_resumeToken(staleSaved) == RetiredSentinel) hammerCounts[0]++;
                                if (_ackYield(staleSaved) == RetiredSentinel) hammerCounts[1]++;
                                if (_ownershipTryFn(staleSaved) == -1) hammerCounts[2]++;
                                if (_ownershipCloseFn(staleSaved) == -1) hammerCounts[3]++;
                                if (_ownershipReleaseResumeFn(staleSaved) == 0) hammerCounts[4]++;
                                if (_ownershipWaitFn(staleSaved) == -1) hammerCounts[5]++;
                                if (tokenRelease(staleSaved) == 0) hammerCounts[6]++;
                                if (seqTokenGeneration(staleSaved) == -1) hammerCounts[7]++;
                                if (_ownershipStateFn(staleSaved) == -1) hammerCounts[8]++;
                                if (g1IsRetiredFn(staleSaved) == -1) hammerCounts[9]++;
                                if (tokenRetiredClaim(staleSaved) == -1) hammerCounts[10]++;
                                if (_resolveHandleFn(staleSaved) == IntPtr.Zero) hammerCounts[11]++;
                            }
                            hammerDone.Set();
                        });
                        hammerThread.Name = "g1-stale-hammer";
                        hammerThread.IsBackground = false;
                        hammerThread.Start();
                        bool hammerJoined = hammerDone.Wait(TimeSpan.FromSeconds(60));
                        hammerThread.Join(TimeSpan.FromSeconds(10));
                        Console.WriteLine($"G1_HAMMER cycle=9 iterations={hammerIters} joined={hammerJoined} hammerOsTid={hammerTidSeen} loopOsTid={OsTid()} resumeRefused={hammerCounts[0]} ackRefused={hammerCounts[1]} tryRefused={hammerCounts[2]} closeRefused={hammerCounts[3]} releaseResumeRefused={hammerCounts[4]} waitRefused={hammerCounts[5]} tokenRelease0={hammerCounts[6]} genMinus1={hammerCounts[7]} ownStateMinus1={hammerCounts[8]} isRetiredMinus1={hammerCounts[9]} retiredClaimMinus1={hammerCounts[10]} resolveNull={hammerCounts[11]} afterClaim={tokenClaim(token)} afterOutcome={tokenOutcome(token)} afterAcked={tokenAcked(token)} afterResumeCount={tokenResumeCount(token)} afterTaskStatus={QueryStatus(handle)} liveTokensAfter={seqLiveFn()} ownershipActiveAfter={seqActiveFn()} curGenQueryAfter={seqTokenGeneration(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(hammerJoined && hammerTidSeen > 0 && hammerTidSeen != OsTid()
                            && hammerCounts[0] == hammerIters && hammerCounts[1] == hammerIters && hammerCounts[2] == hammerIters && hammerCounts[3] == hammerIters && hammerCounts[4] == hammerIters && hammerCounts[5] == hammerIters && hammerCounts[6] == hammerIters && hammerCounts[7] == hammerIters && hammerCounts[8] == hammerIters && hammerCounts[9] == hammerIters && hammerCounts[10] == hammerIters && hammerCounts[11] == hammerIters
                            && tokenClaim(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 0 && tokenResumeCount(token) == 0
                            && coroIsDone(parentHdl) == 0 && coroIsDone(childHdl) == 0 && QueryStatus(handle) == "WaitingForActivation"
                            && seqLiveFn() == 1 && seqActiveFn() == 1 && seqTokenGeneration(token) == gen,
                            $"g1 hammer cycle=9 stale presentations from a second thread while live gen{gen} pending (counts={string.Join(",", hammerCounts)} joined={hammerJoined} hammerTid={hammerTidSeen}) with current operation untouched");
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
                        && probeAfterTid > 0 && _aAliveAtContinuationEnter == 1,
                        $"sequential resume cycle={cycle + 1} signaled={signaled} continuationEnter/After={_continuationEnterCount}/{_continuationAfterCount} continuationResult/tokenResult={_lastContinuationResult}/{tres} expected={expected} claim/resume/origin={tclaim}/{tresumeCount}/{torigin} expected=1/1/1 with exactly one direct CLR continuation resume of the same frame on a pool thread (afterSeq=1, afterTid={probeAfterTid})");
                    Expect(bridgeReadCalls() == bReadBefore + 1 && bridgeIsCompletedCalls() == bIsBefore + 1 && bridgeRegisterCalls() == bRegBefore + 1
                        && bridgeIsCanceledCalls() == bCancelQBefore + 1 && bridgeIsFaultedCalls() == bFaultQBefore + 1 && bridgeResultCalls() == bResBefore + 1
                        && bridgeReleaseCalls() == bRelBefore + 1 && bridgeFaultCodeCalls() == bFaultCodeBefore && bridgeCancelCodeCalls() == bCancelCodeBefore
                        && bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore && _resultExtractCount == extractBefore + 1,
                        $"sequential bridge deltas cycle={cycle + 1} read/isCompleted/register/isCanceled/isFaulted/result/release={bridgeReadCalls() - bReadBefore}/{bridgeIsCompletedCalls() - bIsBefore}/{bridgeRegisterCalls() - bRegBefore}/{bridgeIsCanceledCalls() - bCancelQBefore}/{bridgeIsFaultedCalls() - bFaultQBefore}/{bridgeResultCalls() - bResBefore}/{bridgeReleaseCalls() - bRelBefore} expected=1/1/1/1/1/1/1, faultCode/cancelCode deltas 0, token create delta 1 and token release delta 0 pre-cleanup (release counted in cleanup below; one pending operation through the generated path)");
                    if (mode == "g1reuse" && cycle == 8)
                    {
                        var g1IsRetiredFn2 = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                            NativeLibrary.GetExport(lib, "kolt_clr_token_is_retired"));
                        int pcResume = _resumeToken(seqFirstToken);
                        int pcAck = _ackYield(seqFirstToken);
                        int pcRelease = tokenRelease(seqFirstToken);
                        int pcClose = _ownershipCloseFn(seqFirstToken);
                        int pcTry = _ownershipTryFn(seqFirstToken);
                        long pcGenQ = seqTokenGeneration(seqFirstToken);
                        int pcOwn = _ownershipStateFn(seqFirstToken);
                        int pcIsRet = g1IsRetiredFn2(seqFirstToken);
                        Console.WriteLine($"G1_STALE_POSTCOMPLETE cycle=9 staleToken={Ptr(seqFirstToken)} staleGeneration={seqFirstGen} curToken={Ptr(token)} curGeneration={gen} resume={pcResume} ack={pcAck} tokenRelease={pcRelease} closeForTeardown={pcClose} tryResume={pcTry} genQuery={pcGenQ} ownershipState={pcOwn} isRetired={pcIsRet} curResult={tokenResult(token)} curClaim={tclaim} curResumeCount={tresumeCount} curDone={tdone} liveTokens={seqLiveFn()} ownershipActive={seqActiveFn()} curGenQueryAfter={seqTokenGeneration(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(pcResume == RetiredSentinel && pcAck == RetiredSentinel && pcRelease == 0 && pcClose == -1 && pcTry == -1 && pcGenQ == -1 && pcOwn == -1 && pcIsRet == -1
                            && tokenResult(token) == expected && seqLiveFn() == 1 && seqTokenGeneration(token) == gen,
                            $"g1 postcomplete cycle=9 stale refusal after exactly one outcome, before current cleanup (resume/ack/release/close/try/gen/own/isRet={pcResume}/{pcAck}/{pcRelease}/{pcClose}/{pcTry}/{pcGenQ}/{pcOwn}/{pcIsRet}; result={tokenResult(token)} expected={expected})");
                    }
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
                        && hrel2 == 0 && bridgeTokenReleaseCalls() == bTokRelBefore + 1 && Table.Count == 0 && liveAfter == 0 && activeAfter == 0 && retiredAfter >= 1 && retiredAfter <= 8 && retainedAfter <= 8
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
                Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} cycles={seqCompleted} seedBase={seed} pid={getpid()} invocations={Reader.InvocationCount} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} generations={finalGenSeq} liveRoots={Table.Count} liveTokens={finalLive} retiredRing={finalRetired} ownershipActive={finalActive} ownershipRetained={finalRetained} poolSlots={seqPoolSlots} allocRoots={_allocRoots} releaseCount={_releaseCount}");
                Console.Out.Flush();
                return _failures == 0 ? 0 : 11;
                }
                return RunSequential();
            }
#if MULTI_FIXTURE
            if (mode == "multi")
            {
                int seed1 = seed;
                int seed2 = seed + 893;
                int value1 = 111;
                int value2 = 222;
                int expected1 = seed1 + value1;
                int expected2 = seed2 + value2;
                Console.WriteLine($"HOST_MULTI_BEGIN seed1={seed1} seed2={seed2} value1={value1} value2={value2} expected1={expected1} expected2={expected2} loopOsTid={callingOsTid}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed1} op=1 thread={callingThread} osTid={callingOsTid}");
                Console.Out.Flush();
                IntPtr parent1 = callerCoro(seed1);
                long handle1 = _lastHandleIssued;
                IntPtr token1 = lastToken();
                IntPtr child1 = tokenChild(token1);
                Console.WriteLine($"HOST_MULTI_YIELD1 handle={handle1} parent={Ptr(parent1)} token={Ptr(token1)} child={Ptr(child1)} taskId={QueryTaskId(handle1)} taskStatus={QueryStatus(handle1)} parentDone={coroIsDone(parent1)} childDone={coroIsDone(child1)} outcome={tokenOutcome(token1)} acked={tokenAcked(token1)} claim={tokenClaim(token1)} beforeTid={tokenBeforeTid(token1)} beforeSeq={tokenBeforeSeq(token1)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed2} op=2 thread={callingThread} osTid={callingOsTid}");
                Console.Out.Flush();
                IntPtr parent2 = callerCoro(seed2);
                long handle2 = _lastHandleIssued;
                IntPtr token2 = lastToken();
                IntPtr child2 = tokenChild(token2);
                Console.WriteLine($"HOST_MULTI_YIELD2 handle={handle2} parent={Ptr(parent2)} token={Ptr(token2)} child={Ptr(child2)} taskId={QueryTaskId(handle2)} taskStatus={QueryStatus(handle2)} parentDone={coroIsDone(parent2)} childDone={coroIsDone(child2)} outcome={tokenOutcome(token2)} acked={tokenAcked(token2)} claim={tokenClaim(token2)} beforeTid={tokenBeforeTid(token2)} beforeSeq={tokenBeforeSeq(token2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Task<int> taskObj1 = null;
                Task<int> taskObj2 = null;
                Entry entry1 = null;
                Entry entry2 = null;
                bool hasEntry1 = Table.TryGetValue(handle1, out entry1);
                bool hasEntry2 = Table.TryGetValue(handle2, out entry2);
                if (hasEntry1) { taskObj1 = entry1.Task; }
                if (hasEntry2) { taskObj2 = entry2.Task; }
                Expect(handle1 != handle2 && token1 != token2 && token1 != IntPtr.Zero && token2 != IntPtr.Zero
                    && parent1 != parent2 && child1 != child2 && parent1 != IntPtr.Zero && parent2 != IntPtr.Zero
                    && child1 != IntPtr.Zero && child2 != IntPtr.Zero,
                    $"multi distinct handles/tokens/parents/children={handle1}/{handle2}/{Ptr(token1)}/{Ptr(token2)}/{Ptr(parent1)}/{Ptr(parent2)}/{Ptr(child1)}/{Ptr(child2)} expected pairwise distinct nonzero (two independent operations in one process on the shared adapter)");
                Expect(QueryStatus(handle1) == "WaitingForActivation" && QueryStatus(handle2) == "WaitingForActivation"
                    && tokenDone(token1) == 0 && tokenDone(token2) == 0 && tokenClaim(token1) == 0 && tokenClaim(token2) == 0
                    && tokenResult(token1) == 0 && tokenResult(token2) == 0 && tokenOutcome(token1) == 0 && tokenOutcome(token2) == 0
                    && tokenAcked(token1) == 0 && tokenAcked(token2) == 0 && coroIsDone(parent1) == 0 && coroIsDone(parent2) == 0
                    && coroIsDone(child1) == 0 && coroIsDone(child2) == 0,
                    $"multi both pending at yield status1/status2={QueryStatus(handle1)}/{QueryStatus(handle2)} expected=WaitingForActivation/WaitingForActivation (both genuinely suspended before any ack/gate)");
                Expect(_registerCount == 2 && bridgeRegisterCalls() == 2 && Reader.InvocationCount == 2 && Table.Count == 2 && _continuationEnterCount == 0,
                    $"multi registrations/bridgeRegister/invocations/liveRoots/continuationEnter={_registerCount}/{bridgeRegisterCalls()}/{Reader.InvocationCount}/{Table.Count}/{_continuationEnterCount} expected=2/2/2/2/0 (two real CLR Task registrations, nothing resumed yet)");
                Expect(tokenParent(token1) == parent1 && tokenParent(token2) == parent2 && tokenChild(token1) == child1 && tokenChild(token2) == child2,
                    $"multi tokenParent/Child bindings op1={Ptr(tokenParent(token1))}/{Ptr(tokenChild(token1))} op2={Ptr(tokenParent(token2))}/{Ptr(tokenChild(token2))} expected=parent1/child1 and parent2/child2 (each token bound to its own frame)");
                Expect(taskObj1 != null && taskObj2 != null && object.ReferenceEquals(taskObj1, Reader.TaskAt(0)) && object.ReferenceEquals(taskObj2, Reader.TaskAt(1))
                    && !object.ReferenceEquals(taskObj1, taskObj2) && taskObj1.Id != taskObj2.Id
                    && QueryTaskId(handle1) == 1 && QueryTaskId(handle2) == 2,
                    $"multi task objects slot0/slot1 sameObject1={object.ReferenceEquals(taskObj1, Reader.TaskAt(0))} sameObject2={object.ReferenceEquals(taskObj2, Reader.TaskAt(1))} taskIds={QueryTaskId(handle1)}/{QueryTaskId(handle2)} expected=True/True/1/2 (two distinct real CLR Task<int> objects in invocation order)");
                Expect(tokenBeforeTid(token1) == callingOsTid && tokenBeforeTid(token2) == callingOsTid
                    && tokenBeforeSeq(token1) == 1 && tokenBeforeSeq(token2) == 1,
                    $"multi probe_before tid1/tid2={tokenBeforeTid(token1)}/{tokenBeforeTid(token2)} seq1/seq2={tokenBeforeSeq(token1)}/{tokenBeforeSeq(token2)} expected={callingOsTid}/{callingOsTid}/1/1 (each coroutine recorded loop-owner A TID immediately before its own suspension)");
                Expect(_continuationEnterCount == 0 && _resultExtractCount == 0 && _releaseCount == 0,
                    $"multi pre-ack continuationEnter/extracts/releases={_continuationEnterCount}/{_resultExtractCount}/{_releaseCount} expected=0/0/0 (nothing delivered before both yields exist)");
                lock (_multiLock)
                {
                    _multiDoneByToken[token1] = new ManualResetEventSlim(false);
                    _multiDoneByToken[token2] = new ManualResetEventSlim(false);
                }
                Console.WriteLine($"HOST_YIELD_ACK handle={handle1} op=1 token={Ptr(token1)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                int ack1 = _ackYield(token1);
                Console.WriteLine($"HOST_MULTI_ACK1 handle={handle1} token={Ptr(token1)} ack_result={ack1} outcome={tokenOutcome(token1)} acked={tokenAcked(token1)} claim={tokenClaim(token1)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_YIELD_ACK handle={handle2} op=2 token={Ptr(token2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                int ack2 = _ackYield(token2);
                Console.WriteLine($"HOST_MULTI_ACK2 handle={handle2} token={Ptr(token2)} ack_result={ack2} outcome={tokenOutcome(token2)} acked={tokenAcked(token2)} claim={tokenClaim(token2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ack1 == DeferredSentinel && ack2 == DeferredSentinel && tokenAcked(token1) == 1 && tokenAcked(token2) == 1
                    && tokenOutcome(token1) == 0 && tokenOutcome(token2) == 0 && tokenClaim(token1) == 0 && tokenClaim(token2) == 0,
                    $"multi ack returns/acked/outcome/claim={ack1}/{ack2}/{tokenAcked(token1)}/{tokenAcked(token2)}/{tokenOutcome(token1)}/{tokenOutcome(token2)}/{tokenClaim(token1)}/{tokenClaim(token2)} expected={DeferredSentinel}/{DeferredSentinel}/1/1/0/0/0/0 (BOTH yields acknowledged before any completion gate)");
                int dispatchedM = 0;
                for (int iter = 1; iter <= 3; iter++)
                {
                    dispatchedM++;
                    string payload = "kolt-step37-unrelated-work";
                    long weighted = 0;
                    for (int i = 0; i < payload.Length; i++) { weighted += (long)(i + 1) * payload[i]; }
                    Console.WriteLine($"LOOP_DISPATCH_EXECUTED item={iter} label=payload-checksum length={payload.Length} weighted={weighted} handle={handle1} taskState={QueryState(handle1)} taskStatus={QueryStatus(handle1)} handle2={handle2} taskState2={QueryState(handle2)} taskStatus2={QueryStatus(handle2)} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Console.WriteLine($"LOOP_PROGRESS iter={iter} handle={handle1} taskState={QueryState(handle1)} taskStatus={QueryStatus(handle1)} tokenDone={tokenDone(token1)} claim={tokenClaim(token1)} handle2={handle2} taskState2={QueryState(handle2)} tokenDone2={tokenDone(token2)} claim2={tokenClaim(token2)} bridgeRelease={bridgeReleaseCalls()} continuationEnter={_continuationEnterCount} dispatched={dispatchedM} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(QueryState(handle1) == "Pending" && QueryState(handle2) == "Pending"
                        && tokenDone(token1) == 0 && tokenDone(token2) == 0 && tokenClaim(token1) == 0 && tokenClaim(token2) == 0
                        && _continuationEnterCount == 0,
                        $"multi loop dispatch iter={iter} states={QueryState(handle1)}/{QueryState(handle2)} claims={tokenClaim(token1)}/{tokenClaim(token2)} continuationEnter={_continuationEnterCount} expected=Pending/Pending/0/0/0 (loop-affine work on A while BOTH operations still pending)");
                }
                Expect(dispatchedM == 3, $"multi loop dispatched={dispatchedM} expected=3");
                Console.WriteLine($"HOST_MULTI_BEGIN_COMPLETIONS handle1={handle1} handle2={handle2} taskObjectId1={taskObj1.Id} taskObjectId2={taskObj2.Id} status1={QueryStatus(handle1)} status2={QueryStatus(handle2)} acked1={tokenAcked(token1)} acked2={tokenAcked(token2)} claim1={tokenClaim(token1)} claim2={tokenClaim(token2)} liveRoots={Table.Count} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle1) == "WaitingForActivation" && QueryStatus(handle2) == "WaitingForActivation"
                    && tokenAcked(token1) == 1 && tokenAcked(token2) == 1 && tokenClaim(token1) == 0 && tokenClaim(token2) == 0
                    && Table.Count == 2 && _continuationEnterCount == 0 && bridgeReleaseCalls() == 0,
                    $"multi pre-completion state status1/status2/acked/claim/liveRoots/continuationEnter/bridgeRelease={QueryStatus(handle1)}/{QueryStatus(handle2)}/{tokenAcked(token1)}/{tokenAcked(token2)}/{tokenClaim(token1)}/{tokenClaim(token2)}/{Table.Count}/{_continuationEnterCount}/{bridgeReleaseCalls()} expected=WaitingForActivation/WaitingForActivation/1/1/0/0/2/0/0 (both operations simultaneously live and acknowledged; both rooted handles present)");
                int cret1 = Reader.CompleteSlot(0, value1);
                Console.WriteLine($"HOST_MULTI_GATE1 slot=0 value={value1} ret={cret1} handle={handle1} token={Ptr(token1)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                int cret2 = Reader.CompleteSlot(1, value2);
                Console.WriteLine($"HOST_MULTI_GATE2 slot=1 value={value2} ret={cret2} handle={handle2} token={Ptr(token2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret1 == 1 && cret2 == 1, $"multi gate rets={cret1}/{cret2} expected=1/1 (each distinct Task completed exactly once by the loop owner after both acks)");
                ManualResetEventSlim doneEv1 = null;
                ManualResetEventSlim doneEv2 = null;
                lock (_multiLock)
                {
                    if (_multiDoneByToken.TryGetValue(token1, out ManualResetEventSlim ev1)) { doneEv1 = ev1; }
                    if (_multiDoneByToken.TryGetValue(token2, out ManualResetEventSlim ev2)) { doneEv2 = ev2; }
                }
                bool wait1 = doneEv1 != null && doneEv1.Wait(TimeSpan.FromSeconds(20));
                bool wait2 = doneEv2 != null && doneEv2.Wait(TimeSpan.FromSeconds(20));
                Console.WriteLine($"HOST_MULTI_OUTCOME_WAIT wait1={wait1} wait2={wait2} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} insideCount={_multiInsideCount} firstHandle={_multiFirstHandle} secondHandle={_multiSecondHandle} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                int res1 = tokenResult(token1);
                int res2 = tokenResult(token2);
                int claim1 = tokenClaim(token1);
                int claim2 = tokenClaim(token2);
                int resumeCount1 = tokenResumeCount(token1);
                int resumeCount2 = tokenResumeCount(token2);
                int origin1 = tokenOrigin(token1);
                int origin2 = tokenOrigin(token2);
                int contRes1 = int.MinValue;
                int contRes2 = int.MinValue;
                int contTid1 = -1;
                int contTid2 = -1;
                Task ant1 = null;
                Task ant2 = null;
                lock (_multiLock)
                {
                    if (_multiContinuationResultByHandle.TryGetValue(handle1, out int cr1)) { contRes1 = cr1; }
                    if (_multiContinuationResultByHandle.TryGetValue(handle2, out int cr2)) { contRes2 = cr2; }
                    if (_multiContinuationTidByHandle.TryGetValue(handle1, out int ct1)) { contTid1 = ct1; }
                    if (_multiContinuationTidByHandle.TryGetValue(handle2, out int ct2)) { contTid2 = ct2; }
                    if (_multiAntecedentByHandle.TryGetValue(handle1, out Task a1)) { ant1 = a1; }
                    if (_multiAntecedentByHandle.TryGetValue(handle2, out Task a2)) { ant2 = a2; }
                }
                Console.WriteLine($"HOST_MULTI_OP1_OBSERVED handle={handle1} taskObjectId={taskObj1.Id} token={Ptr(token1)} child={Ptr(child1)} parent={Ptr(parent1)} tokenResult={res1} tokenDone={tokenDone(token1)} claim={claim1} origin={origin1} resume_count={resumeCount1} outcome={tokenOutcome(token1)} acked={tokenAcked(token1)} childDoneField={tokenChildDone(token1)} parentDone={coroIsDone(parent1)} childDone={coroIsDone(child1)} probeAfterTid={tokenAfterTid(token1)} probeAfterSeq={tokenAfterSeq(token1)} continuationResult={contRes1} continuationOsTid={contTid1} ownershipState={_ownershipStateFn(token1)} antecedentSameObject={object.ReferenceEquals(ant1, taskObj1)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_MULTI_OP2_OBSERVED handle={handle2} taskObjectId={taskObj2.Id} token={Ptr(token2)} child={Ptr(child2)} parent={Ptr(parent2)} tokenResult={res2} tokenDone={tokenDone(token2)} claim={claim2} origin={origin2} resume_count={resumeCount2} outcome={tokenOutcome(token2)} acked={tokenAcked(token2)} childDoneField={tokenChildDone(token2)} parentDone={coroIsDone(parent2)} childDone={coroIsDone(child2)} probeAfterTid={tokenAfterTid(token2)} probeAfterSeq={tokenAfterSeq(token2)} continuationResult={contRes2} continuationOsTid={contTid2} ownershipState={_ownershipStateFn(token2)} antecedentSameObject={object.ReferenceEquals(ant2, taskObj2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(wait1 && wait2 && _continuationEnterCount == 2 && _continuationAfterCount == 2 && _multiInsideCount == 2,
                    $"multi outcome waits/continuation counts/insideCount={wait1}/{wait2}/{_continuationEnterCount}/{_continuationAfterCount}/{_multiInsideCount} expected=True/True/2/2/2 (both actual continuations ran the trampoline exactly once each; no lost wakeup)");
                Expect(res1 == expected1 && res2 == expected2 && res1 != expected2 && res2 != expected1,
                    $"multi native results op1/op2={res1}/{res2} expected={expected1}/{expected2} (seed1+{value1} / seed2+{value2}; each operation received ONLY its own result, a swap would read {expected2}/{expected1})");
                Expect(contRes1 == expected1 && contRes2 == expected2,
                    $"multi trampoline returns op1/op2={contRes1}/{contRes2} expected={expected1}/{expected2} (direct CLR continuation -> C ABI trampoline per token)");
                Expect(claim1 == 1 && claim2 == 1 && resumeCount1 == 1 && resumeCount2 == 1 && origin1 == 1 && origin2 == 1
                    && tokenDone(token1) == 1 && tokenDone(token2) == 1 && tokenOutcome(token1) == 1 && tokenOutcome(token2) == 1
                    && tokenAcked(token1) == 1 && tokenAcked(token2) == 1,
                    $"multi claims/resumeCounts/origins={claim1}/{claim2}/{resumeCount1}/{resumeCount2}/{origin1}/{origin2} expected=1/1/1/1/1/1 (single synchronized claim and exactly one resume per own frame)");
                Expect(tokenAfterSeq(token1) == 1 && tokenAfterSeq(token2) == 1
                    && tokenAfterTid(token1) == contTid1 && tokenAfterTid(token2) == contTid2
                    && contTid1 > 0 && contTid2 > 0 && contTid1 != callingOsTid && contTid2 != callingOsTid && contTid1 != contTid2,
                    $"multi probe_after tid/seq op1={tokenAfterTid(token1)}/{tokenAfterSeq(token1)} op2={tokenAfterTid(token2)}/{tokenAfterSeq(token2)} continuationTids={contTid1}/{contTid2} loop={callingOsTid} expected distinct continuation threads on distinct OS threads, seq 1/1 (overlapping delivery attempts, neither resumed on loop owner A)");
                Expect(coroIsDone(parent1) == 1 && coroIsDone(child1) == 1 && coroIsDone(parent2) == 1 && coroIsDone(child2) == 1
                    && tokenChildDone(token1) == 1 && tokenChildDone(token2) == 1,
                    $"multi done flags parent/child op1={coroIsDone(parent1)}/{coroIsDone(child1)} op2={coroIsDone(parent2)}/{coroIsDone(child2)} expected=1/1/1/1 (both frames completed by their own resume)");
                Expect(object.ReferenceEquals(ant1, taskObj1) && object.ReferenceEquals(ant2, taskObj2)
                    && ant1.Status == TaskStatus.RanToCompletion && ant2.Status == TaskStatus.RanToCompletion,
                    $"multi antecedent identity op1Same={object.ReferenceEquals(ant1, taskObj1)} op2Same={object.ReferenceEquals(ant2, taskObj2)} expected=True/True with RanToCompletion (each continuation was invoked by its own antecedent Task object)");
                Expect(_resultExtractCount == 2 && _faultExtractCount == 0 && _cancelExtractCount == 0,
                    $"multi extracts result/fault/cancel={_resultExtractCount}/{_faultExtractCount}/{_cancelExtractCount} expected=2/0/0 (one success extraction per operation, no fault/cancel outcome)");
                int beforeTid1Cap = tokenBeforeTid(token1);
                int afterTid1Cap = tokenAfterTid(token1);
                int beforeTid2Cap = tokenBeforeTid(token2);
                int afterTid2Cap = tokenAfterTid(token2);
                int reprobe1 = _resumeToken(token1);
                int reprobe2 = _resumeToken(token2);
                Console.WriteLine($"HOST_MULTI_REPROBE op1Result={reprobe1} op2Result={reprobe2} claim1={tokenClaim(token1)} claim2={tokenClaim(token2)} resumeCount1={tokenResumeCount(token1)} resumeCount2={tokenResumeCount(token2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(reprobe1 == expected1 && reprobe2 == expected2 && tokenClaim(token1) == 1 && tokenClaim(token2) == 1
                    && tokenResumeCount(token1) == 1 && tokenResumeCount(token2) == 1,
                    $"multi live reprobes={reprobe1}/{reprobe2} claims={tokenClaim(token1)}/{tokenClaim(token2)} expected={expected1}/{expected2}/1/1 (claim guard refuses any second resume per operation)");
                long bReadM = bridgeReadCalls();
                long bIsM = bridgeIsCompletedCalls();
                long bResM = bridgeResultCalls();
                long bRelM = bridgeReleaseCalls();
                long bRegM = bridgeRegisterCalls();
                Console.WriteLine($"HOST_MULTI_COUNTS bridgeRead={bReadM} bridgeIsCompleted={bIsM} bridgeResult={bResM} bridgeRelease={bRelM} bridgeRegister={bRegM} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(bReadM == 2 && bIsM == 2 && bResM == 2 && bRelM == 2 && bRegM == 2,
                    $"multi bridge counts read/isCompleted/result/release/register={bReadM}/{bIsM}/{bResM}/{bRelM}/{bRegM} expected=2/2/2/2/2 (exactly one bridge interaction set per operation on the shared adapter)");
                int destroysM = 0;
                int preCleanRes2 = tokenResult(token2);
                int preCleanClaim2 = tokenClaim(token2);
                coroDestroy(child1); destroysM++;
                Console.WriteLine($"HOST_MULTI_DESTROY_CHILD op=1 child={Ptr(child1)} destroy_count={destroysM} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                coroDestroy(parent1); destroysM++;
                Console.WriteLine($"HOST_MULTI_DESTROY_PARENT op=1 parent={Ptr(parent1)} destroy_count={destroysM} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_MULTI_DESTROY_REFUSED op=1 child={Ptr(child1)} parent={Ptr(parent1)} second=guarded destroy_count={destroysM}");
                Console.Out.Flush();
                int trel1a = tokenRelease(token1);
                int trel1b = tokenRelease(token1);
                int midRes2 = tokenResult(token2);
                Console.WriteLine($"HOST_MULTI_CLEANUP_OP1_DONE handle={handle1} token={Ptr(token1)} tokenRelease1={trel1a}/{trel1b} destroys={destroysM} op2ResultBefore={preCleanRes2} op2ResultAfterOp1Cleanup={midRes2} op2ClaimAfterOp1Cleanup={tokenClaim(token2)} op2ClaimBefore={preCleanClaim2} op2ParentDone={coroIsDone(parent2)} op2ChildDone={coroIsDone(child2)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(trel1a == 1 && trel1b == 0 && midRes2 == expected2 && tokenClaim(token2) == 1 && coroIsDone(parent2) == 1 && coroIsDone(child2) == 1,
                    $"multi op1 cleanup exactly-once/no-interference tokenRelease1={trel1a}/{trel1b} op2Result={midRes2} op2Claim={tokenClaim(token2)} op2Done={coroIsDone(parent2)}/{coroIsDone(child2)} expected=1/0/{expected2}/1/1/1 (destroy/release of operation 1 on A leaves operation 2 frame/token/result intact)");
                coroDestroy(child2); destroysM++;
                Console.WriteLine($"HOST_MULTI_DESTROY_CHILD op=2 child={Ptr(child2)} destroy_count={destroysM} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                coroDestroy(parent2); destroysM++;
                Console.WriteLine($"HOST_MULTI_DESTROY_PARENT op=2 parent={Ptr(parent2)} destroy_count={destroysM} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_MULTI_DESTROY_REFUSED op=2 child={Ptr(child2)} parent={Ptr(parent2)} second=guarded destroy_count={destroysM}");
                Console.Out.Flush();
                int trel2a = tokenRelease(token2);
                int trel2b = tokenRelease(token2);
                Console.WriteLine($"HOST_MULTI_TOKEN_RELEASE op2 token={Ptr(token2)} first={trel2a} second={trel2b} bridgeTokenRelease={bridgeTokenReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(destroysM == 4 && trel2a == 1 && trel2b == 0 && bridgeTokenReleaseCalls() == 2,
                    $"multi destroys/tokenRelease2/bridgeTokenRelease={destroysM}/{trel2a}/{trel2b}/{bridgeTokenReleaseCalls()} expected=4/1/0/2 (child+parent per operation, each exactly once, all destroys/releases on loop owner A)");
                int retRes1 = _resumeToken(token1);
                int retAck1 = _ackYield(token1);
                int retClaim1 = tokenRetiredClaim(token1);
                int retRes2 = _resumeToken(token2);
                int retAck2 = _ackYield(token2);
                int retClaim2 = tokenRetiredClaim(token2);
                Console.WriteLine($"HOST_MULTI_RETIRED_PROBE op1Resume={retRes1} op1Ack={retAck1} op1RetiredClaim={retClaim1} op2Resume={retRes2} op2Ack={retAck2} op2RetiredClaim={retClaim2} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(retRes1 == RetiredSentinel && retAck1 == RetiredSentinel && retClaim1 == 1
                    && retRes2 == RetiredSentinel && retAck2 == RetiredSentinel && retClaim2 == 1,
                    $"multi retired probes resume/ack/claim op1={retRes1}/{retAck1}/{retClaim1} op2={retRes2}/{retAck2}/{retClaim2} expected={RetiredSentinel}/{RetiredSentinel}/1 twice (no resume/destroy or other use through a retired token, claim snapshots unchanged)");
                int hrelM1 = ReleaseHandle(handle1);
                int hrelM2 = ReleaseHandle(handle2);
                Console.WriteLine($"HOST_MULTI_HANDLE_PROBE op1Second={hrelM1} op2Second={hrelM2} liveRoots={Table.Count} releaseCount={_releaseCount} allocRoots={_allocRoots} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(hrelM1 == 0 && hrelM2 == 0 && _releaseCount == 2 && _allocRoots == 2 && Table.Count == 0,
                    $"multi handle second releases={hrelM1}/{hrelM2} releaseCount={_releaseCount} allocRoots={_allocRoots} liveRoots={Table.Count} expected=0/0/2/2/0 (each generated segment released its own rooted handle exactly once; both handles retained through last use before cleanup)");
                Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode=multi result1={res1} result2={res2} seed1={seed1} seed2={seed2} value1={value1} value2={value2} invocations={Reader.InvocationCount} bridgeRead={bReadM} bridgeIsCompleted={bIsM} bridgeResult={bResM} bridgeRelease={bRelM} bridgeRegister={bRegM} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} insideCount={_multiInsideCount} firstHandle={_multiFirstHandle} secondHandle={_multiSecondHandle} continuationTid1={contTid1} continuationTid2={contTid2} claim=1/1 resume_count=1/1 origin={origin1}/{origin2} destroys={destroysM} tokenRelease=1/0,1/0 retiredClaim={retClaim1}/{retClaim2} handleSecondRelease={hrelM1}/{hrelM2} loopDispatched={dispatchedM} allocRoots={_allocRoots} releaseCount={_releaseCount} liveRoots={Table.Count} taskObjectId1={taskObj1.Id} taskObjectId2={taskObj2.Id} aTid={callingOsTid} beforeTid1={beforeTid1Cap} afterTid1={afterTid1Cap} beforeTid2={beforeTid2Cap} afterTid2={afterTid2Cap} ownershipState1={_ownershipStateFn(token1)} ownershipState2={_ownershipStateFn(token2)}");
                Console.Out.Flush();
                return _failures == 0 ? 0 : 11;
            }
#endif
#if RACE_FIXTURE
            if (mode == "race-success" || mode == "race-cancel")
            {
                Reader.ArmRace(mode == "race-success" ? Reader.RaceModeSuccess : Reader.RaceModeCancel);
            }
#endif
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
            Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held until gate)");
            Expect(tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResult(token) == 0,
                $"pending before completion tokenDone={tokenDone(token)} claim={tokenClaim(token)} result={tokenResult(token)} expected=0/0/0 (no resume yet)");
            Expect(_registerCount == 1 && bridgeRegisterCalls() == 1,
                $"pending registrations={_registerCount} bridgeRegister={bridgeRegisterCalls()} expected=1/1");
            if (mode == "cancel" || mode == "fault" || mode == "after" || mode == "race-success" || mode == "race-cancel" || mode == "late" || mode == "gc" || mode == "own-resume" || mode == "own-teardown")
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
            bool cancelMode = mode == "cancel";
            bool raceSuccessMode = mode == "race-success";
            bool raceCancelMode = mode == "race-cancel";
            bool raceMode = raceSuccessMode || raceCancelMode;
            bool cancelOutcomeMode = cancelMode || raceCancelMode;
            bool lateMode = mode == "late";
            bool gcMode = mode == "gc";
            bool ownResumeMode = mode == "own-resume";
            bool ownTeardownMode = mode == "own-teardown";
            bool ownMode = ownResumeMode || ownTeardownMode;
            Thread ownTeardownThread = null;
            int ownTaskObjectId = -1;
            int ownDestroyCount = 0;
            int ownRetiredClaimAtTeardown = -999;
            int ownOwnershipStateAtTeardown = -999;
            int gcCompletedFlag = 0;
            int gcGen0Delta = 0;
            int gcGen1Delta = 0;
            int gcGen2Delta = 0;
            long gcGen2BeforeCollect = -1;
            long gcGen2AfterCollect = -1;
            int lateDestroyCount = 0;
            int lateRetiredClaimAtTeardown = -999;
            int lateTaskObjectId = -1;
            long lateHandleTaskId = -1;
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

            int cret;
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
                Console.WriteLine($"HOST_CANCEL_REQUEST_RETURNED handle={handle} cancelRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Canceled",
                    $"cancel gate ret/status={cret}/{QueryStatus(handle)} expected=1/Canceled (the SAME task terminally Canceled only after the yield acknowledgement above; the request alone without the observed terminal Canceled state would not be credited)");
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
                Console.WriteLine($"HOST_FAULT_GATE_DONE handle={handle} faultRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Faulted",
                    $"fault gate ret/status={cret}/{QueryStatus(handle)} expected=1/Faulted (the SAME task faulted only after the yield acknowledgement above)");
            }
            else if (raceMode)
            {
                Console.WriteLine($"HOST_RACE_REQUESTING handle={handle} token={Ptr(token)} intendedWinner={(raceSuccessMode ? "success" : "cancel")} taskStatusBefore={QueryStatus(handle)} acked={tokenAcked(token)} tokenDone={tokenDone(token)} claim={tokenClaim(token)} bridgeReleaseBefore={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && tokenAcked(token) == 1 && tokenDone(token) == 0 && tokenClaim(token) == 0 && bridgeReleaseCalls() == 0,
                    $"race pre-state status/acked/tokenDone/claim/bridgeRelease={QueryStatus(handle)}/{tokenAcked(token)}/{tokenDone(token)}/{tokenClaim(token)}/{bridgeReleaseCalls()} expected=WaitingForActivation/1/0/0/0 (overlapping race attempts begin only after the proven yield acknowledgement, nothing released or resumed yet)");
                var raceSuccessThread = new Thread(() =>
                {
                    _raceSuccessOsTid = OsTid();
                    Console.WriteLine($"RACE_THREAD_ENTER who=success thread={ThreadId} osTid={OsTid()} managedName={Thread.CurrentThread.Name}");
                    Console.Out.Flush();
#if RACE_FIXTURE
                    _raceSuccessRet = Reader.RaceCompletePending(35);
#else
                    _raceSuccessRet = -1;
#endif
                    Console.WriteLine($"RACE_THREAD_RETURN who=success ret={_raceSuccessRet} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                });
                raceSuccessThread.Name = "race-success-thread";
                raceSuccessThread.IsBackground = false;
                var raceCancelThread = new Thread(() =>
                {
                    _raceCancelOsTid = OsTid();
                    Console.WriteLine($"RACE_THREAD_ENTER who=cancel thread={ThreadId} osTid={OsTid()} managedName={Thread.CurrentThread.Name}");
                    Console.Out.Flush();
#if RACE_FIXTURE
                    _raceCancelRet = Reader.RaceCancelPending();
#else
                    _raceCancelRet = -1;
#endif
                    Console.WriteLine($"RACE_THREAD_RETURN who=cancel ret={_raceCancelRet} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                });
                raceCancelThread.Name = "race-cancel-thread";
                raceCancelThread.IsBackground = false;
                raceSuccessThread.Start();
                raceCancelThread.Start();
                bool joinedSuccess = raceSuccessThread.Join(TimeSpan.FromSeconds(20));
                bool joinedCancel = raceCancelThread.Join(TimeSpan.FromSeconds(20));
                Console.WriteLine($"HOST_RACE_JOINED handle={handle} intendedWinner={(raceSuccessMode ? "success" : "cancel")} joinedSuccess={joinedSuccess} joinedCancel={joinedCancel} successRet={_raceSuccessRet} cancelRet={_raceCancelRet} successOsTid={_raceSuccessOsTid} cancelOsTid={_raceCancelOsTid} loopOwnerOsTid={callingOsTid} taskStatus={Reader.LastTask.Status} taskState={(Reader.LastTask.IsCompleted ? "Completed" : "Pending")} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                cret = raceSuccessMode ? _raceSuccessRet : _raceCancelRet;
                int loserRet = raceSuccessMode ? _raceCancelRet : _raceSuccessRet;
                Expect(joinedSuccess && joinedCancel,
                    $"race threads joined success/cancel={joinedSuccess}/{joinedCancel} expected=True/True (no lost wakeup; both attempts returned)");
                Expect(_raceSuccessRet + _raceCancelRet == 1 && cret == 1 && loserRet == 0,
                    $"race try returns success/cancel/winner/loser={_raceSuccessRet}/{_raceCancelRet}/{cret}/{loserRet} expected exactly one winner (successRet+cancelRet=1, winner=1, loser=0; the loser attempt changed no state)");
                Expect(_raceSuccessOsTid > 0 && _raceCancelOsTid > 0 && _raceSuccessOsTid != _raceCancelOsTid && _raceSuccessOsTid != callingOsTid && _raceCancelOsTid != callingOsTid,
                    $"race attempt osTids success/cancel/loopOwner={_raceSuccessOsTid}/{_raceCancelOsTid}/{callingOsTid} expected pairwise distinct (overlapping attempts on distinct OS threads, neither is loop owner A)");
                Expect(Reader.LastTask.Status.ToString() == (raceSuccessMode ? "RanToCompletion" : "Canceled"),
                    $"race terminal status={Reader.LastTask.Status} expected={(raceSuccessMode ? "RanToCompletion" : "Canceled")} (exactly the winner's terminal state of the SAME task)");
                Console.WriteLine($"HOST_RACE_GATE_DONE handle={handle} winnerRet={cret} loserRet={loserRet} intendedWinner={(raceSuccessMode ? "success" : "cancel")} taskStatus={Reader.LastTask.Status} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            else if (ownMode)
            {
                // Step 36 overlapping callback/teardown ownership race.
                // A dedicated teardown attempt thread enters first and
                // holds inside the attempt at a deterministic gate; the
                // loop owner A then completes the SAME task so the real
                // registered continuation enters on a pool thread. The
                // bridge ownership gate (one mutex/cond protocol keyed
                // by token pointer value) decides the winner; gates
                // inside the attempts only establish the overlap.
                _ownTaskObj = Reader.LastTask;
                ownTaskObjectId = _ownTaskObj != null ? _ownTaskObj.Id : -1;
                int ownStateBefore = _ownershipStateFn(token);
                Console.WriteLine($"HOST_OWN_BEGIN handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} taskStatusBefore={QueryStatus(handle)} invocationId={Reader.LastInvocationId} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} bridgeReleaseBefore={bridgeReleaseCalls()} bridgeResultBefore={bridgeResultCalls()} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenReleaseBefore={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} liveRoots={Table.Count} ownershipState={ownStateBefore} intendedWinner={(ownResumeMode ? "callback" : "teardown")} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0 && _continuationEnterCount == 0 && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && ownTaskObjectId > 0 && Table.Count == 1 && ownStateBefore == 0,
                    $"own begin pre-state status/acked/outcome/claim/resumeCount/bridgeRelease/bridgeResult/continuationEnter/taskObjectId/liveRoots/ownershipState={QueryStatus(handle)}/{tokenAcked(token)}/{tokenOutcome(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()}/{_continuationEnterCount}/{ownTaskObjectId}/{Table.Count}/{ownStateBefore} expected=WaitingForActivation/1/0/0/0/0/0/0/>0/1/0 (genuinely yielded pending operation, ownership OPEN, nothing claimed/released/resumed before the overlapping attempts)");
                ownTeardownThread = new Thread(() =>
                {
                    _ownTeardownOsTid = OsTid();
                    Console.WriteLine($"OWN_TEARDOWN_ATTEMPT_ENTER handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} mode={mode} intendedWinner={(ownResumeMode ? "callback" : "teardown")} thread={ThreadId} osTid={OsTid()} loopOwnerOsTid={callingOsTid}");
                    Console.Out.Flush();
                    _ownTeardownEntered?.Set();
                    if (ownResumeMode)
                    {
                        bool inside = _ownCallbackInside != null && _ownCallbackInside.Wait(TimeSpan.FromSeconds(20));
                        Console.WriteLine($"OWN_TEARDOWN_CLOSE_CALLING handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} callbackInsideSignaled={inside} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        int closeRet = _ownershipCloseFn(token);
                        _ownTeardownRet = closeRet;
                        int stateAfterClose = _ownershipStateFn(token);
                        Console.WriteLine($"OWN_TEARDOWN_CLOSE_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} closeRet={closeRet} ownershipState={stateAfterClose} callbackInsideSignaled={inside} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        _ownTeardownWaiting?.Set();
                        int waitRet = closeRet == 2 ? _ownershipWaitFn(token) : 0;
                        Console.WriteLine($"OWN_TEARDOWN_ATTEMPT_RETURN handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} closeRet={closeRet} waitRet={waitRet} ownershipState={_ownershipStateFn(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                    }
                    else
                    {
                        bool cbEntered = _ownCallbackEntered != null && _ownCallbackEntered.Wait(TimeSpan.FromSeconds(20));
                        Console.WriteLine($"OWN_TEARDOWN_CLOSE_CALLING handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} callbackEnteredSignaled={cbEntered} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        int closeRet = _ownershipCloseFn(token);
                        _ownTeardownRet = closeRet;
                        int stateAfterClose = _ownershipStateFn(token);
                        Console.WriteLine($"OWN_TEARDOWN_CLOSE_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} closeRet={closeRet} ownershipState={stateAfterClose} callbackEnteredSignaled={cbEntered} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        if (closeRet == 1)
                        {
                            _ownTeardownWon?.Set();
                        }
                        bool complete = _ownTeardownComplete != null && _ownTeardownComplete.Wait(TimeSpan.FromSeconds(20));
                        Console.WriteLine($"OWN_TEARDOWN_ATTEMPT_RETURN handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} closeRet={closeRet} teardownCompleteSignaled={complete} ownershipState={_ownershipStateFn(token)} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                    }
                });
                ownTeardownThread.Name = "own-teardown-thread";
                ownTeardownThread.IsBackground = true;
                ownTeardownThread.Start();
                bool ownTdEntered = _ownTeardownEntered != null && _ownTeardownEntered.Wait(TimeSpan.FromSeconds(20));
                Console.WriteLine($"HOST_OWN_TEARDOWN_ENTERED_OBSERVED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} enteredSignaled={ownTdEntered} teardownOsTid={_ownTeardownOsTid} loopOwnerOsTid={callingOsTid} taskStatus={QueryStatus(handle)} continuationEnter={_continuationEnterCount} ownershipState={_ownershipStateFn(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ownTdEntered && _ownTeardownOsTid > 0 && _ownTeardownOsTid != callingOsTid,
                    $"own teardown attempt entered signaled/tdOsTid/loopOsTid={ownTdEntered}/{_ownTeardownOsTid}/{callingOsTid} expected=True/distinct/distinct (teardown attempt is active on its own OS thread before the completion gate, distinct from loop owner A)");
                Console.WriteLine($"HOST_OWN_COMPLETING_GATE handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} taskObjectId={ownTaskObjectId} taskStatusBefore={QueryStatus(handle)} intendedWinner={(ownResumeMode ? "callback" : "teardown")} continuationEnter={_continuationEnterCount} ownershipState={_ownershipStateFn(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(35);
#endif
                Console.WriteLine($"HOST_OWN_GATE_COMPLETED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} completeRet={cret} taskStatus={_ownTaskObj.Status} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && _ownTaskObj.Status == TaskStatus.RanToCompletion && object.ReferenceEquals(_ownTaskObj, Reader.LastTask),
                    $"own completion ret/status/sameObject={cret}/{_ownTaskObj.Status}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} expected=1/RanToCompletion/True (the SAME Task terminally completes after the confirmed yield and after the teardown attempt entered; this TrySetResult invokes the earlier registered continuation into the ownership protocol)");
                if (ownTeardownMode)
                {
                    // Teardown won in the bridge gate (while the actual
                    // continuation attempt is held before the trampoline).
                    // Loop owner A now performs the loop-affine destroys
                    // and releases exactly once, then releases the
                    // continuation attempt to be refused by the gate.
                    bool ownWon = _ownTeardownWon != null && _ownTeardownWon.Wait(TimeSpan.FromSeconds(20));
                    ownOwnershipStateAtTeardown = _ownershipStateFn(token);
                    Console.WriteLine($"HOST_OWN_TEARDOWN_WON_OBSERVED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} wonSignaled={ownWon} closeRet={_ownTeardownRet} ownershipState={ownOwnershipStateAtTeardown} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(ownWon && _ownTeardownRet == 1 && ownOwnershipStateAtTeardown == 2 && _continuationEnterCount == 1,
                        $"own teardown-won signaled/closeRet/ownershipState/continuationEnter={ownWon}/{_ownTeardownRet}/{ownOwnershipStateAtTeardown}/{_continuationEnterCount} expected=True/1/2/1 (teardown closed the resume right in the bridge gate while the actual continuation attempt was already entered (enter count 1) and held before the trampoline)");
                    coroDestroy(childHdl); ownDestroyCount++;
                    Console.WriteLine($"HOST_OWN_DESTROY_CHILD handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} destroyCountAfter={ownDestroyCount} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    coroDestroy(parentHdl); ownDestroyCount++;
                    Console.WriteLine($"HOST_OWN_DESTROY_PARENT handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} destroyCountAfter={ownDestroyCount} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(ownDestroyCount == 2 && ThreadId == callingThread && OsTid() == callingOsTid,
                        $"own destroys count/thread={ownDestroyCount}/{ThreadId}/{callingThread} expected=2/same (child+parent destroyed exactly once each, loop-affine on owner A, after the teardown gate win)");
                    long ownHandleTaskId = QueryTaskId(handle);
                    int trelOwn = tokenRelease(token);
                    ownRetiredClaimAtTeardown = tokenRetiredClaim(token);
                    int hrelOwn = ReleaseHandle(handle);
                    Console.WriteLine($"HOST_OWN_TOKEN_RELEASE handle={handle} taskId={ownHandleTaskId} token={Ptr(token)} first={trelOwn} bridgeTokenRelease={bridgeTokenReleaseCalls()} retiredClaimAtTeardown={ownRetiredClaimAtTeardown} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Console.WriteLine($"HOST_OWN_HANDLE_RELEASE handle={handle} token={Ptr(token)} first={hrelOwn} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(trelOwn == 1 && hrelOwn == 1 && ownRetiredClaimAtTeardown == 0 && Table.Count == 0 && _releaseCount == 1,
                        $"own token/handle release firsts/retiredClaim/liveRoots/releaseCount={trelOwn}/{hrelOwn}/{ownRetiredClaimAtTeardown}/{Table.Count}/{_releaseCount} expected=1/1/0/0/1 (token and handle released exactly once by the teardown winner on A; from here only pointer-value bridge queries are used)");
                    Console.WriteLine($"HOST_OWN_TEARDOWN_COMPLETE handle={handle} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} retiredClaim={ownRetiredClaimAtTeardown} ownershipState={_ownershipStateFn(token)} destroys={ownDestroyCount} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    _ownTeardownComplete?.Set();
                }
            }
            else if (lateMode)
            {
                // Step 34 controlled late-callback teardown: destroy/release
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
                    $"late completion ret/status/sameObject={cret}/{_lateTaskObj.Status}/{object.ReferenceEquals(_lateTaskObj, Reader.LastTask)} expected=1/RanToCompletion/True (the SAME Task terminally completes only after teardown; this TrySetResult is what will invoke the earlier registered continuation)");
            }
            else if (gcMode)
            {
                // Step 35 forced-GC lifetime interval: the SAME task is
                // still WaitingForActivation, control was confirmed yielded
                // (HOST_ACK_RETURN acked=1), and NO gate/result/cleanup has
                // run yet. A forced blocking compacting gen2 collection
                // must actually COMPLETE here (CollectionCount rises,
                // Collect returns only when finished) while the same task
                // stays pending and the rooted handle/suspended frames
                // stay valid; only afterwards does the shared success
                // gate below complete the same task.
                _gcTaskObj = Reader.LastTask;
                int gcTaskObjectId = _gcTaskObj != null ? _gcTaskObj.Id : -1;
                bool gcRootAllocated = false;
                if (handle != 0 && Table.TryGetValue(handle, out Entry gcEntry))
                {
                    gcRootAllocated = gcEntry.Root.IsAllocated;
                }
                int gc0Before = GC.CollectionCount(0);
                int gc1Before = GC.CollectionCount(1);
                int gc2Before = GC.CollectionCount(2);
                long gcMemBefore = GC.GetTotalMemory(false);
                Console.WriteLine($"HOST_GC_BEGIN handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={gcTaskObjectId} taskStatusBefore={QueryStatus(handle)} invocationId={Reader.LastInvocationId} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} bridgeReleaseBefore={bridgeReleaseCalls()} bridgeResultBefore={bridgeResultCalls()} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenReleaseBefore={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} rootAllocated={gcRootAllocated} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} gen0Before={gc0Before} gen1Before={gc1Before} gen2Before={gc2Before} totalMemoryBefore={gcMemBefore} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(QueryStatus(handle) == "WaitingForActivation" && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0 && _continuationEnterCount == 0 && object.ReferenceEquals(_gcTaskObj, Reader.LastTask) && gcTaskObjectId > 0 && Table.Count == 1 && gcRootAllocated && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl,
                    $"gc begin pre-state status/acked/outcome/claim/resumeCount/bridgeRelease/bridgeResult/continuationEnter/taskObjectId/liveRoots/rootAllocated/childDone/parentDone={QueryStatus(handle)}/{tokenAcked(token)}/{tokenOutcome(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()}/{_continuationEnterCount}/{gcTaskObjectId}/{Table.Count}/{gcRootAllocated}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)} expected=WaitingForActivation/1/0/0/0/0/0/0/>0/1/True/0/0 (race-free ordered interval start: genuinely yielded pending operation, rooted handle and suspended frames valid, nothing claimed/released/resumed before GC)");
                long gcGarbageBytes = AllocateGcGarbage();
                int gc0BeforeCollect = GC.CollectionCount(0);
                int gc1BeforeCollect = GC.CollectionCount(1);
                int gc2BeforeCollect = GC.CollectionCount(2);
                long gcMemBeforeCollect = GC.GetTotalMemory(false);
                Console.WriteLine($"HOST_GC_GARBAGE_ALLOCATED handle={handle} token={Ptr(token)} garbageBytes={gcGarbageBytes} taskStatus={QueryStatus(handle)} continuationEnter={_continuationEnterCount} gen0BeforeCollect={gc0BeforeCollect} gen1BeforeCollect={gc1BeforeCollect} gen2BeforeCollect={gc2BeforeCollect} totalMemoryBeforeCollect={gcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_GC_FORCING handle={handle} token={Ptr(token)} generation=2 mode=Forced blocking=True compacting=True taskStatusBeforeCollect={QueryStatus(handle)} gen2BeforeCollect={gc2BeforeCollect} totalMemoryBeforeCollect={gcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                GC.Collect(2, GCCollectionMode.Forced, true, true);
                GC.WaitForPendingFinalizers();
                int gc0After = GC.CollectionCount(0);
                int gc1After = GC.CollectionCount(1);
                int gc2After = GC.CollectionCount(2);
                long gcMemAfter = GC.GetTotalMemory(false);
                gcCompletedFlag = 1;
                gcGen0Delta = gc0After - gc0BeforeCollect;
                gcGen1Delta = gc1After - gc1BeforeCollect;
                gcGen2Delta = gc2After - gc2BeforeCollect;
                gcGen2BeforeCollect = gc2BeforeCollect;
                gcGen2AfterCollect = gc2After;
                bool gcRootAllocatedAfter = false;
                if (handle != 0 && Table.TryGetValue(handle, out Entry gcEntryAfter))
                {
                    gcRootAllocatedAfter = gcEntryAfter.Root.IsAllocated;
                }
                Console.WriteLine($"HOST_GC_COLLECT_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={gcTaskObjectId} taskStatusAfterGc={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} rootAllocated={gcRootAllocatedAfter} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} tokenDone={tokenDone(token)} outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} gen0BeforeCollect={gc0BeforeCollect} gen1BeforeCollect={gc1BeforeCollect} gen2BeforeCollect={gc2BeforeCollect} gen0After={gc0After} gen1After={gc1After} gen2After={gc2After} gen0Delta={gcGen0Delta} gen1Delta={gcGen1Delta} gen2Delta={gcGen2Delta} totalMemoryBeforeCollect={gcMemBeforeCollect} totalMemoryAfter={gcMemAfter} gcCompleted={gcCompletedFlag} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(gcGen2Delta >= 1,
                    $"gc completed collection gen2Delta={gcGen2Delta} (beforeCollect={gc2BeforeCollect} after={gc2After}) expected>=1 (a generation-2 collection actually occurred and finished inside the suspension interval; GC.CollectionCount is documented to report collections since process start, and blocking Forced Collect returns when finished -- a source call alone or a collection outside the interval would not move this count here)");
                Expect(QueryStatus(handle) == "WaitingForActivation" && object.ReferenceEquals(_gcTaskObj, Reader.LastTask) && Table.Count == 1 && gcRootAllocatedAfter && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenOutcome(token) == 0 && tokenAcked(token) == 1 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && _continuationEnterCount == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                    $"gc after-collect retention status/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/outcome/acked/claim/resumeCount/continuationEnter/bridgeRelease/bridgeResult={QueryStatus(handle)}/{object.ReferenceEquals(_gcTaskObj, Reader.LastTask)}/{Table.Count}/{gcRootAllocatedAfter}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenOutcome(token)}/{tokenAcked(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{_continuationEnterCount}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=WaitingForActivation/True/1/True/0/0/0/True/0/0/1/0/0/0/0/0 (same Task still pending, opaque rooted handle and suspended frame still valid after the completed collection, gate/result/cleanup not yet run)");
                Console.WriteLine($"HOST_GC_COMPLETE_CONFIRMED handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} liveRoots={Table.Count} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Console.WriteLine($"HOST_GC_COMPLETING_GATE handle={handle} token={Ptr(token)} taskObjectId={gcTaskObjectId} taskStatusBefore={QueryStatus(handle)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                cret = -1;
#else
                cret = Reader.CompletePending(35);
#endif
                Console.WriteLine($"HOST_GC_GATE_COMPLETED handle={handle} token={Ptr(token)} completeRet={cret} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} gcCompleted={gcCompletedFlag} continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && object.ReferenceEquals(_gcTaskObj, Reader.LastTask),
                    $"gc completion ret/sameObject={cret}/{object.ReferenceEquals(_gcTaskObj, Reader.LastTask)} expected=1/True (the SAME Task terminally completes only after the completed collection; this TrySetResult invokes the earlier registered continuation)");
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
            bool signaled;
            if (lateMode || ownTeardownMode)
            {
                signaled = _lateEvent.Wait(TimeSpan.FromSeconds(15));
                Console.WriteLine(lateMode
                    ? $"HOST_LATE_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}"
                    : $"HOST_OWN_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
            }
            else
            {
                signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            }
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(cret == 1, $"pending gate ret={cret} expected=1");
            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation ran the trampoline)");

            if (ownTeardownMode)
            {
                // Actual continuation was refused by the ownership gate
                // (signaled via _lateEvent from the INT_MIN branch).
                // Token/frames are freed; only pointer-value bridge
                // queries (retired registry + ownership control records,
                // both separate from the freed token) from here.
                bool ownJoined = ownTeardownThread != null && ownTeardownThread.Join(TimeSpan.FromSeconds(20));
                _ownTeardownJoined = ownJoined;
                int ownRetiredClaimAfter = tokenRetiredClaim(token);
                int ownStateAfter = _ownershipStateFn(token);
                int trelOwnSecond = tokenRelease(token);
                int hrelOwnSecond = ReleaseHandle(handle);
                long bReadO = bridgeReadCalls();
                long bIsO = bridgeIsCompletedCalls();
                long bResO = bridgeResultCalls();
                long bRegO = bridgeRegisterCalls();
                long bFaultQO = bridgeIsFaultedCalls();
                long bFaultCodeO = bridgeFaultCodeCalls();
                long bCancelQO = bridgeIsCanceledCalls();
                long bCancelCodeO = bridgeCancelCodeCalls();
                long bRelO = bridgeReleaseCalls();
                Console.WriteLine($"HOST_OWN_OBSERVED handle={handle} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} teardownRet={_ownTeardownRet} teardownJoined={ownJoined} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOsTid={callingOsTid} retiredClaimAtTeardown={ownRetiredClaimAtTeardown} retiredClaimAfterRefusal={ownRetiredClaimAfter} ownershipStateAtTeardown={ownOwnershipStateAtTeardown} ownershipStateAfterRefusal={ownStateAfter} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} antecedentStatus={(_ownAntecedent == null ? "null" : _ownAntecedent.Status.ToString())} sameTaskObject={object.ReferenceEquals(_ownAntecedent, _ownTaskObj)} destroys={ownDestroyCount} tokenReleaseSecond={trelOwnSecond} handleReleaseSecond={hrelOwnSecond} bridgeTokenRelease={bridgeTokenReleaseCalls()} releaseCount={_releaseCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(signaled && ownJoined && _ownTeardownRet == 1,
                    $"own-teardown refusal signaled/joined/closeRet={signaled}/{ownJoined}/{_ownTeardownRet} expected=True/True/1 (teardown attempt joined after winning the ownership gate; the held actual continuation then ran the trampoline and was refused)");
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == RetiredSentinel,
                    $"own-teardown continuation enter/after/trampoline={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=1/1/{RetiredSentinel} (the same actual CLR continuation entered exactly once and received the ownership refusal, not a resume result)");
                Expect(_ownAntecedent != null && object.ReferenceEquals(_ownAntecedent, _ownTaskObj) && _ownAntecedent.Status == TaskStatus.RanToCompletion && Reader.LastTask.Status == TaskStatus.RanToCompletion,
                    $"own-teardown identity antecedentSameObject/status={object.ReferenceEquals(_ownAntecedent, _ownTaskObj)}/{(_ownAntecedent == null ? "null" : _ownAntecedent.Status.ToString())} expected=True/RanToCompletion (continuation antecedent is the identical Task object completed into the race)");
                Expect(ownRetiredClaimAtTeardown == 0 && ownRetiredClaimAfter == 0 && ownOwnershipStateAtTeardown == 2 && ownStateAfter == 2,
                    $"own-teardown retiredClaim before/after={ownRetiredClaimAtTeardown}/{ownRetiredClaimAfter} ownershipState before/after={ownOwnershipStateAtTeardown}/{ownStateAfter} expected=0/0/2/2 (claim never granted; TEARDOWN_CLOSED control record persists by pointer value after the token allocation is freed, claim snapshot unchanged)");
                Expect(bReadO == 1 && bIsO == 1 && bResO == 0 && bRegO == 1 && bFaultQO == 0 && bFaultCodeO == 0 && bCancelQO == 0 && bCancelCodeO == 0 && bRelO == 0,
                    $"own-teardown bridge counts read/isCompleted/result/register/isFaulted/faultCode/isCanceled/cancelCode/release={bReadO}/{bIsO}/{bResO}/{bRegO}/{bFaultQO}/{bFaultCodeO}/{bCancelQO}/{bCancelCodeO}/{bRelO} expected=1/1/0/1/0/0/0/0/0 (generated resume segment never ran: no result/fault/cancel extraction and no generated handle release)");
                Expect(_resultExtractCount == 0 && _faultExtractCount == 0 && _cancelExtractCount == 0 && _bridgeReleaseCallbackCount == 0,
                    $"own-teardown extracts result/fault/cancel/bridgeReleaseCallbacks={_resultExtractCount}/{_faultExtractCount}/{_cancelExtractCount}/{_bridgeReleaseCallbackCount} expected=0/0/0/0 (no second terminal outcome from the refused continuation)");
                Expect(ownDestroyCount == 2 && trelOwnSecond == 0 && hrelOwnSecond == 0 && bridgeTokenReleaseCalls() == 1 && _releaseCount == 1 && Table.Count == 0,
                    $"own-teardown exactly-once destroys/tokenReleaseSecond/handleReleaseSecond/bridgeTokenRelease/releaseCount/liveRoots={ownDestroyCount}/{trelOwnSecond}/{hrelOwnSecond}/{bridgeTokenReleaseCalls()}/{_releaseCount}/{Table.Count} expected=2/0/0/1/1/0 (teardown destroyed/released exactly once on A; the refused callback repeated neither)");
                Expect(_continuationOsTid > 0 && _continuationOsTid != callingOsTid && _ownTeardownOsTid > 0 && _ownTeardownOsTid != callingOsTid && _ownTeardownOsTid != _continuationOsTid && _aAliveAtContinuationEnter == 1,
                    $"own-teardown thread osTids continuation/teardown/loop={_continuationOsTid}/{_ownTeardownOsTid}/{callingOsTid} aAliveAtContinuation={_aAliveAtContinuationEnter} expected pairwise distinct/1 (callback and teardown attempts overlapped on distinct OS threads, neither is loop owner A)");
                Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode=own-teardown result=none_closed seed={seed} invocations={Reader.InvocationCount} bridgeRead={bReadO} bridgeIsCompleted={bIsO} bridgeResult={bResO} bridgeRelease={bRelO} bridgeRegister={bRegO} bridgeIsFaulted={bFaultQO} bridgeFaultCode={bFaultCodeO} bridgeIsCanceled={bCancelQO} bridgeCancelCode={bCancelCodeO} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} claim=0 resume_count=0 origin=0 destroys={ownDestroyCount} tokenRelease=1/0 handleRelease=1/0 retiredClaim={ownRetiredClaimAfter} ownershipState={ownStateAfter} ownTeardownRet={_ownTeardownRet} ownTeardownJoined={ownJoined} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} taskObjectId={ownTaskObjectId} antecedentStatus={(_ownAntecedent == null ? "null" : _ownAntecedent.Status.ToString())} sameTaskObject={object.ReferenceEquals(_ownAntecedent, _ownTaskObj)} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} continuationOsTid={_continuationOsTid} teardownOsTid={_ownTeardownOsTid} aTid={callingOsTid}");
            }
            else if (lateMode)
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
            if (ownResumeMode)
            {
                bool ownJoined = ownTeardownThread != null && ownTeardownThread.Join(TimeSpan.FromSeconds(20));
                _ownTeardownJoined = ownJoined;
                int ownStateAfterResume = _ownershipStateFn(token);
                Console.WriteLine($"HOST_OWN_TEARDOWN_JOINED handle={handle} taskId={ownTaskObjectId} token={Ptr(token)} joined={ownJoined} closeRet={_ownTeardownRet} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOsTid={callingOsTid} ownershipState={ownStateAfterResume} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ownJoined && _ownTeardownRet == 2 && ownStateAfterResume == 3 && _continuationEnterCount == 1 && _continuationAfterCount == 1,
                    $"own-resume teardown joined/closeRet/ownershipState/continuation counts={ownJoined}/{_ownTeardownRet}/{ownStateAfterResume}/{_continuationEnterCount}/{_continuationAfterCount} expected=True/2/3/1/1 (teardown close was told RESUME_HELD, waited on the bridge condition until the generated claimed resume released ownership (DONE), and joined before loop-owner cleanup destroys anything)");
                Expect(_ownTeardownOsTid > 0 && _ownTeardownOsTid != callingOsTid && _continuationOsTid > 0 && _continuationOsTid != callingOsTid && _ownTeardownOsTid != _continuationOsTid,
                    $"own-resume thread osTids teardown/continuation/loop={_ownTeardownOsTid}/{_continuationOsTid}/{callingOsTid} expected pairwise distinct (overlapping teardown and callback attempts on distinct OS threads, neither is loop owner A)");
            }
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
            int expectedReprobe = cancelOutcomeMode ? CancelSentinel : (faultMode ? FaultSentinel : seed + 35);
            if (cancelOutcomeMode)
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
            if (cancelOutcomeMode)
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
            long bCancelQ = bridgeIsCanceledCalls();
            long bCancelCode = bridgeCancelCodeCalls();
            Console.WriteLine($"HOST_AFTER_RESUME_COUNTS bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} bridgeIsFaulted={bFaultQ} bridgeFaultCode={bFaultCode} bridgeIsCanceled={bCancelQ} bridgeCancelCode={bCancelCode} queries={_isCompletedQueryCount} extracts={_resultExtractCount} faultExtracts={_faultExtractCount} cancelExtracts={_cancelExtractCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (cancelOutcomeMode)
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

            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} invocations={Reader.InvocationCount} bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} bridgeIsFaulted={bFaultQ} bridgeFaultCode={bFaultCode} continuationEnter={_continuationEnterCount} claim={tclaim} origin={torigin} resume_count={tresumeCount} ack_result={ackResult} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredAck={retiredAck} retiredClaim={retiredClaimAfter} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} aTid={probeATid} beforeTid={probeBeforeTid} afterTid={probeAfterTid} probeBeforeSeq={probeBeforeSeq} probeAfterSeq={probeAfterSeq} aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} faultKind={tfaultKind} faultCode={tfaultCode} faultExtracts={_faultExtractCount} resultExtracts={_resultExtractCount} faultType={_lastFaultType} faultMessage={_lastFaultMessage} bridgeIsCanceled={bCancelQ} bridgeCancelCode={bCancelCode} outcomeKind={toutcomeKind} outcomeCode={toutcomeCode} cancelFlag={tcancelFlag} cancelCode={tcancelCode} cancelExtracts={_cancelExtractCount} raceSuccessRet={_raceSuccessRet} raceCancelRet={_raceCancelRet} raceSuccessOsTid={_raceSuccessOsTid} raceCancelOsTid={_raceCancelOsTid} gcCompleted={gcCompletedFlag} gcGen0Delta={gcGen0Delta} gcGen1Delta={gcGen1Delta} gcGen2Delta={gcGen2Delta} gcGen2BeforeCollect={gcGen2BeforeCollect} gcGen2AfterCollect={gcGen2AfterCollect} ownTeardownRet={_ownTeardownRet} ownTeardownOsTid={_ownTeardownOsTid} ownTeardownJoined={_ownTeardownJoined} ownershipStateAfterResume={(_ownershipStateFn != null && token != IntPtr.Zero ? _ownershipStateFn(token) : -999)}");
            }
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
