using System;
using System.Runtime.InteropServices;
using System.Threading;
using FaultGenerated;
using InteropProbe;

// Step 47 loader/owner host (handwritten loader only, like Step 40 host).
//
// This host does NOT implement the managed caller or the callback
// containment (those are generated from the Kolt sample into the
// FaultGenerated assembly) and does NOT implement the fixture body
// (SyncProbe.Adjust lives in the InteropProbe fixture). The host only:
//   - sets the generated CallbackAdapter.Body to SyncProbe.Adjust,
//   - creates the generated AdjustCallback delegate, roots it in a
//     GCHandle acquired BEFORE the single synchronous call, registers
//     its function pointer through the generated stub setter,
//   - sets the bridge correlation context and invokes the generated
//     entry FaultGenerated.ManagedCaller.managedCaller(seed),
//   - on the fault seed, observes exactly one generated
//     MixedFaultException (thrown by the generated caller AFTER the
//     native call returned the ABI sentinel) and checks it,
//   - in a finally, after the last native use, clears the registered
//     native callback pointer (IntPtr.Zero through the same generated
//     setter), then frees the rooted handle EXACTLY ONCE (guarded by
//     handleReleaseCount), all before process exit.
// There is deliberately no P/Invoke of the native kernel entry and no
// try/catch around the fixture body in this file.
internal static class FaultHostProgram
{
    private const int CallId = 1;

    [DllImport("libfaultsync.so", EntryPoint = "kolt_mixed_set_adjust_callback",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void SetAdjustCallback(IntPtr cb);

    [DllImport("libfaultsync.so", EntryPoint = "kolt_mixed_begin_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void BeginCall(int callId);

    [DllImport("libfaultsync.so", EntryPoint = "kolt_mixed_end_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void EndCall(int callId);

    [DllImport("libfaultsync.so", EntryPoint = "kolt_mixed_bridge_trace_calls",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern long TraceCalls();

    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();

    private static int OsTid()
    {
        try { return gettid(); } catch { return -1; }
    }

    private static int _failures;

    private static void Expect(bool condition, string label)
    {
        Console.WriteLine((condition ? "CHECK_PASS " : "CHECK_FAIL ") + label);
        Console.Out.Flush();
        if (!condition)
        {
            _failures++;
        }
    }

    private static int Main(string[] args)
    {
        if (args.Length != 1 || !int.TryParse(args[0], out int seed))
        {
            Console.Error.WriteLine("usage: FaultHost <seed:int>");
            return 2;
        }

        bool faultSeed = seed == SyncProbe.FaultSeed;
        int expectedMid = seed * 3 + 1;
        int expected = faultSeed ? 85 : expectedMid * 2 + 5;
        int pid = System.Diagnostics.Process.GetCurrentProcess().Id;

        // Adapter environment wiring: the generated adapter's body is
        // the fixture method. The generated adapter itself catches
        // the controlled InvalidOperationException on the managed
        // side of the reverse boundary and returns the ABI sentinel.
        CallbackAdapter.Body = SyncProbe.Adjust;
        AdjustCallback callback = CallbackAdapter.ContainedAdjust;

        // Rooted handle acquired before last use (the native call).
        GCHandle rooted = GCHandle.Alloc(callback);
        int handleAcquired = 1;
        int handleReleaseCount = 0;
        int callbackCleared = 0;
        Console.WriteLine(
            $"HANDLE_ACQUIRED count={handleAcquired} handle=0x{GCHandle.ToIntPtr(rooted):X} " +
            $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=rooted_delegate");
        Console.Out.Flush();

        IntPtr cbPtr = Marshal.GetFunctionPointerForDelegate(callback);
        SetAdjustCallback(cbPtr);
        Console.WriteLine(
            $"CALLBACK_REGISTERED cbPtr=0x{cbPtr.ToInt64():X} nonzero={(cbPtr != IntPtr.Zero)} " +
            $"pid={pid} osTid={OsTid()}");
        Console.Out.Flush();
        Expect(cbPtr != IntPtr.Zero, "registered callback pointer nonzero");

        int result = int.MinValue;
        int callerFailureObservations = 0;
        long traces = -1;
        try
        {
            BeginCall(CallId);
            Console.WriteLine(
                $"LOADER_ENTER generatedManagedCaller=FaultGenerated.ManagedCaller.managedCaller " +
                $"callId={CallId} seed={seed} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();

            try
            {
                result = ManagedCaller.managedCaller(seed);
                Console.WriteLine(
                    $"LOADER_RETURN callId={CallId} seed={seed} result={result} expected={expected} " +
                    $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
                Expect(!faultSeed, "success path taken only for non-fault seed");
                Expect(result == expected, $"link5 result={result} expected={expected} seed={seed}");
            }
            catch (MixedFaultException ex)
            {
                result = ex.Code;
                callerFailureObservations++;
                Console.WriteLine(
                    $"CALLER_FAILURE_OBSERVED count={callerFailureObservations} callId={CallId} seed={seed} " +
                    $"exceptionType={ex.GetType().FullName} code={ex.Code} exceptionMessage={ex.Message} " +
                    $"pid={pid} osTid={OsTid()} afterNativeReturn=true");
                Console.Out.Flush();
                Console.WriteLine(
                    $"LOADER_FAULT_RETURN callId={CallId} seed={seed} abiCode={ex.Code} " +
                    $"successResultWouldBe=85 notDelivered=true pid={pid} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
                Expect(faultSeed, "MixedFaultException observed only for fault seed");
                Expect(ex.Code == CallbackAdapter.AbiCallbackFault, $"fault code={ex.Code} expected={CallbackAdapter.AbiCallbackFault}");
                Expect(callerFailureObservations == 1, $"callerFailureObservations={callerFailureObservations} expected=1");
            }

            traces = TraceCalls();
            long expectedTraces = faultSeed ? 4 : 5;
            Expect(traces == expectedTraces, $"traceCalls={traces} expected={expectedTraces} seed={seed}");
            Expect(CallbackAdapter.InvocationCount == 1, $"generatedAdapterInvocations={CallbackAdapter.InvocationCount} expected=1");
            Expect(SyncProbe.InvocationCount == 1, $"fixtureInvocations={SyncProbe.InvocationCount} expected=1");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"RESULT=FAIL mode=faultsync callId={CallId} seed={seed} unexpectedExceptionType={ex.GetType().FullName} exceptionMessage={ex.Message}");
            Console.Out.Flush();
            _failures++;
        }
        finally
        {
            // Exactly-once release, after last native use: first clear
            // the native registration so no dangling pointer remains,
            // then free the GCHandle root. Guarded so a second
            // execution of this block could not double-free.
            if (handleReleaseCount == 0)
            {
                SetAdjustCallback(IntPtr.Zero);
                callbackCleared++;
                Console.WriteLine(
                    $"CALLBACK_CLEARED count={callbackCleared} ptr=0x0 pid={pid} osTid={OsTid()}");
                Console.Out.Flush();
                rooted.Free();
                handleReleaseCount++;
                Console.WriteLine(
                    $"HANDLE_RELEASED releaseCount={handleReleaseCount} pid={pid} osTid={OsTid()} beforeExit=true");
                Console.Out.Flush();
            }
            GC.KeepAlive(callback);
        }
        EndCall(CallId);

        bool ok = _failures == 0 && handleAcquired == 1 && handleReleaseCount == 1 && callbackCleared == 1;
        string verdict = faultSeed ? "FAULT_CONTAINED" : "OK";
        Console.WriteLine(
            $"RESULT={(ok ? verdict : "FAIL")} mode=faultsync callId={CallId} seed={seed} " +
            $"result={result} expected={expected} faultSeed={faultSeed} " +
            $"adapterInvocations={CallbackAdapter.InvocationCount} fixtureInvocations={SyncProbe.InvocationCount} " +
            $"callerFailureObservations={callerFailureObservations} traceCalls={TraceCalls()} " +
            $"handleAcquired={handleAcquired} handleReleased={handleReleaseCount} callbackCleared={callbackCleared} " +
            $"failures={_failures} pid={pid} osTid={OsTid()}");
        Console.Out.Flush();
        return ok ? 0 : 1;
    }
}
