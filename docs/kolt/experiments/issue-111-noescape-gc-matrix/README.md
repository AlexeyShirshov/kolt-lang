# Issue #111 — limited stock no-GC-region matrix (preliminary)

Isolated experiment on the **unchanged stock .NET runtime** (installed
shared framework; recorded per run in the probe `ENV` line). No scratch
collector is built or loaded, no early reclamation/reuse is performed,
and no production/toolchain file is changed. All numbers produced by
this package are **preliminary** measurements on stock (step B7 of the
#110/#111 campaign); they do not reproduce the historical scratch
prototype, do not establish safe release→reuse, and invent no parity
tolerance. The accepted #110 conclusion carried into this package is a
scoped NO-GO for the investigated external early-release path on stock
CoreCLR (see `REPORT.md`). Step B8 synthesised the accepted B5–B7 results
without new runs or code changes; see the per-criterion residuals map in
`REPORT.md` (`## Карта критериев #111 и остатки`).

## Probe

`Program.cs` (`MatrixProbe`) parameters:

```
MatrixProbe <stock|perwindow|amortized> <array_len> <workers 1..8>
            <forced|noforced> <cycles> <warmup_cycles>
```

- Worker threads execute the tasks; the main thread is a coordinator
  only (barrier rendezvous, the single process-wide no-GC region
  entry/exit, boundary POST, snapshots). Workers never call
  `TryStartNoGCRegion`/`EndNoGCRegion`: in multithreaded cells the
  region is one process-wide state, never nested or per-thread.
- Per worker task: owner `int[len]` allocate → descending fill →
  `Array.Sort` → scalar read (expected `len+1`); pinned window
  `int[len]` fill/read (expected `len+13`).
- Rounds are synchronized by one `Barrier(workers+1)` (start →
  p0-done → pre-window → window-done). The coordinator performs the
  scheduled entry between p0-done and pre-window and the scheduled
  exit + boundary POST after window-done.
- Groups of 3 cycles. Boundary POST (forced blocking gen2) only at
  group-last cycles, only in the `forced` regime, after the scheduled
  exit point. Live forced collection (forced regime, cycle 10,
  worker 0, owner live in p0) never runs inside an active region.
  `noforced` contains no test `GC.Collect` at all; spontaneous runtime
  collections are still observed via snapshots/events.
- Variants: `stock` (no region calls, no-op boundary markers),
  `perwindow` (entry/exit every round), `amortized` (entry at
  group-first, exit at group-last if started). Exactly one scheduled
  attempt per entry point, no retries; returned-false/thrown entries
  are recorded, that cycle/group runs uncovered and is counted.
  Coverage accounting: a worker-window is credited as covered only
  when its attempt's scheduled exit completes without throwing **and**
  no counted collection occurred in the window segment while the
  attempt was active; such attempts are reported as
  `windows_indeterminate_ww_measured/warmup` in `SERIES`, never as
  covered. `WORKER`/`WORKER_SERIES` carry raw active-window
  observations (`windows_active*`); coordinator `ROUND`
  `windows_covered_cum_ww` and `SERIES` `windows_covered_ww_measured`
  carry credited coverage only. (Frozen matrix journals were produced
  by the pre-fix probe, whose `windows_covered_*` counted active
  windows; the corrective analysis of step B7 recomputes credited
  coverage from those raw journals — see `REPORT.md`.)
- Budget (uniform, frozen before measurements):
  `GC.TryStartNoGCRegion(1048576, disallowFullBlockingGC: true)` —
  requested budget, not allocated bytes and not heap size.
- Warmup rounds (own groups, no live) precede the measured baseline;
  allocation and generation-count baselines are taken after warmup.
- Precondition gate (B5/B6 rationale, not the historical exact-10.0.0
  gate): .NET major 10, workstation GC, MaxGeneration 2; refusal
  exits 10, zero cycles.
- Exit 0 iff every worker scalar check held in every round (warmup +
  measured). Entry/exit failures are counted in `SERIES` and never
  discard a round. Output lines: `ENV`, `CONFIG`, `ROUND`
  (coordinator per round, warmup and measured), `WORKER` (per worker
  per round), `ATTEMPT`, `WORKER_SERIES`, `SERIES`. Timestamps are
  raw `Stopwatch` ticks; convert with the printed `Stopwatch.Frequency`.

`GcParse/` is the same TSV parser contract as the accepted B5/B6
parsers (one TSV line per trace event, then `TOTAL_EVENTS`).

## Frozen matrix (settings fixed before measurement runs)

- Sizes: `4096`, `8192` (both below the 85,000-byte LOH threshold; no
  LOH/SOH placement is attributed without observation).
- Workers: `1`, `4` (+ coordinator main thread).
- Regimes: `forced`, `noforced` (8 cells × 3 variants = 24 configs).
- Untraced: 3 independent processes per config, rep-major interleaved;
  each process 6 warmup + 20 measured rounds.
- Traced: 1 process per config (`dotnet-trace collect --profile
  gc-collect --format Chromium --show-child-io` from process start),
  compared only traced-vs-traced, never pooled with untraced.
- Long run (pre-specified cell 4096×4×forced): `stock` and `amortized`,
  30000 measured rounds (+6 warmup) each — the sustained runs recorded
  in `REPORT.md`. Expected outcomes of those runs: 120000/120000 correct
  worker cycles with `bad_total=0` in each variant (walls 28.730 s stock,
  35.057 s amortized); amortized entry 10000/10000 started, exit
  10000/10000 ended, covered 120000/120000 requested worker windows. The
  earlier 1000-round probe in the same cell (0.427 s stock / 0.504 s
  amortized) is a short probe, not sustained stress.
- Smoke runs precede the final series and are disclosed, never pooled.

Metric definitions, attribution rules (leave-disputed-out clock
calibration, bounds instead of imputation), percentile method and the
exact cell/order list are frozen in the step freeze record referenced
by `REPORT.md`; amortization is evaluated only within a matching cell,
never across regimes, sizes or thread counts. Steady latency is reported
as p50/p99/observed max: nearest-rank percentiles and the sample maximum
computed from the same pooled raw round row (steady n=54; at n=54 the
nearest-rank p99 coincides with the sample maximum by construction —
the sample maximum is not a worst-case bound). Region budget, allocation
estimates (`GetTotalAllocatedBytes(false)` delta over the stated measured
interval), sampled heap maxima and sparse working-set maxima are distinct
magnitudes; sampled maxima are observed lower bounds, not peaks. Reuse
is `n/a` for the stock variants, never zero. GC event durations
(`GC/Start→GC/Stop`) are not pauses; pauses come only from observed
process-wide `SuspendEEStart→RestartEEStart` intervals.

## Build and run (from the issue-111 worktree root)

```
dotnet build docs/kolt/experiments/issue-111-noescape-gc-matrix/MatrixProbe.csproj -c Release --artifacts-path .pdca/issues-110-111/rv3/b7/artifacts-probe --nologo
dotnet .pdca/issues-110-111/rv3/b7/artifacts-probe/bin/MatrixProbe/release/MatrixProbe.dll <variant> <array_len> <workers> <forced|noforced> <cycles> <warmup_cycles>
dotnet .pdca/issues-110-111/rv3/b7/artifacts-probe/bin/MatrixProbe/release/MatrixProbe.dll stock 4096 4 forced 30000 6
dotnet .pdca/issues-110-111/rv3/b7/artifacts-probe/bin/MatrixProbe/release/MatrixProbe.dll amortized 4096 4 forced 30000 6
dotnet build docs/kolt/experiments/issue-111-noescape-gc-matrix/GcParse/GcParse.csproj -c Release --artifacts-path .pdca/issues-110-111/rv3/b7/artifacts-gcparse --nologo
dotnet-trace collect --profile gc-collect --format Chromium --show-child-io -o .pdca/issues-110-111/rv3/b7/trace/<name> -- dotnet <probe dll> <args...>
dotnet <parser dll> <nettrace file>
```

In the campaign every command (including builds, runs, hashing and
diagnostics) is launched only through the single append-only wrapper
`.pdca/issues-110-111/rv3/wrapper.py`
(`python3 .pdca/issues-110-111/rv3/wrapper.py <RUN_ID> -- <argv...>`),
which pre-registers each run and streams its full output to an
exclusive log under `.pdca/issues-110-111/rv3/logs/` with the
SHA-256 record in `runs.jsonl`. Build artifacts and traces live only
under that evidence root. Recorded conditions of the accepted runs: SDK
10.0.401 for builds; each probe `ENV` line records runtime 10.0.12,
workstation GC and `MaxGeneration=2`. The probe gate itself checks only
.NET major 10, workstation GC and `MaxGeneration=2` (see Probe above);
10.0.12 is the recorded runtime of the accepted runs, not an additional
gate. `REPORT.md` is the reproducible preliminary
report for this matrix (including the separate B5/B6 series).
Corrective round 1 built the fixed probe into
`.pdca/issues-110-111/rv3/b7/artifacts-probe-fix1/` so the original
matrix DLL under `artifacts-probe/` stays byte-identical to the frozen
runs; focused reruns used that fix1 DLL (see `REPORT.md` correction
note).

## B11 phase-attribution probe (`PhaseProbe/`, `REPORT-B11.md`)

`PhaseProbe` is the single B5 cell (`int[4096]`, one thread, 20 cycles,
stock vs region-per-window, live Gen2 at cycle 10, POST every cycle). It
emits `Kolt.Issue111.Phase` EventSource markers at phase boundaries, so
collecting that provider together with `--profile gc-collect` puts probe
markers and GC events on the one `rel_ms` timeline of a single trace; no
Stopwatch-to-trace clock calibration is used for attribution. Reproduce
from the worktree root (in the campaign, each line through the wrapper
as shown in `REPORT-B11.md`):

```
dotnet build docs/kolt/experiments/issue-111-noescape-gc-matrix/PhaseProbe/PhaseProbe.csproj -c Release --artifacts-path .pdca/issues-110-111/rv3/b11/artifacts-probe --nologo
dotnet-trace collect --profile gc-collect --providers Kolt.Issue111.Phase:0xffffffffffffffff:4 --format Chromium --show-child-io -o .pdca/issues-110-111/rv3/b11/trace/stock-t1 -- dotnet .pdca/issues-110-111/rv3/b11/artifacts-probe/bin/PhaseProbe/release/PhaseProbe.dll stock
dotnet-trace collect --profile gc-collect --providers Kolt.Issue111.Phase:0xffffffffffffffff:4 --format Chromium --show-child-io -o .pdca/issues-110-111/rv3/b11/trace/region-t1 -- dotnet .pdca/issues-110-111/rv3/b11/artifacts-probe/bin/PhaseProbe/release/PhaseProbe.dll region
dotnet .pdca/issues-110-111/rv3/b11/artifacts-gcparse/bin/GcParse/release/GcParse.dll .pdca/issues-110-111/rv3/b11/trace/stock-t1
dotnet .pdca/issues-110-111/rv3/b11/artifacts-gcparse/bin/GcParse/release/GcParse.dll .pdca/issues-110-111/rv3/b11/trace/region-t1
python3 docs/kolt/experiments/issue-111-noescape-gc-matrix/Analysis/analyze_b11.py
```

`MatrixProbe.csproj` excludes `PhaseProbe/**/*.cs` for the same reason
as `GcParse/**` (SDK globbing). The analyzer shipped in this directory
(`Analysis/analyze_b11.py`) locates the evidence `rv3` ledger by itself
and writes `analysis-b11.json/.md` under it, so the commands above run
it from the tracked location. Entry-inside events are temporal links
only: an entry episode has no `GC/Start`, a Triggered→Start association
is claimed only on a Count match (absent from these Triggered payloads,
so no association is claimed), triggers are not counted as separate
GCs, no guarded upper candidate is presented, and memory is not
measured in B11. See `REPORT-B11.md` for the measured results and
limits.
