#nullable disable
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Linq;
using System.IO;
using System.Runtime;
using System.Runtime.CompilerServices;
using System.Threading;

// B12 (issue #111, R111-3) memory probe, tracked isolated experiment.
// This is the accepted B7 matrix workload/schedule code copied unchanged
// in its work, region policy and GC schedule, with coordinator-only
// memory snapshots added (see SNAP/WSSNAP lines and the freeze record
// of step B12). The B7 probe itself is not modified. Mode `example`
// (and `example-long`) is an isolated stock example outside the matrix.
// One probe, parameters: variant array_len workers regime cycles warmup
//   variant : stock | perwindow | amortized
//   workers : 1..8 worker threads executing the workload tasks; the main
//             thread is coordinator only (barrier rendezvous, the single
//             process-wide no-GC region entry/exit, boundary POST,
//             snapshots). Workers NEVER call TryStart/EndNoGCRegion:
//             there are no nested or independent per-thread regions.
//   regime  : forced   = explicit test forced GC (boundary POST at
//                        group-last cycles + cycle-10 live by worker 0)
//             noforced = no test GC.Collect anywhere (runtime
//                        collections may still occur and are observed)
// Every round is synchronized by one Barrier(workers+1) with four
// rendezvous per participant: start, p0-done, pre-window (coordinator
// entry happens between p0-done and pre-window), window-done
// (coordinator exit + POST happen after window-done). Worker task:
//   owner  : int[len] descending fill -> Array.Sort -> scalar (len+1)
//   window : pinned int[len] fill/read scalar (len+13)
//   live   : forced regime, measured cycle 10, worker 0 only, forced
//            blocking gen2 while its owner array is live (in p0,
//            before any region entry of that group).
// Groups of 3 cycles; boundary POST (forced only) after the scheduled
// exit point at group-last cycles. No planned forced GC.Collect exists
// inside an active region. Variants: stock = no region calls (no-op
// boundary markers); perwindow = scheduled entry/exit every round;
// amortized = entry at group-first, exit at group-last if started.
// Exactly one scheduled attempt per entry point, no retries: a
// returned-false/thrown entry is recorded, that cycle/group runs
// uncovered and is counted; the scheduled exit is then
// not-called-not-started. Unsuccessful attempts stay in all totals.
// Coverage accounting (corrective semantics): a worker-window is
// credited as covered only when its attempt's scheduled exit completes
// without throwing AND no counted collection occurred in the window
// segment while the attempt was active. Attempts failing either
// condition are reported as windows_indeterminate_ww_*; WORKER lines
// carry raw active-window observations (windows_active), the
// coordinator SERIES/ROUND windows_covered_* fields carry the
// credited coverage only.
// Warmup rounds (own groups, no live) run before the measured
// baseline; allocation/count baselines are taken after warmup.
// Exit 0 iff every worker scalar check held in every round
// (warmup + measured); entry/exit failures are counted separately
// and never discard a round. This probe NEVER releases or reuses a
// managed object early, never loads a scratch collector, and
// performs no reclamation (stock controls only; the #110 NO-GO for
// the investigated external early-release path is carried as a
// conclusion in REPORT.md, not re-executed here).
// Budget: TryStartNoGCRegion(1048576, disallowFullBlockingGC:true)
// for both region variants in every cell (see README.md freeze).

static class Program
{
    const int GroupSize = 3;
    const int LiveCycle = 10;
    const long RegionBudgetBytes = 1 << 20;
    static readonly Process SelfProcess = Process.GetCurrentProcess();

    sealed class StepInfo
    {
        public bool Warmup;
        public int Cycle;      // 1-based within warmup or measured series
        public int Group;
        public int GroupPos;
        public bool GroupFirst;
        public bool GroupLast;
        public bool Live;
        public bool PostSched; // forced regime && group-last
    }

    sealed class Shared
    {
        public Barrier Barrier;
        public volatile bool RegionActiveShared;
        public volatile int AttemptShared;
    }

    sealed class RoundRec
    {
        public StepInfo Step;
        public long Round0, PreWin, WDone, RoundEnd;
        public long Entry0, Entry1, Exit0, Exit1, Post0, Post1;
        public long AEntry, AExit, Apost;
        public string EntryOutcome, ExitOutcome, PostOutcome;
        public int Attempt;
        public int AttemptWindowsWw;
        public long WindowsCoveredCumWw;
        public bool EntrySched, ExitSched, RegionActiveWin;
        public (int, int, int) CStart, CBeforeEntry, CAfterEntry, CAfterWindow, CAfterExit, CAfterPost;
        public long MemEnd, WsEnd;
    }

    // B12 memory snapshot (coordinator only). GCMemoryInfo fields are
    // the values recorded at the last completed GC (dated by GcIndex),
    // while Tick/Counts/AllocApprox/TotalMemFalse are query-time values.
    struct MemSnap
    {
        public string Label;
        public bool Warmup;
        public int Cycle;
        public long Tick;
        public int C0, C1, C2;
        public long AllocApprox;
        public long TotalMemFalse;
        public long GcIndex;
        public int GcGeneration;
        public long HeapSizeBytes;
        public long FragmentedBytes;
        public long TotalCommittedBytes;
        public long TotalAvailableMemoryBytes;
        public long MemoryLoadBytes;
        public long HighMemoryLoadThresholdBytes;
        public double PauseTimePercentage;
        public long PinnedObjectsCount;
        public long FinalizationPendingCount;
    }

    struct WsSnap
    {
        public string Label;
        public bool Warmup;
        public int Cycle;
        public long Tick;
        public long PeakWsRefresh;
        public long WsRefresh;
        public long VmHwmBytes;
        public long VmRssBytes;
        public long VmSizeBytes;
    }

    sealed class AttemptRec
    {
        public int Attempt, StartCycle;
        public bool StartWarmup;
        public long AllocApproxInregion;
        public string ExitOutcome;
        public int EndCycle;
        public bool EndWarmup;
    }

    // Per-worker recorded numeric fields (preallocated; formatted to
    // text only after join, so formatting never runs inside a round).
    sealed class WorkerData
    {
        public int Id;
        public List<string> Lines = new List<string>();
        public int BadMeasured, BadWarmup, GoodMeasured;
        public long WindowsCoveredMeasuredWw, WindowsCoveredWarmupWw;
        public int StepsRecorded;
        public bool Aborted;
        public string AbortError = "";
        // per-step arrays, filled by this worker only
        public long[] P0Start, AllocEnd, SortStart, SortEnd, ReadEnd, LiveStart, LiveEnd, P0End;
        public long[] Win0, WinAlloc0, WinAlloc1, Win1;
        public int[] Scalar, ScalarB, ActiveWin, AttemptAtWin, AttemptWindowsAtWin, BadCum;
        public string[] ErrorAtStep;
    }

    static string variant;
    static int arrayLen, workers, cycles, warmupCycles;
    static bool forcedRegime;
    static Shared shared;
    static List<StepInfo> steps;
    static WorkerData[] workerData;

    static int Main(string[] args)
    {
        if (args.Length == 1 && args[0] == "example") return ExampleMain();
        if (args.Length == 1 && args[0] == "example-long") return ExampleLongMain();
        if (args.Length != 6
            || (args[0] != "stock" && args[0] != "perwindow" && args[0] != "amortized")
            || !int.TryParse(args[1], out arrayLen) || arrayLen <= 0
            || !int.TryParse(args[2], out workers) || workers < 1 || workers > 8
            || (args[3] != "forced" && args[3] != "noforced")
            || !int.TryParse(args[4], out cycles) || cycles < 1
            || !int.TryParse(args[5], out warmupCycles) || warmupCycles < 0)
        {
            Console.WriteLine($"CONFIG result=invalid-args args=[{string.Join(",", args)}]");
            return 2;
        }
        variant = args[0];
        string regime = args[3];
        forcedRegime = regime == "forced";
        string gcPathKnob = AppContext.GetData("System.GC.Path")?.ToString() ?? "null";
        Console.WriteLine($"ENV variant={variant} array_len={arrayLen} workers={workers} regime={regime} cycles={cycles} warmup_cycles={warmupCycles} version={Environment.Version} framework={System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription.Replace(' ', '_')} osver={Environment.OSVersion.Version} osarch={System.Runtime.InteropServices.RuntimeInformation.OSArchitecture} processarch={System.Runtime.InteropServices.RuntimeInformation.ProcessArchitecture} is_server_gc={GCSettings.IsServerGC} latency_mode={GCSettings.LatencyMode} max_generation={GC.MaxGeneration} processor_count={Environment.ProcessorCount} libclrgc_map={Mapping("libclrgc.so")} libcoreclr_map={Mapping("libcoreclr.so")} gc_path_knob={gcPathKnob} dotnet_roll_forward_env={(Environment.GetEnvironmentVariable("DOTNET_ROLL_FORWARD") ?? "unset")} freq={Stopwatch.Frequency} pid={Environment.ProcessId}");
        Console.WriteLine($"CONFIG variant={variant} array_len={arrayLen} workers={workers} regime={regime} cycles={cycles} warmup_cycles={warmupCycles} group_size={GroupSize} live_cycle={LiveCycle} live_rule=forced-regime-cycle10-worker0-only post_rule=forced-regime-group-last region_budget_bytes={RegionBudgetBytes} disallow_full_blocking_gc=true gate=b12-major10-workstation-not-original-exact-10.0.0 freq={Stopwatch.Frequency}");
        if (Environment.Version.Major != 10 || GCSettings.IsServerGC || GC.MaxGeneration != 2)
        {
            Console.WriteLine($"GATE_REFUSED variant={variant} version={Environment.Version} is_server_gc={GCSettings.IsServerGC} max_generation={GC.MaxGeneration} cycles_executed=0");
            return 10;
        }

        steps = BuildSteps();
        int nSteps = steps.Count;
        shared = new Shared { Barrier = new Barrier(workers + 1) };
        workerData = new WorkerData[workers];
        var threads = new Thread[workers];
        for (int w = 0; w < workers; w++)
        {
            var wd = new WorkerData
            {
                Id = w,
                P0Start = new long[nSteps], AllocEnd = new long[nSteps], SortStart = new long[nSteps],
                SortEnd = new long[nSteps], ReadEnd = new long[nSteps], LiveStart = new long[nSteps],
                LiveEnd = new long[nSteps], P0End = new long[nSteps],
                Win0 = new long[nSteps], WinAlloc0 = new long[nSteps], WinAlloc1 = new long[nSteps], Win1 = new long[nSteps],
                Scalar = new int[nSteps], ScalarB = new int[nSteps], ActiveWin = new int[nSteps],
                AttemptAtWin = new int[nSteps], AttemptWindowsAtWin = new int[nSteps], BadCum = new int[nSteps],
                ErrorAtStep = new string[nSteps],
            };
            for (int i = 0; i < nSteps; i++) { wd.LiveStart[i] = -1; wd.LiveEnd[i] = -1; }
            workerData[w] = wd;
            int id = w;
            threads[w] = new Thread(() => WorkerMain(id)) { Name = "b7-worker-" + id, IsBackground = false };
        }
        foreach (var t in threads) t.Start();

        // Coordinator loop (main thread). Region state: coordinator only.
        var rounds = new List<RoundRec>(nSteps);
        var attempts = new List<AttemptRec>();
        var snaps = new List<MemSnap>(200);
        var wssnaps = new List<WsSnap>(32);
        bool regionActive = false;
        int attemptSeq = 0, currentAttempt = 0;
        long attemptAEntry = 0;
        int attemptStartCycle = 0; bool attemptStartWarmup = false;
        int attemptWindowsWw = 0;
        bool attemptWindowCollection = false;
        long windowsCoveredCumWw = 0;
        long windowsCoveredMeasuredWw = 0;
        long windowsIndeterminateMeasuredWw = 0;
        long windowsIndeterminateWarmupWw = 0;
        int eSchedM = 0, eStartedM = 0, eFalseM = 0, eThrewM = 0, xSchedM = 0, xEndedM = 0, xThrewM = 0, xNotCalledM = 0;
        int eSchedW = 0, eStartedW = 0, eFalseW = 0, eThrewW = 0, xSchedW = 0, xEndedW = 0, xThrewW = 0, xNotCalledW = 0;
        (int, int, int) countsMeasuredStart = (0, 0, 0);
        long allocMeasuredStart = 0, measuredWallStart = -1, measuredWallEnd = -1;
        long memObservedMax = -1, wsObservedMax = -1;
        bool measuredBaselineTaken = false;

        for (int si = 0; si < nSteps; si++)
        {
            var step = steps[si];
            if (!step.Warmup && !measuredBaselineTaken)
            {
                allocMeasuredStart = AllocNow();
                countsMeasuredStart = Counts();
                measuredWallStart = StopwatchT();
                long m0 = GC.GetTotalMemory(false);
                if (m0 > memObservedMax) memObservedMax = m0;
                snaps.Add(Snap("baseline", false, 0));
                wssnaps.Add(WsRead("baseline", false, 0));
                measuredBaselineTaken = true;
            }

            long round0 = StopwatchT();
            var cStart = Counts();
            snaps.Add(Snap("start", step.Warmup, step.Cycle));
            shared.Barrier.SignalAndWait(); // start rendezvous

            shared.Barrier.SignalAndWait(); // p0-done rendezvous (arrive early, wait for workers)
            var cBeforeEntry = Counts();
            snaps.Add(Snap("beforeentry", step.Warmup, step.Cycle));

            bool entrySched = variant == "perwindow" || (variant == "amortized" && step.GroupFirst);
            bool exitSched = variant == "perwindow" || (variant == "amortized" && step.GroupLast);
            string entryOutcome;
            bool entryOk = false;
            long entry0 = StopwatchT();
            if (variant == "stock")
            {
                entryOutcome = "skipped-stock";
            }
            else if (!entrySched)
            {
                entryOutcome = "not-scheduled";
            }
            else
            {
                try
                {
                    entryOk = GC.TryStartNoGCRegion(RegionBudgetBytes, disallowFullBlockingGC: true);
                    entryOutcome = entryOk ? "started" : "returned-false";
                    if (entryOk)
                    {
                        attemptSeq++;
                        currentAttempt = attemptSeq;
                        regionActive = true;
                        attemptWindowsWw = 0;
                        attemptWindowCollection = false;
                        attemptStartCycle = step.Cycle;
                        attemptStartWarmup = step.Warmup;
                    }
                }
                catch (Exception ex)
                {
                    entryOk = false;
                    entryOutcome = "threw-" + ex.GetType().Name;
                }
            }
            long entry1 = StopwatchT();
            var cAfterEntry = Counts();
            snaps.Add(Snap("afterentry", step.Warmup, step.Cycle));
            long aentry = AllocNow();
            if (entryOk) attemptAEntry = aentry;
            if (entrySched) { if (step.Warmup) eSchedW++; else eSchedM++; }
            if (entryOutcome == "started") { if (step.Warmup) eStartedW++; else eStartedM++; }
            else if (entryOutcome == "returned-false") { if (step.Warmup) eFalseW++; else eFalseM++; }
            else if (entryOutcome.StartsWith("threw-")) { if (step.Warmup) eThrewW++; else eThrewM++; }

            shared.RegionActiveShared = regionActive;
            shared.AttemptShared = regionActive ? currentAttempt : 0;
            shared.Barrier.SignalAndWait(); // pre-window rendezvous (releases workers into windows)
            long preWin = StopwatchT();
            bool activeWin = regionActive;
            int attemptAtWin = regionActive ? currentAttempt : 0;
            int attemptWindowsAtRound = 0;
            if (activeWin)
            {
                // Coverage is credited only at the scheduled exit (below),
                // never at window start: a counted collection inside the
                // window segment or a throwing exit makes the whole
                // attempt indeterminate (B7 corrective accounting).
                attemptWindowsWw += workers;
                attemptWindowsAtRound = attemptWindowsWw;
            }

            shared.Barrier.SignalAndWait(); // window-done rendezvous (arrive early)
            long wDone = StopwatchT();
            var cAfterWindow = Counts();
            snaps.Add(Snap("afterwindow", step.Warmup, step.Cycle));
            if (activeWin && cAfterWindow.Item1 > cAfterEntry.Item1) attemptWindowCollection = true;

            long exit0 = StopwatchT();
            long aexit = AllocNow();
            string exitOutcome;
            if (variant == "stock")
            {
                exitOutcome = "skipped-stock";
            }
            else if (!exitSched)
            {
                exitOutcome = "not-scheduled";
            }
            else if (!regionActive)
            {
                exitOutcome = "not-called-not-started";
            }
            else
            {
                try
                {
                    GC.EndNoGCRegion();
                    exitOutcome = "ended";
                    regionActive = false;
                }
                catch (Exception ex)
                {
                    exitOutcome = "threw-" + ex.GetType().Name;
                    regionActive = false;
                }
            }
            long exit1 = StopwatchT();
            var cAfterExit = Counts();
            snaps.Add(Snap("afterexit", step.Warmup, step.Cycle));
            if (exitSched)
            {
                if (step.Warmup) xSchedW++; else xSchedM++;
                if (exitOutcome == "ended") { if (step.Warmup) xEndedW++; else xEndedM++; }
                else if (exitOutcome == "not-called-not-started") { if (step.Warmup) xNotCalledW++; else xNotCalledM++; }
                else if (exitOutcome.StartsWith("threw-")) { if (step.Warmup) xThrewW++; else xThrewM++; }
                if (attemptAtWin != 0 && (exitOutcome == "ended" || exitOutcome.StartsWith("threw-")))
                {
                    attempts.Add(new AttemptRec
                    {
                        Attempt = attemptAtWin,
                        StartCycle = attemptStartCycle,
                        StartWarmup = attemptStartWarmup,
                        AllocApproxInregion = aexit - attemptAEntry,
                        ExitOutcome = exitOutcome,
                        EndCycle = step.Cycle,
                        EndWarmup = step.Warmup,
                    });
                    bool credited = exitOutcome == "ended" && !attemptWindowCollection;
                    if (credited)
                    {
                        windowsCoveredCumWw += attemptWindowsWw;
                        if (!attemptStartWarmup) windowsCoveredMeasuredWw += attemptWindowsWw;
                    }
                    else
                    {
                        if (attemptStartWarmup) windowsIndeterminateWarmupWw += attemptWindowsWw;
                        else windowsIndeterminateMeasuredWw += attemptWindowsWw;
                    }
                }
                currentAttempt = 0;
                attemptWindowsWw = 0;
                attemptWindowCollection = false;
            }

            long post0 = StopwatchT();
            string postOutcome;
            if (step.PostSched)
            {
                try
                {
                    GC.Collect(2, GCCollectionMode.Forced, blocking: true);
                    postOutcome = "called-boundary";
                }
                catch (Exception ex)
                {
                    postOutcome = "threw-" + ex.GetType().Name;
                }
            }
            else
            {
                postOutcome = forcedRegime ? "skipped-not-boundary" : "skipped-noforced-regime";
            }
            long post1 = StopwatchT();
            var cAfterPost = Counts();
            long apost = AllocNow();
            long memEnd = step.Warmup ? -1 : GC.GetTotalMemory(false);
            if (!step.Warmup && memEnd > memObservedMax) memObservedMax = memEnd;
            long wsEnd = -1;
            if (!step.Warmup && (step.Cycle == 1 || step.Cycle == LiveCycle || step.Cycle == cycles))
            {
                try { wsEnd = SelfProcess.WorkingSet64; } catch { wsEnd = -1; }
                if (wsEnd > wsObservedMax) wsObservedMax = wsEnd;
            }
            snaps.Add(Snap("afterpost", step.Warmup, step.Cycle));
            if (!step.Warmup) wssnaps.Add(WsRead("roundend", false, step.Cycle));
            long roundEnd = StopwatchT();

            rounds.Add(new RoundRec
            {
                Step = step, Round0 = round0, PreWin = preWin, WDone = wDone, RoundEnd = roundEnd,
                Entry0 = entry0, Entry1 = entry1, Exit0 = exit0, Exit1 = exit1, Post0 = post0, Post1 = post1,
                AEntry = aentry, AExit = aexit, Apost = apost,
                EntryOutcome = entryOutcome, ExitOutcome = exitOutcome, PostOutcome = postOutcome,
                Attempt = attemptAtWin, AttemptWindowsWw = attemptWindowsAtRound,
                WindowsCoveredCumWw = windowsCoveredCumWw,
                EntrySched = entrySched, ExitSched = exitSched, RegionActiveWin = activeWin,
                CStart = cStart, CBeforeEntry = cBeforeEntry, CAfterEntry = cAfterEntry,
                CAfterWindow = cAfterWindow, CAfterExit = cAfterExit, CAfterPost = cAfterPost,
                MemEnd = memEnd, WsEnd = wsEnd,
            });
        }
        if (regionActive && attemptWindowsWw > 0)
        {
            // Unexited attempt at series end: its windows are not credited.
            if (attemptStartWarmup) windowsIndeterminateWarmupWw += attemptWindowsWw;
            else windowsIndeterminateMeasuredWw += attemptWindowsWw;
        }
        measuredWallEnd = StopwatchT();
        long allocMeasuredEnd = AllocNow();
        long memAfter = GC.GetTotalMemory(false);
        if (memAfter > memObservedMax) memObservedMax = memAfter;
        long wsAfter = -1;
        try { wsAfter = SelfProcess.WorkingSet64; } catch { }
        if (wsAfter > wsObservedMax) wsObservedMax = wsAfter;
        var countsFinal = Counts();
        snaps.Add(Snap("final", false, cycles));
        wssnaps.Add(WsRead("final", false, cycles));

        foreach (var t in threads) t.Join();
        shared.Barrier.Dispose();

        // Format and print (outside all rounds/regions).
        foreach (var r in rounds)
        {
            var s = r.Step;
            Console.WriteLine($"ROUND variant={variant} array_len={arrayLen} workers={workers} regime={regime} warmup={(s.Warmup ? 1 : 0)} cycle={s.Cycle} group={s.Group} group_pos={s.GroupPos} group_first={(s.GroupFirst ? 1 : 0)} group_last={(s.GroupLast ? 1 : 0)} post_sched={(s.PostSched ? 1 : 0)} live_sched={(s.Live ? 1 : 0)} round0={r.Round0} prewin={r.PreWin} wdone={r.WDone} roundend={r.RoundEnd} entry0={r.Entry0} entry1={r.Entry1} entry_sched={(r.EntrySched ? 1 : 0)} entry={r.EntryOutcome} attempt={r.Attempt} aentry={r.AEntry} region_active_win={(r.RegionActiveWin ? 1 : 0)} attempt_windows_ww={r.AttemptWindowsWw} windows_covered_cum_ww={r.WindowsCoveredCumWw} exit0={r.Exit0} aexit={r.AExit} exit1={r.Exit1} exit_sched={(r.ExitSched ? 1 : 0)} exit={r.ExitOutcome} post0={r.Post0} post1={r.Post1} post={r.PostOutcome} apost={r.Apost} d_total={r.RoundEnd - r.Round0} d_entry={r.Entry1 - r.Entry0} d_exit={r.Exit1 - r.Exit0} d_post={r.Post1 - r.Post0} cstart={r.CStart.Item1},{r.CStart.Item2},{r.CStart.Item3} cbeforeentry={r.CBeforeEntry.Item1},{r.CBeforeEntry.Item2},{r.CBeforeEntry.Item3} cafterentry={r.CAfterEntry.Item1},{r.CAfterEntry.Item2},{r.CAfterEntry.Item3} cafterwindow={r.CAfterWindow.Item1},{r.CAfterWindow.Item2},{r.CAfterWindow.Item3} cafterexit={r.CAfterExit.Item1},{r.CAfterExit.Item2},{r.CAfterExit.Item3} cafterpost={r.CAfterPost.Item1},{r.CAfterPost.Item2},{r.CAfterPost.Item3} mem_end={r.MemEnd} ws_end={r.WsEnd}");
        }
        foreach (var s in snaps)
        {
            Console.WriteLine($"SNAP variant={variant} array_len={arrayLen} workers={workers} regime={regime} " + FormatSnap(s));
        }
        foreach (var w in wssnaps)
        {
            Console.WriteLine($"WSSNAP variant={variant} array_len={arrayLen} workers={workers} regime={regime} label={w.Label} warmup={(w.Warmup ? 1 : 0)} cycle={w.Cycle} tick={w.Tick} peak_ws_refresh={w.PeakWsRefresh} ws_refresh={w.WsRefresh} vmhwm_bytes={w.VmHwmBytes} vmrss_bytes={w.VmRssBytes} vmsize_bytes={w.VmSizeBytes}");
        }
        int badTotal = 0, goodMeasuredTotal = 0;
        long windowsReqWw = variant == "stock" ? 0 : (long)workers * cycles;
        for (int w = 0; w < workers; w++)
        {
            var wd = workerData[w];
            badTotal += wd.BadMeasured + wd.BadWarmup;
            goodMeasuredTotal += wd.GoodMeasured;
            for (int si = 0; si < nSteps; si++)
            {
                var s = steps[si];
                long liveTicks = wd.LiveStart[si] >= 0 ? wd.LiveEnd[si] - wd.LiveStart[si] : 0;
                long p0Ticks = wd.P0End[si] - wd.P0Start[si];
                Console.WriteLine($"WORKER variant={variant} array_len={arrayLen} workers={workers} regime={regime} worker={w} warmup={(s.Warmup ? 1 : 0)} cycle={s.Cycle} scalar={wd.Scalar[si]} scalarB={wd.ScalarB[si]} expected_scalar={arrayLen + 1} expected_scalarB={arrayLen + 13} p0start={wd.P0Start[si]} alloc1={wd.AllocEnd[si]} sort0={wd.SortStart[si]} sort1={wd.SortEnd[si]} read1={wd.ReadEnd[si]} live0={wd.LiveStart[si]} live1={wd.LiveEnd[si]} p0end={wd.P0End[si]} win0={wd.Win0[si]} winalloc0={wd.WinAlloc0[si]} winalloc1={wd.WinAlloc1[si]} win1={wd.Win1[si]} d_p0={(p0Ticks - liveTicks)} d_live={liveTicks} d_alloc={wd.AllocEnd[si] - wd.P0Start[si]} d_sort={wd.SortEnd[si] - wd.SortStart[si]} d_read={wd.ReadEnd[si] - wd.SortEnd[si]} d_winalloc={wd.WinAlloc1[si] - wd.WinAlloc0[si]} d_win={wd.Win1[si] - wd.Win0[si]} region_active_win={wd.ActiveWin[si]} attempt={wd.AttemptAtWin[si]} attempt_windows_ww={(wd.ActiveWin[si] == 1 ? (wd.AttemptWindowsAtWin[si] * workers) : 0)} attempt_windows={wd.AttemptWindowsAtWin[si]} windows_active={wd.ActiveWin[si]} bad_cum={wd.BadCum[si]} error={(wd.ErrorAtStep[si] ?? "none")}");
            }
            Console.WriteLine($"WORKER_SERIES variant={variant} worker={w} bad_measured={wd.BadMeasured} bad_warmup={wd.BadWarmup} good_measured={wd.GoodMeasured} windows_active_measured_ww={wd.WindowsCoveredMeasuredWw} windows_active_warmup_ww={wd.WindowsCoveredWarmupWw} steps_recorded={wd.StepsRecorded} aborted={(wd.Aborted ? 1 : 0)} abort_error={wd.AbortError}");
        }
        foreach (var a in attempts)
        {
            Console.WriteLine($"ATTEMPT variant={variant} attempt={a.Attempt} start_warmup={(a.StartWarmup ? 1 : 0)} start_cycle={a.StartCycle} end_warmup={(a.EndWarmup ? 1 : 0)} end_cycle={a.EndCycle} exit={a.ExitOutcome} alloc_approx_inregion={a.AllocApproxInregion}");
        }
        long peakWsFinal = wssnaps.Count > 0 ? wssnaps[wssnaps.Count - 1].PeakWsRefresh : -1;
        long vmHwmFinal = wssnaps.Count > 0 ? wssnaps[wssnaps.Count - 1].VmHwmBytes : -1;
        long wsFinalRefresh = wssnaps.Count > 0 ? wssnaps[wssnaps.Count - 1].WsRefresh : -1;
        Console.WriteLine($"SERIES variant={variant} array_len={arrayLen} workers={workers} regime={regime} cycles={cycles} warmup_cycles={warmupCycles} ticks_wall_measured={(measuredWallStart >= 0 ? measuredWallEnd - measuredWallStart : 0)} alloc_delta_measured={allocMeasuredEnd - allocMeasuredStart} counts_start_measured={countsMeasuredStart.Item1},{countsMeasuredStart.Item2},{countsMeasuredStart.Item3} counts_final={countsFinal.Item1},{countsFinal.Item2},{countsFinal.Item3} bad_total={badTotal} good_worker_cycles_measured={goodMeasuredTotal} entry_sched_measured={eSchedM} entry_started_measured={eStartedM} entry_false_measured={eFalseM} entry_threw_measured={eThrewM} entry_sched_warmup={eSchedW} entry_started_warmup={eStartedW} attempts_started_total={(eStartedM + eStartedW)} exit_sched_measured={xSchedM} exit_ended_measured={xEndedM} exit_notcalled_measured={xNotCalledM} exit_threw_measured={xThrewM} exit_sched_warmup={xSchedW} exit_ended_warmup={xEndedW} windows_requested_ww_measured={windowsReqWw} windows_covered_ww_measured={windowsCoveredMeasuredWw} windows_indeterminate_ww_measured={windowsIndeterminateMeasuredWw} windows_indeterminate_ww_warmup={windowsIndeterminateWarmupWw} region_active_end={(regionActive ? 1 : 0)} mem_after={memAfter} mem_observed_max_lowerbound={memObservedMax} ws_after={wsAfter} ws_observed_max_sparse={wsObservedMax} peak_ws_final_refresh={peakWsFinal} ws_final_refresh={wsFinalRefresh} vmhwm_final={vmHwmFinal} snaps_count={snaps.Count} wssnaps_count={wssnaps.Count} freq={Stopwatch.Frequency} pid={Environment.ProcessId}");
        bool allRecorded = true;
        foreach (var wd in workerData) if (wd.Aborted || wd.StepsRecorded != nSteps) allRecorded = false;
        return (badTotal == 0 && allRecorded) ? 0 : 40;
    }

    static List<StepInfo> BuildSteps()
    {
        var list = new List<StepInfo>();
        for (int c = 1; c <= warmupCycles; c++)
        {
            int pos = (c - 1) % GroupSize + 1;
            bool last = pos == GroupSize || c == warmupCycles;
            list.Add(new StepInfo
            {
                Warmup = true, Cycle = c, Group = (c - 1) / GroupSize + 1, GroupPos = pos,
                GroupFirst = pos == 1, GroupLast = last, Live = false,
                PostSched = forcedRegime && last,
            });
        }
        for (int c = 1; c <= cycles; c++)
        {
            int pos = (c - 1) % GroupSize + 1;
            bool last = pos == GroupSize || c == cycles;
            list.Add(new StepInfo
            {
                Warmup = false, Cycle = c, Group = (c - 1) / GroupSize + 1, GroupPos = pos,
                GroupFirst = pos == 1, GroupLast = last, Live = forcedRegime && c == LiveCycle,
                PostSched = forcedRegime && last,
            });
        }
        return list;
    }

    static void WorkerMain(int id)
    {
        var wd = workerData[id];
        int badCum = 0;
        int attemptWindowsLocal = 0;
        int prevAttempt = 0;
        try
        {
            for (int si = 0; si < steps.Count; si++)
            {
                var step = steps[si];
                shared.Barrier.SignalAndWait(); // start

                long p0Start = StopwatchT();
                int scalar;
                OwnerMarks marks;
                string err = null;
                try
                {
                    bool doLive = step.Live && id == 0;
                    scalar = RunOwner(doLive, out marks);
                }
                catch (Exception ex)
                {
                    err = ex.GetType().Name;
                    scalar = -999;
                    marks = new OwnerMarks { LiveStart = -1, LiveEnd = -1, AllocStart = p0Start, AllocEnd = p0Start, SortStart = p0Start, SortEnd = p0Start, ReadEnd = p0Start };
                }
                long p0End = StopwatchT();
                wd.P0Start[si] = p0Start;
                wd.AllocEnd[si] = marks.AllocEnd;
                wd.SortStart[si] = marks.SortStart;
                wd.SortEnd[si] = marks.SortEnd;
                wd.ReadEnd[si] = marks.ReadEnd;
                wd.LiveStart[si] = marks.LiveStart;
                wd.LiveEnd[si] = marks.LiveEnd;
                wd.P0End[si] = p0End;
                wd.Scalar[si] = scalar;

                shared.Barrier.SignalAndWait(); // p0-done
                shared.Barrier.SignalAndWait(); // pre-window

                bool activeWin = shared.RegionActiveShared;
                int att = shared.AttemptShared;
                wd.ActiveWin[si] = activeWin ? 1 : 0;
                wd.AttemptAtWin[si] = activeWin ? att : 0;
                if (activeWin)
                {
                    if (att != prevAttempt) attemptWindowsLocal = 0;
                    attemptWindowsLocal++;
                    if (step.Warmup) wd.WindowsCoveredWarmupWw++; else wd.WindowsCoveredMeasuredWw++;
                }
                else
                {
                    attemptWindowsLocal = 0;
                }
                prevAttempt = activeWin ? att : 0;
                wd.AttemptWindowsAtWin[si] = activeWin ? attemptWindowsLocal : 0;

                long win0 = StopwatchT();
                int scalarB;
                long wa0 = win0, wa1 = win0;
                try
                {
                    wa0 = StopwatchT();
                    scalarB = RunWindow(out wa1);
                }
                catch (Exception ex)
                {
                    err = (err == null ? "" : err + "+") + ex.GetType().Name;
                    scalarB = -999;
                    wa1 = StopwatchT();
                }
                long win1 = StopwatchT();
                wd.Win0[si] = win0;
                wd.WinAlloc0[si] = wa0;
                wd.WinAlloc1[si] = wa1;
                wd.Win1[si] = win1;
                wd.ScalarB[si] = scalarB;
                wd.ErrorAtStep[si] = err;

                bool badThis = scalar != arrayLen + 1 || scalarB != arrayLen + 13 || err != null;
                if (badThis)
                {
                    badCum++;
                    if (step.Warmup) wd.BadWarmup++; else wd.BadMeasured++;
                }
                else if (!step.Warmup)
                {
                    wd.GoodMeasured++;
                }
                wd.BadCum[si] = badCum;
                wd.StepsRecorded = si + 1;

                shared.Barrier.SignalAndWait(); // window-done
            }
        }
        catch (Exception ex)
        {
            wd.Aborted = true;
            wd.AbortError = ex.GetType().Name;
        }
    }

    static long StopwatchT() => Stopwatch.GetTimestamp();
    static long AllocNow() => GC.GetTotalAllocatedBytes(false);
    static (int, int, int) Counts() => (GC.CollectionCount(0), GC.CollectionCount(1), GC.CollectionCount(2));

    static MemSnap Snap(string label, bool warmup, int cycle)
    {
        var info = GC.GetGCMemoryInfo();
        var c = Counts();
        return new MemSnap
        {
            Label = label, Warmup = warmup, Cycle = cycle, Tick = StopwatchT(),
            C0 = c.Item1, C1 = c.Item2, C2 = c.Item3,
            AllocApprox = GC.GetTotalAllocatedBytes(false),
            TotalMemFalse = GC.GetTotalMemory(false),
            GcIndex = info.Index, GcGeneration = info.Generation,
            HeapSizeBytes = info.HeapSizeBytes,
            FragmentedBytes = info.FragmentedBytes,
            TotalCommittedBytes = info.TotalCommittedBytes,
            TotalAvailableMemoryBytes = info.TotalAvailableMemoryBytes,
            MemoryLoadBytes = info.MemoryLoadBytes,
            HighMemoryLoadThresholdBytes = info.HighMemoryLoadThresholdBytes,
            PauseTimePercentage = info.PauseTimePercentage,
            PinnedObjectsCount = info.PinnedObjectsCount,
            FinalizationPendingCount = info.FinalizationPendingCount,
        };
    }

    static string FormatSnap(MemSnap s)
    {
        return $"label={s.Label} warmup={(s.Warmup ? 1 : 0)} cycle={s.Cycle} tick={s.Tick} counts={s.C0},{s.C1},{s.C2} alloc_approx={s.AllocApprox} total_mem_false={s.TotalMemFalse} gc_index={s.GcIndex} gc_generation={s.GcGeneration} heap_size_bytes={s.HeapSizeBytes} fragmented_bytes={s.FragmentedBytes} total_committed_bytes={s.TotalCommittedBytes} total_available_bytes={s.TotalAvailableMemoryBytes} memory_load_bytes={s.MemoryLoadBytes} high_mem_load_threshold_bytes={s.HighMemoryLoadThresholdBytes} pause_pct={s.PauseTimePercentage.ToString("R", CultureInfo.InvariantCulture)} pinned_count={s.PinnedObjectsCount} finalization_pending_count={s.FinalizationPendingCount}";
    }

    static (long, long, long) ProcStatus()
    {
        long hwm = -1, rss = -1, size = -1;
        try
        {
            foreach (var line in File.ReadLines("/proc/self/status"))
            {
                if (line.StartsWith("VmHWM:")) hwm = ParseKb(line);
                else if (line.StartsWith("VmRSS:")) rss = ParseKb(line);
                else if (line.StartsWith("VmSize:")) size = ParseKb(line);
            }
        }
        catch { }
        return (hwm, rss, size);
    }

    static long ParseKb(string line)
    {
        var parts = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        return parts.Length >= 2 && long.TryParse(parts[1], out long kb) ? kb * 1024 : -1;
    }

    static WsSnap WsRead(string label, bool warmup, int cycle)
    {
        long peak = -1, ws = -1;
        try
        {
            SelfProcess.Refresh();
            peak = SelfProcess.PeakWorkingSet64;
            ws = SelfProcess.WorkingSet64;
        }
        catch { }
        var p = ProcStatus();
        return new WsSnap
        {
            Label = label, Warmup = warmup, Cycle = cycle, Tick = StopwatchT(),
            PeakWsRefresh = peak, WsRefresh = ws,
            VmHwmBytes = p.Item1, VmRssBytes = p.Item2, VmSizeBytes = p.Item3,
        };
    }

    struct OwnerMarks
    {
        public long AllocStart, AllocEnd, SortStart, SortEnd, ReadEnd, LiveStart, LiveEnd;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    static int RunOwner(bool doLive, out OwnerMarks marks)
    {
        marks = new OwnerMarks { LiveStart = -1, LiveEnd = -1 };
        marks.AllocStart = StopwatchT();
        int[] owned = new int[arrayLen];
        marks.AllocEnd = StopwatchT();
        for (int i = 0; i < owned.Length; ++i) owned[i] = owned.Length - i;
        marks.SortStart = StopwatchT();
        Array.Sort<int>(owned);
        marks.SortEnd = StopwatchT();
        int s = owned[0] + owned[owned.Length - 1];
        marks.ReadEnd = StopwatchT();
        if (doLive)
        {
            marks.LiveStart = StopwatchT();
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            int s2 = owned[0] + owned[owned.Length - 1];
            marks.LiveEnd = StopwatchT();
            if (s2 != s) return -2;
        }
        GC.KeepAlive(owned);
        return s;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    static int RunWindow(out long allocEndTick)
    {
        int[] b = GC.AllocateUninitializedArray<int>(arrayLen, pinned: true);
        for (int i = 0; i < b.Length; i++) b[i] = i + 7;
        int s = b[0] + b[b.Length - 1];
        allocEndTick = StopwatchT();
        GC.KeepAlive(b);
        return s;
    }

    // Isolated stock example (outside the matrix; never pooled with it):
    // distinguishes work/allocation changes between snapshots from the
    // refresh of GC-bound GCMemoryInfo data, and demonstrates the
    // cached-vs-Refresh PeakWorkingSet64 semantics on Linux.
    static int ExampleMain()
    {
        Console.WriteLine($"EXAMPLE_BEGIN pid={Environment.ProcessId} version={Environment.Version} is_server_gc={GCSettings.IsServerGC} max_generation={GC.MaxGeneration} freq={Stopwatch.Frequency}");
        bool ok = true;
        var live = new List<byte[]>();
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        var s0 = Snap("ex-aftergc0", false, 0);
        Console.WriteLine("EXAMPLE_SNAP " + FormatSnap(s0));

        // No-forced-GC allocation segment: 512 KiB garbage (dropped) and
        // 256 KiB retained live, touched. No GC call is made here.
        for (int i = 0; i < 128; i++)
        {
            var g = new byte[4096];
            g[0] = 1; g[g.Length - 1] = 2;
            GC.KeepAlive(g);
        }
        for (int i = 0; i < 16; i++)
        {
            var b = new byte[16384];
            b[0] = 3; b[b.Length - 1] = 4;
            live.Add(b);
        }
        var s1 = Snap("ex-nogc-alloc", false, 0);
        Console.WriteLine("EXAMPLE_SNAP " + FormatSnap(s1));
        bool countsSame = s1.C0 == s0.C0 && s1.C1 == s0.C1 && s1.C2 == s0.C2;
        bool indexSame = s1.GcIndex == s0.GcIndex;
        long allocDelta = s1.AllocApprox - s0.AllocApprox;
        bool nogcPass = countsSame && indexSame && allocDelta > 0;
        ok = ok && nogcPass;
        Console.WriteLine($"EXAMPLE_CHECK nogc_segment counts_unchanged={(countsSame ? 1 : 0)} gcindex_unchanged={(indexSame ? 1 : 0)} alloc_delta={allocDelta} total_mem_delta={s1.TotalMemFalse - s0.TotalMemFalse} heap_size_delta={s1.HeapSizeBytes - s0.HeapSizeBytes} result={(nogcPass ? "pass" : "fail")}");

        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        var s2 = Snap("ex-aftergc1", false, 0);
        Console.WriteLine("EXAMPLE_SNAP " + FormatSnap(s2));
        bool gcPass = s2.GcIndex > s1.GcIndex;
        ok = ok && gcPass;
        Console.WriteLine($"EXAMPLE_CHECK forced_gc gcindex_before={s1.GcIndex} gcindex_after={s2.GcIndex} advanced={(gcPass ? 1 : 0)} result={(gcPass ? "pass" : "fail")}");

        // Live growth segment (may trigger ephemeral GCs; recorded, not forced).
        for (int i = 0; i < 64; i++)
        {
            var b = new byte[65536];
            b[0] = 5; b[b.Length - 1] = 6;
            live.Add(b);
        }
        var s3 = Snap("ex-live-growth", false, 0);
        Console.WriteLine("EXAMPLE_SNAP " + FormatSnap(s3));
        Console.WriteLine($"EXAMPLE_LIVE growth_alloc_delta={s3.AllocApprox - s2.AllocApprox} growth_total_mem_delta={s3.TotalMemFalse - s2.TotalMemFalse} growth_counts_delta={(s3.C0 - s2.C0)},{(s3.C1 - s2.C1)},{(s3.C2 - s2.C2)}");

        long apprBefore = GC.GetTotalAllocatedBytes(false);
        long precise = GC.GetTotalAllocatedBytes(true);
        long apprAfter = GC.GetTotalAllocatedBytes(false);
        Console.WriteLine($"EXAMPLE_PRECISE approx_before={apprBefore} precise={precise} approx_after={apprAfter} approx_minus_precise={(apprAfter - precise)}");

        // PeakWorkingSet64 cached-vs-Refresh semantics (no Refresh before
        // the first two reads; Refresh is explicit afterwards).
        long peak1 = -1, peak2 = -1, peak3 = -1, ws3 = -1;
        try { peak1 = SelfProcess.PeakWorkingSet64; } catch { }
        for (int i = 0; i < 256; i++)
        {
            var b = new byte[65536];
            b[0] = 7; b[b.Length - 1] = 8;
            live.Add(b);
        }
        try { peak2 = SelfProcess.PeakWorkingSet64; } catch { }
        var stMid = ProcStatus();
        try
        {
            SelfProcess.Refresh();
            peak3 = SelfProcess.PeakWorkingSet64;
            ws3 = SelfProcess.WorkingSet64;
        }
        catch { }
        var stEnd = ProcStatus();
        Console.WriteLine($"EXAMPLE_PEAKWS peak_initial_no_refresh={peak1} peak_after_touch_no_refresh={peak2} vmhwm_after_touch_no_refresh={stMid.Item1} vmrss_after_touch_no_refresh={stMid.Item2} peak_after_refresh={peak3} ws_after_refresh={ws3} vmhwm_at_refresh_reads={stEnd.Item1} vmrss_at_refresh_reads={stEnd.Item2}");

        // Executed availability check for candidate snapshot APIs on this
        // runtime (reflection dump; no call is made through them here).
        string props = string.Join(",", typeof(GCMemoryInfo).GetProperties().Select(p => p.Name).OrderBy(n => n));
        bool hasSnapshot = typeof(GC).GetMethod("GetGCSnapshot") != null;
        bool hasHeapStats = false;
        try { hasHeapStats = System.Type.GetType("System.GCHeapStats, System.Private.CoreLib") != null; } catch { }
        Console.WriteLine($"EXAMPLE_API gcmemoryinfo_properties=[{props}] gc_getgcsnapshot_method={(hasSnapshot ? "present" : "absent")} gcheapstats_type={(hasHeapStats ? "present" : "absent")}");

        GC.KeepAlive(live);
        Console.WriteLine($"EXAMPLE_END result={(ok ? "pass" : "fail")}");
        return ok ? 0 : 41;
    }

    // Sustained variant used only for the periodic-counters attempt:
    // repeated live-growth bursts with snapshots over ~6 seconds.
    static int ExampleLongMain()
    {
        Console.WriteLine($"EXAMPLE_LONG_BEGIN pid={Environment.ProcessId} version={Environment.Version} freq={Stopwatch.Frequency}");
        var live = new List<byte[]>();
        GC.Collect(2, GCCollectionMode.Forced, blocking: true);
        Console.WriteLine("EXAMPLE_SNAP " + FormatSnap(Snap("exlong-start", false, 0)));
        for (int burst = 1; burst <= 12; burst++)
        {
            for (int i = 0; i < 32; i++)
            {
                var b = new byte[65536];
                b[0] = (byte)burst; b[b.Length - 1] = 9;
                live.Add(b);
            }
            var s = Snap("exlong-burst" + burst, false, burst);
            Console.WriteLine("EXAMPLE_SNAP " + FormatSnap(s));
            Thread.Sleep(500);
        }
        Console.WriteLine("EXAMPLE_LONG_END bursts=12");
        GC.KeepAlive(live);
        return 0;
    }

    static string Mapping(string needle)
    {
        try
        {
            foreach (var line in File.ReadLines("/proc/self/maps"))
            {
                if (line.Contains(needle))
                {
                    var fields = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                    return fields.Length > 0 ? fields[fields.Length - 1] : needle;
                }
            }
        }
        catch { }
        return "MISSING-" + needle;
    }
}
