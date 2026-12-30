# Compare the direct PE route with the Step10 controls

On Linux from the repository root, supply the same SDK-selected reference file used
for the Step10 controls. If you need to generate it and build the toolchain first:

```sh
JAVA_HOME=/home/alex/.local/share/jdk-25-dl \
  bash tests/compiler-perf-step10/prepare.sh build/step10-compile-refs.txt
dotnet build tests/compiler-perf-step10/route-runner -c Release \
  -o build/compiler-perf-route-runner
python3 tests/compiler-perf-step10/measure-routes.py build/route-observations \
  --refs-file build/step10-compile-refs.txt \
  --runner build/compiler-perf-route-runner/RouteRunner.dll \
  --stage0-java /home/alex/.local/share/jdk-25-dl/bin/java
```

Use your JDK 25 location for `JAVA_HOME`. Use a new output directory for each run.
Preparation and output verification are not benchmarked. The driver hashes the
inputs and checks them again at completion. Exact invocation arguments, including
expanded reference lists and CIR paths, are in the specs and per-host logs.
`samples.json` holds observations; `summary.json` gives medians, median absolute
deviations (MAD), minima, maxima, and direct-minus-control deltas. Interpret a
negative delta as lower direct cost, not as a significance test.

* **Cold** means fresh processes, not cold filesystem caches. Each process is
  launched with the same observation host. For #61, the adapter, bir2cir, and
  ilemit run sequentially in three fresh hosts. Add their launch-to-exit elapsed
  times and their process-wide cumulative managed allocations through the compiler
  return. Use the maximum stage RSS reported by GNU `time`, not the sum. Direct
  and Roslyn use one host each. Launch-to-exit includes startup and observation
  host overhead; the allocation snapshot excludes observation output and shutdown.
* **Warm** means repeated full compilation in the same host, including frontend,
  metadata input and PE output. #61 still serializes BIR/CIR to disk and reads
  them back. Do not force a GC between stages or invocations. Report elapsed and
  process-wide managed allocation over the complete iteration. On Linux, reset
  the process RSS high-water mark to current RSS before each iteration; read
  `VmHWM` after the iteration. This peak includes resident state from warmup
  and earlier iterations; it is not a per-invocation allocation delta. If the
  kernel rejects the reset, leave the warm peak unavailable.
* **Phases**: the #61 adapter includes the frontend and BIR write; bir2cir and
  ilemit are complete tool-entry intervals, including their input/output work.
  The direct route's existing diagnostics delimit time to the bound-model
  provenance marker, then to the first lowered function marker, then to the
  PE-written marker. These are marker-to-marker intervals, not isolated method
  costs. The cold outside-`Main` residual includes startup, harness setup and
  teardown, not just runtime initialization. Roslyn has no equivalent frontend
  versus lowering/emission split here. Don't subtract unlike phases or treat
  the whole bir2cir interval as achievable savings.

The Step10 cases use equivalent workload bodies; metadata, language semantics
and artifact shape differ. Roslyn uses optimized library output without a debug
file. All compilers run with the observation host's runtime configuration, not
each tool's standalone runtimeconfig (including Roslyn's server GC preference).
Kolt routes share the exact source and compile refs. Only the legacy emitter
receives the runtime twin for packaging. The one-process probes use `strace`
outside the timed trials. Results cover compilation of two single-file cases,
not multi-file or separate compilation, generated-program performance, or #46.
