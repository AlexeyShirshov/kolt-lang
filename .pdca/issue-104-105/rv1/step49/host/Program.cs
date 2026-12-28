using System;
using System.Runtime.InteropServices;
using System.Threading;
using MissingGenerated;
using InteropProbe;

// Step 49 loader/owner host (handwritten loader only, like Steps 40/47/48).
//
// This host does NOT implement the managed caller, the adapter, the
// missing/fault refusal handling (all generated into the
// MissingGenerated assembly from the Kolt sample) and does NOT
// implement the fixture body (SyncProbe.Adjust lives in the
// InteropProbe fixture). The host only:
//   - registered mode: sets the generated CallbackAdapter.Body to
//     SyncProbe.Adjust, creates the generated AdjustCallback delegate,
//     roots it in a GCHandle acquired BEFORE the single synchronous
//     call, registers its function pointer through the generated stub
//     setter, then invokes the generated entry
//     MissingGenerated.ManagedCaller.managedCaller(seed);
//   - missing mode: deliberately creates NO delegate, acquires NO
//     GCHandle, calls NO GetFunctionPointerForDelegate and NO setter,
//     so the generated stub's callback global stays at its initial
//     null in this fresh process — and then STILL invokes the same
//     generated managedCaller(seed) unconditionally. The missing
//     refusal is therefore produced by the generated native stub/
//     kernel/caller path, not by a host guard skipping the call.
//   - observes exactly one generated-refusal exception kind per mode
//     (MixedMissingCallbackException in missing mode,
//     MixedFaultException only on the registered fault seed), thrown
//     by the generated caller AFTER the native call returned;
//   - in registered mode, in a finally after the last native use,
//     clears the native registration (IntPtr.Zero through the same
//     generated setter), then frees the rooted handle EXACTLY ONCE
//     (guarded by handleReleaseCount), all before process exit. In
//     missing mode no handle was ever created, so nothing is freed
//     (handleAcquired=0, handleReleased=0).
// There is deliberately no P/Invoke of the native kernel entry here.
// Usage: MissingHost <registered|missing> <seed:int>   (exit 2 otherwise)
internal static class MissingHostProgram
{
    private const int CallId = 1;

    [DllImport("libmissing.so", EntryPoint = "kolt_mixed_set_adjust_callback",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void SetAdjustCallback(IntPtr cb);

    [DllImport("libmissing.so", EntryPoint = "kolt_mixed_begin_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void BeginCall(int callId);

    [DllImport("libmissing.so", EntryPoint = "kolt_mixed_end_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void EndCall(int callId);

    [DllImport("libmissing.so", EntryPoint = "kolt_mixed_bridge_trace_calls",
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
        if (args.Length != 2 || (args[0] != "registered" && args[0] != "missing")
            || !int.TryParse(args[1], out int seed))
        {
            Console.Error.WriteLine("usage: MissingHost <registered|missing> <seed:int>");
            return 2;
        }

        string mode = args[0];
        bool registered = mode == "registered";
        bool faultSeed = registered && seed == SyncProbe.FaultSeed;
        int expectedMid = seed * 3 + 1;
        int successWouldBe = expectedMid * 2 + 5;
        int pid = System.Diagnostics.Process.GetCurrentProcess().Id;

        AdjustCallback callback = null;
        GCHandle rooted = default(GCHandle);
        int handleAcquired = 0;
        int handleReleaseCount = 0;
        int callbackCleared = 0;

        if (registered)
        {
            // Adapter environment wiring (registered control only).
            CallbackAdapter.Body = SyncProbe.Adjust;
            callback = CallbackAdapter.ContainedAdjust;
            rooted = GCHandle.Alloc(callback);
            handleAcquired = 1;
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
        }
        else
        {
            // Missing scenario: no delegate, no handle, no setter call.
            // The generated stub global remains at its initial null;
            // detection is the generated stub's job (stage 14), below.
            CallbackAdapter.Body = null;
        }

        int result = int.MinValue;
        int missingObservations = 0;
        int faultObservations = 0;
        long traces = -1;
        try
        {
            BeginCall(CallId);
            if (!registered)
            {
                Console.WriteLine(
                    $"CALLBACK_NOT_REGISTERED callId={CallId} mode={mode} seed={seed} " +
                    $"registration=absent setterCalled=false handleAcquired=0 bodyAssigned=false " +
                    $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
            }
            Console.WriteLine(
                $"LOADER_ENTER generatedManagedCaller=MissingGenerated.ManagedCaller.managedCaller " +
                $"callId={CallId} mode={mode} seed={seed} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();

            try
            {
                result = ManagedCaller.managedCaller(seed);
                Console.WriteLine(
                    $"LOADER_RETURN callId={CallId} mode={mode} seed={seed} result={result} expected={successWouldBe} " +
                    $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
                Expect(registered && !faultSeed, "success path taken only for registered non-fault seed");
                Expect(result == successWouldBe, $"link5 result={result} expected={successWouldBe} seed={seed}");
            }
            catch (MixedMissingCallbackException ex)
            {
                result = ex.Code;
                missingObservations++;
                Console.WriteLine(
                    $"MISSING_CALLBACK_OBSERVED count={missingObservations} callId={CallId} mode={mode} seed={seed} " +
                    $"exceptionType={ex.GetType().FullName} code={ex.Code} exceptionMessage={ex.Message} " +
                    $"pid={pid} osTid={OsTid()} afterNativeReturn=true");
                Console.Out.Flush();
                Console.WriteLine(
                    $"LOADER_MISSING_RETURN callId={CallId} mode={mode} seed={seed} abiCode={ex.Code} " +
                    $"successResultWouldBe={successWouldBe} notDelivered=true pid={pid} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
                Expect(!registered, "MixedMissingCallbackException observed only in missing mode");
                Expect(ex.Code == CallbackAdapter.AbiMissingCallback, $"missing code={ex.Code} expected={CallbackAdapter.AbiMissingCallback}");
                Expect(missingObservations == 1, $"missingObservations={missingObservations} expected=1");
            }
            catch (MixedFaultException ex)
            {
                result = ex.Code;
                faultObservations++;
                Console.WriteLine(
                    $"CALLER_FAILURE_OBSERVED count={faultObservations} callId={CallId} mode={mode} seed={seed} " +
                    $"exceptionType={ex.GetType().FullName} code={ex.Code} exceptionMessage={ex.Message} " +
                    $"pid={pid} osTid={OsTid()} afterNativeReturn=true");
                Console.Out.Flush();
                Console.WriteLine(
                    $"LOADER_FAULT_RETURN callId={CallId} mode={mode} seed={seed} abiCode={ex.Code} " +
                    $"successResultWouldBe={successWouldBe} notDelivered=true pid={pid} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
                Expect(faultSeed, "MixedFaultException observed only for registered fault seed");
                Expect(ex.Code == CallbackAdapter.AbiCallbackFault, $"fault code={ex.Code} expected={CallbackAdapter.AbiCallbackFault}");
                Expect(faultObservations == 1, $"faultObservations={faultObservations} expected=1");
            }

            traces = TraceCalls();
            long expectedTraces = registered ? (faultSeed ? 4 : 5) : 4;
            Expect(traces == expectedTraces, $"traceCalls={traces} expected={expectedTraces} mode={mode} seed={seed}");
            int expectedAdapter = registered ? 1 : 0;
            Expect(CallbackAdapter.InvocationCount == expectedAdapter, $"generatedAdapterInvocations={CallbackAdapter.InvocationCount} expected={expectedAdapter}");
            Expect(SyncProbe.AdjustInvocationCount == expectedAdapter, $"fixtureAdjustInvocations={SyncProbe.AdjustInvocationCount} expected={expectedAdapter}");
            Expect(SyncProbe.TripleInvocationCount == 0, $"fixtureTripleInvocations={SyncProbe.TripleInvocationCount} expected=0");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"RESULT=FAIL mode={mode} callId={CallId} seed={seed} unexpectedExceptionType={ex.GetType().FullName} exceptionMessage={ex.Message}");
            Console.Out.Flush();
            _failures++;
        }
        finally
        {
            if (registered)
            {
                // Exactly-once release, after last native use: first
                // clear the native registration, then free the root.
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
            }
            else
            {
                // No handle was ever created in missing mode: nothing
                // to clear or free (releasing a never-created handle
                // is not required and must not happen).
                Console.WriteLine(
                    $"HANDLE_NOT_ACQUIRED count=0 handleAcquired={handleAcquired} handleReleased={handleReleaseCount} " +
                    $"pid={pid} osTid={OsTid()} beforeExit=true");
                Console.Out.Flush();
            }
            if (callback != null)
            {
                GC.KeepAlive(callback);
            }
        }
        EndCall(CallId);

        string verdict;
        bool ok;
        if (!registered)
        {
            ok = _failures == 0 && missingObservations == 1 && faultObservations == 0
                && handleAcquired == 0 && handleReleaseCount == 0 && callbackCleared == 0;
            verdict = ok ? "MISSING_CALLBACK_REFUSED" : "FAIL";
        }
        else if (faultSeed)
        {
            ok = _failures == 0 && faultObservations == 1 && missingObservations == 0
                && handleAcquired == 1 && handleReleaseCount == 1 && callbackCleared == 1;
            verdict = ok ? "FAULT_CONTAINED" : "FAIL";
        }
        else
        {
            ok = _failures == 0 && missingObservations == 0 && faultObservations == 0
                && handleAcquired == 1 && handleReleaseCount == 1 && callbackCleared == 1;
            verdict = ok ? "OK" : "FAIL";
        }
        Console.WriteLine(
            $"RESULT={verdict} mode={mode} callId={CallId} seed={seed} " +
            $"result={result} successResultWouldBe={successWouldBe} expectedMid={expectedMid} " +
            $"adapterInvocations={CallbackAdapter.InvocationCount} fixtureAdjustInvocations={SyncProbe.AdjustInvocationCount} " +
            $"fixtureTripleInvocations={SyncProbe.TripleInvocationCount} missingObservations={missingObservations} " +
            $"faultObservations={faultObservations} traceCalls={TraceCalls()} " +
            $"handleAcquired={handleAcquired} handleReleased={handleReleaseCount} callbackCleared={callbackCleared} " +
            $"failures={_failures} pid={pid} osTid={OsTid()}");
        Console.Out.Flush();
        return ok ? 0 : 1;
    }
}
