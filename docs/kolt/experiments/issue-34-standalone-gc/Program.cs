using System;
using System.IO;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

const int Length = 4096;
const int Cases = 32;
int[]? retained = null;

Console.WriteLine($"runtime={RuntimeInformation.FrameworkDescription}; corelib={typeof(object).Assembly.Location}; gc_path={AppContext.GetData("System.GC.Path") ?? "<unset>"}");
foreach (string line in File.ReadLines("/proc/self/maps"))
    if (line.Contains("/libcoreclr.so") || line.Contains("/libclrjit.so") ||
        line.Contains("/libclrgc.so"))
        Console.WriteLine($"mapping={line}");

for (int i = 0; i < Cases; i++) Owner(i, false);
var weak = Owner(Cases, true);
int before = GC.CollectionCount(2);
GC.Collect(2, GCCollectionMode.Forced, blocking: true);
int delta = GC.CollectionCount(2) - before;
if (delta < 1 || !weak!.TryGetTarget(out var same) || !ReferenceEquals(same, retained))
    throw new InvalidOperationException("The externally rooted array did not survive a gen2 collection.");
ReadSorted(same);
Console.WriteLine($"external_read=sorted_same_array; gen2_delta={delta}");
Console.WriteLine($"cases={Cases + 1}; length={Length}");

[MethodImpl(MethodImplOptions.NoInlining)]
WeakReference<int[]>? Owner(int number, bool escape)
{
    var numbers = new int[Length];
    for (int i = 0; i < Length; i++) numbers[i] = Length - 1 - i;
    var original = numbers;
    Console.WriteLine($"case={number}; type={numbers.GetType()}; event=sort_call");
    Array.Sort<int>(numbers);
    Console.WriteLine($"case={number}; event=sort_return");
    if (numbers.GetType() != typeof(int[]) || !ReferenceEquals(original, numbers))
        throw new InvalidOperationException("Array type or identity changed.");
    ReadSorted(numbers);
    Console.WriteLine($"case={number}; event=owner_read; sorted=true; same_array=true");
    if (escape)
    {
        retained = numbers;
        Console.WriteLine($"case={number}; event=external_root");
    }
    // Return ends the owner scope; it does not release storage.
    return escape ? new WeakReference<int[]>(numbers) : null;
}

static void ReadSorted(int[] numbers)
{
    for (int i = 0; i < Length; i++)
        if (numbers[i] != i) throw new InvalidOperationException($"Unsorted at index {i}.");
}
