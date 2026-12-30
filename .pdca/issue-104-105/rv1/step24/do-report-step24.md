# DO report — Step 24 (fresh sole writer, N=24/r=1/n=1/3)

Candidate: one reproducible diagnostic report on the current compiler boundary
for actual isolated Kolt samples against `InteropProbe.Reader.ReadAsync():
Task<int>` (`105-BASE-1..3`). No native execution claimed; no production,
normal-build or existing-test change; accepted #104 artifacts unchanged.

## What was actually run (each run separate log under `step24/logs/`)

- Inventory (`run_step24.py`): git toplevel/branch/HEAD exit 0
  (`/home/alex/sources/kolt-lang-worktrees/issue-104-105`,
  `experiment/104-105-native-async`,
  `65a4c180e8251d6e7321ae925b1e27329a9c28de`); `dotnet --version` exit 0
  (`10.0.401`).
- Relevant environment check for the semantic-core stage only:
  `java -version` exit 127, stderr `FileNotFoundError: [Errno 2] No such file
  or directory: 'java'` (`logs/env-java-version.log`). Not presumed: observed
  now, scoped to the stage-0 JVM build of `Kolt.Semantic.dll` (absent in this
  checkout, `test -s` exit 1). No provisioning performed.
- Fixture build exit 0 (`logs/build-fixture.log`); `InteropProbe.dll` sha256
  `6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4`.
- Metadata inspector exit 0 (`logs/metadata-inspector2.log`): exact
  declaration `InteropProbe.Reader.ReadAsync(): Task<System.Int32>` decoded
  from signature blob `00001512390108` (GENERICINST/CLASS/TypeRef row 14
  `Task\`1`/1×I4). First inspector2 build attempt exit 1 (`CS1061`
  `MetadataReader.TypeSpecifications` absent in net10.0 API), fixed by
  removing that block; successful rerun recorded.
- Frontend CLI (`kolt-frontend.dll` sha256
  `906965ce6df28d8bf16a2b326b3a8066fee91180a4eeb5a5e1963f5c2fa022f2`), 21 runs
  (7 samples × parse/parse --dump-ast/check), zero missing:
  - a-obtain-task: exit 0/0/0 (accepted; simple-name call, inferred local);
  - b-await-seed: exit 1, `KFE0002` (5,27) call on a non-name expression;
  - b2-await-member: exit 0/0/0 (accepted syntactically; member access AST);
  - c-direct-caller: exit 1, same single `KFE0002` (5,27) inside callee;
  - d-generic-task-type: exit 1, `KFE0002` (3,20) generic type arguments;
  - e-suspend-modifier: exit 1, `KFE0002` (3,1) function modifier + (5,27) await call;
  - p-proposed-syntax: exit 1, two `KFE0002` (4,32) and (5,27).
  Summary: `logs/frontend-summary.log`. Expected-negative diagnostic exits are
  recorded as such, never as passes of the sampled forms.

## Candidate conclusions (in `observation-step24.md`)

- Last observed success per form and first observable boundary are separated
  (syntax observed; binder KSE0008/KSE0017 source-predicted and labelled
  PREDICTED, not run; suspension inference absent in the slice by source;
  target lowering not reached; environment boundary only for binder build).
- Managed support described correctly: dll2klib `GetAwaiter` synthesis +
  bir2cir awaitable pattern/state machines = managed CLR path, not native
  support and not absence of `.await()` there.
- First gap order for an isolated Kolt → native path is stated (observable
  binder → Task<T> signature/type → member-call forms → suspend semantics →
  native lowering), with unknowns. Remaining #105 criteria preserved intact.

## Verification

- `verify_step24.py`: first pass 72/80 FAIL preserved
  (`logs/verify-step24-first-failed.log`; verifier/report wording mismatches:
  wrapped governing clause, truncated hashes, java stderr token — candidate
  samples/logs unchanged). After report/verifier wording fixes:
  **80/80 PASS** (`logs/verify-step24.log`), recomputing sample/fixture/frontend
  hashes, metadata blob decode, all 21 exits/diagnostics, AST shapes, source
  anchors, and cumulative confinement.
- `collect_compat24.py`: **PASS** (`logs/compat-step24.log`,
  `logs/task-start-compat-step24.log`): tracked delta vs HEAD and cumulative
  vs task-start `a35bd10c…` confined to `.pdca/` (1002 tracked paths at
  recording); backward-compatible, no existing test/production change.

## Not done / not claimed

No semantic-binder run (executable unavailable without stage-0 JVM build —
out of scope, no provisioning); no Kolt→native lowering; no execution of
sampled Kolt code; no cross-thread/pending/race behaviour; no commit before
CHECK acceptance; no push/PR/fetch/tracking/GitHub publication.
