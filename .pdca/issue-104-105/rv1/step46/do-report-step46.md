# DO report — Step 46 (candidate FROZEN pending primary attestation)

Sole writer: ses_d45fb3529ffeSalawUMRsYliVU, N=46/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step46-boundary.md` sha256 `a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf`.
Boundary pair opened against: `dcba639545a59e74708a07012ecc59479b12055de88b441afaacc1728d746882` (primary-attested, cmp exit 0, 2181002/2181002).
Accepted basis: Step 45 closed N=45/r=1/n=1/3 @ `3d3bd3a5c9374cef69a9064e598bd59b0e039f22`; Steps 26–45 artifacts preserved (verify46 pins PLAN/scout originals; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step46.md` sha256 `6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576` — scoped shared/exclusive lend over a stable unmanaged buffer; runtime restrictions proven vs static guarantees explicitly unproven (see §5 of observation).
- `samples/lendbuf.kolt` sha256 `65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef`; probes `samples/u-await.kolt`, `u-unannotated.kolt`, `u-managed-local.kolt`, `u-arg-mismatch.kolt`.
- `compiler/kolt_lend.py` sha256 `e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77`; `guard/lendguard.c` sha256 `4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806`.
- `host/Program.cs` sha256 `d2b7d6aa8374218e9145de0ef90efce480ffd6f285a74034cd96e3ec3e300231`; `host/LendHost.csproj` sha256 `005e60323f9cff9c7fa69f38105526437d4b82582d80abfe23b67d92bbcab7cc`.
- `inspector/Program.cs` sha256 `a183771fefee1fdc43afba7960acc9130936991e8ca9629dce2a169cfec672be`; `inspector/inspector.csproj` sha256 `6e1f4086621fda91f84afa991f52a8b41692c56b25f91253d695aadf628ff417`.
- Generated (by compiler from sample): `build/generated/LendGenerated.cs` sha256 `6d02a5a6a3c4b12d254ec3bacec7d9fec9d91649a7bb82ea1a3533076ef11b1c`; `build/generated/LendGenerated.csproj`; `build/lendbuf.ll` sha256 `198fe60868d9e2e5f968be81aadf7fdd606840bb2f386828034fa26e72601295`; `build/lendbuf-capability.json`.
- Drivers/verifier: `run_step46.py` sha256 `4fa1615ef6fa8ea5fc5cce7693c42e90cf43664a4705ea94f4b9f4af5438565d`; `verify46.py` sha256 `34de716aec1ad01b9dae4355dacdcb1a18242be271c9a1f1e19faa3d963bb861`; `collect_compat46.py` sha256 `8558e8219ef5c88b9f3fa9777061baaad473ad1233d0cbf13ba99c2bb62b89c3`; `diag_verify46.py` sha256 `e11a372ffaee21794945b34982f190697988c8495006f76ee500098d1444d219`; `open_status46.py` sha256 `ec3628c2b61129a19ec961fcb94e87226b5d1c38118ffee3cbfbdb31396c3afc`; `freeze_status46.py` sha256 `ac8baa2fd9fdddab56d7ad27cdf3acc3ed43bed7a3d46417abc62e628aedf821`; `copy_checkpoint_freeze46.py` sha256 `0454f75e3a5668983daedf632af4af3823c207849340d6d0c14719a1ac342c33`; `build_packet46.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/kernel.o` sha256 `d2396c3b4d514bdff649eff41fdd3bee4bb01ac84cb7282ce8cafd995cf48999`; `build/liblendbuf.so` sha256 `a2dc62e3fbc3df203bb7dfd74945aa158bf11ccac1afc1025b05bc6f8357d5fb`; host/generated binaries under `build/*-out` (reproducible sources above).

## Result in numbers (from `runs/run1.log` sha256 `db6539ef747db216ca5e1d365544144bceaabbc4cab4abadd74318022cc64fe0`, `runs/run2.log` sha256 `fa5d3a5fbb5d5f71bcdcf29c2c2a8874969753d64834d7dffdcc3498b939f492`)

- Tokens per run: 1=shared (sharedCaller), 2=shared (probe-held), 3=mutable (probe-held), 4=mutable (mutableCaller), 5=shared (sharedCaller again); every OPEN has its CLOSE at the same buffer address.
- Snapshots per run: init `[10,20,30,40,50,60,70,80]` sum 360 → shared_after identical → write_deny_shared identical → stale_shared_after identical → mutable_held_after `[17,27,37,47,57,67,77,87]` sum 416 (in-place +7 at same address) → stale_mutable_after identical → mutable_caller_after `[117,…,187]` sum 1216 (= init+107) → owner_final_before_free elem0=`0xDEADBEEF` (owner reuse) then freed.
- Denials per run: DENY_WRITE shared-token(2)→−12 with buffer unchanged; DENY_WRITE stale(2)→−12; DENY_READ stale(2)→−11; DENY_ACQUIRE mutable during shared→0; DENY_ACQUIRE shared during mutable→0; DENY_ACQUIRE mutable during mutable→0; DENY_WRITE stale(3)→−12. Host CHECK 24/24 PASS, exit 0 both runs. Usage exit 2. Compiler probes 4/4 exit 1 no outputs.
- Verification: `verify46.py` **59/59 PASS exit 0** (`logs/verify-step46.log` sha256 `a6506ef84496d8bf2c75a190dcdf40c39aa659987bb00dfee3cbf18ac038f4b8`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`). First-failed preserved: runner1 (missing using), runner2 (write-check order −11 vs −12), verify1 (verifier accounting), runner3-pre-symmetric-probe (superseded successful run) — `logs/first-failed/`, `logs/diag-verify46.log`.

## Non-claims

No static ownership, no full eligibility acceptance, no failure-path exception containment, no concurrent ABA, no cleanup under forced GC, no production ownership syntax, no movable-CLR-storage behavior, no #34 GC-safety/necessity claim, no crossover/full 105-S2. Managed caller acquire-denied return −21 path not exercised by normal callers; second concurrent shared acquire allowed by guard code but not exercised/claimed. 105-S3 beyond this slice and #105 whole remain open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
