# DO report — Step 47 (candidate FROZEN pending primary attestation)

Sole writer: ses_d45ee0a58ffeRttJZlVzrjVa5U, N=47/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step47-boundary.md` sha256 `8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4`.
Boundary pair opened against: `28005ad822fe3925327ce912b0ad3b36a962e47970d9ac674e31be524dc3df4a` (primary-attested, cmp exit 0, 2225365/2225365).
Accepted basis: Step 46 closed N=46/r=1/n=1/3 @ `00642baf0b5dedd0f98350fd99bdc1575273cd77`; Steps 26–46 artifacts preserved (verify47 pins step40/step46 observation+sample+compiler; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step47.md` sha256 `37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91` — one controlled InvalidOperationException is caught by the generated adapter, returned to native as ABI sentinel -2147483647, and only the generated caller throws exactly one MixedFaultException after native returns; success path preserved (see §4–5 of observation).
- `samples/faultsync.kolt` sha256 `cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb` (byte-identical to accepted Step 40 sample); probes `samples/u-await.kolt`, `u-unannotated.kolt`, `u-managed-adjust.kolt`, `u-adjust-in-return.kolt`, `u-managed-local.kolt`.
- `compiler/kolt_fault_native.py` sha256 `2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba`; `bridge/bridge.c` sha256 `008c91b2e1e7fe0f07f95cfe37a42fdfcc0c33e96d5723db2c3ce60b1dfbf79d`.
- `fixture/SyncProbe.cs` sha256 `659e28c08b3c744872ee39fcb5e3626caee1ac4e430b30f41be795c63717848d`; `fixture/InteropProbe.csproj`.
- `host/Program.cs` sha256 `a7683b422133736b94decb0a3f5743b4b6906255294bed9aebc05dcf46a13542`; `host/FaultHost.csproj`.
- `inspector/Program.cs` sha256 `0f61c93a8500bb79c61f3a7c79c21aaa484dafe2cff96ee8c69c80dbac8b30b8`; `inspector/Step47Inspector.csproj`.
- Generated (by compiler from sample): `build/generated/ManagedCaller.cs` sha256 `896ff2ecde99128b7f740759013cb4a66ed6866a3b18d23d7b3addec4f0035e9`; `build/generated/FaultGenerated.csproj` sha256 `35437915e68668f5e241451108fa7e9bb140b6e070ad986c76938d80a09a17e7`; `build/faultsync.ll` sha256 `ab761c705761f9f6215ad93646465bb8cc020fc7d49084150be41eeb9382a8cb`; `build/faultsync-capability.json` sha256 `72b03a6b8e34d7d3a9c889f7994da7479028261ce604bebc222597d50656972c`; `build/metadata-descriptor.json`.
- Drivers/verifier: `run_step47.py` sha256 `b8d31f9ab19d7300f2e270030751b9afcae5cdf1364042f562e246d9b2bdda41`; `verify47.py` sha256 `fe374fd5c4235c2ca10b10b8ee897fbc2cf0fa7afd82ab4b106b83a30969eccd`; `collect_compat47.py` sha256 `1362cd64da8b288bcdc2bc416c48bb2ab154efe971dffdaa2fd95f24f4f2b471`; `open_status47.py` sha256 `07227d2d3222cf882db2ea86f623c3ee7e9897388a295429f204a3fffd735f59`; `freeze_status47.py`; `copy_checkpoint_freeze47.py`; `build_packet47.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/faultsync.o` sha256 `feafd7cc57f5f7551b198572653a8c9f9f6be049366b4c008db5557ded8cf43f`; `build/libfaultsync.so` sha256 `88ea55182c2535803b041a76ae961ea7bdd43b9052858f891ec71e99fed46fbc`; host/generated binaries under `build/*-out` (reproducible sources above).

## Result in numbers (from `runs/run-fault-seed13.log` sha256 `64b41b37ef2507871c9e7cca2ec000af1b71baff68110aeb36373a3bdbcb10f1`, `runs/run-success-seed7.log`, `runs/run-success-seed1000.log`)

- Fault run seed=13, exit 0, stderr empty: HANDLE_ACQUIRED/CALLBACK_REGISTERED before LINK1; native stages 1(value13)→10(13); adapter ENTER invocation=1 arg=13; fixture ENTER+THROW invocation=1 `System.InvalidOperationException`/`controlled-fault-step47`; adapter CATCH invocation=1 abiError=-2147483647; native stage12→stage13 (value=-2147483647, traceCalls=4); LINK5_MANAGED_CALLER_ERROR_RETURN nativeReturned=true; exactly one CALLER_FAILURE_OBSERVED (FaultGenerated.MixedFaultException, code=-2147483647); success would-be 85 explicitly notDelivered; then CALLBACK_CLEARED count=1, HANDLE_RELEASED releaseCount=1 beforeExit=true, BRIDGE_END_CALL, RESULT=FAULT_CONTAINED failures=0. No stage 11/2/3, no fixture/adapter return, no success LINK5/LOADER_RETURN.
- Success preserved: seed7→49, seed1000→6007 (stages 1,10,11,2,3; traceCalls=5; RESULT=OK; handle acquired/cleared/released exactly once each). Usage exit 2 ×2. Compiler probes 7/7 exit 1 no outputs.
- Verification: `verify47.py` **67/67 PASS exit 0** (`logs/verify-step47.log` sha256 `7b7af465e91b1c15bbc76b1dbab23423e2c13aa242a16d3936220f8a0fa00ede`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step47.log` sha256 `9c5d642c63fe85bbb85e62d423b7f7606b6a96d3c5b6b1308916da2d36f4db96`). First-failed preserved: runner1 host-out copy FileNotFoundError (`logs/first-failed/runner1/`), verify1 verifier-accounting substring (`logs/first-failed/verify1.log`, 66/67). Context7 (/dotnet/runtime GetFunctionPointerForDelegate, GCHandle Alloc/Free, KeepAlive) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Containment proven only for the single exercised controlled InvalidOperationException (narrow catch in generated adapter). No claim for all exceptions, missing-callback or acquire-denied paths (missing sentinel exists in stub, not exercised), full eligibility acceptance, static ownership, concurrent ABA, or cleanup under forced GC; no production ownership syntax, no movable-CLR-storage/#34 GC claim, no crossover/full 105-S2. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
