# Project Principles

[ADR 0002](docs/kolt/adr/0002-dotnet-frontend.md) and the [frontend foundation contract](docs/kolt/frontend-foundation.md) establish the target C#/.NET frontend. The Kotlin-specific rules below continue to govern the inherited JVM path and shared backend while it is supported. For the new path, the frontend owns Kolt source semantics, rejects unsupported features explicitly, selects declarations against exact target metadata, and emits BIR; preserve the same CLR lowering/emission boundaries. Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics. Do not change existing behavior or upstream alignment outside the authorized migration scope. #46's execution/allocation parity gate remains mandatory.

The compiler pipeline must preserve strict ownership of meaning. Each layer must
operate only on the facts assigned to it and must not infer semantics owned by
another layer.

- `koltc` must project Kotlin IR into BIR using Kotlin vocabulary and semantics.
  It must not decide the CLR representation of those semantics.
- `bir2cir` must resolve Kotlin semantics into their concrete CLR physical
  representation.
- `ilemit` must emit CIR to CIL one-to-one. It must not re-resolve overloads,
  reconstruct Kotlin semantics, or infer the standard-library ABI.
- Stripping method bodies from reference assemblies must not strip declaration
  signatures, generic constraints, or Kotlin metadata.
- The common source layers of the standard library, coroutines, and atomicfu
  must remain aligned with their upstream projects.
- Internal compatibility may be broken deliberately when doing so enables a
  correct design without breaking Kotlin source compatibility.
- Compiler-produced BIR, CIR, metadata carriers, and DLLs are internal ABI.
  Do not add compatibility fallbacks for artifacts produced by older compiler
  versions, and do not reconstruct missing facts from legacy names, physical
  layout, or method bodies. Artifacts produced by an older compiler are
  unsupported; arbitrary compiler or linker failure is an acceptable breaking
  change, and no dedicated compatibility diagnostic is required.
- Fixes must express general rules that produce valid CLR binaries from
  arbitrary Kotlin source. Do not introduce local special cases tied to a
  particular library or function name.

# User-Program Undefined Behavior

Project-specific undefined behavior is limited to the cases listed in this
section. Do not infer new undefined behavior from an implementation limitation,
an unsupported feature, or a compiler bug. Except for these cases, Kotlin
source retains Kotlin semantics together with the documented CLR interop and
platform deviations.

- The binding annotations that define the compiler-provided stdlib's CLR
  representation are trusted stdlib/compiler inputs. User-authored use of
  `ClrTypeAlias`, `ClrIntrinsic`, `ClrProperty`, `ClrConv`,
  `ClrRefArgument`, or `ClrArrayFactory` is undefined behavior. User-authored use of the compiler
  metadata carriers `ClrExternal`, `ClrEventDeclaration`, `ClrAwaitBridge`,
  `ClrFlagsOperation`, `KotlinDeclarationIdentity`, and `KotlinDefault` is also
  undefined behavior.
  This does not apply to ordinary use of stdlib declarations carrying those
  annotations, nor to the supported user-facing `ClrName` and `ClrField`
  annotations.
- `ClrRef<T>` is compiler vocabulary for a CLR managed reference. Its supported
  user-program forms are passing `byref(x)` directly to a projected CLR
  `ref`/`out` parameter, declaring it as a parameter of a non-suspend Kotlin
  function and accessing that parameter through `.value`, and using
  `var x by byref(refReturningCall())` as the documented live-reference
  delegate. Such a Kotlin parameter is emitted as a real CLR `ref` parameter;
  capturing or storing it is undefined behavior. User-authored return types,
  properties, fields, stored values, or other ordinary uses of `ClrRef<T>`
  remain undefined behavior.
- `StackBuffer<T>` is compiler vocabulary scoped to the literal block of
  `stackBuffer`. The block parameter may be used only through the supported
  stack-buffer operations in that block. It must not be returned, stored,
  captured, passed as an ordinary value, or otherwise escape. A `Span<T>`
  derived from it may be consumed inside the block but must not escape the
  block's dynamic extent. Violating these lifetime rules is undefined
  behavior.
- `ClrEvent<T>` handles read from a projected CLR event or an event implemented
  with `by clrEvent()` may be ordinary parameters, return values, locals, fields,
  stored values, and captured values. Subscription is supported through these
  handles; raising remains supported only through a Kotlin event declaration
  with a synthesized raise accessor. Custom storage and dispatch are supported
  through `ClrEventPolicy<T>` and `by clrEvent(policy)`; subclassing the retained
  `ClrEvent<T>` handle is undefined behavior.

These mechanisms are intentionally not gated on a stdlib or user build mode.
Undefined forms may therefore happen to compile and work. Do not add validation,
diagnostics, build-mode branches, compatibility fallbacks, or special cases
solely to accept or reject them. Do not preserve or deliberately break their
accidental behavior, and do not add fixtures that turn it into a compatibility
requirement. Tests may exercise the supported forms and the compiler-provided
stdlib's use of these mechanisms, but must not assert a particular compiler,
linker, generated-binary, or runtime result for the undefined forms.

# Pull Request Workflow

- Follow [the operational runbook](docs/project/internal/agent-workflow.md) for commands,
  checkpoints, and completion checks. The current user request determines the
  authorized scope; this document does not authorize a milestone loop or release.
- Keep each pull request bounded to its issue. Check the current implementation
  rather than trusting an old diagnosis. Track validated out-of-scope findings
  separately instead of expanding the pull request. Give issues appropriate
  labels and the agreed milestone; do not assign milestones to pull requests.
- Begin each issue in a dedicated Git worktree rather than changing the primary
  working tree.
- While one pull request waits for CI, an independent issue may proceed in its
  own worktree. Normally keep this bounded to one CI-waiting task and one active
  implementation. Keep dependent work ordered; after the base advances, inspect
  relevant changes and integrate them when needed, then validate the new head.
- Open a draft pull request once the focused tests for the changed behavior are
  green. State every outstanding validation step in its description.
  Keep the description concise: scope, approach, validation, and pending steps,
  not a growing status diary.
- Mark the draft pull request ready only after the complete CI full gate for
  its final head has succeeded.
  Local focused checks remain required; routinely duplicating the full gate
  with local `make verify` is not required. Keep that command available for
  diagnosis, without treating it as permission to bypass required CI.
  Verify the run's head SHA and every full-gate lane, not just a green subset
  or aggregate hiding skipped jobs; follow the runbook for the lane checklist.
- Investigate CI failures before merge. Do not request, re-request, or wait for
  GitHub Copilot review; it is not a merge condition. Repository-required
  checks remain in force.
- Report unavailable required checks explicitly. A temporary
  exception requires a current, scoped user decision and never bypasses
  repository protections.
- Validate findings before accepting them. For a finding not adopted, explain
  the evidence in a reply and resolve the thread when authorized.
- When merging a task PR into the milestone `release/<version>` branch is
  in scope, complete the merge rather than leaving it implicitly to the
  user: check CI, review disposition, and the final head SHA, and merge
  only that revision through the normal repository rules, without an admin
  bypass. Merging into `main` is never done by an agent (see below),
  whatever any runbook step says.
- Release exception: a release is a milestone on its `release/<version>`
  branch, and all milestone work merges into that branch. Create
  `release/<version>` from `main` (with the version bump in
  `packaging/Kolt.Versions.props` and its guarded copies) at milestone
  start, before the first task PR; every milestone task PR targets
  `release/<version>` as base — never `main`. Nothing for the milestone
  lands on `main` except through the single release PR. The
  `release/<version>` → `main` pull request is approved and merged only by
  the user — never merge it, however green it is; prepare it (full gate,
  complete description) and hand it over. See `docs/kolt/release-process.md`.
- Never push to `main` in any form — no direct push, no merging a pull
  request into `main` (task, revert, fix, or release PR), no exceptions.
  Every merge into `main` is performed manually by the owner. The agent
  prepares the branch/PR, completes the full gate on the final head, marks
  it ready, and hands over with the PR link. This overrides the merge step
  in `docs/project/internal/agent-workflow.md` §4 whenever the target is `main`; on any
  conflict with this rule, stop and report instead of merging. Committing
  locally on a `main` checkout is allowed; pushing it is not — agent work
  reaches the remote only on task/release branches.

# Execution State and Cleanup

- Keep one compact current checkpoint with scope, worktree, branch, base/head
  commits, issue/PR, validation results, live process
  handles, and the next action. On resume, reconcile it with actual Git, GitHub,
  and process state; do not restart completed work from history.
- Launch long-running gates with resumable process handles and
  durable logs. An observation timeout or silence is not process failure or
  completion. Wait on the existing process; do not duplicate it or cut it off
  because a shell observation window expired. Report completion only with its
  exit status and final result.
- After merge, preserve compact validation/CI evidence outside the
  disposable worktree, then remove the task's clean worktree and used probes.
  Check for uncommitted and untracked work first. Do not force removal, archive
  whole worktrees, or remove other tasks' files. Report material cleanup and
  whether the removed data is reproducible or preserved.
- A requested release is complete only after the matching tag, publication,
  GitHub Release, and isolated public-feed smoke are confirmed. A version bump,
  local package, or successful upload alone is not the release completion proof;
  use the runbook's release checklist.
