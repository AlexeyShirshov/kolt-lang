# CHECK receipt — Step 69 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin before assembling this receipt (mismatch would hold packaging). Counters N=69/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-69 freeze checkpoint pair (N=69/r=1/n=1/3; 105-D2 concurrent ABA), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c53440247ceb8d69809294bacb89cf051aed0fb614853d8e82888386c4e18fa4 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3411450/3411450; mtimes 2026-12-28 11:15:59 +0500 / 11:16:03 +0500.
- Git: ahead 3 vs local tracking (steps 66–68 commits; server ref at step 65 per earlier ls-remote, push needs fresh user show+approve); only status file modified-uncommitted; no step-69 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c5344024…c4e18fa4, superseding 362bf8d6… pair.

Proceed with independent CHECK of the frozen step-69 candidate (105-D2: the old generation-aware identity was rejected on the SAME physical slot while a new operation was live; repeated stale probes did not change its state; the new operation received exactly one outcome with exactly-once cleanup; executor checks 86/86 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 69 boundary (complete, verbatim)

# PLAN — открыть шаг 69: закрыть `105-D2/G1` при повторной выдаче слота

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии не меняются.

**Принятая опора.** Отчёт шага 68 принят локально, ACT закрыт (`N=68/r=1/n=2/3`), чистый HEAD `bdb5f420d051372527ac1b06c25d3a796aef533f`. Whole-goal CHECK не принят; единственный указанный обязательный остаток — `105-D2/G1`. Шаг 39 подтверждает последовательный отказ для retired token, а шаги 34, 36, 59 и 60 — отдельные порядки жизненного цикла одной операции. Ни одно из этих свидетельств не закрывает старый token при живой новой операции **на том же повторно выданном слоте**.

## Результат и приёмка шага 69

**Защитное свидетельство для `105-D2/G1` на проверяемой линии прототипа:** старая непрозрачная идентичность отклоняется, пока тот же логический слот занят живой операцией нового поколения. Отказ происходит до доступа к состоянию новой операции, не влияет на неё, а новая операция получает ровно один исход и один cleanup.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-G1-1` — из `105-D2` и whole-goal CHECK шага 68 | Свидетельство покрывает **один и тот же слот**, закрытое прежнее поколение и живое новое поколение. Оно различает допуск действующей идентичности и отказ старой до выдачи права на доступ к Task, frame или исходу новой операции. | Допустима трасса защищённой проверки opaque identity или равноценное доказательство по реально исполняемому пути. Случай двух разных слотов или проверки, когда новой операции ещё нет, не закрывает G1. |
| `105-G1-2` — из `105-D2`, `105-P4` | При рассматриваемом перекрытии старая идентичность не меняет состояние, владение или право на resume/cleanup новой операции. Проверка должна исключать подмену операции не только в момент сравнения идентичности, но и при последующем разрешённом доступе. | События проверки и владения либо анализ действующей защищённой границы отличают отказ без эффекта от доступа к successor. Наличие поля поколения или удачный последовательный probe сами по себе недостаточны. |
| `105-G1-3` — из `105-E2` и whole-goal CHECK шага 68 | Новая операция продолжает фактический сгенерированный Kolt-путь, получает ровно один правильный терминальный исход и однократно освобождает приобретённые ресурсы. | События от продолжения до освобождения связываются с той же проверяемой новой операцией. При равноценном доказательстве нужно обосновать, почему отклонённый вход не меняет этот наблюдаемый жизненный цикл; несвязанный успешный запуск недостаточен. |

Готовый runtime-контроль не подтверждён, поэтому **равноценное доказательство остаётся полноценным вариантом**. Оно должно быть связано с действующим протоколом прототипа, а не только с отдельной моделью. Проверяется защитное поведение; не требуется провоцировать совпадение физических адресов или обращаться к освобождённой памяти. DO выбирает реализацию, CHECK — доказательство. Вывод ограничен G1, не общей потокобезопасностью реестра или произвольными GC-порядками.

## Граница приёмки и передача

**Шаг 69 открывается ради закрытия G1, не ради повторного whole-goal CHECK.** Локальный PASS разрешает локальный коммит. Для `STOP/done` по-прежнему нужен явный независимый PASS всей исходной цели: применимые принятые свидетельства сохраняются, а G1 должен быть закрыт. Такой вывод допустим в том же CHECK; отдельный итоговый CHECK не получает нового номера шага.

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный прототип и свидетельства; без изменений #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда и Git:** существующий .NET, закреплённый user-local LLVM 14 и прежняя loader-привязка. Без provisioning, `sudo`, удалённых операций, запросов или публикации. Коммит только после независимого принятия, локально на `experiment/104-105-native-async`.
- **Передача:** outgoing ACT фиксирует **`N=68 → N=69` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 69 с `pdca-dotnet`.**

## Cycle brief

- mode: candidate (READY receipt; supersedes the PENDING packet for dispatch — packet content frozen, sha256 b9f9f47cb262f2d8c7da2dcf8a0af0b427119c51726730ac166b6a74e59e0589)
- task: issue-104-105 · form: incremental · overlay: pdca-dotnet (selected pdca-coder/pdca-dotnet sections inline above, verbatim)
- counters: N=69 · r=1 · n=1/3 (from frozen status sha256 c53440247ceb8d69809294bacb89cf051aed0fb614853d8e82888386c4e18fa4, attested above) · defect history (Step 69): none from CHECK at n=1 (no prior CHECK/fix/recurrence); preserved DO dev iterations in logs/first-failed/ (runner pass1 raw-blob vs resolved identity; pass2 POSTCOMPLETE ownershipActive expectation; library sha unchanged)
- worktree root: /home/alex/sources/kolt-lang-worktrees/issue-104-105 · branch: experiment/104-105-native-async · HEAD: bdb5f420d051372527ac1b06c25d3a796aef533f (ahead 3 per attestation; only status modified-uncommitted)
- status path: .pdca/status/issue-104-105.md · evidence_root: .pdca/issue-104-105/rv1/step69/
- original task (verbatim, sole source at campaign top): «pdca 104 105 автономно автокомит от релизной ветки 2»
- criteria sources (exact refs): plan-step69-boundary.md below verbatim (105-G1-1..3, sha256 e0d58e52e94adabbb84002b16a753c152b0d9d33478ce2c3daddac724d0bbee8); plan-r1.md sha256 b948a92ad9550e2ea735d9462455a6135d965b3f25a0948f277d8f7a4f04b65c (105-D2, 105-P4, 105-E2); check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198 (TASK/RULES/REPORT BACK + full originals); scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54
- compatibility: backward-compatible prototype-only step; no production/build/test/#104 changes; task-start baseline a35bd10c25993937e578e981adc92c2c908fc7a4 make verify-frontend exit 0 32 passed (not full gate); cumulative a35..HEAD 9676 paths confined to .pdca/
- Git policy: local commit only after independent acceptance; no push/PR/fetch/tracking/publication without fresh approval (push needs fresh user show+approve per attestation)
- candidate (frozen): observation-step69.md sha256 d053bba690d26aa1344bb23409693b830a29b5d702c1519b3635663b11854e3d; do-report-step69.md sha256 fc5329019f822fe2ba5a3ea4db2948424293de5fdb8463b0969165615506423b; build/librepeat69.so sha256 b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987 (byte-identical to accepted Step 39 fix2 library); proto/bridge/bridge.c sha256 b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383; proto/compiler/kolt_repeat_native.py sha256 a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504; proto/host69/Program.cs sha256 1afbeba84a27556d15a519ef6f8d8c0c999f65187fcdcc285d15ed0e14673ea8 (only g1reuse delta vs accepted Step 39 probe host f1374a60… unchanged)
- evidence: logs/verify-step69.log sha256 ec91207ed85b7195d06696c3c7ec89374ba63f17a17d65d1ad8d3a5418ca9f45 (86 PASS exit 0: pins, both g1reuse traces re-parsed, IR resolve-first prologues, bridge per-entry anchors, preserved first-failed, compat recomputed); logs/run-summary.log sha256 12c4c957750ac6ce8685b5a58aacec6837abd6fccdfbf3d663b60f2c3ef8b5f6 (runner PASS failures=[]); logs/first-failed/ (pass1 identity, pass2 expectation snapshots); logs/external-checkpoint-copy-freeze-step69.log sha256 781ca2bef9b5e4dbd53560005d3f64253308fa162c97b9a37919758df4063903 (post-packet freeze disclosure: cp/cmp exit 0, binds source c53440247ceb8d69809294bacb89cf051aed0fb614853d8e82888386c4e18fa4 3411450 bytes — not a pending-packet pin, verified live at packaging)
- verdict scope requested: (1) local Step 69 verdict on 105-G1-1..3; (2) separately in the same report, if assessed, the whole-original-goal verdict as the STOP/done condition: applicable accepted evidence preserved (#104 gate + preservation per Step 68 wg104 scope, other 105-* met in checked bounds per Step 68 CHECK) AND G1 closed by this candidate. If only local scope is covered, state explicitly that a separate whole-goal CHECK (not a new numbered step) is required before STOP/done. Judge the equivalence/boundary claims transparently (observation §§1,5,9): conclusion limited to G1 considered overlaps, not general registry thread-safety or arbitrary GC orderings.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 69 candidate at N=69/r=1/n=1/3: protective evidence for 105-D2/G1 on the checked Step 39 fix2 generation-aware prototype line (library byte-identical to the accepted Step 39 fix2 library). Two g1reuse processes (seed 7 / seed 1000) run 9 pending cycles from the actual generated Kolt path in one process each; cycle 1 (generation 1, handle 0x8) is closed and released, then cycle 9 (generation 9, handle 0x48) reoccupies the same physical pool slot 0 (TOKEN_CREATE same slot pointer, natural round-robin reuse — no forced address coincidence, no freed-memory access).
- Distinction shown on the live cycle 9: current-identity admission (G1_CURRENT_ADMIT_1/2: resolve returns the slot pointer, generation query 9, ownership OPEN, child frame via current) vs old-identity refusal (G1_STALE_REFUSE_1: generation/isRetired/retiredClaim/ownershipState all -1 with no disclosure of the new operation, resolve=NULL, try/close/wait/releaseResume/tokenRelease refused, generated resume/ack return INT_MIN via stage=13 before ownership/frame access). Ordering in the logs is strict: ADMIT_1 < first stage=13 < REFUSE_1 < ADMIT_2 < HAMMER < SEQ_RESUMED(9) < POSTCOMPLETE < CLEANUP(9); stage=13 traces 622 per process.
- No-effect / no-substitution: the live operation's claim/outcome/acked/done/resume_count, frame done flags, Task status, live/active bridge counts and current generation query are verified unchanged after the stale station, after a second-thread hammer (300 iterations x 12 stale presentations while pending, all refused, joined), and at the post-completion station (liveTokens still 1, stale release/close refused). Every bridge entry revalidates the presented generation per call; generated entries resolve first (lowered IR lines 218/259) — the candidate's equivalence justification (observation §5) is that a rejected entry never receives the slot pointer, so it cannot alter the observable lifecycle; judge that justification on the same executable protocol, not on a separate model.
- Exactly one outcome, exactly one cleanup, bound to the same checked operation: ack(current) -> gate -> SEQ_RESUMED cycle=9 (pool continuation, origin=1, claim=1, resume_count=1, result 50 / 1043, exactly one TASK_RESULT_EXTRACT for the cycle-9 handle) -> G1_STALE_POSTCOMPLETE -> SEQ_CLEANUP (destroys=2, tokenRelease 1/0, handle second release 0, live/active 0). Bridge per-cycle deltas are asserted inside the host and re-parsed by runner/verifier.
- Not claimed anywhere in the candidate: general thread-safety of the bridge registries (including unlocked generation read paths under concurrent release/create), concurrent ABA under racing live entries at resolve, arbitrary forced-GC placements, pointer-form internal protocol after a successful resolve as an external boundary, all-8-slots-live behaviour, production readiness. Conclusion is limited to G1 in the considered overlaps (observation §9); G2-G7 from Step 68 are not re-judged here. STOP/done is NOT established by the local candidate — it requires the explicit independent whole-goal PASS described in the brief.
- Executor verification reported: runner exit 0 failures=[] (g1reuse x2, after result42 claim=1, obtain, 2 binding probes exit 1 without output); verify69 86/86 PASS exit 0 (re-parses persisted logs only, prototype not rerun; first-failed attempts preserved in logs/first-failed/, library sha unchanged between attempts); compat PASS backward-compatible confined to .pdca/.
- Freeze-log disclosure (verified at packaging): logs/external-checkpoint-copy-freeze-step69.log sha256 781ca2bef9b5e4dbd53560005d3f64253308fa162c97b9a37919758df4063903 was necessarily written after the pending packet and is not a packet pin; all pending-packet pins were verified live against the attested freeze pair before assembling this receipt (make_ready69.py holds on any mismatch). This receipt's builder make_ready69.py is post-packet packaging; candidate, status and counters unchanged by packaging.

<!-- end CHECK handoff -->
