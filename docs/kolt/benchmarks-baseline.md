# Baseline performance benchmarks

Status: measured baseline at the 0.1.0 foundation point, before any
ownership/allocation optimization. Tracked in
[#5](https://github.com/AlexeyShirshov/kolt-lang/issues/5); run instructions
and workload definitions in [`benchmarks/`](../../benchmarks/README.md).

A repeat measurement at the 0.2.0 release point (after
[#46](https://github.com/AlexeyShirshov/kolt-lang/issues/46)) is recorded in
[`benchmarks-0.2.0.md`](benchmarks-0.2.0.md); the results below are unchanged.

## Environment (recorded run)

From `bash benchmarks/run.sh` on 2026-12-11:

- Date: `2026-12-11T22:45:53+05:00`
- Kernel/OS: `Linux 6.18.58.1-microsoft-standard-WSL2 x86_64 GNU/Linux` (WSL2)
- CPU: AMD Ryzen 7 5800HS with Radeon Graphics, 8 CPUs available to the VM
- Memory: 11 GiB total
- Source revision: `f7f2e7b873c575b7414ae1bb67425b9a08383487` (benchmarks commit; compiler/stdlib sources identical in the commit adding this document)
- .NET SDKs: `10.0.401`, `11.0.100` (compiler tools and benchmarks on .NET 10)
- Rust: `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, cargo `1.99.1`
- C++: `g++ (Ubuntu 11.4.0-1ubuntu1~22.04.3) 11.4.0` with `-O3 -std=c++17`
- Java (koltc bootstrap): Temurin `21.0.13.1+2` (locally downloaded JDK; CI pins Temurin 25)
- Runs per binary: 1 warmup process run + 5 timed runs; reported time is the
  median in-program elapsed milliseconds over the workload loop
  (each program also self-warms once untimed). No NativeAOT configuration;
  .NET programs run on CoreCLR JIT.

## Results

`alloc_bytes` is the precise managed-allocation delta over the timed section
(`GC.GetTotalAllocatedBytes(true)`) for Kolt/C#; `-1` means not measured
(Rust/C++ — no custom counting allocator in this baseline). `peak_rss_kb` is
whole-process peak RSS from one extra run (`/usr/bin/time -v`), dominated by
runtime footprint for managed languages. All four languages produced the
identical checksum per workload (harness cross-checks; no mismatches).

| Workload | Lang | Median elapsed (ms) | alloc_bytes (timed section) | Peak RSS (KB) | Checksum |
|---|---|---:|---:|---:|---:|
| sieve | kolt | 250 | 150,464,848 | 71,872 | 348519045538 |
| sieve | csharp | 145 | 25,000,112 | 44,292 | 348519045538 |
| sieve | rust | 124 | -1 (n/m) | 6,892 | 348519045538 |
| sieve | cpp | 171 | -1 (n/m) | 3,556 | 348519045538 |
| collections | kolt | 160,073 | 15,993,515,456 | 241,212 | 8670522355030113478 |
| collections | csharp | 574 | 48,000,144 | 56,220 | 8670522355030113478 |
| collections | rust | 203 | -1 (n/m) | 17,652 | 8670522355030113478 |
| collections | cpp | 507 | -1 (n/m) | 18,616 | 8670522355030113478 |
| strings | kolt | 409 | 419,204,688 | 58,764 | 42354788046485 |
| strings | csharp | 39 | 25,939,672 | 49,588 | 42354788046485 |
| strings | rust | 47 | -1 (n/m) | 3,240 | 42354788046485 |
| strings | cpp | 29 | -1 (n/m) | 4,252 | 42354788046485 |
| alloc-churn | kolt | 817 | 2,040,007,200 | 45,512 | 14489 |
| alloc-churn | csharp | 371 | 1,320,000,000 | 37,272 | 14489 |
| alloc-churn | rust | 489 | -1 (n/m) | 1,852 | 14489 |
| alloc-churn | cpp | 546 | -1 (n/m) | 2,980 | 14489 |
| file-resource | kolt | 346 | 255,003,168 | 54,204 | 63776873374861 |
| file-resource | csharp | 274 | 10,001,328 | 35,312 | 63776873374861 |
| file-resource | rust | 67 | -1 (n/m) | 3,876 | 63776873374861 |
| file-resource | cpp | 32 | -1 (n/m) | 5,396 | 63776873374861 |

## Reading the baseline

- **sieve** (numeric loops): Kolt is within ~2× of C#/Rust time, but allocates
  ~150 MB where C# allocates 25 MB for the same five `bool[5,000,000]`
  sweeps (5 MB each in C#). The Kolt `BooleanArray` representation costs
  roughly 6 bytes/element in managed allocations — representation overhead
  is visible even in the simplest workload.
- **collections** is the outlier and the top optimization target: Kolt takes
  ~160 s and ~16 GB of managed allocations for 3× (generate 2M values into a
  list, sort, weighted sum), versus C# 0.57 s / 48 MB and Rust 0.2 s.
  Live data is small (peak RSS 241 MB); the cost is allocation churn during
  generation/sort, consistent with per-element boxing in generic list
  storage/sort paths. The exact hotspot was not diagnosed for this baseline;
  treat it as the first profiling task for the allocation-control milestones,
  not as a representation inevitability.
- **strings**: Kolt `StringBuilder.append(Int)` allocates ~84 MB per rep vs
  C# ~5 MB, and runs ~10× slower than C#/Rust/C++. The stdlib append path
  itself is a measurable target independent of ownership work.
- **alloc-churn**: same 15M discarded 64-byte buffers cost Kolt
  2,040 MB of managed allocations (136 B/object) vs C# 1,320 MB (88 B/object,
  exactly payload 64 B + 24 B object header). Kolt's array object overhead
  per allocation is ~48 B higher. Time follows allocation rate.
- **file-resource**: Kolt is closest to C# in time (346 vs 274 ms) but
  allocates 255 MB vs 10 MB over five 1 MB write/read cycles — again
  representation overhead (including the `UByteArray` conversion copy on the
  write path), not I/O time.

## Limitations

- Single machine (WSL2 VM on a Ryzen 7 5800HS laptop), one recorded run;
  absolute numbers will move with hardware/OS/SDK. Use same-machine medians
  for regression comparisons.
- JIT execution only; no NativeAOT, no PGO, no tiered-compilation control
  beyond each program's internal warmup. AOT comparisons belong to 0.10.0.
- Managed allocation counters exclude native allocations, runtime-internal
  allocations before the timed section, and (for Rust/C++) all heap traffic
  (`-1`). Peak RSS includes the whole runtime.
- Micro-benchmarks only: five small workloads say nothing about large
  programs, startup latency, or throughput under load. No parity claim
  versus Rust/C++ is made or implied; native numbers are reference points
  measured with `rustc -O` / `g++ -O3` on the same machine.
- Kolt programs were built by `scripts/kolt.sh --exe` from the in-repo
  toolchain; C# via `dotnet build -c Release`. Both run on the same CoreCLR.

## Reproducing

```sh
export JAVA_HOME=<jdk25>   # or have java 25 on PATH
bash benchmarks/run.sh     # add BENCH_RUNS=9 for tighter medians
```

The harness header prints the full environment block each run; compare
against the table above only when the header matches (same compiler/SDK
versions and comparable hardware), otherwise treat values as a new baseline
record and note the difference.
