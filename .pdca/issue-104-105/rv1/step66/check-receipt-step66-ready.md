# CHECK receipt — Step 66 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; there are no stale pins at step 66 — freeze/copy/verify-packet scripts were final before the packet). Counters N=66/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-66 freeze checkpoint pair (N=66/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4d4fe179dce84c07a2a32f02f77a082656edf069e84d549faac16835f2e23d31 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3251947/3251947; mtimes 2026-12-28 10:25:43 +0500 / 10:25:46 +0500.
- Git: HEAD 62a382e34 (step 65; server branch verified at same SHA via ls-remote earlier); only status file modified-uncommitted; no step-66 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4d4fe179…f2e23d31, superseding 7197000e… pair.

Proceed with independent CHECK of the frozen step-66 candidate (early cancel ordering: cancellation published after ramp return but before acknowledgement and remained deferred with no resume; after ack the same frame resumed exactly once with the terminal canceled outcome; executor checks 225/225 as reported). No commit before acceptance; no push/PR without fresh approval.

===== pdca references/check.md =====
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

## Overlay contract: pdca-coder selected sections (verbatim, exact headings)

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

## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)

## .NET toolchain and commands

Follow project, host and user requirements. Bind build and test evidence to the compiled product
and test inputs, dependencies and effective settings of the actual candidate, including uncommitted
changes. A commit ID alone is insufficient. Reuse matching outputs; concurrent builds need isolated
outputs and adequate capacity. Build the original candidate in its checkout and persist evidence,
not a project copy. A docs-only change needs no build unless required.

Report the configured runner, selectors, actual selected cases and exit status as interpreted by that
runner; zero or wrong selection is not a pass. Report actual analyzer IDs where relevant and use
results only for analyzers that ran under the effective project policy. Attribute probes to their
actual inputs, provider, configuration and candidate.

### Semantic tooling for C# symbols

When exact symbol identity, reference completeness or rename impact matters, use a permitted semantic
method that can establish the fact. Roslyn is one possible method, not an overlay dependency or
the sole resolver allowed by this skill. Higher-priority host/project requirements and permissions
govern. A permission denial is a policy constraint: do not bypass it or treat it as an automatic
install request. Text matches alone do not establish resolved bindings or complete references;
label them as candidates and state uncertainty. Bind tool evidence to its actual snapshot. If no
permitted method establishes a required symbol fact, report that criterion as unverified under the
base contract; this does not block unrelated criteria or all .NET work.

### Semantic tooling for C# symbols

When exact symbol identity, reference completeness or rename impact matters, use a permitted semantic
method that can establish the fact. Roslyn is one possible method, not an overlay dependency or
the sole resolver allowed by this skill. Higher-priority host/project requirements and permissions
govern. A permission denial is a policy constraint: do not bypass it or treat it as an automatic
install request. Text matches alone do not establish resolved bindings or complete references;
label them as candidates and state uncertainty. Bind tool evidence to its actual snapshot. If no
permitted method establishes a required symbol fact, report that criterion as unverified under the
base contract; this does not block unrelated criteria or all .NET work.

### Tests are judged on the applicable complete scope

Prove the required scope with actual selected and executed cases. Report skips and missing provider
prerequisites explicitly; compare any skip budget against the applicable complete scope, not a filtered
subset. Keep separately required coverage and integration gates distinct. Report only applicable
metrics and configured thresholds. A broken mutation harness yields no score; a controlled mutant
can demonstrate a specific assertion but cannot stand in for a required full score. Justify surviving
mutants against the criterion where mutation is required.

If discovery and results use different identifiers, retain the mapping for the actual build,
runner, target and selection. An exact transitive join (discovery ID → unique display name →
TRX result ID) can establish case identity. Show both links and full one-to-one coverage,
including parameterized cases. Counts alone, collisions or missing links leave those cases
unverified. A join cannot replace a specifically required native-ID receipt.

### Coverage comparison and report reuse

Bind baseline and candidate to their respective inputs; source equality is not comparability. Compare
the same measurement basis: metric, scope, exclusions, instrumentation, provider and relevant
environment. Report the denominators, including new branches in the candidate; attribute branch
deltas only with a defensible mapping. A filtered diagnostic report cannot satisfy a complete gate.
Combine reports only with comparable configurations and preserved branch data.

Retain raw reports immutably. Reuse valid baseline, raw and summary evidence while their relevant
inputs remain equivalent. A summary failure does not invalidate valid raw coverage; use it to
recover the still-needed report. Neither a new attempt nor a CHECK continuation invalidates evidence.

### Freeze order and line endings

Follow project normalization policy. Record candidate identity in place. Evidence must match the
final normalized inputs it measures. If relevant inputs drift, recover affected evidence under the
base identity rule; a stale measurement is not an implementation defect by itself.

### Integration lane

Honor the project's authorized integration scope, boundary, provider configuration and shared-resource
policy. Record any deviation where the run occurred. Unavailable prerequisites or provider skips
cannot prove behavior that requires a real provider.

### Test host safety (DO and CHECK)

Apply `pdca-coder` §Test run safety (every phase — DO and CHECK) in full. Choose resource limits under
the owning policy and preserve partial or failed evidence. Treat OOM and timeout as symptoms;
establish the cause before classifying failure or authorizing a retry.

## PLAN Step 66 boundary (complete, verbatim)

# PLAN — открыть шаг 66: доставить отмену, опубликованную до yield acknowledgement

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 65 закрыт (`N=65/r=1/n=1/3`), чистый HEAD `62a382e34a12277bc9cb7db3db72636b308337cc`. Принята миграция при отмене **после** подтверждённого yield. Шаги 56 и 62 показали раннюю публикацию success и fault соответственно, но не отмену в этом порядке. Ни один из этих результатов не доказывает миграцию в `before` или `inline`.

## Результат и приёмка шага 66

**Один воспроизводимый сценарий `before`:** реальный CLR Task переходит в `Canceled`, и его continuation публикует отмену **после возврата native ramp, но до yield acknowledgement**. Протокол сохраняет исход, а после acknowledgement та же сгенерированная Kolt-корутина возобновляется один раз и доставляет `canceled`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-EARLY-CANCEL-1` — из `105-P1..3`, `105-E2`, `105-D1..2` | Фактический Kolt `await` приостанавливается на реальном pending Task. После возврата ramp, пока acknowledgement ещё не дано, отмена переводит **тот же Task** в `Canceled`. Зарегистрированный CLR continuation публикует исход через native C ABI trampoline с opaque operation token **до acknowledgement**. | Исходник, generated IR и события запуска связывают Task, token и frame с возвратом ramp, терминальным состоянием Task, публикацией и acknowledgement. Это отличает `before` от `after`, inline-регистрации и отмены только continuation или native-ожидания. |
| `105-EARLY-CANCEL-2` — из `105-P3`, `105-E2`, `105-D2` | До acknowledgement отмена остаётся отложенным исходом и не даёт права на resume. После acknowledgement единый синхронизированный claim приводит к ровно одному resume той же frame. Нативный вызывающий получает один `canceled`, отличимый от `fault` и `success`, без managed unwinding через C ABI. | Трасса `Canceled → публикация → defer → acknowledgement → claim → resume → native canceled` показывает доставку реального исхода. Она отличает её от преждевременного resume, потерянного пробуждения или завершения только в хосте. |
| `105-EARLY-CANCEL-3` — из `105-P4`, `105-E2`, `105-D2` | Ранний исход сам по себе не освобождает Task handle, token или frame. Ресурсы действительны до последнего использования и освобождаются однократно, без повторного resume, concurrent destroy или использования retired token в проверенном сценарии. | События владения и освобождения связаны с той же операцией и наблюдаются до выхода процесса. Рецепт фиксирует фактические команды, версии, target и exit codes. |

DO выбирает способ управляемой отмены и публикации, CHECK — доказательство. Сохраняется прямой путь без libuv wakeup, синхронного ожидания, polling, выделенного ожидающего потока или Kolt scheduler.

**Шаг не засчитывает** inline cancellation, миграцию в `before`/`inline`, новую гонку completion/cancellation, concurrent ABA или cleanup под forced GC. Приёмка A→B остаётся за отдельно проверенными сценариями `after`; исходная задача не требует переключения потока при каждом await. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=65 → N=66` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 66 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready66.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb.

## Cycle brief

mode: candidate

- Packet kind: Step 66 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 62a382e34a12277bc9cb7db3db72636b308337cc.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 66): .pdca/issue-104-105/rv1/step66/.
- Counters (from status): N=66, r=1, n=1/3; contract rv1. Step 65 closed N=65/r=1/n=1/3 @62a382e34a12277bc9cb7db3db72636b308337cc preserved (accepted cancellation-path migration scope only — same Task transitioned to Canceled only after confirmed yield, in-coroutine distinct OS TIDs on A and B with A alive, exactly one canceled outcome extracted on B, verify 183/183; Steps 56 and 62 showed early publication for success and fault respectively but not cancellation in that ordering, neither proves before/inline migration; #105 whole NOT accepted, campaign not done); outgoing Step 65 writer ses_d44f6db35ffe7Q5aFap8lQxTcZ idle/manual, no live handles. Step 66 opened by fresh sole writer ses_d44eae422ffebN0WHiG6KUY34f against primary-attested boundary pair sha256 7197000ede2ab01077ec55df94c8bae0a49063782daf93f61a808658bef71ecc (cmp exit 0, 3219912/3219912; mtimes 2026-12-28 10:17:01 +0500 / 10:17:04 +0500; superseding 0f829631 pair). Defect history for Step 66: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed*/ (runner first pass exit 1 — credited cancelbefore traces RESULT=OK/exit 0 but order lists placed gate-done before continuation-enter and ack-first gate observations raced with the B-thread continuation; snapshots logs/first-failed-runner/ via preserve_runner66_firstpass.py; fix confined to host ack-first gate observation + helper partial orders in adapt_host66b/adapt_predicate66b/adapt_runner66b/adapt_verify66b, cancelbefore block unchanged; runner second pass exit 1 only because the new gate messages contained TASK_CANCEL_EXTRACT/TASK_FAULT_EXTRACT substrings counted as extract lines — snapshots logs/first-failed-runner-pass2/ via preserve_runner66_pass2.py, messages reworded in adapt_host66c.py; verifier first pass 224/225 — sole failure its own first-pass preservation check, snapshot logs/first-failed/verify-step66-firstpass.log via preserve_firstpass66.py, candidate unchanged between verifier passes); campaign history preserved (accepted cancellation-path migration Step 65, fault-path migration Step 64, inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, cancellation transfer Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 32/64/65 pins).
- Form/scope: pdca-incremental campaign, Step 66 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible before scenario: the actual Kolt await suspends on a real pending CLR Task; after native ramp return, while acknowledgement has NOT yet been given, cancellation transitions the SAME Task to terminal Canceled; the registered CLR continuation publishes the outcome through the native C ABI trampoline with an opaque operation token BEFORE acknowledgement; source, generated IR and runtime events link Task, token and frame with ramp return, terminal Task state, publication and acknowledgement, distinguishing before from after, inline registration, and cancellation of only a continuation or native wait. Before acknowledgement cancellation remains a deferred outcome conferring no resume right; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame; the native caller receives exactly one canceled outcome distinguishable from fault and success, without managed unwinding through the C ABI; the trace Canceled -> publication -> defer -> acknowledgement -> claim -> resume -> native canceled distinguishes real delivery from premature resume, lost wakeup, or host-only completion. The early outcome alone releases no Task handle, token or frame; resources remain valid through last use and are released exactly once, with no repeated resume, concurrent destroy, or retired-token use in the checked scenario. Direct path without libuv wakeup, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler. No claim for inline cancellation, migration in before/inline, a new completion/cancellation race, concurrent ABA, or cleanup under forced GC; A->B acceptance remains with the separately checked after scenarios. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-EARLY-CANCEL-1 from 105-P1..3/105-E2/105-D1..2; 105-EARLY-CANCEL-2 from 105-P3/105-E2/105-D2; 105-EARLY-CANCEL-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 32/65: compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 and bridge `bridge/bridge.c` sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b identical to Step 32); single cmpxchg claim point with outcome/ack flags, cancel branch before fault branch and before result extraction, stage4 deferred completion trace and stage5 deferred ack trace, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_canceled query (verifier IR checks). Fixture unchanged: fixture-cancel Reader.cs sha256 c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5 (TCS with RunContinuationsAsynchronously + CancellationTokenSource registered TrySetCanceled; RequestCancelPending() returns 1 only on observed IsCanceled of the same Task). Host `host/Program.cs` sha256 6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3 (derived from the accepted Step 65 host by adapt_host66.py, with adapt_host66b.py/adapt_host66c.py observation fixes in the ack-first branch only) adds only: mode cancelbefore on the early ordering (HOST_CANCEL_REQUESTING_BEFORE_ACK -> RequestCancelPending before ack -> deferred-observation wait -> HOST_YIELD_ACK origin=2), _cancelExtractOsTid already present from Step 65 reused for the ack-thread extraction binding, earlyCancel/deferredBeforeAck/continuationResult RESULT fields, and an explicit cancelbefore probe_after Expect (ack thread A, extraction on A); all ack-first modes otherwise unchanged. Context7 consulted before coding (/dotnet/runtime: TCS with RunContinuationsAsynchronously never runs continuations inline on the completing thread (canInlineContinuations=false), continuations scheduled asynchronously; TrySetCanceled transitions the Task to Canceled); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield). (3) Before interval (3 cancelbefore runs exit 0): HOST_YIELD_OBSERVED Pending/outcome=0/acked=0 -> HOST_CANCEL_REQUESTING_BEFORE_ACK (WaitingForActivation, acked=0, bridgeReleaseBefore=0) -> RequestCancelPending transitions the SAME Task to Canceled -> CLR_CONTINUATION_ENTER antecedentStatus=Canceled on distinct pool thread B (same handle/taskId/token, A alive) -> stage1/stage4 deferred (outcome=1 acked=0 claim=0 resume_count=0, no resume/extraction) -> CLR_CONTINUATION_DEFERRED trampoline_result=DEFERRED -> HOST_CANCEL_GATE_DONE_BEFORE_ACK cancelRet=1 taskStatus=Canceled acked=0 (same handle) -> HOST_DEFERRED_OBSERVED_BEFORE_ACK deferredSignaled=True outcome=1 acked=0 claim=0 cancelExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled -> HOST_YIELD_ACK -> stage11/stage6 claim origin=2 on A (single synchronized claim) -> CORO_PROBE_AFTER tid=A == probe_before (distinct=0, a_alive=1, same token/childframe/seq=1; TID recorded inside the SAME generated coroutine at resume-segment entry) -> TASK_CANCEL_EXTRACT exactly once on A (status=Canceled, isCanceled=True, code 32031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, cancelExtracts=1, faultExtracts=0) -> handle release once in the cancel branch strictly after the extract -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> RESULT=OK mode=cancelbefore result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 earlyCancel=1 deferredBeforeAck=1 continuationResult=-2147483647 loopDispatched=0, stderr empty. Example run1: A=1639004 continuation B=1639005, probe_after/extract on A. This distinguishes cancelbefore (stage4 deferred before ack, origin=2, resume only after ack) from after (stage5 ack-first, origin=1, continuation claims), from inline registration (continuation on pool B after ramp return, TCS RunContinuationsAsynchronously), and from cancelling only a continuation or host-only completion (predicate/verifier require terminal Canceled of the same Task in gate, continuation antecedent and extract, plus the ack-claimed resume of the same frame); premature resume is excluded by claim/resume_count=0 and absent probe_after before ack, lost wakeup by the deferred outcome being claimed exactly once after ack. (4) Lifetimes (105-EARLY-CANCEL-3): the cancellation request and the deferred publication release nothing (bridgeRelease=0 in HOST_DEFERRED_OBSERVED_BEFORE_ACK; first and only BRIDGE_ENTER op=release strictly after TASK_CANCEL_EXTRACT); Task rooted in a GCHandle until the single generated release in the cancel branch (second host probe ret=0/Missing); token valid in the bridge live registry through last use (publication stage4, ack stage11/stage6, reprobe stage9 refused with claim/resume_count unchanged at 1); frame destroyed exactly once (child+parent on loop owner A, repeats guarded), token released exactly once (1 then 0), retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim 1 before/after), no repeated resume or concurrent destroy in the checked ordering; cleanup observed before process exit (SUPERVISOR_JOINED). The bench wait on _deferredEvent synchronises observation of the deferred trampoline return only (as in accepted Step 62); delivery is the ack claim, not a wait on the awaited Task. (5) Controls earn no early-cancel credit: cancelmig/cancel ack-first regressions (Steps 65/32; rejected under cancelbefore), fault regression (31031, outcomeKind=2), after success 42/35 (outcomeKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: earlycancel_predicate66.py sha256 3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49 accepts cancelbefore traces only under mode=cancelbefore (stage4 deferred before ack + origin=2 + earlyCancel binding required), cancelmig only under cancelmig, cancel only under cancel, fault only under fault, after only under after; all cross-mode traces (incl. cancelbefore rejecting ack-first cancel/cancelmig traces and vice versa) and control traces rejected (7 accept / 23 reject in logs/regression-earlycancel-summary.log). (7) Body sensitivity: same argv paths/cancel host binary, call body (cancelbefore) invocations=1 result=-987654322 outcomeKind=3 earlyCancel=1 deferredBeforeAck=1 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-32/64/65 artifacts hash-checked unchanged. (10) Preserved DO dev iterations before freeze: runner first pass exit 1 (order-list/gate-observation races; snapshots logs/first-failed-runner/; fixes in adapt_*66b.py confined to ack-first observation + helper partial orders, cancelbefore block unchanged; first-pass cancelbefore traces already RESULT=OK/exit 0); runner second pass exit 1 (gate messages contained extract substrings counted by helpers; snapshots logs/first-failed-runner-pass2/; messages reworded in adapt_host66c.py); verifier first pass 224/225 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step66-firstpass.log via preserve_firstpass66.py), candidate unchanged between verifier passes; final verify 225/225 PASS (logs/verify-step66.log; verifier sha256 fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d44eae422ffebN0WHiG6KUY34f. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat66.py sha256=58a8516c692afd3998cd631285bb8c2825bfa8e9672b9adc57351f5a6c48aa90
  - adapt_host66.py sha256=0cecb3975a79f42510530314075bac3f8b6003cc4facc61b06839fbb348489b3
  - adapt_host66b.py sha256=426895af9de46aa573c8708222ef47448ab9fa05ab64571572caa689a119deb2
  - adapt_host66c.py sha256=5ed3871b660fef3d13fffa2a12350790c53ac2bb836eef4e546bc41d4cd23bbe
  - adapt_predicate66.py sha256=fe0afed8659c8ba6d08e325b663493b893bd3173ffd88e93af103a713613a845
  - adapt_predicate66b.py sha256=9b14eab91a167da2531bcd2ad9278beefe1744504f93106ae6a913760bbb3830
  - adapt_runner66.py sha256=6cc31bdc3b122adb8ae8d7c5d26b55001f8ba2660d64b66f96a748a3074d9ef5
  - adapt_runner66b.py sha256=754486901dc06ef07ad059a26252dff47022e588176c541426fd3ae8ef1c15a3
  - adapt_verify66.py sha256=8e2414b2844441b829c49e1d1484037a3a7a6ed94622a7a67bf70aa28fc347c4
  - adapt_verify66b.py sha256=27fadc507042987065f859d297059eb77db1302914ece0f2fe3916ec1149fbfb
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - build/cancelawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=f389bb48809d1b10eb0bad2c293fa5d00c7d52445405bffccf72b6d77a206681
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=c8e9bacaac638d07fbe9c8ca2b270a1e164dc57aea28bdbbd4bc0d68715b54c5
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libcancelawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=ef079f78a70484556999379d1e5c0137bb4dd65db9bfb1d5950eb7e284dfe70b
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet66.py sha256=e1b8669f744c07cc0d196142b649c14267df0838680b19cf658195862e839abf
  - collect_compat66.py sha256=b10d8ce3538dfc3b26d45eeaf46d675552b3a2c9e675b7043c34bd53b2b831a6
  - compiler/kolt_cancel_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - copy_checkpoint_freeze66.py sha256=536978c4dddc3dbd0617e0ba890c7fff2d2e23c30e3fd43cac568de390753ddd
  - do-report-step66.md sha256=b34463defe39e21083e3e645345c9452209a77fb07045850bd1ee2b998783baa
  - earlycancel_predicate66.py sha256=3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49
  - fix_adapt_runner66.py sha256=50b9f9ee4f8455a746370742c6f8f7a8195b9ce426259846c092d09903aebcde
  - fix_adapt_runner66b.py sha256=8643ee5c811c7d57ea2f4a996598860b220de64d237a0d177caead04354e60b8
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status66.py sha256=1f1c568977b08a48238e1f2a08b83ff4e7b68506d418d4750d5c2bfd082926f1
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host/Program.cs sha256=6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step66Inspector.csproj sha256=3eb4b236cac7c5f91f2a7bb4d58bf43aca99a841a9200e0e6b6bdb193ae18587
  - logs/artifact-manifest.log sha256=33102cb35172587a973b08b4f2e4394d16ae7392ecf2f2a21355d9ceea47b690
  - logs/build-fixture-cancel.log sha256=615bfe5caa143185679fc7e57694b5c1f803c7a6b54927fa00a3f36f28ecb648
  - logs/build-fixture-completed.log sha256=a4c55e640ee42067ba708ca26bc8f9579a2032622b03880308bee905fcc635a8
  - logs/build-fixture-fault.log sha256=8aad414ab0ea38141de5cfd04015fc0a6172af45ec730575714c349806db5c32
  - logs/build-fixture-pending.log sha256=9ca87e14d18a369defd096e15aeaecaaa237a32965ec37057bf6899984182fda
  - logs/build-host-cancel.log sha256=abbcf14337a06f91e4c919e026b51ee9edba2d1c0a3a09c0db76e51f2fa93ed0
  - logs/build-host-completed.log sha256=1abb660b744f5d957966ab6e26327c7c718f6518cfb7b103ac418ae95e6d444f
  - logs/build-host-fault.log sha256=983630b121592fc36f08d8c1585be259e44cd05fdf50dc318c61ffbe3c13f669
  - logs/build-inspector.log sha256=2016c4bd1466789fe7ba32059bec11f3002780e50f561560a406fb820d50ee2b
  - logs/compat-step66.log sha256=2fa98cd5a0cae3c6790f09d46350aa965eef0769b9f9c45ca59611be27dfe205
  - logs/compile-int-v1.log sha256=07535af19777545b44fc6a0fbe9491c18bb6b09f9ee567ac8b873f127f6d35c0
  - logs/compile-int-v2.log sha256=88500a6ce71212d702ed4070c191a9b31c14fa0c4752cd148237d5fa06b90a99
  - logs/compile-migrationawait.log sha256=fede68e366b4ef4cffc6d21871c34751c4ee127d24e25c682f506d5feea2ed9b
  - logs/compile-no-metadata.log sha256=b80ccbdbb1d0d57f2e33bf905f9197267b26b26a4898f5aac204ace75d59b041
  - logs/compile-sens-call.log sha256=6ccc730da55d65c0cfb309dab064fd5a93eef8c6ed4605d003c9b62aa2e3287f
  - logs/compile-sens-nocall.log sha256=255cc9247aa3c4a252bc92efb4d3d58b861eef5be14adef052f115b218ad3013
  - logs/compile-tampered-metadata.log sha256=268c9d8c1b80feed2c1e34f81bfd1989b329f7b3e7e9b3281d33d5e649f247cb
  - logs/compile-u-await-in-return.log sha256=be091ecb13dd4adb348a1e0d1ac4465b87b8c76344f809ee0f4e17fdf3dff3ef
  - logs/compile-u-await-non-task.log sha256=1cbfef5ba7b152fbd6f436b623394326df906d595168b81fa319a14e81d2b71b
  - logs/compile-u-other-member.log sha256=0e1e88964b69f6a2bd85c109deac48e2cab2140ac8fff73d8d25383bae91cdf8
  - logs/compile-u-suspend.log sha256=da1a8a74bf7a6a31d66158302565f072b1116a7ac01b1af6858a85573a3309d1
  - logs/compile-u-suspending-call.log sha256=3aba36973239802222e49305b9819d3a4a9fb41c38a6f8e14fd6eff71c297c73
  - logs/compile-u-task-as-int.log sha256=af0a7d18ad7835321b6953f50669b1ca1db24b2f7aa981f86a919a63ecd8dce5
  - logs/compile-u-two-awaits.log sha256=ecba7b053a8159d8eb338074282ad0af65ea2fa19137d5d4f255084c56540ba4
  - logs/compile-u-unknown-call.log sha256=6d0f49c50a23ae8cdd4353279158d1729ea8e8a0bbc0905eed578265625d729b
  - logs/earlycancel-summary.log sha256=d740ddd01f6a472e313e365e8ef89e2d8672d54a6d842aa2eb77686ee68ef155
  - logs/env-dotnet-version.log sha256=33e5c2a843a54c499963270f97a40208d698977e7fa42f1e742b6b347fa48e7c
  - logs/env-gcc-version.log sha256=5bd0bf30c8b8d036b78e73f0c50361f36e04eab177d4c4783ba45cc49afadc7a
  - logs/env-git-branch.log sha256=edc35a080d687a50303c05ae033ba12f0b46dd90573f26cf14f7afacb9019e0c
  - logs/env-git-head.log sha256=c21d83f1e57c6fa2fa358c7d1098aa1b54529081354fe135d142fba88a53ba33
  - logs/env-git-status.log sha256=3dda7838ec697d32dbc990c7ae310aa3618021006d72346da74e1c30b0e2ab65
  - logs/env-git-toplevel.log sha256=e396a3b6a634dc2eb63be5956be7aa0cc24e27706f64f630fe0470fac960146b
  - logs/env-llc-version.log sha256=9d1e02173e5f8cfe73da15914badbb98084eaa4480db2c9a7377d00dddf9c2f7
  - logs/env-llvm-config-version.log sha256=50152b9cba4a4c895b5879ba1528f6d5765e87e00052ecd7a722d7e5409a7811
  - logs/env-opt-version.log sha256=fc7954952f9d630e5cc252b7d8315aad7238dbc4bcb244c8fd52095ffdbf8a55
  - logs/env-python-version.log sha256=07f7c6f602d8ee9f8120947649c3d77a1758eb67acc49d73e9e8d4e8fcb70381
  - logs/env-tool-identity.log sha256=3658809d752bc59ef06ff1b74e7ee7fd4c06b09d15ad2e35f00e417bb989cba4
  - logs/first-failed-runner-pass2/earlycancel-summary.log sha256=cf7cbf9186d89abd30c38bc19f59b4f55e85b96ac0a3ac0980275149cc76cee4
  - logs/first-failed-runner-pass2/regression-cancelmig-001.log sha256=b2580c3a7ca0b2da7efffb7c128b1fa53915858df57aa7ba1fdcd3e4706fb52e
  - logs/first-failed-runner-pass2/run-cancelmig-001.log sha256=ae554a04946c1b5e19f9cd5c5dc5cf811c84e687d955a9896735ab6f0a3a1e15
  - logs/first-failed-runner-pass2/run-faultreg-seed7.log sha256=d7b139f6a4ae68ad57f9a976643d502b6f4a433a098bdf4a243c89289c10fbf6
  - logs/first-failed-runner/earlycancel-summary.log sha256=1419033dfd69abf7b67fe13c6a582b9882832f5343bb0573a5ad836430b7ba1e
  - logs/first-failed-runner/regression-after-seed7.log sha256=1060352ca44146437ad6585f4b256e6b73c05674a7a71b0bad6f343ff0e225d8
  - logs/first-failed-runner/regression-cancelbefore-001.log sha256=4cfb7895cfea764976cdc353943973f869d8372dc845cc8ec27dc69f061ff1c5
  - logs/first-failed-runner/regression-earlycancel-summary.log sha256=8c20485cda416ed5ef819267e743ff012ab6d153435a8836c08deaaf28ed7e94
  - logs/first-failed-runner/regression-faultreg-seed7.log sha256=fdcbca9c0e795d50e64a44fc3f8a747d592a0bd88281cf626747d182408ffa5a
  - logs/first-failed-runner/run-after-seed7.log sha256=008fd3356432178b6fea6a5a66f3dac9f2ba43c8dbae0c2ed0714aa16586eb30
  - logs/first-failed-runner/run-cancel-seed0.log sha256=89b16a279ae99fb826bced59011a66c2f3716780f0dd18394d6c8c7e483df649
  - logs/first-failed-runner/run-cancelbefore-001.log sha256=e66f34fa3789a9fe45dcd8f772932d640503923130c09d66de98ac19de046c80
  - logs/first-failed-runner/run-cancelbefore-002.log sha256=e3c7d52f8cb6f993ab8566142e754e88ef096d10dc1c5f33eea168a7951f0189
  - logs/first-failed-runner/run-cancelbefore-seed0.log sha256=6b9f9c46195dfe669e4d442253d8a2732bb5d39fbab417463f91c451297abeba
  - logs/first-failed-runner/run-cancelmig-001.log sha256=74577128a69d453f6f8eeb4e5d9fa52a7b29d94934b564a0afb9116de129b7f7
  - logs/first-failed-runner/run-cancelmig-002.log sha256=138c9e0124d17239a4a4fa998e4410054a4669cc4003d806d1f3e10c5d50935b
  - logs/first-failed-runner/run-faultreg-seed7.log sha256=b3d51ddf775dca40a4c6e033a0ba842dc0375adf91c3c81bdcd853753fa9b476
  - logs/first-failed/verify-step66-firstpass.log sha256=f165999c27983af11dfaf85cd1bdb14fa6b4b0fb321b965b2b00b624e58a9068
  - logs/int-summary.log sha256=93daf1659cead7a0925eeeb85589d74b9bd4912fe54ecd260cb3eccdb5f237b9
  - logs/link-int-v1.log sha256=4a448cfab0e76b3d0b9e3622d8f8e4c94edb96fccc1c216fa5372244dc849398
  - logs/link-int-v2.log sha256=35fb731ae11a5e0fc729e80c30629c71f8a8efd6675eaca5d7e47a303c6794e9
  - logs/link-migrationawait.log sha256=8cdbf9d2aaf63f19f6676c388584a3687f451d1dfa8945fbfee9db8c45dc26c8
  - logs/link-sens-call.log sha256=70fef9879c156ae964a3ed7d7c8389e4d47fea25ff9aa6d14ea315b6c1e7f1e4
  - logs/link-sens-nocall.log sha256=30d2d295559721626ef69a542c07b5c5af9554bfb982440108b9cf40ba2b053f
  - logs/llc-int-v1.log sha256=4965965fa00ec2a7e8670afe5e50872ad8297305e3ade52aa0f114db1a765dfb
  - logs/llc-int-v2.log sha256=d907d27cb7cd327417027c629090dbc9c4323778d06cb71bc8d0f6e0e2dc791d
  - logs/llc-migrationawait.log sha256=1a01346ac85082c0e7812c233cdbcfaaff562a24fcbe167d1b32f1d17b0e7750
  - logs/llc-sens-call.log sha256=8c1989f11c6c02859b8ac2a919112589e58c4ea4b304177356e1a462a7ab2fca
  - logs/llc-sens-nocall.log sha256=707f802638d00b43a89535b3c8399b7fac37485f970badd57dd9fb3229382d89
  - logs/metadata-blob-compare.log sha256=209e856d19d4241a1a8cab8c87f59c861aa56f56cf532dffba956a224aa90463
  - logs/metadata-inspector-cancel.log sha256=7a58c0b1d7547047fb96e9ca27ca171cce348fa270d11704dd191e63de702c23
  - logs/metadata-inspector-completed.log sha256=c4b4aca7f0f1db86b65a71d3c4df7ee30b62287955657ce23e7fae4bb1fbcb0c
  - logs/metadata-inspector-fault.log sha256=669a7bb108ee3bfea05855a7546b8d72d685a8afa90fcf594151adbd0265aa7c
  - logs/metadata-inspector-pending.log sha256=802b5d96f1c96de20478800ae9da14586e8bdb44956da022f157b81de6a08a96
  - logs/metadata-inspector-step24.log sha256=114950abfda73be945e7f60a3713e4cf415b6cabb1965c0b04bfcb77269d42b9
  - logs/nm-int-v1.log sha256=6dcdf1058c6b509584b603a111916839e1e2ceb93f23749a9f6bc99b6d9bee39
  - logs/nm-int-v2.log sha256=82d5ddbb40bc2acf3d6dddf41187571029b4ccf378d1c4e194eb97ef1a0d7e4f
  - logs/nm-lib-migrationawait.log sha256=ef4b1d42733655ac16437954c86fe3606ede539923aa8d06df9f1f8802dd1d25
  - logs/nm-lib-sens-call.log sha256=36900dc04fbd6fe1f928c1d65606e00f3ebe5e240573ec8b6fdb3c753419fbd8
  - logs/nm-lib-sens-nocall.log sha256=bdf9ac85f988f60bf5bdbd1463426700c85fd050ec22d813acb49684d6bc5787
  - logs/nm-migrationawait.log sha256=f063d81ebece1038e9843d6fcf75b26fffb076687da44f997647c6def8eaf76d
  - logs/nm-sens-call.log sha256=bc612394bd764dfe81cd093182705d078d0b01ad9156f77a822cc026cc2ad119
  - logs/nm-sens-nocall.log sha256=48a0f83a99d714fc057c370808cb4ddfc6fa7ebfaa0bcb69a372a8f769f0c526
  - logs/objdump-migrationawait.log sha256=53ab7e932de8d44559be081b8252419bff7be67c0dd3717b970307f3f991533e
  - logs/objdump-sens-call.log sha256=544685d79e24c9014626a7cc19ccbedc6802fbc8045015e0a1481bb6ca76650b
  - logs/objdump-sens-nocall.log sha256=cb760177025341b940aac913a91e125cba3d1aa29bc69f9386389ad2bf2c1a93
  - logs/opt-lower-int-v1.log sha256=71f1c7fe9ac6582185fcf282105553eb21d82125157e6bbc82a8839e9e7a3642
  - logs/opt-lower-int-v2.log sha256=d4c6daaf6bf63592453a399cf706a0ec0e76b02727eb160b91ee1cd63a7d56ce
  - logs/opt-lower-migrationawait.log sha256=5a2748f7fc471943048b7dba2bce59b532f3243c23dc3a56f47742558c84d386
  - logs/opt-lower-sens-call.log sha256=1c5843c83f872d907e663b2939987df14278038c7ac13d2ad50b41648b11755d
  - logs/opt-lower-sens-nocall.log sha256=3a000b4c9cdd8a06ab2710f652ba3cad3faec5d372fdd4cb4b5e6b77f31111ac
  - logs/opt-verify-int-v1.log sha256=c40261f942ed2ed47afb52d98fc98765451201403e39593b2d20d9af22db0794
  - logs/opt-verify-int-v2.log sha256=811a9b034cef3bc1d38f3b8d8f611980c489830c3ccaaf12fce01b77c2e2ba3f
  - logs/opt-verify-migrationawait-lowered.log sha256=8ecda1b18b475d54d853dc89b1d1082339e503d37df13617488024e7a16efe3b
  - logs/opt-verify-migrationawait-pre.log sha256=af2234e8c5aa603ffe599084458f7a9fff552067c885da21cdf608efa12a7c9e
  - logs/opt-verify-sens-call-lowered.log sha256=4f2add02ffc9bbd40df4d9ab12e5af88af8441939466ee1d3e11c7fff7f4a5f8
  - logs/opt-verify-sens-call-pre.log sha256=0339a501caf0ae52c2f6f7771b73a9e57c1a79f642f0557023c4bb8a2a31b3ca
  - logs/opt-verify-sens-nocall-lowered.log sha256=3de8416c97eab891f8714c01b137f5e946756d2f969a00c399ff56a9df1a5ce6
  - logs/opt-verify-sens-nocall-pre.log sha256=3ce43347996896cbf93e9896e74663222f5482a13fcf28873c1ba414d3949675
  - logs/regression-after-on-cancel.log sha256=61bfa5d108e31278b4038fa3058282255fb9984220e01ef58bf4baa627754492
  - logs/regression-after-on-cancelbefore.log sha256=3150661490e854b45714270e393309f287a41d31d53839ccfb03049de9f9c6f9
  - logs/regression-after-on-cancelmig.log sha256=d009fcc0d7f841efa419bc8c0c3f77a90713c6393d6a9fb11650128c96cd60b0
  - logs/regression-after-seed7.log sha256=48a5a33d6608d3f492e6041daa5be6ffd08e86726b19ac693e310e1ed3957425
  - logs/regression-cancel-001.log sha256=b64f708919d4a13ab8f9c823ebe24bb45bb0cb7c6d7c70d5a7a6196775e25d25
  - logs/regression-cancel-on-after.log sha256=b25e24deb0bf4ba87a20181c825d3f125a4e675c61ba46c58701e9ab11bd5822
  - logs/regression-cancel-on-cancelbefore.log sha256=ccba419d962780b843f7d00bf1021c399d4c18c96e970ba86b9d929e834e0c5c
  - logs/regression-cancel-on-cancelmig.log sha256=01bce3cfd3369306199400e6e6250e9615925e42d943c59b0c60ed230b7551b4
  - logs/regression-cancel-on-fastcompleted.log sha256=5965bcc76246bd6d8bfe4c6b273df7f76e91af29726bb91eafbb5e7045088f62
  - logs/regression-cancel-on-fault.log sha256=9a02ca536ef8ea70aea4917f85c2d056f2196f42e9c2e2b68f9d57e91e728bce
  - logs/regression-cancel-on-obtain.log sha256=6a51dd2840b14806b29cfaebb2c699ac0e9590b50a34a2b438bb112aaeaea217
  - logs/regression-cancelbefore-001.log sha256=a1689ba4b548492b97e640ed38bd18e22b3fd2e71653652da09dc4726cf9d6c4
  - logs/regression-cancelbefore-on-after.log sha256=a72d1da786e0388d3b7023db7f9a100b2da0a7ac183d6aa5b8b581b51ddd16c8
  - logs/regression-cancelbefore-on-cancel.log sha256=026a27af802af25d23b3aa07d39aaf8c3ce94542b687781e9fb43ab162d51849
  - logs/regression-cancelbefore-on-cancelmig.log sha256=489d984146b35a11baec0f6d2126095743968c0243c8057bbb6ac06e5e1c3fe3
  - logs/regression-cancelbefore-on-fastcompleted.log sha256=9b157a1ea880ef8635547b54ff2138a80ca580d4f34089f371da32de2dd78688
  - logs/regression-cancelbefore-on-obtain.log sha256=0f7968fbe823c9ef01aa58eb70cb93557392d4ea89a6e618095132a5f352eb49
  - logs/regression-cancelbefore-seed0.log sha256=9b39421e2d727a44fb4f8c741491d00c003311fa23611f964184d5b11b67a53e
  - logs/regression-cancelmig-001.log sha256=827861a8eb9bfdc084b3449e8ca8a692ddf077eb6daef68447dd5dd63ee23609
  - logs/regression-cancelmig-on-after.log sha256=3ddd624a95dd45a6bd69c51a06dcca4f05dc133430434816ddba5f05aaeacbe6
  - logs/regression-cancelmig-on-cancel.log sha256=8d2fb18d30ca869fb7d260c64b58c6711805a0e0e1b17c1fc1bf8351b9ad29ba
  - logs/regression-cancelmig-on-cancelbefore.log sha256=ecfd2924ef356f93a5e4369c959b11eaece65ea293f1b7baad9f97779c0b68f0
  - logs/regression-cancelmig-on-fastcompleted.log sha256=a33311a682aa81a3f639b65e4dd97f6cc86ae9beb93be6ea53090cc36c8b4035
  - logs/regression-cancelmig-on-fault.log sha256=a570e6d573a8c228bd7845a8ebe14e16c63ebbf6e5e2085fd898962ed9cc28f9
  - logs/regression-cancelmig-on-obtain.log sha256=49921f93727c3d8403302ae6788d1ff9953da0557974abae90722e818c61ffae
  - logs/regression-cancelmig-seed0.log sha256=598ac56638b4d7e9832efbb43ebc99c192d1aa2b56987d43d87e343a6e00c70a
  - logs/regression-earlycancel-summary.log sha256=571686ea906d42ae5c55f224437a6558d8b6b599115a94a9114300a919545625
  - logs/regression-fault-on-cancel.log sha256=8ea8eaf996e27c8299ee3fc52c8d3a0db1189ee334c3792c8e6f3c9f1365a560
  - logs/regression-fault-on-cancelbefore.log sha256=801833d42b203fe5d66673754276510c7b7215ebf3f02d8ee04a5dba95264e21
  - logs/regression-fault-on-cancelmig.log sha256=898158a2def29e7ea7db3d89360ea9a80ea2937e36f3e3af2998274ed6caded7
  - logs/regression-faultreg-seed7.log sha256=53472a11d301eff6bb4a0e3a354f58fe204b0101f448068686194d35c7f33e32
  - logs/run-after-seed0.log sha256=7969610c3ffbd77f8e0834630de0d75f3c429dc15d626ee8d9ca92e41f72f16f
  - logs/run-after-seed7.log sha256=0e234794340b319fd1d667d4d9c7224e4bd0dea09519988f61d174bb1f586bfb
  - logs/run-cancel-001.log sha256=9a84ebb8d046963bb6199677d217f0ab336f6db86a69875a10f91b237bac2aa6
  - logs/run-cancel-002.log sha256=4f4dfc3c6181e8ffdb38188220a2ff48f3352f38057d47f1b76339aa4a9365ab
  - logs/run-cancel-seed0.log sha256=680cab568ff725a46e7553fc8b8a9f07dcdaba2615b2f0e6250c36df7a0c85e6
  - logs/run-cancel-seed10.log sha256=a1a809c822add181bfdd59e7d6756a474a611381128a70fd846ef8d94eb0064e
  - logs/run-cancelbefore-001.log sha256=688d95ef12c3c676a4be105b58b3d4c7846f58648a3d34b56dbc1d7ea24b3ee1
  - logs/run-cancelbefore-002.log sha256=0330bb79d2450111fb46c6850493797cb210473b91c4df7bbdc99229cf1d5de3
  - logs/run-cancelbefore-seed0.log sha256=0b64c57183fa50722c87fff9469c10844a4d386f7b32235e6f941262d1de7c3e
  - logs/run-cancelmig-001.log sha256=951656884f8c0faacaf5d140129ca8e1a95dad6a492be44d8ecf3953216684f0
  - logs/run-cancelmig-002.log sha256=045818f05a0def1f854234644f626613a468c29279a63f325311b2389abb2a12
  - logs/run-cancelmig-seed0.log sha256=a7281f6fe995a9b14be53d742326c43aa13a8bf7a1532b832c62287ed3d4a812
  - logs/run-fastcompleted-001.log sha256=c1186bbd968283e85963e1fe8c09a72d46879f62d1a49cb21958eb3906d21693
  - logs/run-faultreg-seed0.log sha256=15e1997587e26a931d4eab47a9f77e754cb1b894338025782a7ad447521f7dcf
  - logs/run-faultreg-seed7.log sha256=da8dc5dec98a4824880ba366f6ee1b5ed87005d4fa892725aacfb6f5c2ea8c56
  - logs/run-native-int-v1-01.log sha256=fae4b11247354b5f0dbf81e832aef98c93cf351cb917ff0debdd3f912ec2fdff
  - logs/run-native-int-v1-02.log sha256=fdddcd7a1fd33d5401e4916f481a3e7bc835cf0338e1ea1a998780feb0da5bfb
  - logs/run-native-int-v2-01.log sha256=56190f0a956be8926ffaf3c5bcea5a8a1cd195ec515c9564c9120cb4e8e74d7c
  - logs/run-native-int-v2-02.log sha256=340a28f3899b12be8dda8e3c1c809f5846f0dce91c3bd867ce67dfc94e4df9bf
  - logs/run-obtain-001.log sha256=638a4a56ff011ef2c14c863de0f895c889f16e19e948c365dcdec2b65408c285
  - logs/run-sens-call.log sha256=a1f1d6597627a7c69cded6efa6cef79419388f1500a8a5ba62411b1782381d15
  - logs/run-sens-nocall.log sha256=8576bd0e874d5ba7412f64bfe61681db30058fabdefedd9a89f7d1fdbe2c7095
  - logs/sensitivity-summary.log sha256=cd56ede114de3cd3eb05089ca6ee3b615f878cfb1ccf5cb6b21b96790a96ac22
  - logs/task-start-compat-step66.log sha256=807ee6f2f4d973f3a86fef7de2d54cc50cff33f9ffdcc10f27be79a66da2cddf
  - logs/unsupported-summary.log sha256=7b5a4100bd431bbba1cb17b7f4ceace17f31a315a05e8f7ea704d05da0d1726f
  - logs/verify-step66.log sha256=fe0723c7fe93bffdbd80c80de19fe96d0408c10a9eb791aa3df71f5c9d7d4ed1
  - observation-step66.md sha256=81ad68263913728bd32a5686a122ee136231d9b5f0d4622ed29a0532dbe12d2a
  - open_status66.py sha256=612567d93c355292ff9e1e0a97f99921032b4418b15b73d7e495ba92a8e05c16
  - preserve_firstpass66.py sha256=b2225e4657b9204797f96b8dd641d1a05750dcd280f0f2ac6756a92cc4c6706c
  - preserve_runner66_firstpass.py sha256=31e4bed79bf68ea89d399018f05c11e6de4f7298c11e83c340ecd8ba4440759c
  - preserve_runner66_pass2.py sha256=fbe477fbcb4a4fc225c6c72a506eacf8bf81cda4d6eaa504c89aadf096d719e9
  - run_step66.py sha256=eaadfb3d0193df46f23e18b7c14366830f4521c5ff59e3bc587dc25f05935464
  - samples/int-v1.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - samples/int-v2.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - samples/migrationawait.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - samples/u-await-in-return.kolt sha256=80f9b410f1c4aec15a70e071ee98b52247448eefda038c5da0b6e18309aa7944
  - samples/u-await-non-task.kolt sha256=2c2646b36caab9879b719957557bccaf23470a5f19bf783e52bc366b00424141
  - samples/u-other-member.kolt sha256=0a2237857d0c267fa78e0549a1b4ed2805bda37d1fd4e740d835dd41770476b2
  - samples/u-suspend.kolt sha256=ce2c8aa6a559d854d679c2356f15a059d392501bd18b186c9b3bc26854e1956e
  - samples/u-suspending-call.kolt sha256=8c920e85af22e298764a2a0933b21bee91d4a066b4537ad0271850c3b35e5ab0
  - samples/u-task-as-int.kolt sha256=b82c7985c7881d963d2e3cdf55ec59fd390ae1bb688472592786b60ef698af37
  - samples/u-two-awaits.kolt sha256=386b46f5ad8c6d10285ab8911518891709cea5869cfb1a51cec49cc2b43e2fc0
  - samples/u-unknown-call.kolt sha256=d069f67b79e70331d05a535f132436519095ca142d5787a836a7f4ef5cc3330a
  - scaffold66.py sha256=8f8328384eb4b653429f1925b5ea84dca2544950a1d5fdaa14dd095a78ca638e
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=68202f747c64f26fd716ef7730fc6bec03c31883b57cde8757cd53e22f884bb6
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/libcancelawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=929363a468eaf068f3a99d22d9631d3bf453ebb05716aca72e82e3191d2fb59f
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libcancelawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - verify_packet66.py sha256=6eac45179ce7c12cbad1cce6f6eb0f27b525fc1b4ec3a1afe2f9ad7b7b2529ba
  - verify_step66.py sha256=fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262
- Evidence pointers (full logs under evidence root):
  - observation-step66.md — unchanged Step 32 protocol, host cancelbefore delta, the pending-on-A -> probe_before -> ramp-return -> cancel-before-ack -> continuation stage4-deferred -> ack-claim origin=2 -> probe_after-on-A -> cancel-extract-on-A causal chain, lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (inline cancellation, before/inline migration, completion/cancellation races, ABA, forced-GC cleanup).
  - logs/run-cancelbefore-001.log, logs/run-cancelbefore-002.log, logs/run-cancelbefore-seed0.log — credited traces (TASK_QUERY completed=False -> CORO_PROBE_BEFORE on A -> suspend/ramp return -> HOST_CANCEL_REQUESTING_BEFORE_ACK -> same Task Canceled -> CLR_CONTINUATION_ENTER on B antecedent Canceled -> stage1/stage4 deferred -> HOST_DEFERRED_OBSERVED_BEFORE_ACK -> HOST_YIELD_ACK stage11/stage6 origin=2 -> CORO_PROBE_AFTER on A same frame -> TASK_CANCEL_EXTRACT on A code 32031 -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=cancelbefore origin=2 earlyCancel=1 deferredBeforeAck=1).
  - logs/run-cancelmig-*.log — accepted Step 65 ack-first migration regressions on the same library (no early-cancel credit; rejected under cancelbefore).
  - logs/run-cancel-*.log — accepted Step 32 cancel regressions (no early-cancel credit).
  - logs/run-faultreg-*.log — fault regressions (31031, outcomeKind=2; no cancel credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, outcomeKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/earlycancel-summary.log — all cancelbefore/cancelmig/cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-earlycancel-summary.log + earlycancel_predicate66.py — same-executable predicate receipts (7 accept / 23 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed-runner/, logs/first-failed-runner-pass2/, logs/first-failed/ — preserved runner first pass (exit 1; order/gate-observation races in helpers/host ack-first observation), runner second pass (exit 1; gate-message substrings counted as extracts), verifier first pass 224/225 (sole preservation-check failure); candidate changes between passes recorded in observation §6.
  - logs/verify-step66.log — 225/225 PASS; logs/compat-step66.log, logs/task-start-compat-step66.log — backward-compatible PASS.
  - do-report-step66.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 66 candidate at N=66/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible before scenario — the actual Kolt await suspends on a real pending CLR Task; after native ramp return, while acknowledgement has NOT yet been given, cancellation transitions the SAME Task to terminal Canceled; the registered CLR continuation publishes the outcome through the native C ABI trampoline with an opaque operation token BEFORE acknowledgement; before acknowledgement the cancellation remains a deferred outcome conferring no resume right; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame; the native caller receives exactly one canceled outcome distinguishable from fault and success, without managed unwinding through the C ABI. Compiler `compiler/kolt_cancel_native.py` (sha256 `0fafaa4d…f232`) and bridge `bridge/bridge.c` (sha256 `0cca1b9f…0100`) are byte-identical to the accepted Step 32/65 artifacts (single synchronized claim with outcome/ack flags, cancel branch before fault branch and before result extraction, Step-29 in-coroutine probes; pre-lowering IR byte-identical to Step 32). Fixture unchanged: `fixture-cancel/Reader.cs` sha256 `c8514fb5…9deb5` (TCS with RunContinuationsAsynchronously + CancellationTokenSource registered `TrySetCanceled(cts.Token)`; `RequestCancelPending()` returns 1 only on observed `IsCanceled` of the same Task). The product delta is only the host (`host/Program.cs`, sha256 `6a4b3225…a40edc3`) mode `cancelbefore` mirroring the accepted Step 62 `faultbefore` block; the proof delta is `earlycancel_predicate66.py` (sha256 `3f7c2aba…f7e49`), which accepts cancelbefore traces only under cancelbefore (stage4 deferred before ack + origin=2 required) and rejects ack-first cancel/cancelmig traces under it and vice versa. The ack-first gate observation in the host was made race-tolerant only (status captured once; Canceled/Faulted-or-Missing accepted there); the credited cancelbefore block was unchanged by that fix.
- EARLY-CANCEL-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, single query), registers the continuation once on the opaque token, records `CORO_PROBE_BEFORE tid=<A> seq=1 match_a=1` inside the generated coroutine immediately before `coro.suspend` (IR-verified placement), and genuinely suspends returning control to the loop (ramp return; `HOST_YIELD_OBSERVED … parentDone=0 taskState=Pending outcome=0 acked=0`). BEFORE any acknowledgement the fixture cancels that SAME Task (`HOST_CANCEL_REQUESTING_BEFORE_ACK taskStatusBefore=WaitingForActivation acked=0 outcome=0 claim=0 bridgeReleaseBefore=0` -> terminal `taskStatus=Canceled acked=0`, same handle) and its registered CLR continuation enters with `antecedentStatus=Canceled` (same handle/taskId/token, distinct pool thread B, A alive) and publishes the outcome through the native C ABI trampoline before ack (stage1 -> stage4 `outcome=1 acked=0 claim=0 resume_count=0`). Source, generated IR and runtime events link Task, token and frame with ramp return, terminal Task state, publication and acknowledgement, distinguishing `before` from `after` (stage5 ack-first + origin=1), from inline registration (continuation on pool B after ramp return; TCS `RunContinuationsAsynchronously` never runs continuations inline on the completing thread), and from cancellation of only a continuation or a native wait (terminal `Canceled` is observed on the same awaited Task in the gate, in the continuation antecedent and in `TASK_CANCEL_QUERY`/`TASK_CANCEL_EXTRACT`; the request alone without the observed terminal state is not credited).
- EARLY-CANCEL-2 evidence: before acknowledgement the outcome is deferred with no resume right — at `HOST_DEFERRED_OBSERVED_BEFORE_ACK` (continuation trampoline already returned DEFERRED, `CLR_CONTINUATION_DEFERRED`): `outcome=1 acked=0 claim=0 resume_count=0 continuationResult=-2147483647 cancelExtracts=0 resultExtracts=0 faultExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled`, no `CORO_PROBE_AFTER` yet, frame not re-entered. Only after `HOST_YIELD_ACK` does the single synchronized claim fire (stage11 -> stage6 `origin=2 claim=1 resume_count=1`, same token), resuming the SAME frame exactly once: `CORO_PROBE_AFTER` first in the generated resume segment (same token/childframe, seq=1, tid=A the ack thread, distinct=0 — no migration claimed), then `TASK_CANCEL_QUERY status=Canceled` and `TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031` exactly once on A (`cancelExtractOsTid` == probe_after TID, handle/taskId == continuation), no `Task.Result` access (bridgeResult=0, resultExtracts=0, faultExtracts=0); the native caller receives exactly one terminal canceled (`HOST_ACK_RETURN ack_result=-987654322`, `RESULT=OK mode=cancelbefore result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 earlyCancel=1 deferredBeforeAck=1 continuationResult=-2147483647`, loopDispatched=0) — distinguishable from fault (`-987654321`/kind 2/code 31031, preserved as faultreg on the same library) and from success (not seed+35; accepted `7 + 35 = 42` after-regression preserved separately) — with no managed exception unwinding through the C ABI (cancel callbacks read Status/IsCanceled only, never throw; process exit 0 with empty stderr, the terminal outcome carried by token/ABI values). The trace `Canceled -> publication (stage4) -> defer -> acknowledgement (stage11) -> claim (stage6 origin=2) -> resume (probe_after on A) -> native canceled` shows real delivery and distinguishes premature resume (claim/resume_count=0, no probe_after before ack), lost wakeup (the deferred outcome is claimed exactly once after ack) and host-only completion (extraction performed by the generated cancel segment of the same resumed frame).
- EARLY-CANCEL-3 evidence: the early outcome alone releases nothing — `bridgeRelease=0` at the deferred observation and the first (single) `BRIDGE_ENTER op=release` strictly after `TASK_CANCEL_EXTRACT` (index-checked by runner, predicate and verifier); Task handle rooted (`GCHandle`) until the single generated release in the cancel branch (second host probe ret=0/Missing), cancel code extracted before that release; token valid in the bridge live registry through publication (stage4), ack (stage11/stage6) and the refused live reprobe (stage9, claim/resume_count unchanged at 1), released exactly once after destroys on A (tokenRelease=1/0); child/parent frames destroyed exactly once each on loop owner A (repeats guarded); retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim=1 before/after); no repeated resume, concurrent destroy or retired-token use in the checked scenario; all cleanup observed before process exit (`SUPERVISOR_JOINED`). The bench wait on `_deferredEvent` synchronises observation of the deferred trampoline return only (as in accepted Step 62); delivery is the ack claim, not a wait on the awaited Task. Recipe preserves actual commands, versions, target and exit codes per log.
- NOT proven and not to be credited: inline cancellation; migration in `before`/`inline` (resume on ack thread A is the claim protocol's observable consequence, not migration evidence; A->B acceptance remains with the separately checked `after` scenarios); a new completion/cancellation race; concurrent ABA/token-pointer reuse; cleanup under forced GC; races of release/destroy beyond the exercised ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A + thread-pool continuation B, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify66.py 225/225 PASS exit 0 over saved artifacts (runner first pass exit 1 — credited traces already RESULT=OK/exit 0, failures from helper order lists and ack-first gate-observation races, preserved under `logs/first-failed-runner/`; runner second pass exit 1 — gate messages contained extract substrings counted by helpers, preserved under `logs/first-failed-runner-pass2/`; verifier first pass 224/225 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass66.py, candidate traces unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step66.log` sha256 `0a6fc1a40d4b79a66918eb3897604a175d5bbba2cc290e89d7e002065e268543`, binds `source_sha256=4d4fe179dce84c07a2a32f02f77a082656edf069e84d549faac16835f2e23d31` with cp/cmp exit 0) and is therefore not a packet pin. Unlike step 64 there are no stale packet pins: `freeze_status66.py`/`copy_checkpoint_freeze66.py`/`verify_packet66.py` were final before the pending packet was rebuilt, and all packet pins were verified live at packaging (`make_ready66.py` holds on any mismatch). This receipt's own builder `make_ready66.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
