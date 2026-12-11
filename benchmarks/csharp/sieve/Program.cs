// Workload: sieve of Eratosthenes, prime counting. Deterministic integer checksum.
using System;
using System.Diagnostics;

internal static class Program
{
    private static long Sieve(int n)
    {
        var composite = new bool[n + 1];
        long count = 0, last = 0;
        for (int i = 2; i <= n; i++)
        {
            if (!composite[i])
            {
                count++;
                last = i;
                if ((long)i * i <= n)
                    for (int j = i * i; j <= n; j += i) composite[j] = true;
            }
        }
        return count * 1000003L + last;
    }

    private static int Main()
    {
        Sieve(100000); // warmup untimed
        var watch = Stopwatch.StartNew();
        long allocBefore = GC.GetTotalAllocatedBytes(true);
        long checksum = 0;
        for (int rep = 0; rep < 5; rep++) checksum ^= Sieve(5000000);
        watch.Stop();
        long alloc = GC.GetTotalAllocatedBytes(true) - allocBefore;
        Console.WriteLine($"workload=sieve lang=csharp checksum={checksum} elapsed_ms={watch.ElapsedMilliseconds} alloc_bytes={alloc}");
        return 0;
    }
}
