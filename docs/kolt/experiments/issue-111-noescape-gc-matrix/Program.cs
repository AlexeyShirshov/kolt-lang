#nullable disable
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Diagnostics.Tracing;
using System.IO;
using System.Runtime;
using System.Runtime.CompilerServices;
using System.Threading;

// B7 (issue #111) limited stock matrix, tracked isolated experiment.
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

// Share phase names, event IDs and outcome codes with the B11 PhaseProbe.
// The matrix adds worker (-1 = coordinator) and warmup (cycle numbers restart).
// Markers delimit intervals only; they do not correlate Triggered with Start.
[EventSource(Name = "Kolt.Issue111.Phase")]
sealed class MatrixPhaseLog : EventSource
{
    [Event(3, Level = EventLevel.Informational)]
    public void LiveBegin(int cycle, int worker, int warmup) => WriteEvent(3, cycle, worker, warmup);
    [Event(4, Level = EventLevel.Informational)]
    public void LiveEnd(int cycle, int worker, int warmup) => WriteEvent(4, cycle, worker, warmup);
    [Event(5, Level = EventLevel.Informational)]
    public void EntryBegin(int cycle, int worker, int warmup) => WriteEvent(5, cycle, worker, warmup);
    [Event(6, Level = EventLevel.Informational)]
    public void EntryEnd(int cycle, int worker, int warmup, int outcomeCode) => WriteEvent(6, cycle, worker, warmup, outcomeCode);
    [Event(7, Level = EventLevel.Informational)]
    public void WindowBegin(int cycle, int worker, int warmup) => WriteEvent(7, cycle, worker, warmup);
    [Event(8, Level = EventLevel.Informational)]
    public void WindowEnd(int cycle, int worker, int warmup) => WriteEvent(8, cycle, worker, warmup);
    [Event(9, Level = EventLevel.Informational)]
    public void ExitBegin(int cycle, int worker, int warmup) => WriteEvent(9, cycle, worker, warmup);
    [Event(10, Level = EventLevel.Informational)]
    public void ExitEnd(int cycle, int worker, int warmup, int outcomeCode) => WriteEvent(10, cycle, worker, warmup, outcomeCode);
    [Event(11, Level = EventLevel.Informational)]
    public void PostBegin(int cycle, int worker, int warmup) => WriteEvent(11, cycle, worker, warmup);
    [Event(12, Level = EventLevel.Informational)]
    public void PostEnd(int cycle, int worker, int warmup) => WriteEvent(12, cycle, worker, warmup);
    [Event(15, Level = EventLevel.Informational)]
    public void WorkBegin(int cycle, int worker, int warmup) => WriteEvent(15, cycle, worker, warmup);
    [Event(16, Level = EventLevel.Informational)]
    public void WorkEnd(int cycle, int worker, int warmup) => WriteEvent(16, cycle, worker, warmup);
}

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
    static MatrixPhaseLog phaseLog;
    static Shared shared;
    static List<StepInfo> steps;
    static WorkerData[] workerData;

    static int Main(string[] args)
    {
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
        Console.WriteLine($"ENV variant={variant} array_len={arrayLen} workers={workers} regime={regime} cycles={cycles} warmup_cycles={warmupCycles} version={Environment.Version} framework={System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription.Replace(' ', '_')} osver={Environment.OSVersion.Version} osarch={System.Runtime.InteropServices.RuntimeInformation.OSArchitecture} processarch={System.Runtime.InteropServices.RuntimeInformation.ProcessArchitecture} is_server_gc={GCSettings.IsServerGC} latency_mode={GCSettings.LatencyMode} max_generation={GC.MaxGeneration} processor_count={Environment.ProcessorCount} libclrgc_map={Mapping("libclrgc.so")} libcoreclr_map={Mapping("libcoreclr.so")} gc_path_knob={gcPathKnob} dotnet_roll_forward_env={(Environment.GetEnvironmentVariable("DOTNET_ROLL_FORWARD") ?? "unset")} freq={Stopwatch.Frequency}");
        Console.WriteLine($"CONFIG variant={variant} array_len={arrayLen} workers={workers} regime={regime} cycles={cycles} warmup_cycles={warmupCycles} group_size={GroupSize} live_cycle={LiveCycle} live_rule=forced-regime-cycle10-worker0-only post_rule=forced-regime-group-last region_budget_bytes={RegionBudgetBytes} disallow_full_blocking_gc=true gate=b7-major10-workstation-not-original-exact-10.0.0 freq={Stopwatch.Frequency}");
        if (Environment.Version.Major != 10 || GCSettings.IsServerGC || GC.MaxGeneration != 2)
        {
            Console.WriteLine($"GATE_REFUSED variant={variant} version={Environment.Version} is_server_gc={GCSettings.IsServerGC} max_generation={GC.MaxGeneration} cycles_executed=0");
            return 10;
        }

        if (Environment.GetEnvironmentVariable("KOLT_ISSUE111_PHASE_MARKERS") == "1")
            phaseLog = new MatrixPhaseLog();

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
                measuredBaselineTaken = true;
            }

            long round0 = StopwatchT();
            var cStart = Counts();
            shared.Barrier.SignalAndWait(); // start rendezvous

            shared.Barrier.SignalAndWait(); // p0-done rendezvous (arrive early, wait for workers)
            var cBeforeEntry = Counts();

            bool entrySched = variant == "perwindow" || (variant == "amortized" && step.GroupFirst);
            bool exitSched = variant == "perwindow" || (variant == "amortized" && step.GroupLast);
            string entryOutcome = null;
            bool entryOk = false;
            long entry0 = StopwatchT();
            phaseLog?.EntryBegin(step.Cycle, -1, step.Warmup ? 1 : 0);
            try
            {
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
            }
            finally
            {
                phaseLog?.EntryEnd(step.Cycle, -1, step.Warmup ? 1 : 0, PhaseOutcome(entryOutcome));
            }
            long entry1 = StopwatchT();
            var cAfterEntry = Counts();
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
            if (activeWin && cAfterWindow.Item1 > cAfterEntry.Item1) attemptWindowCollection = true;

            long exit0 = StopwatchT();
            long aexit = AllocNow();
            string exitOutcome = null;
            phaseLog?.ExitBegin(step.Cycle, -1, step.Warmup ? 1 : 0);
            try
            {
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
            }
            finally
            {
                phaseLog?.ExitEnd(step.Cycle, -1, step.Warmup ? 1 : 0, PhaseOutcome(exitOutcome));
            }
            long exit1 = StopwatchT();
            var cAfterExit = Counts();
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
                phaseLog?.PostBegin(step.Cycle, -1, step.Warmup ? 1 : 0);
                try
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
                finally
                {
                    phaseLog?.PostEnd(step.Cycle, -1, step.Warmup ? 1 : 0);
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

        foreach (var t in threads) t.Join();
        shared.Barrier.Dispose();

        // Format and print (outside all rounds/regions).
        foreach (var r in rounds)
        {
            var s = r.Step;
            Console.WriteLine($"ROUND variant={variant} array_len={arrayLen} workers={workers} regime={regime} warmup={(s.Warmup ? 1 : 0)} cycle={s.Cycle} group={s.Group} group_pos={s.GroupPos} group_first={(s.GroupFirst ? 1 : 0)} group_last={(s.GroupLast ? 1 : 0)} post_sched={(s.PostSched ? 1 : 0)} live_sched={(s.Live ? 1 : 0)} round0={r.Round0} prewin={r.PreWin} wdone={r.WDone} roundend={r.RoundEnd} entry0={r.Entry0} entry1={r.Entry1} entry_sched={(r.EntrySched ? 1 : 0)} entry={r.EntryOutcome} attempt={r.Attempt} aentry={r.AEntry} region_active_win={(r.RegionActiveWin ? 1 : 0)} attempt_windows_ww={r.AttemptWindowsWw} windows_covered_cum_ww={r.WindowsCoveredCumWw} exit0={r.Exit0} aexit={r.AExit} exit1={r.Exit1} exit_sched={(r.ExitSched ? 1 : 0)} exit={r.ExitOutcome} post0={r.Post0} post1={r.Post1} post={r.PostOutcome} apost={r.Apost} d_total={r.RoundEnd - r.Round0} d_entry={r.Entry1 - r.Entry0} d_exit={r.Exit1 - r.Exit0} d_post={r.Post1 - r.Post0} cstart={r.CStart.Item1},{r.CStart.Item2},{r.CStart.Item3} cbeforeentry={r.CBeforeEntry.Item1},{r.CBeforeEntry.Item2},{r.CBeforeEntry.Item3} cafterentry={r.CAfterEntry.Item1},{r.CAfterEntry.Item2},{r.CAfterEntry.Item3} cafterwindow={r.CAfterWindow.Item1},{r.CAfterWindow.Item2},{r.CAfterWindow.Item3} cafterexit={r.CAfterExit.Item1},{r.CAfterExit.Item2},{r.CAfterExit.Item3} cafterpost={r.CAfterPost.Item1},{r.CAfterPost.Item2},{r.CAfterPost.Item3} mem_end={r.MemEnd} ws_end={r.WsEnd}");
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
        Console.WriteLine($"SERIES variant={variant} array_len={arrayLen} workers={workers} regime={regime} cycles={cycles} warmup_cycles={warmupCycles} ticks_wall_measured={(measuredWallStart >= 0 ? measuredWallEnd - measuredWallStart : 0)} alloc_delta_measured={allocMeasuredEnd - allocMeasuredStart} counts_start_measured={countsMeasuredStart.Item1},{countsMeasuredStart.Item2},{countsMeasuredStart.Item3} counts_final={countsFinal.Item1},{countsFinal.Item2},{countsFinal.Item3} bad_total={badTotal} good_worker_cycles_measured={goodMeasuredTotal} entry_sched_measured={eSchedM} entry_started_measured={eStartedM} entry_false_measured={eFalseM} entry_threw_measured={eThrewM} entry_sched_warmup={eSchedW} entry_started_warmup={eStartedW} attempts_started_total={(eStartedM + eStartedW)} exit_sched_measured={xSchedM} exit_ended_measured={xEndedM} exit_notcalled_measured={xNotCalledM} exit_threw_measured={xThrewM} exit_sched_warmup={xSchedW} exit_ended_warmup={xEndedW} windows_requested_ww_measured={windowsReqWw} windows_covered_ww_measured={windowsCoveredMeasuredWw} windows_indeterminate_ww_measured={windowsIndeterminateMeasuredWw} windows_indeterminate_ww_warmup={windowsIndeterminateWarmupWw} region_active_end={(regionActive ? 1 : 0)} mem_after={memAfter} mem_observed_max_lowerbound={memObservedMax} ws_after={wsAfter} ws_observed_max_sparse={wsObservedMax} freq={Stopwatch.Frequency}");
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
                phaseLog?.WorkBegin(step.Cycle, id, step.Warmup ? 1 : 0);
                try
                {
                    try
                    {
                        bool doLive = step.Live && id == 0;
                        scalar = RunOwner(doLive, step, id, out marks);
                    }
                    catch (Exception ex)
                    {
                        err = ex.GetType().Name;
                        scalar = -999;
                        marks = new OwnerMarks { LiveStart = -1, LiveEnd = -1, AllocStart = p0Start, AllocEnd = p0Start, SortStart = p0Start, SortEnd = p0Start, ReadEnd = p0Start };
                    }
                }
                finally
                {
                    phaseLog?.WorkEnd(step.Cycle, id, step.Warmup ? 1 : 0);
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
                phaseLog?.WindowBegin(step.Cycle, id, step.Warmup ? 1 : 0);
                try
                {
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
                }
                finally
                {
                    phaseLog?.WindowEnd(step.Cycle, id, step.Warmup ? 1 : 0);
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

    static int PhaseOutcome(string outcome) => outcome switch
    {
        "skipped-stock" or "not-scheduled" => 0,
        "started" or "ended" => 1,
        "returned-false" or "not-called-not-started" => 2,
        _ => 3,
    };

    static long StopwatchT() => Stopwatch.GetTimestamp();
    static long AllocNow() => GC.GetTotalAllocatedBytes(false);
    static (int, int, int) Counts() => (GC.CollectionCount(0), GC.CollectionCount(1), GC.CollectionCount(2));

    struct OwnerMarks
    {
        public long AllocStart, AllocEnd, SortStart, SortEnd, ReadEnd, LiveStart, LiveEnd;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    static int RunOwner(bool doLive, StepInfo step, int id, out OwnerMarks marks)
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
            phaseLog?.LiveBegin(step.Cycle, id, step.Warmup ? 1 : 0);
            try
            {
                GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            }
            finally
            {
                phaseLog?.LiveEnd(step.Cycle, id, step.Warmup ? 1 : 0);
            }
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
