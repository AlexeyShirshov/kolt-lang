using System;
using System.IO;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

internal static unsafe class Program
{
    private const int Length = 4096;
    private static int[]? externalRoot;

    private static int Main(string[] args)
    {
        string collector = args[0];
        if (Environment.Version != new Version(10, 0, 0) || GCSettingsAreUnexpected())
            throw new InvalidOperationException("Expected .NET 10.0.0 workstation GC.");
        Console.WriteLine($"RUNTIME version={Environment.Version} pid={Environment.ProcessId}");

        // Observe the executable mapping before resolving any probe export.
        string mapping = FindExecutableMapping(collector);
        Console.WriteLine($"LOADED {mapping}");
        string framework = Path.GetDirectoryName(typeof(object).Assembly.Location)!;
        Console.WriteLine($"CORECLR {FindExecutableMapping(Path.Combine(framework, "libcoreclr.so"))}");
        Console.WriteLine($"JIT {FindExecutableMapping(Path.Combine(framework, "libclrjit.so"))}");
        Console.WriteLine($"CORELIB {typeof(object).Assembly.Location}");

        nint library = NativeLibrary.Load(collector);
        if (!NativeLibrary.TryGetExport(library, "KoltNoEscapeArm", out nint arm))
        {
            Console.Error.WriteLine("FAIL loaded collector has no NoEscape placement diagnostic");
            return 1;
        }

        var observe = (delegate* unmanaged<byte*, int, int>)NativeLibrary.GetExport(library, "KoltNoEscapeObserve");
        RunOwner((delegate* unmanaged<int>)arm, observe);
        var externalIdentity = FillExternalRoot(observe);
        Collect("external");
        int[] external = externalRoot!;
        Require(externalIdentity.TryGetTarget(out var original) && ReferenceEquals(external, original),
                "external array identity changed");
        Require(Observe(external, observe, 4) == 0, "external address is not outside NoEscape after GC");
        for (int i = 0; i < Length; ++i)
            Require(external[i] == i + 31, "incorrect externally retained contents");
        Console.WriteLine($"EXTERNAL_READ same_reference=true values={Length} first={external[0]} last={external[^1]}");
        GC.KeepAlive(external);
        externalRoot = null;
        Console.WriteLine("PASS placement, live owner collection, and separate external control");
        return 0;
    }

    private static bool GCSettingsAreUnexpected() =>
        RuntimeInformation.ProcessArchitecture != Architecture.X64 ||
        !OperatingSystem.IsLinux() ||
        System.Runtime.GCSettings.IsServerGC ||
        GC.MaxGeneration != 2;

    private static string FindExecutableMapping(string path)
    {
        foreach (string line in File.ReadLines("/proc/self/maps"))
        {
            string[] fields = line.Split(' ', 6, StringSplitOptions.RemoveEmptyEntries);
            if (fields.Length == 6 && fields[1][2] == 'x' && fields[5].TrimStart() == path)
                return line;
        }
        throw new InvalidOperationException($"Missing executable mapping: {path}");
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static void RunOwner(delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        if (arm() != 1)
            throw new InvalidOperationException("could not arm the collector");
        int[] owned = new int[Length];
        int id = Observe(owned, observe, 1);
        Require(id == 1, "received array does not match collector placement");
        var identity = new WeakReference<int[]>(owned);

        for (int i = 0; i < owned.Length; ++i)
            owned[i] = owned.Length - i;
        Console.WriteLine($"TARGET_SORT_BEGIN id={id}");
        Array.Sort<int>(owned);
        Console.WriteLine($"TARGET_SORT_RETURN id={id}");

        Collect($"target id={id}");
        Require(identity.TryGetTarget(out var original) && ReferenceEquals(owned, original),
                "owner array identity changed");
        Require(Observe(owned, observe, 2) == id, "owner array no longer matches collector placement");
        for (int i = 0; i < owned.Length; ++i)
            Require(owned[i] == i + 1, "incorrect sorted contents after GC");
        Console.WriteLine($"TARGET_OWNER_READ id={id} same_reference=true values={owned.Length} first={owned[0]} last={owned[^1]}");
        GC.KeepAlive(owned);
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static int Observe(int[] array, delegate* unmanaged<byte*, int, int> observe, int phase)
    {
        fixed (int* first = array)
            return observe((byte*)first, phase);
    }

    private static void Collect(string label)
    {
        int before = GC.CollectionCount(2);
        Console.WriteLine($"GC_BEGIN {label} gen2_count={before}");
        GC.Collect(2, GCCollectionMode.Forced, blocking: true, compacting: true);
        int after = GC.CollectionCount(2);
        Require(after > before, "no completed gen2 collection");
        Console.WriteLine($"GC_COMPLETE {label} gen2_count={after}");
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static WeakReference<int[]> FillExternalRoot(delegate* unmanaged<byte*, int, int> observe)
    {
        var array = new int[Length];
        for (int i = 0; i < array.Length; ++i)
            array[i] = i + 31;
        externalRoot = array;
        Require(Observe(array, observe, 3) == 0, "external address is not outside NoEscape");
        return new WeakReference<int[]>(array);
    }

    private static void Require(bool success, string failure)
    {
        if (!success)
            throw new InvalidOperationException(failure);
    }
}
