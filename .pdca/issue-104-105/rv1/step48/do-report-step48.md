# DO report — Step 48 (candidate FROZEN pending primary attestation)

Sole writer: ses_d45df03d5ffeIlidkuTcKNWwIc, N=48/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step48-boundary.md` sha256 `1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e`.
Boundary pair opened against: `6c65852ca796ae11c92d0126786c501b680e63b96509a3ec9f18bbac252e736e` (primary-attested, cmp exit 0, 2268963/2268963).
Accepted basis: Step 47 closed N=47/r=1/n=1/3 @ `0a037f52365105c1b3b04a0af43b33bde6cb8e41`; Steps 26–47 artifacts preserved (verify48 pins step40/step46/step47 observation+sample+compiler; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step48.md` sha256 `993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108` — rule 105-S4 (R1 types, R2 native ops, R3 single ADAPTER_ROUTE to the exact Adjust declaration, R4 call boundaries) applied to the original sample and a semantic variant, with the unbound Triple call rejected at the eligibility boundary and no outputs (see observation §0–4).
- `eligibility-rule-105-S4.md` sha256 `8471af60b1ea59db6e444afebafe71497a475717460e227d1be6f06277906c53`.
- `samples/mixedsync.kolt` sha256 `cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb` (byte-identical to accepted Step 40 sample); `samples/variant.kolt` sha256 `e47f5deb91e83171f593280e71f62b2726ed6adbbe044b780abebcc071423e32` (semantic variant: variantKernel/scaleHelper, Adjust(seed + 2), helper(mid) - 7); `samples/rejected-triple.kolt` sha256 `fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4`; probes `samples/r-*.kolt`.
- `compiler/kolt_eligibility_native.py` sha256 `a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6`; `bridge/bridge.c` sha256 `3ee9d3cd40829cf779f54ab7ebeae55d4e497d594d9c2d2aed5e96c6d6cd14f9`.
- `fixture/SyncProbe.cs` sha256 `58c9050dd95b224016fa4dbeaa602ceb44c0d7b8e765f76f49036303d659a6a6` (Adjust bound; Triple real-but-unbound); `fixture/InteropProbe.csproj`.
- `host/Program.cs` sha256 `6be81565e7703853fb1f43a8177ebedca90ba62f1bddd5c81909113c39e2b7b6`; `host/EligibilityHost.csproj`.
- `inspector/Program.cs` sha256 `793210f78f597f0b220d675e523c8e7041f08aae524ff07ced76f1565edc6bf8`; `inspector/Step48Inspector.csproj`.
- Generated per mode (snapshots preserved): `build/original-snapshot/ManagedCaller.cs` sha256 `daf910f79afb75169ac6e2c093b0445a059816b71924225066c30e506a698c48`, `build/variant-snapshot/ManagedCaller.cs` sha256 `20b46028943a10cd53cfac14e4e743b40345f361871760a41a0d5be3cb22e6d4`, matching `EligibilityGenerated.csproj` files; `build/original-snapshot/eligibility.ll` sha256 `1e90c10f174cd84bf75122d17c4c1fa3757fdfe92538824403e35027a425eea9`, `build/variant-snapshot/eligibility.ll` sha256 `12544dfee3e8517f10eafe976be224257d4a85dabcd3dd58f7249085c3c94f2a`; capability JSONs in snapshots; `build/metadata-descriptor.json` sha256 `9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574`.
- Drivers/verifier: `run_step48.py` sha256 `ff37c0dd2cb28854a9e94486f8d7c841c96f6fc996ef23bc670a54d2cf2c0d7a`; `verify48.py` sha256 `4398bd856bc7479330dd29d8b12ee463499899025a168df1d2326557f57c0f9b`; `collect_compat48.py` sha256 `5e53278011c664e11b82d497954b717fcd82335064f3502ad573f653d506e138`; `open_status48.py` sha256 `3297620b3ebefbef3c9e2422f17145b590fe095903f70af1d32e440567ec5824`; `freeze_status48.py`; `copy_checkpoint_freeze48.py`; `build_packet48.py` (this script; identity is the frozen file at attestation); `transform_compiler48.py`/`transform_compiler48b.py` (Step 47->48 compiler derivation, preserved).
- Build artifacts: per-mode snapshot `eligibility.o` + `libeligibility.so` under `build/<mode>-snapshot/` (snapshots also in do-report identity via packet); host/generated binaries under `build/*-out` (reproducible sources above).

## Result in numbers

- Original sample (byte-identical Step 40): seeds 7→49, 0→7; stages 1,10,11,2,3, traceCalls=5, RESULT=OK; one ADAPTER_ROUTE Adjust call, continuation stage2=mid (22/1).
- Semantic variant: seeds 5→82, 10→142; adapter arg = seed+2 (7/12, computed in generated IR `add i32 %p0, 2`), mid 22/37, helper stage1/stage3 then kernel result, traceCalls=7, RESULT=OK. Same bound declaration/stub decision as original despite different names/arg-expr/arithmetic — distinguishes rule from file/template recognition.
- Rejected variant: `rejected-triple.kolt` compile exit 1 with `ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter` (no `unsupported syntax`), and zero outputs (no IR/capability/generated) — no native path bypasses the rule. Probes 9/9 exit 1 no outputs (String type, unannotated, managed-region Adjust, nested Adjust are ELIGIBILITY_REJECT; unknown-call/await unsupported; tampered/no descriptor metadata-refused). Usage exit 2 x4. Cleanup exactly once in all 4 runs (HANDLE_RELEASED releaseCount=1 beforeExit=true after LINK5, before RESULT); Triple invocations 0 everywhere.
- Verification: `verify48.py` **182/182 PASS exit 0** (`logs/verify-step48.log` sha256 `f97a852760a35f4199162dcdebadd98f72d79194e7eb8503f5cf996285b10830`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step48.log` sha256 `ecd5db52b906cbe3f581df215b5064df343b2f1f84dbfe1c0a4c15ec198a14f7`). First-failed preserved: runner1 variant traceCalls/helper-stage expectations (`logs/first-failed/runner1/`, candidate unchanged in substance), verify1 markdown-substring accounting 181/182 (`logs/first-failed/verify1.log`, verifier-only). Context7 (/dotnet/runtime GetFunctionPointerForDelegate, GCHandle Alloc/Free, KeepAlive; no new APIs beyond Steps 40/47) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Rule 105-S4 proven only on the exercised inputs/subset (one bound adapter Adjust, whole-val shape, synchronous single process/thread). No general automatic partitioner, no Step 47 containment generalization to other exceptions, no whole-Int sentinel non-collision, no missing-callback/acquire-denied execution, no static ownership, no concurrent ABA, no cleanup under forced GC. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
