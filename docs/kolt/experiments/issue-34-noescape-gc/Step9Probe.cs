using System;
using System.IO;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

unsafe static class Program
{
    const int Cycles = 20;
    static int bad;
    static long prevRelease;

    static int Main(string[] args)
    {
        var gcPath = args.Length > 0 ? args[0] : "";
        if (Environment.Version != new Version(10, 0, 0) || System.Runtime.GCSettings.IsServerGC || GC.MaxGeneration != 2)
            return 10;
        Console.WriteLine($"LOADED_GC {Mapping(gcPath)}");
        var framework = Path.GetDirectoryName(typeof(object).Assembly.Location)!;
        Console.WriteLine($"CORECLR {Mapping(Path.Combine(framework, "libcoreclr.so"))}");
        Console.WriteLine($"CORELIB {typeof(object).Assembly.Location}");
#if EXPERIMENTAL
        var library = NativeLibrary.Load(gcPath);
        var arm = (delegate* unmanaged<int>)NativeLibrary.GetExport(library, "KoltNoEscapeArm");
        var receipt = (delegate* unmanaged<int, int>)NativeLibrary.GetExport(library, "KoltNoEscapeIdReceipt");
        var enable = (delegate* unmanaged<int, int>)NativeLibrary.GetExport(library, "KoltNoEscapeEnableTransition");
        var transition = (delegate* unmanaged<int, int>)NativeLibrary.GetExport(library, "KoltNoEscapeRequestTransition");
        var snapshotCopy = (delegate* unmanaged<byte*, int, int>)NativeLibrary.GetExport(library, "KoltNoEscapeSnapshotCopy");
        var armObserver = (delegate* unmanaged<int>)NativeLibrary.GetExport(library, "KoltNoEscapeArmReuseObserver");
        var reset = (delegate* unmanaged<int>)NativeLibrary.GetExport(library, "KoltNoEscapeReset");
#else
        _ = gcPath;
#endif
        long allocStart = GC.GetTotalAllocatedBytes(false);
        long seriesStart = StopwatchT();
        long prevReleaseLocal = 0;
        for (int cycle = 1; cycle <= Cycles; cycle++)
        {
            long cycStart = StopwatchT();
            long memStart = (cycle == 1 || cycle == 10 || cycle == 20) ? GC.GetTotalMemory(false) : -1;
            var cStart = Counts();
            bool forcedLive = cycle == 10;
            long forcedTicks = 0;
#if EXPERIMENTAL
            int scalar = RunOwnerExp(arm, forcedLive, out forcedTicks);
#else
            int scalar = RunOwnerStock(forcedLive, out forcedTicks);
#endif
            long p0TicksPlusP1 = StopwatchT() - cycStart;
            var cAfterP0 = Counts();
            if (scalar != 4097) bad = 12;
            long windowStart = StopwatchT();
            long scalarB = -1;
            int rc = -1, en = -1, rq = -1, armObs = -1, rep1 = -1, rep2 = -1, copied1 = 0, copied2 = 0;
            bool ok = false;
            long observed = -1, reuseSeg = -1, reuseOff = -1, reuseLife = -1, reuseBucket = -1, reuseDiff = -1;
            long targetSeg = -1, transitionDone = -1, releaseEvent = -1, dirty = -1, snapCounts = -1;
            var winA = (0, 0, 0); var winB = (0, 0, 0);
#if EXPERIMENTAL
            rc = receipt(1); en = rc == 1 ? enable(1) : -1; rq = rc == 1 ? transition(1) : -1;
            Span<byte> buf1 = stackalloc byte[1024];
            Span<byte> buf2 = stackalloc byte[1024];
            if (rc == 1 && en == 1 && rq == 1)
            {
                ok = GC.TryStartNoGCRegion(1 << 20, disallowFullBlockingGC: true);
                fixed (byte* p = buf1) copied1 = snapshotCopy(p, buf1.Length);
                armObs = armObserver();
                rep1 = transition(1); rep2 = transition(2);
                winA = Counts();
                int[] b = GC.AllocateUninitializedArray<int>(4096, pinned: true);
                for (int i = 0; i < b.Length; i++) b[i] = i + 7;
                scalarB = b[0] + b[b.Length - 1];
                fixed (byte* p = buf2) copied2 = snapshotCopy(p, buf2.Length);
                winB = Counts();
                GC.KeepAlive(b);
                b = null;
            }
            if (scalarB != 4109) bad = 29;
            if (rc != 1 || en != 1 || rq != 1) bad = 30 + cycle;
            if (!ok) bad = 31;
            string cls = "no-reuse";
            if (copied1 >= 536 && copied2 >= 536)
            {
                transitionDone = ReadI64(buf1, 400); releaseEvent = ReadI64(buf1, 408);
                dirty = ReadI64(buf1, 528); targetSeg = ReadI64(buf1, 520);
                observed = ReadI64(buf2, 416); reuseSeg = ReadI64(buf2, 424);
                reuseOff = ReadI64(buf2, 432); reuseLife = ReadI64(buf2, 440);
                reuseBucket = ReadI64(buf2, 448); reuseDiff = ReadI64(buf2, 456);
                snapCounts = ReadI64(buf1, 104);
                if (observed == 1 && reuseSeg == targetSeg && reuseOff == 0) cls = "same-range";
                else if (observed == 1) cls = "different-range";
                if (transitionDone != 1 || dirty != 0 || armObs != 1) bad = 32;
                if (rep1 != 0 || rep2 != 0) bad = 33;
                if (winA != winB) bad = 34;
                if (observed != 1 || reuseOff != 0 || reuseLife != 2) bad = 35;
                long relDelta = releaseEvent - prevReleaseLocal; prevReleaseLocal = releaseEvent;
                if (relDelta != 1) bad = 36;
            }
            else bad = 37;
            long windowTicks = StopwatchT() - windowStart;
            if (ok) GC.EndNoGCRegion();
            long postStart = StopwatchT();
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            long postTicks = StopwatchT() - postStart;
            var cAfterPost = Counts();
            long cycTicks = StopwatchT() - cycStart;
            long memEnd = (cycle == 1 || cycle == 10 || cycle == 20) ? GC.GetTotalMemory(false) : -1;
            int rst = reset();
            if (rst != 1) bad = 38;
            Console.WriteLine($"CYCLE cycle={cycle} p0={p0TicksPlusP1 - forcedTicks} p1={forcedTicks} win={windowTicks} post={postTicks} total={cycTicks} scalar={scalar} scalarB={scalarB} rc={rc} en={en} rq={rq} ok={ok} transition_done={transitionDone} release_event={releaseEvent} target_seg={targetSeg} observed={observed} reuse_seg={reuseSeg} reuse_off={reuseOff} reuse_life={reuseLife} reuse_bucket={reuseBucket} reuse_diff={reuseDiff} cls={cls} dirty={dirty} winA={winA.Item1},{winA.Item2},{winA.Item3} winB={winB.Item1},{winB.Item2},{winB.Item3} cstart={cStart.Item1},{cStart.Item2},{cStart.Item3} cafterp0={cAfterP0.Item1},{cAfterP0.Item2},{cAfterP0.Item3} cafterpost={cAfterPost.Item1},{cAfterPost.Item2},{cAfterPost.Item3} memStart={memStart} memEnd={memEnd} reset={rst} bad={bad}");
#else
            // stock: first array already dropped (local to RunOwnerStock); receipt-equivalent = null drop
            winA = Counts();
            int[] b = GC.AllocateUninitializedArray<int>(4096, pinned: true);
            for (int i = 0; i < b.Length; i++) b[i] = i + 7;
            scalarB = b[0] + b[b.Length - 1];
            winB = Counts();
            GC.KeepAlive(b);
            b = null;
            if (scalarB != 4109) bad = 29;
            long windowTicks = StopwatchT() - windowStart;
            long postStart = StopwatchT();
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            long postTicks = StopwatchT() - postStart;
            var cAfterPost = Counts();
            long cycTicks = StopwatchT() - cycStart;
            long memEnd = (cycle == 1 || cycle == 10 || cycle == 20) ? GC.GetTotalMemory(false) : -1;
            Console.WriteLine($"CYCLE cycle={cycle} p0={p0TicksPlusP1 - forcedTicks} p1={forcedTicks} win={windowTicks} post={postTicks} total={cycTicks} scalar={scalar} scalarB={scalarB} cls=stock-na winA={winA.Item1},{winA.Item2},{winA.Item3} winB={winB.Item1},{winB.Item2},{winB.Item3} cstart={cStart.Item1},{cStart.Item2},{cStart.Item3} cafterp0={cAfterP0.Item1},{cAfterP0.Item2},{cAfterP0.Item3} cafterpost={cAfterPost.Item1},{cAfterPost.Item2},{cAfterPost.Item3} memStart={memStart} memEnd={memEnd} bad={bad}");
#endif
            Console.Error.WriteLine($"cycle_done {cycle}");
            Console.Error.Flush();
        }
        long allocEnd = GC.GetTotalAllocatedBytes(false);
        long memAfter = GC.GetTotalMemory(false);
        long seriesTicks = StopwatchT() - seriesStart;
        var cFin = Counts();
        Console.WriteLine($"SERIES cycles={Cycles} ticks={seriesTicks} alloc_delta={allocEnd - allocStart} mem_after={memAfter} counts={cFin.Item1},{cFin.Item2},{cFin.Item3} bad={bad} freq={System.Diagnostics.Stopwatch.Frequency}");
        return bad == 0 ? 0 : 40 + bad;
    }

    static long StopwatchT() => System.Diagnostics.Stopwatch.GetTimestamp();
    static (int, int, int) Counts() => (GC.CollectionCount(0), GC.CollectionCount(1), GC.CollectionCount(2));
    static long ReadI64(ReadOnlySpan<byte> b, int off) => BitConverter.ToInt64(b.Slice(off, 8));

#if EXPERIMENTAL
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int RunOwnerExp(delegate* unmanaged<int> arm, bool forcedLive, out long forcedTicks)
    {
        forcedTicks = 0;
        if (arm() != 1) return -1;
        int[] owned = new int[4096];
        for (int i = 0; i < owned.Length; ++i) owned[i] = owned.Length - i;
        Array.Sort<int>(owned);
        int s = owned[0] + owned[owned.Length - 1];
        if (forcedLive)
        {
            long t0 = StopwatchT();
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            forcedTicks = StopwatchT() - t0;
            int s2 = owned[0] + owned[owned.Length - 1];
            if (s2 != s) return -2;
        }
        GC.KeepAlive(owned);
        return s;
    }
#endif
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int RunOwnerStock(bool forcedLive, out long forcedTicks)
    {
        forcedTicks = 0;
        int[] owned = new int[4096];
        for (int i = 0; i < owned.Length; ++i) owned[i] = owned.Length - i;
        Array.Sort<int>(owned);
        int s = owned[0] + owned[owned.Length - 1];
        if (forcedLive)
        {
            long t0 = StopwatchT();
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            forcedTicks = StopwatchT() - t0;
            int s2 = owned[0] + owned[owned.Length - 1];
            if (s2 != s) return -2;
        }
        GC.KeepAlive(owned);
        return s;
    }

    static string Mapping(string path)
    {
        foreach (var line in File.ReadLines("/proc/self/maps"))
        {
            var fields = line.Split(' ', 6, StringSplitOptions.RemoveEmptyEntries);
            if (fields.Length == 6 && fields[1][2] == 'x' && fields[5].TrimStart() == path)
                return line;
        }
        return "MISSING " + path;
    }
}
