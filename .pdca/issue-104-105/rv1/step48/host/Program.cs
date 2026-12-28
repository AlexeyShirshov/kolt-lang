using System;
using System.Runtime.InteropServices;
using System.Threading;
using EligibilityGenerated;
using InteropProbe;

// Step 48 loader/owner host (handwritten loader only).
//
// This host does NOT implement the managed caller or the adapter
// (those are generated from the Kolt sample into the
// EligibilityGenerated assembly) and does NOT implement the fixture
// body (SyncProbe.Adjust lives in the InteropProbe fixture; the
// unbound SyncProbe.Triple is never registered here). The host only:
//   - sets the generated CallbackAdapter.Body to SyncProbe.Adjust,
//   - creates the generated AdjustCallback delegate, roots it in a
//     GCHandle acquired BEFORE the single synchronous call, registers
//     its function pointer through the generated stub setter,
//   - sets the bridge correlation context and invokes the generated
//     entry EligibilityGenerated.ManagedCaller.managedCaller(seed),
//   - in a finally, after the last native use, clears the registered
//     native callback pointer (IntPtr.Zero through the same generated
//     setter), then frees the rooted handle EXACTLY ONCE (guarded by
//     handleReleaseCount), all before process exit.
// There is deliberately no P/Invoke of a native kernel entry here.
// Usage: EligibilityHost <original|variant> <seed:int>   (exit 2 otherwise)
internal static class EligibilityHostProgram
{
    private const int CallId = 1;

    [DllImport("libeligibility.so", EntryPoint = "kolt_mixed_set_adjust_callback",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void SetAdjustCallback(IntPtr cb);

    [DllImport("libeligibility.so", EntryPoint = "kolt_mixed_begin_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void BeginCall(int callId);

    [DllImport("libeligibility.so", EntryPoint = "kolt_mixed_end_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void EndCall(int callId);

    [DllImport("libeligibility.so", EntryPoint = "kolt_mixed_bridge_trace_calls",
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
        if (args.Length != 2 || (args[0] != "original" && args[0] != "variant")
            || !int.TryParse(args[1], out int seed))
        {
            Console.Error.WriteLine("usage: EligibilityHost <original|variant> <seed:int>");
            return 2;
        }

        string mode = args[0];
        // Oracle only (test expectation, not the computation): the
        // adapter argument and the native continuation are generated.
        int adapterArg = mode == "variant" ? seed + 2 : seed;
        int expectedMid = adapterArg * 3 + 1;
        int expected = mode == "variant"
            ? (expectedMid * 4 + 1) - 7
            : expectedMid * 2 + 5;
        int pid = System.Diagnostics.Process.GetCurrentProcess().Id;

        // Adapter environment wiring: the generated adapter's body is
        // the fixture method Adjust only (never Triple).
        CallbackAdapter.Body = SyncProbe.Adjust;
        AdjustCallback callback = CallbackAdapter.AdjustRoute;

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
        long traces = -1;
        try
        {
            BeginCall(CallId);
            Console.WriteLine(
                $"LOADER_ENTER generatedManagedCaller=EligibilityGenerated.ManagedCaller.managedCaller " +
                $"callId={CallId} mode={mode} seed={seed} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();

            result = ManagedCaller.managedCaller(seed);
            Console.WriteLine(
                $"LOADER_RETURN callId={CallId} mode={mode} seed={seed} result={result} expected={expected} " +
                $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();
            Expect(result == expected, $"link5 result={result} expected={expected} mode={mode} seed={seed}");

            traces = TraceCalls();
            long expectedTraces = mode == "variant" ? 7 : 5;
            Expect(traces == expectedTraces, $"traceCalls={traces} expected={expectedTraces} mode={mode} seed={seed}");
            Expect(CallbackAdapter.InvocationCount == 1, $"generatedAdapterInvocations={CallbackAdapter.InvocationCount} expected=1");
            Expect(SyncProbe.AdjustInvocationCount == 1, $"fixtureAdjustInvocations={SyncProbe.AdjustInvocationCount} expected=1");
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
        Console.WriteLine(
            $"RESULT={(ok ? "OK" : "FAIL")} mode={mode} callId={CallId} seed={seed} " +
            $"result={result} expected={expected} adapterArg={adapterArg} expectedMid={expectedMid} " +
            $"adapterInvocations={CallbackAdapter.InvocationCount} fixtureAdjustInvocations={SyncProbe.AdjustInvocationCount} " +
            $"fixtureTripleInvocations={SyncProbe.TripleInvocationCount} traceCalls={TraceCalls()} " +
            $"handleAcquired={handleAcquired} handleReleased={handleReleaseCount} callbackCleared={callbackCleared} " +
            $"failures={_failures} pid={pid} osTid={OsTid()}");
        Console.Out.Flush();
        return ok ? 0 : 1;
    }
}
