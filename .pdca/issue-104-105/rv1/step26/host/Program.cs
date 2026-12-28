using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using InteropProbe;

// Step 26 managed host + adapter (boundary glue, managed side).
//
// The host loads the LLVM-generated native library, registers the adapter
// callback with the native bridge, and then calls the GENERATED native
// function obtainTask(). The adapter callback (which calls the real
// Reader.ReadAsync() body and roots the returned Task behind an opaque
// handle id) can only run when the generated function calls into the
// bridge; registration happens before, creates no Task, and the host
// asserts InvocationCount==0 both before and after registration.
// Ordinary P/Invoke transitions are used (no SuppressGCTransition).
internal static class Program
{
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ObtainTaskFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long CallbackFn();

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void SetCallbackFn(IntPtr cb);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long BridgeCallsFn();

    private sealed class Entry
    {
        public GCHandle Root;
        public Task<int> Task;
        public int TaskId;
    }

    private static readonly Dictionary<long, Entry> Table = new Dictionary<long, Entry>();
    private static long _nextId;
    private static long _releaseCount;
    private static long _allocRoots;
    private static int _failures;

    // The delegate instance is rooted in a static field for the whole
    // process lifetime (the native function pointer does not root it).
    private static readonly CallbackFn CallbackDelegate = OnReadAsyncCallback;

    private static void Expect(bool condition, string label)
    {
        Console.WriteLine((condition ? "CHECK_PASS " : "CHECK_FAIL ") + label);
        Console.Out.Flush();
        if (!condition)
        {
            _failures++;
        }
    }

    private static long OnReadAsyncCallback()
    {
        Console.WriteLine($"CALLBACK_ENTER invocations_before={Reader.InvocationCount}");
        Console.Out.Flush();
        Task<int> task = Reader.ReadAsync();
        int taskId = Reader.LastInvocationId;
        long id = ++_nextId;
        GCHandle root = GCHandle.Alloc(task, GCHandleType.Normal);
        Table[id] = new Entry { Root = root, Task = task, TaskId = taskId };
        _allocRoots++;
        Console.WriteLine(
            $"CALLBACK_AFTER_READER invocations={Reader.InvocationCount} handle={id} " +
            $"taskId={taskId} pending={!task.IsCompleted} sameAsLast={object.ReferenceEquals(task, Reader.LastTask)}");
        Console.Out.Flush();
        return id;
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

    private static long Release(long id)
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
        if (args.Length != 2 || (args[0] != "call" && args[0] != "nocall"))
        {
            Console.Error.WriteLine("usage: TaskOnlyHost <call|nocall> <absolute-path-to-libtask.so>");
            return 2;
        }
        string mode = args[0];
        string libPath = args[1];
        Console.WriteLine($"HOST_START mode={mode} lib={libPath}");
        Console.Out.Flush();

        IntPtr lib = NativeLibrary.Load(libPath);
        var obtainTask = Marshal.GetDelegateForFunctionPointer<ObtainTaskFn>(
            NativeLibrary.GetExport(lib, "obtainTask"));
        var setCallback = Marshal.GetDelegateForFunctionPointer<SetCallbackFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_set_callback"));
        var bridgeCalls = Marshal.GetDelegateForFunctionPointer<BridgeCallsFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_bridge_calls"));
        Console.WriteLine("HOST_LIB_LOADED obtainTask_resolved=True");
        Console.Out.Flush();

        Expect(Reader.InvocationCount == 0, $"before_generated invocations={Reader.InvocationCount} expected=0");
        Console.WriteLine($"HOST_BEFORE_GENERATED invocations={Reader.InvocationCount} liveRoots={Table.Count}");
        Console.Out.Flush();

        IntPtr cbPtr = Marshal.GetFunctionPointerForDelegate(CallbackDelegate);
        setCallback(cbPtr);
        Console.WriteLine($"HOST_CALLBACK_REGISTERED invocations_after_register={Reader.InvocationCount}");
        Console.Out.Flush();
        Expect(Reader.InvocationCount == 0, $"after_register invocations={Reader.InvocationCount} expected=0 (no pre-created Task)");

        Console.WriteLine("HOST_CALLING_GENERATED obtainTask");
        Console.Out.Flush();
        long handle = obtainTask();
        Console.WriteLine($"HOST_AFTER_GENERATED_RETURN handle={handle}");
        Console.Out.Flush();

        long invocations = Reader.InvocationCount;
        long bridges = bridgeCalls();
        Console.WriteLine($"HOST_AFTER_RETURN invocations={invocations} bridgeCalls={bridges}");
        Console.Out.Flush();

        if (mode == "call")
        {
            Expect(handle != 0, $"call handle_nonzero handle={handle}");
            Expect(invocations == 1, $"call invocations={invocations} expected=1");
            Expect(bridges == 1, $"call bridgeCalls={bridges} expected=1");
            string state = QueryState(handle);
            Console.WriteLine($"HOST_STATE_AFTER_RETURN state={state} taskId={QueryTaskId(handle)} lastTaskId={Reader.LastInvocationId} lastTaskPending={Reader.LastTaskIsPending}");
            Console.Out.Flush();
            Expect(state == "Pending", $"call state_after_return={state} expected=Pending");
            Expect(QueryTaskId(handle) == Reader.LastInvocationId,
                $"call handle_taskId={QueryTaskId(handle)} equals_last_invocation={Reader.LastInvocationId}");
            Expect(Reader.LastTaskIsPending, "call fixture_last_task_pending=True");

            GC.Collect(2, GCCollectionMode.Forced, true, true);
            GC.WaitForPendingFinalizers();
            string stateAfterGc = QueryState(handle);
            Console.WriteLine($"HOST_AFTER_GC state={stateAfterGc} liveRoots={Table.Count} allocRoots={_allocRoots}");
            Console.Out.Flush();
            Expect(stateAfterGc == "Pending", $"call state_after_gc={stateAfterGc} expected=Pending (handle roots the Task)");

            int completedNow = Reader.CompletePending(35);
            Console.WriteLine($"HOST_COMPLETING_GATE completePending_ret={completedNow}");
            Console.Out.Flush();
            // Managed observer only, after return-before-completion is already
            // established above: queries the same rooted Task's completion.
            // This is not a native await and is not credited as one.
            string stateAfterComplete = QueryState(handle);
            int? observedResult = null;
            if (stateAfterComplete == "Completed" && Table.TryGetValue(handle, out Entry done))
            {
                observedResult = done.Task.Result;
            }
            Console.WriteLine($"HOST_STATE_AFTER_COMPLETION state={stateAfterComplete} result={(observedResult.HasValue ? observedResult.Value.ToString() : "null")} observer=managed_only_not_native_await");
            Console.Out.Flush();
            Expect(completedNow == 1, $"call completePending_ret={completedNow} expected=1");
            Expect(stateAfterComplete == "Completed", $"call state_after_completion={stateAfterComplete} expected=Completed");
            Expect(observedResult == 35, $"call observed_result={observedResult} expected=35");

            long rel1 = Release(handle);
            Console.WriteLine($"HOST_RELEASE_FIRST ret={rel1} liveRoots={Table.Count} releaseCount={_releaseCount}");
            Console.Out.Flush();
            Expect(rel1 == 1, $"call release_first ret={rel1} expected=1");
            Expect(Table.Count == 0 && _releaseCount == 1,
                $"call after_release liveRoots={Table.Count} releaseCount={_releaseCount} expected=0/1");

            long rel2 = Release(handle);
            Console.WriteLine($"HOST_RELEASE_SECOND ret={rel2} liveRoots={Table.Count} releaseCount={_releaseCount}");
            Console.Out.Flush();
            Expect(rel2 == 0, $"call release_second ret={rel2} expected=0 (exactly-once)");
            Expect(_releaseCount == 1, $"call releaseCount_after_second={_releaseCount} expected=1");

            string stateAfterRelease = QueryState(handle);
            Console.WriteLine($"HOST_STATE_AFTER_RELEASE state={stateAfterRelease}");
            Console.Out.Flush();
            Expect(stateAfterRelease == "Missing", $"call state_after_release={stateAfterRelease} expected=Missing");

            long rel0 = Release(0);
            Expect(rel0 == 0 && _releaseCount == 1, $"call release_zero ret={rel0} releaseCount={_releaseCount} expected=0/1");

            Console.WriteLine($"RESULT={( _failures == 0 ? "OK" : "FAIL")} mode=call handle={handle} invocations={invocations} bridgeCalls={bridges} allocRoots={_allocRoots} releaseCount={_releaseCount}");
        }
        else
        {
            Expect(handle == 0, $"nocall handle_zero handle={handle}");
            Expect(invocations == 0, $"nocall invocations={invocations} expected=0");
            Expect(bridges == 0, $"nocall bridgeCalls={bridges} expected=0");
            string state0 = QueryState(0);
            long rel0 = Release(0);
            Console.WriteLine($"HOST_NOCALL state_handle0={state0} release_zero_ret={rel0} liveRoots={Table.Count} releaseCount={_releaseCount}");
            Console.Out.Flush();
            Expect(state0 == "Missing", $"nocall state_handle0={state0} expected=Missing");
            Expect(rel0 == 0 && _releaseCount == 0 && Table.Count == 0,
                $"nocall after_release_zero ret={rel0} releaseCount={_releaseCount} liveRoots={Table.Count} expected=0/0/0");
            Console.WriteLine($"RESULT={(_failures == 0 ? "OK_NO_CALL" : "FAIL")} mode=nocall handle={handle} invocations={invocations} bridgeCalls={bridges} allocRoots={_allocRoots} releaseCount={_releaseCount}");
        }
        GC.KeepAlive(CallbackDelegate);
        Console.Out.Flush();
        return _failures == 0 ? 0 : 11;
    }
}
