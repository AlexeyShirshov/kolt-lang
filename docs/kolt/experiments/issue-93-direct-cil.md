# Direct CIL emission experiment (#93)

This report gives compiler and SDK maintainers the measured tradeoffs of bypassing BIR and CIR. The owner completed the **experiment** with limitations. The independent **#46 release gate is red**. This report is not a release approval, default cutover, migration, or deletion of the existing route.

## What the experiment changes

The explicit `--experimental-direct-pe` option consumes the live #61 bound model and control-flow facts, lowers them in memory, and emits CIL in a PE assembly. The selected route has no BIR/CIR path, legacy tool invocation or silent fallback for unsupported input. The model/`--emit-bir` route and bootstrap remain intact. See `src/compiler/semantic-core/src/Kolt/Experimental/` and `src/compiler/semantic-core/src/Kolt/Semantic/Main.kt`.

The observed working basis was `ba43b0878d73f8b338349c16e8aeaf0257d2d04f` plus experiment changes, not bare HEAD. Final compiler core SHA-256: `1f7a454d26c1c7727ebe4139679905a0258165b6d70cf7f2a3de4f484edff000`. S5 verified 87 differential cases covering 78 fixture sources, 770 subprocesses and 68 expected-negative identities. Grouped and unsupported cases are recorded as such, not counted as successful direct emissions. The base list of 170 ordered target references had SHA-256 `c815623654ffe41afd77122645948ada80cf3d654e734e94ff5a719655db6875`; reference-specific probes intentionally vary this list.

## Compilation results

The 90 measured compilations span three routes: direct, `legacy` (current #61 adapter → `bir2cir` → `ilemit`), and Roslyn. Values are median ± median absolute deviation (MAD).

| Workload | Mode | Route | Samples | Elapsed ms | Managed bytes | Peak RSS bytes |
|---|---|---|---:|---:|---:|---:|
| fib | cold | direct | 5 | 1,941.521 ± 458.538 | 111,828,080 ± 320 | 85,823,488 ± 73,728 |
| fib | cold | legacy | 5 | 17,633.327 ± 1,162.360 | 1,209,421,328 ± 24,288 | 428,089,344 ± 1,409,024 |
| fib | cold | roslyn | 5 | 2,152.630 ± 217.968 | 11,119,720 ± 1,528 | 126,894,080 ± 147,456 |
| fib | warm | direct | 10 | 119.502 ± 20.909 | 15,228,788 ± 7,792 | 89,939,968 ± 1,986,560 |
| fib | warm | legacy | 10 | 5,103.297 ± 653.763 | 1,054,453,716 ± 70,096 | 1,152,681,984 ± 67,801,088 |
| fib | warm | roslyn | 10 | 85.678 ± 17.592 | 5,171,956 ± 212 | 192,008,192 ± 5,595,136 |
| sumSquares | cold | direct | 5 | 1,794.875 ± 160.006 | 102,036,576 ± 712 | 83,378,176 ± 106,496 |
| sumSquares | cold | legacy | 5 | 21,766.416 ± 3,546.763 | 1,200,344,520 ± 871,336 | 429,649,920 ± 2,166,784 |
| sumSquares | cold | roslyn | 5 | 1,927.592 ± 383.819 | 11,212,568 ± 1,584 | 127,414,272 ± 90,112 |
| sumSquares | warm | direct | 10 | 210.563 ± 26.673 | 9,476,428 ± 1,020 | 85,788,672 ± 413,696 |
| sumSquares | warm | legacy | 10 | 4,590.403 ± 488.803 | 1,048,939,052 ± 60,824 | 1,074,530,304 ± 26,437,632 |
| sumSquares | warm | roslyn | 10 | 70.508 ± 6.889 | 5,264,120 ± 316 | 198,727,680 ± 9,103,360 |

| Workload | Mode | Control | Elapsed delta | Managed-byte delta | Peak-RSS delta |
|---|---|---|---:|---:|---:|
| fib | cold | legacy | -88.99% | -90.75% | -79.95% |
| fib | cold | roslyn | -9.81% | +905.67% | -32.37% |
| fib | warm | legacy | -97.66% | -98.56% | -92.20% |
| fib | warm | roslyn | +39.48% | +194.45% | -53.16% |
| sumSquares | cold | legacy | -91.75% | -91.50% | -80.59% |
| sumSquares | cold | roslyn | -6.89% | +810.02% | -34.56% |
| sumSquares | warm | legacy | -95.41% | -99.10% | -92.02% |
| sumSquares | warm | roslyn | +198.64% | +80.02% | -56.83% |

Direct is 89–98% faster by elapsed time than #61 on these pairs. It is 7–10% faster cold but 39–199% slower warm than Roslyn and allocates more managed bytes in each direct/Roslyn pair. Cold means fresh process, not cleared OS caches; warm uses an in-process host. Managed counters include the recorded host/snapshot boundary, not native allocation. These comparisons do not isolate the causal cost of any individual pipeline stage.

## Generated-program results

The artifacts returned `fib(25) = 75025` and `sumSquares(1000) = 332833500` with identical call counts and expected checksums. The runtime host used matched inputs and disabled tiering for this experiment only. Startup, binding and warmup/JIT are outside timing. Blocks include delegate invocation and checksum work. Managed process-wide bytes include harness overhead; Fib's small value is not an exact method allocation estimate. Values show median (min–max), per block, from 66 timed executions plus six discarded process warmups.

| Workload | Route | Samples | Elapsed ms | Managed bytes |
|---|---|---:|---:|---:|
| fib | direct | 11 | 92.119 (83.471–121.612) | 376 (376–376) |
| fib | legacy | 11 | 93.194 (81.280–118.058) | 376 (40–592) |
| fib | roslyn | 11 | 68.239 (58.650–99.929) | 376 (376–376) |
| sumSquares | direct | 11 | 29.193 (27.642–42.767) | 80,480,376 (80,480,376–80,480,376) |
| sumSquares | legacy | 11 | 33.521 (26.868–47.388) | 80,480,376 (80,480,040–80,480,376) |
| sumSquares | roslyn | 11 | 35.245 (27.619–43.167) | 80,480,376 (80,480,040–80,480,376) |

| Workload | Direct elapsed delta vs #61 | Direct elapsed delta vs Roslyn |
|---|---:|---:|
| fib | -1.15% | +35.00% |
| sumSquares | -12.91% | -17.17% |

Direct and #61 timing ranges overlap for both workloads. Roslyn is runtime context, not the #61 control; the Fib median differs, but these observations on a shared host do not isolate the cause or establish general throughput parity.

## Independent #46 release gate: red

The [#46 contract](https://github.com/AlexeyShirshov/kolt-lang/issues/46) and [frontend foundation](../frontend-foundation.md) require elapsed and managed-byte ratios ≤1.00 on **each** original workload, against matched C# using default optimized Release settings. No aggregate substitutes for a miss. The watcher completed all five workloads, with 144 timed executions and 16 warmups, all expected checksums matched. Exit 0 means measurement completion, not parity. Sieve, alloc-churn, and file-resource have repeat blocks because their elapsed ranges overlapped.

| Workload | Timed samples per route | Elapsed Kolt/C# | Managed B Kolt/C# | Elapsed ranges (Kolt / C#, ms) | Outcome |
|---|---:|---:|---:|---|---|
| sieve | 18 | 1.0171 | 1.0000 | 110–151 / 112–130 | Fails elapsed |
| collections | 9 | 2.8787 | 3.0972 | 2045–2448 / 675–894 | Fails both |
| strings | 9 | 1.6842 | 0.9993 | 56–73 / 32–54 | Fails elapsed |
| alloc-churn | 18 | 1.0000 | 1.0000 | 222–352 / 223–308 | Meets numerically; timing unresolved |
| file-resource | 18 | 0.9744 | 1.5001 | 31–188 / 32–51 | Fails allocation |

The task-start snapshot has no matched controlled performance comparison. Neither pre-existing failure at that exact snapshot nor causation by #93 is established. The #46 run exercises the production default, not experimental emission. The owner authorized delivery of the measured experiment without waiving the gate, approving a release, or declaring S7.3 met.

## Reproduce the observations

Use the repository root and fresh output directories. The measured host was Linux x86-64 WSL2, AMD Ryzen 7 5800HS, 8 available logical CPUs, approximately 12.5 GB RAM; .NET SDK 10.0.401 and CoreCLR 10.0.12, JDK 25.0.5.1+2 at `/home/alex/.local/share/jdk-25-dl` for JVM bootstrap. S6 started under load; do not compare its absolute elapsed values to other sessions as though those sessions were isolated.

The following retains the recorded input paths. `NEW_ATTEMPT`, `NEW_COMPILE_RUN`, `NEW_EXEC_RUN`, and `NEW_HOST_DIR` name fresh destinations when replaying:

```sh
export JAVA_HOME=/home/alex/.local/share/jdk-25-dl
export PATH="$JAVA_HOME/bin:$PATH"
bash tests/semantic-core/run-stage1.sh
S5_EVIDENCE=.pdca/issue-93/rv1/S5 S5_ATTEMPT_ROOT=NEW_ATTEMPT \
  S5_RUN_PREFIX=S5R8 python3 tests/semantic-core/run-s5-differential.py
dotnet build tests/compiler-perf-step10/route-runner -c Release \
  -o build/compiler-perf-route-runner
python3 -u tests/compiler-perf-step10/measure-routes.py NEW_COMPILE_RUN \
  --refs-file build/semantic-core/clr-fixture/compile-refs.txt \
  --runner build/compiler-perf-route-runner/RouteRunner.dll \
  --stage0-java /home/alex/.local/share/jdk-25-dl/bin/java
dotnet build tests/exec-perf-step11/exec-runner/ExecRunner.csproj \
  -c Release -o NEW_HOST_DIR --nologo
python3 -u tests/exec-perf-step11/measure-routes.py NEW_COMPILE_RUN \
  NEW_HOST_DIR/ExecRunner.dll NEW_EXEC_RUN
```

The accepted S5 R98 used the same runner through the local `S5/run-durable-matrix.py` wrapper; its `completed-subprocesses.jsonl` and manifest retain exact subprocess argv, exits, reference lists and log hashes. The actual S6 output argument was `.pdca/issue-93/rv1/S6/attempts/final`; S7 used it as input, with host `.pdca/issue-93/rv1/S7/host/ExecRunner.dll` and output `.pdca/issue-93/rv1/S7/attempts/runtime`.

For #46, follow the unmodified workload and toolchain commands in [`benchmarks/run.sh`](../../../benchmarks/run.sh), and the paired procedure in [the benchmark report](../benchmarks-0.2.0.md). The measured watcher ran `make -j2 toolchain stdlib`, then per original workload `bash scripts/kolt.sh --exe -o Bench-WORKLOAD -d KOLT_OUTPUT benchmarks/kolt/WORKLOAD.kolt` and `dotnet build benchmarks/csharp/WORKLOAD -c Release -v q --nologo -o CSHARP_OUTPUT`. `WORKLOAD` is one of sieve, collections, strings, alloc-churn or file-resource. It ran both PE files with `dotnet`, providing separate temp-file paths for file-resource; one discarded process and nine paired timed processes per route and block, rotating start order. It admitted timed blocks only at load1 <2.5 and repeated the overlapping timing ranges. It did not change default runtime tiering or configs. The exact local watcher command was `python3 -u .pdca/issue-93/rv1/S7/regather-r2/watch.py`; `runs.jsonl` in that directory records the individual commands, and `load.jsonl` the admissions. The basic grouped harness alone does not reproduce the controlled interleaving.

See the [sample manifest](issue-93-samples.md) for exact local evidence references and [the compact samples](issue-93-samples.jsonl) to recompute the distributions.

## Recommendation for #62, #87 and #89

Retain direct emission as an opt-in candidate. The large compile-time reduction versus #61 justifies further evaluation; the warm Roslyn gap and managed-byte overhead identify measurement targets for #87/#89, not diagnosed causes. The two execution kernels do not justify default substitution or a runtime speedup claim. For #62, keep the independent production-default #46 red result visible as a release blocker. Do not equate experiment completion with eligibility for a release or default cutover.
