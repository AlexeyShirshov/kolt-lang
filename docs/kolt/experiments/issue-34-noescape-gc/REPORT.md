# Issue #34 — NoEscape GC experiment (scratch): final report

## STOP verdict (proposed, S9-STOP)

- **GO** for the experimental capability: in a scratch collector, a no-escape pinned allocation can be released at the `TryStartNoGCRegion` hook (T′) and immediately reused by a later pinned allocation of the same size, with collection counts unchanged inside the release→reuse window.
- **NO-GO** for immediate production integration: the mechanism is scratch-only, depends on layout-sensitive card-table coverage, does not update `bookkeeping_sizes`, has no GCInfo, and failed on the first cycle in 2 of 3 processes (commit of the range's card pages) with stale dirty cards in the third. Production integration would require the bookkeeping fix, a stock-owned commit path, and broader layout coverage.

## Steps 1–8 summary

| Step | Result | Key evidence |
|---|---|---|
| 1–3 | Native boundary, placement and span-control prerequisites established | `docs/kolt/experiments/issue-34-noescape-placement-inproc/` |
| 4 | In-process placement probe (pinned int[4096] placed, read scalar) | tracked probe/patch in `issue-34-noescape-placement-inproc/` |
| 5 | Synchronisation/eligibility conditions for the hook point | PDCA step-5 record |
| 6 rv2 | Release point T′ after `update_collection_counts_for_no_gc()` on the proceed=false path proves capture | `.pdca/issue-34/step-6/rv2/` accepted |
| 7 | Dormant transition branch built, negative run rejects wrong/disabled/repeat requests pre-mutation | `.pdca/issue-34/step-7/rv1/` accepted |
| 8 rv1 | Transition executed once; reuse not observed (plain `newarr` bypassed POH fit), then crashes | `.pdca/issue-34/step-8/rv1/` blocked |
| 8 rv2 | Crash localised to `clear_cards` under `clearp=TRUE` (gdb); diagnostic `clearp=FALSE` passed 10/10 transition-only runs | `.pdca/issue-34/step-8/rv2/attempts/diag/` accepted (diagnostic only) |
| 8 rv3 | gc-v9: commit card pages → `make_unused_array(TRUE,TRUE)` → dirty peek = 0; one process, transition + observed reuse (same segment, offset 0, life 2), POST forced GC | `.pdca/issue-34/step-8/rv3/attempts/n1/` accepted |

## I5 comparison (step 9)

3 processes × 20 cycles per variant; workload alloc int[4096]→sort→scalar read→(receipt-equivalent)→release→pinned reuse→fill/read; forced GC live at cycle 10 and POST every cycle. Full table: `.pdca/issue-34/step-9/rv1/attempts/n1/i5-table.md` (+ `.csv`).

Headline (per-cycle medians):

| Variant | total (ns) | p0 | win | post | alloc/series | final counts |
|---|---|---|---|---|---|---|
| experimental | 261900 | 62020 | 79190 | 114674 | ~695–701 KB | 41,41,41 |
| stock | 131271 | 42744 | 2896 | 80548 | ~689–691 KB | 21,21,21 |

- Reuse classification (experimental, 60 cycles): same-range 58, no-reuse-before-tracing 2 (cycle 1 of p1/p3: card-pagerange commit failed, transition skipped), different-range: not separately recorded by the gc-v9 observer (it fires only on same-segment fits).
- Counts inside every release→reuse window unchanged (winA == winB); experimental adds one TryStart GC per cycle (41 vs 21 final).
- Cycle-1 anomalies: p2 dirty_cards_after_clear=2 with same-range reuse (pages already committed; stale bits in words beyond the aligned range).
- Series totals include first-cycle JIT/warmup; per-cycle medians are the comparison basis. RSS was not measured and is not used as reclamation evidence.

## Limits (S9-D2)

- Scratch-only: custom `libclrgc.so` loaded via `System.GC.Path`; not a supported runtime configuration.
- The gc-v9 helper does not update `bookkeeping_sizes`; heap metrics derived from bookkeeping may be stale — I5 retained figures are reconciled against segment snapshots (target/reuse segment index), not bookkeeping alone. A future candidate must fix this before any repeated commit.
- No GCInfo: JIT audit is by disassembly of the run's own JIT log, not GCInfo.
- Native boundary (`NativeLibrary.Load`, snapshot offsets-only) is a precondition of every probe.
- Card-table coverage is layout-dependent: the first cycle in a fresh process can see already-committed pages (commit failure or stale dirty bits), as observed in step 9.
- Alternatives considered and not adopted here: GC hooks at other points, no-op (do nothing) baselines, AOT-compiled probes, and runtime-owned changes (proper fix would live in the GC itself). Disabling GC is not reclamation. Related: #4 (allocation-path experiment).

## Reproduction

Pinned inputs:

- GC source (pinned runtime tree): `src/src/coreclr/gc/gc.cpp` SHA-256 `e6e6375c7c931ee5657253f111f6cbd24c7ba15b828ac47efdee3f44eeefba37`
- gc-v9: SHA-256 `42ba12036e28e50dcbb7fcafaee6f83e81da3cca5503cee55c32024f62e23099`; gc-v8→v9 patch SHA-256 `826f547af0d262c6c73105afaf66e55248acd4a1aebea6b35ef682f6b04bca2f` (copied alongside this report as `gc-v8-to-v9.patch`)
- Step-9 probe: `Step9Probe.cs` copied alongside this report (SHA-256 `c7e4f86b8071855bfc0a9b98076d30ef0ed829a4813c3d9672c657f412ece8f8`)
- Runtime: .NET 10.0.0 shared framework of the pinned scratch tree (`dotnet/dotnet` in the scratch clone); build of the collector reuses its `compile_commands.json`/`link.txt` with only `gc.cpp`, the object path and the output path substituted (exact commands in step-9 `build-commands.log`).

Build/run (from the step-9 runner, `.pdca/issue-34/step-9/rv1/attempts/n1/run_step9.py`):

1. Compile `gcwks.cpp` (gc-v9 as `gc.cpp`) with the pinned tree's compile command, link `libclrgc.so`, verify exports `KoltNoEscape*`.
2. Build the probe twice: with `-p:DefineConstants=EXPERIMENTAL` and without (stock).
3. Run experimental with a runtimeconfig setting `System.GC.Path` to the scratch `libclrgc.so`, `System.GC.Concurrent=false`, `System.GC.RetainVM=true`; run stock with the stock runtimeconfig and pass the framework `libclrgc.so` path for the loaded-path check.
4. Expected markers: `LOADED_GC …/libclrgc.so`, per-cycle `CYCLE … cls=same-range … transition_done=1 … dirty=0`, `winA == winB`, `SERIES … bad=0` (stock), POST counts increment only after the window.

Step 4–8 key scenarios use the tracked probe/patch in `docs/kolt/experiments/issue-34-noescape-placement-inproc/` and the PDCA evidence under `.pdca/issue-34/step-{6,7,8}/` (expected markers `captured=1`, `transition_done=1`, `REUSE observed=1 seg_index==target offset=0 life=2`, counts equal inside the window).
