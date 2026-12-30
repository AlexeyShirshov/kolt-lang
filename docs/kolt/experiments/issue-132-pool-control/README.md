# Issue #132 Stage 1: pool control for genuine CLR int[]

This experiment is the Stage 1 control from issue #132: pool genuine CLR
`int[]` objects of identical type and length, rooted through ordinary
managed references. No GC modification, no `TryStartNoGCRegion`, no unsafe
fabrication of managed references. It establishes the baseline against which
any dedicated GC region must be compared.

## What it demonstrates

- `ExactSizePool` rents real `int[]` of an exact length (`Rent(out epoch)`)
  and reissues the same instance only after `ReturnLease(arr, epoch)` has
  been called (sole admitted return; double-return is detected).
- `Array.Sort` operates on the rented array in place; object identity,
  runtime type and length are preserved across the sort.
- Forced generation-2 collections while an array is externally rooted leave
  it readable (ordinary managed escape behavior preserved).
- After `ReturnLease`, a subsequent `Rent(out epoch)` may reuse the storage
  (`ReferenceEquals`).
- Concurrent workers (8 x 200 iterations) complete with zero errors and no
  leaked borrows.
- Comparison of ordinary allocation, `ArrayPool<int>.Shared` (standard
  pooling) and the exact-size pool: elapsed time, allocated bytes,
  collection counts, reuse rate, cold/warm per-op latency, pause delta,
  collections by generation, retained-after-drain attributable bytes,
  process-wide memory snapshot, thread scaling.

## Build and run

```sh
cd docs/kolt/experiments/issue-132-pool-control
dotnet build Probe.csproj -c Release
dotnet run -c Release --no-build
```

Requires .NET SDK 10.0.401 (or compatible). No native dependencies.

## Grep checks (source-level, before build)

```sh
grep -n "TryStartNoGCRegion" docs/kolt/experiments/issue-132-pool-control/Program.cs
grep -En "unsafe|Marshal|IntPtr|GCHandle|stackalloc" docs/kolt/experiments/issue-132-pool-control/Program.cs
```

Expected: first command prints no matches (exit 1); second command prints no
matches (exit 1). Save combined result to `grep-final.txt` with sha256 of
Program.cs.

## Expected run markers (parseable key=value lines)

```sh
grep -n "INDUCED:" .pdca/issue-132/rv2/attempts/n2/run1.log
grep -n "NATURAL:" .pdca/issue-132/rv2/attempts/n2/run1.log
grep -n "^CMP:" .pdca/issue-132/rv2/attempts/n2/run1.log
grep -n "^THREAD:" .pdca/issue-132/rv2/attempts/n2/run1.log
grep -n "^RETENTION:" .pdca/issue-132/rv2/attempts/n2/run1.log
grep -n "ordinary_escape_survives=True" .pdca/issue-132/rv2/attempts/n2/run1.log
grep -n "ALL CHECKS PASSED" .pdca/issue-132/rv2/attempts/n2/run1.log
```

Expected: each command prints at least one matching line; the final run exits 0.

## Separate cases

- Rooted pooled survival (forced GC while rented array rooted): reported by
  `forced gen2 gc: array survived and readable`.
- Ordinary escape preservation (ordinary allocation, not pooled, survives
  forced GC and remains readable): reported by `ordinary_escape_survives=True`.
- Natural pressure (no forced collect in method; gen0 count rose naturally):
  reported by `NATURAL: ... gen0_rose=True array_readable=True`.
- Induced gen0 (forced collect every 50 ops): reported by `INDUCED: ...`.

## Results (reference run)

See `.pdca/issue-132/rv2/attempts/n2/run*.log` (tables) and
`.pdca/issue-132/rv2/attempts/n3/run*.log` (final-candidate revalidation)
and `report.md`.

## Limits

- This is a managed control only. It does not investigate dedicated GC
  segments, deferred reclamation, or safety under a modified collector.
- Pool reuse is caller-contract based: the pool cannot observe external
  aliases. Retaining a reference after `ReturnLease` and re-renting is undefined
  behavior, as stated in issue #132 and ownership-contract.md.
- `ArrayPool<int>.Shared` is not exact-size and may return a larger buffer;
  the standard-pool row uses an explicit count for sort/verify and reports
  an eligibility flag.
- No production integration or release commitment. Stage 2 (dedicated GC
  region) remains the target hypothesis and is a separate step.

## Cold-start batch (Step 3, `--cold-batch`)

Fresh-process cold benchmark (WG-i/A4): each process prepares 8
descending arrays outside timing (`ordinary` = `new`, `standard` =
`ArrayPool.Shared.Rent(n)` x8 recording lengths, `exact-pool` =
`ExactSizePool.Rent(out epoch)` x8), spot-checks descending, then times
sort of array 0 (`first_sort_ns`) and the initial 8-sort batch
(`batch_ns`, first included; no prior sort / pool warmup). `--cold-mode`
(single-sort exploratory mode) is unchanged.

```sh
cd docs/kolt/experiments/issue-132-pool-control
dotnet build Probe.csproj -c Release
dotnet exec bin/Release/net10.0/Probe.dll --cold-batch=ordinary --size=4096
# COLDREC mode=ordinary size=4096 rented=4096,... first_sort_ns=<int> batch_ns=<int> sorts_completed=8 valid=true reason=ok
```

Full 6-cell sweep (modes ordinary/standard/exact-pool x sizes
4096/8192; 200 valid fresh-process records per cell, max 220
launches/cell; sequential, resumable) via the evidence runner:

```sh
python3 -u .pdca/issue-132/step-3/rv1/attempts/n1/run_cold.py
# appends cold/records.jsonl, writes cold/summary.{json,md}; logs to cold/runner.log
```

`standard` is eligible only when EVERY rent has rented length ==
requested; see `report.md` §Cold-start benchmark (Step 3) for timing
boundaries, aggregates (nearest-rank p50/p99, cold-start batch
throughput), environment, and limits.

## Ownership contract

See [ownership-contract.md](ownership-contract.md) for the ownership/noescape
contract, admission/rejection tables, external API trust, concurrency,
aliases, exceptions, and the standard-pool semantic mismatch caveat.

## New measurement phases (r=2)

- Induced gen0 phase (renamed from natural-gc): forced `GC.Collect(0)` every
  50 ops.
- True natural pressure phase: rooted pooled array, allocation churn only, no
  `GC.Collect` in the method; asserts gen0 count rose naturally and array
  readable.
- Comparative benchmark (CMP): sizes [256,1024,4096,16384] x modes
  [ordinary, standard, exact]: warmup then measured batch; cold = first
  measured op; warm stats exclude cold; elapsed/throughput; alloc bytes;
  pause delta (`GC.GetTotalPauseDuration`); collections by generation; reuse;
  ArrayPool rented.Length + eligible; retained-after-drain attributable
  (exact: freeCount*len*4; standard: note; ordinary: 0); process-wide
  `GC.GetTotalMemory(true)` snapshot. Iters 500 (200 for 16384).
- Thread scaling (THREAD): exact-pool and ordinary throughput at workers
  1/2/4/8; errors/outstanding/throughput.
