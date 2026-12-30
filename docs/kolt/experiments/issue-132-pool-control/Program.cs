using System;
using System.Buffers;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Runtime;
using System.Threading;
using System.Threading.Tasks;

namespace KoltIssue132PoolControl;

sealed class ExactSizePool
{
    private readonly int _length;
    private readonly object _lock = new();
    private readonly Stack<int[]> _free = new();
    private readonly HashSet<int[]> _inUse = new(ReferenceEqualityComparer.Instance);
    private long _rents, _reuses, _returns;

    public ExactSizePool(int length) { _length = length; }

    public int Length => _length;

    public int[] Rent()
    {
        lock (_lock)
        {
            _rents++;
            if (_free.Count > 0)
            {
                var a = _free.Pop();
                _inUse.Add(a);
                _reuses++;
                return a;
            }
            var arr = new int[_length];
            _inUse.Add(arr);
            return arr;
        }
    }

    public void Return(int[] arr)
    {
        if (arr is null) throw new ArgumentNullException(nameof(arr));
        if (arr.Length != _length) throw new ArgumentException("length mismatch", nameof(arr));
        lock (_lock)
        {
            if (!_inUse.Remove(arr))
                throw new InvalidOperationException("double return or array not rented from this pool");
            _free.Push(arr);
            _returns++;
        }
    }

    public (long rents, long reuses, long returns, int outstanding) Stats
    {
        get { lock (_lock) { return (_rents, _reuses, _returns, _inUse.Count); } }
    }
}

static class Program
{
    const int Length = 4096;
    const int Iterations = 2000;

    static void Main()
    {
        Console.WriteLine($"#132 pool control: length={Length} iterations={Iterations}");
        Console.WriteLine($"runtime: {Environment.Version}  gc: {(GCSettings.IsServerGC ? "server" : "workstation")}");

        RunOrdinary();
        RunStandardPool();
        RunExactPool();
        RunIdentityAndSort();
        RunForcedGcSurvival();
        RunConcurrency();
        RunDoubleReturnDetection();

        Console.WriteLine("ALL CHECKS PASSED");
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
        for (int i = 0; i < Iterations; i++)
        {
            var a = pool.Rent(Length);
            FillDescending(a, Length);
            Array.Sort(a, 0, Length);
            if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("sort");
            pool.Return(a, clearArray: false);
        }
        sw.Stop();
        long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
        long coll = TotalCollections() - collectionsBefore;
        Console.WriteLine($"standard(ArrayPool.Shared): elapsed={sw.ElapsedMilliseconds}ms alloc={alloc} bytes collections={coll}");
    }

    static void RunExactPool()
    {
        var pool = new ExactSizePool(Length);
        var sw = Stopwatch.StartNew();
        long allocBefore = GC.GetAllocatedBytesForCurrentThread();
        long collectionsBefore = TotalCollections();
        for (int i = 0; i < Iterations; i++)
        {
            var a = pool.Rent();
            if (a.Length != Length) throw new Exception("length");
            FillDescending(a);
            Array.Sort(a);
            if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("sort");
            pool.Return(a);
        }
        sw.Stop();
        var st = pool.Stats;
        long alloc = GC.GetAllocatedBytesForCurrentThread() - allocBefore;
        long coll = TotalCollections() - collectionsBefore;
        double reuseRate = st.rents == 0 ? 0 : (double)st.reuses / st.rents;
        Console.WriteLine($"exact-pool: elapsed={sw.ElapsedMilliseconds}ms alloc={alloc} bytes collections={coll} rents={st.rents} reuses={st.reuses} reuse_rate={reuseRate:P1} outstanding={st.outstanding}");
    }

    static void RunIdentityAndSort()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent();
        var id = RuntimeHelpers.GetHashCode(a);
        FillDescending(a);
        Array.Sort(a);
        if (RuntimeHelpers.GetHashCode(a) != id) throw new Exception("identity changed");
        if (a.GetType() != typeof(int[])) throw new Exception("type changed");
        if (a.Length != Length) throw new Exception("length changed");
        if (a[0] != 0 || a[Length - 1] != Length - 1) throw new Exception("contents not sorted");
        Console.WriteLine($"identity/type/length preserved across Array.Sort: hash={id} type=int[] length={a.Length}");
        pool.Return(a);
    }

    static void RunForcedGcSurvival()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent();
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
        pool.Return(a);
        var b = pool.Rent();
        Console.WriteLine($"after return, rent reused storage: ReferenceEquals={ReferenceEquals(a, b)}");
        pool.Return(b);
    }

    static void RunConcurrency()
    {
        var pool = new ExactSizePool(Length);
        int workers = Environment.ProcessorCount;
        int perWorker = 200;
        int errors = 0;
        Parallel.For(0, workers, w =>
        {
            for (int i = 0; i < perWorker; i++)
            {
                var a = pool.Rent();
                try
                {
                    FillDescending(a);
                    Array.Sort(a);
                    if (a[0] != 0 || a.Length != Length) Interlocked.Increment(ref errors);
                }
                finally { pool.Return(a); }
            }
        });
        var st = pool.Stats;
        Console.WriteLine($"concurrency: workers={workers} perWorker={perWorker} errors={errors} rents={st.rents} reuses={st.reuses} outstanding={st.outstanding}");
        if (errors != 0) throw new Exception("concurrency errors");
        if (st.outstanding != 0) throw new Exception("leaked borrows");
    }

    static void RunDoubleReturnDetection()
    {
        var pool = new ExactSizePool(Length);
        var a = pool.Rent();
        pool.Return(a);
        bool detected = false;
        try { pool.Return(a); } catch (InvalidOperationException) { detected = true; }
        Console.WriteLine($"double-return detection: {detected}");
        if (!detected) throw new Exception("double return not detected");
    }

    static void FillDescending(int[] a) => FillDescending(a, a.Length);
    static void FillDescending(int[] a, int n)
    {
        for (int i = 0; i < n; i++) a[i] = n - 1 - i;
    }

    static long TotalCollections() =>
        GC.CollectionCount(0) + GC.CollectionCount(1) + GC.CollectionCount(2);
}
