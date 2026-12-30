# DO report — Step 41 (105-SYNC-BASE-1..3), candidate FROZEN pending primary attestation + CHECK

Fresh sole writer `ses_d465775e2ffeTGLOODuGL709ev`, `N=41/r=1/n=1/3`, manual, overlay
`pdca-dotnet` (inherits `pdca-coder`). Opened against primary-attested boundary pair
sha256 `f5c9d41b…021c4eaa` (cmp exit 0, 1931600/1931600). Root
`/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch `experiment/104-105-native-async`,
HEAD `e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139` verified before first write. No commit before
acceptance; no push/PR/fetch/provisioning.

## Candidate identity

- `observation-step41.md` sha256 `12711032359e6b972c25e8479dfcf12d694ad2590b4953dbcf43c4b651079b82` (main candidate document: workload, #62 differences, results, limits)
- `src/kernel.ll` sha256 `a63359b83bfa52bedc51869414ba24058c376671a7d28f75503470b2c8cc9dda` (handwritten LLVM IR kernel, typed pointers, no stamps/callbacks)
- `src/control.c` sha256 `d67d2c6846bb9b1b97b2131d3e602f7c086622dc4ccc4188aee67de41bb8fb6b` (native-only control, same kernel.o/TU)
- `host/Program.cs` sha256 `2fd46c13cc5267663465578ce36c1023476727b283b3a6ece09ad4121787517c` (IL kernel + ordinary P/Invoke + timing/verify harness)
- `host/host.csproj` sha256 `5b9cda797c55…` (net10.0 exe)
- `inspector/Program.cs` sha256 `7bd3a034d6870afc918488c83cb07d93bb3d36f31eb750d60c77826ed76b453f` (metadata/reflection inspector v3)
- `run_step41.py` sha256 `4fe06610aaa536ce0fa0c1104fdc45e07b3adec42d5dd944e6b21de028149f13`
- `analyze41.py` sha256 `5e580438b2140fd839443d3070b035d36cac02aa728b1045511e94afb37a7c00`
- `verify_step41.py` sha256 `1edfc0b00435ce66ff1ebcb02d6391c919fcbe5a83034e74083876c33446d627`
- `build/libsyncbase.so` sha256 `d649a1a2a0ea6e2f14cfc50a77d0631d2f2f676ad47a1ff3eecd0aa085e26e3d` (reproducible; build artifact, not a product deliverable)
- `build/kernel.o` sha256 `fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92`

## Completed actions and evidence

- Context7 consulted before timing/GC APIs (`Stopwatch.GetTimestamp/Frequency`,
  `GC.GetAllocatedBytesForCurrentThread`, P/Invoke) — `/dotnet/runtime` docs; codegraph MCP
  attempted for new C# symbols (not in index under `.pdca/`), semantics via compiler+inspector.
- Step 41 opened in status (`open_status41.py`; pre-boundary sha `f5c9d41b…`, post-open `5d4cd4b0…`).
- Native build via pinned LLVM 14 absolute paths + recorded `LD_LIBRARY_PATH`:
  `opt -O2` → `llc -O2 -relocation-model=pic` → `kernel.o` → `libsyncbase.so` + `control`
  (`logs/build-*.log` exits 0). Managed host + inspector built Release (exits 0).
- Inspector (v3, `logs/inspector-host.log` sha256 `eec0be18…50c951f`): `NativeBatch`
  PInvokeImpl bit (`attrs=0x2091`, rva=0), reflection reconstructs `DllImportAttribute`,
  no `Suppress*` TypeRef (count 0); `IlKernel` managed. BCL `MetadataReader` ImplMap
  limitation noted in observation (reflection + executed verify used instead).
- Verify: IL ≡ P/Invoke ≡ native-only ≡ Python model
  (`x=2732787679 fnv=6618627841944099107`), host exit 0, control exit 0.
- Timing: host 248 rows (31 reps × 4 batches × IL/PInvoke, interleaved order),
  control 248 rows (2 processes × 31 × 4) — all exits 0
  (`logs/host-timing-1.log` sha256 `5ebe1b19…dff14cdb`, `logs/control-timing-1.log` `379049c0…`,
  `logs/control-timing-2.log` `10e8c531…`). Analysis `analyze41.py` exit 0
  (`logs/analysis41.json` `6a6378a2…`, summary `80d20bad…`): checkpoints equal all paths;
  alloc delta 0 and gen0 delta 0 in all 248 measured intervals.
- Results (ns/completed call): batch0 transition estimate **+5.943** [_flat interval +5.822..+6.077]
  resolved; batch16 −0.044 [−0.473,+0.308], batch256 +0.677 [−2.718,+4.394],
  batch4096 +25.627 [−56.249,+116.472] — all three **INCONCLUSIVE** (interval covers zero).
  IL−native differences reported in observation, never used as transition cost.
- Verifier `verify_step41.py` **46/46 PASS** exit 0 (`logs/verify-step41.log` sha256
  `313b6300…8de8c`): includes compat vs task-start `a35bd10c…` — committed diff confined
  to `.pdca/` (4950 paths), working tree confined to `.pdca/`.
- Failed runs preserved: `logs/first-failed/` (LLVM14 opaque-ptr opt exit 1 → typed pointers fixed;
  inspector v1 ImplMap invisibility; inspector v2 BCL compile failure → reflection probe).
- Prior artifacts: Step 40 observation hash-checked unchanged; `#104`/`#105` originals and
  Steps 26–40 preserved; only `.pdca/issue-104-105/rv1/step41/` + status written.

## Blockers / unfinished

None for DO candidate. Verdict belongs to CHECK (not run in this dispatch).
Not claimed: forced-GC comparison, pause progress, callback/re-entry delay, batch crossover,
`lend`/`lend mutable`, failure-path exception containment, remaining eligibility, concurrent ABA,
forced-GC-overlap cleanup. `105-S2` open; `#105` whole not accepted; campaign not done.
Commit only after independent CHECK acceptance (local, on `experiment/104-105-native-async`);
no push/PR without fresh user show+approve.

## Corrective n=2 (key `step41-baseline-overhead-attribution`; evidence-only round 1 `step41-kernel-equivalence-allocation`)

CHECK r1 (`not accepted`, ses_d4652d135ffe7dQfk0611pVAvL; pinned `check-report-step41-r1.md`): 105-SYNC-BASE-2 unmet by report attribution wording only (first confirmed at n=1, no prior fix); 105-SYNC-BASE-1 unverified (not a confirmed defect) — evidence-only round 1 closed by binding scout observation `step41-kernel-equivalence-allocation-observation.md` (ses_d4650f191ffesVc3DAwTGVrEpt) to frozen artifacts. n=1 snapshots preserved in `n1-snapshots/` before edits (manifest sha256 in status). Corrections (report/summary/verifier bindings only; kernels, artifacts, timing results and raw logs unchanged, no timing reruns): (1) batch0 +5.943 ns/call explicitly = difference of P/Invoke-path and native-only-control medians; residual includes P/Invoke plumbing and caller-loop differences, inseparable in this comparison, not isolated CLR transition cost; batches 16/256/4096 remain INCONCLUSIVE. (2) Allocation boundary stated exactly: managed current-thread counters zero in measured intervals; native measured interval is only the `batch` call loop; preserved IR/object inspection (`logs/inspection-n2.log`: hash recomputation, `nm -u kernel.o`, `nm -D libsyncbase.so`, IR call grep, redump grep) shows no allocator calls in the `batch` body; no runtime native allocation counter or full native-path observation exists in preserved evidence — claim limited to that boundary. (3) Denominator labels clarified: `iters` = calls per repeat (200000/50000/8000/300); n=31 managed reps, 62 native-only rows (2x31) are repetition counts (`logs/analysis41-corrected-summary.log`); original analysis preserved unchanged.
