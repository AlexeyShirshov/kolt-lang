# Step 13 — differential correctness check (A-07 kernel): stage 1 vs JVM frontend

This harness closes only the differential part of A-07 for the accepted
kernel workloads Fib and sumSquares in intentionally shared semantics.
For comparable inputs, the new stage-1 path and the existing JVM frontend
as a separate oracle must give the same observable result. Accepted
examples: `fib(10)=55`, `sumSquares(10)=285`.

The **primary assertion is pairwise**: `stage1 == legacy` per
(workload, input), observed through one identical ExecRunner host.
Agreement with a constant, or with C# alone, is not the proof; the
55/285 anchors are checked secondarily for both paths. The JVM frontend
is an oracle only — it is not part of stage 1 and stage 1 never falls
back to it. Incomparable semantics are not credited: sources are
byte-identical between the two paths (asserted in `prepare.sh`).

## Paths under comparison

| path | generation | workload source |
|---|---|---|
| stage1 | new stage 1: `Kolt.Semantic --emit-bir` → `bir2cir` → `ilemit`, compiled under a sanitized JVM-free environment (java/koltc/gradle/dll2klib tripwires; tripwire log must stay empty) | tracked `tests/semantic-core/fixtures/positive/{fib,sum-squares}.kolt` |
| legacy (JVM oracle) | `scripts/kolt.sh`: installed `koltc` (JVM program from the Gradle installDist launcher, Kotlin IR → BIR) → `bir2cir` → `ilemit` | `tests/exec-perf-step11/cases-legacy/{Fib,SumSquares}.kt` (byte-identical to the stage-1 fixtures, reused unchanged) |

The semantic-core stage-0 build inside preparation is the inherited
bootstrap step (Java allowed there and recorded); the stage-1
compilation segment itself is JVM-free. The reuse of
`tests/exec-perf-step11/exec-runner` is a shared observation host only,
not a compiler path, and no Step 10 path is used, copied or touched.

## Protocol

- Comparable inputs (non-negative, shared semantics): `fib` at
  0, 1, 2, 10, 15, 20; `sumSquares` at 0, 1, 3, 10, 20, 100.
- One call per cell through ExecRunner (`--warmup-calls 0 --calls 1`);
  `result_each` is the observable result. Raw per-cell logs are written
  by the driver with the run ID assigned before each run and are never
  overwritten (the driver refuses an existing raw log).
- Anchors (secondary): both paths must also give `fib(10)=55` and
  `sumSquares(10)=285`.
- Negative control: stage1 `fib(10)` (55) vs legacy `sumSquares(10)`
  (285) in `--mode pair` must exit 1 with `MISMATCH`, proving the
  comparison distinguishes results rather than vacuously passing.

## Reproduce

```bash
# 1) prepare both artifacts + the shared runner (no timing)
bash tests/differential-step13/prepare.sh build/differential-step13-artifacts

# 2) differential run (writes per-cell raw logs, JSON and RESULTS.md)
python3 tests/differential-step13/run_differential.py \
  --artifacts build/differential-step13-artifacts \
  --runner-dll build/differential-step13-artifacts/exec-runner/ExecRunner.dll \
  --raw-dir build/differential-step13-artifacts/raw-all \
  --json-out build/differential-step13-artifacts/results.json \
  --results-md tests/differential-step13/RESULTS.md

# 3) negative control (expected: exit 1, MISMATCH 55 vs 285; use a fresh raw dir)
python3 tests/differential-step13/run_differential.py \
  --artifacts build/differential-step13-artifacts \
  --runner-dll build/differential-step13-artifacts/exec-runner/ExecRunner.dll \
  --raw-dir build/differential-step13-artifacts/raw-control \
  --mode pair --left stage1:fib --right legacy:sumSquares --input 10
echo "control_exit=$? (expected 1)"
```

Preparation needs a JDK for the stage-0 core build and for the JVM
oracle segment only; the stage-1 compilation segment runs sanitized
with `JAVA_HOME` unset and tripwires on `java`/`koltc`/`gradle`/
`dll2klib`.

## Bounds and non-claims

- Kernel scope only (Fib, sumSquares at the listed inputs). No claim
  for the remaining matrix or the step-12 constructs (whose expected
  values remain hand-derived per `COVERAGE.md`), no timing or
  allocation claim, no Roslyn re-measurement, and no re-evaluation of
  the #46 gate.
- Backward-compatible: no legacy behaviour, existing test or semantic
  core change; this harness and its RESULTS are additive.
- Accepted prior evidence credited where it establishes the comparison:
  Step 11 compared stage 1 vs the optimized legacy path vs C# at
  `fib(10)=55`/`sumSquares(10)=285` on an older HEAD; this harness
  re-binds the pairwise stage-1-vs-JVM equality at the current HEAD
  over multiple inputs with a distinguishing control.
