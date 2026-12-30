using System;
using System.Buffers;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime;
using System.Runtime.CompilerServices;
using System.Threading;
using System.Threading.Tasks;

namespace KoltIssue132PoolControl;

sealed class ExactSizePool
{
    private readonly int _length;
    private readonly bool _clearOnReturn;
    private readonly object _lock = new();
    private readonly Stack<int[]> _free = new();
    private readonly HashSet<int[]> _inUse = new(ReferenceEqualityComparer.Instance);
    private readonly Dictionary<int[], long> _epochs = new(ReferenceEqualityComparer.Instance);
    private long _rents, _reuses, _returns, _clears;
    private long _epochSeq;

    public ExactSizePool(int length, bool clearOnReturn = true)
    {
        _length = length;
        _clearOnReturn = clearOnReturn;
    }

    public int Length => _length;
    public bool ClearOnReturn => _clearOnReturn;

    public int RentCount => (int)_rents;

    public int FreeCount
    {
        get { lock (_lock) { return _free.Count; } }
    }

    public int[] Rent(out long epoch)
    {
        lock (_lock)
        {
            _rents++;
            int[] a;
            if (_free.Count > 0)
            {
                a = _free.Pop();
                if (a.Length != _length)
                    throw new InvalidOperationException("rented array length mismatch");
                _reuses++;
            }
            else
            {
                a = new int[_length];
            }
            epoch = ++_epochSeq;
            _epochs[a] = epoch;
            _inUse.Add(a);
            return a;
        }
    }

    public void ReturnLease(int[] arr, long epoch)
    {
        if (arr is null) throw new ArgumentNullException(nameof(arr));
        if (arr.Length != _length) throw new ArgumentException("length mismatch", nameof(arr));
        lock (_lock)
        {
            if (!_epochs.TryGetValue(arr, out var current) || current != epoch)
                throw new InvalidOperationException("stale or invalid lease (epoch mismatch)");
            if (!_inUse.Remove(arr))
                throw new InvalidOperationException("double return or array not rented from this pool");
            if (_clearOnReturn)
            {
                Array.Clear(arr);
                _clears++;
            }
            _free.Push(arr);
            _returns++;
        }
    }

    public (long rents, long reuses, long returns, long clears, int outstanding) Stats
    {
        get { lock (_lock) { return (_rents, _reuses, _returns, _clears, _inUse.Count); } }
    }
}

static class Program
{
    static int[]? _ordinaryEscape;
    const int Length = 4096;
    const int Iterations = 2000;
    const int SweepIters = 500;
    const int LongStressOps = 10000;

    static int Main(string[] args)
    {
        string? coldMode = null;
        string? coldBatchMode = null;
        string? coldSizeArg = null;
        foreach (var arg in args)
        {
            if (arg.StartsWith("--cold-mode="))
                coldMode = arg.Substring("--cold-mode=".Length);
            else if (arg.StartsWith("--cold-batch="))
                coldBatchMode = arg.Substring("--cold-batch=".Length);
            else if (arg.StartsWith("--size="))
                coldSizeArg = arg.Substring("--size=".Length);
        }
        if (coldBatchMode is not null)
        {
            return RunColdBatch(coldBatchMode, coldSizeArg);
        }
        if (coldMode is not null)
        {
            RunColdMode(coldMode);
            return 0;
        }

        Console.WriteLine($"#132 pool control: length={Length} iterations={Iterations}");
        Console.WriteLine($"runtime: {Environment.Version}  gc: {(GCSettings.IsServerGC ? "server" : "workstation")}");

        RunOrdinary();
        RunStandardPool();
        RunExactPool();
        RunSizeSweep();
        RunInitSemantics();
        RunIdentityAndSort();
        RunForcedGcSurvival();
        RunInducedGen0Phase();
        RunNaturalPressurePhase();
        RunConcurrencySweep();
        RunThreadScaling();
        RunMemoryRetention();
        RunLongStress();
        RunDoubleReturnDetection();
        RunDelayedDoubleReturn();
        RunBorrowExclusion();
        RunOrdinaryDistinctness();
        RunComparativeSweep();
        RunComparativeBenchmark();
        RunOrdinaryEscape();
        Console.WriteLine("outstanding_counter_semantics: counts rentals not yet returned; does not track live borrows; caller must honor ownership.");

        Console.WriteLine("ALL CHECKS PASSED");
        return 0;
    }

    static void RunOrdinary()
    {
        var sw = Stopwatch.StartNew();
        long allocBefore = GC.GetAllocatedBytesForCurrentThread();
        long collectionsBefore = TotalCollections();
        for (int i = 0; i < Iterations; i++)
        {
            var a = new int[Length];
            FillDescending(a);
            Array.Sort(a);
            if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("sort");
            GC.KeepAlive(a);
        }
        sw.Stop();
        long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
        long coll = TotalCollections() - collectionsBefore;
        Console.WriteLine($"ordinary: elapsed={sw.ElapsedMilliseconds}ms alloc={alloc} bytes collections={coll}");
    }

    static void RunStandardPool()
    {
        var pool = ArrayPool<int>.Shared;
        var sw = Stopwatch.StartNew();
        long allocBefore = GC.GetAllocatedBytesForCurrentThread();
        long collectionsBefore = TotalCollections();
        int rentedLength = 0;
        for (int i = 0; i < Iterations; i++)
        {
            var a = pool.Rent(Length);
            rentedLength = a.Length;
            FillDescending(a, Length);
            Array.Sort(a, 0, Length);
            if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("sort");
            pool.Return(a, clearArray: false);
        }
        sw.Stop();
        long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
        long coll = TotalCollections() - collectionsBefore;
        Console.WriteLine($"standard(ArrayPool.Shared): elapsed={sw.ElapsedMilliseconds}ms alloc={alloc} bytes collections={coll} standard rented_length={rentedLength} requested={Length}");
    }

    static void RunExactPool()
    {
        var pool = new ExactSizePool(Length);
        var ticks = new long[Iterations];
        long allocBefore = GC.GetAllocatedBytesForCurrentThread();
        long collectionsBefore = TotalCollections();
        var swTotal = Stopwatch.StartNew();
        for (int i = 0; i < Iterations; i++)
        {
            var t0 = Stopwatch.GetTimestamp();
            var a = pool.Rent(out var epoch);
            if (a.Length != Length) throw new Exception("length");
            FillDescending(a);
            Array.Sort(a);
            if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("sort");
            pool.ReturnLease(a, epoch);
            ticks[i] = Stopwatch.GetTimestamp() - t0;
        }
        swTotal.Stop();
        var st = pool.Stats;
        long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
        long coll = TotalCollections() - collectionsBefore;
        double reuseRate = st.rents == 0 ? 0 : (double)st.reuses / st.rents;

        long coldNs = TicksToNs(ticks[0]);
        var warmTicks = new long[Iterations - 1];
        Array.Copy(ticks, 1, warmTicks, 0, warmTicks.Length);
        var (wMin, wMax, wMean, wP50, wP99) = ComputeNsStats(warmTicks);
        Console.WriteLine($"exact-pool: elapsed={swTotal.ElapsedMilliseconds}ms alloc={alloc} bytes collections={coll} rents={st.rents} reuses={st.reuses} clears={st.clears} reuse_rate={reuseRate:P1} outstanding={st.outstanding} cold_ns={coldNs} p50_ns={wP50} p99_ns={wP99} min_ns={wMin} max_ns={wMax} mean_ns={wMean:F0}");
    }

    static void RunSizeSweep()
    {
        Console.WriteLine("size-sweep:");
        int[] sizes = { 256, 1024, 4096, 16384 };
        foreach (var size in sizes)
        {
            int iters = SweepIters;
            if (size >= 16384) iters = 200;
            var pool = new ExactSizePool(size);
            var ticks = new long[iters];
            long allocBefore = GC.GetAllocatedBytesForCurrentThread();
            long collectionsBefore = TotalCollections();
            var sw = Stopwatch.StartNew();
            for (int i = 0; i < iters; i++)
            {
                var t0 = Stopwatch.GetTimestamp();
                var a = pool.Rent(out var epoch);
                if (a.Length != size) throw new Exception("length");
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                pool.ReturnLease(a, epoch);
                ticks[i] = Stopwatch.GetTimestamp() - t0;
            }
            sw.Stop();
            var st = pool.Stats;
            long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
            long coll = TotalCollections() - collectionsBefore;
            var (min, max, mean, p50, p99) = ComputeNsStats(ticks);
            double reuseRate = st.rents == 0 ? 0 : (double)st.reuses / st.rents;
            Console.WriteLine($"  size={size}: iters={iters} elapsed={sw.ElapsedMilliseconds}ms alloc={alloc} bytes collections={coll} p50_ns={p50} p99_ns={p99} reuse_rate={reuseRate:P1}");
        }
    }

    static void RunInitSemantics()
    {
        var pool = new ExactSizePool(Length, clearOnReturn: true);
        var a = pool.Rent(out var epochA);
        FillDescending(a);
        pool.ReturnLease(a, epochA);
        var b = pool.Rent(out var epochB);
        bool zeroed = true;
        for (int i = 0; i < b.Length; i++)
        {
            if (b[i] != 0) { zeroed = false; break; }
        }
        Console.WriteLine($"init-semantics: reissued_zeroed={zeroed}");
        if (!zeroed) throw new Exception("reissued not zeroed");
        pool.ReturnLease(b, epochB);
    }

    static void RunIdentityAndSort()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent(out var epoch);
        var before = a;
        var id = RuntimeHelpers.GetHashCode(a);
        FillDescending(a);
        Array.Sort(a);
        if (!ReferenceEquals(before, a)) throw new Exception("identity reference changed");
        if (RuntimeHelpers.GetHashCode(a) != id) throw new Exception("identity changed");
        if (a.GetType() != typeof(int[])) throw new Exception("type changed");
        if (a.Length != Length) throw new Exception("length changed");
        if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("contents not sorted");
        Console.WriteLine($"identity/type/length preserved across Array.Sort: hash={id} type=int[] length={a.Length}");
        Console.WriteLine("identity_referenceequals=True");
        pool.ReturnLease(a, epoch);
    }

    static void RunBorrowExclusion()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent(out var epochA);
        var b = pool.Rent(out var epochB);
        if (ReferenceEquals(a, b)) throw new Exception("competing rent not distinct");
        Console.WriteLine("borrow_exclusion: competing_rent_distinct=True");
        pool.ReturnLease(a, epochA);
        var c = pool.Rent(out var epochC);
        Console.WriteLine($"after_return_reuse: ReferenceEquals(a,c)={ReferenceEquals(a, c)}");
        pool.ReturnLease(b, epochB);
        pool.ReturnLease(c, epochC);
    }

    static void RunOrdinaryDistinctness()
    {
        var set = new HashSet<int[]>(ReferenceEqualityComparer.Instance);
        for (int i = 0; i < 1000; i++)
        {
            set.Add(new int[Length]);
        }
        int distinct = set.Count;
        Console.WriteLine($"ordinary_distinct: count=1000 distinct={distinct} pooled=False");
        if (distinct != 1000) throw new Exception("ordinary not distinct");
    }

    static void RunForcedGcSurvival()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent(out var epoch);
        FillDescending(a);
        Array.Sort(a);
        int[]? root = a;
        int before = GC.CollectionCount(2);
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        GC.WaitForPendingFinalizers();
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        if (root![0] != 0 || root[Length - 1] != Length - 1) throw new Exception("gc corrupted array");
        Console.WriteLine($"forced gen2 gc: array survived and readable (collections before={before} after={GC.CollectionCount(2)})");
        root = null;
        pool.ReturnLease(a, epoch);
        var b = pool.Rent(out var epochB);
        Console.WriteLine($"after return, rent reused storage: ReferenceEquals={ReferenceEquals(a, b)}");
        pool.ReturnLease(b, epochB);
    }

    static void RunInducedGen0Phase()
    {
        var pool = new ExactSizePool(Length);
        int ops = 500;
        int failures = 0;
        long collBefore = TotalCollections();
        for (int i = 0; i < ops; i++)
        {
            var a = pool.Rent(out var epoch);
            try
            {
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[Length - 1] != Length - 1) failures++;
            }
            finally { pool.ReturnLease(a, epoch); }
            if (i % 50 == 49)
            {
                GC.Collect(0, GCCollectionMode.Forced, blocking: true);
            }
        }
        long collDelta = TotalCollections() - collBefore;
        Console.WriteLine($"INDUCED: ops={ops} failures={failures} collections_delta={collDelta} forced_gen0_every=50ops");
        if (failures != 0) throw new Exception("induced gen0 failures");
    }

    static void RunNaturalPressurePhase()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent(out var epoch);
        FillDescending(a);
        Array.Sort(a);
        int[]? root = a;
        int gen0Before = GC.CollectionCount(0);
        long churnBytes = 0;
        for (int i = 0; i < 200000; i++)
        {
            var tmp = new int[256];
            tmp[0] = i;
            churnBytes += tmp.Length * 4L;
            GC.KeepAlive(tmp);
        }
        int gen0After = GC.CollectionCount(0);
        bool rose = gen0After > gen0Before;
        bool readable = root![0] == 0 && root[Length - 1] == Length - 1;
        Console.WriteLine($"NATURAL: churn_ops=200000 gen0_before={gen0Before} gen0_after={gen0After} gen0_rose={rose} array_readable={readable} churn_bytes={churnBytes}");
        if (!rose) throw new Exception("gen0 did not rise naturally");
        if (!readable) throw new Exception("array corrupted under natural pressure");
        root = null;
        pool.ReturnLease(a, epoch);
        var b = pool.Rent(out var epochB);
        Console.WriteLine($"NATURAL: post_return_reuse={ReferenceEquals(a, b)}");
        pool.ReturnLease(b, epochB);
    }

    static void RunConcurrencySweep()
    {
        var counts = new List<int>();
        foreach (var c in new[] { 1, 2, 4, 8 })
            if (c <= Environment.ProcessorCount) counts.Add(c);
        if (counts.Count == 0) counts.Add(1);

        int perWorker = 200;
        foreach (var workers in counts)
        {
            var pool = new ExactSizePool(Length);
            int errors = 0;
            Parallel.For(0, workers, w =>
            {
                for (int i = 0; i < perWorker; i++)
                {
                    var a = pool.Rent(out var epoch);
                    try
                    {
                        FillDescending(a);
                        Array.Sort(a);
                        if (a[0] != 0 || a.Length != Length) Interlocked.Increment(ref errors);
                    }
                    finally { pool.ReturnLease(a, epoch); }
                }
            });
            var st = pool.Stats;
            Console.WriteLine($"concurrency: workers={workers} perWorker={perWorker} errors={errors} rents={st.rents} reuses={st.reuses} outstanding={st.outstanding}");
            if (errors != 0) throw new Exception("concurrency errors");
            if (st.outstanding != 0) throw new Exception("leaked borrows");
        }
    }

    static void RunThreadScaling()
    {
        int perWorker = 200;
        foreach (var workers in new[] { 1, 2, 4, 8 })
        {
            // exact-pool
            {
                var pool = new ExactSizePool(Length);
                int errors = 0;
                var sw = Stopwatch.StartNew();
                Parallel.For(0, workers, w =>
                {
                    for (int i = 0; i < perWorker; i++)
                    {
                        var a = pool.Rent(out var epoch);
                        try
                        {
                            FillDescending(a);
                            Array.Sort(a);
                            if (a[0] != 0 || a[Length - 1] != Length - 1) Interlocked.Increment(ref errors);
                        }
                        finally { pool.ReturnLease(a, epoch); }
                    }
                });
                sw.Stop();
                var st = pool.Stats;
                double throughput = (workers * perWorker) / sw.Elapsed.TotalSeconds;
                Console.WriteLine($"THREAD: mode=exact workers={workers} perWorker={perWorker} ops={workers * perWorker} errors={errors} outstanding={st.outstanding} elapsed_ms={sw.ElapsedMilliseconds} throughput_ops_s={throughput:F0}");
                if (errors != 0) throw new Exception("thread scaling errors (exact)");
                if (st.outstanding != 0) throw new Exception("leaked borrows (exact)");
            }
            // ordinary (cheap enough for these sizes)
            {
                int errors = 0;
                var sw = Stopwatch.StartNew();
                Parallel.For(0, workers, w =>
                {
                    for (int i = 0; i < perWorker; i++)
                    {
                        var a = new int[Length];
                        FillDescending(a);
                        Array.Sort(a);
                        if (a[0] != 0 || a[Length - 1] != Length - 1) Interlocked.Increment(ref errors);
                        GC.KeepAlive(a);
                    }
                });
                sw.Stop();
                double throughput = (workers * perWorker) / sw.Elapsed.TotalSeconds;
                Console.WriteLine($"THREAD: mode=ordinary workers={workers} perWorker={perWorker} ops={workers * perWorker} errors={errors} elapsed_ms={sw.ElapsedMilliseconds} throughput_ops_s={throughput:F0}");
                if (errors != 0) throw new Exception("thread scaling errors (ordinary)");
            }
        }
    }

    static void RunMemoryRetention()
    {
        var pool = new ExactSizePool(Length);
        int n = 100;
        var arrays = new int[n][];
        var epochs = new long[n];
        for (int i = 0; i < n; i++)
        {
            arrays[i] = pool.Rent(out epochs[i]);
            FillDescending(arrays[i]);
        }
        for (int i = 0; i < n; i++) pool.ReturnLease(arrays[i], epochs[i]);

        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        GC.WaitForPendingFinalizers();
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        long retained = GC.GetTotalMemory(forceFullCollection: true);
        Console.WriteLine($"RETENTION: retained_after_drain={retained} bytes (GC.GetTotalMemory forceFullCollection=true, process-wide; exact_pool freeCount={pool.FreeCount})");
    }

    static void RunLongStress()
    {
        var pool = new ExactSizePool(Length);
        int ops = LongStressOps;
        int failures = 0;
        int forcedGc = 0;
        var sw = Stopwatch.StartNew();
        for (int i = 0; i < ops; i++)
        {
            var a = pool.Rent(out var epoch);
            try
            {
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[Length - 1] != Length - 1) failures++;
            }
            finally { pool.ReturnLease(a, epoch); }
            if (i % 100 == 99)
            {
                GC.Collect(1, GCCollectionMode.Forced, blocking: true);
                forcedGc++;
            }
        }
        sw.Stop();
        Console.WriteLine($"long-stress: ops={ops} failures={failures} forced_gc_count={forcedGc} elapsed={sw.ElapsedMilliseconds}ms");
        if (failures != 0) throw new Exception("long stress failures");
    }

    static void RunDoubleReturnDetection()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent(out var epoch);
        pool.ReturnLease(a, epoch);
        bool detected = false;
        try { pool.ReturnLease(a, epoch); } catch (InvalidOperationException) { detected = true; }
        Console.WriteLine($"double-return detection: {detected}");
        if (!detected) throw new Exception("double return not detected");
    }

    static void RunDelayedDoubleReturn()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent(out var epoch1);
        FillDescending(a);
        Array.Sort(a);
        pool.ReturnLease(a, epoch1);
        var b = pool.Rent(out var epoch2);
        if (!ReferenceEquals(a, b)) throw new Exception("delayed double-return: reissue not same ref");
        if (epoch2 == epoch1) throw new Exception("delayed double-return: epoch not advanced");
        FillDescending(b);
        Array.Sort(b);
        bool rejected = false;
        try { pool.ReturnLease(a, epoch1); } catch (InvalidOperationException) { rejected = true; }
        if (!rejected) throw new Exception("delayed double-return not rejected");
        if (b[0] != 0 || b[Length - 1] != Length - 1) throw new Exception("delayed double-return: b not readable");
        pool.ReturnLease(b, epoch2);
        Console.WriteLine("delayed_double_return_rejected=True");
    }

    static void RunComparativeSweep()
    {
        Console.WriteLine("comparative-sweep:");
        int[] sizes = { 1024, 4096 };
        const int iters = 200;
        foreach (var size in sizes)
        {
            {
                var sw = Stopwatch.StartNew();
                long allocBefore = GC.GetAllocatedBytesForCurrentThread();
                long collBefore = TotalCollections();
                for (int i = 0; i < iters; i++)
                {
                    var a = new int[size];
                    FillDescending(a);
                    Array.Sort(a);
                    if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                    GC.KeepAlive(a);
                }
                sw.Stop();
                long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
                long coll = TotalCollections() - collBefore;
                Console.WriteLine($"  size={size} mode=ordinary elapsed_ms={sw.ElapsedMilliseconds} alloc_bytes={alloc} collections={coll}");
            }
            {
                var pool = ArrayPool<int>.Shared;
                var sw = Stopwatch.StartNew();
                long allocBefore = GC.GetAllocatedBytesForCurrentThread();
                long collBefore = TotalCollections();
                for (int i = 0; i < iters; i++)
                {
                    var a = pool.Rent(size);
                    FillDescending(a, size);
                    Array.Sort(a, 0, size);
                    if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                    pool.Return(a, clearArray: false);
                }
                sw.Stop();
                long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
                long coll = TotalCollections() - collBefore;
                Console.WriteLine($"  size={size} mode=standard elapsed_ms={sw.ElapsedMilliseconds} alloc_bytes={alloc} collections={coll}");
            }
            {
                var pool = new ExactSizePool(size);
                var sw = Stopwatch.StartNew();
                long allocBefore = GC.GetAllocatedBytesForCurrentThread();
                long collBefore = TotalCollections();
                for (int i = 0; i < iters; i++)
                {
                    var a = pool.Rent(out var epoch);
                    if (a.Length != size) throw new Exception("length");
                    FillDescending(a);
                    Array.Sort(a);
                    if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                    pool.ReturnLease(a, epoch);
                }
                sw.Stop();
                long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
                long coll = TotalCollections() - collBefore;
                Console.WriteLine($"  size={size} mode=exact elapsed_ms={sw.ElapsedMilliseconds} alloc_bytes={alloc} collections={coll}");
            }
        }
    }

    static void RunComparativeBenchmark()
    {
        int[] sizes = { 256, 1024, 4096, 16384 };
        foreach (var size in sizes)
        {
            int iters = size >= 16384 ? 200 : 500;
            int warmup = 50;
            RunCmpMode("ordinary", size, iters, warmup);
            RunCmpMode("standard", size, iters, warmup);
            RunCmpMode("exact", size, iters, warmup);
        }
    }

    static void RunCmpMode(string mode, int size, int iters, int warmup)
    {
        // warmup (not measured)
        if (mode == "ordinary")
        {
            for (int i = 0; i < warmup; i++)
            {
                var a = new int[size];
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                GC.KeepAlive(a);
            }
        }
        else if (mode == "standard")
        {
            var p = ArrayPool<int>.Shared;
            for (int i = 0; i < warmup; i++)
            {
                var a = p.Rent(size);
                FillDescending(a, size);
                Array.Sort(a, 0, size);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                p.Return(a, clearArray: false);
            }
        }
        else
        {
            var p = new ExactSizePool(size);
            for (int i = 0; i < warmup; i++)
            {
                var a = p.Rent(out var epoch);
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                p.ReturnLease(a, epoch);
            }
        }

        ExactSizePool? exactPool = mode == "exact" ? new ExactSizePool(size) : null;
        int rentedLength = 0;
        bool eligible = false;
        long[] ticks = new long[iters];
        TimeSpan pauseBefore = GC.GetTotalPauseDuration();
        int gen0Before = GC.CollectionCount(0);
        int gen1Before = GC.CollectionCount(1);
        int gen2Before = GC.CollectionCount(2);
        long allocBefore = GC.GetAllocatedBytesForCurrentThread();
        var sw = Stopwatch.StartNew();
        for (int i = 0; i < iters; i++)
        {
            var t0 = Stopwatch.GetTimestamp();
            if (mode == "ordinary")
            {
                var a = new int[size];
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                GC.KeepAlive(a);
            }
            else if (mode == "standard")
            {
                var p = ArrayPool<int>.Shared;
                var a = p.Rent(size);
                if (i == 0) { rentedLength = a.Length; eligible = a.Length == size; }
                FillDescending(a, size);
                Array.Sort(a, 0, size);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                p.Return(a, clearArray: false);
            }
            else
            {
                var a = exactPool!.Rent(out var epoch);
                if (a.Length != size) throw new Exception("length");
                if (i == 0) { rentedLength = a.Length; eligible = true; }
                FillDescending(a);
                Array.Sort(a);
                if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
                exactPool.ReturnLease(a, epoch);
            }
            ticks[i] = Stopwatch.GetTimestamp() - t0;
        }
        sw.Stop();
        long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
        TimeSpan pauseAfter = GC.GetTotalPauseDuration();
        long pauseDeltaMs = (long)(pauseAfter - pauseBefore).TotalMilliseconds;
        int gen0Delta = GC.CollectionCount(0) - gen0Before;
        int gen1Delta = GC.CollectionCount(1) - gen1Before;
        int gen2Delta = GC.CollectionCount(2) - gen2Before;

        long coldNs = TicksToNs(ticks[0]);
        var warmTicks = new long[iters - 1];
        Array.Copy(ticks, 1, warmTicks, 0, warmTicks.Length);
        var (wMin, wMax, wMean, wP50, wP99) = ComputeNsStats(warmTicks);
        double throughput = iters / sw.Elapsed.TotalSeconds;

        long rents = 0, reuses = 0;
        if (mode == "exact")
        {
            var st = exactPool!.Stats;
            rents = st.rents;
            reuses = st.reuses;
        }
        double reuseRate = rents == 0 ? 0 : (double)reuses / rents;

        // retained-after-drain attributable
        long retainedAttrib = 0;
        string retainedNote = "";
        if (mode == "ordinary")
        {
            retainedAttrib = 0;
            retainedNote = "ordinary: no pooled backing (0 attributable)";
        }
        else if (mode == "standard")
        {
            retainedAttrib = -1;
            retainedNote = "standard: shared pool manages backing (not attributable per instance)";
        }
        else
        {
            retainedAttrib = (long)exactPool!.FreeCount * size * 4L;
            retainedNote = $"exact: freeCount*len*4";
        }

        // process-wide memory snapshot
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        GC.WaitForPendingFinalizers();
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        long processMem = GC.GetTotalMemory(forceFullCollection: true);

        string rentedStr = mode == "ordinary" ? "NA" : rentedLength.ToString();
        string eligStr = mode == "ordinary" ? "NA" : eligible.ToString();
        string reuseStr = mode == "exact" ? $"{reuseRate:P1}" : "NA";
        string retainedStr = retainedAttrib < 0 ? "NA" : retainedAttrib.ToString();

        Console.WriteLine($"CMP: size={size} mode={mode} warmup={warmup} iters={iters} cold_ns={coldNs} warm_p50_ns={wP50} warm_p99_ns={wP99} warm_min_ns={wMin} warm_max_ns={wMax} warm_mean_ns={wMean:F0} elapsed_ms={sw.ElapsedMilliseconds} throughput_ops_s={throughput:F0} alloc_bytes={alloc} pause_delta_ms={pauseDeltaMs} gen0_delta={gen0Delta} gen1_delta={gen1Delta} gen2_delta={gen2Delta} rented_length={rentedStr} eligible={eligStr} reuse_rate={reuseStr} rents={rents} reuses={reuses} retained_attributable_bytes={retainedStr} retained_note=\"{retainedNote}\" process_memory_bytes={processMem}");
    }

    static void RunOrdinaryEscape()
    {
        var a = new int[4096];
        FillDescending(a);
        Array.Sort(a);
        _ordinaryEscape = a;
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        GC.WaitForPendingFinalizers();
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        bool readable = _ordinaryEscape[0] == 0 && _ordinaryEscape[4095] == 4095;
        _ordinaryEscape = null;
        Console.WriteLine($"ordinary_escape_survives={readable}");
        if (!readable) throw new Exception("ordinary escape not readable");
    }

    // Step 3 (WG-i/A4 cold only): --cold-batch=<mode> --size=<n>
    // Fresh-process cold batch: prepare 8 descending arrays OUTSIDE timing
    // (input preparation, no sorts yet), spot-check descending, then timed:
    // sort arr0 (first_ns), sort arr1..7 (batch_ns from t0). Verify ascending,
    // return rents after timing (cleanup untimed). Print ONE COLDREC line.
    // Program-side valid=true iff sorts_completed==8 (verified sorts);
    // eligibility (every rented Length==requested, esp. standard) is judged
    // aggregator-side from the rented lengths. Exit 0 iff sorts_completed==8.
    // First-use JIT for Array.Sort occurs inside the first-sort timing
    // (no prior sort in this process); rent/fill JIT is in preparation,
    // outside timing. Keep --cold-mode unchanged (see RunColdMode below).
    static int RunColdBatch(string mode, string? sizeArg)
    {
        const int batchCount = 8;
        int size = 0;
        bool sizeOk = int.TryParse(sizeArg, out size) && size > 0;
        string normMode = mode;
        bool isOrdinary = mode == "ordinary";
        bool isStandard = mode == "standard";
        bool isExact = mode == "exact" || mode == "exact-pool";
        if (isExact) normMode = "exact-pool";
        bool modeOk = isOrdinary || isStandard || isExact;

        var rented = new int[batchCount];
        var arrs = new int[batchCount][];
        var epochs = new long[batchCount];
        ExactSizePool? exactPool = null;
        ArrayPool<int>? stdPool = null;
        int sortsCompleted = 0;
        long firstNs = 0;
        long batchNs = 0;
        string reason = "ok";

        if (!modeOk || !sizeOk)
        {
            reason = !modeOk ? "bad-mode" : "bad-size";
            Console.WriteLine($"COLDREC mode={mode} size={(sizeOk ? size.ToString() : (sizeArg ?? ""))} rented= first_sort_ns=0 batch_ns=0 sorts_completed=0 valid=false reason={reason}");
            return 1;
        }

        // Preparation outside timing: obtain + descending-fill 8 arrays. No sort yet.
        if (isStandard)
        {
            stdPool = ArrayPool<int>.Shared;
            for (int i = 0; i < batchCount; i++)
            {
                var a = stdPool.Rent(size);
                arrs[i] = a;
                rented[i] = a.Length;
                FillDescending(a, size);
            }
        }
        else if (isExact)
        {
            exactPool = new ExactSizePool(size);
            for (int i = 0; i < batchCount; i++)
            {
                var a = exactPool.Rent(out var epoch);
                arrs[i] = a;
                epochs[i] = epoch;
                rented[i] = a.Length;
                FillDescending(a);
            }
        }
        else // ordinary
        {
            for (int i = 0; i < batchCount; i++)
            {
                var a = new int[size];
                arrs[i] = a;
                rented[i] = a.Length;
                FillDescending(a);
            }
        }

        // Spot-check descending (none sorted yet), outside timing.
        bool descendingOk = true;
        for (int i = 0; i < batchCount; i++)
        {
            var a = arrs[i];
            if (a.Length < size || a[0] != size - 1 || a[size - 1] != 0)
            {
                descendingOk = false;
                break;
            }
        }

        if (!descendingOk)
        {
            reason = "not-descending";
        }
        else
        {
            try
            {
                long t0 = Stopwatch.GetTimestamp();
                if (isStandard) Array.Sort(arrs[0], 0, size); else Array.Sort(arrs[0]);
                long t1 = Stopwatch.GetTimestamp();
                firstNs = (t1 - t0) * 1_000_000_000L / Stopwatch.Frequency;
                for (int i = 1; i < batchCount; i++)
                {
                    if (isStandard) Array.Sort(arrs[i], 0, size); else Array.Sort(arrs[i]);
                }
                long t2 = Stopwatch.GetTimestamp();
                batchNs = (t2 - t0) * 1_000_000_000L / Stopwatch.Frequency;
                sortsCompleted = batchCount;
            }
            catch (Exception ex)
            {
                reason = "sort-exception:" + ex.GetType().Name;
            }

            // Verify ascending (untimed, after t2 captured). sorts_completed
            // counts only verified sorts, so a verification failure yields <8.
            if (reason == "ok")
            {
                int verified = 0;
                for (int i = 0; i < batchCount; i++)
                {
                    var a = arrs[i];
                    bool ascending = true;
                    for (int j = 1; j < size; j++)
                    {
                        if (a[j - 1] > a[j]) { ascending = false; break; }
                    }
                    if (ascending && a[0] == 0 && a[size - 1] == size - 1)
                        verified++;
                }
                sortsCompleted = verified;
                if (verified != batchCount)
                    reason = "not-sorted";
            }
            else
            {
                sortsCompleted = 0;
            }
        }

        // Cleanup untimed: return rents after timing.
        if (isStandard && stdPool is not null)
        {
            for (int i = 0; i < batchCount; i++) stdPool.Return(arrs[i], clearArray: false);
        }
        else if (isExact && exactPool is not null)
        {
            for (int i = 0; i < batchCount; i++) exactPool.ReturnLease(arrs[i], epochs[i]);
        }

        bool valid = sortsCompleted == batchCount;
        if (!valid && reason == "ok") reason = "incomplete";
        Console.WriteLine($"COLDREC mode={normMode} size={size} rented={string.Join(",", rented)} first_sort_ns={firstNs} batch_ns={batchNs} sorts_completed={sortsCompleted} valid={(valid ? "true" : "false")} reason={reason}");
        return valid ? 0 : 1;
    }

    static void RunColdMode(string mode)
    {
        const int size = 4096;
        if (mode == "ordinary")
        {
            var a = new int[size];
            FillDescending(a);
            var sw = Stopwatch.StartNew();
            Array.Sort(a);
            sw.Stop();
            if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
            Console.WriteLine($"cold_mode=ordinary cold_first_ns={TicksToNs(sw.ElapsedTicks)} length={size} eligible=NA");
        }
        else if (mode == "standard")
        {
            var pool = ArrayPool<int>.Shared;
            var a = pool.Rent(size);
            int rentedLength = a.Length;
            bool eligible = a.Length == size;
            FillDescending(a, size);
            var sw = Stopwatch.StartNew();
            Array.Sort(a, 0, size);
            sw.Stop();
            if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
            pool.Return(a, clearArray: false);
            Console.WriteLine($"cold_mode=standard cold_first_ns={TicksToNs(sw.ElapsedTicks)} length={rentedLength} eligible={eligible}");
        }
        else if (mode == "exact")
        {
            var pool = new ExactSizePool(size);
            var a = pool.Rent(out var epoch);
            FillDescending(a);
            var sw = Stopwatch.StartNew();
            Array.Sort(a);
            sw.Stop();
            if (a[0] != 0 || a[size - 1] != size - 1) throw new Exception("sort");
            pool.ReturnLease(a, epoch);
            Console.WriteLine($"cold_mode=exact cold_first_ns={TicksToNs(sw.ElapsedTicks)} length={a.Length} eligible=True");
        }
        else
        {
            throw new ArgumentException("unknown cold mode: " + mode, nameof(mode));
        }
    }

    static void FillDescending(int[] a) => FillDescending(a, a.Length);
    static void FillDescending(int[] a, int n)
    {
        for (int i = 0; i < n; i++) a[i] = n - 1 - i;
    }

    static long TotalCollections() =>
        GC.CollectionCount(0) + GC.CollectionCount(1) + GC.CollectionCount(2);

    static long TicksToNs(long ticks) => ticks * 1_000_000_000L / Stopwatch.Frequency;

    static (long min, long max, double mean, long p50, long p99) ComputeNsStats(long[] ticks)
    {
        var ns = new long[ticks.Length];
        for (int i = 0; i < ticks.Length; i++) ns[i] = TicksToNs(ticks[i]);
        Array.Sort(ns);
        long min = ns[0];
        long max = ns[ns.Length - 1];
        double sum = 0; foreach (var v in ns) sum += v;
        double mean = sum / ns.Length;
        long p50 = ns[(int)(ns.Length * 0.5)];
        int p99idx = (int)Math.Ceiling(ns.Length * 0.99) - 1;
        if (p99idx < 0) p99idx = 0;
        if (p99idx >= ns.Length) p99idx = ns.Length - 1;
        long p99 = ns[p99idx];
        return (min, max, mean, p50, p99);
    }
}