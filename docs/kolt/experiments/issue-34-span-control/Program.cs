using System;
using System.Diagnostics;
using System.Globalization;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

internal static unsafe partial class Program
{
    private const int Count = 4096;
    private const int LeftGuard = 135792468;
    private const int RightGuard = -975318642;
    private static nuint accessed;
    private static int accessedCount;

    [LibraryImport("spancontrol")] private static partial int* allocate(int count);
    [LibraryImport("spancontrol")] private static partial void release(int* owner);
    [LibraryImport("spancontrol")]
    private static partial int visit(int* data, int count, delegate* unmanaged[Cdecl]<int*, int, int> callback);
    [LibraryImport("spancontrol")]
    private static partial delegate* unmanaged[Cdecl]<int*, int, int> baseline();
    [LibraryImport("spancontrol")]
    private static partial int batch(int* data, int count, delegate* unmanaged[Cdecl]<int*, int, int> callback,
        int iterations, long* sum);

    private static void Main()
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        Console.WriteLine($"runtime={RuntimeInformation.FrameworkDescription} os={RuntimeInformation.OSDescription} " +
            $"arch={RuntimeInformation.ProcessArchitecture} clock_hz={Stopwatch.Frequency} " +
            $"high_resolution={Stopwatch.IsHighResolution} tiering={Environment.GetEnvironmentVariable("DOTNET_TieredCompilation")}");

        RunSort(false, 1, true);
        RunSort(true, 1, true);
        RunSort(false, 32, false);
        RunSort(true, 32, false);
        RunTransitions();
        for (int i = 0; i < 9; ++i)
        {
            bool reverse = (i & 1) != 0;
            double first = RunSort(reverse, 128, false);
            double second = RunSort(!reverse, 128, false);
            Console.WriteLine($"sort sample={i + 1} ops_per_mode=128 direct_ns={(reverse ? second : first):F2} " +
                $"callback_ns={(reverse ? first : second):F2}");
        }
    }

    private static int Value(int bucket) => bucket switch { 0 => int.MinValue, 127 => int.MaxValue, _ => bucket - 64 };

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static int Sort(int* data, int count)
    {
        var span = new Span<int>(data, count);
        fixed (int* actual = span)
            accessed = (nuint)actual;
        accessedCount = span.Length;
        MemoryExtensions.Sort<int>(span);
        return count;
    }

    [UnmanagedCallersOnly(CallConvs = [typeof(CallConvCdecl)])]
    private static int SortCallback(int* data, int count) => Sort(data, count);

    private static double RunSort(bool callback, int repetitions, bool report)
    {
        string mode = callback ? "callback" : "direct";
        int* owner = allocate(Count + 2);
        if (owner == null)
            throw new OutOfMemoryException();
        int* data = owner + 1;
        nuint address = (nuint)data;
        nuint end = (nuint)(data + Count);
        long elapsed = 0;
        try
        {
            owner[0] = LeftGuard;
            data[Count] = RightGuard;
            for (int run = 0; run < repetitions; ++run)
            {
                for (int i = 0; i < Count; ++i)
                    data[i] = Value((i * 73 + 19) % 128);
                for (int i = 0; i < Count; ++i)
                    if (data[i] != Value((i * 73 + 19) % 128))
                        throw new InvalidOperationException($"{mode}: input slot {i}");
                accessed = 0;
                accessedCount = 0;
                long start = Stopwatch.GetTimestamp();
                int done = callback ? visit(data, Count, &SortCallback) : Sort(data, Count);
                elapsed += Stopwatch.GetTimestamp() - start;
                if (done != Count || accessed != address || accessedCount != Count)
                    throw new InvalidOperationException($"{mode}: buffer identity");
                if (owner[0] != LeftGuard || data[Count] != RightGuard)
                    throw new InvalidOperationException($"{mode}: boundary guards");
                for (int i = 0; i < Count; ++i)
                    if (data[i] != Value(i / (Count / 128)))
                        throw new InvalidOperationException($"{mode}: sorted slot {i}");
            }
        }
        finally
        {
            release(owner);
        }
        if (report)
            Console.WriteLine($"case mode={mode} n={Count} start=0x{address:x} end_exclusive=0x{end:x} " +
                $"span=0x{accessed:x} span_n={accessedCount} input=73i+19_mod128 guards=ok verified={Count} released=yes");
        return Ns(elapsed, repetitions);
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static int Probe(int* data, int count)
    {
        var span = new Span<int>(data, count);
        return span.Length + (span[0] & 1);
    }

    [UnmanagedCallersOnly(CallConvs = [typeof(CallConvCdecl)])]
    private static int ProbeCallback(int* data, int count) => Probe(data, count);

    private static void RunTransitions()
    {
        int* data = allocate(Count);
        if (data == null)
            throw new OutOfMemoryException();
        try
        {
            data[0] = -3;
            var native = baseline();
            for (int sample = -3; sample < 9; ++sample)
            {
                int operations = sample < 0 ? 100_000 : 1_000_000;
                int completed = 0;
                long directTicks = 0, callbackTicks = 0, nativeTicks = 0;
                for (int slot = 0; slot < 3; ++slot)
                {
                    int lane = (sample + 3 + slot) % 3;
                    long sum = 0;
                    int done = 0;
                    long start = Stopwatch.GetTimestamp();
                    if (lane == 0)
                        for (; done < operations; ++done)
                            sum += Probe(data, Count);
                    else
                        done = batch(data, Count, lane == 1 ? &ProbeCallback : native, operations, &sum);
                    long ticks = Stopwatch.GetTimestamp() - start;
                    Require(done == operations && sum == (long)operations * (Count + 1), $"transition lane {lane}");
                    switch (lane)
                    {
                        case 0: directTicks = ticks; break;
                        case 1: callbackTicks = ticks; completed = done; break;
                        case 2: nativeTicks = ticks; break;
                    }
                }
                if (sample >= 0)
                    Console.WriteLine($"sample transition={sample + 1} ops={completed} " +
                        $"direct_ticks={directTicks} callback_ticks={callbackTicks} native_ticks={nativeTicks} " +
                        $"direct_ns={Ns(directTicks, completed):F3} callback_ns={Ns(callbackTicks, completed):F3} " +
                        $"native_ns={Ns(nativeTicks, completed):F3} incremental_ns={Ns(callbackTicks - nativeTicks, completed):F3}");
            }
        }
        finally
        {
            release(data);
        }
    }

    private static double Ns(long ticks, int operations) => ticks * (1e9 / Stopwatch.Frequency) / operations;

    private static void Require(bool condition, string context)
    {
        if (!condition)
            throw new InvalidOperationException(context);
    }
}
