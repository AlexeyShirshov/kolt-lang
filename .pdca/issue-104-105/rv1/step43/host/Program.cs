// Step 43 callback-entry-delay host (measurement harness; the Kolt
// chain itself is generated: MixedGenerated.ManagedCaller.managedCaller
// -> ordinary P/Invoke kernel -> generated transition stub (attempt
// stamp immediately before the reverse call, per-thread slot) ->
// reverse-P/Invoke callback below -> SyncProbe.Adjust fixture ->
// native continuation -> generated caller return).
// Modes:
//   run <control|forced> <phaseMs> <dir>
//       32 worker threads loop the generated caller (seed 7, expected
//       result 49). The managed callback's FIRST action takes
//       Stopwatch.GetTimestamp() (first observable entry mark) and
//       stores it into its per-thread slot afterwards. A single caller
//       thread cannot stamp an attempt strictly inside a pause (it
//       blocks inside its in-flight call; see logs/first-failed-v2/),
//       so workers are staggered: whichever worker is in the native
//       segment at suspend-complete stamps inside the pause and then
//       blocks. Workers store a pair when the worker-local delay
//       (entry tick - attempt stamp, same CLOCK_MONOTONIC family,
//       offset calibrated per run) exceeds 2000ns, plus a systematic
//       1-in-997 sample of all other calls; every call is counted
//       (totalCalls denominator). Calls.csv is written after the
//       phase. Helper/GC thread mirrors Step 42 plumbing (same heap
//       and pacing; forced adds GC.Collect(2, Forced, blocking: true,
//       compacting: true)). Anchors/clocks calibration as in Step 42.
//   verify
//       Two generated-caller calls (seed 7 -> 49, seed 1000 -> 6007)
//       with bridge trace-stage order checks. Exit 0/3.
//   stampcost
//       Empty loop vs Stopwatch.GetTimestamp loop vs native stamp()
//       P/Invoke loop: ns/op medians. Exit 0.
//   decode <raw.nettrace> <events.csv>
//       EventPipe export: GC/* events + GC-Probe-Clock anchors.
// Native entry is ordinary P/Invoke without SuppressGCTransition
// (generated caller metadata; inspected separately).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Diagnostics.Tracing;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using Microsoft.Diagnostics.Tracing;

[EventSource(Name = "GC-Probe-Clock")]
sealed class Clock : EventSource
{
    internal static readonly Clock Instance = new();
    [Event(1)] public void Anchor(int id) => WriteEvent(1, id);
}

static class Program
{
    const string LIB = "libcallbacksync.so";
    const int Workers = 32;
    const int WarmupPerWorker = 256;
    const long BigDelayNs = 2000;
    const int SampleEvery = 997;

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int AdjustCallback(int value);

    private static readonly AdjustCallback AdjustDelegate = OnAdjustCallback;
    private static readonly long[] _entryBySlot = new long[64];
    private static int _cbCount;

    [DllImport(LIB, EntryPoint = "kolt_mixed_set_adjust_callback", CallingConvention = CallingConvention.Cdecl)]
    private static extern void SetAdjustCallback(IntPtr cb);

    [DllImport(LIB, EntryPoint = "kolt_mixed_begin_call", CallingConvention = CallingConvention.Cdecl)]
    private static extern void BeginCall(int callId);

    [DllImport(LIB, EntryPoint = "kolt_mixed_end_call", CallingConvention = CallingConvention.Cdecl)]
    private static extern void EndCall(int callId);

    [DllImport(LIB, EntryPoint = "kolt_cb_slot", CallingConvention = CallingConvention.Cdecl)]
    private static extern int MySlot();

    [DllImport(LIB, EntryPoint = "kolt_cb_get_attempt", CallingConvention = CallingConvention.Cdecl)]
    private static extern long GetAttemptSlot(int slot);

    [DllImport(LIB, EntryPoint = "kolt_cb_get_seq", CallingConvention = CallingConvention.Cdecl)]
    private static extern long GetSeqSlot(int slot);

    [DllImport(LIB, EntryPoint = "kolt_cb_trace_count", CallingConvention = CallingConvention.Cdecl)]
    private static extern long TraceCount();

    [DllImport(LIB, EntryPoint = "kolt_cb_trace_stage", CallingConvention = CallingConvention.Cdecl)]
    private static extern int TraceStage(long idx);

    [DllImport(LIB, EntryPoint = "stamp", CallingConvention = CallingConvention.Cdecl)]
    private static extern long Stamp();

    static int OnAdjustCallback(int value)
    {
        // FIRST observable mark inside the managed callback.
        long ts = Stopwatch.GetTimestamp();
        int slot = MySlot();
        if ((uint)slot < 64) _entryBySlot[slot] = ts;
        Interlocked.Increment(ref _cbCount);
        return InteropProbe.SyncProbe.Adjust(value);
    }

    static void RegisterCallback()
    {
        IntPtr cbPtr = Marshal.GetFunctionPointerForDelegate(AdjustDelegate);
        SetAdjustCallback(cbPtr);
        GC.KeepAlive(AdjustDelegate);
    }

    sealed class WorkerState
    {
        public int Slot;
        public long Calls;
        public int Fails;
        public readonly List<long[]> Pairs = new(); // attempt, entry, result, seq
        public readonly CountdownEvent Ready = new(1);
    }

    static int Main(string[] args)
    {
        if (args.Length > 0 && args[0] == "decode") return Decode(args[1], args[2]);
        if (args.Length > 0 && args[0] == "verify") return Verify();
        if (args.Length > 0 && args[0] == "stampcost") return StampCost();
        if (args.Length > 0 && args[0] == "run") return Run(args[1], int.Parse(args[2]), args[3]);
        Console.Error.WriteLine("usage: run|verify|stampcost|decode ...");
        return 2;
    }

    static int Decode(string input, string output)
    {
        using var source = new EventPipeEventSource(input);
        using var o = new StreamWriter(output);
        source.Clr.All += e =>
        {
            if (e.EventName.StartsWith("GC/"))
                o.WriteLine($"{e.EventName},{e.TimeStampRelativeMSec:R},{e.ThreadID}");
        };
        source.Dynamic.All += e =>
        {
            if (e.ProviderName == "GC-Probe-Clock" && e.EventName == "Anchor")
                o.WriteLine($"Anchor,{e.TimeStampRelativeMSec:R},{e.PayloadValue(0)}");
        };
        source.Process();
        return 0;
    }

    static int Run(string mode, int phaseMs, string dir)
    {
        bool forced = mode == "forced";
        RegisterCallback();
        int stop = 0;
        using var gate = new ManualResetEventSlim();
        var states = new WorkerState[Workers];
        var threads = new Thread[Workers];
        for (int w = 0; w < Workers; w++)
        {
            var st = new WorkerState();
            states[w] = st;
            threads[w] = new Thread(() =>
            {
                st.Slot = MySlot();
                // Warmup before the measured phase (outside every interval).
                for (int i = 0; i < WarmupPerWorker; i++)
                {
                    int r = MixedGenerated.ManagedCaller.managedCaller(7);
                    if (r != 49) throw new Exception($"warmup result {r} != 49");
                }
                st.Ready.Signal();
                gate.Wait();
                long prevSeq = -1;
                long idx = 0;
                while (Volatile.Read(ref stop) == 0)
                {
                    int result = MixedGenerated.ManagedCaller.managedCaller(7);
                    long attempt = GetAttemptSlot(st.Slot);
                    long seq = GetSeqSlot(st.Slot);
                    long entry = _entryBySlot[st.Slot];
                    idx++;
                    if (result != 49) st.Fails++;
                    if (prevSeq >= 0 && seq != prevSeq + 1) st.Fails++;
                    prevSeq = seq;
                    long localDelay = entry - attempt;
                    if (localDelay > BigDelayNs || idx % SampleEvery == 0)
                        st.Pairs.Add(new[] { attempt, entry, (long)result, seq });
                }
                st.Calls = idx;
            });
            threads[w].Start();
        }
        foreach (var st in states) st.Ready.Wait();

        using var anchors = new StreamWriter(Path.Combine(dir, "anchors.csv"));
        void Anchor(int id)
        {
            long lo = Stopwatch.GetTimestamp();
            Clock.Instance.Anchor(id);
            long hi = Stopwatch.GetTimestamp();
            anchors.WriteLine($"{id},{lo},{hi}");
        }
        Clock.Instance.Anchor(-1);
        if (!Clock.Instance.IsEnabled()) throw new Exception("clock provider not enabled");
        for (int i = 0; i < 16; i++) Anchor(i);
        using var clocks = new StreamWriter(Path.Combine(dir, "clocks.csv"));
        void Calibrate(int phase)
        {
            for (int i = 0; i < 64; i++)
            {
                long lo = Stopwatch.GetTimestamp(), c = Stamp(), hi = Stopwatch.GetTimestamp();
                clocks.WriteLine($"{phase},{lo},{c},{hi}");
            }
        }
        Calibrate(0);
        BeginCall(1);
        int fixture0 = InteropProbe.SyncProbe.InvocationCount;
        int cb0 = Volatile.Read(ref _cbCount);
        using var ready = new ManualResetEventSlim();
        int forcedCalls = 0;
        var t = new Thread(() =>
        {
            var heap = new byte[8192][];
            for (int i = 0; i < heap.Length; i++) heap[i] = new byte[256];
            ready.Set();
            while (Volatile.Read(ref stop) == 0)
            {
                Thread.Sleep(2);
                if (forced)
                {
                    GC.Collect(2, GCCollectionMode.Forced, true, true);
                    forcedCalls++;
                }
            }
            GC.KeepAlive(heap);
        });
        int g0b = GC.CollectionCount(0), g1b = GC.CollectionCount(1), g2b = GC.CollectionCount(2);
        t.Start();
        ready.Wait();
        gate.Set();
        Thread.Sleep(phaseMs);
        Volatile.Write(ref stop, 1);
        foreach (var th in threads) th.Join();
        t.Join();
        Calibrate(1);
        for (int i = 16; i < 32; i++) Anchor(i);
        anchors.Flush();
        clocks.Flush();
        int g0a = GC.CollectionCount(0), g1a = GC.CollectionCount(1), g2a = GC.CollectionCount(2);
        long totalCalls = 0;
        int fails = 0;
        long stored = 0;
        using (var calls = new StreamWriter(Path.Combine(dir, "calls.csv")))
        {
            calls.WriteLine("worker,attempt_native_ns,entry_managed_ticks,result,seq");
            for (int w = 0; w < Workers; w++)
            {
                totalCalls += states[w].Calls;
                fails += states[w].Fails;
                foreach (var p in states[w].Pairs)
                {
                    calls.WriteLine($"{w},{p[0]},{p[1]},{p[2]},{p[3]}");
                    stored++;
                }
            }
        }
        EndCall(1);
        long fixtureDelta = InteropProbe.SyncProbe.InvocationCount - fixture0;
        Console.WriteLine($"summary mode={mode}; workers={Workers}; phaseMs={phaseMs}; totalCalls={totalCalls}; storedPairs={stored}; callbackEntries={Volatile.Read(ref _cbCount) - cb0}; fixtureDelta={fixtureDelta}; resultFails={fails}; gen0={g0b}->{g0a}; gen1={g1b}->{g1a}; gen2={g2b}->{g2a}; forcedCalls={forcedCalls}; traceCount={TraceCount()}; frequency={Stopwatch.Frequency}; {System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription}");
        return (fails == 0 && fixtureDelta == totalCalls) ? 0 : 3;
    }

    static int Verify()
    {
        RegisterCallback();
        BeginCall(1);
        bool ok = true;
        int slot = MySlot();
        foreach (int seed in new[] { 7, 1000 })
        {
            int expectedMid = seed * 3 + 1;
            int expected = expectedMid * 2 + 5;
            int r = MixedGenerated.ManagedCaller.managedCaller(seed);
            Console.WriteLine($"verify seed={seed} result={r} expected={expected} attempt={GetAttemptSlot(slot)} seq={GetSeqSlot(slot)}");
            if (r != expected) ok = false;
        }
        long n = TraceCount();
        var stages = new int[n];
        for (long i = 0; i < n; i++) stages[i] = TraceStage(i);
        Console.WriteLine($"verify traceCount={n} stages={string.Join(",", stages)}");
        int[] want = { 1, 10, 11, 2, 3, 1, 10, 11, 2, 3 };
        if (n != want.Length) ok = false;
        else for (int i = 0; i < want.Length; i++) if (stages[i] != want[i]) ok = false;
        Console.WriteLine($"verify fixtureInvocations={InteropProbe.SyncProbe.InvocationCount} callbackEntries={Volatile.Read(ref _cbCount)}");
        EndCall(1);
        return ok ? 0 : 3;
    }

    static int StampCost()
    {
        const int iters = 2000000;
        const int reps = 5;
        long sink = 0;
        for (int i = 0; i < 100000; i++) { sink += Stamp(); sink += Stopwatch.GetTimestamp(); }
        Console.WriteLine("kind,rep,t0,t1,sink");
        for (int rep = 0; rep < reps; rep++)
        {
            long t0 = Stopwatch.GetTimestamp();
            for (int i = 0; i < iters; i++) sink += i;
            long t1 = Stopwatch.GetTimestamp();
            Console.WriteLine($"empty,{rep},{t0},{t1},{sink}");
            t0 = Stopwatch.GetTimestamp();
            for (int i = 0; i < iters; i++) sink += Stopwatch.GetTimestamp();
            t1 = Stopwatch.GetTimestamp();
            Console.WriteLine($"stopwatch,{rep},{t0},{t1},{sink}");
            t0 = Stopwatch.GetTimestamp();
            for (int i = 0; i < iters; i++) sink += Stamp();
            t1 = Stopwatch.GetTimestamp();
            Console.WriteLine($"stamp,{rep},{t0},{t1},{sink}");
        }
        return 0;
    }
}
