using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using InteropProbe;

// Step 27 managed host + adapter (boundary glue, managed side).
//
// The host loads the LLVM-generated native library, registers adapter
// callbacks with the native bridge, then calls the GENERATED functions
// (caller / obtainTask). The read callback -- the only place calling the
// real Reader.ReadAsync() body -- can run only when generated code calls
// the bridge. Result extraction runs only at the request of generated
// code, after the adapter re-checks that the rooted task is already
// completed, and reads the value of that completed task. Release runs
// either from generated code through the bridge (fastawait mode: the
// generated await lowering releases the handle after extraction, its
// last use) or directly in obtain mode as the host-side probe.
// Ordinary P/Invoke transitions only (no SuppressGCTransition); every
// callback records the managed thread id so a run can show the calling
// thread never changed.
internal static class Program
{
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int CallerFn(int seed);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ObtainTaskFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ReadCallbackFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int HandleIntCallbackFn(long handle);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long BridgeCountFn();

    private sealed class Entry
    {
        public GCHandle Root;
        public Task<int> Task;
        public int TaskId;
    }

    private static readonly Dictionary<long, Entry> Table = new Dictionary<long, Entry>();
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
    private static int _callbackThread = -1;
    private static int _failures;

    // Delegate instances are rooted in static fields for the process
    // lifetime (native function pointers do not root them).
    private static readonly ReadCallbackFn ReadDelegate = OnReadAsyncCallback;
    private static readonly HandleIntCallbackFn IsCompletedDelegate = OnIsCompletedCallback;
    private static readonly HandleIntCallbackFn ResultDelegate = OnResultCallback;
    private static readonly HandleIntCallbackFn ReleaseDelegate = OnReleaseCallback;

    private static int ThreadId
    {
        get { return Thread.CurrentThread.ManagedThreadId; }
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
        Console.WriteLine($"CALLBACK_ENTER invocations_before={Reader.InvocationCount} thread={ThreadId}");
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
            $"liveRoots={Table.Count} thread={ThreadId}");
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
            Console.WriteLine($"TASK_QUERY_MISSING handle={id} queries={_isCompletedQueryCount} thread={ThreadId}");
            Console.Out.Flush();
            return 0;
        }
        _lastQueryCompleted = e.Task.IsCompleted;
        Console.WriteLine(
            $"TASK_QUERY_COMPLETED handle={id} taskId={e.TaskId} " +
            $"completed={e.Task.IsCompleted} status={e.Task.Status} " +
            $"queries={_isCompletedQueryCount} thread={ThreadId}");
        Console.Out.Flush();
        return e.Task.IsCompleted ? 1 : 0;
    }

    private static int OnResultCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e))
        {
            Console.WriteLine($"TASK_RESULT_MISSING handle={id} thread={ThreadId}");
            Console.Out.Flush();
            return int.MinValue;
        }
        bool completedBefore = e.Task.IsCompleted;
        _extractCompletedBefore = completedBefore;
        Console.WriteLine(
            $"TASK_RESULT_ENTER handle={id} taskId={e.TaskId} " +
            $"completed_before_extract={completedBefore} status={e.Task.Status} thread={ThreadId}");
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
            $"path=direct_completed_extraction extraction_count={_resultExtractCount}");
        Console.Out.Flush();
        return value;
    }

    private static int OnReleaseCallback(long id)
    {
        NoteCallbackThread();
        _bridgeReleaseCallbackCount++;
        int ret = ReleaseHandle(id);
        Console.WriteLine($"TASK_RELEASE_CALLBACK handle={id} ret={ret} bridge_release_callbacks={_bridgeReleaseCallbackCount} liveRoots={Table.Count} releaseCount={_releaseCount}");
        Console.Out.Flush();
        return ret;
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
        if (args.Length < 2 || (args[0] != "fastawait" && args[0] != "fastawait-nocall" && args[0] != "obtain" && args[0] != "pending"))
        {
            Console.Error.WriteLine("usage: FastAwaitHost <fastawait|fastawait-nocall|obtain|pending> <absolute-path-to-libfastawait.so> [seed]");
            return 2;
        }
        string mode = args[0];
        string libPath = args[1];
        int seed = 7;
        bool needsSeed = mode.StartsWith("fastawait") || mode == "pending";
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
        Console.WriteLine($"HOST_START mode={mode} lib={libPath} seed={seed} thread={ThreadId}");
        Console.Out.Flush();

        IntPtr lib = NativeLibrary.Load(libPath);
        var caller = Marshal.GetDelegateForFunctionPointer<CallerFn>(
            NativeLibrary.GetExport(lib, "caller"));
        var obtainTask = Marshal.GetDelegateForFunctionPointer<ObtainTaskFn>(
            NativeLibrary.GetExport(lib, "obtainTask"));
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
        var bridgePendingCalls = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_pending_calls"));
        Console.WriteLine("HOST_LIB_LOADED caller_resolved=True obtainTask_resolved=True");
        Console.Out.Flush();

        int callingThread = ThreadId;
        Expect(Reader.InvocationCount == 0, $"before_generated invocations={Reader.InvocationCount} expected=0");
        Console.WriteLine($"HOST_BEFORE_GENERATED invocations={Reader.InvocationCount} liveRoots={Table.Count} thread={callingThread}");
        Console.Out.Flush();

        IntPtr readPtr = Marshal.GetFunctionPointerForDelegate(ReadDelegate);
        IntPtr isCompletedPtr = Marshal.GetFunctionPointerForDelegate(IsCompletedDelegate);
        IntPtr resultPtr = Marshal.GetFunctionPointerForDelegate(ResultDelegate);
        IntPtr releasePtr = Marshal.GetFunctionPointerForDelegate(ReleaseDelegate);
        setCallbacks(readPtr, isCompletedPtr, resultPtr, releasePtr);
        Console.WriteLine($"HOST_CALLBACKS_REGISTERED invocations_after_register={Reader.InvocationCount}");
        Console.Out.Flush();
        Expect(Reader.InvocationCount == 0, $"after_register invocations={Reader.InvocationCount} expected=0 (no pre-created Task)");

        if (mode == "fastawait" || mode == "pending")
        {
            Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed} thread={callingThread}");
            Console.Out.Flush();
            int result = caller(seed);
            Console.WriteLine($"HOST_AFTER_GENERATED_RETURN result={result} thread={ThreadId}");
            Console.Out.Flush();
            long invocations = Reader.InvocationCount;
            long bRead = bridgeReadCalls();
            long bIsCompleted = bridgeIsCompletedCalls();
            long bResult = bridgeResultCalls();
            long bRelease = bridgeReleaseCalls();
            long bPending = bridgePendingCalls();
            Console.WriteLine($"HOST_AFTER_RETURN invocations={invocations} bridgeRead={bRead} bridgeIsCompleted={bIsCompleted} bridgeResult={bResult} bridgeRelease={bRelease} bridgePending={bPending}");
            Console.Out.Flush();
            Console.WriteLine($"HOST_COUNTS liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} bridgeReleaseCallbacks={_bridgeReleaseCallbackCount} queries={_isCompletedQueryCount} lastQueryCompleted={_lastQueryCompleted} extracts={_resultExtractCount} lastExtracted={_lastExtractedValue} extractCompletedBefore={_extractCompletedBefore}");
            Console.Out.Flush();

            Expect(invocations == 1, $"fastawait invocations={invocations} expected=1");
            Expect(bRead == 1, $"fastawait bridgeRead={bRead} expected=1");
            Expect(bIsCompleted == 1, $"fastawait bridgeIsCompleted={bIsCompleted} expected=1 (single completed query, no polling)");
            Expect(bResult == 1, $"fastawait bridgeResult={bResult} expected=1");
            Expect(bRelease == 1, $"fastawait bridgeRelease={bRelease} expected=1 (generated code released after extraction)");
            Expect(bPending == 0, $"fastawait bridgePending={bPending} expected=0");
            Expect(_isCompletedQueryCount == 1 && _lastQueryCompleted,
                $"fastawait completed_query_count={_isCompletedQueryCount} lastCompleted={_lastQueryCompleted} expected=1/True");
            Expect(_resultExtractCount == 1 && _extractCompletedBefore && _lastExtractedValue == 35,
                $"fastawait extracts={_resultExtractCount} completedBefore={_extractCompletedBefore} extracted={_lastExtractedValue} expected=1/True/35");
            Expect(result == seed + 35, $"fastawait result={result} expected=seed+35={seed + 35}");
            Expect(Table.Count == 0 && _allocRoots == 1 && _releaseCount == 1,
                $"fastawait after_generated liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} expected=0/1/1");
            Expect(_callbackThread == callingThread && ThreadId == callingThread,
                $"fastawait thread callbackThread={_callbackThread} callingThread={callingThread} afterThread={ThreadId} expected_equal (no forced switch)");

            int rel2 = 0;
            string stateAfterRelease = "Missing";
            if (_lastHandleIssued != 0)
            {
                rel2 = ReleaseHandle(_lastHandleIssued);
                stateAfterRelease = QueryState(_lastHandleIssued);
            }
            Console.WriteLine($"HOST_RELEASE_PROBE handle={_lastHandleIssued} second_ret={rel2} liveRoots={Table.Count} releaseCount={_releaseCount} state_after_release={stateAfterRelease}");
            Console.Out.Flush();
            Expect(rel2 == 0 && _releaseCount == 1,
                $"fastawait second_release ret={rel2} releaseCount={_releaseCount} expected=0/1 (exactly-once)");
            Expect(stateAfterRelease == "Missing", $"fastawait state_after_release={stateAfterRelease} expected=Missing");
            int rel0 = ReleaseHandle(0);
            Expect(rel0 == 0 && _releaseCount == 1, $"fastawait release_zero ret={rel0} releaseCount={_releaseCount} expected=0/1");

            Console.WriteLine($"RESULT={(_failures == 0 ? "OK" : "FAIL")} mode={mode} result={result} seed={seed} invocations={invocations} bridgeRead={bRead} bridgeIsCompleted={bIsCompleted} bridgeResult={bResult} bridgeRelease={bRelease} allocRoots={_allocRoots} releaseCount={_releaseCount} queries={_isCompletedQueryCount} extracts={_resultExtractCount}");
        }
        else if (mode == "fastawait-nocall")
        {
            Console.WriteLine($"HOST_CALLING_GENERATED caller seed={seed} thread={callingThread}");
            Console.Out.Flush();
            int result = caller(seed);
            Console.WriteLine($"HOST_AFTER_GENERATED_RETURN result={result} thread={ThreadId}");
            Console.Out.Flush();
            long invocations = Reader.InvocationCount;
            long bRead = bridgeReadCalls();
            long bIsCompleted = bridgeIsCompletedCalls();
            long bResult = bridgeResultCalls();
            long bRelease = bridgeReleaseCalls();
            long bPending = bridgePendingCalls();
            Console.WriteLine($"HOST_AFTER_RETURN invocations={invocations} bridgeRead={bRead} bridgeIsCompleted={bIsCompleted} bridgeResult={bResult} bridgeRelease={bRelease} bridgePending={bPending} liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount}");
            Console.Out.Flush();
            Expect(result == seed + 35, $"nocall result={result} expected=seed+35={seed + 35} (generated const body)");
            Expect(invocations == 0, $"nocall invocations={invocations} expected=0");
            Expect(bRead == 0 && bIsCompleted == 0 && bResult == 0 && bRelease == 0 && bPending == 0,
                $"nocall bridges read/isCompleted/result/release/pending={bRead}/{bIsCompleted}/{bResult}/{bRelease}/{bPending} expected=0/0/0/0/0");
            Expect(Table.Count == 0 && _allocRoots == 0 && _releaseCount == 0,
                $"nocall roots liveRoots={Table.Count} allocRoots={_allocRoots} releaseCount={_releaseCount} expected=0/0/0");
            Console.WriteLine($"RESULT={(_failures == 0 ? "OK_NO_CALL" : "FAIL")} mode={mode} result={result} seed={seed} invocations={invocations} bridgeRead={bRead}");
        }
        else // obtain
        {
            Console.WriteLine($"HOST_CALLING_GENERATED obtainTask thread={callingThread}");
            Console.Out.Flush();
            long handle = obtainTask();
            Console.WriteLine($"HOST_AFTER_GENERATED_RETURN handle={handle} thread={ThreadId}");
            Console.Out.Flush();
            long invocations = Reader.InvocationCount;
            long bRead = bridgeReadCalls();
            long bIsCompleted = bridgeIsCompletedCalls();
            long bResult = bridgeResultCalls();
            long bRelease = bridgeReleaseCalls();
            long bPending = bridgePendingCalls();
            Console.WriteLine($"HOST_AFTER_RETURN invocations={invocations} bridgeRead={bRead} bridgeIsCompleted={bIsCompleted} bridgeResult={bResult} bridgeRelease={bRelease} bridgePending={bPending}");
            Console.Out.Flush();

            Expect(handle != 0 && handle == _lastHandleIssued, $"obtain handle={handle} lastIssued={_lastHandleIssued}");
            Expect(invocations == 1, $"obtain invocations={invocations} expected=1");
            Expect(bRead == 1 && bIsCompleted == 0 && bResult == 0 && bRelease == 0 && bPending == 0,
                $"obtain bridges read/isCompleted/result/release/pending={bRead}/{bIsCompleted}/{bResult}/{bRelease}/{bPending} expected=1/0/0/0/0 (Task-only: no query, no extraction, no generated release)");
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
        Console.Out.Flush();
        return _failures == 0 ? 0 : 11;
    }
}
