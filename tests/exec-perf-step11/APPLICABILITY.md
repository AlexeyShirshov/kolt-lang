# Step 17 — applicability of the accepted Step 11 execution measurements to the final artifacts

Separate from the Kolt/Roslyn **compiler-cost** baseline (accepted Step 10,
RECORD-ONLY; its 12 paths under `tests/compiler-perf-step10/` are unchanged,
uncommitted, outside this candidate, and its baseline was not repeated here).
This note answers, per workload, whether the accepted Step 11 execution
measurements (`RESULTS.md`, measurement run R04 at revision
`6f1ca9ab2fa1ccca0ba3ce4de8b45d55b5b4e303`, committed in `775c64c3`) may be
reused for the current product (`release/0.2.0@cb8ccca874ab789ca2bdc8be2ba4001b18252cc8`),
or whether a workload must be re-measured. Steps 12 and 15 changed the
semantic path after the Step 11 measurements, so reuse requires proof, not
assumption. Equal program output alone is never the criterion.

## Method (S-17.1)

Artifacts were rebuilt from the current product with the unchanged
`prepare.sh` (Step 17 evidence output `step-17/prepared/`, run S17-R03) and
compared against the artifacts actually measured in Step 11
(`step-11/prepared/`, hashes pinned in `RESULTS.md`) by
`compare_applicability.py` (Step 17 evidence run S17-R09b, exit 0
`ALL_EQUAL`; JSON sha256 `d08bb73ce3e1f96df9f19595f9aa154e2981dffee765dc836da37f0d432eb5f2`):

- **Normalized IL bodies.** For the workload method of each cell, the
  ilspycmd `-il -t <Type>` dump (same inspection shape/version class as
  Step 11, outside any timing bound) is reduced to: method signature,
  code size, `.maxstack`, locals list (slot order and types), and the
  instruction sequence with, per instruction, opcode, operand and byte
  length. Only raw IL offsets are normalized away — a branch target `IL_x`
  becomes the target instruction index, preserving the control-flow graph —
  plus comments/whitespace. Operands are kept in resolved form (constants,
  `ldloc`/`stloc` indices, resolved call targets such as
  `int32 FibKt::fib(int32)`, element types such as
  `newarr [System.Runtime]System.Int32`), so no difference that can affect
  time or allocations is hidden by the normalization.
- **Material execution conditions**, checked in the same run and in the
  Step 17 conditions/assembly-reference probes (S17-R06/S17-R07b):
  workload source identity (git blobs at the measurement and current
  revisions), backend/toolchain source identity (`bir2cir`, `ilemit`,
  `koltc`, `scripts/kolt.sh`), the exact 170-entry compile-reference list,
  companion files beside each dll, assembly references and method
  signatures of the artifacts, the measurement host harness identity
  (unchanged `exec-runner`/`measure.py` since `775c64c3`), and the target
  runtime/execution mode (below).
- Final artifacts were also executed once per cell through the unchanged
  `ExecRunner` (`measure.py --equivalence-only`, S17-R08; `fib(10)=55`,
  `sumSquares(10)=285` on all three paths) — recorded as a sanity execution,
  not as the equivalence proof.

## Per-workload IL comparison

Dll byte hashes differ between the Step 11 measurement build and the
Step 17 rebuild (rebuilt tool/artifact bytes are not deterministic across
builds); the normalized bodies below are identical, and the
assembly-reference probe (S17-R06) shows identical assembly references
(`System.Runtime 10.0.0.0`, same public key token per path), identical
typedef/methoddef/memberref counts, identical method signature blobs and
RVAs for the old and new dll of every cell.

| workload | path | measured dll sha256 (Step 11) | final dll sha256 (Step 17) | normalized body sha256 | equal |
|---|---|---|---|---|---|
| fib | stage1 | `95571208…` | `14b516bb…` | `e0855ef350f5ea9b2f293c8d517c9a3704460c30105c418083430353c6f5506a` | yes |
| fib | legacy | `cb7965ba…` | `d57a5593…` | `e0855ef350f5ea9b2f293c8d517c9a3704460c30105c418083430353c6f5506a` | yes |
| fib | csharp | `42272517…` | `9bec3986…` | `2a28a7f7a95098e69d56f5e4e510a391293da20efad0da67b6f443578daa5073` | yes |
| sumSquares | stage1 | `18d60ebf…` | `0d03ed9e…` | `a9225db06927e5501e1e59963cb599fb539c1e04cd536adbf8f00a5c6ea77bb5` | yes |
| sumSquares | legacy | `279e645f…` | `3a700bcb…` | `a9225db06927e5501e1e59963cb599fb539c1e04cd536adbf8f00a5c6ea77bb5` | yes |
| sumSquares | csharp | `cc0bbcce…` | `7b2d4eb6…` | `db24d87c443d4e02a524a676dace16b04ac0054cbd0855d6d143316cc8a7968a` | yes |

Material IL observations (identical in measured and final artifacts):

- **fib** (stage1 and legacy bodies identical to each other, as in Step 11):
  code size 29 B, maxstack 3, one `int32` local, 16 instructions; exactly
  two calls, both to the self-recursive `FibKt::fib(int32)`; no allocation
  opcodes (`newarr`/`box`/`unbox.any` = 0). C# body: 24 B, same two
  self-calls, no allocation opcodes.
- **sumSquares** (stage1 and legacy bodies identical to each other):
  code size 45 B, maxstack 4, locals `[int32[], int32, int32, int32]`,
  32 instructions; one `newarr [System.Runtime]System.Int32`, one
  `stelem.i4`, one `ldelem.i4`, one `ldlen`, no calls at all. C# body:
  37 B, same allocation/element opcodes.
- The stage-1 BIR inputs are also byte-identical between the measurement
  build and the final build (`fib.bir.json` sha256 `5e6991ff…`,
  `sum-squares.bir.json` sha256 `4fea5ebc…`), even though Steps 12/15
  changed the semantic core sources (`BirAdapter.kt`, `AstBinder.kt`,
  `Main.kt`, `Model.kt`, `ReturnTypeChecker.kt`): for these two inputs the
  changed path lowers to exactly the measured BIR/IL.

## Material execution conditions

Identical for the measured and final artifacts, per workload:

- **Work volume / protocol.** Unchanged harness since `775c64c3`
  (`exec-runner/Program.cs` sha256 `d760c005…` as in `RESULTS.md`;
  `measure.py` defaults): fib timed unit `fib(25)=75025` ×500 calls/block
  (warmup 100), sumSquares unit `sumSquares(1000)=332833500` ×50000/block
  (warmup 4000); 1 warmup process + 11 timed processes per cell; compilation,
  bootstrap, process startup and orchestration outside the timed loop;
  elapsed = in-host `Stopwatch`, alloc = `GC.GetTotalAllocatedBytes(true)`
  around the same loop.
- **Chosen call targets and dependencies.** fib: only the two
  self-recursive calls above. sumSquares: no calls; the only allocation is
  the workload's own `int[1000]`. Assembly references identical per cell
  (probe S17-R06); companion files identical (stage1/csharp: the single
  dll; legacy: dll + `Kolt.Stdlib.dll` + runtimeconfig, as measured).
- **Sources.** `fib.kolt`/`sum-squares.kolt` git blobs identical at the
  measurement and current revisions; legacy case sources byte-identical to
  the fixtures; record-only Step 10 C# cases at their pinned Step 11 hashes.
  Backend/toolchain sources (`bir2cir`, `ilemit`, `koltc`, `scripts/kolt.sh`)
  unchanged between the revisions — the only `src/` changes in between are
  inside `src/compiler/semantic-core/` (Steps 12/15/16), whose effect on
  these inputs is exactly what the IL comparison ruled out.
- **Compile references.** The preparation list is byte-identical
  (170 entries, sha256 `c815623654ffe41afd77122645948ada80cf3d654e734e94ff5a719655db6875`)
  in the measured and final preparations.
- **Target runtime and execution mode.** Same host stack now as in
  Step 11: .NET SDK `10.0.401`, `csc.dll` sha256 `28a84f96…` (identical to
  the Step 11 `RESULTS.md` pin), effective framework `.NET 10.0.12` for net10.0
  artifacts (printed by every Step 11 block and by the Step 17 equivalence
  blocks), default tiered JIT with no `DOTNET_*` tiering/PGO overrides
  (driver strips them), warm processes by protocol. The Step 11 numbers
  characterize execution of these exact IL bodies under that pinned
  environment; they do not claim cold-start or other-machine timing.

## Decision per workload (S-17.1) and re-measurement (S-17.2)

- **fib — equivalence established; Step 11 evidence reused.** Normalized
  stage1 body, chosen call targets, dependencies, work volume, runtime and
  execution mode are identical to the measured artifacts, and the legacy
  and C# baselines are likewise identical to their measured counterparts.
  No fresh timing/allocation measurement was taken for fib (S-17.2 is
  conditional on equivalence *not* being established).
- **sumSquares — equivalence established; Step 11 evidence reused.**
  Same grounds as fib. No fresh timing/allocation measurement was taken
  for sumSquares either.

Reused Step 11 numbers (`RESULTS.md`, R04; spreads are descriptive
quartile spreads of the recorded repetitions, not confidence intervals,
and spanning 1.00 establishes neither regression nor equality):

- fib: stage1/legacy elapsed median ratio 0.978 [0.778; 1.263],
  stage1/C# 0.891 [0.595; 1.181]; allocated-bytes ratio 1.000/1.000 at the
  median (592 B/block identical host-interval overhead on every path; the
  workload method contains no allocation op).
- sumSquares: stage1/legacy elapsed 1.003 [0.942; 1.058],
  stage1/C# 0.997 [0.927; 1.075]; allocated-bytes ratio 1.000/1.000
  (4024.008 B/call on every path: one `int[1000]` per call plus identical
  host overhead).

## Avoidable-regression conclusion (S-17.3)

For both workloads: **no confirmed avoidable regression and no unexplained
difference** on this kernel. The final stage-1 bodies are the measured
bodies (stage1 ≡ legacy per workload, as in Step 11), so no stage-1
execution difference can arise from the final IL; the Step 11 elapsed
spreads include 1.00 on every comparison (no elapsed regression or
advantage established within those spreads, under the Step 11 load range
6.64–8.07 on one machine), and allocation medians are identical across
paths. These are bounded kernel conclusions transferred to the final
artifacts by the equivalence above — not an A-09 verdict, not a
re-evaluation of the #46 gate (which keeps its own five workloads and its
≤ 1.00 condition untouched), and no threshold is introduced for stage 1.

## Reproduce

```bash
# 1) rebuild the artifacts from the current product (outside timing)
bash tests/exec-perf-step11/prepare.sh .pdca/issue-61/rv1/step-17/prepared

# 2) normalized-IL + conditions comparison vs the actually measured artifacts
python3 tests/exec-perf-step11/compare_applicability.py \
  --old-artifacts .pdca/issue-61/rv1/step-11/prepared \
  --new-artifacts .pdca/issue-61/rv1/step-17/prepared \
  --out-json .pdca/issue-61/rv1/step-17/applicability/results.json

# 3) sanity execution of the final artifacts (not a re-measurement)
python3 tests/exec-perf-step11/measure.py \
  --artifacts .pdca/issue-61/rv1/step-17/prepared \
  --out-json .pdca/issue-61/rv1/step-17/equiv-final/results.json \
  --equivalence-only
```

## Limits

- One machine, warm processes, as pinned in Step 11; cold-cache execution
  was not measured there and is not claimed here.
- Kernel scope only (Fib and sumSquares at the pinned inputs); the rest of
  the matrix, the five #46 workloads and whole-goal A-09 are not evaluated
  by this note.
- Tool dll bytes differ across rebuilds (sources unchanged); equivalence
  rests on the normalized IL bodies and conditions above, not on dll byte
  identity.
