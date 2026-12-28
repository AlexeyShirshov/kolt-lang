using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using InteropProbe;

// Step 30 managed host + adapter (boundary glue, managed side).
// Step 56: same orderings, gate value is an explicit argv parameter
// (pending modes take <seed> <gate>; expected result is seed+gate),
// so the former sentinel values can be exercised in before/inline.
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
//   after : host acknowledges the yield first (kolt_token_ack_yield
//           records the ack and defers, no outcome yet), executes
//           loop-affine work while pending, then completes the gate;
//           the CLR continuation on a threadpool worker publishes the
//           outcome and claims the resume.
//   before: host completes the gate before acknowledging; the CLR
//           continuation publishes the outcome and attempts the claim,
//           which defers (stage 4) because the yield is not yet
//           acknowledged; the host observes the deferred attempt, then
//           acknowledges, and the ack path claims and resumes the same
//           suspended frame exactly once.
//   inline: the fixture TCS has no RunContinuationsAsynchronously; the
//           host completes the gate from inside the still-unreturned
//           registration callback (same thread A), so the
//           ExecuteSynchronously continuation runs inline during the
//           ContinueWith registration call, publishes the outcome and
//           defers (stage 4) before the generated code even reaches
//           coro.suspend; after the genuine suspension returns, the
//           host acknowledges and the ack path claims/resumes once.
//
// In every mode the resume segment extracts the result of the same
// rooted handle, adds the frame-reloaded seed, and the claiming entry
// returns exactly one result. A live reprobe is refused by the claim
// guard (stage 9); after the token is released, both entries are
// refused by the bridge retired registry (stage 10, INT_MIN sentinel)
// without dereferencing the retired token. Fastcompleted mode is the
// completed fast-path control (no registration, no claim); obtain is
// the Task-only control; nocall is the source-sensitivity control.
internal static class Program
{
    private const int OutcomeSuccess = 0;
    private const int OutcomeDeferred = 1;
    private const int OutcomeRetired = 2;

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr CallerCoroFn(int seed);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int CallerIntFn(int seed);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ObtainTaskFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void ResumeTokenFn(IntPtr token, out int payload, out int outcome);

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
    private static bool _extractCompletedBefore;
    private static long _bridgeReleaseCallbackCount;
    private static long _registerCount;
    private static long _continuationEnterCount;
    private static long _continuationAfterCount;
    private static int _lastContinuationResult;
    private static int _lastContinuationOutcome;
    private static long _faultQueryCount;
    private static long _cancelQueryCount;
    private static int _continuationThread = -1;
    private static int _continuationOsTid = -1;
    private static int _callbackThread = -1;
    private static int _failures;
    private static ManualResetEventSlim _doneEvent;
    private static ManualResetEventSlim _deferredEvent;
    private static ResumeTokenFn _resumeToken;
    private static ResumeTokenFn _ackYield;
    private static string _mode = "";
    private static int _gateValue = 35; // pending modes: explicit argv gate; fastcompleted/nocall default 35
    private static bool _supervisorLaunchedA;
    private static Thread _loopThreadA;
    private static int _aOsTidFromA = -1;
    private static int _aAliveAtContinuationEnter = -1;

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

    // Step 55 bridge registers 9 callbacks; the Step 30 ordering harness
    // only exercises the success branch, so fault/cancel queries answer 0.
    private static int OnIsFaultedCallback(long id)
    {
        _faultQueryCount++;
        Console.WriteLine($"TASK_IS_FAULTED_QUERY handle={id} ret=0 queries={_faultQueryCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static int OnFaultCodeCallback(long id)
    {
        Console.WriteLine($"TASK_FAULT_CODE_QUERY handle={id} ret=0 thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static int OnIsCanceledCallback(long id)
    {
        _cancelQueryCount++;
        Console.WriteLine($"TASK_IS_CANCELED_QUERY handle={id} ret=0 queries={_cancelQueryCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static int OnCancelCodeCallback(long id)
    {
        Console.WriteLine($"TASK_CANCEL_CODE_QUERY handle={id} ret=0 thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }

    private static bool IsPendingMode(string m)
    {
        return m == "after" || m == "before" || m == "inline";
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
        int value = e.Task.Result;
        _resultExtractCount++;
        _lastExtractedValue = value;
        Console.WriteLine(
            $"TASK_RESULT_EXTRACT handle={id} taskId={e.TaskId} " +
            $"completed_before_extract=True result={value} " +
            $"path=direct_completed_extraction extraction_count={_resultExtractCount} thread={ThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return value;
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
        if (_mode == "inline")
        {
            // Controlled inline ordering: the generated code already
            // observed this task pending and selected the pending
            // branch (TASK_QUERY_COMPLETED completed=False). Completing
            // the gate here -- inside the still-unreturned registration
            // call, on this same thread A -- makes the
            // ExecuteSynchronously continuation below run inline during
            // the ContinueWith registration itself.
            Console.WriteLine(
                $"REGISTER_INLINE_GATE_BEFORE handle={id} taskId={taskId} token={Ptr(token)} gateValue={_gateValue} " +
                $"taskCompletedBeforeGate={e.Task.IsCompleted} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
#if COMPLETED_FIXTURE
            int igret = -1;
#else
            int igret = Reader.CompletePending(_gateValue);
#endif
            Console.WriteLine(
                $"REGISTER_INLINE_GATE_DONE handle={id} taskId={taskId} token={Ptr(token)} gateValue={_gateValue} " +
                $"gateRet={igret} taskCompletedAfterGate={e.Task.IsCompleted} thread={ThreadId} osTid={OsTid()}");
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
            _resumeToken(token, out int r, out int rOutcome);
            _lastContinuationResult = r;
            _lastContinuationOutcome = rOutcome;
            Interlocked.Increment(ref _continuationAfterCount);
            Console.WriteLine(
                $"CLR_CONTINUATION_AFTER_TRAMPOLINE handle={id} taskId={taskId} token={Ptr(token)} " +
                $"trampoline_result={r} trampoline_outcome={rOutcome} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            if (rOutcome == OutcomeDeferred)
            {
                Console.WriteLine(
                    $"CLR_CONTINUATION_DEFERRED handle={id} taskId={taskId} token={Ptr(token)} " +
                    $"trampoline_result={r} trampoline_outcome={rOutcome} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                _deferredEvent?.Set();
            }
            else if (rOutcome == OutcomeRetired)
            {
                Console.WriteLine($"CLR_CONTINUATION_RETIRED handle={id} token={Ptr(token)} trampoline_result={r} trampoline_outcome={rOutcome}");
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
            Console.Error.WriteLine("usage: HandoffHost <after|before|inline|fastcompleted|obtain|nocall> <absolute-path-to-lib>.so [seed] [gate]");
            return 2;
        }
        string mode = args[0];
        _mode = mode;
        bool pending = IsPendingMode(mode);
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = pending || mode == "fastcompleted" || mode == "nocall";
        bool needsGate = pending;
        if (needsGate && args.Length != 4)
        {
            Console.Error.WriteLine("usage: pending mode requires seed and gate arguments");
            return 2;
        }
        if (needsSeed && !needsGate && args.Length != 3)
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
        if (needsGate && !int.TryParse(args[3], out _gateValue))
        {
            Console.Error.WriteLine("usage: gate must be an integer");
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
        Console.WriteLine($"HOST_START mode={mode} lib={libPath} seed={seed} gateValue={_gateValue} thread={ThreadId} osTid={OsTid()}");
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
        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr, Marshal.GetFunctionPointerForDelegate(IsFaultedDelegate), Marshal.GetFunctionPointerForDelegate(FaultCodeDelegate), Marshal.GetFunctionPointerForDelegate(IsCanceledDelegate), Marshal.GetFunctionPointerForDelegate(CancelCodeDelegate));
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
            if (mode == "inline")
            {
                Expect(stateAtYield == "Completed" && outcomeAtYield == 1 && ackedAtYield == 0,
                    $"inline taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Completed/1/0 (outcome published inline during registration, ack not yet possible)");
            }
            else
            {
                Expect(stateAtYield == "Pending" && outcomeAtYield == 0 && ackedAtYield == 0,
                    $"pending taskState/outcome/acked_at_yield={stateAtYield}/{outcomeAtYield}/{ackedAtYield} expected=Pending/0/0 (outcome held)");
            }
            Expect(tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResult(token) == 0,
                $"pending before completion tokenDone={tokenDone(token)} claim={tokenClaim(token)} result={tokenResult(token)} expected=0/0/0 (no resume yet)");
            Expect(_registerCount == 1 && bridgeRegisterCalls() == 1,
                $"pending registrations={_registerCount} bridgeRegister={bridgeRegisterCalls()} expected=1/1");
            if (mode == "after")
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
            int ackPayload = -999;
            int ackOutcome = -999;
            int expectedOrigin = -1;
            int dispatched = 0;
            if (mode == "after")
            {
                expectedOrigin = 1;
                Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                _ackYield(token, out ackPayload, out ackOutcome);
                ackResult = ackOutcome;
                Console.WriteLine(
                    $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ackOutcome == OutcomeDeferred && ackPayload == 0 && tokenAcked(token) == 1 && tokenOutcome(token) == 0 && tokenClaim(token) == 0,
                    $"after ack_return ackResult={ackResult} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} expected={OutcomeDeferred}/payload0/1/0/0 (ack recorded, claim deferred until outcome)");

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
                        string payload = "kolt-step30-unrelated-work";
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
                        $"handle={handle} taskState={st} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Console.WriteLine(
                        $"LOOP_PROGRESS iter={itemId} handle={handle} taskState={st} tokenDone={tokenDone(token)} " +
                        $"claim={tokenClaim(token)} continuationEnter={_continuationEnterCount} dispatched={dispatched} thread={ThreadId} osTid={OsTid()}");
                    Console.Out.Flush();
                    Expect(st == "Pending" && tokenDone(token) == 0 && tokenClaim(token) == 0 && _continuationEnterCount == 0,
                        $"loop dispatch iter={itemId} taskState={st} tokenDone={tokenDone(token)} claim={tokenClaim(token)} expected=Pending/0/0 (unrelated work executed on loop owner while still pending, outcome held)");
                }
                Expect(dispatched == 3, $"loop dispatch count={dispatched} expected=3 (all queued unrelated work processed before gate)");

                Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} gateValue={_gateValue} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                int cret = -1;
#else
                int cret = Reader.CompletePending(_gateValue);
#endif
                Console.WriteLine($"HOST_GATE_COMPLETED completeRet={cret} taskState={QueryState(handle)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
                Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1, $"pending gate completeRet={cret} expected=1");
                Expect(signaled, "pending outcome wait signaled=True expected=True (continuation claimed and ran trampoline)");
            }
            else if (mode == "before")
            {
                expectedOrigin = 2;
                Console.WriteLine($"HOST_COMPLETING_GATE_BEFORE_ACK handle={handle} token={Ptr(token)} gateValue={_gateValue} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
#if COMPLETED_FIXTURE
                int cret = -1;
#else
                int cret = Reader.CompletePending(_gateValue);
#endif
                Console.WriteLine(
                    $"HOST_GATE_COMPLETED_BEFORE_ACK gateValue={_gateValue} completeRet={cret} taskState={QueryState(handle)} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"continuationEnter={_continuationEnterCount} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                bool deferredSignaled = _deferredEvent.Wait(TimeSpan.FromSeconds(15));
                Console.WriteLine(
                    $"HOST_DEFERRED_OBSERVED handle={handle} token={Ptr(token)} signaled={deferredSignaled} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} " +
                    $"continuationResult={_lastContinuationResult} continuationOutcome={_lastContinuationOutcome} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && deferredSignaled,
                    $"before gate/deferred cret={cret} deferredSignaled={deferredSignaled} expected=1/True (continuation attempted claim before ack)");
                Expect(tokenOutcome(token) == 1 && tokenAcked(token) == 0 && tokenClaim(token) == 0 && tokenDone(token) == 0,
                    $"before deferred state outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} tokenDone={tokenDone(token)} expected=1/0/0/0 (outcome published, resume held until ack)");
                Expect(_lastContinuationOutcome == OutcomeDeferred && _lastContinuationResult == 0,
                    $"before continuation trampoline result={_lastContinuationResult} expected={OutcomeDeferred} (deferred, no resume)");
                Console.WriteLine(
                    $"LOOP_PROGRESS_BEFORE_ACK handle={handle} taskState={QueryState(handle)} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"tokenDone={tokenDone(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(tokenClaim(token) == 0 && tokenDone(token) == 0,
                    $"before loop progress claim={tokenClaim(token)} tokenDone={tokenDone(token)} expected=0/0 (loop progress does not deliver resume)");
                Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                _ackYield(token, out ackPayload, out ackOutcome);
                ackResult = ackOutcome;
                Console.WriteLine(
                    $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"origin={tokenOrigin(token)} resume_count={tokenResumeCount(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ackOutcome == OutcomeSuccess && ackPayload == seed + _gateValue,
                    $"before ack_return ackResult={ackResult} expected={seed + _gateValue} outcome={OutcomeSuccess} (ack path claimed and resumed the suspended frame on the two-channel ABI)");
            }
            else // inline
            {
                expectedOrigin = 2;
                bool deferredAlready = _deferredEvent.Wait(TimeSpan.Zero);
                Console.WriteLine(
                    $"HOST_DEFERRED_OBSERVED handle={handle} token={Ptr(token)} inlineAlready={deferredAlready} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} " +
                    $"continuationResult={_lastContinuationResult} continuationOutcome={_lastContinuationOutcome} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(deferredAlready && tokenOutcome(token) == 1 && tokenAcked(token) == 0 && tokenClaim(token) == 0 && tokenDone(token) == 0,
                    $"inline deferred outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} expected=1/0/0 (inline publication during registration deferred before suspension completed)");
                Expect(_lastContinuationOutcome == OutcomeDeferred && _lastContinuationResult == 0,
                    $"inline continuation trampoline result={_lastContinuationResult} expected={OutcomeDeferred} (deferred, no re-entry into still-running coroutine)");
                Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                _ackYield(token, out ackPayload, out ackOutcome);
                ackResult = ackOutcome;
                Console.WriteLine(
                    $"HOST_ACK_RETURN handle={handle} token={Ptr(token)} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} " +
                    $"outcome={tokenOutcome(token)} acked={tokenAcked(token)} claim={tokenClaim(token)} " +
                    $"origin={tokenOrigin(token)} resume_count={tokenResumeCount(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(ackOutcome == OutcomeSuccess && ackPayload == seed + _gateValue,
                    $"inline ack_return ackResult={ackResult} expected={seed + _gateValue} outcome={OutcomeSuccess} (ack path claimed and resumed the suspended frame on the two-channel ABI)");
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
                $"continuationResult={_lastContinuationResult} continuationOutcome={_lastContinuationOutcome} continuationThread={_continuationThread} continuationOsTid={_continuationOsTid} " +
                $"loopThread={callingThread} loopOsTid={callingOsTid}");
            Console.Out.Flush();
            Expect(tres == seed + _gateValue, $"pending tokenResult={tres} expected=seed+gate={seed + _gateValue}");
            Expect(tdone == 1 && pdone2 == 1 && cdone2 == 1 && tchilddone == 1,
                $"pending done flags tokenDone={tdone} parentDone={pdone2} childDone={cdone2} childDoneField={tchilddone} expected=1/1/1/1");
            Expect(tclaim == 1 && tresumeCount == 1,
                $"pending trampoline claim={tclaim} resume_count={tresumeCount} expected=1/1 (exactly one resume)");
            Expect(torigin == expectedOrigin && tokenOutcome(token) == 1 && tokenAcked(token) == 1,
                $"pending claim origin={torigin} expected={expectedOrigin} outcome={tokenOutcome(token)} acked={tokenAcked(token)} expected=1/1 (single synchronized claim point arbitrated both flags)");
            if (mode == "after")
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + _gateValue && _lastContinuationOutcome == OutcomeSuccess && ackOutcome == OutcomeDeferred && ackPayload == 0,
                    $"after continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} ackResult={ackResult} expected=1/1/{seed + _gateValue}/{OutcomeSuccess} cont, ack {OutcomeDeferred}/payload0");
            }
            else
            {
                Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationOutcome == OutcomeDeferred && _lastContinuationResult == 0 && ackOutcome == OutcomeSuccess && ackPayload == seed + _gateValue,
                    $"{mode} continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} ackResult={ackResult} expected=1/1/deferred-dummy0/{seed + _gateValue} outcome0 ack (completion deferred, ack claimed)");
            }
            if (mode == "inline")
            {
                Expect(_continuationOsTid == callingOsTid,
                    $"inline continuation osTid={_continuationOsTid} expected same thread A={callingOsTid} (completion inside still-unreturned registration on A, not fast path / not another thread)");
            }
            else if (mode == "before")
            {
                Expect(_continuationOsTid != callingOsTid && _continuationOsTid > 0,
                    $"before continuation osTid={_continuationOsTid} expected a pool thread distinct from A={callingOsTid} (real CLR continuation after registration, before ack)");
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
            if (mode == "after")
            {
                Expect(probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid && probeAfterTid == _continuationOsTid,
                    $"after probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} continuationOsTid={_continuationOsTid} expected distinct continuation thread (completion-path claim)");
            }
            else
            {
                Expect(probeAfterTid == probeBeforeTid && probeAfterTid == callingOsTid,
                    $"{mode} probe_after tid={probeAfterTid} beforeTid={probeBeforeTid} expected=TID of loop thread A (ack-path claim resumes on ack caller)");
            }
            Expect(probeAAliveAtAfter == 1 && _aAliveAtContinuationEnter == 1,
                $"probe A alive aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} expected=1/1");
            Expect(tokenChild(token) == childHdl && probeATid == callingOsTid,
                $"same-frame tokenChild={Ptr(tokenChild(token))} equals pre-suspension child={Ptr(childHdl)} and probe aTid={probeATid} equals A={callingOsTid}");
            _resumeToken(token, out int reprobe, out int reprobeOutcome);
            int claimAfterReprobe = tokenClaim(token);
            int resumeCountAfterReprobe = tokenResumeCount(token);
            Console.WriteLine($"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} second_outcome={reprobeOutcome} claim_after={claimAfterReprobe} resume_count_after={resumeCountAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(reprobe == seed + _gateValue && reprobeOutcome == OutcomeSuccess && claimAfterReprobe == 1 && resumeCountAfterReprobe == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1,
                $"pending trampoline reprobe result={reprobe} claim={claimAfterReprobe} resume_count={resumeCountAfterReprobe} expected={seed + _gateValue}/1/1 (claim guard refuses second resume, no re-entry)");
            long bRead = bridgeReadCalls();
            long bIs = bridgeIsCompletedCalls();
            long bRes = bridgeResultCalls();
            long bRel = bridgeReleaseCalls();
            long bReg = bridgeRegisterCalls();
            Console.WriteLine($"HOST_AFTER_RESUME_COUNTS bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} queries={_isCompletedQueryCount} extracts={_resultExtractCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(bRead == 1 && bIs == 1 && bRes == 1 && bRel == 1 && bReg == 1,
                $"pending bridges read/isCompleted/result/release/register={bRead}/{bIs}/{bRes}/{bRel}/{bReg} expected=1/1/1/1/1 (single query, no polling)");
            Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == _gateValue,
                $"pending extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/{_gateValue}");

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
            _resumeToken(token, out int retiredResume, out int retiredResumeOutcome);
            _ackYield(token, out int retiredAckPayload, out int retiredAckOutcome);
            int retiredClaimAfter = tokenRetiredClaim(token);
            Console.WriteLine(
                $"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} resume_outcome={retiredResumeOutcome} ack_result={retiredAckOutcome} ack_payload={retiredAckPayload} " +
                $"retired_claim_before={retiredClaimBefore} retired_claim_after={retiredClaimAfter} " +
                $"bridgeTokenRelease={bridgeTokenReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(retiredResumeOutcome == OutcomeRetired && retiredResume == 0 && retiredAckOutcome == OutcomeRetired && retiredAckPayload == 0 && retiredClaimBefore == 1 && retiredClaimAfter == 1,
                $"retired probe resume/ack/claimBefore/claimAfter={retiredResume}/{retiredAckOutcome}/{retiredClaimBefore}/{retiredClaimAfter} expected={OutcomeRetired}/{OutcomeRetired}/1/1 (retired token refused without dereference, claim state unchanged)");

            int rel2 = ReleaseHandle(handle);
            string stateAfterRelease = QueryState(handle);
            Console.WriteLine($"HOST_RELEASE_PROBE handle={handle} second_ret={rel2} liveRoots={Table.Count} releaseCount={_releaseCount} state_after_release={stateAfterRelease} bridgeTokenCreate={bridgeTokenCreateCalls()}");
            Console.Out.Flush();
            Expect(rel2 == 0 && _releaseCount == 1 && stateAfterRelease == "Missing",
                $"pending handle second_release ret={rel2} releaseCount={_releaseCount} state={stateAfterRelease} expected=0/1/Missing (generated release was the one release)");
            Expect(Reader.InvocationCount == 1 && bRead == 1, $"pending invocations={Reader.InvocationCount} bridgeRead={bRead} expected=1/1");

            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} gateValue={_gateValue} invocations={Reader.InvocationCount} bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} continuationEnter={_continuationEnterCount} claim={tclaim} origin={torigin} resume_count={tresumeCount} ack_result={ackResult} ack_outcome={ackOutcome} ack_payload={ackPayload} cont_outcome={_lastContinuationOutcome} cont_payload={_lastContinuationResult} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredResumeOutcome={retiredResumeOutcome} retiredAck={retiredAckOutcome} retiredAckPayload={retiredAckPayload} retiredClaim={retiredClaimAfter} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} aTid={probeATid} beforeTid={probeBeforeTid} afterTid={probeAfterTid} probeBeforeSeq={probeBeforeSeq} probeAfterSeq={probeAfterSeq} aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter}");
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
            _resumeToken(token, out int retiredResume, out int retiredResumeOutcome);
            _ackYield(token, out int retiredAckPayload, out int retiredAckOutcome);
            int retiredClaimAfter = tokenRetiredClaim(token);
            Console.WriteLine(
                $"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} resume_outcome={retiredResumeOutcome} ack_result={retiredAckOutcome} ack_payload={retiredAckPayload} " +
                $"retired_claim_before={retiredClaimBefore} retired_claim_after={retiredClaimAfter} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(retiredResumeOutcome == OutcomeRetired && retiredResume == 0 && retiredAckOutcome == OutcomeRetired && retiredAckPayload == 0 && retiredClaimBefore == 0 && retiredClaimAfter == 0,
                $"fastcompleted retired probe resume/ack/claimBefore/claimAfter={retiredResume}/{retiredAckOutcome}/{retiredClaimBefore}/{retiredClaimAfter} expected={OutcomeRetired}/{OutcomeRetired}/0/0");
            int rel2 = ReleaseHandle(handle);
            Expect(rel2 == 0 && _releaseCount == 1, $"fastcompleted second handle release ret={rel2} releaseCount={_releaseCount} expected=0/1");
            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} invocations={Reader.InvocationCount} bridgeRead={bridgeReadCalls()} bridgeRegister={bridgeRegisterCalls()} claim={claimBefore} destroys={destroyCount} tokenRelease={trel1}/{trel2} retiredResume={retiredResume} retiredResumeOutcome={retiredResumeOutcome} retiredAck={retiredAckOutcome} retiredAckPayload={retiredAckPayload} retiredClaim={retiredClaimAfter}");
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
