# CHECK receipt — Step 4 RECHECK READY (evidence checkpoint pair attested by primary)
Status of this receipt: unchanged frozen candidate; evidence-only round 1 closed the sole CHECK r1 gap; evidence checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to recheck. Candidate, status, product and counters are preserved unchanged by this packaging (no status/product mutation, no tests run here, no new attempt).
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

## Overlay: pdca-coder sections selected for Step 4 (verbatim)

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

- Receipt kind: Step 4 RECHECK ready (evidence-only round 1 `step4-task-start-compat`; candidate unchanged).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 7a0996614ac58780f7063e1d082c21928b865c2f9f7715ceeb9fb8c1b0208e7c, attested evidence pair; abbreviated mnemonic inside the literal attestation is not the digest)
- Evidence root (Step 4): .pdca/issue-104-105/rv1/step4/
- Form/scope: pdca-incremental campaign issue-104-105, Step 4 only; overlay pdca-coder; ONE real async uv_fs_read error delivered via the read callback after an accepted submission in the isolated successor host (directory trigger; no injection in async mode), no false success, exactly-once cleanup, preserved success + immediate-reject paths; no LLVM/production/normal-build changes, no hand-written coroutine substitute. #105 not opened.
- Counters (from status; verify against it): Cycle N=4, Plan revision r=1, Attempt n=1/3 (unchanged by evidence round), contract rv1. Step 3 closed N=3/r=1/n=1/3 (ACT completed, accepted, commit 83dc1f64040ede00752b1e07b152854bc115a68f); Steps 1–2 closed history preserved.
- Defect history: Step 4 — none. Campaign Steps 1–3 history preserved in status.
- Criteria sources (exact refs): Step 4 boundary PLAN `.pdca/issue-104-105/rv1/plan-step4-boundary.md` sha256 5ff3ddad84cc27b18abaa2dea8edfa3b056966c3ae22116dda7511173b823bf9 (104-HOST-ASYNC-1..3; derived from 104-ST3/104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Prior CHECK (first CHECK, unchanged candidate): `check-report-step4-r1.md` sha256 c39fb0b674d602eb9173bb541ac83a77d2fd112b4cfcd99d5f2dbe226931c4cb (ses_d4914575dffeGq0qlXS5STCp76) — verdict `not accepted` at N=4/r=1/n=1/3: 104-HOST-ASYNC-1/2/3 met; pdca-coder §Existing-test compatibility unverified (compat-step4.log covered only the Step 4 delta vs Step 3 HEAD; task-start comparison missing — confirmed evidence gap, no compatibility violation established); Git/checkpoint and §Security boundaries met; early runner failure run-001-async confirmed non-blocking; no host defects confirmed. Route was CHECK → DO evidence-only, action `step4-task-start-compat` round 1. First-check receipt: `check-receipt-step4-ready.md` sha256 1354ab072e0914815a8b0cf957ff537001e103b78afe2c7f8c9ede2215279293.
- Round-1 closure (evidence-only; candidate/product/counters unchanged, no reruns, no new attempt): `logs/task-start-compat-step4.log` sha256 a197efd466329012675a09aff2867be8904294eea70cf2b4a9dfc7a086fd6e16 (collector `collect_task_start_compat.py` sha256 5ef8c2f93002deac33f3fd172041461b32fb805a9c8719b7557a8d865554bef5, exit 0, PASS): in-place comparison task-start a35bd10c25993937e578e981adc92c2c908fc7a4 → frozen candidate — 3 cumulative commits (f9232616a…, 69391ec38…, 83dc1f640…); committed delta task-start..HEAD = 106 tracked paths and worktree-vs-task-start = 106 paths, all confined to .pdca/status + .pdca/issue-104-105/ (zero allowed-surface violations, zero sensitive test/src/build-config touches); uncommitted tracked = status file only; untracked non-ignored = 0; ignored step4 candidate inputs = 25 paths under the isolated .pdca surface (check-ignore exit 0); HEAD verified 83dc1f640… and host sha256 unchanged 3ee8f820…75d8 (full hashes in the log). Existing tests were not rerun (evidence-only round; recorded in the log). Evidence checkpoint refresh log: `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-step4.log` sha256 7a802ff6aa292502a1029b8a2a5b2b3c247add23f5dcbb87ccdbb72f63573c18 (cp/cmp exits 0, both hashes 7a099661…0208e7c full form, UTC/sizes inside).
- Accepted basis: Step 3 host @83dc1f64040ede00752b1e07b152854bc115a68f (`step3/src/host.cpp` sha256 dbb8b3d97c3f0a32d3e8ac0413585440005e9e81fdfe842b59b3f4819e73baac; `step3/check-report-step3-accepted.md`); Step 2/3 files untouched by Step 4.
- Frozen candidate (Step 4, source-bound and UNCHANGED since first CHECK; compiled binaries are reproducible runner output and were removed after runs):
  - src/host.cpp sha256=3ee8f820ee303e6bac01426a66cc769b6ec3338b83fcb82ce6c86fe31a6a75d8
  - run_host.py sha256=1501ef0aa727ab117467b3df3e68f67d22017648b52bd334e0c291dd5d328e17
  - probe_asan.py sha256=2040f12dc68ef3f25a766ecc7920003dc0971c48d87793a2b57ab8fcab25cccf
  - collect_compat.py sha256=93e0cadbb22cf3237ead8522fb43e31577f86f4d7eee0dd1de69715a3ff3c145
  - copy_checkpoint.py sha256=ad4e93f557392638b1fa30dd83f6ace2152eebbd070eafe9f2e7cab2a238ff2e
  - build_packet.py sha256=41168ded8f846625a9f9ea60c0134b15fe9c1666b0e582417a06d3f6e12ce2f1
  - build_ready_receipt.py sha256=fbdf831506c73c037a043153b06e24fdb94f3e135160d8400209d80ac0ee4dbe
  - README.md sha256=27215dab2bcb5df4a9c057549fee0c8ae3ea077d7de16a99f01c9165ba7e9592
  - do-report-step4.md sha256=de0d86fd0f7b36abc55c2dbb8edf4a8d335b19060fcd128ea646656f1504f448
  - check-packet-step4-pending-attestation.md sha256=3113cf7cb666c5e30c7ce70c8ecb4cdd82394a1f8c3ebbabde2e67e5a583d614
  - check-receipt-step4-ready.md sha256=1354ab072e0914815a8b0cf957ff537001e103b78afe2c7f8c9ede2215279293
  - check-report-step4-r1.md sha256=c39fb0b674d602eb9173bb541ac83a77d2fd112b4cfcd99d5f2dbe226931c4cb
  - collect_task_start_compat.py sha256=5ef8c2f93002deac33f3fd172041461b32fb805a9c8719b7557a8d865554bef5
  - copy_checkpoint_evidence.py sha256=ac28a50a258e6af31076d597ab63237bdfb81584c75cca3ff6fa37535d3f62ca
  - logs/run-step4-run-001-success.log sha256=85a4050d25dddd61230eca1ae0ebd6491e76185e6bcce5bcafbd582d43678a1b
  - logs/run-step4-run-001-reject.log sha256=40decdfcc7a2517e46e37e9ee0a7e04f45b7ccf488a570641f335eca0b16727a
  - logs/run-step4-run-001-async.log sha256=abeacf637186f1fb06ecbb1d16d5a25910aaa3db74d1c6e4322fd311e4a8abc8
  - logs/run-step4-run-002-success.log sha256=13c843d061d9aad8e34bdd23629f38e9281e11fbaae3c5de204fc30c4810aadb
  - logs/run-step4-run-002-reject.log sha256=cccb42b2dfe6329b2f681895154a0b9556baa69eb1b767026e6cadfaf156a30e
  - logs/run-step4-run-002-async.log sha256=0ea41f37d9834184cd83c9f4b081ad86ab6719401c063638453969a6fa2508c1
  - logs/run-step4-run-003-success.log sha256=92874bb3ea7da92a6508d69a4c3b30ba50a5f6a8b39d37df24b555c473d0ac43
  - logs/run-step4-run-003-reject.log sha256=b4a26c52793d035a51de8764e5334044bdb2cc2850a3d22879056f2cb2e1ae64
  - logs/run-step4-run-003-async.log sha256=14f57c90e7404ad8db68d7200066afe61c9eed07e4adf0bab69a31996dc2ad34
  - logs/probe-asan-step4.log sha256=90efda2b7c594ff3aad2dfe8aa9f531e275f79be8e5c36c60cabaf353205c21f
  - logs/compat-step4.log sha256=a666831d0aa2b49b3771cf15956272dbf3635222d6c0d80db2c9a4289cc00916
  - logs/task-start-compat-step4.log sha256=a197efd466329012675a09aff2867be8904294eea70cf2b4a9dfc7a086fd6e16
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/task-start-compat-step4.log — round-1 closure evidence (see above): method, per-command exits, coverage counts and PASS result bound to host sha256 3ee8f820…75d8 and HEAD 83dc1f640….
  - logs/run-step4-run-002-async.log — build exit 0; host exit 1 (expected-negative FAIL_ASYNC_READ_ERROR); checks 26/26; submit ACCEPTED by real libuv (LIBUV_RC=0, NOT_INJECTED, no FAULT_INJECTION); same req_ptr submit(4) → callback(5, -21 UV_EISDIR, loop-owner tid) → cleanup(6) → close_callback(7); no false success (READ_LEN=-1, READ_HEX empty, no READ_CALLBACK_VALIDATED); cleanups 1/1/1; LOOP_CLOSE_RC=0. SOURCE_OBS anchors bind ownership/bounds to host.cpp lines at the logged sha256.
  - logs/run-step4-run-003-async.log — independent repetition, 26/26. logs/run-step4-run-001-async.log — preserved FAILED runner 25/26 (regex bug; host trace correct; non-blocking per CHECK r1).
  - logs/run-step4-run-002-success.log / run-step4-run-003-success.log — preserved success path 23/23 each. logs/run-step4-run-002-reject.log / run-step4-run-003-reject.log — preserved immediate-reject path 24/24 each (INJECTED_RC=-22, LIBUV_RC=NOT_CALLED, no callback).
  - logs/probe-asan-step4.log — ASan/UBSan 25/25 on the same source sha256 incl. argv boundaries (exit 2). logs/compat-step4.log — Step 4 delta vs Step 3 HEAD PASS (superseded as the sole compat evidence by the task-start comparison above).
  - Versions/target in run logs: g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 3 host runs + 3 fresh builds.
- DO method notes (unchanged candidate): Context7 consulted before new libuv use (/libuv/libuv; req->result<0 delivered in callback; uv_fs_req_cleanup mandatory). Directory trigger: open O_RDONLY succeeds, real uv_fs_read submitted rc=0, worker pread EISDIR arrives as callback result; host fabricates nothing in async mode. Round 1 changed no product/test/input: only the comparison collector+log, the pinned CHECK report, and status bookkeeping were added.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d491a214bffe5583CfDNL4dYDF. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (directory pread EISDIR, Linux x86_64, libuv 1.43.0); observed lifetime behaviour, not a static ownership guarantee; cancellation/races, LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-4 evidence checkpoint pair (N=4/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 7a0996614ac58780f7063e1d082c21928b865c2f9f7715ceeb9fb8c1b0208e7c; cmp exit 0; sizes 100763/100763. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-step4.log`.
- Independent spot-check of the compatibility claim: `git diff --name-only a35bd10c2 HEAD | wc -l` = 106, and filtering out `^.pdca/` yields ZERO paths — all 106 committed changed paths vs release base a35bd10c2 are under `.pdca/`; working tree shows only the modified status file (step-4 candidate uncommitted). No production build/test files touched in committed delta.

Attested: checkpoint pair byte-identical (binds 7a099661…2018e7c, superseding 3ad43c16…); compatibility spot-check consistent with executor evidence.

Proceed with recheck of step 4. No commit before acceptance; no publication.

<!-- end CHECK handoff -->
