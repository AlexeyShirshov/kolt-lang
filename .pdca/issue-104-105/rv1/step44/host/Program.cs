// Step 44 managed timing host (auxiliary evidence code, not product).
// Measured path: ordinary P/Invoke (DllImport Cdecl, NO SuppressGCTransition
// anywhere on NativeBatch) to the LLVM kernel `batch` over a preallocated
// 4096-element buffer; each call is one managed->native->managed round trip
// returning by the normal path. No reverse callback exists in any timed path.
// Control paths in the same process, same loop shape and signature:
//   pinvsupp  - diagnostic only: same kernel via SuppressGCTransition
//               P/Invoke (separates the GC-transition component from the
//               stub/pinning component; never the measured path);
//   mempty    - noinline managed empty call with the identical signature
//               (uint[], uint, int) -> uint returning x unchanged: measures
//               the managed caller loop + managed call with zero kernel work.
// Native-only control (src/control.c, same kernel.o plus empty_batch) is a
// separate process; see observation-step44.md for the algebra.
using System;
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

internal static class Program
{
    [DllImport("syncbase44", EntryPoint = "batch", CallingConvention = CallingConvention.Cdecl)]
    private static extern uint NativeBatch(uint[] a, uint x, int n);

    [SuppressGCTransition]
    [DllImport("syncbase44", EntryPoint = "batch", CallingConvention = CallingConvention.Cdecl)]
    private static extern uint NativeBatchSuppress(uint[] a, uint x, int n);

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static uint ManagedEmpty(uint[] a, uint x, int n)
    {
        _ = a;
        _ = n;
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

    // Calibration: Stopwatch.GetTimestamp pair cost. Each row is one
    // back-to-back pair delta in ticks (Frequency printed in header).
    private static int Calibration()
    {
        Console.WriteLine($"# Stopwatch.Frequency={Stopwatch.Frequency} IsHighResolution={Stopwatch.IsHighResolution}");
        Console.WriteLine("pair_ticks");
        long prev = Stopwatch.GetTimestamp();
        long acc = 0;
        for (int i = 0; i < 201000; ++i)
        {
            long now = Stopwatch.GetTimestamp();
            long d = now - prev;
            acc += d;
            if (i >= 1000) Console.WriteLine(d);
            prev = now;
        }
        Console.WriteLine($"# acc_{acc}");
        return 0;
    }

    private static int Main(string[] args)
    {
        string mode = args.Length > 0 ? args[0] : "timing";
        if (mode == "calibration") return Calibration();
        var pinvBuf = new uint[4096];
        var suppBuf = new uint[4096];
        var emptyBuf = new uint[4096];
        uint xPinv = 0x12345678u, xSupp = 0x12345678u, xEmpty = 0x12345678u;
        Fill(pinvBuf); Fill(suppBuf); Fill(emptyBuf);

        if (mode == "verify")
        {
            int[] batches = { 0, 16, 256 };
            Fill(pinvBuf); xPinv = 0x12345678u;
            Fill(suppBuf); xSupp = 0x12345678u;
            foreach (int b in batches)
            {
                for (int c = 0; c < 17; ++c) xPinv = NativeBatch(pinvBuf, xPinv, b);
                for (int c = 0; c < 17; ++c) xSupp = NativeBatchSuppress(suppBuf, xSupp, b);
            }
            Console.WriteLine($"verify-pinvoke,x={xPinv},a0={pinvBuf[0]},amid={pinvBuf[2048]},alast={pinvBuf[4095]},fnv={Fnv(pinvBuf)}");
            Console.WriteLine($"verify-pinvokeys,x={xSupp},a0={suppBuf[0]},amid={suppBuf[2048]},alast={suppBuf[4095]},fnv={Fnv(suppBuf)}");
            uint xe = 0x12345678u;
            for (int c = 0; c < 1000; ++c) xe = ManagedEmpty(emptyBuf, xe, 256);
            Console.WriteLine($"verify-managedempty,x={xe}");
            bool ok = xPinv == xSupp && pinvBuf[0] == suppBuf[0]
                   && Fnv(pinvBuf) == Fnv(suppBuf) && xe == 0x12345678u;
            return ok ? 0 : 3;
        }
        if (mode != "timing") { Console.Error.WriteLine("usage: timing|verify|calibration"); return 2; }

        int[] batchArr = { 0, 16, 256 };
        int[] itersArr = { 200000, 50000, 8000 };
        int[] warmArr = { 20000, 10000, 2000 };
        const int reps = 61;
        Console.WriteLine($"# Stopwatch.Frequency={Stopwatch.Frequency} IsHighResolution={Stopwatch.IsHighResolution}");
        Console.WriteLine("path,batch,rep,t0,t1,iters,x,a0,amid,alast,alloc0,alloc1,gc0before,gc0after,gc1before,gc1after,gc2before,gc2after");
        for (int bi = 0; bi < batchArr.Length; ++bi)
        {
            int batch = batchArr[bi];
            int iters = itersArr[bi];
            // Warmup (untimed, state discarded afterwards).
            for (int c = 0; c < warmArr[bi]; ++c) xPinv = NativeBatch(pinvBuf, xPinv, batch);
            for (int c = 0; c < warmArr[bi]; ++c) xSupp = NativeBatchSuppress(suppBuf, xSupp, batch);
            for (int c = 0; c < warmArr[bi]; ++c) xEmpty = ManagedEmpty(emptyBuf, xEmpty, batch);
            // Reset is storage preparation: outside every measured interval.
            Fill(pinvBuf); Fill(suppBuf); Fill(emptyBuf);
            xPinv = 0x12345678u; xSupp = 0x12345678u; xEmpty = 0x12345678u;
            for (int r = 0; r < reps; ++r)
            {
                // Rotate path order per rep to cancel slow drift.
                for (int ord = 0; ord < 3; ++ord)
                {
                    int which = (ord + r) % 3; // 0=pinvoke 1=pinvsupp 2=mempty
                    long alloc0 = GC.GetAllocatedBytesForCurrentThread();
                    int g0b = GC.CollectionCount(0), g1b = GC.CollectionCount(1), g2b = GC.CollectionCount(2);
                    long t0 = Stopwatch.GetTimestamp();
                    if (which == 0)
                    {
                        for (int c = 0; c < iters; ++c) xPinv = NativeBatch(pinvBuf, xPinv, batch);
                    }
                    else if (which == 1)
                    {
                        for (int c = 0; c < iters; ++c) xSupp = NativeBatchSuppress(suppBuf, xSupp, batch);
                    }
                    else
                    {
                        for (int c = 0; c < iters; ++c) xEmpty = ManagedEmpty(emptyBuf, xEmpty, batch);
                    }
                    long t1 = Stopwatch.GetTimestamp();
                    long alloc1 = GC.GetAllocatedBytesForCurrentThread();
                    int g0a = GC.CollectionCount(0), g1a = GC.CollectionCount(1), g2a = GC.CollectionCount(2);
                    if (which == 0)
                        Console.WriteLine($"pinvoke,{batch},{r},{t0},{t1},{iters},{xPinv},{pinvBuf[0]},{pinvBuf[2048]},{pinvBuf[4095]},{alloc0},{alloc1},{g0b},{g0a},{g1b},{g1a},{g2b},{g2a}");
                    else if (which == 1)
                        Console.WriteLine($"pinvsupp,{batch},{r},{t0},{t1},{iters},{xSupp},{suppBuf[0]},{suppBuf[2048]},{suppBuf[4095]},{alloc0},{alloc1},{g0b},{g0a},{g1b},{g1a},{g2b},{g2a}");
                    else
                        Console.WriteLine($"mempty,{batch},{r},{t0},{t1},{iters},{xEmpty},{emptyBuf[0]},{emptyBuf[2048]},{emptyBuf[4095]},{alloc0},{alloc1},{g0b},{g0a},{g1b},{g1a},{g2b},{g2a}");
                }
            }
        }
        return 0;
    }
}
