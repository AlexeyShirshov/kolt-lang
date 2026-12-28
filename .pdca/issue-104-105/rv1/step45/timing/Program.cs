// Step 45 timing host (auxiliary evidence code, not product).
// Headline paired series: IL kernel vs ordinary P/Invoke native kernel,
// identical recurrence over preallocated uint[4096] storage, identical
// inputs/workload/verified results, in one process with interleaved reps.
//   il      - IlKernel(uint[],uint,int) [MethodImpl(NoInlining)]
//   pinvoke - ordinary DllImport Cdecl (NO SuppressGCTransition anywhere
//             in this assembly) to the same LLVM `batch` kernel.
// Modes: timing <control|forced> <dir>
//   A second managed GC thread with the same helper heap and pacing runs
//   in BOTH modes (step42/43 plumbing); forced adds only
//   GC.Collect(2, Forced, blocking: true, compacting: true).
//   32 EventSource anchors bracket the whole process span into <dir>
//   (traced runs); rep rows carry main-thread alloc/gen deltas and the
//   GC thread forced-call counter before/after each rep interval.
// Modes: verify (sizes 0/16/256/4096/16384/65536, 17 calls each from one
//   reset, both paths), decode <raw.nettrace> <events.csv> (step42 export).
// No reverse callback exists in any path. Batch 0 is a call control.
using System;
using System.Diagnostics;
using System.Diagnostics.Tracing;
using System.IO;
using System.Runtime.InteropServices;
using System.Runtime.CompilerServices;
using System.Threading;
using Microsoft.Diagnostics.Tracing;

[EventSource(Name = "GC-Probe-Clock")]
sealed class Clock : EventSource
{
    internal static readonly Clock Instance = new();
    [Event(1)] public void Anchor(int id) => WriteEvent(1, id);
}

internal static class Program
{
    [DllImport("syncbase45", EntryPoint = "batch", CallingConvention = CallingConvention.Cdecl)]
    private static extern uint NativeBatch(uint[] a, uint x, int n);

    // Allocation-free IL kernel: identical recurrence to src/kernel.ll.
    [MethodImpl(MethodImplOptions.NoInlining)]
    private static uint IlKernel(uint[] a, uint x, int n)
    {
        for (int i = 0; i < n; ++i)
        {
            uint j = (uint)i & 4095u;
            x = (x ^ a[j]) * 1664525u + 1013904223u;
            a[j] = x;
        }
        return x;
    }

    private static void Fill(uint[] a)
    {
        for (uint i = 0; i < 4096; ++i)
            a[i] = unchecked(((i + 1u) * 2654435761u) ^ 0x9E3779B9u);
    }

    private static ulong Fnv(uint[] a)
    {
        ulong h = 1469598103934665603UL;
        for (int i = 0; i < 4096; ++i) { h ^= a[i]; h *= 1099511628211UL; }
        return h;
    }

    private static int ForcedCalls;

    private static int Decode(string input, string output)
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

    private static int Main(string[] args)
    {
        string mode = args.Length > 0 ? args[0] : "verify";
        if (mode == "decode") return Decode(args[1], args[2]);
        var ilBuf = new uint[4096];
        var pinvBuf = new uint[4096];
        uint xIl = 0x12345678u, xPinv = 0x12345678u;
        Fill(ilBuf); Fill(pinvBuf);

        int[] allBatches = { 0, 16, 256, 4096, 16384, 65536 };
        if (mode == "verify")
        {
            Fill(ilBuf); xIl = 0x12345678u;
            Fill(pinvBuf); xPinv = 0x12345678u;
            foreach (int b in allBatches)
            {
                for (int c = 0; c < 17; ++c) xIl = IlKernel(ilBuf, xIl, b);
                for (int c = 0; c < 17; ++c) xPinv = NativeBatch(pinvBuf, xPinv, b);
            }
            Console.WriteLine($"verify-il,x={xIl},a0={ilBuf[0]},amid={ilBuf[2048]},alast={ilBuf[4095]},fnv={Fnv(ilBuf)}");
            Console.WriteLine($"verify-pinvoke,x={xPinv},a0={pinvBuf[0]},amid={pinvBuf[2048]},alast={pinvBuf[4095]},fnv={Fnv(pinvBuf)}");
            return ilBuf[0] == pinvBuf[0] && xIl == xPinv && Fnv(ilBuf) == Fnv(pinvBuf) ? 0 : 3;
        }
        if (mode != "timing") { Console.Error.WriteLine("usage: timing <control|forced> <dir> | verify | decode <in> <out>"); return 2; }
        bool forced = args.Length > 1 && args[1] == "forced";
        string dir = args.Length > 2 ? args[2] : null;
        StreamWriter anchors = null;
        void Anchor(int id)
        {
            long lo = Stopwatch.GetTimestamp();
            Clock.Instance.Anchor(id);
            long hi = Stopwatch.GetTimestamp();
            anchors.WriteLine($"{id},{lo},{hi}");
        }
        if (dir != null)
        {
            anchors = new StreamWriter(Path.Combine(dir, "anchors.csv"));
            Clock.Instance.Anchor(-1);
            if (!Clock.Instance.IsEnabled()) throw new Exception("clock provider not enabled");
            for (int i = 0; i < 16; i++) Anchor(i);
        }
        using var ready = new ManualResetEventSlim();
        int stop = 0;
        var t = new Thread(() =>
        {
            // Same helper, allocation and pacing in control and forced;
            // only the explicit forced compacting collection differs.
            var heap = new byte[8192][];
            for (int i = 0; i < heap.Length; i++) heap[i] = new byte[256];
            ready.Set();
            while (Volatile.Read(ref stop) == 0)
            {
                Thread.Sleep(2);
                if (forced)
                {
                    GC.Collect(2, GCCollectionMode.Forced, true, true);
                    Interlocked.Increment(ref ForcedCalls);
                }
            }
            GC.KeepAlive(heap);
        });
        t.Start();
        ready.Wait();

        int[] batchArr = { 0, 16, 256, 4096, 16384, 65536 };
        int[] itersArr = { 1000000, 250000, 40000, 2000, 500, 125 };
        int[] warmArr = { 20000, 10000, 2000, 200, 50, 20 };
        const int reps = 61;
        Console.WriteLine($"# Stopwatch.Frequency={Stopwatch.Frequency} IsHighResolution={Stopwatch.IsHighResolution} mode={(forced ? "forced" : "control")}");
        Console.WriteLine("path,batch,rep,t0,t1,iters,x,a0,amid,alast,alloc0,alloc1,gc0before,gc0after,gc1before,gc1after,gc2before,gc2after,forcedBefore,forcedAfter");
        for (int bi = 0; bi < batchArr.Length; ++bi)
        {
            int batch = batchArr[bi];
            int iters = itersArr[bi];
            // Warmup (untimed, state discarded afterwards).
            for (int c = 0; c < warmArr[bi]; ++c) xIl = IlKernel(ilBuf, xIl, batch);
            for (int c = 0; c < warmArr[bi]; ++c) xPinv = NativeBatch(pinvBuf, xPinv, batch);
            // Reset is storage preparation: outside every measured interval.
            Fill(ilBuf); Fill(pinvBuf);
            xIl = 0x12345678u; xPinv = 0x12345678u;
            for (int r = 0; r < reps; ++r)
            {
                // Alternate path order per rep to cancel slow drift.
                for (int ord = 0; ord < 2; ++ord)
                {
                    bool doIl = (r % 2 == 0) == (ord == 0);
                    long alloc0 = GC.GetAllocatedBytesForCurrentThread();
                    int g0b = GC.CollectionCount(0), g1b = GC.CollectionCount(1), g2b = GC.CollectionCount(2);
                    int fb = Volatile.Read(ref ForcedCalls);
                    long t0 = Stopwatch.GetTimestamp();
                    if (doIl)
                    {
                        for (int c = 0; c < iters; ++c) xIl = IlKernel(ilBuf, xIl, batch);
                    }
                    else
                    {
                        for (int c = 0; c < iters; ++c) xPinv = NativeBatch(pinvBuf, xPinv, batch);
                    }
                    long t1 = Stopwatch.GetTimestamp();
                    long alloc1 = GC.GetAllocatedBytesForCurrentThread();
                    int g0a = GC.CollectionCount(0), g1a = GC.CollectionCount(1), g2a = GC.CollectionCount(2);
                    int fa = Volatile.Read(ref ForcedCalls);
                    if (doIl)
                        Console.WriteLine($"il,{batch},{r},{t0},{t1},{iters},{xIl},{ilBuf[0]},{ilBuf[2048]},{ilBuf[4095]},{alloc0},{alloc1},{g0b},{g0a},{g1b},{g1a},{g2b},{g2a},{fb},{fa}");
                    else
                        Console.WriteLine($"pinvoke,{batch},{r},{t0},{t1},{iters},{xPinv},{pinvBuf[0]},{pinvBuf[2048]},{pinvBuf[4095]},{alloc0},{alloc1},{g0b},{g0a},{g1b},{g1a},{g2b},{g2a},{fb},{fa}");
                }
            }
        }
        Volatile.Write(ref stop, 1);
        t.Join();
        Console.WriteLine($"# summary forcedCalls={Volatile.Read(ref ForcedCalls)}");
        if (anchors != null)
        {
            for (int i = 16; i < 32; i++) Anchor(i);
            anchors.Flush();
            anchors.Dispose();
        }
        return 0;
    }
}
