using System;
using System.IO;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

// Step-2 dedicated-region probes (issue-132). Modelled on
// docs/kolt/experiments/issue-34-noescape-placement-inproc/Program.cs:
// the placement collector arms (thread-local, one-shot) routing of the next
// exact-size (16408-byte, flags=0) allocation into a fresh POH segment
// flagged 4096, and KoltNoEscapeObserve phases 1..2 verify the payload
// address before/after a completed blocking gen2 collection.
// This program never reuses a region object for a new logical lifetime and
// makes no performance claim. Variants (one process each, collector state
// is thread-local and one-shot):
//   a-holder        region array reachable only via a static holder field
//   a-array         region array reachable only via a static object[] element
//   b-interior      ref int element held (with the array) across forced Gen2
//   b2-interior-only supplementary: strong array ref dropped, interior ref only
//   c-card          holder promoted to gen2 first, then holder->region edge
// For a-*/c-* the rooted survival check is followed by dropping every root
// and two forced Gen2 collections to test collectibility (WeakReference).
internal static unsafe class Program
{
    private const int Length = 4096;

    private sealed class Holder
    {
        public int[]? Field;
    }

    private static Holder? s_holder;
    private static object[]? s_box;

    private static int Main(string[] args)
    {
        string collector = args[0];
        string variant = args[1];
        try
        {
            if (Environment.Version != new Version(10, 0, 0) || GCSettingsAreUnexpected())
                throw new InvalidOperationException("Expected .NET 10.0.0 workstation GC.");
            Console.WriteLine($"RUNTIME version={Environment.Version} pid={Environment.ProcessId} variant={variant}");

            string mapping = FindExecutableMapping(collector);
            Console.WriteLine($"LOADED {mapping}");
            string framework = Path.GetDirectoryName(typeof(object).Assembly.Location)!;
            Console.WriteLine($"CORECLR {FindExecutableMapping(Path.Combine(framework, "libcoreclr.so"))}");
            Console.WriteLine($"JIT {FindExecutableMapping(Path.Combine(framework, "libclrjit.so"))}");
            Console.WriteLine($"CORELIB {typeof(object).Assembly.Location}");

            nint library = NativeLibrary.Load(collector);
            if (!NativeLibrary.TryGetExport(library, "KoltNoEscapeArm", out nint armPtr))
            {
                Console.Error.WriteLine("FAIL loaded collector has no NoEscape placement diagnostic");
                return 1;
            }
            var arm = (delegate* unmanaged<int>)armPtr;
            var observe = (delegate* unmanaged<byte*, int, int>)NativeLibrary.GetExport(library, "KoltNoEscapeObserve");

            Console.WriteLine($"VARIANT_START variant={variant}");
            bool ok = variant switch
            {
                "a-holder" => RunAHolder(arm, observe),
                "a-array" => RunAArray(arm, observe),
                "b-interior" => RunBInterior(arm, observe),
                "b2-interior-only" => RunB2InteriorOnly(arm, observe),
                "c-card" => RunCCard(arm, observe),
                _ => throw new InvalidOperationException($"unknown variant {variant}"),
            };
            Console.WriteLine(ok
                ? $"PASS variant={variant}"
                : $"FAIL variant={variant} (see FAIL_* / survival markers above)");
            return ok ? 0 : 1;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"FAIL variant={variant} exception={ex.GetType().Name}: {ex.Message}");
            Console.Error.WriteLine(ex.ToString());
            return 1;
        }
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

    // ---- variant a: holder field / object[] element --------------------------

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static WeakReference<int[]> AllocateRegionIntoHolder(
        delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        // Holder must already exist (ordinary allocation, before arming).
        Holder holder = s_holder!;
        if (arm() != 1)
            throw new InvalidOperationException("could not arm the collector");
        int[] owned = new int[Length];
        int id = Observe(owned, observe, 1);
        Require(id == 1, "region array does not match collector placement (phase1)");
        var identity = new WeakReference<int[]>(owned);
        for (int i = 0; i < owned.Length; ++i)
            owned[i] = i + 7;
        holder.Field = owned;
        GC.KeepAlive(owned);
        return identity;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static WeakReference<int[]> AllocateRegionIntoBox(
        delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        object[] box = s_box!;
        if (arm() != 1)
            throw new InvalidOperationException("could not arm the collector");
        int[] owned = new int[Length];
        int id = Observe(owned, observe, 1);
        Require(id == 1, "region array does not match collector placement (phase1)");
        var identity = new WeakReference<int[]>(owned);
        for (int i = 0; i < owned.Length; ++i)
            owned[i] = i + 7;
        box[0] = owned;
        GC.KeepAlive(owned);
        return identity;
    }

    // Verification/drop/check helpers are separate NoInlining frames so that
    // no strong local (e.g. a TryGetTarget 'original' declared in the caller
    // frame, whose scope extends to the end of that frame's block) can root
    // the region array across the dropped-root collections. Draft-1 of this
    // probe did the survival check in the caller frame and then reported
    // weak_alive_after_drop=True for a-*/c-* (preserved under draft1/ logs);
    // this frame isolation is the corrective hypothesis tested by the rerun.
    [MethodImpl(MethodImplOptions.NoInlining)]
    private static bool VerifySurvivedHolder(string variant, WeakReference<int[]> identity,
        delegate* unmanaged<byte*, int, int> observe)
    {
        int[]? rooted = s_holder!.Field;
        bool alive = rooted is not null;
        bool same = alive && identity.TryGetTarget(out var original) && ReferenceEquals(rooted, original);
        int phase2 = alive ? Observe(rooted!, observe, 2) : -99;
        bool values = alive && Verify(rooted!, 7);
        Console.WriteLine($"SURVIVED variant={variant} rooted_alive={alive} same_reference={same} phase2_id={phase2} values_ok={values} first={(alive ? rooted![0] : -1)} last={(alive ? rooted![^1] : -1)}");
        GC.KeepAlive(rooted);
        return same && phase2 == 1 && values;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static bool VerifySurvivedBox(string variant, WeakReference<int[]> identity,
        delegate* unmanaged<byte*, int, int> observe)
    {
        int[]? rooted = s_box![0] as int[];
        bool alive = rooted is not null;
        bool same = alive && identity.TryGetTarget(out var original) && ReferenceEquals(rooted, original);
        int phase2 = alive ? Observe(rooted!, observe, 2) : -99;
        bool values = alive && Verify(rooted!, 7);
        Console.WriteLine($"SURVIVED variant={variant} rooted_alive={alive} same_reference={same} phase2_id={phase2} values_ok={values} first={(alive ? rooted![0] : -1)} last={(alive ? rooted![^1] : -1)}");
        GC.KeepAlive(rooted);
        return same && phase2 == 1 && values;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static void DropHolderRoot()
    {
        s_holder = null;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static void DropBoxRoot()
    {
        s_box = null;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static bool CheckCollectibleAfterDrop(string variant, WeakReference<int[]> identity)
    {
        Collect($"{variant}-dropped-1");
        Collect($"{variant}-dropped-2");
        bool aliveAfterDrop = identity.TryGetTarget(out _);
        Console.WriteLine($"COLLECTIBLE variant={variant} weak_alive_after_drop={aliveAfterDrop}");
        return !aliveAfterDrop;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static bool CheckCollectibleAfterDropHolder(string variant, WeakReference<int[]> identity,
        WeakReference<Holder> holderIdentity)
    {
        Collect($"{variant}-dropped-1");
        Collect($"{variant}-dropped-2");
        bool holderAlive = holderIdentity.TryGetTarget(out _);
        bool aliveAfterDrop = identity.TryGetTarget(out _);
        Console.WriteLine($"COLLECTIBLE variant={variant} holder_weak_alive_after_drop={holderAlive} weak_alive_after_drop={aliveAfterDrop} s_holder_null={s_holder is null}");
        return !aliveAfterDrop;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static WeakReference<Holder> CreateStaticHolder()
    {
        s_holder = new Holder(); // ordinary, allocated before arming
        return new WeakReference<Holder>(s_holder);
    }

    private static bool RunAHolder(delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        var holderIdentity = CreateStaticHolder();
        var identity = AllocateRegionIntoHolder(arm, observe);
        // Local strong ref is gone (allocating frame returned); only the
        // static holder field roots the region array now.
        Collect("a-holder-rooted");
        if (!VerifySurvivedHolder("a-holder", identity, observe))
        {
            Console.WriteLine("FAIL_SURVIVAL variant=a-holder");
            return false;
        }
        DropHolderRoot();
        if (!CheckCollectibleAfterDropHolder("a-holder", identity, holderIdentity))
        {
            Console.WriteLine("FAIL_COLLECTIBLE variant=a-holder (region array still reachable per WeakReference after roots dropped + 2x Gen2)");
            return false;
        }
        return true;
    }

    private static bool RunAArray(delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        s_box = new object[2]; // ordinary, allocated before arming
        var identity = AllocateRegionIntoBox(arm, observe);
        Collect("a-array-rooted");
        if (!VerifySurvivedBox("a-array", identity, observe))
        {
            Console.WriteLine("FAIL_SURVIVAL variant=a-array");
            return false;
        }
        DropBoxRoot();
        if (!CheckCollectibleAfterDrop("a-array", identity))
        {
            Console.WriteLine("FAIL_COLLECTIBLE variant=a-array (region array still reachable per WeakReference after roots dropped + 2x Gen2)");
            return false;
        }
        return true;
    }

    // ---- variant b: interior ref ---------------------------------------------

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static bool RunBInterior(delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        if (arm() != 1)
            throw new InvalidOperationException("could not arm the collector");
        int[] owned = new int[Length];
        int id = Observe(owned, observe, 1);
        Require(id == 1, "region array does not match collector placement (phase1)");
        var identity = new WeakReference<int[]>(owned);
        for (int i = 0; i < owned.Length; ++i)
            owned[i] = i + 11;
        ref int e = ref owned[10];
        e = e + 1000; // owned[10]: 21 -> 1021, via the interior ref
        Collect("b-interior");
        bool same = identity.TryGetTarget(out var original) && ReferenceEquals(owned, original);
        int phase2 = Observe(owned, observe, 2);
        bool beforeWrite = e == 1021;
        e = 5555;
        bool writeVisible = owned[10] == 5555 && e == 5555;
        bool values = VerifyExcept(owned, 11, 10, 5555);
        Console.WriteLine($"INTERIOR variant=b-interior same_reference={same} phase2_id={phase2} e_before_write_ok={beforeWrite} write_visible_via_array={writeVisible} other_values_ok={values} e={e} arr10={owned[10]}");
        GC.KeepAlive(owned);
        if (!same || phase2 != 1 || !beforeWrite || !writeVisible || !values)
        {
            Console.WriteLine("FAIL_INTERIOR variant=b-interior");
            return false;
        }
        // Keep the interior ref provably live to this point.
        if (e != 5555)
            return false;
        return true;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static bool RunB2InteriorOnly(delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        if (arm() != 1)
            throw new InvalidOperationException("could not arm the collector");
        int[]? owned = new int[Length];
        int id = Observe(owned, observe, 1);
        Require(id == 1, "region array does not match collector placement (phase1)");
        var identity = new WeakReference<int[]>(owned);
        for (int i = 0; i < owned.Length; ++i)
            owned[i] = i + 11;
        ref int e = ref owned[10];
        e = 777;
        owned = null; // drop the strong array ref; only the interior ref remains
        Collect("b2-interior-only");
        // Decide liveness from the WeakReference before ever dereferencing e.
        bool alive = identity.TryGetTarget(out var resurrected);
        Console.WriteLine($"INTERIOR_ONLY variant=b2-interior-only weak_alive_after_gen2={alive}");
        if (!alive)
        {
            Console.WriteLine("FAIL_INTERIOR_ONLY variant=b2-interior-only (WeakReference cleared; interior ref alone did not keep the object alive; e not dereferenced)");
            return false;
        }
        int phase2 = Observe(resurrected!, observe, 2);
        bool beforeWrite = e == 777;
        e = 888;
        bool writeVisible = resurrected![10] == 888;
        bool values = VerifyExcept(resurrected!, 11, 10, 888);
        Console.WriteLine($"INTERIOR_ONLY_READ variant=b2-interior-only phase2_id={phase2} e_before_write_ok={beforeWrite} write_visible={writeVisible} other_values_ok={values}");
        GC.KeepAlive(resurrected);
        return phase2 == 1 && beforeWrite && writeVisible && values;
    }

    // ---- variant c: promoted holder, then write-barrier edge -------------------

    private static bool RunCCard(delegate* unmanaged<int> arm, delegate* unmanaged<byte*, int, int> observe)
    {
        var holderIdentity = CreateStaticHolder();
        Collect("c-card-promote-holder"); // promote holder (survivor -> gen2 path)
        var identity = AllocateRegionIntoHolder(arm, observe);
        // Edge holder.Field = region was stored after promotion (write barrier
        // on the holder in the allocating method). An ephemeral collection
        // now exercises the card path with the holder in an older generation;
        // the POH target is not condemned by Gen0, so survival here is weak
        // evidence by itself (see report). The decisive survival check is the
        // full Gen2 below, which traces the whole graph regardless of cards.
        Collect0("c-card-ephemeral-after-edge");
        Collect("c-card-gen2-after-edge");
        if (!VerifySurvivedHolder("c-card", identity, observe))
        {
            Console.WriteLine("FAIL_SURVIVAL variant=c-card");
            return false;
        }
        DropHolderRoot();
        if (!CheckCollectibleAfterDropHolder("c-card", identity, holderIdentity))
        {
            Console.WriteLine("FAIL_COLLECTIBLE variant=c-card (region array still reachable per WeakReference after roots dropped + 2x Gen2)");
            return false;
        }
        return true;
    }

    // ---- helpers ----------------------------------------------------------------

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

    private static void Collect0(string label)
    {
        int before = GC.CollectionCount(0);
        Console.WriteLine($"GC0_BEGIN {label} gen0_count={before}");
        GC.Collect(0, GCCollectionMode.Forced, blocking: true, compacting: false);
        int after = GC.CollectionCount(0);
        Console.WriteLine($"GC0_COMPLETE {label} gen0_count={after} rose={after > before}");
    }

    private static bool Verify(int[] array, int add)
    {
        for (int i = 0; i < array.Length; ++i)
            if (array[i] != i + add)
                return false;
        return true;
    }

    private static bool VerifyExcept(int[] array, int add, int exceptIndex, int exceptValue)
    {
        for (int i = 0; i < array.Length; ++i)
        {
            int expected = i == exceptIndex ? exceptValue : i + add;
            if (array[i] != expected)
                return false;
        }
        return true;
    }

    private static void Require(bool success, string failure)
    {
        if (!success)
            throw new InvalidOperationException(failure);
    }
}
