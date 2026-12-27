using System;
using System.Runtime.InteropServices;
using System.Threading;
using InteropProbe;

// Step 40 corrective (n=2) managed loader + adapter environment.
//
// This handwritten host does NOT implement the managed caller that
// invokes the native kernel (that caller is generated from the Kolt
// sample's @managed function into the MixedGenerated assembly; see
// build/generated/ManagedCaller.cs). The host only:
//   - registers the explicit-adapter callback delegate (rooted in a
//     static field) with the generated transition-stub setter,
//   - sets the bridge correlation context for the single call,
//   - loads and invokes the generated managed entry
//     MixedGenerated.ManagedCaller.managedCaller(seed), which itself
//     traces LINK1/LINK5 and P/Invokes the native kernel,
//   - observes/asserts the final result with the documented sample
//     oracle (Adjust(x)=x*3+1 in the fixture; kernel(mid)=mid*2+5 is
//     generated native code, not computed here).
// There is deliberately no P/Invoke of the native kernel entry in
// this file.
internal static class Program
{
    private const int CallId = 1;

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int AdjustCallback(int value);

    private static readonly AdjustCallback AdjustDelegate = OnAdjustCallback;
    private static int _callbackInvocations;
    private static int _failures;

    [DllImport("libmixedsync.so", EntryPoint = "kolt_mixed_set_adjust_callback",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void SetAdjustCallback(IntPtr cb);

    [DllImport("libmixedsync.so", EntryPoint = "kolt_mixed_begin_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void BeginCall(int callId);

    [DllImport("libmixedsync.so", EntryPoint = "kolt_mixed_end_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void EndCall(int callId);

    [DllImport("libmixedsync.so", EntryPoint = "kolt_mixed_bridge_trace_calls",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern long TraceCalls();

    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();

    private static int OsTid()
    {
        try { return gettid(); } catch { return -1; }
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

    private static int OnAdjustCallback(int value)
    {
        int invocation = Interlocked.Increment(ref _callbackInvocations);
        Console.WriteLine(
            $"LINK3_MANAGED_CALLBACK_ENTER callId={CallId} invocation={invocation} arg={value} " +
            $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} path=reverse_pinvoke_delegate");
        Console.Out.Flush();
        int mid = SyncProbe.Adjust(value);
        Console.WriteLine(
            $"LINK3_MANAGED_CALLBACK_RETURN callId={CallId} invocation={invocation} arg={value} result={mid} " +
            $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()}");
        Console.Out.Flush();
        return mid;
    }

    private static int Main(string[] args)
    {
        if (args.Length != 1 || !int.TryParse(args[0], out int seed))
        {
            Console.Error.WriteLine("usage: MixedHost <seed:int>");
            return 2;
        }

        // Documented sample contract (test oracle, asserted after return):
        // Adjust(x) = x*3+1 (fixture), kernel(mid) = mid*2+5 (generated).
        int expectedMid = seed * 3 + 1;
        int expected = expectedMid * 2 + 5;
        int pid = System.Diagnostics.Process.GetCurrentProcess().Id;

        // Register the explicit-adapter callback with the generated stub
        // setter before the single synchronous call. The delegate is
        // rooted in the static field above for the process lifetime.
        IntPtr cbPtr = Marshal.GetFunctionPointerForDelegate(AdjustDelegate);
        SetAdjustCallback(cbPtr);
        GC.KeepAlive(AdjustDelegate);

        BeginCall(CallId);
        int result = int.MinValue;
        try
        {
            Console.WriteLine(
                $"LOADER_ENTER generatedManagedCaller=MixedGenerated.ManagedCaller.managedCaller " +
                $"callId={CallId} seed={seed} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();

            // Invoke the Kolt-generated managed caller. It traces
            // LINK1/LINK5 and P/Invokes the native kernel itself.
            result = MixedGenerated.ManagedCaller.managedCaller(seed);

            Console.WriteLine(
                $"LOADER_RETURN callId={CallId} seed={seed} result={result} " +
                $"expected={expected} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();

            Expect(result == expected, $"link5 result={result} expected={expected} seed={seed}");
            Expect(_callbackInvocations == 1, $"callbackInvocations={_callbackInvocations} expected=1");
            Expect(SyncProbe.InvocationCount == 1, $"fixtureInvocations={SyncProbe.InvocationCount} expected=1");
            long traces = TraceCalls();
            Expect(traces == 5, $"traceCalls={traces} expected=5 (kernel-enter,transition-enter,transition-return,kernel-continuation,kernel-result)");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"RESULT=FAIL mode=mixedsync callId={CallId} seed={seed} exceptionType={ex.GetType().FullName} exceptionMessage={ex.Message}");
            Console.Out.Flush();
            EndCall(CallId);
            return 1;
        }
        EndCall(CallId);

        bool ok = _failures == 0;
        Console.WriteLine(
            $"RESULT={(ok ? "OK" : "FAIL")} mode=mixedsync callId={CallId} seed={seed} " +
            $"result={result} expected={expected} expectedMid={expectedMid} " +
            $"callbackInvocations={_callbackInvocations} fixtureInvocations={SyncProbe.InvocationCount} " +
            $"traceCalls={TraceCalls()} failures={_failures} pid={pid} osTid={OsTid()}");
        Console.Out.Flush();
        return ok ? 0 : 1;
    }
}
