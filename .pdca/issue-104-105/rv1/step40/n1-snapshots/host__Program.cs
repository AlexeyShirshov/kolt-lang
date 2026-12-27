using System;
using System.Runtime.InteropServices;
using System.Runtime.CompilerServices;
using System.Threading;
using InteropProbe;

// Step 40 mixed synchronous host + managed adapter (environment only).
//
// ONE synchronous call performs the whole chain on this thread:
//   LINK1 managed caller (this host) --ordinary P/Invoke, no
//         SuppressGCTransition--> LINK2 generated native caller/kernel
//         --generated transition stub--> LINK3 managed callback (this
//         host adapter, delegating to the fixture SyncProbe.Adjust)
//         --> LINK4 native continuation (generated kernel computes
//         mid*2+5 from the callback result) --> LINK5 managed caller
//         observes the final result.
// The host/fixture compute only the adapter result Adjust(seed)=seed*3+1.
// The final value (2*mid+5) is computed by the generated LLVM kernel;
// the expected value below is the test oracle for the documented sample
// contract, asserted after the P/Invoke returns, not the execution path.
// The callback delegate is rooted in a static field for the process
// lifetime (a function pointer does not root its delegate).
internal static class Program
{
    private const int CallId = 1;

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int AdjustCallback(int value);

    private static readonly AdjustCallback AdjustDelegate = OnAdjustCallback;
    private static int _callbackInvocations;
    private static int _failures;

    [DllImport("libmixedsync.so", EntryPoint = "caller",
        CallingConvention = CallingConvention.Cdecl)]
    [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]
    private static extern int NativeCaller(int seed);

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

        // Register the reverse P/Invoke callback with the generated stub
        // setter before the single synchronous call.
        IntPtr cbPtr = Marshal.GetFunctionPointerForDelegate(AdjustDelegate);
        SetAdjustCallback(cbPtr);
        GC.KeepAlive(AdjustDelegate);

        BeginCall(CallId);
        int result = int.MinValue;
        try
        {
            Console.WriteLine(
                $"LINK1_MANAGED_CALLER_ENTER callId={CallId} seed={seed} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} path=ordinary_pinvoke_no_suppress_gc_transition");
            Console.Out.Flush();

            result = NativeCaller(seed);

            Console.WriteLine(
                $"LINK5_MANAGED_CALLER_RETURN callId={CallId} seed={seed} result={result} " +
                $"expected={expected} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()}");
            Console.Out.Flush();

            Expect(result == expected, $"link5 result={result} expected={expected} seed={seed}");
            Expect(_callbackInvocations == 1, $"callbackInvocations={_callbackInvocations} expected=1");
            Expect(SyncProbe.InvocationCount == 1, $"fixtureInvocations={SyncProbe.InvocationCount} expected=1");
            long traces = TraceCalls();
            Expect(traces == 7, $"traceCalls={traces} expected=7 (caller-enter,kernel-enter,transition-enter,transition-return,kernel-continuation,kernel-result,caller-result)");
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
