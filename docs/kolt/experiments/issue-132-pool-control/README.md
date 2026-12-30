# Issue #132 Stage 1: pool control for genuine CLR int[]

This experiment is the Stage 1 control from issue #132: pool genuine CLR
`int[]` objects of identical type and length, rooted through ordinary
managed references. No GC modification, no `TryStartNoGCRegion`, no unsafe
fabrication of managed references. It establishes the baseline against which
any dedicated GC region must be compared.

## What it demonstrates

- `ExactSizePool` rents real `int[]` of an exact length and reissues the
  same instance only after `Return` has been called (double-return is
  detected).
- `Array.Sort` operates on the rented array in place; object identity,
  runtime type and length are preserved across the sort.
- Forced generation-2 collections while an array is externally rooted leave
  it readable (ordinary managed escape behavior preserved).
- After `Return`, a subsequent `Rent` may reuse the storage
  (`ReferenceEquals`).
- Concurrent workers (8 x 200 iterations) complete with zero errors and no
  leaked borrows.
- Comparison of ordinary allocation, `ArrayPool<int>.Shared` (standard
  pooling) and the exact-size pool: elapsed time, allocated bytes,
  collection counts, reuse rate.

## Build and run

```sh
cd docs/kolt/experiments/issue-132-pool-control
dotnet build Probe.csproj -c Release
dotnet run -c Release
```

Requires .NET SDK 10.0.401 (or compatible). No native dependencies.

## Results (reference run)

Environment: Ubuntu x64, .NET 10.0.12 (10.0.1226.42308), workstation GC.

```
ordinary: elapsed=130ms alloc=32816024 bytes collections=3
standard(ArrayPool.Shared): elapsed=94ms alloc=17024 bytes collections=0
exact-pool: elapsed=96ms alloc=16576 bytes collections=0 rents=2000 reuses=1999 reuse_rate=100.0 % outstanding=0
concurrency: workers=8 perWorker=200 errors=0 rents=1600 reuses=1592 outstanding=0
```

## Limits

- This is a managed control only. It does not investigate dedicated GC
  segments, deferred reclamation, or safety under a modified collector.
- Pool reuse is caller-contract based: the pool cannot observe external
  aliases. Retaining a reference after `Return` and re-renting is undefined
  behavior, as stated in issue #132.
- `ArrayPool<int>.Shared` is not exact-size and may return a larger buffer;
  the standard-pool row uses an explicit count for sort/verify.
- No production integration or release commitment. Stage 2 (dedicated GC
  region) remains the target hypothesis and is a separate step.
