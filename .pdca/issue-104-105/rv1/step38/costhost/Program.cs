using System;
using System.Collections.Generic;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using InteropProbe;

// Step 38 cost host (quiet measurement adapter, managed side).
//
// This host exercises the SAME generated library and SAME bridge as the
// canonical step37 host (modes fastcompleted / after / obtain), but it
// performs repeated sequential operations per process and prints NOTHING
// per operation: callbacks only update integer counters. All formatting
// happens after the last measured batch. The bridge (native) still prints
// its BRIDGE_ENTER/EXIT lines to stdout with fflush per entry; that
// native instrumentation is part of the accepted bridge binary and its
// time cost is NOT measured here (this step measures allocations,
// rooted handles and ABI entry crossings, not wall time); it allocates
// no managed memory. Managed allocations of the canonical printing host
// (Console.WriteLine string interpolation per callback) are deliberately
// absent here and accounted as instrumentation difference in the report.
//
// Accepted bridge envelope (steps 28/36 limits, preserved dev failure
// logs/first-failed-loop/): the bridge token registries are capped
// (128 pointer records) and kolt_clr_token_release refuses a token whose
// address equals the single last-released pointer, so repeated token
// cycles in ONE process alternately leak tokens (completed: exactly
// 500/1000 releases per batch) and eventually exhaust ownership records
// (pending: OWNERSHIP_RESUME_UNKNOWN after the cap, no resume). The
// accepted usage is one token cycle per process. Measurement therefore
// runs exactly ONE measured operation per fresh process, after a
// warmup that does not consume a token cycle: 30 obtain operations
// (host-internal release) plus direct calls to the managed callbacks
// with handle 0 and a null-token trampoline probe, which JIT-warm the
// callback/ContinueWith machinery without creating a bridge token.
//
// Operation boundary (one successful operation, through cleanup):
//  await-completed: host->caller (generated coro completes synchronously,
//    token created, frames created) -> bridge read/is_completed/result/
//    release callbacks -> host protocol: last_token, token_result,
//    coro_is_done(parent), token_child, destroy(child), destroy(parent),
//    token_release. Confirmed iff token_result == seed+35, parent done,
//    registers==0, table empty after (generated released the handle).
//  await-pending (dedicated loop-owner thread A): host->caller ->
//    read/is_completed(0)/register callbacks, genuine suspension ->
//    host protocol last_token, token_done==0, ack_yield, then
//    Reader.CompletePending(35) -> actual CLR continuation on a pool
//    thread calls @kolt_resume_token (managed->native) -> resume segment
//    is_canceled/is_faulted/result/release callbacks -> host waits the
//    outcome event -> protocol token_result==seed+35, token_claim==1,
//    token_child, destroy(child), destroy(parent), token_release.
//    Confirmed iff all checks pass and the table is empty after cleanup.
//  obtain-completed / obtain-pending: host->obtainTask (read callback
//    only) -> host-internal ReleaseHandle (no bridge call, as in the
//    canonical obtain mode). Confirmed iff handle nonzero, task
//    completed (completed fixture) or pending (pending fixture), and
//    the internal release returns 1.
//
// Managed allocation measurement: GC.GetTotalAllocatedBytes(true)
// (process-wide precise counter, Context7 /dotnet/runtime) snapshotted
// at batch boundaries when no operation is in flight. Warmup operations
// run first and are excluded from every measured denominator.
internal static class Program
{
    private const int DeferredSentinel = int.MinValue + 1;
    private const int FaultSentinel = -987654321;

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr CallerCoroFn(int seed);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ObtainTaskFn();
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int ResumeTokenFn(IntPtr token);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int IntPtrIntFn(IntPtr p);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr IntPtrPtrFn(IntPtr p);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void PtrVoidFn(IntPtr p);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr NoArgPtrFn();
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long ReadCallbackFn();
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int HandleIntCallbackFn(long handle);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate int RegisterCallbackFn(long handle, IntPtr token);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void SetCallbacksFn(IntPtr readCb, IntPtr isCompletedCb, IntPtr resultCb, IntPtr releaseCb, IntPtr registerCb, IntPtr isFaultedCb, IntPtr faultCodeCb, IntPtr isCanceledCb, IntPtr cancelCodeCb);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void SetATidFn(int tid);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate long BridgeCountFn();

    [DllImport("libc", SetLastError = true)]
    private static extern int gettid();

    private sealed class Entry
    {
        public GCHandle Root;
        public Task<int> Task;
        public int TaskId;
        public IntPtr Token;
    }

    private static readonly Dictionary<long, Entry> Table = new Dictionary<long, Entry>();
    private static long _nextId;
    private static long _lastHandleIssued;
    private static long _allocRoots;
    private static long _releaseCount;
    private static long _isCompletedQueryCount;
    private static long _resultExtractCount;
    private static long _registerCount;
    private static long _isFaultedQueryCount;
    private static long _isCanceledQueryCount;
    private static long _continuationEnterCount;
    private static long _continuationAfterCount;
    private static int _lastContinuationResult;
    private static int _peakLiveRoots;
    private static long _cbOnLoopThread;
    private static long _cbOnPoolThread;
    private static long _genManagedToNative;
    private static long _protoManagedToNative;
    private static int _aOsTid = -1;
    private static readonly int[] _continuationTids = new int[64];
    private static int _continuationTidCount;

    private static readonly ReadCallbackFn ReadDelegate = OnReadAsyncCallback;
    private static readonly HandleIntCallbackFn IsCompletedDelegate = OnIsCompletedCallback;
    private static readonly HandleIntCallbackFn ResultDelegate = OnResultCallback;
    private static readonly HandleIntCallbackFn ReleaseDelegate = OnReleaseCallback;
    private static readonly RegisterCallbackFn RegisterDelegate = OnRegisterContinuationCallback;
    private static readonly HandleIntCallbackFn IsFaultedDelegate = OnIsFaultedCallback;
    private static readonly HandleIntCallbackFn FaultCodeDelegate = OnFaultCodeCallbackUnused;
    private static readonly HandleIntCallbackFn IsCanceledDelegate = OnIsCanceledCallback;
    private static readonly HandleIntCallbackFn CancelCodeDelegate = OnCancelCodeCallbackUnused;

    private static ManualResetEventSlim _done;
    private static ResumeTokenFn _resumeToken;
    private static ResumeTokenFn _ackYield;
    private static CallerCoroFn _callerCoro;
    private static ObtainTaskFn _obtainTask;
    private static IntPtrIntFn _coroIsDone;
    private static PtrVoidFn _coroDestroy;
    private static NoArgPtrFn _lastToken;
    private static IntPtrIntFn _tokenResult;
    private static IntPtrIntFn _tokenDone;
    private static IntPtrIntFn _tokenClaim;
    private static IntPtrPtrFn _tokenChild;
    private static IntPtrIntFn _tokenRelease;

    private static int OsTid()
    {
        try { return gettid(); } catch { return -1; }
    }

    private static void NoteCallbackThread()
    {
        if (OsTid() == _aOsTid) { Interlocked.Increment(ref _cbOnLoopThread); }
        else { Interlocked.Increment(ref _cbOnPoolThread); }
    }

    private static long OnReadAsyncCallback()
    {
        NoteCallbackThread();
        Task<int> task = Reader.ReadAsync();
        int taskId = Reader.LastInvocationId;
        long id = ++_nextId;
        _lastHandleIssued = id;
        GCHandle root = GCHandle.Alloc(task, GCHandleType.Normal);
        Table[id] = new Entry { Root = root, Task = task, TaskId = taskId };
        _allocRoots++;
        int live = Table.Count;
        if (live > _peakLiveRoots) { _peakLiveRoots = live; }
        return id;
    }

    private static int OnIsCompletedCallback(long id)
    {
        NoteCallbackThread();
        Interlocked.Increment(ref _isCompletedQueryCount);
        if (id == 0 || !Table.TryGetValue(id, out Entry e)) { return 0; }
        return e.Task.IsCompleted ? 1 : 0;
    }

    private static int OnResultCallback(long id)
    {
        NoteCallbackThread();
        if (id == 0 || !Table.TryGetValue(id, out Entry e)) { return int.MinValue; }
        if (!e.Task.IsCompleted) { return int.MinValue; }
        if (e.Task.Status == TaskStatus.Canceled || e.Task.Status == TaskStatus.Faulted)
        {
            return int.MinValue;
        }
        int value;
        try { value = e.Task.Result; }
        catch (Exception) { return FaultSentinel; }
        Interlocked.Increment(ref _resultExtractCount);
        return value;
    }

    private static int OnIsFaultedCallback(long id)
    {
        NoteCallbackThread();
        Interlocked.Increment(ref _isFaultedQueryCount);
        if (id == 0 || !Table.TryGetValue(id, out Entry e)) { return 0; }
        return e.Task.Status == TaskStatus.Faulted ? 1 : 0;
    }

    private static int OnFaultCodeCallbackUnused(long id)
    {
        NoteCallbackThread();
        return 0;
    }

    private static int OnIsCanceledCallback(long id)
    {
        NoteCallbackThread();
        Interlocked.Increment(ref _isCanceledQueryCount);
        if (id == 0 || !Table.TryGetValue(id, out Entry e)) { return 0; }
        return e.Task.Status == TaskStatus.Canceled ? 1 : 0;
    }

    private static int OnCancelCodeCallbackUnused(long id)
    {
        NoteCallbackThread();
        return 0;
    }

    private static int ReleaseHandle(long id)
    {
        if (id == 0 || !Table.TryGetValue(id, out Entry e)) { return 0; }
        Table.Remove(id);
        e.Root.Free();
        _releaseCount++;
        return 1;
    }

    private static int OnReleaseCallback(long id)
    {
        NoteCallbackThread();
        return ReleaseHandle(id);
    }

    private static void NoteContinuationTid(int tid)
    {
        for (int i = 0; i < _continuationTidCount; i++)
        {
            if (_continuationTids[i] == tid) { return; }
        }
        if (_continuationTidCount < _continuationTids.Length)
        {
            _continuationTids[_continuationTidCount++] = tid;
        }
    }

    private static int OnRegisterContinuationCallback(long id, IntPtr token)
    {
        NoteCallbackThread();
        Interlocked.Increment(ref _registerCount);
        if (id == 0 || !Table.TryGetValue(id, out Entry e)) { return 0; }
        int taskId = e.TaskId;
        e.Token = token;
        Task continuation = e.Task.ContinueWith(t =>
        {
            Interlocked.Increment(ref _continuationEnterCount);
            NoteContinuationTid(OsTid());
            Interlocked.Increment(ref _genManagedToNative);
            int r = _resumeToken(token);
            _lastContinuationResult = r;
            Interlocked.Increment(ref _continuationAfterCount);
            _done.Set();
        }, CancellationToken.None, TaskContinuationOptions.ExecuteSynchronously, TaskScheduler.Default);
        GC.KeepAlive(continuation);
        GC.KeepAlive(taskId);
        return 1;
    }

    private static bool DoCompletedAwait(int seed)
    {
        bool ok = true;
        long registersBefore = _registerCount;
        IntPtr parent = _callerCoro(seed);
        _genManagedToNative++;
        if (parent == IntPtr.Zero) { ok = false; }
        IntPtr token = _lastToken(); _protoManagedToNative++;
        if (token == IntPtr.Zero) { ok = false; }
        int res = _tokenResult(token); _protoManagedToNative++;
        if (res != seed + 35) { ok = false; }
        int parentDone = _coroIsDone(parent); _protoManagedToNative++;
        if (parentDone != 1) { ok = false; }
        IntPtr child = _tokenChild(token); _protoManagedToNative++;
        if (child == IntPtr.Zero) { ok = false; }
        _coroDestroy(child); _protoManagedToNative++;
        _coroDestroy(parent); _protoManagedToNative++;
        int trel = _tokenRelease(token); _protoManagedToNative++;
        if (trel != 1) { ok = false; }
        if (_registerCount != registersBefore) { ok = false; }
        if (Table.Count != 0) { ok = false; }
        return ok;
    }

    private static bool DoPendingAwait(int seed)
    {
        bool ok = true;
        long registersBefore = _registerCount;
        _done.Reset();
        IntPtr parent = _callerCoro(seed);
        _genManagedToNative++;
        if (parent == IntPtr.Zero) { ok = false; }
        IntPtr token = _lastToken(); _protoManagedToNative++;
        if (token == IntPtr.Zero) { ok = false; }
        int done0 = _tokenDone(token); _protoManagedToNative++;
        if (done0 != 0) { ok = false; }
        int ack = _ackYield(token); _protoManagedToNative++;
        if (ack != DeferredSentinel) { ok = false; }
#if PENDING_FIXTURE
        if (Reader.CompletePending(35) != 1) { ok = false; }
#endif
        if (!_done.Wait(TimeSpan.FromSeconds(30))) { ok = false; }
        int res = _tokenResult(token); _protoManagedToNative++;
        if (res != seed + 35) { ok = false; }
        int claim = _tokenClaim(token); _protoManagedToNative++;
        if (claim != 1) { ok = false; }
        IntPtr child = _tokenChild(token); _protoManagedToNative++;
        if (child == IntPtr.Zero) { ok = false; }
        _coroDestroy(child); _protoManagedToNative++;
        _coroDestroy(parent); _protoManagedToNative++;
        int trel = _tokenRelease(token); _protoManagedToNative++;
        if (trel != 1) { ok = false; }
        if (_registerCount != registersBefore + 1) { ok = false; }
        if (Table.Count != 0) { ok = false; }
        return ok;
    }

    private static bool DoObtain(bool expectCompleted)
    {
        bool ok = true;
        long h = _obtainTask();
        _genManagedToNative++;
        if (h == 0 || h != _lastHandleIssued) { ok = false; }
        if (h != 0 && Table.TryGetValue(h, out Entry e))
        {
            if (e.Task.IsCompleted != expectCompleted) { ok = false; }
            if (expectCompleted && e.Task.Status != TaskStatus.RanToCompletion) { ok = false; }
            if (!expectCompleted && e.Task.Status != TaskStatus.WaitingForActivation) { ok = false; }
        }
        else { ok = false; }
        int rel = ReleaseHandle(h);
        if (rel != 1) { ok = false; }
        if (Table.Count != 0) { ok = false; }
        return ok;
    }

    private static bool DoOp(int kind, int seed)
    {
        if (kind == 0) { return DoCompletedAwait(seed); }
        if (kind == 1) { return DoPendingAwait(seed); }
        if (kind == 2) { return DoObtain(true); }
        return DoObtain(false);
    }

    private sealed class Snapshots
    {
        public long[] Gc;
        public long[] BridgeRead;
        public long[] BridgeIsCompleted;
        public long[] BridgeResult;
        public long[] BridgeRelease;
        public long[] BridgeRegister;
        public long[] BridgeIsFaulted;
        public long[] BridgeIsCanceled;
        public long[] BridgeTokenCreate;
        public long[] BridgeTokenRelease;
        public long[] AllocRoots;
        public long[] ReleaseCount;
        public long[] Registers;
        public long[] ContEnter;
        public long[] GenMN;
        public long[] ProtoMN;
        public long[] CbLoop;
        public long[] CbPool;
        public long[] ContAfter;
        public int[] Confirmed;
    }

    private static BridgeCountFn _bRead;
    private static BridgeCountFn _bIsCompleted;
    private static BridgeCountFn _bResult;
    private static BridgeCountFn _bRelease;
    private static BridgeCountFn _bRegister;
    private static BridgeCountFn _bIsFaulted;
    private static BridgeCountFn _bIsCanceled;
    private static BridgeCountFn _bTokenCreate;
    private static BridgeCountFn _bTokenRelease;

    private static void TakeSnapshot(Snapshots s, int idx)
    {
        s.Gc[idx] = GC.GetTotalAllocatedBytes(true);
        s.BridgeRead[idx] = _bRead();
        s.BridgeIsCompleted[idx] = _bIsCompleted();
        s.BridgeResult[idx] = _bResult();
        s.BridgeRelease[idx] = _bRelease();
        s.BridgeRegister[idx] = _bRegister();
        s.BridgeIsFaulted[idx] = _bIsFaulted();
        s.BridgeIsCanceled[idx] = _bIsCanceled();
        s.BridgeTokenCreate[idx] = _bTokenCreate();
        s.BridgeTokenRelease[idx] = _bTokenRelease();
        s.AllocRoots[idx] = _allocRoots;
        s.ReleaseCount[idx] = _releaseCount;
        s.Registers[idx] = _registerCount;
        s.ContEnter[idx] = _continuationEnterCount;
        s.GenMN[idx] = _genManagedToNative;
        s.ProtoMN[idx] = _protoManagedToNative;
        s.CbLoop[idx] = _cbOnLoopThread;
        s.CbPool[idx] = _cbOnPoolThread;
        s.ContAfter[idx] = _continuationAfterCount;
    }

    private static string ModeName(int kind)
    {
        if (kind == 0) { return "await-completed"; }
        if (kind == 1) { return "await-pending"; }
        if (kind == 2) { return "obtain-completed"; }
        return "obtain-pending";
    }

    private static int RunSingle(int kind, int seed)
    {
        // Warmup that does not consume a bridge token cycle: obtain ops
        // (host-internal release) + direct managed callback calls.
        bool expectCompleted = kind != 1 && kind != 3;
#if PENDING_FIXTURE
        expectCompleted = false;
#else
        expectCompleted = true;
#endif
        int warmupObtains = 30;
        int warmupOk = 0;
        for (int i = 0; i < warmupObtains; i++) { if (DoObtain(expectCompleted)) { warmupOk++; } }
        OnIsCompletedCallback(0);
        OnResultCallback(0);
        OnReleaseCallback(0);
        OnIsFaultedCallback(0);
        OnIsCanceledCallback(0);
        OnRegisterContinuationCallback(0, IntPtr.Zero);
        // Warm ContinueWith infrastructure with a host-local dummy task.
        var dummyTcs = new TaskCompletionSource<int>(TaskCreationOptions.RunContinuationsAsynchronously);
        var dummyDone = new ManualResetEventSlim(false);
        Task dummyCont = dummyTcs.Task.ContinueWith(t => { dummyDone.Set(); },
            CancellationToken.None, TaskContinuationOptions.ExecuteSynchronously, TaskScheduler.Default);
        dummyTcs.TrySetResult(35);
        dummyDone.Wait(TimeSpan.FromSeconds(30));
        GC.KeepAlive(dummyCont);
        if (kind == 0 || kind == 1)
        {
            // Warm the trampoline entry stub on a null token: the bridge
            // ownership gate refuses unknown tokens by pointer value
            // before any dereference (canonical retired-probe path).
            _resumeToken(IntPtr.Zero);
            _genManagedToNative--;
        }

        Snapshots s = new Snapshots();
        int n = 2;
        s.Gc = new long[n]; s.BridgeRead = new long[n]; s.BridgeIsCompleted = new long[n];
        s.BridgeResult = new long[n]; s.BridgeRelease = new long[n]; s.BridgeRegister = new long[n];
        s.BridgeIsFaulted = new long[n]; s.BridgeIsCanceled = new long[n];
        s.BridgeTokenCreate = new long[n]; s.BridgeTokenRelease = new long[n];
        s.AllocRoots = new long[n]; s.ReleaseCount = new long[n]; s.Registers = new long[n];
        s.ContEnter = new long[n]; s.GenMN = new long[n]; s.ProtoMN = new long[n];
        s.CbLoop = new long[n]; s.CbPool = new long[n]; s.ContAfter = new long[n];
        s.Confirmed = new int[1];

        _peakLiveRoots = 0;
        long idle0 = GC.GetTotalAllocatedBytes(true);
        long idle1 = GC.GetTotalAllocatedBytes(true);
        long idleDelta = idle1 - idle0;
        TakeSnapshot(s, 0);
        bool opOk = DoOp(kind, seed);
        s.Confirmed[0] = opOk ? 1 : 0;
        TakeSnapshot(s, 1);

        long gcDelta = s.Gc[1] - s.Gc[0];
        bool ok = opOk && warmupOk == warmupObtains && Table.Count == 0;
        Console.WriteLine(
            "SERIES mode=" + ModeName(kind) + " seed=" + seed.ToString(CultureInfo.InvariantCulture)
            + " warmupObtains=" + warmupObtains.ToString(CultureInfo.InvariantCulture)
            + " warmupConfirmed=" + warmupOk.ToString(CultureInfo.InvariantCulture)
            + " confirmed=" + s.Confirmed[0].ToString(CultureInfo.InvariantCulture)
            + " gcDeltaBytes=" + gcDelta.ToString(CultureInfo.InvariantCulture)
            + " idleSnapshotDeltaBytes=" + idleDelta.ToString(CultureInfo.InvariantCulture)
            + " peakLiveRoots=" + _peakLiveRoots.ToString(CultureInfo.InvariantCulture)
            + " liveRootsEnd=" + Table.Count.ToString(CultureInfo.InvariantCulture)
            + " cbOnLoopThreadDelta=" + (s.CbLoop[1] - s.CbLoop[0]).ToString(CultureInfo.InvariantCulture)
            + " cbOnPoolThreadDelta=" + (s.CbPool[1] - s.CbPool[0]).ToString(CultureInfo.InvariantCulture)
            + " continuationDistinctTids=" + _continuationTidCount.ToString(CultureInfo.InvariantCulture)
            + " continuationEnterDelta=" + (s.ContEnter[1] - s.ContEnter[0]).ToString(CultureInfo.InvariantCulture)
            + " continuationAfterDelta=" + (s.ContAfter[1] - s.ContAfter[0]).ToString(CultureInfo.InvariantCulture)
            + " loopOsTid=" + _aOsTid.ToString(CultureInfo.InvariantCulture));
        Console.WriteLine(
            "BATCH i=0 confirmed=" + s.Confirmed[0].ToString(CultureInfo.InvariantCulture)
            + " gcDeltaBytes=" + gcDelta.ToString(CultureInfo.InvariantCulture)
            + " bridgeReadDelta=" + (s.BridgeRead[1] - s.BridgeRead[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeIsCompletedDelta=" + (s.BridgeIsCompleted[1] - s.BridgeIsCompleted[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeResultDelta=" + (s.BridgeResult[1] - s.BridgeResult[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeReleaseDelta=" + (s.BridgeRelease[1] - s.BridgeRelease[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeRegisterDelta=" + (s.BridgeRegister[1] - s.BridgeRegister[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeIsFaultedDelta=" + (s.BridgeIsFaulted[1] - s.BridgeIsFaulted[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeIsCanceledDelta=" + (s.BridgeIsCanceled[1] - s.BridgeIsCanceled[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeTokenCreateDelta=" + (s.BridgeTokenCreate[1] - s.BridgeTokenCreate[0]).ToString(CultureInfo.InvariantCulture)
            + " bridgeTokenReleaseDelta=" + (s.BridgeTokenRelease[1] - s.BridgeTokenRelease[0]).ToString(CultureInfo.InvariantCulture)
            + " allocRootsDelta=" + (s.AllocRoots[1] - s.AllocRoots[0]).ToString(CultureInfo.InvariantCulture)
            + " releaseCountDelta=" + (s.ReleaseCount[1] - s.ReleaseCount[0]).ToString(CultureInfo.InvariantCulture)
            + " registersDelta=" + (s.Registers[1] - s.Registers[0]).ToString(CultureInfo.InvariantCulture)
            + " genManagedToNativeDelta=" + (s.GenMN[1] - s.GenMN[0]).ToString(CultureInfo.InvariantCulture)
            + " protoManagedToNativeDelta=" + (s.ProtoMN[1] - s.ProtoMN[0]).ToString(CultureInfo.InvariantCulture));
        Console.WriteLine(
            "RESULT=" + (ok ? "OK" : "FAIL") + " mode=" + ModeName(kind)
            + " seed=" + seed.ToString(CultureInfo.InvariantCulture)
            + " totalGcDeltaBytes=" + gcDelta.ToString(CultureInfo.InvariantCulture)
            + " confirmedTotal=" + s.Confirmed[0].ToString(CultureInfo.InvariantCulture)
            + " lastContinuationResult=" + _lastContinuationResult.ToString(CultureInfo.InvariantCulture));
        return ok ? 0 : 1;
    }

    private static int Main(string[] args)
    {
        if (args.Length != 3)
        {
            Console.Error.WriteLine("usage: CostHost <await-completed|await-pending|obtain-completed|obtain-pending> <lib> <seed>");
            return 2;
        }
        string mode = args[0];
        int kind;
        if (mode == "await-completed") { kind = 0; }
        else if (mode == "await-pending") { kind = 1; }
        else if (mode == "obtain-completed") { kind = 2; }
        else if (mode == "obtain-pending") { kind = 3; }
        else { Console.Error.WriteLine("bad mode"); return 2; }
        string libPath = args[1];
        int seed;
        if (!int.TryParse(args[2], out seed))
        {
            Console.Error.WriteLine("bad numeric arg");
            return 2;
        }

        IntPtr lib = NativeLibrary.Load(libPath);
        var setCallbacks = Marshal.GetDelegateForFunctionPointer<SetCallbacksFn>(
            NativeLibrary.GetExport(lib, "kolt_clr_set_callbacks"));
        _bRead = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_read_calls"));
        _bIsCompleted = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_completed_calls"));
        _bResult = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_result_calls"));
        _bRelease = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_release_calls"));
        _bRegister = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_register_calls"));
        _bIsFaulted = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_faulted_calls"));
        _bIsCanceled = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_is_canceled_calls"));
        _bTokenCreate = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_token_create_calls"));
        _bTokenRelease = Marshal.GetDelegateForFunctionPointer<BridgeCountFn>(NativeLibrary.GetExport(lib, "kolt_clr_bridge_token_release_calls"));
        _callerCoro = Marshal.GetDelegateForFunctionPointer<CallerCoroFn>(NativeLibrary.GetExport(lib, "caller"));
        _obtainTask = Marshal.GetDelegateForFunctionPointer<ObtainTaskFn>(NativeLibrary.GetExport(lib, "obtainTask"));
        _resumeToken = Marshal.GetDelegateForFunctionPointer<ResumeTokenFn>(NativeLibrary.GetExport(lib, "kolt_resume_token"));
        _ackYield = Marshal.GetDelegateForFunctionPointer<ResumeTokenFn>(NativeLibrary.GetExport(lib, "kolt_token_ack_yield"));
        _coroIsDone = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(NativeLibrary.GetExport(lib, "kolt_coro_is_done"));
        _coroDestroy = Marshal.GetDelegateForFunctionPointer<PtrVoidFn>(NativeLibrary.GetExport(lib, "kolt_coro_destroy"));
        _lastToken = Marshal.GetDelegateForFunctionPointer<NoArgPtrFn>(NativeLibrary.GetExport(lib, "kolt_clr_last_token"));
        _tokenResult = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(NativeLibrary.GetExport(lib, "kolt_clr_token_result"));
        _tokenDone = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(NativeLibrary.GetExport(lib, "kolt_clr_token_done"));
        _tokenClaim = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(NativeLibrary.GetExport(lib, "kolt_clr_token_claim_count"));
        _tokenChild = Marshal.GetDelegateForFunctionPointer<IntPtrPtrFn>(NativeLibrary.GetExport(lib, "kolt_clr_token_child"));
        _tokenRelease = Marshal.GetDelegateForFunctionPointer<IntPtrIntFn>(NativeLibrary.GetExport(lib, "kolt_clr_token_release"));
        SetATidFn setATid = Marshal.GetDelegateForFunctionPointer<SetATidFn>(NativeLibrary.GetExport(lib, "kolt_clr_set_a_tid"));
        _done = new ManualResetEventSlim(false);
        setCallbacks(
            Marshal.GetFunctionPointerForDelegate(ReadDelegate),
            Marshal.GetFunctionPointerForDelegate(IsCompletedDelegate),
            Marshal.GetFunctionPointerForDelegate(ResultDelegate),
            Marshal.GetFunctionPointerForDelegate(ReleaseDelegate),
            Marshal.GetFunctionPointerForDelegate(RegisterDelegate),
            Marshal.GetFunctionPointerForDelegate(IsFaultedDelegate),
            Marshal.GetFunctionPointerForDelegate(FaultCodeDelegate),
            Marshal.GetFunctionPointerForDelegate(IsCanceledDelegate),
            Marshal.GetFunctionPointerForDelegate(CancelCodeDelegate));

        if (kind == 1)
        {
            int innerExit = 11;
            Thread a = new Thread(() =>
            {
                _aOsTid = OsTid();
                setATid(_aOsTid);
                innerExit = RunSingle(kind, seed);
            });
            a.Name = "loop-owner-A";
            a.IsBackground = false;
            a.Start();
            bool joined = a.Join(TimeSpan.FromSeconds(600));
            return joined ? innerExit : 12;
        }
        _aOsTid = OsTid();
        setATid(_aOsTid);
        return RunSingle(kind, seed);
    }
}
