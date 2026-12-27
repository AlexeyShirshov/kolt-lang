#!/usr/bin/env python3
"""Replace RunSeries with single-operation-per-process measurement."""
import re
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/costhost/Program.cs"
t=open(P,encoding="utf-8").read()
new_method=r'''    private static int RunSingle(int kind, int seed)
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

'''
start=t.index("    private static int RunSeries(")
end=t.index("    private static int Main(")
t=t[:start]+new_method+t[end:]
# Main: argv 6 -> 3
t=t.replace('''        if (args.Length != 6)
        {
            Console.Error.WriteLine("usage: CostHost <await-completed|await-pending|obtain-completed|obtain-pending> <lib> <seed> <warmup> <batches> <batchSize>");
            return 2;
        }''','''        if (args.Length != 3)
        {
            Console.Error.WriteLine("usage: CostHost <await-completed|await-pending|obtain-completed|obtain-pending> <lib> <seed>");
            return 2;
        }''')
t=t.replace('''        int seed; int warmup; int batches; int batchSize;
        if (!int.TryParse(args[2], out seed) || !int.TryParse(args[3], out warmup)
            || !int.TryParse(args[4], out batches) || !int.TryParse(args[5], out batchSize))''','''        int seed;
        if (!int.TryParse(args[2], out seed))''')
t=t.replace('''                innerExit = RunSeries(kind, seed, warmup, batches, batchSize);''','''                innerExit = RunSingle(kind, seed);''')
t=t.replace('''        return RunSeries(kind, seed, warmup, batches, batchSize);''','''        return RunSingle(kind, seed);''')
open(P,"w",encoding="utf-8").write(t)
print("patched", len(t))
assert "RunSeries" not in t
assert "RunSingle(kind, seed)" in t
