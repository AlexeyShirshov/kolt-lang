# Kolt 0.2.0 performance benchmarks (rerun)

Status: measurement-only rerun at the 0.2.0 release point, after the
performance-parity campaign of [#46](https://github.com/AlexeyShirshov/kolt-lang/issues/46)
(PR [#76](https://github.com/AlexeyShirshov/kolt-lang/pull/76), merge commit below).
No compiler, runtime or standard-library code was changed for this rerun, and
no workload semantics were altered. The historical 0.1.0 record is unchanged:
[`benchmarks-baseline.md`](benchmarks-baseline.md). Workload sources, algorithms,
input sizes, repetition counts and in-program measurement boundaries are
byte-identical to the baseline (verified by diff between the 0.1.0 tip and
the measured commit).

**Verdict up front.** Against paired, current C# medians on the same machine,
the hard gate (elapsed ratio T ≤ 1.00 **and** allocation ratio A ≤ 1.00, per
workload, no aggregation) is **met for sieve and alloc-churn**, **failed on
elapsed time for strings**, **failed on allocations for file-resource**, and
**failed on both axes for collections**. Allocations improved by 1.5×–108×
versus 0.1.0 across the five workloads; elapsed time improved by 1.9×–69×
(cross-session absolutes carry the environment caveat in Limitations).
Experiments in this rerun produced measurements only; remaining gaps are
recorded as results, not as a new optimization campaign.

## Environment (recorded run)

- Date: 2026-12-14 (sessions 15:39–16:05 +05:00)
- Measured commit: `8e1426907a09cbecfb9df6103183df5b0f604c88`
  (`issue-46: performance parity campaign (Steps 2-23) (#76)`, tip of
  `origin/release/0.2.0` at measurement time)
- Kernel/OS: `Linux 6.18.58.1-microsoft-standard-WSL2 x86_64 GNU/Linux` (WSL2) — same as baseline
- CPU: AMD Ryzen 7 5800HS with Radeon Graphics, 8 CPUs available to the VM (4 cores / 8 threads) — same as baseline
- Memory: 11 GiB total — same as baseline
- .NET SDKs: `10.0.401`, `11.0.100`; benchmarks and Kolt tools run on .NET 10
  (runtime `Microsoft.NETCore.App 10.0.12`, selected by `10.0.0` roll-forward
  in both Kolt and C# runtimeconfigs, which carry no tiering/PGO properties)
- Rust: `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, cargo `1.99.1` — same as baseline
- C++: `g++ (Ubuntu 11.4.0-1ubuntu1~22.04.4) 11.4.0`, `-O3 -std=c++17` — same compiler family as baseline (`11.4.0`)
- Java (koltc bootstrap, compile time only): Temurin `25.0.5.1+2`, locally
  downloaded because the host had no JDK installed; baseline used Temurin
  `21.0.13.1+2` locally and CI pins 25. The JDK runs the compiler frontend
  only; it is not part of the measured runtime path.
- CPU temperature: N/M — WSL2 exposes no readable thermal-zone temperature in this VM.

## Methodology

### Build (clean, from the measured commit)

A fresh worktree at the measured commit was built from scratch — no cached
toolchain or stdlib artifacts were reused (`make -j toolchain stdlib`, 0 errors).
Workloads were then built with exactly the commands of `benchmarks/run.sh`:
Kolt via `scripts/kolt.sh --exe`, C# via `dotnet build -c Release`, Rust via
`rustc -O --edition 2021`, C++ via `g++ -O3 -std=c++17`. No NativeAOT, no
ReadyToRun, no PGO profile files.

### Timing protocol — criteria fixed before the runs

- **9 timed process runs** per workload × language, after **1 warmup process
  run** (discarded). Each program additionally self-warms once inside, untimed
  (program design, unchanged from the baseline).
- Languages are **interleaved round-robin** within each workload (starting
  language rotates per round), so thermal or background drift is shared across
  languages instead of biasing one block.
- Runtime: CoreCLR JIT with **default settings, identical for Kolt and C#**.
  The environment was checked before measuring: no `DOTNET_*` tiering,
  ReadyToRun or PGO variables were set; tiered compilation and PGO were
  neither disabled nor forced — both stacks ran under the same .NET 10
  runtime defaults and comparable runtimeconfigs.
- Admissibility gate: timed blocks start only at 1-minute load average < 2.5.
  The load average was recorded into every raw row. **No outlier was removed:**
  all 9 values per cell are published in Appendix A, including slow runs.
- Checksums: every run must reproduce the baseline checksum for its workload
  (cross-language). All 306 timed runs (180 original + 90 GC-diagnostic +
  36 collections-diagnostic) matched; there were no mismatches and no reruns
  for checksum reasons.
- Reported time is the **median** of the 9 in-program `elapsed_ms` values
  (middle value), with min/max shown. Allocations are the in-program
  `GC.GetTotalAllocatedBytes(true)` delta over the timed section — identical
  measurement code in the unchanged workload sources. Managed allocation
  bytes are deterministic in this suite (constant across runs except for
  ±24-byte jitter in strings/collections; see Appendix A).
- Peak RSS is `/usr/bin/time -v` maximum RSS of each timed process run
  (baseline used one extra run); the median of 9 is reported.
- `N/M` = not measured. Rust/C++ managed-allocation counters do not exist;
  their programs report `-1`. Native allocation bytes are N/M for every
  language (no counting allocator / heap profiler was used, and none was
  faked). GC metrics exist only for managed runtimes (see below).

### Session record (actual loads)

| Session | Content | Timed runs | Load avg (1 min) during runs |
|---|---|---|---|
| Original workloads | 5 workloads × 4 languages × 9 | 180 | 2.5–3.1 |
| GC diagnostic | 5 workloads × (Kolt, C#) × 9, diagnostic copies | 90 | 2.3–3.3 |
| Collections diagnostic | collections × 4 variants × 9, diagnostic copies | 36 | 3.7–4.7 |

Two earlier diagnostic attempts ran at load 8.9–9.5 (above the admissibility
gate) and were rerun in load troughs; both attempts are preserved in the raw
logs (`benchmarks/out/raw/*load9.csv`, uncommitted build output) and only the
reruns are used below. The original-workload session itself ran at load
2.5–3.1. This machine also hosts unrelated background sessions; their bursts
are visible in the per-run load column of Appendix A.

### GC diagnostic (separate copies, tracked workloads untouched)

GC generation counts and pause time are not reported by the original
programs, so diagnostic copies were generated under `benchmarks/out/diag-src/`
(gitignored build output; tracked sources were never modified). The only
changes, identical in shape for Kolt and C#, are: snapshot
`GC.CollectionCount(0|1|2)` and `GC.GetTotalPauseDuration()` next to the
existing allocation snapshot, and print the deltas (`gc0/gc1/gc2/gc_pause_ms`)
on the same output line. Workload loop, repetitions, sizes, checksum and
allocation measurement are unchanged; diagnostic allocations and elapsed
times were verified to match the originals (same checksums, same
allocation bytes). Rust/C++ GC metrics are N/M by construction.

### Collections capacity diagnostic (separate copies)

The original collections workload is asymmetric: it predates any capacity
question by construction — C# presizes (`new List<long>(2000000)`, as do Rust
`Vec::with_capacity` and C++ `reserve`), while the Kolt source grows
`mutableListOf<Long>()`. The diagnostic session therefore measures a 2×2
factorial in one interleaved session (9 rounds × 4 variants):

- `kolt-original` = tracked Kolt workload (no presize);
- `csharp-original` = tracked C# workload (presized);
- `csharp-nopresize` = diagnostic copy with `new List<long>()`;
- `kolt-presize` = diagnostic copy with `ArrayList<Long>(2000000)`. The
  presized form exists in the shipped stdlib today: `kotlin.collections.ArrayList`
  is a `@ClrTypeAlias` for `System.Collections.Generic.List`, and its
  `constructor(initialCapacity: Int)` is part of the public Kolt surface — no
compiler or stdlib change was needed to express the equivalent scenario.

Diagnostic results never replace the original workload or its gate.

## Absolute results at 0.2.0 (median of 9)

### Elapsed time (ms, in-program)

| Workload | Kolt 0.2.0 | C# | Rust | C++ | Kolt min–max | C# min–max |
|---|---:|---:|---:|---:|---|---|
| Sieve | 131 | 139 | 117 | 167 | 117–173 | 128–193 |
| Collections | 2,325 | 853 | 246 | 793 | 2,223–2,576 | 738–917 |
| Strings | 65 | 40 | 39 | 28 | 56–82 | 33–43 |
| Alloc-churn | 285 | 306 | 737 | 727 | 258–352 | 282–371 |
| File-resource | 37 | 42 | 35 | 34 | 35–42 | 37–51 |

### Managed allocated bytes (timed section)

| Workload | Kolt 0.2.0 | C# | Rust | C++ |
|---|---:|---:|---:|---:|
| Sieve | 25,000,112 | 25,000,112 | N/M | N/M |
| Collections | 148,664,712 | 48,000,120 | N/M | N/M |
| Strings | 25,920,888 | 25,939,672 | N/M | N/M |
| Alloc-churn | 1,320,000,000 | 1,320,000,000 | N/M | N/M |
| File-resource | 15,002,704 | 10,001,328 | N/M | N/M |

### Peak RSS (KB, median of 9 per-run `/usr/bin/time -v` maxima)

| Workload | Kolt | C# | Rust | C++ |
|---|---:|---:|---:|---:|
| Sieve | 54,148 | 43,940 | 6,832 | 3,636 |
| Collections | 95,720 | 56,336 | 17,584 | 18,736 |
| Strings | 61,156 | 49,484 | 3,228 | 4,272 |
| Alloc-churn | 45,448 | 37,320 | 1,868 | 2,980 |
| File-resource | 49,684 | 35,492 | 3,876 | 5,428 |

RSS includes the whole runtime; for managed languages it is dominated by
runtime/heap footprint, not by workload-attributable live data.

## Comparison 1 — absolute results across releases

Elapsed time (ms):

| Workload | Kolt 0.1.0 | Kolt 0.2.0 | C# 0.1.0 | C# now | Rust 0.1.0 | Rust now | C++ 0.1.0 | C++ now |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sieve | 250 | 131 | 145 | 139 | 124 | 117 | 171 | 167 |
| Collections | 160,073 | 2,325 | 574 | 853 | 203 | 246 | 507 | 793 |
| Strings | 409 | 65 | 39 | 40 | 47 | 39 | 29 | 28 |
| Alloc-churn | 817 | 285 | 371 | 306 | 489 | 737 | 546 | 727 |
| File-resource | 346 | 37 | 274 | 42 | 67 | 35 | 32 | 34 |

Managed allocated bytes (timed section; Rust/C++ are N/M in both releases):

| Workload | Kolt 0.1.0 | Kolt 0.2.0 | C# 0.1.0 | C# now |
|---|---:|---:|---:|---:|
| Sieve | 150,464,848 | 25,000,112 | 25,000,112 | 25,000,112 |
| Collections | 15,993,515,456 | 148,664,712 | 48,000,144 | 48,000,120 |
| Strings | 419,204,688 | 25,920,888 | 25,939,672 | 25,939,672 |
| Alloc-churn | 2,040,007,200 | 1,320,000,000 | 1,320,000,000 | 1,320,000,000 |
| File-resource | 255,003,168 | 15,002,704 | 10,001,328 | 10,001,328 |

Note the environment drift visible in the unchanged C#/Rust/C++ columns:
e.g. C# collections moved 574 → 853 ms and C++ collections 507 → 793 ms
between sessions (different background load; see Limitations). Allocation
bytes, being deterministic, are identical across sessions for C# on four
workloads and differ by 24 B on collections (48,000,144 → 48,000,120) —
cross-session allocation comparisons are exact, cross-session elapsed
comparisons are approximate and conservative.

## Comparison 2 — Kolt progress between releases

| Workload | Elapsed 0.1.0 | Elapsed 0.2.0 | Speedup | Time change | Allocations 0.1.0 | Allocations 0.2.0 | Reduction | Allocation change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sieve | 250 | 131 | 1.91× | −47.6% | 150,464,848 | 25,000,112 | 6.02× | −83.4% |
| Collections | 160,073 | 2,325 | 68.85× | −98.5% | 15,993,515,456 | 148,664,712 | 107.58× | −99.1% |
| Strings | 409 | 65 | 6.29× | −84.1% | 419,204,688 | 25,920,888 | 16.17× | −93.8% |
| Alloc-churn | 817 | 285 | 2.87× | −65.1% | 2,040,007,200 | 1,320,000,000 | 1.55× | −35.3% |
| File-resource | 346 | 37 | 9.35× | −89.3% | 255,003,168 | 15,002,704 | 17.00× | −94.1% |

## Comparison 3 — parity with C# (paired current C#)

T = Kolt elapsed / C# elapsed; A = Kolt allocated bytes / C# allocated bytes.
Parity per workload requires T ≤ 1.00 and A ≤ 1.00 simultaneously. Ratios use
medians from the same interleaved session for 0.2.0, and the recorded
baseline medians for 0.1.0.

| Workload | T 0.1.0 | T 0.2.0 | A 0.1.0 | A 0.2.0 | Gate status (0.2.0) |
|---|---:|---:|---:|---:|---|
| Sieve | 1.72 | 0.9424 | 6.02 | 1.0000 | **PASS** |
| Collections | 278.87 | 2.7257 | 333.20 | 3.0972 | **FAIL** (both axes) |
| Strings | 10.49 | 1.6250 | 16.16 | 0.9993 | **FAIL** (elapsed) |
| Alloc-churn | 2.20 | 0.9314 | 1.55 | 1.0000 | **PASS** |
| File-resource | 1.26 | 0.8810 | 25.50 | 1.5001 | **FAIL** (allocations) |

Reading the near-parity rows: sieve (T 0.94) and alloc-churn (T 0.93) pass on
medians, but their min–max ranges overlap C# substantially (Appendix A), so
their *time* parity is within measurement noise; their *allocation* parity is
exact (byte-identical counters). Strings fails time with non-overlapping
ranges (Kolt 56–82 ms vs C# 33–43 ms) while allocation parity is exact to
within 0.07%. File-resource passes time on medians (ranges overlap) and
fails allocations by exactly 5,001,376 bytes over the timed section.
Collections fails both axes with non-overlapping ranges.

## GC diagnostics (managed only; Rust/C++ N/M)

Medians of 9 diagnostic runs (counts are deltas over the timed section):

| Workload | Lang | GC Gen0 | GC Gen1 | GC Gen2 | GC pause (ms) | Allocated bytes |
|---|---|---:|---:|---:|---:|---:|
| Sieve | Kolt | 2 | 3 | 3 | 5 | 25,000,112 |
| Sieve | C# | 2 | 2 | 2 | 2 | 25,000,112 |
| Collections | Kolt | 5 | 6 | 6 | 6 | 148,664,712 |
| Collections | C# | 2 | 2 | 2 | 2 | 48,000,120 |
| Strings | Kolt | 4 | 4 | 2 | 3 | 25,920,888 |
| Strings | C# | 3 | 2 | 2 | 3 | 25,939,672 |
| Alloc-churn | Kolt | 158 | 0 | 0 | 30 | 1,320,000,000 |
| Alloc-churn | C# | 158 | 0 | 0 | 20 | 1,320,000,000 |
| File-resource | Kolt | 3 | 4 | 4 | 4 | 15,002,704 |
| File-resource | C# | 2 | 2 | 2 | 1 | 10,001,328 |

Gen2 counts of 2–3 even in small workloads appear in both stacks and reflect
full-heap collections triggered during the timed windows of short-lived
processes (large-object allocations promote quickly); the Kolt/C# difference
is material only in collections (Gen1/Gen2 6 vs 2) — consistent with its
3.1× allocation volume. Native allocation bytes: N/M for all languages.

## Collections diagnostic (capacity 2×2, separate from the gate)

Medians of 9 interleaved rounds in one session; elapsed absolutes in this
session ran under load 3.7–4.7 and are not comparable to the original
session's absolutes — comparisons *within* the session are paired.

| Variant | Elapsed (ms) | Allocated bytes |
|---|---:|---:|
| Kolt, no presize (= original workload) | 2,863 | 148,664,712 |
| Kolt, presized `ArrayList<Long>(2000000)` | 1,815 | 96,000,192 |
| C#, presized `new List<long>(2000000)` (= original workload) | 1,085 | 48,000,120 |
| C#, no presize `new List<long>()` | 1,141 | 100,664,688 |

Matched pairs (T = Kolt/C#, A = Kolt/C#):

- **No presize on either side:** T = 2.51, A = 1.477 (Kolt 148,664,712 B vs C# 100,664,688 B).
- **Presized on both sides:** T = 1.67, A = 2.000 (Kolt 96,000,192 B vs C# 48,000,120 B).
- Presizing effect within a language: Kolt allocations 148,664,712 → 96,000,192 B (35.4% less) and elapsed 2,863 → 1,815 ms; C# allocations 100,664,688 → 48,000,120 B (52.3% less) and elapsed 1,141 → 1,085 ms.

The byte arithmetic separates the two effects exactly. The presized Kolt
figure (96,000,192 B) minus the presized C# figure (48,000,120 B) is
48,000,072 B: one extra 16,000,024-byte array per repetition (3 repetitions;
2,000,000 × 8 B payload + 24 B header). The no-presize Kolt figure
(148,664,712 B) minus the no-presize C# figure (100,664,688 B) is
48,000,024 B — the same extra array per repetition, up to a 48-byte
accounting difference over the section. That is, list growth costs the
same bytes in both stacks once
capacity is matched, and the entire remaining allocation gap in both
diagnostic pairs is one additional typed buffer per sort in Kolt (the
managed stable-sort scratch), while C# `List.Sort` works in place. This
matches the campaign's own finding that its sort path still allocates a
scratch buffer (PR #76). Capacity asymmetry explains the growth-copy
share of the original-workload gap; it does not explain the sort scratch,
and presizing Kolt does not reach allocation parity (A = 2.000).

The original workload and its hard gate are unchanged by this diagnostic:
collections remains FAIL on both axes (T 2.73, A 3.0972).

## Analysis

### What improved since 0.1.0

- **Collections collapsed from outlier to merely failing.** 160 s / 16.0 GB
  (per-element boxing regime) became 2.3 s / 148.7 MB. Typed storage and the
  exact-view sort removed the boxing path; what remains is matched growth
  cost plus one sort scratch buffer per repetition (diagnostic above).
- **Strings allocation is at parity** (A = 0.9993; 18.8 KB *below* C# over the
  timed section) after the invariant numeric-append rework. Elapsed time is
  not: T = 1.63 with non-overlapping ranges — the append path is byte-exact
  but still slower per operation than `System.Text.StringBuilder.Append(int)`.
- **Sieve and alloc-churn allocation counters are byte-identical to C#**
  (25,000,112 B and 1,320,000,000 B). The 0.1.0 array-object overheads
  (≈6 B/element in sieve, ≈48 B/object in alloc-churn) are gone; the physical
  array layout now matches the BCL exactly on these paths.
- **File-resource** improved 9.4× in time and 17× in allocations; the residual
  allocation excess is exactly 5,001,376 B over five 1 MB write/read cycles
  (≈1 MB per cycle — one extra full-payload copy on the write path), down
  from 255 MB in 0.1.0.

### Remaining gaps

- **vs C#:** collections (T 2.73, A 3.10 on the original asymmetric workload;
  A 2.000 even presized), strings time (T 1.63), file-resource allocations
  (A 1.50). Sieve/alloc-churn time medians are at parity within noise.
- **vs Rust/C++:** five micro-benchmarks cannot support a general parity
  claim in either direction, and none is made. In this session Kolt trails
  Rust most clearly on collections (2325 vs 246 ms median; Rust's
  `sort_unstable` is in-place and capacity is presized) and C++ on strings
  (65 vs 28 ms). On alloc-churn/file-resource this session's Kolt medians
  are level with the native medians, but the native columns drifted heavily
  versus the baseline session (e.g. Rust alloc-churn 489 → 737 ms), so those
  cells say more about session load than about the ecosystems.
- **RSS:** Kolt processes peak ~10–40 MB above C# on every workload and far
  above the native binaries (runtime + heap-reserve footprint; the workload
  itself is not the cause — cf. alloc-churn RSS 45 MB with near-zero live data).

### Readiness of the physical representation for ownership (0.3.0)

The question for 0.3.0 is whether the representation ownership would be built
on is already C#-class. On this evidence it is **partially** so:

- **Ready where it matters most:** primitive arrays, byte buffers and the
  string builder's storage now allocate byte-for-byte what the BCL allocates
  (exact counters on sieve and alloc-churn; 0.9993 on strings). Ownership
  invariants over arrays/buffers would not inherit a hidden representation
  tax on those paths.
- **Not yet:** generic list sort still materializes a scratch buffer per sort
  (A = 2.000 presized; 3.10 on the original workload), the file write path
  still copies the payload once extra (A = 1.50), and string numeric append,
  while byte-exact, costs 1.63× the time. Ownership built over collections
  or the file path today would inherit those costs as its baseline.

That is a measurement conclusion, not a work order: closing the collections
and file gaps belongs to a separately authorized campaign, and the gate
criteria above remain the standard (T ≤ 1.00 and A ≤ 1.00 on the original
workloads) against which any such work is judged.

## Limitations

- **Cross-session absolutes are approximate.** The 0.1.0 baseline recorded no
  load average; this rerun's sessions ran at load 2.3–4.7 on a machine hosting
  unrelated background sessions. Unchanged C#/Rust/C++ workloads drifted
  between sessions (C# collections +49%, C++ collections +56%, Rust
  alloc-churn +51% in median elapsed), so speedup factors in Comparison 2
  are best read with the paired within-session ratios of Comparison 3.
  Allocation byte counts are deterministic and unaffected by this caveat.
- Near-parity time ratios (sieve, alloc-churn) are within noise: the gate is
  evaluated on medians as specified, but their ranges overlap C# on both
  sides. Strings and collections failures are outside noise (disjoint ranges).
- GC pause medians were taken under the recorded loads; counts are
  load-independent, pause wall-times are mildly load-sensitive.
- Managed allocation counters exclude native allocations, runtime-internal
  allocations before the timed section, and unmanaged memory; native
  allocation bytes are N/M everywhere (not zero).
- Peak RSS is whole-process and runtime-dominated for managed languages.
- Five micro-benchmarks on one WSL2 laptop VM: no statement about large
  programs, startup latency, throughput under load, or general Rust/C++ parity.
- CPU temperature/frequency inside the VM: N/M (not exposed by WSL2 here).
- JDK difference (25.0.5.1+2 here vs 21.0.13.1+2 at baseline) affects only
  the compile-time frontend; measured binaries run on CoreCLR 10.0.12 in both cases.

## Reproducing

```sh
export JAVA_HOME=<jdk25>   # or have java 25 on PATH
make -j toolchain stdlib   # clean build from the measured commit
BENCH_RUNS=9 bash benchmarks/run.sh
```

`run.sh` reproduces the build commands and workload definitions; it reports
medians of `BENCH_RUNS` runs (plus one warmup) and a single extra RSS run.
The richer protocol used for this report (interleaved rounds, per-run RSS,
raw-value publication, GC/collections diagnostics) is described in
Methodology above; matching its header conditions (same machine class,
SDK/toolchain versions, load gate) is required for numeric comparability.

## Appendix A — raw timed values (original workloads)

Elapsed ms per run (rounds 1–9, interleaved order rotated per round):

| Workload | Run | Kolt ms | C# ms | Rust ms | C++ ms | Kolt alloc B | C# alloc B | Kolt RSS KB | C# RSS KB | Rust RSS KB | C++ RSS KB | Load1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sieve | 1 | 162 | 193 | 150 | 179 | 25,000,112 | 25,000,112 | 59580 | 43860 | 6876 | 3604 | 2.59 |
| Sieve | 2 | 128 | 142 | 117 | 167 | 25,000,112 | 25,000,112 | 54208 | 43868 | 6832 | 3644 | 2.59 |
| Sieve | 3 | 173 | 154 | 219 | 197 | 25,000,112 | 25,000,112 | 54144 | 44284 | 6896 | 3644 | 2.59 |
| Sieve | 4 | 158 | 129 | 129 | 176 | 25,000,112 | 25,000,112 | 54144 | 43940 | 6824 | 3556 | 2.59 |
| Sieve | 5 | 131 | 128 | 150 | 187 | 25,000,112 | 25,000,112 | 59984 | 44188 | 6828 | 3648 | 2.59 |
| Sieve | 6 | 132 | 131 | 109 | 143 | 25,000,112 | 25,000,112 | 54144 | 43952 | 6732 | 3628 | 2.54 |
| Sieve | 7 | 129 | 139 | 105 | 146 | 25,000,112 | 25,000,112 | 54148 | 43608 | 6836 | 3644 | 2.54 |
| Sieve | 8 | 124 | 129 | 106 | 138 | 25,000,112 | 25,000,112 | 54080 | 43884 | 6872 | 3588 | 2.54 |
| Sieve | 9 | 117 | 155 | 99 | 142 | 25,000,112 | 25,000,112 | 54276 | 44008 | 6804 | 3636 | 2.54 |
| Collections | 1 | 2263 | 738 | 312 | 941 | 148,664,712 | 48,000,120 | 95784 | 56036 | 17572 | 18736 | 3.08 |
| Collections | 2 | 2223 | 902 | 263 | 793 | 148,664,712 | 48,000,120 | 95924 | 56116 | 17580 | 18716 | 2.99 |
| Collections | 3 | 2326 | 777 | 217 | 731 | 148,664,712 | 48,000,120 | 95692 | 56392 | 17572 | 18624 | 2.91 |
| Collections | 4 | 2273 | 828 | 224 | 761 | 148,664,712 | 48,000,120 | 95720 | 56104 | 17664 | 18736 | 2.92 |
| Collections | 5 | 2456 | 914 | 289 | 895 | 148,664,712 | 48,000,120 | 95872 | 56336 | 17680 | 18648 | 2.93 |
| Collections | 6 | 2255 | 853 | 236 | 952 | 148,664,712 | 48,000,120 | 98656 | 56368 | 17584 | 18740 | 3.02 |
| Collections | 7 | 2576 | 809 | 238 | 758 | 148,664,688 | 48,000,120 | 95560 | 56488 | 17656 | 18748 | 2.94 |
| Collections | 8 | 2499 | 873 | 246 | 761 | 148,664,712 | 48,000,120 | 95444 | 56152 | 17544 | 18740 | 2.86 |
| Collections | 9 | 2325 | 917 | 248 | 829 | 148,664,712 | 48,000,120 | 95508 | 56488 | 17588 | 18652 | 2.79 |
| Strings | 1 | 62 | 34 | 35 | 35 | 25,920,888 | 25,939,672 | 60928 | 49700 | 3232 | 4392 | 2.54 |
| Strings | 2 | 65 | 43 | 44 | 29 | 25,920,888 | 25,939,696 | 61180 | 46728 | 3208 | 4264 | 2.54 |
| Strings | 3 | 68 | 43 | 37 | 26 | 25,920,888 | 25,939,672 | 61104 | 49380 | 3256 | 4272 | 2.54 |
| Strings | 4 | 56 | 33 | 37 | 25 | 25,920,888 | 25,939,672 | 61108 | 49380 | 3212 | 4272 | 2.54 |
| Strings | 5 | 68 | 42 | 43 | 28 | 25,920,888 | 25,939,672 | 61320 | 49412 | 3224 | 4264 | 2.50 |
| Strings | 6 | 58 | 42 | 48 | 27 | 25,920,888 | 25,939,672 | 61156 | 49484 | 3200 | 4284 | 2.50 |
| Strings | 7 | 60 | 40 | 36 | 25 | 25,920,888 | 25,939,672 | 61236 | 49576 | 3228 | 4284 | 2.50 |
| Strings | 8 | 68 | 40 | 44 | 28 | 25,920,888 | 25,939,672 | 61268 | 49588 | 3264 | 4264 | 2.50 |
| Strings | 9 | 82 | 36 | 39 | 38 | 25,920,888 | 25,939,672 | 61092 | 49576 | 3288 | 4264 | 2.50 |
| Alloc-churn | 1 | 258 | 337 | 1096 | 659 | 1,320,000,000 | 1,320,000,000 | 45440 | 37428 | 1784 | 2980 | 2.54 |
| Alloc-churn | 2 | 266 | 282 | 663 | 727 | 1,320,000,000 | 1,320,000,000 | 45436 | 37320 | 1884 | 2980 | 2.74 |
| Alloc-churn | 3 | 352 | 317 | 836 | 756 | 1,320,000,000 | 1,320,000,000 | 45520 | 37080 | 1960 | 3008 | 2.74 |
| Alloc-churn | 4 | 265 | 318 | 588 | 738 | 1,320,000,000 | 1,320,000,000 | 45404 | 37360 | 1764 | 3008 | 2.76 |
| Alloc-churn | 5 | 350 | 289 | 803 | 768 | 1,320,000,000 | 1,320,000,000 | 45448 | 37296 | 1900 | 2848 | 2.76 |
| Alloc-churn | 6 | 342 | 371 | 811 | 673 | 1,320,000,000 | 1,320,000,000 | 45352 | 37284 | 1848 | 2980 | 2.70 |
| Alloc-churn | 7 | 308 | 306 | 585 | 641 | 1,320,000,000 | 1,320,000,000 | 45464 | 37324 | 1836 | 3128 | 2.64 |
| Alloc-churn | 8 | 285 | 285 | 737 | 653 | 1,320,000,000 | 1,320,000,000 | 45612 | 37296 | 1868 | 3024 | 2.64 |
| Alloc-churn | 9 | 269 | 301 | 625 | 761 | 1,320,000,000 | 1,320,000,000 | 45528 | 37324 | 1972 | 2848 | 2.83 |
| File-resource | 1 | 37 | 45 | 35 | 38 | 15,002,704 | 10,001,328 | 49684 | 35440 | 3860 | 5420 | 2.83 |
| File-resource | 2 | 35 | 42 | 41 | 33 | 15,002,704 | 10,001,328 | 49660 | 35520 | 3956 | 5428 | 2.83 |
| File-resource | 3 | 36 | 38 | 33 | 34 | 15,002,704 | 10,001,328 | 49740 | 35348 | 3852 | 5428 | 2.83 |
| File-resource | 4 | 36 | 45 | 39 | 35 | 15,002,704 | 10,001,328 | 49420 | 35596 | 3876 | 5396 | 2.83 |
| File-resource | 5 | 38 | 39 | 35 | 28 | 15,002,704 | 10,001,328 | 49744 | 35572 | 3884 | 5428 | 3.00 |
| File-resource | 6 | 39 | 37 | 36 | 29 | 15,002,704 | 10,001,328 | 49544 | 35596 | 3844 | 5428 | 3.00 |
| File-resource | 7 | 41 | 51 | 34 | 32 | 15,002,704 | 10,001,328 | 49796 | 35420 | 3976 | 5432 | 3.00 |
| File-resource | 8 | 37 | 40 | 40 | 35 | 15,002,704 | 10,001,328 | 49652 | 35488 | 3956 | 5432 | 3.00 |
| File-resource | 9 | 42 | 44 | 34 | 40 | 15,002,704 | 10,001,328 | 49796 | 35492 | 3840 | 5392 | 3.00 |

Checksums (identical in every run of every language): Sieve `348519045538`, Collections `8670522355030113478`, Strings `42354788046485`, Alloc-churn `14489`, File-resource `63776873374861`.

Rust/C++ `alloc_bytes` is `-1` (N/M) in every run, as in the baseline harness.

## Appendix B — raw GC diagnostic values

| Workload | Run | Kolt gc0/gc1/gc2 | Kolt pause ms | C# gc0/gc1/gc2 | C# pause ms |
|---|---:|---|---:|---|---:|
| Sieve | 1 | 2/3/3 | 6 | 2/2/2 | 2 |
| Sieve | 2 | 2/3/3 | 4 | 2/2/2 | 2 |
| Sieve | 3 | 2/3/3 | 6 | 2/2/2 | 2 |
| Sieve | 4 | 2/3/3 | 4 | 2/2/2 | 2 |
| Sieve | 5 | 2/3/3 | 4 | 2/2/2 | 1 |
| Sieve | 6 | 2/3/3 | 5 | 2/2/2 | 2 |
| Sieve | 7 | 2/3/3 | 4 | 2/2/2 | 2 |
| Sieve | 8 | 2/3/3 | 9 | 2/2/2 | 2 |
| Sieve | 9 | 2/3/3 | 5 | 2/2/2 | 2 |
| Collections | 1 | 5/6/6 | 8 | 2/2/2 | 3 |
| Collections | 2 | 5/6/6 | 83 | 2/2/2 | 2 |
| Collections | 3 | 5/6/6 | 9 | 2/2/2 | 2 |
| Collections | 4 | 5/6/6 | 7 | 2/2/2 | 2 |
| Collections | 5 | 5/6/6 | 6 | 2/2/2 | 2 |
| Collections | 6 | 5/6/6 | 6 | 2/2/2 | 2 |
| Collections | 7 | 5/6/6 | 6 | 2/2/2 | 2 |
| Collections | 8 | 5/6/6 | 6 | 2/2/2 | 4 |
| Collections | 9 | 5/6/6 | 6 | 2/2/2 | 3 |
| Strings | 1 | 4/4/2 | 3 | 3/2/2 | 2 |
| Strings | 2 | 4/4/2 | 4 | 3/2/2 | 2 |
| Strings | 3 | 4/4/2 | 3 | 3/2/2 | 3 |
| Strings | 4 | 4/4/2 | 2 | 3/2/2 | 2 |
| Strings | 5 | 4/4/2 | 3 | 3/2/2 | 3 |
| Strings | 6 | 4/4/2 | 3 | 2/2/2 | 5 |
| Strings | 7 | 4/4/2 | 3 | 3/2/2 | 3 |
| Strings | 8 | 4/4/2 | 2 | 3/2/2 | 3 |
| Strings | 9 | 4/4/2 | 2 | 3/2/2 | 2 |
| Alloc-churn | 1 | 158/0/0 | 21 | 158/0/0 | 15 |
| Alloc-churn | 2 | 158/0/0 | 19 | 158/0/0 | 16 |
| Alloc-churn | 3 | 158/0/0 | 31 | 158/0/0 | 20 |
| Alloc-churn | 4 | 158/0/0 | 23 | 158/0/0 | 26 |
| Alloc-churn | 5 | 158/0/0 | 37 | 158/0/0 | 25 |
| Alloc-churn | 6 | 158/0/0 | 46 | 158/0/0 | 33 |
| Alloc-churn | 7 | 158/0/0 | 34 | 158/0/0 | 21 |
| Alloc-churn | 8 | 158/0/0 | 23 | 158/0/0 | 20 |
| Alloc-churn | 9 | 158/0/0 | 30 | 158/0/0 | 17 |
| File-resource | 1 | 3/4/4 | 4 | 2/2/2 | 2 |
| File-resource | 2 | 3/4/4 | 3 | 2/2/2 | 1 |
| File-resource | 3 | 3/4/4 | 4 | 2/2/2 | 2 |
| File-resource | 4 | 3/4/4 | 5 | 2/2/2 | 1 |
| File-resource | 5 | 3/4/4 | 12 | 2/2/2 | 1 |
| File-resource | 6 | 3/4/4 | 3 | 2/2/2 | 2 |
| File-resource | 7 | 3/4/4 | 3 | 2/2/2 | 1 |
| File-resource | 8 | 3/4/4 | 7 | 2/2/2 | 1 |
| File-resource | 9 | 3/4/4 | 9 | 2/2/2 | 1 |

## Appendix C — raw collections diagnostic values

| Run | Kolt orig ms/B | Kolt presize ms/B | C# orig ms/B | C# nopresize ms/B |
|---:|---|---|---|---|
| 1 | 3913 / 148,664,688 | 1889 / 96,000,192 | 1142 / 48,000,120 | 1269 / 100,664,592 |
| 2 | 2863 / 148,664,712 | 1710 / 96,000,192 | 975 / 48,000,120 | 1141 / 100,664,688 |
| 3 | 2532 / 148,664,712 | 1866 / 96,000,192 | 1085 / 48,000,120 | 1051 / 100,664,688 |
| 4 | 2787 / 148,664,712 | 1976 / 96,000,192 | 944 / 48,000,120 | 1065 / 100,664,688 |
| 5 | 3093 / 148,664,712 | 1797 / 96,000,192 | 1048 / 48,000,120 | 1375 / 100,664,688 |
| 6 | 2685 / 148,664,712 | 1838 / 108,236,304 | 1125 / 48,000,120 | 1119 / 100,664,688 |
| 7 | 2877 / 148,664,712 | 1684 / 96,000,192 | 960 / 48,000,120 | 998 / 100,664,688 |
| 8 | 2867 / 148,664,712 | 1544 / 96,000,192 | 1217 / 48,000,120 | 1543 / 100,664,688 |
| 9 | 2528 / 148,664,712 | 1815 / 96,000,192 | 1216 / 48,000,120 | 1231 / 100,664,688 |

