// Workload: allocation churn - many small discarded byte arrays.
using System;
using System.Diagnostics;

internal static class Program
{
    private static long Run()
    {
        ulong state = 123456789UL;
        long checksum = 0;
        for (int i = 0; i < 5000000; i++)
        {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            var buf = new byte[64];
            buf[0] = (byte)(state & 0xFF);
            buf[63] = (byte)((state >> 32) & 0xFF);
            if (i % 100000 == 0) checksum += buf[0] + buf[63];
        }
        return checksum;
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
        Console.WriteLine($"workload=alloc-churn lang=csharp checksum={checksum} elapsed_ms={watch.ElapsedMilliseconds} alloc_bytes={alloc}");
        return 0;
    }
}
