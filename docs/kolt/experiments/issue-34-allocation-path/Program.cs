using System;
using System.IO;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

internal static class Program
{
    private const int Length = 4096;

    [DllImport("allocation_probe", EntryPoint = "allocation_probe_marker")]
    private static extern unsafe void Mark(int stage, int* elements);

    private static unsafe void Main()
    {
        Console.WriteLine($"dll={typeof(Program).Assembly.Location}; corelib={typeof(object).Assembly.Location}; gc_path={AppContext.GetData("System.GC.Path")}");
        foreach (string line in File.ReadLines("/proc/self/maps"))
            if (line.Contains("/libcoreclr.so") || line.Contains("/libclrjit.so") || line.Contains("/libclrgc.so"))
                Console.WriteLine($"mapping={line}");

        int[] retained = new int[Length];
        retained[0] = -123;
        var weak = new WeakReference<int[]>(retained);
        fixed (int* elements = retained)
            Mark(10, elements);

        Target(retained);
        Mark(6, null);

        int before = GC.CollectionCount(2);
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        int delta = GC.CollectionCount(2) - before;
        if (delta < 1 || !weak.TryGetTarget(out var same) ||
            !ReferenceEquals(retained, same) || same[0] != -123)
            throw new InvalidOperationException("Retained control did not survive gen2.");
        fixed (int* elements = same)
            Mark(11, elements);
        Console.WriteLine($"control_read=true; value={same[0]}; same_array=true; gen2_delta={delta}");
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static unsafe void Target(int[] retained)
    {
        Mark(1, null);
        int[] numbers = new int[Length];
        fixed (int* elements = numbers)
        {
            Mark(2, elements);
            if (ReferenceEquals(numbers, retained))
                throw new InvalidOperationException("Target and control alias.");
            for (int i = 0; i < Length; i++)
                numbers[i] = Length - 1 - i;
            Mark(3, elements);
            Array.Sort<int>(numbers);
            Mark(4, elements);
            for (int i = 0; i < Length; i++)
                if (numbers[i] != i)
                    throw new InvalidOperationException($"Unsorted at index {i}.");
            Mark(5, elements);
        }
        // Returning ends the owner scope, without releasing the array.
    }
}
