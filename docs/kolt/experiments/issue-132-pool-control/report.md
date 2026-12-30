# Issue #132 Stage 1 — pool control comparative report (r=2)

## Scope / question

Stage 1 control experiment only: pool genuine CLR `System.Int32[]` of identical
type and length through ordinary managed references. No GC modification, no
`TryStartNoGCRegion`, no unsafe fabrication of managed references. Compares
ordinary allocation, `ArrayPool<int>.Shared` (standard pooling, exact-length
eligible only) and an exact-size pool. Demonstrates CLR interop with
`Array.Sort` on `int[]`. No production integration or release commitment.

Question: does user-space pool control of genuine CLR `int[]` reduce
allocations/collections versus ordinary allocation while preserving
identity/type/length across `Array.Sort`, surviving forced and natural GC,
with a documented ownership contract? Production NO-GO is carried.

## Environment

- OS: Ubuntu (WSL2), x86_64
- .NET SDK: 10.0.401
- Runtime: 10.0.12 (workstation GC)
- Worktree HEAD: 6c4e1b4d7caf8d4b7a24cf67c95bb7f83cedebc5
- Branch: issue/132-reusable-clr-noescape
- Evidence root: .pdca/issue-132/rv2 (comparative tables sourced from
  attempts/n2/run1.log + run2.log/run3.log; attempts/n1 figures are
  superseded-for-figures. Fresh revalidation of the final candidate:
  attempts/n3, see provenance note below)
- SHA256(Program.cs): tables' source candidate (n2)
  b207eba34411c4826f9dbd8dafb00952fe36418a73dce8fa529488154901b2db;
  final candidate (n3) 03856341f49e663ec4af5b7a9cd2100604e8c360ef5bf5f012bb7301afc25983
  (attempts/n3/env.txt, grep-final.txt)

## Repro commands

```sh
cd docs/kolt/experiments/issue-132-pool-control
dotnet build Probe.csproj -c Release
dotnet run -c Release --no-build
```

Evidence logs (tables): `.pdca/issue-132/rv2/attempts/n2/run{1,2,3}.log`
(all exit 0, `ALL CHECKS PASSED`). Build: `.pdca/issue-132/rv2/attempts/n2/build.log`
(exit 0). Final-candidate revalidation: `.pdca/issue-132/rv2/attempts/n3/`
(build.log, run1..3.log, env.txt, grep-final.txt, observation-r2n3.md).

Provenance note (n3 audit): every numeric claim below was audited against
the n2 logs (audit table in `rv2/attempts/n3/observation-r2n3.md`); stale
n1-derived figures were replaced with n2 `CMP:`/`THREAD:`/`RETENTION:`
values. The n3 candidate differs from the n2 table-source candidate only
by removal of the tokenless `Return(int[])` path (sole admitted return is
now `ReturnLease(arr, epoch)`; no hot-path change); n3 fresh runs
revalidate the safety invariants on the final candidate. Timing values
are run-dependent measurements, not invariants.

## Safety-gate results (FIRST)

All safety checks pass on the rv2 candidate (3 runs, exit 0):

- Identity/type/length preserved across `Array.Sort`: `identity_referenceequals=True`
  (hash preserved, type=int[], length=4096).
- Init semantics: `init-semantics: reissued_zeroed=True`.
- Forced gen2 GC: `forced gen2 gc: array survived and readable`.
- Natural pressure (no forced collect in method): `NATURAL: churn_ops=200000
  gen0_before=15 gen0_after=40 gen0_rose=True array_readable=True
  churn_bytes=204800000`; `NATURAL: post_return_reuse=True`.
- Induced gen0 (forced collect every 50 ops): `INDUCED: ops=500 failures=0
  collections_delta=10 forced_gen0_every=50ops`.
- Long stress: `long-stress: ops=10000 failures=0 forced_gc_count=100`.
- Concurrency: workers 1/2/4/8, errors=0, outstanding=0.
- Double return (sole admitted return `ReturnLease`): `double-return detection: True`;
  delayed stale-epoch return after reissue: `delayed_double_return_rejected=True`.
  No tokenless `Return(int[])` exists on `ExactSizePool`.
- Borrow exclusion: `borrow_exclusion: competing_rent_distinct=True`,
  `after_return_reuse: ReferenceEquals(a,c)=True`.
- Ordinary distinctness: `ordinary_distinct: count=1000 distinct=1000 pooled=False`.
- Ordinary escape preserved: `ordinary_escape_survives=True`.
- Grep: no `TryStartNoGCRegion`; no `unsafe|Marshal|IntPtr|GCHandle|stackalloc`
  in Program.cs (grep-final.txt, both exit 1).

## Comparative benchmark (CMP) — n2/run1 (primary)

Sizes [256, 1024, 4096, 16384] x modes [ordinary, standard, exact].
Warmup 50 ops; measured batch 500 (200 for 16384). Cold = first measured op;
warm stats exclude cold. Pause delta via `GC.GetTotalPauseDuration()`.
Retained attributable: exact = freeCount*len*4; standard = note (shared pool);
ordinary = 0. Process memory = `GC.GetTotalMemory(true)` (process-wide).

| size | mode | iters | cold_ns | warm_p50_ns | warm_p99_ns | elapsed_ms | throughput_ops_s | alloc_bytes | pause_delta_ms | gen0/gen1/gen2 | rented_length | eligible | reuse_rate | retained_attr_bytes | process_mem_bytes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 256 | ordinary | 500 | 1513 | 1312 | 2936 | 0 | 683247 | 524040 | 0 | 0/0/0 | NA | NA | NA | 0 | 113576 |
| 256 | standard | 500 | 1453 | 1383 | 2656 | 0 | 686436 | 40 | 0 | 0/0/0 | 256 | True | NA | NA | 114624 |
| 256 | exact | 500 | 2946 | 1373 | 1383 | 0 | 714796 | 1392 | 0 | 0/0/0 | 256 | True | 99.8% | 1024 | 117952 |
| 1024 | ordinary | 500 | 7405 | 7455 | 15162 | 3 | 125932 | 2060040 | 0 | 0/0/0 | NA | NA | NA | 0 | 122896 |
| 1024 | standard | 500 | 8127 | 7436 | 14240 | 3 | 132915 | 40 | 0 | 0/0/0 | 1024 | True | NA | NA | 114656 |
| 1024 | exact | 500 | 8558 | 7455 | 7736 | 3 | 134412 | 4464 | 0 | 0/0/0 | 1024 | True | 99.8% | 4096 | 124096 |
| 4096 | ordinary | 500 | 45103 | 45715 | 76900 | 23 | 21268 | 8204040 | 0 | 1/0/0 | NA | NA | NA | 0 | 147472 |
| 4096 | standard | 500 | 35464 | 35854 | 55726 | 18 | 26821 | 40 | 0 | 0/0/0 | 4096 | True | NA | NA | 114656 |
| 4096 | exact | 500 | 40654 | 38029 | 53681 | 18 | 26341 | 16752 | 0 | 0/0/0 | 4096 | True | 99.8% | 16384 | 148672 |
| 16384 | ordinary | 200 | 225218 | 192870 | 244327 | 39 | 5015 | 13112040 | 0 | 1/0/0 | NA | NA | NA | 0 | 240976 |
| 16384 | standard | 200 | 169673 | 185996 | 207251 | 36 | 5508 | 40 | 0 | 0/0/0 | 16384 | True | NA | NA | 175416 |
| 16384 | exact | 200 | 183532 | 185305 | 211590 | 36 | 5458 | 65904 | 0 | 0/0/0 | 16384 | True | 99.5% | 65536 | 307736 |

Notes:
- `cold_ns` definition: first measured sample of the batch *after* the 50-op
  warmup loop, within the same process. It is **not** a fresh-process cold
  measurement (JIT for the path may already have occurred during warmup). See
  the cold-mode evidence below for a first-operation-in-a-fresh-process
  measurement, with its own honest limit (first sort includes JIT for that path
  in that process).
- Pause delta is 0 ms in all rows at this scale; `GC.GetTotalPauseDuration()`
  is process-wide cumulative, reported as delta over the batch in integer ms.
  A 0 ms value is integer-ms rounding of the process-wide cumulative delta, not
  a claim of zero GC pause. Larger/longer batches would be needed.
- Standard-pool reuse/retention are reported as `NA`, not zero: the public
  `ArrayPool<int>` API exposes neither a reuse count nor attributable retained
  bytes per instance. Rented-length eligibility (`rented_length == requested`)
  is observed and reported instead. This is a limitation of the comparator's
  public surface, not a measured zero.
- Ordinary mode allocates ~size*4 bytes per op (log `alloc_bytes=524040` for
  size 256 x 500 ops; the log value, not the bare 256*500*4 product) and
  triggers gen0 collections at larger sizes; pooled modes allocate ~tens of
  bytes per op (pool bookkeeping) and 0 collections.
- ArrayPool eligibility: all standard rents at these sizes returned
  `rented_length == requested`, so eligible=True. Oversized rents (rented.Length >
  requested) would be marked ineligible; none observed in these runs.

## Thread scaling (THREAD) — n2/run1

| mode | workers | perWorker | ops | errors | outstanding | elapsed_ms | throughput_ops_s |
|---|---|---|---|---|---|---|---|
| exact | 1 | 200 | 200 | 0 | 0 | 8 | 22903 |
| ordinary | 1 | 200 | 200 | 0 | 0 | 9 | 21748 |
| exact | 2 | 200 | 400 | 0 | 0 | 9 | 43357 |
| ordinary | 2 | 200 | 400 | 0 | 0 | 9 | 40033 |
| exact | 4 | 200 | 800 | 0 | 0 | 9 | 87097 |
| ordinary | 4 | 200 | 800 | 0 | 0 | 10 | 79144 |
| exact | 8 | 200 | 1600 | 0 | 0 | 21 | 74638 |
| ordinary | 8 | 200 | 1600 | 0 | 0 | 19 | 84121 |

All n2 runs: errors=0, outstanding=0.

Thread-scaling 8-worker exact throughput across the 3 n2 captured runs (raw, not
aggregated into a single figure):
- run1: 74,638 ops/s
- run2: 91,775 ops/s
- run3: 124,107 ops/s
- labelled aggregation: median 91,775 ops/s (min 74,638, max 124,107).
Earlier n1-derived values (64,947 / 87,743 / 111,487 and "~86,870") are
superseded-for-figures and must not be read as these runs' throughput.

## Retention (RETENTION) — n2/run1

- `RETENTION: retained_after_drain=1752520 bytes`
  (`GC.GetTotalMemory(forceFullCollection=true)`, process-wide; exact_pool
  freeCount=100).
- Exact retained attributable after drain: freeCount*len*4 = 100*4096*4 =
  1638400 bytes (backing of 100 retained arrays); process snapshot includes
  other runtime allocations.
- Standard: shared pool manages backing (not attributable per instance).
- Ordinary: 0 attributable (no pooled backing).

## Retained-after-drain attributable summary

| mode | attributable bytes | note |
|---|---|---|
| ordinary | 0 | no pooled backing |
| standard | NA | shared pool manages backing (not attributable per instance) |
| exact | 1638400 (freeCount=100 x 4096 x 4) | process snapshot 1752520 includes runtime |

## Environment and reproducibility

- 3 fresh processes run per attempt (n2 tables; n3 revalidation), all exit 0,
  all `ALL CHECKS PASSED`.
- Build exit 0 (n2/build.log for tables; n3/build.log for final candidate).
- Grep self-check: no forbidden patterns (n3/grep-final.txt for final candidate).
- Env captured in n2/env.txt and n3/env.txt (SDK 10.0.401; runtime 10.0.12
  correctly labelled, distinct from SDK version), HEAD 6c4e1b4d7, branch
  issue/132-reusable-clr-noescape.

## Eligibility notes

- ArrayPool (standard) rents are eligible for exact-size comparison only when
  `rented.Length == requested`. All observed standard rents in these runs had
  `rented_length == requested` (eligible=True). Oversized rents would be
  marked ineligible; none observed.
- Standard pool is not exact-size by contract; if an oversized rent occurs,
  the row sorts only the first `requested` elements.

## Cold-condition evidence (fresh process)

Optional CLI mode `--cold-mode=ordinary|standard|exact` performs exactly one
first operation in a fresh process (no warmup loop): allocate/rent size 4096,
fill, time `Array.Sort`, verify, then exit. Captured under
`.pdca/issue-132/rv2/attempts/n2/cold/` (3 runs per mode, all exit 0).

| mode | run1 cold_first_ns | run2 | run3 |
|---|---|---|---|
| ordinary | 219469 | 247717 | 300148 |
| standard | 324008 | 260381 | 297171 |
| exact | 316292 | 253615 | 264327 |

All lengths 4096; standard/exact eligible=True.

Honest limits: each `cold_first_ns` is the first `Array.Sort` in that fresh
process and therefore includes JIT compilation for that code path in that
process (and first-touch/runtime initialization). It is a first-operation
measurement, not a steady-state or warm measurement, and not a controlled
cold-cache measurement. Use for relative/indicative comparison only.

Cross-reference: the Step 3 cold-start benchmark below (200 valid
fresh-process records per cell) supersedes this 3-sample exploratory
evidence for WG-i/A4 cold purposes; the 3-sample values above are kept
separate and are not mixed into the Step 3 aggregates.

## Cold-start benchmark (Step 3)

STEP3-REPORT deliverable (WG-i/A4 cold only; no speedup threshold).
Evidence: `.pdca/issue-132/step-3/rv1/attempts/n1/cold/{records.jsonl,summary.json,summary.md,runner.log}`
(per-process records retained); runner
`.pdca/issue-132/step-3/rv1/attempts/n1/run_cold.py`; independently
reverified by `verify_summary.py` (`verify.log`, exit 0).

### Definitions and timing boundaries

- Cells: modes `ordinary` (stock `new int[n]`), `standard`
  (`ArrayPool<int>.Shared`), `exact-pool` (`ExactSizePool.Rent(out epoch)`)
  x sizes 4096 and 8192 (6 cells). Target 200 valid fresh-process records
  per cell, max 220 launches per cell (1320 total).
- Each record is one fresh process launched sequentially (no parallel
  launches) as `dotnet exec <Probe.dll> --cold-batch=<mode> --size=<n>`
  (not `dotnet run`), round-robin over cells. No prior sort and no
  deliberate pool warmup in that process before timing.
- Outside timing (excluded): process launch; argument parsing; obtaining
  the 8 arrays (ordinary: `new int[size]` x8; standard:
  `ArrayPool.Shared.Rent(size)` x8 recording each rented `Length`;
  exact-pool: `Rent(out epoch)` x8); descending fill to
  `size-1 .. 0` over the requested elements; spot-check descending
  (`a[0] == size-1 && a[size-1] == 0`, none sorted yet); exact-pool
  construction. Rent/fill first-use JIT is therefore in preparation,
  outside the timed window.
- Timed ops only: `t0 = Stopwatch.GetTimestamp()`; sort array 0
  (`Array.Sort(a)`; standard: `Array.Sort(a, 0, size)`); `t1`;
  `first_sort_ns = (t1-t0)*1e9/Frequency`. Then sort arrays 1..7;
  `t2`; `batch_ns = (t2-t0)*1e9/Frequency` (first sort included in the
  batch). First-use JIT for `Array.Sort` is inside the first-sort
  window (no prior sort in the process).
- After `t2` (untimed): verify all 8 ascending (first `size` elements,
  `a[0]==0 && a[size-1]==size-1`); return rents (`ArrayPool.Return` /
  `ReturnLease` cleanup); print one `COLDREC` line. Program-side
  `valid=true` iff `sorts_completed==8` (verified sorts); exit 0 iff
  `sorts_completed==8`.
- Eligibility/validity (aggregator): a record is valid iff exit 0,
  `sorts_completed==8`, and every one of the 8 rented lengths equals the
  requested size — for `standard` this is the required rule that EVERY
  rent in the batch has observed rented `Length == requested`. Rejected
  records would be retained with reasons (`exit!=0` / `no-line` /
  `ineligible` / `incomplete`); none occurred (see table).
- Aggregates per cell: nearest-rank first-sort p50/p99 over valid
  records (sorted ascending, rank = ceil(p/100 * N), N=200);
  cold-start batch throughput = total completed sorts / summed batch
  elapsed seconds = `(valid*8) / (sum(batch_ns)/1e9)` sorts/s (nanoseconds-to-seconds conversion in the denominator); median
  `batch_ns` descriptive only. Later sorts in the batch may warm
  (tiered compilation etc.), so this is labelled cold-start batch
  throughput, not steady-state throughput.

### Results (n=200 valid per cell)

| cell | valid | rejected | launches | first-sort p50 ns | first-sort p99 ns | cold-start batch throughput sorts/s | median batch_ns | sum batch_ns |
|---|---|---|---|---|---|---|---|---|
| ordinary/4096 | 200 | 0 | 200 | 237361 | 412604 | 15081.0 | 509753.0 | 106093573 |
| ordinary/8192 | 200 | 0 | 200 | 278008 | 390672 | 9360.8 | 832877.5 | 170925130 |
| standard/4096 | 200 | 0 | 200 | 298908 | 460225 | 13384.1 | 579887.5 | 119545066 |
| standard/8192 | 200 | 0 | 200 | 339345 | 520459 | 8555.9 | 902580.5 | 187004740 |
| exact-pool/4096 | 200 | 0 | 200 | 244114 | 372418 | 15373.0 | 494700.0 | 104078621 |
| exact-pool/8192 | 200 | 0 | 200 | 278559 | 440406 | 9468.4 | 819582.0 | 168982279 |

All 1200 launches were valid (1200/1200 records, 0 rejected in every
cell; every observed rented length equalled the requested size,
including all 400 `standard` records x 8 rents). No speedup threshold
is applied; the table is descriptive.

### Environment and commands

- Host runtime 10.0.12 workstation GC; SDK build 10.0.401
  (`dotnet --version`); Ubuntu (WSL2), x86_64. HEAD
  c1021e62d4c870bcb9c36eaf7b0fc9cc98d4e207, branch
  issue/132-reusable-clr-noescape at run time (see `env.txt`).
- Build once: `dotnet build Probe.csproj -c Release` (exit 0,
  `build.log`), DLL
  `bin/Release/net10.0/Probe.dll` with `Probe.runtimeconfig.json`.
- Run: `python3 -u .pdca/issue-132/step-3/rv1/attempts/n1/run_cold.py`
  (sequential `dotnet exec` launches, resumable append to
  `cold/records.jsonl`). A first invocation exited 2 before any launch
  (runner root-path bug, `cold/runner.log` head), was fixed, and rerun;
  no records stem from the failed invocation.

### Limits

- First-use JIT for `Array.Sort` is inside the first-sort window;
  first-sort latency is not a JIT-free or steady-state figure.
- Later sorts in a batch may warm; batch throughput is cold-start
  batch throughput over the initial 8 sorts (first included), not
  steady-state throughput.
- p99 at n=200 is the nearest-rank 198th of 200: descriptive only,
  tail-sensitive, no inferential interval claimed.
- GC pause and retention were not re-measured in this Step 3
  cold-batch program (see Limitations / Comparative benchmark above
  for the separate warm measurements; not carried into this table).
- The exploratory 3-sample 4096 first-sort values in *Cold-condition
  evidence (fresh process)* above are labelled separate evidence and
  are not mixed into these n=200 aggregates.
- Single host, sequential launches; no controlled cold-cache claim.

## Limitations

- Pool control is user-space; cannot detect external retention. Retaining a
  reference after `ReturnLease` and re-renting is undefined behavior.
- Pause delta measurement resolution: 0 ms at these batch sizes; not a claim
  of zero GC pause. `GC.GetTotalPauseDuration()` is process-wide cumulative.
- Memory retention uses `GC.GetTotalMemory(true)` (process-wide snapshot),
  not RSS; multi-process beyond the 3 captured runs and cold-start
  reproducibility not captured (hypothesis).
- No dedicated GC segment investigation (Stage 2, out of scope).
- No deferred reclamation (Stage 3, out of scope).
- No production integration or release commitment.
- No compiler enforcement claimed.

## Measured vs hypotheses

Measured:
- Forced gen2 GC does not corrupt a rooted rented array.
- Induced gen0 (forced collect every 50 ops) correctness.
- Natural GC pressure (allocation churn only, no forced collect): gen0 count
  rose naturally; array readable.
- Long stress (10000 ops, forced GC every 100) correctness.
- Memory retention after drain via `GC.GetTotalMemory`.
- Comparative benchmark: cold/warm p50/p99 per op, throughput, alloc bytes,
  pause delta (ms, process-wide cumulative), collections by generation, reuse,
  retained attributable, process memory snapshot, thread scaling.
- Ordinary escape preserved.

Hypotheses (not measured here):
- Stage 2 dedicated GC segment reuse.
- Stage 3 deferred reclamation.
- Escape detection by the runtime (not available in stock CLR).
- Multi-process beyond 3 runs and cold-start reproducibility.

## Go / no-go

- GO: pool control as a user-space optimization, subject to the ownership
  contract and its stated limitations. Pooling genuine CLR `int[]` with
  explicit `Rent(out epoch)`/`ReturnLease` reduces allocations and collections versus ordinary
  allocation (e.g. 4096 size: ordinary alloc_bytes=8204040 vs exact 16752 over
  500 ops, n2/run1) while preserving identity/type/length across `Array.Sort` and
  surviving forced generation-2 GC and natural pressure.
- NO-GO: production integration and safe reclamation. Pool control cannot
  observe or prevent external retention of a rented reference; it is not a
  safe reclamation mechanism on its own. Production integration remains
  NO-GO until dedicated region safety (Stage 2/3) is established and the
  #34/#110 requirements are satisfied (bookkeeping fix, stock-owned commit
  path, broader layout coverage, GCInfo, root enumeration).

## Stage 2 seed (not started)

Runtime 10.0.0 archive, VMR b0f34d5, placement PASS at
/tmp/opencode/issue132-placement/logs/placement.log:6-20 (seed only, not
duplicated). Stage 2/3 remain out of scope for this increment.
