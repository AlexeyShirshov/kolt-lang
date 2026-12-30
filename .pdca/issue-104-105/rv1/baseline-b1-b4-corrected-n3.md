# Step 1 baseline — B1–B4, CORRECTED candidate (attempt n=3; B3 scope + B4 checkpoint)

Chain of frozen candidates (each preserved unchanged): original
`baseline-b1-b4.md` (sha256 `c0e07f4b69033f7f0a9c28149f35e10228e7fb82293137939b28462ff3bc35f1`)
→ corrected n=2 `baseline-b1-b4-corrected.md`
(sha256 `0e621cff38dd6917f84e4348032f0090ca71ce8b20f940dcc893cef7df10532d`;
its two B3 fixes confirmed at recheck, no recurrence) → this distinct n=3
file. This correction fixes only the two new confirmed keys of
`check-report-step1-recheck-n2.md`: `B3-llvm-free-scope` (candidate text
below) and `B4-checkpoint-current-attempt` (fixed in the status record
itself; see §B4). B1, B2 and the previously confirmed B3 substance are
carried by exact reference without rerun. Counters: N=1, r=1, n=3/3, rv1.
HEAD `a35bd10c25993937e578e981adc92c2c908fc7a4`.

## B1 (unchanged, by reference)

Worktree/branch/base/head and new-base delta exactly as in the frozen
candidate §B1 (evidence `logs/b1-git.log`); starting test baseline
`make verify-frontend` exit 0, Passed 32/32 (`logs/b1-verify-frontend.log`).
No rerun: inputs unchanged.

## B2 (unchanged, by reference)

Host inventory exactly as in the frozen candidate §B2 (evidence
`logs/b2-inventory.log`): g++/gcc 11.4.0, libuv 1.43.0 dev present,
.NET SDK 10.0.401; LLVM C++ dev toolchain absent in checked locations;
Java absent. No rerun: inputs unchanged.

## B3 (CORRECTED) — decomposition against current implementation and environment

### What exists today on this HEAD (managed CIL path — verified)

1. **Managed suspend lowering exists.** `bir2cir` translates a suspend call
   into a CLR state machine: `SuspendColdLowering.Await.Source.cs:77-110`
   creates the state/resume label, stores the awaiter in a field
   (`__awaiter$<state>`), and performs `IsCompleted` / `OnCompleted` /
   `GetResult`. A Task bridge with CLR `Task`/`Task<T>` result exists:
   `SuspendColdLowering.Source.TaskBridge.cs:12-18,30-55` builds the bridge
   over a `TaskCompletionSource`. (Executor-read this turn; also the pinned
   `b3-current-paths` observation.)
2. **A Kotlin-facing `await` exists — synthesized by `dll2klib`, not declared
   in the CLR stdlib.** This corrects the frozen candidate's over-broad
   "no Task.await() adapter" conclusion (a `.await()` text search in
   `src/stdlib/clr` cannot see synthesized bridges). Verified:
   `src/compiler/dll2klib/Program.cs:2038` calls `AddMemberAwaitBridges` on
   type import; `:3829-3833` recognizes a public instance `GetAwaiter`;
   `:4051` names the bridge `"await"`; `:4069` annotates it `ClrAwaitBridge`.
   This is the general CLR awaitable pattern (Task, ValueTask, WinRT, custom
   awaitables), not a Task-specific implementation. Existing tests use it:
   `tests/interop/consumer/fixtures/ExternalAwaitTests.kt:34-82` awaits
   extension- and member-awaitables on immediate and pending paths.
   **Limit:** existence of this managed mechanism does NOT prove that the
   exact #105 sample (`Reader.ReadAsync()` returning `Task<int>`, then
   `task.await()`, compiled end-to-end to native) already compiles or runs;
   that end-to-end native claim remains unproven (see Missing below).
3. **P/Invoke managed path is present in sources.** Per the pinned
   observation (`PInvokeLowering.cs`, `bir2cir/Program.cs`,
   `ilemit/Emitter.Metadata.cs` path:line refs there; lane
   `tests/special/pinvoke/` exists in-repo). Not executed in this step; no
   `verify-pinvoke` rerun.

### What is missing (correctly scoped — no categorical global absence)

1. **No native suspension path was found in the searched scope.**
   Case-insensitive `llvm|IRBuilder` search over `src/compiler` returned
   only two hits, both `PsiRawFirBuilder` (verified:
   `src/compiler/koltc/src/main/kotlin/koltc/pipeline/ClrStaticScopes.kt:8`
   import and `:178` use) — not LLVM, and not coroutine intrinsics as the
   frozen candidate misstated. The search is limited to `src/compiler`;
   it does not prove absence of native prototypes/files elsewhere, and the
   mere presence of `bir2cir`/`ilemit` does not prove global absence of
   native lowering. Precisely stated: **in the inspected scope, no LLVM
   backend was found**; `bir2cir`/`ilemit` emit CIL on the managed path.
2. Consequently still unevidenced (not disproven globally): a native
   coroutine frame/resume/destroy ABI, a libuv host, cross-thread native
   resumption, and suspension-effect inference to a native target.
   ADR 0004 remains *Proposed* and `docs/guide/async.md` describes
   experiments (both unchanged since the pin, `logs/b2-adr-pinned-diff.log`).
3. The managed await path above is managed-side evidence only; it cannot
   satisfy #105's end-to-end native requirement (105-P1: a CLR-only method
   does not count as end-to-end) and does not replace #104.

### Dependency shape and next step (unchanged in substance)

- **#104 first**: standalone IRBuilder generator + LLVM coroutine lowering
  + libuv host + resume/destroy + yield handshake + ownership model +
  synchronous kernel baseline. #105 reuses only accepted #104 results.
- **#105 second, only on accepted #104**: actual Kolt source → native,
  CLR Task await without blocking the loop, direct continuation→native
  resume, mandatory same-coroutine A→B migration (`7 + 35 = 42`), mixed
  synchronous execution. #105 changes no #104 artifact.
- Next independently achievable results: the LLVM provisioning decision
  and the standalone #104 skeleton. Per PLAN r1 (§Ограничения:
  «Если LLVM недоступен»), the LLVM-free achievable parts of #104 are:
  inventory, decomposition, libuv host skeleton, IR-text/analysis, and the
  ownership model. None of these is excluded; none is required to be
  executed within Step 1 (this step is preparation/baseline only). What
  remains blocked without an LLVM C++ toolchain is the IRBuilder generator
  build/link, module verification, coroutine lowering, native object
  emission/link, and any native run.
- Blocking resource (exact, from B2 evidence): an LLVM C++ development
  toolchain (headers, `libLLVM`, `llvm-config`, `opt`/`llc` or clang) —
  absent in checked locations; minimal unblocking input is a recorded
  user-local LLVM decision/provisioning. Step acceptance does not depend
  on it.
- #62 comparative source unchanged: `.pdca/issue-62/rv1/gc/` (`kernel.c`
  recurrence, `Program.cs`, `report.md` method, `attempts/1/metrics.json`,
  `run.sh`, `reproduction.sha256`).

## B4 (carried; external checkpoint re-freeze at n=2)

Preflight vs executed checks remain as in the frozen candidate §B4
(evidence under `logs/`; full product/gate/native not built or run; only
the .NET frontend component was built/tested). At this n=3 freeze the
updated status — whose §Checkpoint current-attempt contradiction is fixed
in this same correction — is copied (not moved) to the same
primary-authorized external checkpoint path; the copy is recorded
separately in `logs/external-checkpoint-copy-n3.log`
(source/destination, command+exit, both SHA-256, UTC). The prior B4
re-attestation binds only to status sha256
`f4d376f383c174d744e99560ccb7cb3e13b20666ebde0c5561f933143d5d1730` (n=2 pair)
and is NOT assumed to apply; fresh primary attestation of the new pair is
required before recheck relies on B4. No ready recheck packet is emitted
by this correction itself.

## Fix record

| Stable key | Observed | Fix applied (this file) |
|---|---|---|
| `B3-managed-await-boundary` | N=1/r=1/n=1, confirmed, 0 prior fixes | B3 rewritten: managed await correctly attributed to `dll2klib`-synthesized `await` bridge + general awaitable pattern + existing awaitable tests; explicit non-proof of the #105 native end-to-end sample. Confirmed at recheck n=2; no recurrence |
| `B3-native-gap-evidence` | N=1/r=1/n=1, confirmed, 0 prior fixes | B3 rewritten: the two `src/compiler` hits correctly identified as `PsiRawFirBuilder`; native-backend absence scoped to searched area only, no global claim . Confirmed at recheck n=2; no recurrence |
| `B3-llvm-free-scope` | N=1/r=1/n=2, confirmed, 0 prior fixes | B3 rewritten: LLVM-free achievable parts aligned to PLAN r1 (inventory, decomposition, libuv host skeleton, IR-text/analysis, ownership model); none excluded, none required within Step 1 |
| `B4-checkpoint-current-attempt` | N=1/r=1/n=2, confirmed, 0 prior fixes | Status §Checkpoint reconciled to live coordinates (current attempt, completed CHECKs named, resume = fresh attestation → recheck packet); candidate §B4 updated to the n=3 freeze copy |
