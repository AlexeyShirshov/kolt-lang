using System;
using System.Runtime.InteropServices;
using System.Threading;
using UnifiedFaultGenerated;
using DiagProbe;

// Step 58 evidence-round1 diagnostic host (evidence-only; NOT part of the
// frozen candidate). It invokes the UNCHANGED candidate generated adapter
// (UnifiedFaultGenerated.CallbackAdapter.ContainedAdjust from the frozen
// candidate build) and the unchanged candidate native library
// (libunifiedfault.so), with only the callback BODY substituted by the
// evidence-only DiagProbe.BadMessageAdjust.Adjust, whose seed-41 exception
// has a Message getter that throws a second ordinary exception when read.
// The host mirrors the candidate host's loader/owner role: rooted delegate
// handle acquired before the synchronous call, native registration cleared
// and handle freed exactly once in a finally AFTER the last native use
// (if that finally is reached), exactly one observation of the generated
// refusal kinds after native return (if reached). Unexpected managed
// exceptions are observed by TYPE ONLY (never Message) so this handler
// itself never triggers a BadMessageException Message read.
// Usage: UnifiedFaultDiagHost <seed:int>   (single diagnostic run: seed 41)
internal static class UnifiedFaultDiagHostProgram
{
    private const int CallId = 1;

    [DllImport("libunifiedfault.so", EntryPoint = "kolt_mixed_set_adjust_callback",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void SetAdjustCallback(IntPtr cb);

    [DllImport("libunifiedfault.so", EntryPoint = "kolt_mixed_begin_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void BeginCall(int callId);

    [DllImport("libunifiedfault.so", EntryPoint = "kolt_mixed_end_call",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern void EndCall(int callId);

    [DllImport("libunifiedfault.so", EntryPoint = "kolt_mixed_bridge_trace_calls",
        CallingConvention = CallingConvention.Cdecl)]
    private static extern long TraceCalls();

    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();

    private static int OsTid()
    {
        try { return gettid(); } catch { return -1; }
    }

    private static int Main(string[] args)
    {
        if (args.Length != 1 || !int.TryParse(args[0], out int seed))
        {
            Console.Error.WriteLine("usage: UnifiedFaultDiagHost <seed:int>");
            return 2;
        }

        // Unchecked wrap mirror of the candidate arithmetic (identity kernel):
        // seed*3+1; for seed 41 the would-be success payload is 124.
        int successWouldBe = seed * 3 + 1;
        int pid = System.Diagnostics.Process.GetCurrentProcess().Id;

        CallbackAdapter.Body = BadMessageAdjust.Adjust;
        AdjustCallback callback = CallbackAdapter.ContainedAdjust;
        GCHandle rooted = GCHandle.Alloc(callback);
        int handleAcquired = 1;
        int handleReleaseCount = 0;
        int callbackCleared = 0;
        Console.WriteLine(
            $"HANDLE_ACQUIRED count={handleAcquired} handle=0x{GCHandle.ToIntPtr(rooted):X} " +
            $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=rooted_delegate_diag");
        Console.Out.Flush();

        IntPtr cbPtr = Marshal.GetFunctionPointerForDelegate(callback);
        SetAdjustCallback(cbPtr);
        Console.WriteLine(
            $"CALLBACK_REGISTERED cbPtr=0x{cbPtr.ToInt64():X} nonzero={(cbPtr != IntPtr.Zero)} " +
            $"pid={pid} osTid={OsTid()}");
        Console.Out.Flush();

        int result = 0;
        int outcome = -1;
        string observed = "none";
        try
        {
            BeginCall(CallId);
            Console.WriteLine(
                $"LOADER_ENTER generatedManagedCaller=UnifiedFaultGenerated.ManagedCaller.managedCaller " +
                $"callId={CallId} mode=registered-diag seed={seed} pid={pid} " +
                $"thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
            Console.Out.Flush();

            try
            {
                result = ManagedCaller.managedCaller(seed);
                outcome = AbiOutcome.Success;
                observed = "success";
                Console.WriteLine(
                    $"LOADER_RETURN callId={CallId} seed={seed} outcome={outcome} payload={result} result={result} expected={successWouldBe} " +
                    $"pid={pid} thread={Thread.CurrentThread.ManagedThreadId} osTid={OsTid()} role=loader_only");
                Console.Out.Flush();
            }
            catch (MixedMissingCallbackException ex)
            {
                outcome = ex.Code;
                result = ex.Payload;
                observed = "missing";
                Console.WriteLine(
                    $"DIAG_MISSING_OBSERVED callId={CallId} seed={seed} " +
                    $"exceptionType={ex.GetType().FullName} outcome={ex.Code} payload={ex.Payload} " +
                    $"pid={pid} osTid={OsTid()} afterNativeReturn=true");
                Console.Out.Flush();
            }
            catch (MixedFaultException ex)
            {
                outcome = ex.Code;
                result = ex.Payload;
                observed = "fault";
                Console.WriteLine(
                    $"DIAG_CALLER_FAULT_OBSERVED count=1 callId={CallId} seed={seed} " +
                    $"exceptionType={ex.GetType().FullName} outcome={ex.Code} payload={ex.Payload} " +
                    $"pid={pid} osTid={OsTid()} afterNativeReturn=true");
                Console.Out.Flush();
            }
            catch (Exception ex)
            {
                // Type only: never read ex.Message here (it may be the
                // diagnostic BadMessageException whose getter throws).
                outcome = -99;
                observed = "unexpected:" + ex.GetType().FullName;
                Console.WriteLine(
                    $"DIAG_CALLER_UNEXPECTED_OBSERVED callId={CallId} seed={seed} " +
                    $"exceptionType={ex.GetType().FullName} pid={pid} osTid={OsTid()}");
                Console.Out.Flush();
            }

            long traces = TraceCalls();
            Console.WriteLine(
                $"DIAG_TRACE_CALLS callId={CallId} seed={seed} traceCalls={traces} " +
                $"pid={pid} osTid={OsTid()}");
            Console.Out.Flush();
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
            if (callback != null)
            {
                GC.KeepAlive(callback);
            }
        }
        EndCall(CallId);

        Console.WriteLine(
            $"RESULT=DIAG_COMPLETED seed={seed} outcome={outcome} payload={result} result={result} " +
            $"successResultWouldBe={successWouldBe} observed={observed} " +
            $"adapterInvocations={CallbackAdapter.InvocationCount} " +
            $"diagFixtureInvocations={BadMessageAdjust.AdjustInvocationCount} " +
            $"handleAcquired={handleAcquired} handleReleased={handleReleaseCount} callbackCleared={callbackCleared} " +
            $"pid={pid} osTid={OsTid()}");
        Console.Out.Flush();
        return 0;
    }
}
