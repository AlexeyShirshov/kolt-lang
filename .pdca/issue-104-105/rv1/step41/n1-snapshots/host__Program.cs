// Step 41 managed timing host (auxiliary evidence code, not product).
// IL kernel and ordinary P/Invoke kernel perform the identical recurrence
// from issue-62 kernel.c (minus in-kernel progress stamps) over preallocated
// 4096-element buffers. No reverse callback exists in this step's timed paths.
// DllImport has no SuppressGCTransition anything: ordinary transition.
using System;
using System.Diagnostics;
using System.Runtime.InteropServices;

internal static class Program
{
    [DllImport("syncbase", EntryPoint = "batch", CallingConvention = CallingConvention.Cdecl)]
    private static extern uint NativeBatch(uint[] a, uint x, int n);

    // Allocation-free IL kernel: identical recurrence to src/kernel.ll.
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

    private static int Main(string[] args)
    {
        string mode = args.Length > 0 ? args[0] : "timing";
        var ilBuf = new uint[4096];
        var pinvBuf = new uint[4096];
        uint xIl = 0x12345678u, xPinv = 0x12345678u;
        Fill(ilBuf); Fill(pinvBuf);

        if (mode == "verify")
        {
            int[] batches = { 0, 16, 256, 4096 };
            Fill(ilBuf); xIl = 0x12345678u;
            Fill(pinvBuf); xPinv = 0x12345678u;
            foreach (int b in batches)
            {
                for (int c = 0; c < 17; ++c) xIl = IlKernel(ilBuf, xIl, b);
                for (int c = 0; c < 17; ++c) xPinv = NativeBatch(pinvBuf, xPinv, b);
            }
            Console.WriteLine($"verify-il,x={xIl},a0={ilBuf[0]},amid={ilBuf[2048]},alast={ilBuf[4095]},fnv={Fnv(ilBuf)}");
            Console.WriteLine($"verify-pinvoke,x={xPinv},a0={pinvBuf[0]},amid={pinvBuf[2048]},alast={pinvBuf[4095]},fnv={Fnv(pinvBuf)}");
            return ilBuf[0] == pinvBuf[0] && xIl == xPinv && Fnv(ilBuf) == Fnv(pinvBuf) ? 0 : 3;
        }
        if (mode != "timing") { Console.Error.WriteLine("usage: timing|verify"); return 2; }

        int[] batchArr = { 0, 16, 256, 4096 };
        int[] itersArr = { 200000, 50000, 8000, 300 };
        int[] warmArr = { 20000, 10000, 2000, 200 };
        const int reps = 31;
        Console.WriteLine($"# Stopwatch.Frequency={Stopwatch.Frequency} IsHighResolution={Stopwatch.IsHighResolution}");
        Console.WriteLine("path,batch,rep,t0,t1,iters,x,a0,amid,alast,alloc0,alloc1,gc0before,gc0after");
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
                    long gc0b = GC.CollectionCount(0);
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
                    long gc0a = GC.CollectionCount(0);
                    if (doIl)
                        Console.WriteLine($"il,{batch},{r},{t0},{t1},{iters},{xIl},{ilBuf[0]},{ilBuf[2048]},{ilBuf[4095]},{alloc0},{alloc1},{gc0b},{gc0a}");
                    else
                        Console.WriteLine($"pinvoke,{batch},{r},{t0},{t1},{iters},{xPinv},{pinvBuf[0]},{pinvBuf[2048]},{pinvBuf[4095]},{alloc0},{alloc1},{gc0b},{gc0a}");
                }
            }
        }
        return 0;
    }
}
