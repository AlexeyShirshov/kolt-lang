// Workload: generate u64 values (xorshift64), store, sort, weighted checksum.
using System;
using System.Collections.Generic;
using System.Diagnostics;

internal static class Program
{
    private static long Run()
    {
        ulong state = 0x9E3779B97F4A7C15UL;
        var values = new List<long>(2000000);
        for (int i = 0; i < 2000000; i++)
        {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            values.Add(unchecked((long)state));
        }
        values.Sort();
        long checksum = 0;
        for (int idx = 0; idx < values.Count; idx++)
            checksum = unchecked(checksum + values[idx] * (idx + 1L));
        return checksum ^ values[0] ^ values[^1];
    }

    private static int Main()
    {
        Run(); // warmup untimed
        var watch = Stopwatch.StartNew();
        long allocBefore = GC.GetTotalAllocatedBytes(true);
        long checksum = 0;
        for (int rep = 0; rep < 3; rep++) checksum ^= Run();
        watch.Stop();
        long alloc = GC.GetTotalAllocatedBytes(true) - allocBefore;
        Console.WriteLine($"workload=collections lang=csharp checksum={checksum} elapsed_ms={watch.ElapsedMilliseconds} alloc_bytes={alloc}");
        return 0;
    }
}
