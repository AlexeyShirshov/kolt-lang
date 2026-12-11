// Workload: resource lifetime - write a temp file, read it back, checksum, delete.
using System;
using System.Diagnostics;
using System.IO;

internal static class Program
{
    private static long Run(string path)
    {
        ulong state = 987654321UL;
        var bytes = new byte[1000000];
        for (int i = 0; i < bytes.Length; i++)
        {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            bytes[i] = (byte)(state & 0xFF);
        }
        File.WriteAllBytes(path, bytes);
        byte[] read = File.ReadAllBytes(path);
        long checksum = 0;
        for (int j = 0; j < read.Length; j++)
            checksum = unchecked(checksum + read[j] * (long)(j + 1));
        File.Delete(path);
        return checksum;
    }

    private static int Main(string[] args)
    {
        string path = args.Length > 0 ? args[0] : "bench-file-resource.tmp";
        Run(path); // warmup untimed
        var watch = Stopwatch.StartNew();
        long allocBefore = GC.GetTotalAllocatedBytes(true);
        long checksum = 0;
        for (int rep = 0; rep < 5; rep++) checksum ^= Run(path);
        watch.Stop();
        long alloc = GC.GetTotalAllocatedBytes(true) - allocBefore;
        Console.WriteLine($"workload=file-resource lang=csharp checksum={checksum} elapsed_ms={watch.ElapsedMilliseconds} alloc_bytes={alloc}");
        return 0;
    }
}
