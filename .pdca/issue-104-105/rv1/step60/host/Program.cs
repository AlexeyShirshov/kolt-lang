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
//   gc-own-resume (step 59): the own-resume ordering of step 36 plus ONE
//           forced blocking compacting generation-2 collection by loop
//           owner A INSIDE the genuine overlap interval: the actual CLR
//           continuation has acquired bridge ownership (RESUME_HELD) and
//           is held inside the resumed frame (OWN_RESUME_INSIDE, gated
//           on _gcOverlapRelease instead of the teardown-waiting event)
//           while the teardown attempt has been told RESUME_HELD and is
//           waiting on the bridge condition (neither attempt returned).
//           A then allocates unreachable garbage and runs
//           GC.Collect(2, Forced, blocking:true, compacting:true) +
//           WaitForPendingFinalizers; CollectionCount(2) must actually
//           rise while ownership stays HELD, the callback remains inside
//           (continuationAfter=0), teardown has not returned, and the
//           same Task/rooted handle/token/frame stay valid (claim=1,
//           frames not done, roots live). Only then A releases the
//           callback: exactly one direct resume of the same frame
//           returns seed+35, generated release HELD->DONE wakes
//           teardown, teardown joins deferred, and loop-owner cleanup
//           destroys/releases exactly once. Only the callback-wins
//           ordering is claimed; no teardown-wins-under-GC, ABA,
//           simultaneous resume/destroy, or migration claim.
//   gc-own-teardown (step 60): the own-teardown ordering of step 36 plus
//           ONE forced blocking compacting generation-2 collection by
//           loop owner A INSIDE the genuine overlap interval, after the
//           teardown attempt has closed the resume right in the bridge
//           gate (OPEN->TEARDOWN_CLOSED, ret=1) while the actual CLR
//           continuation attempt is already entered and held BEFORE the
//           trampoline (neither attempt returned): A snapshots both
//           attempts (ownershipState=2, continuationEnter=1,
//           continuationAfter=0, teardownReturned=0, roots live, claim=0),
//           allocates unreachable garbage and runs
//           GC.Collect(2, Forced, blocking:true, compacting:true) +
//           WaitForPendingFinalizers; CollectionCount(2) must actually
//           rise here. Only afterwards does A destroy/release exactly
//           once (per-resource last uses are the GC retention snapshots;
//           after token release only pointer-value bridge queries remain
//           and the TEARDOWN_CLOSED control record persists by pointer
//           value separately from the freed token/frames) and only then
//           release the continuation, whose trampoline entry is refused
//           by the ownership gate (stage 12, INT_MIN) before any access
//           to the closed state: no resume, no extraction, no second
//           outcome, no repeat destroy, one documented closure outcome
//           (result=none_closed). Only the teardown-wins ordering under
//           forced GC is claimed; no callback-wins-under-GC extension,
//           ABA, general registry thread safety, arbitrary GC orderings,
//           simultaneous resume/destroy, or migration claim.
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
    // Step 59: loop-owner A releases the held callback only after the
    // forced GC completed inside the callback/teardown overlap; the
    // teardown-returned flag and overlap GC observation are read by
    // the callback thread and by A after the resume.
    private static ManualResetEventSlim _gcOverlapRelease;
    private static int _ownTeardownReturned;
    private static int _overlapGcCompleted;
    private static int _overlapGcGen2Delta = -1;
    // Step 59 corrective fix 1: in gc-own-resume mode the generated
    // release callback only records its request here; the rooted handle
    // is actually freed exactly once by loop-owner A after the
    // trampoline returned and the teardown attempt joined.
    private static bool _gcOverlapHandleDeferred;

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
            || m == "own-resume" || m == "own-teardown" || m == "gc-own-resume" || m == "gc-own-teardown";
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
        if (_mode == "own-resume" || _mode == "gc-own-resume")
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
            bool ownTdWaiting = _mode == "gc-own-resume"
                ? (_gcOverlapRelease != null && _gcOverlapRelease.Wait(TimeSpan.FromSeconds(20)))
                : (_ownTeardownWaiting != null
                && _ownTeardownWaiting.Wait(TimeSpan.FromSeconds(20)));
            Console.WriteLine(
                $"OWN_RESUME_INSIDE_RELEASED handle={id} taskId={e.TaskId} token={Ptr(e.Token)} " +
                $"teardownWaitingSignaled={ownTdWaiting} gcOverlapCompleted={_overlapGcCompleted} gcGen2Delta={_overlapGcGen2Delta} isCanceled={canceled} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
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
        if (_mode == "gc-own-resume")
        {
            // Corrective fix 1 for defect
            // 105-GC-OVERLAP-3/root-release-before-both-attempts-end:
            // the generated resume segment requests the handle release
            // before OWNERSHIP_RESUME_RELEASED, before the trampoline
            // returns, and before the teardown wait ends. Freeing the
            // rooted handle here (n=1) ended the root's lifetime before
            // both attempts ended. Record the request and keep the root
            // alive; A performs the single actual release after join.
            _gcOverlapHandleDeferred = true;
            Console.WriteLine($"TASK_RELEASE_CALLBACK_DEFERRED handle={id} ret=1 deferred=true bridge_release_callbacks={_bridgeReleaseCallbackCount} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            return 1;
        }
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
            if (_mode == "own-teardown" || _mode == "gc-own-teardown")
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
                if (_mode == "gc-own-teardown")
                {
                    // Step 60: the actual callback delivery observes, on
                    // the callback thread and before the trampoline, that
                    // the forced GC already completed inside the overlap
                    // (after the teardown close, before destroys and
                    // before this release) — distinguishing the safe
                    // refusal from an absent callback or a timeout.
                    Console.WriteLine(
                        $"OWN_CALLBACK_GC_OBSERVED handle={id} taskId={taskId} token={Ptr(token)} " +
                        $"teardownCompleteSignaled={ownTdComplete} gcCompleted={_overlapGcCompleted} gcGen2Delta={_overlapGcGen2Delta} beforeTrampoline=True thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                }
            }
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
                _lateEvent?.Set();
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
            Console.Error.WriteLine("usage: Host <cancel|fault|after|race-success|race-cancel|late|gc|own-resume|own-teardown|gc-own-resume|gc-own-teardown|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed]");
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
            _ownershipCloseFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_close_for_teardown"));
            _ownershipWaitFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_wait_resume_done"));
            _ownershipStateFn = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_clr_token_ownership_state"));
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
            if (mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume" || mode == "gc-own-teardown")
            {
                _ownTeardownEntered = new ManualResetEventSlim(false);
                _ownCallbackEntered = new ManualResetEventSlim(false);
                _ownCallbackInside = new ManualResetEventSlim(false);
                _ownTeardownWaiting = new ManualResetEventSlim(false);
                _ownTeardownWon = new ManualResetEventSlim(false);
                _ownTeardownComplete = new ManualResetEventSlim(false);
                _gcOverlapRelease = new ManualResetEventSlim(false);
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
            if (mode == "cancel" || mode == "fault" || mode == "after" || mode == "race-success" || mode == "race-cancel" || mode == "late" || mode == "gc" || mode == "own-resume" || mode == "own-teardown" || mode == "gc-own-resume" || mode == "gc-own-teardown")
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
            bool gcOverlapMode = mode == "gc-own-resume";
            bool gcTeardownMode = mode == "gc-own-teardown";
            bool ownResumeMode = mode == "own-resume" || gcOverlapMode;
            bool ownTeardownMode = mode == "own-teardown" || gcTeardownMode;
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
                        _ownTeardownReturned = 1;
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
                        _ownTeardownReturned = 1;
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
                if (gcOverlapMode)
                {
                    // Step 59 forced-GC overlap interval: the actual CLR
                    // continuation is inside the resumed frame holding
                    // bridge ownership RESUME_HELD (gated on
                    // _gcOverlapRelease) and the teardown attempt has
                    // been told RESUME_HELD and is waiting on the bridge
                    // condition. Loop owner A now runs ONE forced
                    // blocking compacting gen2 collection; its
                    // CollectionCount(2) must actually rise here while
                    // neither attempt has returned and the same
                    // Task/token/frame/root stay valid. Only afterwards
                    // is the callback released to the single resume.
                    bool overlapCallbackInside = _ownCallbackInside != null && _ownCallbackInside.Wait(TimeSpan.FromSeconds(20));
                    bool overlapTeardownWaiting = _ownTeardownWaiting != null && _ownTeardownWaiting.Wait(TimeSpan.FromSeconds(20));
                    bool overlapRootAllocated = false;
                    if (handle != 0 && Table.TryGetValue(handle, out Entry overlapEntry))
                    {
                        overlapRootAllocated = overlapEntry.Root.IsAllocated;
                    }
                    Console.WriteLine($"HOST_GCOVERLAP_OBSERVED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} callbackInsideSignaled={overlapCallbackInside} teardownWaitingSignaled={overlapTeardownWaiting} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} ownershipState={_ownershipStateFn(token)} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} liveRoots={Table.Count} rootAllocated={overlapRootAllocated} releaseCount={_releaseCount} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} tokenDone={tokenDone(token)} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOwnerOsTid={callingOsTid} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(overlapCallbackInside && overlapTeardownWaiting && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _ownershipStateFn(token) == 1 && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && overlapRootAllocated && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 1 && tokenResumeCount(token) == 1 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                        $"gc-overlap observed callbackInside/teardownWaiting/teardownReturned/teardownAlive/ownershipState/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={overlapCallbackInside}/{overlapTeardownWaiting}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_ownershipStateFn(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{overlapRootAllocated}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=True/True/0/True/1/1/0/RanToCompletion/True/1/True/0/0/0/True/0/1/1/0/0 (both attempts are inside ONE operation protocol with genuinely overlapping intervals on distinct OS threads: the callback holds RESUME_HELD inside the frame, teardown close was told HELD and waits, neither attempt returned, and the same Task/token/root/frame are still valid — this distinguishes the interval from GC before the callback (continuationEnter=0), GC after cleanup (roots released), or two sequential attempts)");
                    long overlapGarbageBytes = AllocateGcGarbage();
                    int overlapGc0BeforeCollect = GC.CollectionCount(0);
                    int overlapGc1BeforeCollect = GC.CollectionCount(1);
                    int overlapGc2BeforeCollect = GC.CollectionCount(2);
                    long overlapGcMemBeforeCollect = GC.GetTotalMemory(false);
                    Console.WriteLine($"HOST_GCOVERLAP_GARBAGE_ALLOCATED handle={handle} token={Ptr(token)} garbageBytes={overlapGarbageBytes} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen0BeforeCollect={overlapGc0BeforeCollect} gen1BeforeCollect={overlapGc1BeforeCollect} gen2BeforeCollect={overlapGc2BeforeCollect} totalMemoryBeforeCollect={overlapGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Console.WriteLine($"HOST_GCOVERLAP_FORCING handle={handle} token={Ptr(token)} generation=2 mode=Forced blocking=True compacting=True ownershipState={_ownershipStateFn(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen2BeforeCollect={overlapGc2BeforeCollect} totalMemoryBeforeCollect={overlapGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    GC.Collect(2, GCCollectionMode.Forced, true, true);
                    GC.WaitForPendingFinalizers();
                    int overlapGc0After = GC.CollectionCount(0);
                    int overlapGc1After = GC.CollectionCount(1);
                    int overlapGc2After = GC.CollectionCount(2);
                    long overlapGcMemAfter = GC.GetTotalMemory(false);
                    gcCompletedFlag = 1;
                    gcGen0Delta = overlapGc0After - overlapGc0BeforeCollect;
                    gcGen1Delta = overlapGc1After - overlapGc1BeforeCollect;
                    gcGen2Delta = overlapGc2After - overlapGc2BeforeCollect;
                    gcGen2BeforeCollect = overlapGc2BeforeCollect;
                    gcGen2AfterCollect = overlapGc2After;
                    _overlapGcCompleted = 1;
                    _overlapGcGen2Delta = gcGen2Delta;
                    bool overlapRootAllocatedAfter = false;
                    if (handle != 0 && Table.TryGetValue(handle, out Entry overlapEntryAfter))
                    {
                        overlapRootAllocatedAfter = overlapEntryAfter.Root.IsAllocated;
                    }
                    Console.WriteLine($"HOST_GCOVERLAP_COLLECT_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} ownershipState={_ownershipStateFn(token)} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} taskStatusAfterGc={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} liveRoots={Table.Count} releaseCount={_releaseCount} rootAllocated={overlapRootAllocatedAfter} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} tokenDone={tokenDone(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} gen0BeforeCollect={overlapGc0BeforeCollect} gen1BeforeCollect={overlapGc1BeforeCollect} gen2BeforeCollect={overlapGc2BeforeCollect} gen0After={overlapGc0After} gen1After={overlapGc1After} gen2After={overlapGc2After} gen0Delta={gcGen0Delta} gen1Delta={gcGen1Delta} gen2Delta={gcGen2Delta} totalMemoryBeforeCollect={overlapGcMemBeforeCollect} totalMemoryAfter={overlapGcMemAfter} gcCompleted={gcCompletedFlag} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(gcGen2Delta >= 1,
                        $"gc-overlap completed collection gen2Delta={gcGen2Delta} (beforeCollect={overlapGc2BeforeCollect} after={overlapGc2After}) expected>=1 (a generation-2 collection actually occurred and finished INSIDE the callback/teardown overlap interval; GC.CollectionCount reports collections of that generation since process start and the blocking Forced Collect returns when finished — a source call alone, a collection before the callback began, or one after cleanup would not move this count between the two overlap snapshots)");
                    Expect(_ownershipStateFn(token) == 1 && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && overlapRootAllocatedAfter && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 1 && tokenResumeCount(token) == 1 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                        $"gc-overlap after-collect retention ownershipState/teardownReturned/teardownAlive/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={_ownershipStateFn(token)}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{overlapRootAllocatedAfter}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=1/0/True/1/0/RanToCompletion/True/1/True/0/0/0/True/0/1/1/0/0 (the completed collection happened while the callback still held the frame and teardown still waited; the same Task/token/rooted handle/suspended-in-resume frame remain valid and no cleanup/result has run yet — destruction was not yet permissible)");
                    Console.WriteLine($"HOST_GCOVERLAP_CONFIRMED handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    _gcOverlapRelease?.Set();
                }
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
                    if (gcTeardownMode)
                    {
                        // Step 60 forced-GC teardown-wins interval: the
                        // teardown attempt has WON the bridge ownership
                        // gate (OPEN->TEARDOWN_CLOSED ret=1, state=2) and
                        // waits for teardown-complete; the actual CLR
                        // continuation attempt is already entered and held
                        // BEFORE the trampoline (continuationAfter=0).
                        // Neither attempt has returned. Loop owner A now
                        // runs ONE forced blocking compacting gen2
                        // collection; its CollectionCount(2) must actually
                        // rise here while the same Task/token/frame/root
                        // stay valid (claim=0, never granted) and before
                        // any destroy/release below. The retention
                        // snapshots in this block are the last
                        // dereferences of token/frames/rooted handle by
                        // every participant: after the token release
                        // below, only pointer-value bridge queries
                        // (ownershipState/retiredClaim) are used, and the
                        // TEARDOWN_CLOSED control record persists by
                        // pointer value separately from the freed
                        // token/frame allocations.
                        bool tdGcRootAllocated = false;
                        if (handle != 0 && Table.TryGetValue(handle, out Entry tdGcEntry))
                        {
                            tdGcRootAllocated = tdGcEntry.Root.IsAllocated;
                        }
                        Console.WriteLine($"HOST_GCTEARDOWN_OBSERVED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} teardownWonSignaled={ownWon} closeRet={_ownTeardownRet} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} ownershipState={_ownershipStateFn(token)} taskStatus={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} liveRoots={Table.Count} rootAllocated={tdGcRootAllocated} releaseCount={_releaseCount} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} tokenDone={tokenDone(token)} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOwnerOsTid={callingOsTid} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(ownWon && _ownTeardownRet == 1 && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _ownershipStateFn(token) == 2 && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && tdGcRootAllocated && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                            $"gc-teardown observed won/closeRet/teardownReturned/teardownAlive/ownershipState/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={ownWon}/{_ownTeardownRet}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_ownershipStateFn(token)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{tdGcRootAllocated}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=True/1/0/True/2/1/0/RanToCompletion/True/1/True/0/0/0/True/0/0/0/0/0 (both attempts are inside ONE operation protocol with genuinely overlapping intervals on distinct OS threads: teardown already closed ownership OPEN->CLOSED and has not returned, the actual callback attempt is entered and held before the trampoline and has not been delivered, and the same Task/token/root/frame are still valid — this distinguishes the interval from GC before the callback entered (continuationEnter=0, no close win yet), GC after teardown completed (teardownReturned=1/joined, destroys done) or teardown completed then callback, and two sequential attempts)");
                        long tdGcGarbageBytes = AllocateGcGarbage();
                        int tdGc0BeforeCollect = GC.CollectionCount(0);
                        int tdGc1BeforeCollect = GC.CollectionCount(1);
                        int tdGc2BeforeCollect = GC.CollectionCount(2);
                        long tdGcMemBeforeCollect = GC.GetTotalMemory(false);
                        Console.WriteLine($"HOST_GCTEARDOWN_GARBAGE_ALLOCATED handle={handle} token={Ptr(token)} garbageBytes={tdGcGarbageBytes} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen0BeforeCollect={tdGc0BeforeCollect} gen1BeforeCollect={tdGc1BeforeCollect} gen2BeforeCollect={tdGc2BeforeCollect} totalMemoryBeforeCollect={tdGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Console.WriteLine($"HOST_GCTEARDOWN_FORCING handle={handle} token={Ptr(token)} generation=2 mode=Forced blocking=True compacting=True ownershipState={_ownershipStateFn(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} gen2BeforeCollect={tdGc2BeforeCollect} totalMemoryBeforeCollect={tdGcMemBeforeCollect} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        GC.Collect(2, GCCollectionMode.Forced, true, true);
                        GC.WaitForPendingFinalizers();
                        int tdGc0After = GC.CollectionCount(0);
                        int tdGc1After = GC.CollectionCount(1);
                        int tdGc2After = GC.CollectionCount(2);
                        long tdGcMemAfter = GC.GetTotalMemory(false);
                        gcCompletedFlag = 1;
                        gcGen0Delta = tdGc0After - tdGc0BeforeCollect;
                        gcGen1Delta = tdGc1After - tdGc1BeforeCollect;
                        gcGen2Delta = tdGc2After - tdGc2BeforeCollect;
                        gcGen2BeforeCollect = tdGc2BeforeCollect;
                        gcGen2AfterCollect = tdGc2After;
                        _overlapGcCompleted = 1;
                        _overlapGcGen2Delta = gcGen2Delta;
                        bool tdGcRootAllocatedAfter = false;
                        if (handle != 0 && Table.TryGetValue(handle, out Entry tdGcEntryAfter))
                        {
                            tdGcRootAllocatedAfter = tdGcEntryAfter.Root.IsAllocated;
                        }
                        Console.WriteLine($"HOST_GCTEARDOWN_COLLECT_RETURNED handle={handle} taskId={QueryTaskId(handle)} token={Ptr(token)} child={Ptr(childHdl)} parent={Ptr(parentHdl)} taskObjectId={ownTaskObjectId} ownershipState={_ownershipStateFn(token)} teardownReturned={_ownTeardownReturned} teardownAlive={(ownTeardownThread != null && ownTeardownThread.IsAlive)} taskStatusAfterGc={QueryStatus(handle)} sameTaskObject={object.ReferenceEquals(_ownTaskObj, Reader.LastTask)} liveRoots={Table.Count} releaseCount={_releaseCount} rootAllocated={tdGcRootAllocatedAfter} childDone={coroIsDone(childHdl)} parentDone={coroIsDone(parentHdl)} tokenChildSame={tokenChild(token) == childHdl} tokenDone={tokenDone(token)} claim={tokenClaim(token)} resumeCount={tokenResumeCount(token)} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} bridgeRelease={bridgeReleaseCalls()} bridgeResult={bridgeResultCalls()} gen0BeforeCollect={tdGc0BeforeCollect} gen1BeforeCollect={tdGc1BeforeCollect} gen2BeforeCollect={tdGc2BeforeCollect} gen0After={tdGc0After} gen1After={tdGc1After} gen2After={tdGc2After} gen0Delta={gcGen0Delta} gen1Delta={gcGen1Delta} gen2Delta={gcGen2Delta} totalMemoryBeforeCollect={tdGcMemBeforeCollect} totalMemoryAfter={tdGcMemAfter} gcCompleted={gcCompletedFlag} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                        Expect(gcGen2Delta >= 1,
                            $"gc-teardown completed collection gen2Delta={gcGen2Delta} (beforeCollect={tdGc2BeforeCollect} after={tdGc2After}) expected>=1 (a generation-2 collection actually occurred and finished INSIDE the callback/teardown overlap interval, after the teardown close win and before the callback delivery; GC.CollectionCount reports collections of that generation since process start and the blocking Forced Collect returns when finished — a source call alone, a collection before the callback entered/closed, or one after teardown completed/destroys would not move this count between the two overlap snapshots with ownershipState=2 and neither attempt returned)");
                        Expect(_ownershipStateFn(token) == 2 && _ownTeardownReturned == 0 && ownTeardownThread != null && ownTeardownThread.IsAlive && _continuationEnterCount == 1 && _continuationAfterCount == 0 && QueryStatus(handle) == "RanToCompletion" && object.ReferenceEquals(_ownTaskObj, Reader.LastTask) && Table.Count == 1 && tdGcRootAllocatedAfter && _releaseCount == 0 && coroIsDone(childHdl) == 0 && coroIsDone(parentHdl) == 0 && tokenChild(token) == childHdl && tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResumeCount(token) == 0 && bridgeReleaseCalls() == 0 && bridgeResultCalls() == 0,
                            $"gc-teardown after-collect retention ownershipState/teardownReturned/teardownAlive/continuationEnter/continuationAfter/taskStatus/sameObject/liveRoots/rootAllocated/releaseCount/childDone/parentDone/tokenChildSame/tokenDone/claim/resumeCount/bridgeRelease/bridgeResult={_ownershipStateFn(token)}/{_ownTeardownReturned}/{(ownTeardownThread != null && ownTeardownThread.IsAlive)}/{_continuationEnterCount}/{_continuationAfterCount}/{QueryStatus(handle)}/{object.ReferenceEquals(_ownTaskObj, Reader.LastTask)}/{Table.Count}/{tdGcRootAllocatedAfter}/{_releaseCount}/{coroIsDone(childHdl)}/{coroIsDone(parentHdl)}/{tokenChild(token) == childHdl}/{tokenDone(token)}/{tokenClaim(token)}/{tokenResumeCount(token)}/{bridgeReleaseCalls()}/{bridgeResultCalls()} expected=2/0/True/1/0/RanToCompletion/True/1/True/0/0/0/True/0/0/0/0/0 (the completed collection happened while teardown held ownership CLOSED and had not returned and the callback still waited before the trampoline; the same Task/token/rooted handle/frame remain valid, claim was never granted, and no destroy/result has run yet)");
                        Console.WriteLine($"HOST_GCTEARDOWN_CONFIRMED handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gen2Delta={gcGen2Delta} ownershipState={_ownershipStateFn(token)} continuationAfter={_continuationAfterCount} teardownReturned={_ownTeardownReturned} thread={ThreadId} osTid={OsTid()}");
                        Console.Out.Flush();
                    }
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
                if (gcTeardownMode)
                {
                    Expect(gcCompletedFlag == 1 && gcGen2Delta >= 1 && _ownTeardownReturned == 1 && _continuationAfterCount == 1,
                        $"gc-teardown joined after GC-inside-overlap teardown-wins refusal gcCompleted/gcGen2Delta/teardownReturned/continuationAfter={gcCompletedFlag}/{gcGen2Delta}/{_ownTeardownReturned}/{_continuationAfterCount} expected=1/>=1/1/1 (the forced collection completed inside the overlap after teardown closed the resume right and before destroys; both attempts then ended and were observed before exit — teardown returned and joined, the callback trampoline refused — with no resume, no repeated destroy and no second outcome)");
                    Console.WriteLine($"HOST_GCTEARDOWN_OUTCOME handle={handle} token={Ptr(token)} gcCompleted={gcCompletedFlag} gcGen2Delta={gcGen2Delta} gcGen2BeforeCollect={gcGen2BeforeCollect} gcGen2AfterCollect={gcGen2AfterCollect} teardownJoined={ownJoined} closeRet={_ownTeardownRet} ownershipState={ownStateAfter} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} destroys={ownDestroyCount} releaseCount={_releaseCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                }
                Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result=none_closed seed={seed} invocations={Reader.InvocationCount} bridgeRead={bReadO} bridgeIsCompleted={bIsO} bridgeResult={bResO} bridgeRelease={bRelO} bridgeRegister={bRegO} bridgeIsFaulted={bFaultQO} bridgeFaultCode={bFaultCodeO} bridgeIsCanceled={bCancelQO} bridgeCancelCode={bCancelCodeO} bridgeTokenCreate={bridgeTokenCreateCalls()} bridgeTokenRelease={bridgeTokenReleaseCalls()} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} trampolineResult={_lastContinuationResult} claim=0 resume_count=0 origin=0 destroys={ownDestroyCount} tokenRelease=1/0 handleRelease=1/0 retiredClaim={ownRetiredClaimAfter} ownershipState={ownStateAfter} ownTeardownRet={_ownTeardownRet} ownTeardownJoined={ownJoined} gcCompleted={gcCompletedFlag} gcGen2Delta={gcGen2Delta} gcGen2BeforeCollect={gcGen2BeforeCollect} gcGen2AfterCollect={gcGen2AfterCollect} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} taskObjectId={ownTaskObjectId} antecedentStatus={(_ownAntecedent == null ? "null" : _ownAntecedent.Status.ToString())} sameTaskObject={object.ReferenceEquals(_ownAntecedent, _ownTaskObj)} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} continuationOsTid={_continuationOsTid} teardownOsTid={_ownTeardownOsTid} aTid={callingOsTid}");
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
                Console.WriteLine($"HOST_OWN_TEARDOWN_JOINED handle={handle} taskId={ownTaskObjectId} token={Ptr(token)} joined={ownJoined} closeRet={_ownTeardownRet} teardownOsTid={_ownTeardownOsTid} continuationOsTid={_continuationOsTid} loopOsTid={callingOsTid} mode={mode} gcCompleted={gcCompletedFlag} gcGen2Delta={gcGen2Delta} ownershipState={ownStateAfterResume} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ownJoined && _ownTeardownRet == 2 && ownStateAfterResume == 3 && _continuationEnterCount == 1 && _continuationAfterCount == 1,
                    $"own-resume teardown joined/closeRet/ownershipState/continuation counts={ownJoined}/{_ownTeardownRet}/{ownStateAfterResume}/{_continuationEnterCount}/{_continuationAfterCount} expected=True/2/3/1/1 (teardown close was told RESUME_HELD, waited on the bridge condition until the generated claimed resume released ownership (DONE), and joined before loop-owner cleanup destroys anything)");
                if (gcOverlapMode)
                {
                    Expect(gcCompletedFlag == 1 && gcGen2Delta >= 1 && _ownTeardownReturned == 1,
                        $"gc-overlap teardown joined after GC-inside-overlap callback-wins resume gcCompleted/gcGen2Delta/teardownReturned={gcCompletedFlag}/{gcGen2Delta}/{_ownTeardownReturned} expected=1/>=1/1 (the forced collection completed inside the overlap before the single resume released ownership DONE; teardown returned only after that release and joined before loop-owner cleanup, publishing no second outcome)");
                    // Corrective fix 1: BOTH attempts have now ended
                    // (continuationAfter=1: trampoline returned;
                    // ownJoined: teardown wait returned and thread
                    // joined). Perform the single deferred rooted-handle
                    // release here, before frame/token cleanup below.
                    int hrelDeferred = ReleaseHandle(handle);
                    Console.WriteLine($"HOST_GCOVERLAP_HANDLE_RELEASE handle={handle} taskId={ownTaskObjectId} token={Ptr(token)} first={hrelDeferred} deferredCallbackSeen={(_gcOverlapHandleDeferred ? 1 : 0)} joined={ownJoined} closeRet={_ownTeardownRet} ownershipState={ownStateAfterResume} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} liveRoots={Table.Count} releaseCount={_releaseCount} thread={ThreadId} osTid={OsTid()} loopOwnerOsTid={callingOsTid}");
                    Console.Out.Flush();
                    Expect(hrelDeferred == 1 && ownJoined && _gcOverlapHandleDeferred && _ownTeardownReturned == 1 && _continuationEnterCount == 1 && _continuationAfterCount == 1 && Table.Count == 0 && _releaseCount == 1,
                        $"gc-overlap deferred handle release first/deferredSeen/joined/teardownReturned/continuationEnter/continuationAfter/liveRoots/releaseCount={hrelDeferred}/{(_gcOverlapHandleDeferred ? 1 : 0)}/{ownJoined}/{_ownTeardownReturned}/{_continuationEnterCount}/{_continuationAfterCount}/{Table.Count}/{_releaseCount} expected=1/1/True/1/1/1/0/1 (the rooted Task handle is freed exactly once only after the callback/trampoline returned and the teardown wait/join completed; frame/token cleanup below still runs only after join and last permitted use)");
                }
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
