#nullable disable
using System;
using System.Diagnostics;
using System.Diagnostics.Tracing;
using System.IO;
using System.Runtime;
using System.Runtime.CompilerServices;

// B11 (issue #111, R111-2) phase-attribution probe, tracked isolated experiment.
// One B5 cell only: int[4096], one working thread (main), 20 cycles.
//   variant=stock  : no no-GC region (entry/exit are the same marker
//                    boundaries around a no-op, so phase marking exists
//                    under the same names in both variants)
//   variant=region : window wrapped in GC.TryStartNoGCRegion(1 MiB,
//                    disallowFullBlockingGC:true), EndNoGCRegion only
//                    when the attempt returned true.
// Workload per cycle: int[4096] alloc -> descending fill -> Array.Sort ->
// scalar (4097); pinned int[4096] fill/read (4109). Schedule identical in
// both variants: forced blocking Gen2 on the live owner at cycle 10
// (before the window) and forced blocking Gen2 POST after every cycle
// (after the exit point). Entry/exit outcomes (started / returned-false /
// threw-<type> / not-called-* / skipped-stock) are recorded per cycle in
// stdout and as outcome codes in trace markers; a failed entry is a
// measured outcome kept in the series, never retried or discarded.
// Joint trace: PhaseLog is a System.Diagnostics.Tracing.EventSource
// provider ("Kolt.Issue111.Phase", Informational, default keyword;
// enabled by the all-ones keyword mask in the collect command). Collecting
// it in the same dotnet-trace EventPipe session as the runtime GC events
// puts probe markers and GC events on the one rel_ms timeline of that
// trace; no Stopwatch-to-trace clock calibration is used for attribution.
// This probe NEVER releases or reuses a managed object early, never
// loads a scratch collector, and performs no reclamation. Memory is not
// measured in B11 (no WorkingSet/heap-peak claim is made here).

[EventSource(Name = "Kolt.Issue111.Phase")]
sealed class PhaseLog : EventSource
{
    public static readonly PhaseLog Log = new PhaseLog();

    [Event(1, Level = EventLevel.Informational)]
    public void ProcessBegin(int variantCode, int pid) { WriteEvent(1, variantCode, pid); }
    [Event(2, Level = EventLevel.Informational)]
    public void CycleBegin(int cycle) { WriteEvent(2, cycle); }
    [Event(3, Level = EventLevel.Informational)]
    public void LiveBegin(int cycle) { WriteEvent(3, cycle); }
    [Event(4, Level = EventLevel.Informational)]
    public void LiveEnd(int cycle) { WriteEvent(4, cycle); }
    [Event(5, Level = EventLevel.Informational)]
    public void EntryBegin(int cycle) { WriteEvent(5, cycle); }
    [Event(6, Level = EventLevel.Informational)]
    public void EntryEnd(int cycle, int outcomeCode) { WriteEvent(6, cycle, outcomeCode); }
    [Event(7, Level = EventLevel.Informational)]
    public void WindowBegin(int cycle) { WriteEvent(7, cycle); }
    [Event(8, Level = EventLevel.Informational)]
    public void WindowEnd(int cycle) { WriteEvent(8, cycle); }
    [Event(9, Level = EventLevel.Informational)]
    public void ExitBegin(int cycle) { WriteEvent(9, cycle); }
    [Event(10, Level = EventLevel.Informational)]
    public void ExitEnd(int cycle, int outcomeCode) { WriteEvent(10, cycle, outcomeCode); }
    [Event(11, Level = EventLevel.Informational)]
    public void PostBegin(int cycle) { WriteEvent(11, cycle); }
    [Event(12, Level = EventLevel.Informational)]
    public void PostEnd(int cycle) { WriteEvent(12, cycle); }
    [Event(13, Level = EventLevel.Informational)]
    public void CycleEnd(int cycle, int scalar, int scalarB, int badCum) { WriteEvent(13, cycle, scalar, scalarB, badCum); }
    [Event(14, Level = EventLevel.Informational)]
    public void ProcessEnd(int badCount, int c0, int c1, int c2) { WriteEvent(14, badCount, c0, c1, c2); }
}

static class Program
{
    const int Cycles = 20;
    const long RegionBudgetBytes = 1 << 20;
    static int bad;
    static int badCount;
    static int entryStarted;
    static int entryReturnedFalse;
    static int entryThrew;
    static int exitEnded;
    static int exitThrew;

    struct OwnerMarks
    {
        public long AllocStart, AllocEnd, SortStart, SortEnd, ReadEnd, LiveStart, LiveEnd;
    }

    static int OutcomeCode(string outcome)
    {
        if (outcome == "started" || outcome == "ended") return 1;
        if (outcome == "returned-false" || outcome == "not-called-not-started") return 2;
        if (outcome.StartsWith("threw-")) return 3;
        return 0; // skipped-stock
    }

    static int Main(string[] args)
    {
        string variant = args.Length == 1 ? args[0] : "";
        string gcPathKnob = AppContext.GetData("System.GC.Path")?.ToString() ?? "null";
        Console.WriteLine($"ENV variant={variant} version={Environment.Version} framework={System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription.Replace(' ', '_')} osver={Environment.OSVersion.Version} osarch={System.Runtime.InteropServices.RuntimeInformation.OSArchitecture} processarch={System.Runtime.InteropServices.RuntimeInformation.ProcessArchitecture} is_server_gc={GCSettings.IsServerGC} latency_mode={GCSettings.LatencyMode} max_generation={GC.MaxGeneration} processor_count={Environment.ProcessorCount} libclrgc_map={Mapping("libclrgc.so")} libcoreclr_map={Mapping("libcoreclr.so")} gc_path_knob={gcPathKnob} dotnet_roll_forward_env={(Environment.GetEnvironmentVariable("DOTNET_ROLL_FORWARD") ?? "unset")} freq={Stopwatch.Frequency} pid={Environment.ProcessId}");
        if (variant != "stock" && variant != "region")
        {
            Console.WriteLine($"CONFIG variant={variant} result=invalid-variant cycles=0");
            return 2;
        }
        Console.WriteLine($"CONFIG variant={variant} cycles={Cycles} array_len=4096 region_budget_bytes={RegionBudgetBytes} disallow_full_blocking_gc=true gate=b11-major10-workstation-not-original-exact-10.0.0 marker_provider=Kolt.Issue111.Phase freq={Stopwatch.Frequency}");
        if (Environment.Version.Major != 10 || GCSettings.IsServerGC || GC.MaxGeneration != 2)
        {
            Console.WriteLine($"GATE_REFUSED variant={variant} version={Environment.Version} is_server_gc={GCSettings.IsServerGC} max_generation={GC.MaxGeneration} cycles_executed=0");
            return 10;
        }

        var log = PhaseLog.Log;
        int variantCode = variant == "region" ? 1 : 0;
        log.ProcessBegin(variantCode, Environment.ProcessId);

        long allocStart = GC.GetTotalAllocatedBytes(false);
        long seriesStart = StopwatchT();
        for (int cycle = 1; cycle <= Cycles; cycle++)
        {
            log.CycleBegin(cycle);
            long ts0 = StopwatchT();
            var cStart = Counts();
            bool forcedLive = cycle == 10;
            int scalar = RunOwner(forcedLive, cycle, out long forcedTicks, out OwnerMarks marks);
            long p0End = StopwatchT();
            var cAfterP0 = Counts();
            if (scalar != 4097) { bad = 12; badCount++; }

            string entryOutcome = "skipped-stock";
            bool entryOk = false;
            long entry0 = StopwatchT();
            log.EntryBegin(cycle);
            if (variant == "region")
            {
                try
                {
                    entryOk = GC.TryStartNoGCRegion(RegionBudgetBytes, disallowFullBlockingGC: true);
                    entryOutcome = entryOk ? "started" : "returned-false";
                    if (entryOk) entryStarted++; else entryReturnedFalse++;
                }
                catch (Exception ex)
                {
                    entryOk = false;
                    entryOutcome = "threw-" + ex.GetType().Name;
                    entryThrew++;
                }
            }
            log.EntryEnd(cycle, OutcomeCode(entryOutcome));
            long entry1 = StopwatchT();
            var cAfterEntry = Counts();

            long win0 = StopwatchT();
            var cWinA = Counts();
            log.WindowBegin(cycle);
            long winAlloc0 = StopwatchT();
            int[] b = GC.AllocateUninitializedArray<int>(4096, pinned: true);
            for (int i = 0; i < b.Length; i++) b[i] = i + 7;
            long scalarB = b[0] + b[b.Length - 1];
            long winAlloc1 = StopwatchT();
            var cWinB = Counts();
            long win1 = StopwatchT();
            log.WindowEnd(cycle);
            GC.KeepAlive(b);
            b = null;
            if (scalarB != 4109) { bad = 29; badCount++; }

            string exitOutcome;
            long exit0 = StopwatchT();
            log.ExitBegin(cycle);
            if (variant == "stock")
            {
                exitOutcome = "skipped-stock";
            }
            else if (!entryOk)
            {
                exitOutcome = "not-called-not-started";
            }
            else
            {
                try
                {
                    GC.EndNoGCRegion();
                    exitOutcome = "ended";
                    exitEnded++;
                }
                catch (Exception ex)
                {
                    exitOutcome = "threw-" + ex.GetType().Name;
                    exitThrew++;
                }
            }
            log.ExitEnd(cycle, OutcomeCode(exitOutcome));
            long exit1 = StopwatchT();
            var cAfterExit = Counts();

            long post0 = StopwatchT();
            log.PostBegin(cycle);
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            log.PostEnd(cycle);
            long post1 = StopwatchT();
            var cAfterPost = Counts();
            long cycleEnd = StopwatchT();
            log.CycleEnd(cycle, scalar, (int)scalarB, badCount);

            long liveTicks = forcedLive ? (marks.LiveEnd - marks.LiveStart) : 0;
            long p0Ticks = p0End - ts0;
            Console.WriteLine($"CYCLE variant={variant} cycle={cycle} ts0={ts0} alloc0={marks.AllocStart} alloc1={marks.AllocEnd} sort0={marks.SortStart} sort1={marks.SortEnd} read1={marks.ReadEnd} live0={marks.LiveStart} live1={marks.LiveEnd} p0end={p0End} entry0={entry0} entry1={entry1} entry={entryOutcome} win0={win0} winalloc0={winAlloc0} winalloc1={winAlloc1} win1={win1} exit0={exit0} exit1={exit1} exit={exitOutcome} post0={post0} post1={post1} cycleend={cycleEnd} d_alloc={marks.AllocEnd - marks.AllocStart} d_sort={marks.SortEnd - marks.SortStart} d_read={marks.ReadEnd - marks.SortEnd} d_live={liveTicks} d_entry={entry1 - entry0} d_winalloc={winAlloc1 - winAlloc0} d_win={win1 - win0} d_exit={exit1 - exit0} d_post={post1 - post0} d_total={cycleEnd - ts0} p0={p0Ticks - forcedTicks} p1={forcedTicks} scalar={scalar} scalarB={scalarB} cstart={cStart.Item1},{cStart.Item2},{cStart.Item3} cafterp0={cAfterP0.Item1},{cAfterP0.Item2},{cAfterP0.Item3} cafterentry={cAfterEntry.Item1},{cAfterEntry.Item2},{cAfterEntry.Item3} winA={cWinA.Item1},{cWinA.Item2},{cWinA.Item3} winB={cWinB.Item1},{cWinB.Item2},{cWinB.Item3} cafterexit={cAfterExit.Item1},{cAfterExit.Item2},{cAfterExit.Item3} cafterpost={cAfterPost.Item1},{cAfterPost.Item2},{cAfterPost.Item3} bad={bad} bad_count={badCount}");
            Console.Error.WriteLine($"cycle_done {cycle}");
            Console.Error.Flush();
        }
        long allocEnd = GC.GetTotalAllocatedBytes(false);
        long seriesTicks = StopwatchT() - seriesStart;
        var cFin = Counts();
        int regionAnomalies = entryThrew + exitThrew;
        log.ProcessEnd(badCount, cFin.Item1, cFin.Item2, cFin.Item3);
        Console.WriteLine($"SERIES variant={variant} cycles={Cycles} ticks={seriesTicks} alloc_delta={allocEnd - allocStart} counts={cFin.Item1},{cFin.Item2},{cFin.Item3} bad={bad} bad_count={badCount} entry_started={entryStarted} entry_false={entryReturnedFalse} entry_threw={entryThrew} exit_ended={exitEnded} exit_threw={exitThrew} region_anomalies={regionAnomalies} freq={Stopwatch.Frequency}");
        return badCount == 0 ? 0 : 40 + bad;
    }

    static long StopwatchT() => Stopwatch.GetTimestamp();
    static (int, int, int) Counts() => (GC.CollectionCount(0), GC.CollectionCount(1), GC.CollectionCount(2));

    [MethodImpl(MethodImplOptions.NoInlining)]
    static int RunOwner(bool forcedLive, int cycle, out long forcedTicks, out OwnerMarks marks)
    {
        forcedTicks = 0;
        marks = new OwnerMarks { LiveStart = -1, LiveEnd = -1 };
        marks.AllocStart = StopwatchT();
        int[] owned = new int[4096];
        marks.AllocEnd = StopwatchT();
        for (int i = 0; i < owned.Length; ++i) owned[i] = owned.Length - i;
        marks.SortStart = StopwatchT();
        Array.Sort<int>(owned);
        marks.SortEnd = StopwatchT();
        int s = owned[0] + owned[owned.Length - 1];
        marks.ReadEnd = StopwatchT();
        if (forcedLive)
        {
            marks.LiveStart = StopwatchT();
            PhaseLog.Log.LiveBegin(cycle);
            long t0 = StopwatchT();
            GC.Collect(2, GCCollectionMode.Forced, blocking: true);
            forcedTicks = StopwatchT() - t0;
            PhaseLog.Log.LiveEnd(cycle);
            marks.LiveEnd = StopwatchT();
            int s2 = owned[0] + owned[owned.Length - 1];
            if (s2 != s) return -2;
        }
        GC.KeepAlive(owned);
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
