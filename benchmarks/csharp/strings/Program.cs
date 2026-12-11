// Workload: build a large string by appending formatted numbers, then scan it.
using System;
using System.Diagnostics;
using System.Text;

internal static class Program
{
    private static long Run()
    {
        var sb = new StringBuilder();
        for (int i = 0; i < 200000; i++)
        {
            sb.Append(i);
            sb.Append(',');
        }
        string s = sb.ToString();
        long checksum = 0;
        for (int idx = 0; idx < s.Length; idx++)
            checksum = unchecked(checksum + s[idx] * (long)(idx + 1));
        return checksum ^ s.Length;
    }

    private static int Main()
    {
        Run(); // warmup untimed
        var watch = Stopwatch.StartNew();
        long allocBefore = GC.GetTotalAllocatedBytes(true);
        long checksum = 0;
        for (int rep = 0; rep < 5; rep++) checksum ^= Run();
        watch.Stop();
        long alloc = GC.GetTotalAllocatedBytes(true) - allocBefore;
        Console.WriteLine($"workload=strings lang=csharp checksum={checksum} elapsed_ms={watch.ElapsedMilliseconds} alloc_bytes={alloc}");
        return 0;
    }
}
