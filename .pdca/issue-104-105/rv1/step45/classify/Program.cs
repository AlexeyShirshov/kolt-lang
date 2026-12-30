// Step 45 classification host (auxiliary evidence code; adapted from accepted Step 42 host).
// Per-batch start/end stamps + in-kernel progress marks per traced process
// (one impl, one mode, one batch size n, count batches) for pause-overlap
// classification; headline timing is the separate timing/ host subseries.
// Modes:
//   run <managed|native> <control|forced> <n> <count> <dir>
//       One traced process: identical workload over preallocated unmanaged
//       storage, in-kernel progress marks every 256 iterations into
//       preallocated storage, EventSource anchors + native/managed clock
//       calibration brackets, second managed thread with the same helper
//       heap and pacing in control and forced (forced adds
//       GC.Collect(2, Forced, blocking: true, compacting: true)).
//       Writes points.bin/anchors.csv/clocks.csv into <dir> after the
//       measured loop; prints one summary line with final x/hash, the
//       main thread allocation delta and gen0/1/2 counts around the loop.
//   verify
//       managed/native/stamped/native-unstamped equivalence on the same
//       reset workload (x and full-buffer hash must match per n).
//   stampcost
//       stamped vs unstamped (p == NULL) throughput, both kernels, no GC
//       thread; resets buffer and x before every timed block.
//   decode <raw.nettrace> <events.csv>
//       EventPipe export: CLR GC/* events + GC-Probe-Clock anchors with
//       TimeStampRelativeMSec (event timestamps, not delivery times).
// Native entry is ordinary P/Invoke without SuppressGCTransition.
using System;
using System.Diagnostics;
using System.Diagnostics.Tracing;
using System.IO;
using System.Runtime;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Threading;
using Microsoft.Diagnostics.Tracing;

[EventSource(Name = "GC-Probe-Clock")]
sealed class Clock : EventSource
{
    internal static readonly Clock Instance = new();
    [Event(1)] public void Anchor(int id) => WriteEvent(1, id);
}

unsafe static class Program
{
    [DllImport("gcprog45")] static extern long stamp();
    [DllImport("gcprog45", EntryPoint = "batch", CallingConvention = CallingConvention.Cdecl)]
    static extern uint NativeBatch(uint* a, uint x, int n, long* p);

    [MethodImpl(MethodImplOptions.NoInlining)]
    static uint ManagedKernel(uint* a, uint x, int n, long* p)
    {
        for (int i = 0; i < n; i++)
        {
            int j = i & 4095;
            x = unchecked((x ^ a[j]) * 1664525u + 1013904223u);
            a[j] = x;
            if ((i & 255) == 255 && p != null) *p++ = Stopwatch.GetTimestamp();
        }
        if (p != null) *p = Stopwatch.GetTimestamp();
        return x;
    }

    static void Reset(uint* a) { for (int j = 0; j < 4096; j++) a[j] = (uint)j + 17; }

    static ulong BufferHash(uint* a)
    {
        ulong hash = 0;
        for (int i = 0; i < 4096; i++) hash = unchecked(hash * 31 + a[i]);
        return hash;
    }

    static int Main(string[] args)
    {
        if (args.Length > 0 && args[0] == "decode") return Decode(args[1], args[2]);
        if (args.Length > 0 && args[0] == "verify") return Verify();
        if (args.Length > 0 && args[0] == "stampcost") return StampCost(int.Parse(args[1]));
        if (args.Length > 0 && args[0] == "run") return Run(args[1], args[2], int.Parse(args[3]), int.Parse(args[4]), args[5]);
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

    static int Run(string impl, string mode, int n, int count, string dir)
    {
        bool native = impl == "native";
        bool forced = mode == "forced";
        int stride = n / 256 + 1;
        uint* a = (uint*)NativeMemory.Alloc(4096 * 4);
        long* points = (long*)NativeMemory.AllocZeroed((nuint)((long)count * stride * 8));
        var starts = new long[count];
        var ends = new long[count];
        // Warm the executed implementation and the 16 KiB working set.
        long* warm = stackalloc long[17];
        for (int i = 0; i < 128; i++)
        {
            Reset(a);
            uint r = native ? NativeBatch(a, 1, 4096, warm) : ManagedKernel(a, 1, 4096, warm);
            if (r == 0) throw new Exception("warmup result zero");
        }
        Reset(a);
        // Touch observation-storage pages before the measured loop
        // (storage preparation, outside every measured interval).
        for (long i = 0; i < (long)count * stride; i += 512) points[i] = 0;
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
                long lo = Stopwatch.GetTimestamp(), c = stamp(), hi = Stopwatch.GetTimestamp();
                clocks.WriteLine($"{phase},{lo},{c},{hi}");
            }
        }
        using var ready = new ManualResetEventSlim();
        int stop = 0;
        int forcedCalls = 0;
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
                    forcedCalls++;
                }
            }
            GC.KeepAlive(heap);
        });
        t.Start();
        ready.Wait();
        Calibrate(0);
        uint x = 1;
        int g0b = GC.CollectionCount(0), g1b = GC.CollectionCount(1), g2b = GC.CollectionCount(2);
        long allocated0 = GC.GetAllocatedBytesForCurrentThread();
        if (native)
        {
            for (int b = 0; b < count; b++)
            {
                starts[b] = Stopwatch.GetTimestamp();
                x = NativeBatch(a, x, n, points + (long)b * stride);
                ends[b] = Stopwatch.GetTimestamp();
            }
        }
        else
        {
            for (int b = 0; b < count; b++)
            {
                starts[b] = Stopwatch.GetTimestamp();
                x = ManagedKernel(a, x, n, points + (long)b * stride);
                ends[b] = Stopwatch.GetTimestamp();
            }
        }
        long allocated = GC.GetAllocatedBytesForCurrentThread() - allocated0;
        int g0a = GC.CollectionCount(0), g1a = GC.CollectionCount(1), g2a = GC.CollectionCount(2);
        Volatile.Write(ref stop, 1);
        t.Join();
        Calibrate(1);
        for (int i = 16; i < 32; i++) Anchor(i);
        anchors.Flush();
        clocks.Flush();
        ulong hash = BufferHash(a);
        Console.WriteLine($"{RuntimeInformation.FrameworkDescription}; {RuntimeInformation.OSDescription}; server={GCSettings.IsServerGC}; latency={GCSettings.LatencyMode}; frequency={Stopwatch.Frequency}; x={x}; buffer={hash}; allocated={allocated}; gen0={g0b}->{g0a}; gen1={g1b}->{g1a}; gen2={g2b}->{g2a}; forcedCalls={forcedCalls}");
        using (var output = new BinaryWriter(File.Create(Path.Combine(dir, "points.bin"))))
        {
            for (int b = 0; b < count; b++)
            {
                output.Write(starts[b]);
                output.Write(ends[b]);
                for (int i = 0; i < stride; i++) output.Write(points[(long)b * stride + i]);
            }
        }
        NativeMemory.Free(a);
        NativeMemory.Free(points);
        return 0;
    }

    static int Verify()
    {
        bool ok = true;
        uint* a = (uint*)NativeMemory.Alloc(4096 * 4);
        foreach (int n in new[] { 0, 16, 256, 4096, 16384, 65536 })
        {
            int stride = n / 256 + 1;
            long* stamps = (long*)NativeMemory.AllocZeroed((nuint)(stride * 8));
            string[] names = { "managed", "native", "native-unstamped" };
            uint[] xs = new uint[3];
            ulong[] hashes = new ulong[3];
            for (int v = 0; v < 3; v++)
            {
                Reset(a);
                uint x = 1;
                for (int c = 0; c < 3; c++)
                {
                    long* p = v == 2 ? null : stamps;
                    x = v == 0 ? ManagedKernel(a, x, n, p) : NativeBatch(a, x, n, p);
                }
                xs[v] = x;
                hashes[v] = BufferHash(a);
                long marks = 0;
                if (v != 2)
                {
                    for (int i = 0; i < stride; i++) if (stamps[i] != 0) marks++;
                }
                Console.WriteLine($"verify,{names[v]},n={n},x={x},buffer={hashes[v]},marks={marks},expectedMarksPerCall={stride}");
            }
            NativeMemory.Free(stamps);
            if (!(xs[0] == xs[1] && xs[1] == xs[2] && hashes[0] == hashes[1] && hashes[1] == hashes[2]))
            {
                ok = false;
                Console.WriteLine($"verify-MISMATCH,n={n}");
            }
        }
        NativeMemory.Free(a);
        return ok ? 0 : 3;
    }

    static int StampCost(int n)
    {
        int stride = n / 256 + 1;
        int blockBatches = Math.Max(1, 2000000 / n);
        const int reps = 9;
        uint* a = (uint*)NativeMemory.Alloc(4096 * 4);
        long* stamps = (long*)NativeMemory.AllocZeroed((nuint)(stride * 8));
        long* warm = stackalloc long[17];
        for (int i = 0; i < 32; i++)
        {
            Reset(a);
            NativeBatch(a, 1, 4096, warm);
            Reset(a);
            ManagedKernel(a, 1, 4096, warm);
        }
        Console.WriteLine($"# stampcost n={n} blockBatches={blockBatches} reps={reps}");
        Console.WriteLine("impl,stamped,rep,t0,t1,x,buffer");
        for (int rep = 0; rep < reps; rep++)
        {
            // Alternate stamped-first order by rep parity.
            for (int ord = 0; ord < 4; ord++)
            {
                int slot = (ord + rep) % 4; // 0 managed-stamped 1 managed-unstamped 2 native-stamped 3 native-unstamped, rotated
                bool isNative = slot >= 2;
                bool stamped = slot % 2 == 0;
                Reset(a);
                uint x = 1;
                long t0 = Stopwatch.GetTimestamp();
                for (int b = 0; b < blockBatches; b++)
                {
                    long* p = stamped ? stamps : null;
                    x = isNative ? NativeBatch(a, x, n, p) : ManagedKernel(a, x, n, p);
                }
                long t1 = Stopwatch.GetTimestamp();
                Console.WriteLine($"{(isNative ? "native" : "managed")},{(stamped ? 1 : 0)},{rep},{t0},{t1},{x},{BufferHash(a)}");
            }
        }
        NativeMemory.Free(stamps);
        NativeMemory.Free(a);
        return 0;
    }
}
