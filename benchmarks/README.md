# Baseline benchmarks

Reproducible micro-benchmarks establishing the pre-optimization baseline for
Kolt milestone 0.1.0 ([issue #5](https://github.com/AlexeyShirshov/kolt-lang/issues/5)).
Recorded results live in [`docs/kolt/benchmarks-baseline.md`](../docs/kolt/benchmarks-baseline.md).
The 0.2.0 rerun (after [#46](https://github.com/AlexeyShirshov/kolt-lang/issues/46) /
PR [#76](https://github.com/AlexeyShirshov/kolt-lang/pull/76)) is recorded in
[`docs/kolt/benchmarks-0.2.0.md`](../docs/kolt/benchmarks-0.2.0.md).

## Run

```sh
bash benchmarks/run.sh            # uses $JAVA_HOME/java for Kolt; skips-marked missing toolchains
BENCH_RUNS=9 bash benchmarks/run.sh
```

Outputs are written only under `benchmarks/out/` (build artifacts, logs).
The harness prints an environment header (date, kernel, CPU, memory, SDK and
compiler versions, git HEAD), builds every workload in every available
language, checks that all languages produce the same checksum per workload,
and reports per workload/language: median in-program elapsed milliseconds
(1 warmup process run + `BENCH_RUNS` timed runs; each program also warms up
internally once), managed allocation bytes where measurable, peak RSS of one
run via `/usr/bin/time -v` when available, and the checksum.

## Workloads

| Workload | What it exercises | Kolt/C# reps in-program |
|---|---|---|
| `sieve` | numeric loops, boolean array, branches | 5 × sieve(5,000,000) |
| `collections` | list growth, PRNG generation, sort, weighted sum | 3 × 2,000,000 values |
| `strings` | StringBuilder append/format, scan | 5 × 200,000 appends |
| `alloc-churn` | small discarded allocations (GC/allocator pressure) | 3 × 5,000,000 × 64-byte buffers |
| `file-resource` | file write/read/delete resource lifetime | 5 × 1 MB temp file |

Each workload exists in equivalent form under `kolt/` (`.kolt`, built with
`scripts/kolt.sh --exe`), `csharp/` (`dotnet build -c Release`), `rust/`
(`rustc -O`), and `cpp/` (`g++ -O3 -std=c++17`): same algorithm, same input
sizes, same integer checksum (printed and cross-checked by the harness).

## What the numbers do and do not mean

- `elapsed_ms` is measured inside the program around the workload loop only
  (process startup, JIT tier-up before the internal warmup finishes, and
  runtime initialization are excluded except as they leak into timed reps).
  Kolt and C# run on the same CoreCLR/JIT; no NativeAOT configuration is
  measured in this baseline (that comparison belongs to milestone 0.10.0).
- `alloc_bytes` for Kolt/C# is the precise managed allocation delta
  (`GC.GetTotalAllocatedBytes(true)`) over the timed section. For Rust/C++
  it is reported as `-1` (not measured): heap allocation counting would need
  a custom allocator and is not claimed here. Managed allocation counters
  are **not** total allocation counts (native allocations, runtime-internal
  allocations before the timed section, and unmanaged memory are excluded).
- `peak_rss_kb` is whole-process peak resident set size from one extra run —
  it includes the runtime itself and is only comparable as an upper-bound
  signal, not as workload-attributable memory.
- `alloc-churn` compares managed GC churn against native malloc/free churn;
  the mechanisms differ (generational GC vs glibc malloc), so read it as
  "cost of the discard pattern in each ecosystem", not as a like-for-like
  allocator contest.
- These are micro-benchmarks on one machine. They establish a regression
  baseline for future Kolt work; they do not claim Rust/C++ parity for
  general programs, and results will drift with hardware, OS, and SDKs.
  Re-run with `bash benchmarks/run.sh` and compare same-machine medians.
