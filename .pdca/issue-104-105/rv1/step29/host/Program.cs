using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using InteropProbe;

// Step 29 managed host + adapter (boundary glue, managed side).
//
// Migration mode (pending fixture): the supervisor main thread starts
// a dedicated loop-owner thread A and joins it. On A, the generated
// coroutine obtains the real pending Reader task, registers a CLR
// continuation on the opaque token through the bridge, records its
// actual OS TID inside the coroutine immediately before suspending,
// and suspends -- the caller returns the parent frame handle while
// the task is still pending. Thread A then acknowledges the yield,
// executes loop-affine work while pending, and only then completes
// the fixture gate. TaskCompletionSource is created with
// RunContinuationsAsynchronously, so completion can never run the
// continuation inline on A; the CLR continuation is queued to the
// thread pool (thread B, distinct from A by construction) and calls
// the exported native C ABI trampoline kolt_resume_token(token)
// directly. The same generated frame resumes exactly once on B; its
// first resume action records the actual OS TID inside the coroutine
// (probe_after), correlated by the same token and child frame pointer
// as probe_before, together with a /proc check that A is still alive
// at that instant. A is blocked waiting for the outcome while B
// resumes, so A remains alive throughout. Thread A then observes the
// outcome, destroys both frames exactly once, and releases the token
// exactly once through the bridge (loop-affine cleanup on A).
// Fastcompleted mode (completed fixture): same generated module,
// completed fast path -- no registration, no trampoline, no probes.
// Obtain mode: Task-only control. Nocall mode: source-sensitivity
// control against a no-Reader-call variant library.
internal static class Program
{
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
    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb);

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
    private static int _continuationThread = -1;
    private static int _continuationOsTid = -1;
    private static int _callbackThread = -1;
    private static int _failures;
    private static ManualResetEventSlim _doneEvent;
    private static ResumeTokenFn _resumeToken;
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
            _doneEvent?.Set();
        }, CancellationToken.None, TaskContinuationOptions.ExecuteSynchronously, TaskScheduler.Default);
        e.Continuation = continuation;
        lock (Continuations) { Continuations.Add(continuation); }
        Console.WriteLine(
            $"CONTINUATION_REGISTERED handle={id} taskId={taskId} token={Ptr(token)} " +
            $"registrations={_registerCount} antecedentCompleted={e.Task.IsCompleted} thread={ThreadId} osTid={OsTid()}");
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
        if (args.Length < 2 || (args[0] != "migration" && args[0] != "fastcompleted" && args[0] != "obtain" && args[0] != "nocall"))
        {
            Console.Error.WriteLine("usage: MigrationHost <migration|fastcompleted|obtain|nocall> <absolute-path-to-libmigrationawait.so> [seed]");
            return 2;
        }
        string mode = args[0];
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = mode == "migration" || mode == "fastcompleted" || mode == "nocall";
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
        if (mode == "migration" && !_supervisorLaunchedA)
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
        if (mode == "migration")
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
        SetATidFn setATid = null;
        IntPtrIntFn tokenBeforeTid = null;
        IntPtrIntFn tokenAfterTid = null;
        IntPtrIntFn tokenATid = null;
        IntPtrIntFn tokenBeforeSeq = null;
        IntPtrIntFn tokenAfterSeq = null;
        IntPtrIntFn tokenAAliveAtAfter = null;
        if (mode == "migration")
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
        if (mode == "migration" || mode == "fastcompleted")
        {
            callerCoro = Marshal.GetDelegateForFunctionPointer<CallerCoroFn>(
                NativeLibrary.GetExport(lib, "caller"));
            _resumeToken = Marshal.GetDelegateForFunctionPointer<ResumeTokenFn>(
                NativeLibrary.GetExport(lib, "kolt_resume_token"));
            coroIsDone = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(
                NativeLibrary.GetExport(lib, "kolt_coro_is_done"));
            coroDestroy = Marshal.GetDelegateForFunctionPointer<PtrVoidFn>(
                NativeLibrary.GetExport(lib, "kolt_coro_destroy"));
        }
        if (mode == "migration" || mode == "fastcompleted" || mode == "obtain")
        {
            obtainTask = Marshal.GetDelegateForFunctionPointer<ObtainTaskFn>(
                NativeLibrary.GetExport(lib, "obtainTask"));
        }
        if (mode == "nocall")
        {
            callerInt = Marshal.GetDelegateForFunctionPointer<CallerIntFn>(
                NativeLibrary.GetExport(lib, "caller"));
        }
        if (mode == "migration" || mode == "fastcompleted")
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
        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr, registerPtr);
        Console.WriteLine($"HOST_CALLBACKS_REGISTERED invocations_after_register={Reader.InvocationCount}");
        Console.Out.Flush();
        Expect(Reader.InvocationCount == 0, $"after_register invocations={Reader.InvocationCount} expected=0 (no pre-created Task)");

        if (mode == "migration")
        {
            _doneEvent = new ManualResetEventSlim(false);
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
            Console.WriteLine(
                $"HOST_YIELD_OBSERVED handle={handle} taskId={QueryTaskId(handle)} parent={Ptr(parentHdl)} " +
                $"token={Ptr(token)} child={Ptr(childHdl)} tokenParent={Ptr(tokenParentHdl)} parentDone={parentDone} " +
                $"taskState={stateAtYield} tokenResult={tokenResult(token)} tokenDone={tokenDone(token)} " +
                $"claim={tokenClaim(token)} registrations={_registerCount} invocations={Reader.InvocationCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(parentHdl != IntPtr.Zero && token != IntPtr.Zero && childHdl != IntPtr.Zero,
                $"pending yield handles parent/token/child={Ptr(parentHdl)}/{Ptr(token)}/{Ptr(childHdl)} expected all nonzero");
            Expect(parentDone == 0 && coroIsDone(childHdl) == 0,
                $"pending yield parentDone={parentDone} childDone={coroIsDone(childHdl)} expected=0/0 (genuinely suspended)");
            Expect(tokenParentHdl == parentHdl, $"pending tokenParent={Ptr(tokenParentHdl)} equals parent={Ptr(parentHdl)}");
            Expect(stateAtYield == "Pending", $"pending taskState_at_yield={stateAtYield} expected=Pending");
            Expect(tokenDone(token) == 0 && tokenClaim(token) == 0 && tokenResult(token) == 0,
                $"pending before completion tokenDone={tokenDone(token)} claim={tokenClaim(token)} result={tokenResult(token)} expected=0/0/0 (outcome held)");
            Expect(_registerCount == 1 && bridgeRegisterCalls() == 1,
                $"pending registrations={_registerCount} bridgeRegister={bridgeRegisterCalls()} expected=1/1");
            Expect(_continuationEnterCount == 0, $"pending continuationEnter_before_completion={_continuationEnterCount} expected=0");
            probeBeforeTid = tokenBeforeTid(token);
            probeBeforeSeq = tokenBeforeSeq(token);
            probeATid = tokenATid(token);
            Console.WriteLine(
                $"CORO_PROBE_BEFORE_OBSERVED handle={handle} token={Ptr(token)} child={Ptr(childHdl)} " +
                $"beforeTid={probeBeforeTid} beforeSeq={probeBeforeSeq} aTidField={probeATid} " +
                $"expectedA={callingOsTid} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(probeBeforeSeq == 1 && probeBeforeTid == callingOsTid && probeATid == callingOsTid,
                $"migration probe_before seq={probeBeforeSeq} tid={probeBeforeTid} aTidField={probeATid} expected=1/{callingOsTid}/{callingOsTid} (TID recorded inside the generated coroutine on thread A immediately before suspension, same token/child frame)");
            Expect(tokenChild(token) == childHdl,
                $"migration probe_before frame tokenChild={Ptr(tokenChild(token))} equals child={Ptr(childHdl)}");

            bool yieldConfirmed = true;
            Console.WriteLine($"HOST_YIELD_ACK handle={handle} token={Ptr(token)} yieldConfirmed={yieldConfirmed} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();

            // Corrective loop dispatch (fix 1 at n=2, defect key
            // step28-pending-loop-dispatch-absent): queued work unrelated
            // to resume delivery is pumped on this loop-owner thread while
            // the same Task is still pending, after the confirmed yield
            // and before the gate opens. The resume itself is still
            // delivered only by the CLR continuation calling the native
            // trampoline after the gate completes below.
            var workQueue = new Queue<(int Id, string Label)>();
            workQueue.Enqueue((1, "lib-bytes"));
            workQueue.Enqueue((2, "lib-text"));
            workQueue.Enqueue((3, "payload-checksum"));
            int dispatched = 0;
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
                    string payload = "kolt-step28-unrelated-work";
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

            Console.WriteLine($"HOST_COMPLETING_GATE handle={handle} token={Ptr(token)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
#if PENDING_FIXTURE
            int cret = Reader.CompletePending(35);
#else
            int cret = -1;
#endif
            Console.WriteLine($"HOST_GATE_COMPLETED completeRet={cret} taskState={QueryState(handle)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            bool signaled = _doneEvent.Wait(TimeSpan.FromSeconds(15));
            Console.WriteLine($"HOST_OUTCOME_WAIT signaled={signaled} continuationEnter={_continuationEnterCount} continuationAfter={_continuationAfterCount} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(cret == 1, $"pending gate completeRet={cret} expected=1");
            Expect(signaled, "pending outcome wait signaled=True expected=True (continuation ran trampoline)");

            int tres = tokenResult(token);
            int tdone = tokenDone(token);
            int tclaim = tokenClaim(token);
            int tchilddone = tokenChildDone(token);
            int pdone2 = coroIsDone(parentHdl);
            int cdone2 = coroIsDone(childHdl);
            Console.WriteLine(
                $"HOST_RESUME_OBSERVED handle={handle} token={Ptr(token)} tokenResult={tres} tokenDone={tdone} " +
                $"claim={tclaim} childDoneField={tchilddone} parentDone={pdone2} childDone={cdone2} " +
                $"continuationResult={_lastContinuationResult} continuationThread={_continuationThread} continuationOsTid={_continuationOsTid} " +
                $"loopThread={callingThread} loopOsTid={callingOsTid}");
            Console.Out.Flush();
            Expect(tres == seed + 35, $"pending tokenResult={tres} expected=seed+35={seed + 35}");
            Expect(tdone == 1 && pdone2 == 1 && cdone2 == 1 && tchilddone == 1,
                $"pending done flags tokenDone={tdone} parentDone={pdone2} childDone={cdone2} childDoneField={tchilddone} expected=1/1/1/1");
            Expect(tclaim == 1, $"pending trampoline claim={tclaim} expected=1 (exactly one resume)");
            Expect(_continuationEnterCount == 1 && _continuationAfterCount == 1 && _lastContinuationResult == seed + 35,
                $"pending continuation enter/after/result={_continuationEnterCount}/{_continuationAfterCount}/{_lastContinuationResult} expected=1/1/{seed + 35}");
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
            Expect(probeAfterSeq == 1 && probeBeforeSeq == 1 && probeAfterTid != probeBeforeTid && probeAfterTid != callingOsTid,
                $"migration probe_after seq={probeAfterSeq} beforeSeq={probeBeforeSeq} afterTid={probeAfterTid} beforeTid={probeBeforeTid} aTid={callingOsTid} expected=1/1/distinct/distinct (TID recorded inside the SAME generated coroutine frame immediately after entering its continuation, on a different OS thread B)");
            Expect(probeAfterTid == _continuationOsTid,
                $"migration probe_after tid={probeAfterTid} equals continuation osTid={_continuationOsTid} (resume segment ran on the continuation thread B)");
            Expect(probeAAliveAtAfter == 1 && _aAliveAtContinuationEnter == 1,
                $"migration A alive at resume probe aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter} expected=1/1 (thread A still alive while B resumed the same frame)");
            Expect(tokenChild(token) == childHdl && probeATid == callingOsTid,
                $"migration same-frame tokenChild={Ptr(tokenChild(token))} equals pre-suspension child={Ptr(childHdl)} and probe aTid={probeATid} equals A={callingOsTid}");
            int reprobe = _resumeToken(token);
            int claimAfterReprobe = tokenClaim(token);
            Console.WriteLine($"HOST_TRAMPOLINE_REPROBE token={Ptr(token)} second_result={reprobe} claim_after={claimAfterReprobe} parentDone={coroIsDone(parentHdl)} childDone={coroIsDone(childHdl)} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(reprobe == seed + 35 && claimAfterReprobe == 1 && coroIsDone(parentHdl) == 1 && coroIsDone(childHdl) == 1,
                $"pending trampoline reprobe result={reprobe} claim={claimAfterReprobe} expected={seed + 35}/1 (claim guard refuses second resume, no re-entry)");
            long bRead = bridgeReadCalls();
            long bIs = bridgeIsCompletedCalls();
            long bRes = bridgeResultCalls();
            long bRel = bridgeReleaseCalls();
            long bReg = bridgeRegisterCalls();
            Console.WriteLine($"HOST_AFTER_RESUME_COUNTS bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} queries={_isCompletedQueryCount} extracts={_resultExtractCount} liveRoots={Table.Count} thread={ThreadId} osTid={OsTid()}");
            Console.Out.Flush();
            Expect(bRead == 1 && bIs == 1 && bRes == 1 && bRel == 1 && bReg == 1,
                $"pending bridges read/isCompleted/result/release/register={bRead}/{bIs}/{bRes}/{bRel}/{bReg} expected=1/1/1/1/1 (single query, no polling)");
            Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == 35,
                $"pending extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/35");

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

            int rel2 = ReleaseHandle(handle);
            string stateAfterRelease = QueryState(handle);
            Console.WriteLine($"HOST_RELEASE_PROBE handle={handle} second_ret={rel2} liveRoots={Table.Count} releaseCount={_releaseCount} state_after_release={stateAfterRelease} bridgeTokenCreate={bridgeTokenCreateCalls()}");
            Console.Out.Flush();
            Expect(rel2 == 0 && _releaseCount == 1 && stateAfterRelease == "Missing",
                $"pending handle second_release ret={rel2} releaseCount={_releaseCount} state={stateAfterRelease} expected=0/1/Missing (generated release was the one release)");
            Expect(Reader.InvocationCount == 1 && bRead == 1, $"pending invocations={Reader.InvocationCount} bridgeRead={bRead} expected=1/1");

            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} invocations={Reader.InvocationCount} bridgeRead={bRead} bridgeIsCompleted={bIs} bridgeResult={bRes} bridgeRelease={bRel} bridgeRegister={bReg} continuationEnter={_continuationEnterCount} claim={tclaim} destroys={destroyCount} tokenRelease={trel1}/{trel2} loopDispatched={dispatched} allocRoots={_allocRoots} releaseCount={_releaseCount} aTid={probeATid} beforeTid={probeBeforeTid} afterTid={probeAfterTid} probeBeforeSeq={probeBeforeSeq} probeAfterSeq={probeAfterSeq} aAliveAtAfter={probeAAliveAtAfter} aAliveAtContinuationEnter={_aAliveAtContinuationEnter}");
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
                $"claim={tokenClaim(token)} bridgeRegister={bridgeRegisterCalls()} continuationEnter={_continuationEnterCount} tokenResult={tres}");
            Console.Out.Flush();
            Expect(tres == seed + 35, $"fastcompleted tokenResult={tres} expected=seed+35={seed + 35}");
            Expect(coroIsDone(parentHdl) == 1 && tokenDone(token) == 1 && tokenClaim(token) == 0,
                $"fastcompleted parentDone={coroIsDone(parentHdl)} tokenDone={tokenDone(token)} claim={tokenClaim(token)} expected=1/1/0 (no trampoline)");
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
            int rel2 = ReleaseHandle(handle);
            Expect(rel2 == 0 && _releaseCount == 1, $"fastcompleted second handle release ret={rel2} releaseCount={_releaseCount} expected=0/1");
            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={tres} seed={seed} invocations={Reader.InvocationCount} bridgeRead={bridgeReadCalls()} bridgeRegister={bridgeRegisterCalls()} claim={claimBefore} destroys={destroyCount} tokenRelease={trel1}/{trel2}");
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
        Console.Out.Flush();
        return _failures == 0 ? 0 : 11;
    }
}
