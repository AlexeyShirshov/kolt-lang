# Step 11 — generated-program execution measurement (A-09 kernel)

Separate from the Kolt/Roslyn **compiler-cost** report (accepted Step 10,
RECORD-ONLY). This harness measures only execution of already-generated
programs: Fib and sumSquares artifacts produced by three compiler paths,
executed in one pinned target environment (.NET 10.0.12 host selected by
net10.0 roll-forward, default tiered JIT, no `DOTNET_*` overrides).

The accepted Step 10 compiler-cost result is a local RECORD-ONLY baseline:
its 12 paths under `tests/compiler-perf-step10/` are uncommitted, are **not**
modified, copied, staged or committed by Step 11, and are used here only as
reference data (read-only C# case inputs, hashes pinned in `RESULTS.md`).
Compiler costs are not timing bounds here.

## Paths under measurement

| path | generation (outside every timing bound) | workload source |
|---|---|---|
| stage1 | new stage 1: `Kolt.Semantic --emit-bir` → `bir2cir` → `ilemit` (`--runtime-refs` = runtime twin) | tracked `tests/semantic-core/fixtures/positive/{fib,sum-squares}.kolt` |
| legacy | optimized legacy path at this HEAD: `scripts/kolt.sh` (koltc/Kotlin IR → BIR → `bir2cir` → `ilemit`, default settings, the #46 invocation shape) | `cases-legacy/{Fib,SumSquares}.kt` |
| csharp | direct `csc.dll /optimize+ /debug- /nostdlib` with the identical 170-entry compile-reference list | Step 10 `cases/{Fib,SumSquares}.cs` (read-only reference) |

All three produce a library with one static `(int32) -> int32` workload
method (`FibKt.fib` / `SumSquaresKt.sumSquares` / `CompilerPerfStep10.*`).

## Protocol (equal work, identical host)

`exec-runner/` is one typed host for every cell. Per block (one fresh
process) it loads the artifact, binds the method once to a
`Func<int,int>` delegate, runs untimed warmup calls, forces a GC, then
times a fixed call loop with a `Stopwatch` while snapshotting
`GC.GetTotalAllocatedBytes(true)` around exactly that loop. Compilation,
preparation, process startup, warmup/JIT and orchestration are outside
the timed interval by construction.

- Equivalence first: one call at input 10 per cell must give
  `fib(10)=55`, `sumSquares(10)=285` (the accepted Step 09 results).
- Timed units: `fib(25)` and `sumSquares(1000)`, same calls per block for
  every path; per-unit values are block medians ÷ calls.
- Repetitions: 1 discarded warmup process + 11 timed processes per cell,
  round-robin interleaved across paths with rotating start order;
  load average is recorded per block. No outlier removal.
- Ratios: stage1 ÷ each baseline from medians, with descriptive
  quartile-ratio spreads (not confidence intervals). At a zero allocation
  baseline only absolute bytes are published — no ratio is invented.
- Codegen grounding: `ilspycmd -il` dumps of each workload method are
  taken outside timing; method-scoped instruction counts and code sizes
  are parsed from those dumps and published beside the execution numbers.
  Equal program output alone never grounds an allocation/codegen claim.

## Reproduce

```bash
# 1) prepare all artifacts + runner (excluded from timing; needs a JDK for
#    the stage-0/legacy toolchain build only)
bash tests/exec-perf-step11/prepare.sh .pdca/issue-61/rv1/step-11/prepared

# 2) measure (equivalence + IL inspection + timed blocks; writes the JSON
#    and the generated RESULTS.md)
python3 tests/exec-perf-step11/measure.py \
  --artifacts .pdca/issue-61/rv1/step-11/prepared \
  --out-json .pdca/issue-61/rv1/step-11/measurement/results.json \
  --results-md tests/exec-perf-step11/RESULTS.md \
  --raw-dir .pdca/issue-61/rv1/step-11/measurement/raw \
  --il-dir .pdca/issue-61/rv1/step-11/measurement/il

# 3) data-only re-render of RESULTS.md from a saved JSON (NOT a re-measurement)
python3 tests/exec-perf-step11/measure.py \
  --artifacts .pdca/issue-61/rv1/step-11/prepared \
  --out-json /tmp/unused.json --render-from-json <saved-results.json> \
  --results-md tests/exec-perf-step11/RESULTS.md
```

## Applicability to later revisions (Step 17)

`APPLICABILITY.md` records whether these Step 11 measurements may be reused
for artifacts rebuilt from a later product revision, by normalized-IL and
execution-condition comparison (`compare_applicability.py`). It reuses the
Step 11 numbers only where equivalence is established per workload; it is
not a re-measurement and does not repeat the Step 10 compiler baseline.

## Bounds and non-claims

- Kernel scope only (Fib, sumSquares at the pinned inputs); no claim about
  the remaining matrix or the five #46 workloads. The #46 gate (≤ 1.00 per
  workload on its own terms) is preserved, not re-evaluated here, and is
  not a new stage-1 threshold.
- A confirmed avoidable regression or an unresolved difference remains
  open for A-09; a finding is not an A-09 PASS.
- One machine, warm processes; spreads are reported, not hidden.
- Full repository gates are not run by this harness (see the Step 11
  DO report for the existing-gate runs that were made).
