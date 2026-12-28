# CHECK receipt — Step 15 READY (freeze checkpoint pair attested by primary)
Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).
## Contract: pdca/references/check.md (complete, verbatim)
# CHECK: evidence, criteria and verdict

Reference for the CHECK phase: the procedure delivered to `pdca-check`. The base contract
(`../SKILL.md`) owns the state machine, the phase exits and the host and permission boundaries; this
file holds what CHECK receives, how it verifies, and what its verdict carries.

## How this reference reaches you

The executor packages this file's **complete contents inline** in every
`pdca-check` dispatch file for a candidate — first CHECK, recheck, step, item or integration.
Read the `.pdca/**` handoff named by the driver through its end marker (continue partial reads).
CHECK has no permission to read the installed reference. If the complete text is absent,
truncated or visibly incomplete, CHECK returns an explicit blocker and no verdict; it does not judge
from the agent prompt alone.

## What CHECK receives

The original task, the acceptance criteria by exact reference to their source (the original task for
user-supplied criteria; the saved plan for PLAN-derived criteria), the frozen candidate's identity,
and the available evidence and observations. Later handoffs use exact references and stable
criterion IDs, not a second paraphrased criteria set. It also receives counters `N`, `r`, `n/3` from
the status, never restated from a brief or earlier turn; the **defect history** (stable defect keys,
observed revisions/attempts, applied fix count, last outcome); and, on a loop-back, the previous CHECK
report and the finding it routed. CHECK takes none of these as established: it assesses the task and
criteria itself, verifies the result against them, and treats the author's restatement as no evidence.

The driver verifies model independence. Judge the candidate and return your verdict
without requesting or waiting for confirmation of your own model or effort.

CHECK is read-only and judges; it runs no proving action and delegates nothing. Its file reads
are limited to `.pdca/**` for task records and evidence.
An observation or run its chosen method needs is requested through the driver, which has
`pdca-executor` produce it or `pdca-scout` observe it.

CHECK is acceptance against the recorded criteria, not a general code review. For a formal
criterion, judge the evidence that demonstrates it (for example, the build exit status or a
validator's coverage and findings). Verify software behavior with tests or direct execution of the
program or API through `pdca-executor`; source text and a successful build alone do not prove
behavior. Accept equivalent solutions on equally strong evidence. Reject a method only for a
demonstrated failure or a binding constraint; cite its source. If the requested result itself
is not behavior (for example, documentation),
`pdca-scout` can make a targeted observation in place and report the criterion-specific finding.

## Evidence packaging

CHECK confirms the frozen candidate identity and criterion IDs, then chooses a verification method
for each criterion before judging evidence completeness. Completeness is the evidence those actual
criteria need under the chosen methods, bound to the candidate — not a pre-method audit of every
manifest link or referenced artifact. Keep the candidate in its checkout. Do not copy or stage
changed product files or diffs under `.pdca/`, or send them inline. CHECK neither requests changed
files nor treats their absence as missing evidence. Persist run logs, measurements, and targeted
observations bound to the candidate instead.

Do not inline a file inventory into the CHECK brief. For large outputs, select a criterion-specific
machine check that runs against the candidate in place.
Have DO return concise, candidate-bound results: the method, coverage (files expected and examined),
exit status, failure counts, a bounded set of actionable examples, and a pointer to the full report.
Read specific report sections only where needed to judge the criterion. Sampling is not proof of
full coverage when the criterion requires it; use a full machine check or mark it unverified.

Missing optional evidence unused by the chosen methods is diagnostic only. For a real gap,
consolidate requests by round: name the criteria, missing observations and proving actions,
including relevant variants. A case inventory is not evidence of behavior. Reuse applicable
logs and results; request only missing or invalidated cases where separable. DO may write and
run a temporary verification probe on the frozen candidate. Preserve its evidence. If a required
behavior or a test required as part of the deliverable is missing, route corrective DO.

## Candidate identity

DO identifies the frozen result and binds each evidence item to the inputs and conditions it actually
covers: relevant product/source, tests, build settings and outputs, runtime configuration, and
meaningful environment. Here, current evidence means applicable to the current result, not necessarily
newly executed. A commit or `HEAD` is a useful locator, not an all-purpose identity test.
Status, logs, manifests, evidence packaging and commit-only changes are bookkeeping unless they change
one of those inputs, are themselves part of the requested result/criterion, or the task explicitly
requires an exact revision. A `HEAD` mismatch alone neither invalidates the result nor requires retest
or STOP; establish relevant-input equivalence from available evidence, and use the existing bounded
evidence-gather path for a targeted clarification when it is unclear. No universal hash, manifest or
audit gate is required.

Reuse each run or artifact whose relevant inputs and conditions remain equivalent; a changed input
invalidates only the evidence that depends on it, not the whole pack. Do not repeat unrelated checks.
An explicit exact-revision requirement remains binding: evidence must cover that revision. A changed
product result still needs CHECK; a report-only change is not a product change unless the report itself
is the requested result/criterion. Keep the result identity and the evidence it supplies distinct, with
durable pointers for any evidence CHECK needs. Correcting only evidence or packaging keeps the product
result identity and does not consume an attempt.

For file-backed observations use **relevant hashes** when available: link each finding to its
criterion, source locations, input paths and digests, including dependencies and conditions
that could change the finding. Compare those inputs with the new freeze. For a local wording
change, request fresh quotes and observations only for changed files and dependent claims
(including cross-file agreement). Reuse the rest by original reference with the equivalence
basis. A new manifest digest alone invalidates no observation. Never relabel stale quotes:
unknown dependencies or an unproven match leave the affected claim `unverified`.

## Assess the criteria

Before judging the result, assess the criteria against the original task: do they cover its
mandatory requirements and the explicit cycle scope, do they contradict each other or the task, is
each one judgeable? Every criterion in the recorded PLAN is binding, whether supplied by the user
or added by PLAN. Acceptance requires `met` for each criterion. Missing coverage, contradiction or
an unjudgeable criterion is a criteria defect for PLAN, not a reason to judge the result against a
weaker reading. One failed candidate is not proof that a criterion is unachievable.

Compare the handoff with the exact sources by stable ID. If only transport distorted an
intact original, request correction through the driver before judging. This changes no
revision or counter. Only explicit user input changes supplied criteria.

A pre-existing observation outside the explicit cycle scope is diagnostic; it does not expand a scoped
criterion. An original-task/global mandatory criterion still binds every cycle and is not waived by a
narrow local scope.

A campaign step follows the agreed credit rule. A forecast or work quota substituted for
the threshold is a criteria defect for PLAN, not a failure of the candidate.

**Verify all mandatory requirements in scope.** A checkable requirement referenced directly in PLAN
is part of acceptance without a separate criterion. Route a genuine coverage defect to PLAN, which
may add a derived criterion under `plan.md` §Criteria. CHECK never defines criteria itself.

A proven contradiction or unresolved ambiguity in the supplied input follows PLAN's clarification
and terminal rules. Carry the exact supplied criterion and the concrete defect to PLAN; do not
weaken the criterion or turn it into an implementation retry.

A measurable goal whose value no available method computes is the same class of defect and resolves as
`goal cannot be measured under the available means`, carrying the missing metric, instrument or
comparable basis — never a proxy invented at CHECK time.

## Verify the result

CHECK verifies that assumptions are justified and conclusions are supported by the evidence, and that
the parts of a composite result are consistent with each other. Findings for one candidate must not
be generalized to the whole goal without additional evidence.

CHECK chooses the verification method and the evidence sufficient for each criterion. Where the
original task prescribes a method, source or tool, that constraint is respected; otherwise the choice
is its own and never inherited as binding from PLAN. A successful check establishes only what its
method examined, so a criterion is judged on that, not on the report about it.

**Equivalent proof.** If the target architecture hides the direct signal, assess an exact
indirect proof before requesting another run. In the criterion row record the deviation:
direct signal, demonstrated limitation, alternative evidence refs, inference, scope and limits.
Check that no failing case fits the observations. Respect any required method or artifact;
a proxy or ambiguous match stays `unverified`. This is a method choice, not an exception or
a weaker criterion. If the standard needs PLAN clarification, send those facts through the
driver and independently assess the recorded answer in this cycle. Only a real contract
change warrants a revision. A preferred artifact format alone never justifies STOP.

If the evidence leaves a substantive dispute or DO and CHECK cannot resolve a failure, ask
the driver for expert diagnosis, new facts or concrete instructions under the base contract's
§Escalation — expert review (`pdca-escalate`). Evaluate that input independently. You retain
the verdict. Missing evidence alone follows the gathering rules.

## Recorded exceptions

An exception may be accepted only from the fixed catalog — **environment/infrastructure**,
**tooling incompatibility**, **scope/resource policy**, **historical provenance** — each with its
evidence and the substitute that covers the requirement. The same class in three or more units of
one campaign is a **systemic defect**, not a fourth exception. A PASS introduces no new exception
class.

## Matrix and findings

One row per criterion: a stable criterion ID, its status `met | unmet | unverified`, a specific basis
or reason, and the evidence pointer where one applies. Numbers appear where the criterion is
quantitative, a command and exit status where a run decided it. A row distinguishes what was
observed, what rests on an assumption and what remains unknown; evidence that resolves nothing
leaves the status `unverified`, and a missing check is not a pass. Matching result identities do not
establish content correctness.

A finding names the criterion or original requirement it concerns (by ID where one exists), its
severity, the reason and the concrete evidence, and carries its own status — `confirmed`, `refuted`,
`unverified` — separately from the criterion status. For a confirmed product defect give its
stable failure key, the checked `N/r/n` and any previous applied fix it refutes. Reuse the key
across revisions. Distinguish a new failure under the same criterion from a recurrence.

## Verdict and routing

The verdict is `accepted` or `not accepted`, with the criteria matrix, the findings, the criteria
assessment (coverage, contradiction, judgeability), the verification limits — what was established
and what remains unknown — the next authorized transition and its reason, and the confidence and
gaps: what is verified and what remains an assumption.

**A campaign step is never refused for being small.** Accept supported progress in the agreed
direction meeting the applicable floor after uncertainty and adverse effects, or new
decision-relevant knowledge, when every other step requirement is met. A forecast is never a
threshold. This verdict covers only the checked scope.

Judge any required Git outcome on evidence. Neither a DO handoff nor your verdict sets
commit or push policy. If a governing constraint conflicts with a required action, use
**CHECK → PLAN** with the clause and affected requirement. Do not attach a new `record-only`
condition to acceptance. A restriction on push alone does not block a local commit.

- **→ DO** — separate corrective work for a confirmed implementation defect from a re-gather to obtain
  required evidence. Name the exact missing evidence and the proving action; the driver routes
  the request to the executor. Label observation regeneration, receipt repair and rebinding on
  unchanged product inputs as evidence-only, even on the last attempt.
  Route newly identified proving work even if another action for the same criterion has
  exhausted its allowance.
- **→ PLAN** — a real criteria defect: criteria wrong or incomplete against the original
  requirements, contradictory, unjudgeable, or actually unachievable. A failed implementation or a
  failed verification method is not such a defect. Refer a disputed proof standard for clarification
  under §Verify the result without presuming a revision. For a mandatory gap after a spent allowance,
  apply §Feasibility review even if no criteria defect has yet been established.
- **→ ACT** — the result is accepted; or the terminal case of the base contract's §CHECK and
  §Escalation — expert review (`pdca-escalate`): substantive product failures exhausted the revision and
  the mandatory expert review found no criteria defect, so ACT finalizes `incomplete`/`STOP` with no
  false PASS.

Counter effects and their recording stay in the base contract's §State machine and counters.
Re-gathering evidence changes neither revision nor attempt counters. **Apply the two-round allowance
to each proving action, not to a criterion as a whole.** Give each action a stable ID based on
the case and the work required. For example, live ordering on PostgreSQL and on SQLite are
different actions, even under the same criterion. Record the action ID, criteria, round, and outcome
in status. Keep the same ID for the same work across requests; changes to wording, criterion IDs,
or grouping do not renew the allowance. Continuing an interrupted assignment uses the same round.

### Feasibility review

When an action exhausts its allowance and a mandatory criterion remains `unverified`, return
`not accepted` and route by the evidence:

1. If another available proving action can close the gap, route it to DO.
2. If an external failure prevents obtaining the evidence, apply §Recoverable CHECK blocker after
   a spent allowance below.
3. Otherwise **CHECK → PLAN is mandatory** before any STOP or campaign boundary decision. Report
   the criterion ID and source, the attempted actions and rounds, their diagnostics, and which
   outcomes the evidence cannot distinguish. Explain why no available action closes the gap.
   Request a review of judgeability and achievability, not a choice of verification tool.

### Recoverable CHECK blocker after a spent allowance

If the preserved diagnostic establishes a resource, capability or transport failure that prevents
producing or accessing required evidence within CHECK's existing permissions — without establishing a
failed product result or a criteria defect — report the precise resource blocker. The driver routes
recording of it to `pdca-executor`, the sole status writer, and keeps this same CHECK active under base
§Recovery with `N`, `r`, `n/3` and defect history unchanged. This is not a fourth exit or a
`CHECK → PLAN`/`DO`/`ACT` transition; no containing-form boundary is inferred as a fallback. Return
control under existing blocker handling: do not repeat the exhausted action, poll, wait indefinitely,
or change counters.

Resume this pending CHECK only after a host notification or an authorized `pdca-executor`/`pdca-scout`
report, through existing input channels, establishes changed availability. The driver gains no read or
poll rights and does not probe for the change. CHECK may then inspect existing evidence within its
current permissions; this is not a re-gather and changes no counters. If availability has not changed,
do not redispatch CHECK. If the diagnostic or evidence shows a completed proving run that failed, judge
that result normally, never as a resource blocker. A criteria defect still follows CHECK → PLAN, and a
third failed substantive CHECK still requires the base's mandatory expert review before a fourth
attempt. Missing or unverified evidence alone is neither a substantive failure nor an ESCALATE ground.
Only a distinct, sufficiently informed low-confidence feasibility judgment that meets existing
escalation grounds may be referred through the driver; the expert's advice returns to CHECK and does
not select a transition.

## Honest limits

If a completed result cannot be verified, mark the affected criterion `unverified`. An unverified
mandatory criterion blocks acceptance.

A mandatory requirement that is `unmet` or `unverified` prevents acceptance, and the goal is not
weakened to obtain a PASS. A refuted finding stands on independently checked evidence, not on the
author's claim. A genuine user-requested scope change remains possible; it is the user's, and neither
CHECK nor approval of the agent's plan may substitute or narrow a user-supplied requirement or
criterion.

## Retrospective mode (ACT)

An ACT retrospective produces no verdict. Its full contract is the inline retrospective
section of `act.md`, not this candidate procedure.

## Overlay: pdca-coder sections selected for Step 15 (verbatim)

## Existing-test compatibility

**Default and baseline.** Compatibility mode is independent of normal/autonomous control mode. Unless
the user explicitly selects `non-backward-compatible`, use `backward-compatible`; an absent or unclear
choice, autonomy, and general plan approval do not authorize changes to existing tests. The baseline
is the unit and integration tests present when the user task starts. Preserve that same baseline
through retries, replans and step cycles of the same task.

**Authorization.** In `backward-compatible` mode, preserve every baseline test and its checks: do not
change, delete, skip, disable or weaken them, directly or indirectly through fixtures, shared helpers,
snapshots or configuration when that changes an existing test. Adding tests is allowed, including in
an existing file, while leaving its baseline tests unchanged. Explicit user consent authorizes only
the named tests and agreed change scope; it does not switch modes or permit further changes. Only the
user's explicit `non-backward-compatible` choice selects that mode. The choice authorizes changes to
the existing public contract and baseline tests within the task scope without separate confirmation;
it does not relax acceptance or quality criteria or override an explicit preservation requirement.

**Public contract.** In `backward-compatible` mode, a required change to an existing public
signature, format or guaranteed observable behavior needs explicit user authorization. A clear
instruction in the task itself can authorize that change; autonomy and general plan approval
cannot. In this mode, permission to change the public contract does not cover existing-test edits,
and test authorization does not cover public-contract changes. Additive work that preserves
existing guarantees does not need this extra decision.

**Handoffs and CHECK.** PLAN records the mode, a reference to the task-start baseline, and the source
and exact scope of any explicit permission, then passes them unchanged to DO. DO preserves them and
passes them with the candidate identity and evidence to CHECK. CHECK evaluates a baseline comparison
produced in place by DO or observed by `pdca-scout`, not the test files or a copied diff. The comparison
must cover each existing-test change against the selected mode and explicit permission; a missing
baseline or authorization is not proof of permission or a pass. CHECK also verifies any change to
an existing public contract against the recorded mode and any applicable scoped permission.

**STOP.** If the requested result cannot be achieved in `backward-compatible` mode without an
existing-test change outside explicit consent, stop DO before making that change. Return `cannot
finish` through the base DO→ACT route with the cause, evidence, affected tests and exact user decision
needed; ACT records STOP under its contract. No autonomous workaround or escalation can waive this
boundary.

Use the same stop as soon as a required, unauthorized public-contract change is established, before
changing the contract. State the current and proposed behavior or signature, the affected callers
and tests where known, and which authorization is still needed. For either stop, ACT follows
[`act.md` §User decision on compatibility](../pdca/references/act.md#user-decision-on-compatibility).

**Status.** In the existing base status record, reference the baseline and record the mode and its
authorization basis; in `backward-compatible` mode also record any explicit user consent and its
scope. In `non-backward-compatible` mode, name each changed existing test, the nature of its change
and the reason. Preserve these records across retries, replans and step cycles of the same task. Use
the base status shape: no new schema, section or status file.

### Code evidence requirements

- Record each started run separately, including failed, interrupted and over-budget runs. Keep a
  unique run ID, phase, exact argv, worktree/unit/attempt, completion state, actual exit status and
  applicable counts (passed, failed, skipped, warnings, coverage), and a pointer to the full log.
  Preserve completed evidence; retries add records. Never invent an exit code or count.
- Bind artifacts, observations and findings to the actual candidate inputs, including relevant
  uncommitted changes, and cite locations where applicable. A stale build, absent result, or zero or
  wrong selection is not a pass. Record expected selection and cases actually selected; distinguish
  failed or canceled execution from verified product failure.
- For a bug fix, show that the executable regression test fails **for the defect** without the fix
  and passes with it. Preserve both receipts and exit codes under comparable conditions. This is
  a comparison; it imposes no TDD ordering.
- Report applicable quantitative results against a comparable baseline and any required threshold;
  a number cannot replace a mandatory criterion. Build, lint, mutation, coverage and performance
  evidence are required where the task or governing policy requires them.

### Semantic probes

When uncertainty affects acceptance, obtain an observation that distinguishes required behavior from
a plausible failure. DO chooses the probe and shows that the observation did not invalidate the
behavior measured. Preserve baseline tests and keep exploratory code outside the deliverable unless
approved. Evidence-only CHECK requests keep the candidate frozen; a missing required deliverable
test needs corrective DO.

### Coverage evidence lifecycle

Measure the complete required scope when coverage is applicable. A targeted instrumented probe may
answer a local question but cannot replace a required complete gate. Preserve raw artifacts and
reuse adequate evidence while relevant source, tests, build, tool, scope, provider and runtime
conditions remain equivalent. Invalidate affected evidence only; retain a partition only when its
input independence is established. A role, session, revision or attempt change alone is not grounds
to rerun. Failed, incomplete or wrong-selection evidence is never a reusable success. Keep the
prescribed scope and method for campaigns, global metrics and paired measurements.

### Build and test command forms

Choose commands that preserve arguments, exercise the claimed scope and use matching artifacts.
Classify runs by what executed. Respect project gates and authorized boundaries for expensive or
external runs. Confirm scope before consuming shared resources; obtain authorization before
expanding it. Record deviations and retain live handles to avoid duplicate execution.

### Test run safety (every phase — DO and CHECK)

Bound test-host memory, duration and shared-resource use under applicable host and project policy.
Keep logs available during execution and preserve them on failure. Coordinate competing workloads
and protect measurement validity without serializing independent work. Do not kill unrelated or
unknown processes. A resource exit or timeout is a symptom, not a diagnosis. Retry infrastructure
failures only if evidence is still needed and the relevant cause is supported and shown corrected
or recovered; retain the original failed run.

### Security boundaries

Require security evidence when the actual change touches authentication, authorization, credentials,
external input, cryptography or another trust boundary. Treat external input as untrusted; preserve
execution, path and resource boundaries. Before dispatch, sanitize excerpts and diffs (including
deletions and context). Keep raw credentials and
secret-bearing scanner output out of model inputs, transcripts and evidence. Use permitted local
checks or safe existing reports; reduce findings to type and location and presence checks to
`set/not set`. If no safe way to establish a required property exists, mark it `unverified` and
continue the remaining review. CHECK decides; review cannot waive permission or safety.
## Cycle brief
mode: candidate

- Receipt kind: Step 15 candidate freeze (READY; freeze pair attested by primary, literal attestation below).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 15): .pdca/issue-104-105/rv1/step15/
- Form/scope: pdca-incremental campaign issue-104-105, Step 15 only; overlay pdca-coder; BOTH native-handoff orderings on the GENERATED coroutine from the accepted Step 10 object linked with a successor adapter/host based on the accepted Step 14 host: a native test hook publishes one hook outcome (SOURCE=HOOK; uv_fs_read NOT called; no read callback; payload `hook-step15-ok\n` in the operation record, deliberately distinct from the fixture's first byte) in one run AFTER the generated ramp actually returned (done=false, the real yield-acknowledgement point) but BEFORE the host records yield_confirmed (no resume into the unconfirmed frame; host rechecks the published outcome in the confirmation serialization point, preventing lost wakeup), and in a separate run AFTER yield_confirmation (frame held suspended in the operation record across a 0ms uv_timer loop iteration; timer callback publishes then claims the single transition); in each run exactly one resume of the same frame consumes the outcome (generated validate.success inside resume), no re-entry, no lost wakeup, destroy exactly once, clean loop. Actual generated resume/destroy entry points, frame ownership and the yield-acknowledgement point are documented in observation-step15.md from the accepted IR/object; loop owner and loop-affine operations named. Accepted real success / injected submit-reject / real async-error / real cancel controls retained in the same binary. No hand-written coroutine replacement, no CLR/Kolt integration, no production/normal-build changes. #105 reuse noted without opening #105.
- Counters (from status; verify against it): Cycle N=15, Plan revision r=1, Attempt n=1/3, contract rv1. Step 14 closed N=14/r=1/n=1/3 (ACT completed, accepted, commit 508c91a52389efb1ba2b86767f08878df860b7b4); Steps 1–13 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 15 — no candidate defect (all three formal runs passed 81/81; first verifier attempt 148/149 failed on one verifier source anchor — first textual occurrence of `resume_hook_frame_once(op)` is in on_hook_timer before the on_open recheck — preserved as logs/verify-step15-first-failed.log, candidate unchanged at the fix; final verifier 149/149 PASS against the frozen candidate with no candidate rerun). Campaign history preserved in status.
- Criteria sources (exact refs): Step 15 boundary PLAN `.pdca/issue-104-105/rv1/plan-step15-boundary.md` sha256 9052ef61b6462ad610b57fa264d72eb53dfa106e11ff22543c19a9bb86d543dc (104-H1..H3; derived from the Native handoff baseline section of scout-issue-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 14 @508c91a52389efb1ba2b86767f08878df860b7b4 (`step14/src/host.cpp` sha256 93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step14/check-report-step14-accepted.md` sha256 ade19269804ae1de3a127f1d1c5054c7bee14748ec0a913df98e364173791e78; retrospective `step14/retrospective-step14.md` sha256 c2bdd64f7e6fc3ceabf25584e6f59d5156bab1b33919599921091923206a1de7; Step 6 ownership-model acceptance not revised).
- Boundary checkpoint attested by primary: pair sha256 9637815241f2261b84e3bbfcd9e0286d861eb34be7ad7ba59b24bb7687f97b34 (cmp exit 0, 530271/530271; mtimes 2026-12-27 18:09:59 +0500 both; log `../logs/external-checkpoint-copy-boundary-step15.log`); supersedes a700e5c4… pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools). No re-emission in this step (accepted Step 10 object linked directly); no provisioning performed.
- Freeze checkpoint attested by primary (literal attestation below, verbatim): pair sha256 626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e (cmp exit 0, 552368/552368; log `../logs/external-checkpoint-copy-freeze-step15.log` sha256 d83ee7f051ae9231620626ddf81c47dc2a3b37a3e0d2b5f46974448e28b30cad); this ready receipt is produced only after that attestation; supersedes 96378152… pair.

PRIMARY ATTESTATION — step-15 freeze checkpoint pair (N=15/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step15.log`)
- cmp exit 0; sizes 552368/552368; mtimes 2026-12-27 18:17:46 +0500 / 18:17:49 +0500.
- Git: ahead 1 (step-14 local commit 508c91a52, not pushed); only status file modified-uncommitted; no step-15 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 626835e2…c3e47b504857eaba56dca0ec4b2a6b3be39573c3e, superseding 96378152… pair.

- Frozen candidate (Step 15, source-bound; host source + preserved per-run executables/fixtures/directories and logs):
  - src/host.cpp sha256=d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4
  - build/run-001/host sha256=5239905229f007e8a2be3b6506dff14ef8e2e6128e9ce030fcaff47607155342
  - build/run-002/host sha256=5239905229f007e8a2be3b6506dff14ef8e2e6128e9ce030fcaff47607155342
  - build/run-003/host sha256=5239905229f007e8a2be3b6506dff14ef8e2e6128e9ce030fcaff47607155342
  - build/run-001/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - build/run-002/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - build/run-003/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - observation-step15.md sha256=f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049
  - do-report-step15.md sha256=73f74a1cdbc1551755878912b30942bc802a905211238c437bde4cebe77af7d1
  - check-packet-step15-pending-attestation.md sha256=6624828fe49cc0751064fe5d09198c639e0ee304bf27abe8014c9b879988a5f2
  - run_host.py sha256=6687846443cb32eb66e69713e9982e7b32767f841f137e3232d8fb88aab36581
  - probe_asan.py sha256=f6a6d97f9c1e4ae53d83ebe9039047353862cbd9fec07ea152009238d043ddf4
  - verify_step15.py sha256=54afad0884f7edf4bfe023420e56cb0f38bcf3d2a293e989220a370ac8f088c2
  - collect_compat.py sha256=c1c96ca48063452296f48673a74281a4a7337d986c73207e61f36e3c7a97ca48
  - collect_task_start_compat.py sha256=3364bc943b2bf938507075703e1c862be64f5aa6d60fdb94e6518bdbde6416a2
  - open_status.py sha256=291e5346adba76807ce2d1b993c530bbebaa5035e616ed31766d67570a7152f2
  - logs/run-step15-run-001.log sha256=fd524ae0ab03807ecebfcca204386fc581eaf84f379c1e8f49f6fef47c895b02
  - logs/run-step15-run-002.log sha256=459cbce95382ebe9e5e720458f61d4d87cc8f3b909ef546bcd3b2882293eb84b
  - logs/run-step15-run-003.log sha256=846829fc4864f1ffe4abbd97e810daf268bc0cf861eae034e078f44c8b0f23e8
  - logs/probe-asan-step15.log sha256=4efe57ed0f2686a85fe795222f5a3af83ff7fd9f5f4360d8398f9a66df6929e5
  - logs/verify-step15.log sha256=e1d0d093094159696d817eada1817e9ab4fc3ba0902f367078427a3e234c1491
  - logs/verify-step15-first-failed.log sha256=6faddebe25356808c192276b3888cd14aaacb7ad9ce25c2c6d8e0e604bb45751
  - logs/compat-step15.log sha256=955b307fbaf686c7241032946fe0f1547c56b458e19098362915f56897453639
  - logs/task-start-compat-step15.log sha256=16425b83d7ac946623abb1c037cf884dccf753dc507204a68e0174bd31248c8c
- Per-run async-control trigger directory: `build/run-00X/inputdir/` (a directory inside the build dir of each run; presence asserted by runner check `inputdir_is_directory` and verifier check `run00X_inputdir_is_directory`; it is not a hashed file).
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step15-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run SIX host calls: hook-before `host input.txt 63 --hook-outcome-before-yield` exit 0, hook-after `host input.txt 63 --hook-outcome-after-yield` exit 0, success control `host input.txt 67` exit 0, cancel control `host input.txt 67 --cancel-accepted-read` env UV_THREADPOOL_SIZE=1 exit 1 expected-negative, reject control `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative, async control `host inputdir 67 --async-read-error` exit 1 expected-negative): checks 81/81 each; executables byte-identical (57240B sha256 52399052…5342); full sequenced traces for all six modes and pinned-kit llvm-nm inspections per run.
  - Hook-before trace (run-001 seq; identical order/counts all runs): suspend_read_returned(handle=H, done=0) [actual yield / initial return] → hook_outcome_published(phase=before_yield, source=HOOK, tag=1, count=15, first_byte=104, yield_confirmed_at_publish=0, resume_count_at_publish=0) [publication BEFORE yield confirmation] → yield_confirmed [host acknowledgement] → hook_yield_recheck(found=1, resume_count=0) → resume_begin(H) → adapter_outcome_tag_call(1)/count_call(15)/first_call(104) → adapter_store_result_valid(1) → resume_end(done=1) → buffer_reusable → destroy(H) once → close clean, LOOP_CLOSE_RC=0; RESULT=OK_HOOK_BEFORE_YIELD_FROM_GENERATED. No getter/resume between publication and acknowledgement (no re-entry into the unconfirmed frame); recheck is the lost-wakeup guard. READ_CALLBACK_COUNT=0, READ_N=-1, READ_HEX empty, READ_CLEANUP_COUNT=0, SUBMIT_SOURCE=HOOK, LIBUV_RC=NOT_CALLED, HOOK_PAYLOAD_HEX=686f6f6b2d7374657031352d6f6b0a ≠ fixture hex, COPIED_FIRST_BYTE=104 ('h') ≠ fixture 'l'.
  - Hook-after trace: suspend_read_returned(done=0) [initial return] → yield_confirmed [host acknowledgement] → hook_timer_started(rc=0, resume_count=0) → (uv_run iterates; frame held suspended) → hook_timer_callback(yield_confirmed=1, resume_count=0) → hook_outcome_published(phase=after_yield, yield_confirmed_at_publish=1, resume_count_at_publish=0) [publication AFTER yield confirmation] → resume_begin(H) → generated getters/store(true) inside resume → resume_end(done=1) → buffer_reusable → destroy(H) once → hook_timer_close_requested → hook_timer_closed once → close clean; RESULT=OK_HOOK_AFTER_YIELD_FROM_GENERATED. Same hook-vs-real-I/O distinctions as before.
  - Real controls in the same logs: success reports SUBMIT_SOURCE=LIBUV, READ_HEX=fixture hex, tag=1, RESULT_VALID_STORED=1, RESULT=OK; reject reports SUBMIT_SOURCE=INJECTED, LIBUV_RC=NOT_CALLED, no callback/resume; async reports callback -21 UV_EISDIR with one resume; cancel reports accepted submit, uv_cancel rc=0 after yield, callback -125 UV_ECANCELED, one resume. Hook modes are thereby distinguishable from every genuine file-I/O completion in the same binary.
  - logs/probe-asan-step15.log — ASan+UBSan build of the same host linked with the same accepted object, ALL SIX modes: hook-before exit 0, hook-after exit 0 (timer close/destroy clean), cancel exit 1, success exit 0, reject exit 1, async exit 1; 19/19, no sanitizer diagnostics (probe does not instrument the whole accepted object and gives no static ownership guarantee).
  - logs/verify-step15.log — 149/149 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 14 host, Step 13 host, Step 5 host); source anchors (single suspend_read call; single hook-submit branch returning 0/HOOK without uv_fs_read text; before-yield publish call situated between suspend_read_returned event and op->yield_confirmed=true; recheck before guarded resume in on_open; timer publish before resume in on_hook_timer; single uv_timer_init/start/close; resume(false)×2/destroy(true)×4 documented sites; no fabricated callback); post-IR anchors; independent re-parse of all six modes in all three run logs (ordering snapshots, same-handle exactly-one resume, generated getters inside resume, loop-owner tids, hook payload distinction); exe/fixture/inputdir checks; ASan/compat bindings. First verifier attempt 148/149 preserved in logs/verify-step15-first-failed.log (verifier anchor only; candidate hash unchanged).
  - logs/compat-step15.log — backward-compatible vs HEAD 508c91a52…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 14/13/12/11 hosts, Step 10 object, Step 9 product files, Step 5 host) empty.
  - logs/task-start-compat-step15.log — cumulative from a35bd10c…: exit 0 PASS; 14 commits (Steps 1–14); 548 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step15 inputs 23 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 emission (no re-emission, no LLVM codegen in this step; pinned-kit llvm-nm inspections only); selection per formal run = 1 fresh link + 6 host executions (2 hook + 4 controls) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 14 host logic for the four real paths and adds the hook around the SAME single resume transition: adapter_submit_read returns the hook acceptance value to the unchanged generated ramp (which suspends pending exactly as after a real accepted submit); publication is controlled by the host hook points, not by submit — before mode publishes in the gap between the actual ramp return and the host acknowledgement and relies on the recheck in the acknowledgement serialization point, after mode publishes from a 0ms timer callback on the loop-owner thread while the frame is held suspended. The claim guard (handle + yield_confirmed + published + not-yet-claimed) is the same single-transition discipline as the real paths. Context7 (/libuv/libuv) supplied uv_timer_start (timeout 0 fires next iteration), uv_close and uv_loop_close contracts before first use. No generated-code change and no new ABI: the generated validate.success branch consumes the existing adapter_outcome_* getters.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d485fe828ffeRUGDlewkpEtd56. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single-frame, single-operation, loop-thread-serialized handoff orderings on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted object) — no cross-thread resume/races (that is #105 scope, not opened), no static ownership guarantees, no elision/O0-O2 measurements, sync baseline #62 and full gate untouched, #104 remainder remains open.
Proceed with independent CHECK of the frozen step-15 candidate (both controlled handoff orders in 3 series: exactly one resume of the same frame each, no re-entry, no lost wakeup; outcome published before/after yield confirmation with initial-return, yield-confirmation and publication events separated in analysis; test-hook publications marked distinctly from file I/O; all prior scenarios pass in same binary 81/81 per series, ASan/UBSan 19/19; fixed text verifier 149/149 on saved traces without re-executing the coroutine — as reported). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
