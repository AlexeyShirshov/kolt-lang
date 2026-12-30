// Step 44 glue calibration (separate auxiliary program; the timed host.dll
// is unchanged). Stopwatch.GetTimestamp back-to-back pair deltas are stored
// in a preallocated array during the loop and printed only afterwards, so
// no I/O sits between the two timestamps of a pair.
using System;
using System.Diagnostics;

internal static class Program
{
    private static int Main()
    {
        const int n = 201000;
        var deltas = new long[n];
        long prev = Stopwatch.GetTimestamp();
        for (int i = 0; i < n; ++i)
        {
            long now = Stopwatch.GetTimestamp();
            deltas[i] = now - prev;
            prev = now;
        }
        Console.WriteLine($"# Stopwatch.Frequency={Stopwatch.Frequency} IsHighResolution={Stopwatch.IsHighResolution}");
        Console.WriteLine("pair_ticks");
        for (int i = 1000; i < n; ++i) Console.WriteLine(deltas[i]);
        return 0;
    }
}
