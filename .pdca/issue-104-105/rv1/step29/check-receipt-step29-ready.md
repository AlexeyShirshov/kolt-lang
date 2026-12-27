# CHECK receipt — Step 29 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=29/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-29 freeze checkpoint pair (N=29/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: d5a3e50faaa98383b6d80bd63bd9fc0aa73673f8e1371e015c05ac977d17ecca (identical on both copies, primary-computed)
- cmp exit 0; sizes 1220010/1220010; mtimes 2026-12-27 23:57:22 +0500 / 23:57:22 +0500.
- Git: ahead 1 (step-28 local commit 59a5adef5, not pushed); only status file modified-uncommitted; no step-29 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to d5a3e50f…7d17ecca, superseding dc50e015… pair.

Proceed with independent CHECK of the frozen step-29 candidate (mandatory cross-thread migration of the SAME coroutine: suspended on thread A, resumed on thread B while A remained alive, actual OS TIDs observed inside the coroutine before/after await, result 7 + 35 = 42 produced on B; artifact checks 149/149 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 29 boundary (complete, verbatim)

# PLAN — открыть шаг 29: подтвердить миграцию той же Kolt-корутины A→B

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и все исходные критерии #105 сохраняются.

**Принятая опора.** Шаг 28 закрыт (`N=28/r=1/n=2/3`), чистый локальный HEAD `59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04`. Принят pending `await` с прогрессом loop и прямым resume после подтверждённого yield. Отличающийся TID CLR continuation и результат `42` **не являются доказательством миграции**. Шаг 28 не переоткрывать.

## Результат и приёмка шага 29

**Один воспроизводимый сценарий обязательной миграции #105:** фактическая Kolt-корутина приостанавливается на OS-потоке A, а после подтверждения suspension **та же корутина** возобновляется на отличном OS-потоке B, пока A остаётся жив. Проверяется успешный порядок completion после подтверждённого yield.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-MIGRATION-1` — из `105-M1`, `105-D3` | Реальный `Task<int>` принудительно остаётся pending при входе в `await` на A. Completion разрешается только после подтверждения нативным вызывающим, что корутина уступила управление. Resume намеренно происходит на отличном B, пока A жив. | Зафиксированные во время запуска состояние Task, acknowledgement, разрешение completion и свидетельство жизни A во время resume отличают этот сценарий от fast path, случайной смены потока и запуска B после выхода A. |
| `105-MIGRATION-2` — из `105-M1`, `105-D3` | Внутри **той же сгенерированной корутины**, непосредственно до и после `await`, записаны фактические OS TIDs и подтверждено их различие. Обе записи связаны с одним coroutine ID и той же frame. | Нативные события до suspension и после входа в продолжение отличают миграцию от callback на B с resume на A. Символических меток A/B, managed thread IDs или TID одного trampoline недостаточно. |
| `105-MIGRATION-3` — из `105-M2`, `105-D3`, `105-E1` | Продолжение на B использует сохранённое до suspension значение из `seed=7` и результат **того же** Task `35`, доставляя нативному вызывающему ровно один результат `42`. | Generated IR и события исполнения связывают исходный Kolt, данные до и после `await` и терминальный результат. Они отличают сохранность состояния от вычисления в хосте, managed adapter или другой корутине. |
| `105-MIGRATION-4` — из `105-M2`, `105-P3..4`, `105-D1` | В проверенном сценарии владение приостановленной frame передаётся синхронизированно: нет concurrent resume/destroy, cleanup однократен. Указано, как исключены или защищены ссылки в стек A и thread-affine ресурсы. Resume идёт напрямую через managed Task continuation → native C ABI trampoline с opaque token, без libuv wakeup для этого await, выделенного ожидающего потока или Kolt scheduler. Loop-affine работа остаётся на владельце loop. | События и артефакты связывают публикацию исхода, token, передачу владения, resume и освобождение. Описание времени жизни показывает границы проверенного сценария, не заявляя общей безопасности при гонках. |

DO выбирает способ организовать A и B; CHECK — доказательство. `ConfigureAwait(false)` сам по себе не гарантирует миграцию. Рецепт фиксирует фактические команды, версии, target и exit codes. Сохранить Task-only и отдельно принятый completed fast path без принудительной миграции; переключение не становится обязательным для каждого await.

**Не засчитываются этим шагом:** раннее и inline completion, гонки completion/cancellation/release/destroy, ошибки, отмена, GC-стресс, измерения и смешанный синхронный прототип. Полный #105 остаётся открытым.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET-инструментарий и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=28 → N=29` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 29 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 29 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 29): .pdca/issue-104-105/rv1/step29/.
- Counters (from status): N=29, r=1, n=1/3; contract rv1. Step 28 closed N=28/r=1/n=2/3 @59a5adef5 preserved (accepted pending await + loop dispatch slice incl. corrective fix 1 and regression receipt; differing continuation TID and result 42 explicitly NOT migration proof; #105 whole NOT accepted, campaign not done); outgoing Step 28 writer ses_d4745dc82ffepUc9HpVyMiTQq8 idle/manual, no live handles. Step 29 opened by fresh sole writer ses_d472816d7ffepQvHIakTtVHwiV against primary-attested boundary pair sha256 dc50e015b85bd5f6b6ac0abb5d091f8a5ae3efcf04a02da9a501a7ac985ce572 (cmp exit 0, 1193952/1193952). Defect history for Step 29: none (no prior CHECK/fix/recurrence); campaign history preserved (incl. step28-pending-loop-dispatch-absent fixed at Step 28 n=2, not reproduced).
- Form/scope: pdca-incremental campaign, Step 29 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE forced successful migration from actual Kolt source (105-MIGRATION-1..4): the same generated Kolt coroutine suspends on actual OS thread A with a real pending CLR Task, completion held until the native caller confirms the suspended state, the same frame resumes exactly once on distinct actual OS thread B while A remains alive; actual OS TIDs recorded inside the same generated coroutine immediately before suspension and immediately after entering the continuation, correlated by one coroutine/frame identity (a distinct continuation callback/TID alone is failure and earns no credit); seed=7, same Task result=35, native caller receives exactly 42; direct managed Task continuation to native C ABI trampoline with opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler for this await (existing CLR threadpool worker running the registered continuation is the delivery thread; loop-affine work stays on the loop owner); exactly one claim/resume, no concurrent resume/destroy, retained frame/request/token through actual completion and exactly-once cleanup, A-stack/thread-affine pointers excluded or protected explicitly. Task-only and completed fast-path controls kept separate with no migration credit. Early/inline completion, races/cancellation/GC-stress/measurements not in scope and not claimed. Full #105 remains open; no pre-created Task, no CLR-only demonstration, no Step-15 native-hook substitution. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-MIGRATION-1..4, from 105-M1, 105-M2, 105-D3, 105-D1, 105-E1, 105-P3..4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_migration_native.py` (successor of accepted Step 28 compiler, preserved) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/Step24 assemblies). (2) Step-29 lowering adds exactly two bridge calls inside @readValue.coro: kolt_clr_coro_probe_before(token) between register_continuation and coro.suspend in the pending branch, and kolt_clr_coro_probe_after(token) as the first action of resume.after_suspend before result extraction; both survive legacy-PM lowering (lowered-probes-survive) and are absent from obtainTask and from the completed branch. (3) Host: supervisor main thread spawns and joins a dedicated non-pool Thread 'loop-owner-A'; on A the generated coroutine creates the pending task inside the generated call (invocations 0 before, 1 inside, completed=False, single is_completed query), registers the CLR continuation on the opaque token, probe_before records gettid()==A with the child frame pointer stored by the coroutine at coro.begin, suspends/returns not-done handles; A prints yield observed/ack and executes 3 unrelated loop dispatches while Pending/tokenDone=0/claim=0, only then Reader.CompletePending(35). (4) Fixture TCS uses RunContinuationsAsynchronously and the continuation is registered on TaskScheduler.Default ExecuteSynchronously, so completion cannot run it inline on A (Context7 /dotnet/docs consulted before the code); the CLR continuation on an existing threadpool worker B records Thread A IsAlive, then directly calls exported kolt_resume_token(token): claim 0->1, coro.resume(child) whose first action probe_after records gettid()==B != A, the same token and the same child frame pointer, with /proc/<pid>/task/<A> present at that instant (a_alive=1, distinct=1); resume extracts 35 from the same rooted handle, adds frame-reloaded seed, stores 42; parent resumes, trampoline returns single 42; reprobe on A refused stage 9, claim stays 1. Five migration runs (seed 7 x3, seed 0, seed 10) all exit 0 with beforeTid==aTid, afterTid==continuation osTid, distinct, seqs 1/1, aAliveAtAfter=1. (5) Lifetime/ownership: frame heap coro-alloc, token heap calloc, rooted GCHandle Normal until extraction in resume; generated release exactly once (probe second=0 Missing); destroys exactly once on A after signaled outcome with guarded repeats; token release on A exactly once (1 then 0); continuation captures only opaque token pointer + handle/taskId values, no A-stack or loop-affine pointers; loop-affine ack/dispatch/gate/destroys/token-release/reprobe all on A; no libuv, no dedicated waiting thread for this await, no Kolt scheduler (supervisor only joins A after the outcome; A blocks only as loop owner observing the outcome). (6) Controls earn no migration credit: fastcompleted same module result 42 with claim=0/register=0 and zero CORO_PROBE lines; obtain Task-only bridges 1/0/0/0/0, pending after return+GC, zero probes. (7) Same-executable receipt: migration_predicate29.py (one predicate, no mode flag) applied unchanged to traces — migration x5 exit 0 PASS, fastcompleted/obtain/nocall exit 1 FAIL 'missing required in-coroutine probes: before=0 after=0' although fastcompleted prints 42 (logs/regression-*.log + regression-migration-summary.log, argv/UTC/exits/hashes per case). (8) Body sensitivity: same argv paths/host binary/lib path, call body invocations=1/result=42 vs nocall invocations=0/result=42 no BRIDGE_ENTER (host MODE differs migration/nocall because entry ABI differs; recorded caveat as in Steps 27/28). (9) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (10) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs, codegraph for existing C# (production untouched); Steps 24-28 artifacts hash-checked unchanged. (11) First runner pass exit 1 (runner marker order only; candidate unchanged; preserved in logs/first-failed/) and first verifier passes exit 1 (verifier-only defects; preserved); final runner exit 0 failures=[] and verify 149/149 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs, no wait/poll on the Task (single query, single .Result after completed check; the outcome wait is host observation after the gate, not resume delivery).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d472816d7ffepQvHIakTtVHwiV. Independence is driver's to verify.
- Frozen candidate pins (sha256):
  - observation-step29.md sha256=68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875
  - do-report-step29.md sha256=251a63150e16caef268740cbc947ad4094eb91acd84436efc4ef81a1c83c6d63
  - run_step29.py sha256=bc261837b7a5c436439c6876f95219f31341ff91e79c88d478573e0f296c9736
  - verify_step29.py sha256=01d20f4dc74412439d65caf62c40a59b16536c0f9021f851f4fa01117467b59d
  - collect_compat29.py sha256=f32fb60b0ffd906f1f83cfdcca8b340566443a66454b13e4747ad77d7c659bce
  - migration_predicate29.py sha256=d850d31b43c026e0f686254b99c5e30827102ee3307075f6ed16e3a229742ed6
  - run_predicate_receipt29.py sha256=677b8f51261633bce0d9f8bac20f20594fe6ab199c5a0089a29f8523301923d8
  - open_status29.py sha256=38675411ab3724b2035ec1978126aec866fe838ef8c3ca64c88451d66a9efcf5
  - compiler/kolt_migration_native.py sha256=e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306
  - bridge/bridge.c sha256=522e6f079d257287025990471302d14622cad7a44e6546fb745b420b0ba9bd9d
  - host/Program.cs sha256=a204f24e839eaaefeb652c1c876f1b4867d2f69860ed7499b79942fa918eddb2
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-pending/MigrationPendingHost.csproj sha256=e0162cc86e7f4ef0eba0cdd5d1b4dfcbaee72887c7bdbe3f0db11c08355a878c
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step29Inspector.csproj sha256=4c6a207a372feed1397f0c9e89806d8fcf4594d816a8e8ba816e3c86ce76d15c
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
  - build/int-v1-lowered.ll sha256=3132a62457875fc8ee2726c9a51bbc564327050783261f1a0a997e9309fed296
  - build/int-v1.ll sha256=c25ace054fff798f70738a0a24b8b7418f56e6079304c92d1e07353b02d7841f
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=31839efc4a371521ecd42ac9525f165f6fa9661008ae30f4626a2cee83ccba86
  - build/int-v2.ll sha256=0267920b0b6a4b822bda9236c01a3c4e81ca369af07ff6bb25030bee2bcc4ab1
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libmigrationawait.so sha256=6593949f2df11e55b447c1b1658ecc922ddd6017b91e7018a15b36c295e4fa99
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/migrationawait-lowered.ll sha256=5f3fefb2374a2d8be1fcfa9a05fad6f4e10238bbac185c5f94fd462198d2e958
  - build/migrationawait.ll sha256=f536acce3b1f0561f1250e09108765f6c750c9060a764cac31c23d707db6b5f6
  - build/migrationawait.o sha256=c25617377306d289d88d94302c0bf1fa1ca26965ea16da2879c7856ca2c618f6
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=642b94a9f1a023fcfeb2b011a666e312d8c0484bf3e6b2b0d5b622a1b2d24f86
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=3cb21479153cfe4f35916c7988e27533c71d3153dded1af1cf37c8e3d26ffb1c
  - sensitivity/preserved/call/fast.o sha256=d4ce08f6034d49aff2a8f9f6891f09b77495724ddb8a4574bd5b5e41dfe8cbd9
  - sensitivity/preserved/call/libmigrationawait.so sha256=09d4eac484cd5e18cec3b0cab8b2d6ca4c1d6bf7b8088dd7fc5dac4986bf1ca4
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=4b3a1eca923d70be1333f0290e91d63f084a1d300f933490848eae5fe7887ec0
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=7edcfa296bfd525012d7859c37fd1b2bc009be60387a93b19c57f991bf2e6ae4
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libmigrationawait.so sha256=bb84b392e53ac01ca35aa05d1294ed1437af24e27652e04bae335dbc4610b117
  - logs/artifact-manifest.log sha256=8aa5e31ab5b78714e8932e31183fd2118ac1b0d00aae6b04af81ebc3d1d2aa71
  - logs/build-fixture-completed.log sha256=d9a4428924ad640a80ccdfe4ab2dfd4ffe13ccddf7180feb9eecd5f1dd836161
  - logs/build-fixture-pending.log sha256=03ad73abc57973b424dc2131428224856d9e4c742a2d34749f1f2a70888e8a80
  - logs/build-host-completed.log sha256=0489f799efd67195c7f2fd5f38b5532086d335d73180a5987bfb9a4972c40551
  - logs/build-host-pending.log sha256=5d8ccabe13d0a6ee209b70955fa6152619785445b1858152e8276fe71ea22eee
  - logs/build-inspector.log sha256=a1e219511a3405d7a0511f4f5e1d689b1ba89bef1e17b417ee375f4ba009b41b
  - logs/compat-step29.log sha256=3964312852762da37fc36bca114d45be47f991a0f9d9a250da0d523b4a2a6436
  - logs/compile-int-v1.log sha256=d39240648810aa1d8069c8976c8e2ca041da5e90a04dbed7afb39dc354a2e2d8
  - logs/compile-int-v2.log sha256=01d3221154aeaa3bd1a64a1f62bb14c6a4b5aa06d6aa207d787639a0d67abaa5
  - logs/compile-migrationawait.log sha256=4a6f889b9a56f314a1ac59c79b13d4c686e309671cfc70c80ef40351a9165f45
  - logs/compile-no-metadata.log sha256=dfaacb626b9862b762c47ee8eefe6d91bb5bc1b4b4fc4bb09cd1f9fa457dddcd
  - logs/compile-sens-call.log sha256=78bfac09e16da55a0b4789336f98fd7bbab70009bc6a627f6557290298d5acd6
  - logs/compile-sens-nocall.log sha256=4736c8c88b9b60571a374b5c656d5558c5a775812a3cf861bb3247286d7ec9e9
  - logs/compile-tampered-metadata.log sha256=6e9aa22f3de3066e8acbcb70d059cef7ccb21999bae5a7b81fef4abe433f9b36
  - logs/compile-u-await-in-return.log sha256=6c19fbb05f0749fd37857e22341a5ec46c61cc0fbdb0604918dcbbc987929f00
  - logs/compile-u-await-non-task.log sha256=66e2a0cb5c3c93b087569e065492a1320ce56aa7bacfb30c48044dae7bde799e
  - logs/compile-u-other-member.log sha256=90581bc227f50e394f084f33102d8f0688156f2d2c14eeb3f135bf9f6b858e4b
  - logs/compile-u-suspend.log sha256=cb422095c61ecec7554fc86bbf35c0473344e780cc84225675eb8abe61c38c34
  - logs/compile-u-suspending-call.log sha256=7639ff8c677ef1d70c2d89a5b056d434a6041f589b586a237921d8a8c68e8b0c
  - logs/compile-u-task-as-int.log sha256=3bbc5378e8395cdf264e0b5efc642f06fe6d67a66146e4774d2234bd4afa00ca
  - logs/compile-u-two-awaits.log sha256=f365dbdc22bd6094844808e64e697cc0a059d8d3735fd95d4f8e2efd0e02a990
  - logs/compile-u-unknown-call.log sha256=bb8f01b0ece24931af7696a7832d38b16312bd89691383979deea3c594b46d6f
  - logs/env-dotnet-version.log sha256=9027bf3198298cfb744e1805d352111972cdff7078e37a8faf9af5fc7095ca04
  - logs/env-gcc-version.log sha256=ebc0c79a7a1e6620224cab77af10ffdd07f06c6d167c770a1050b0f76b6c0ee4
  - logs/env-git-branch.log sha256=323275994d98dfbe582e76643ceaaac87b5c60ec5d442ab78e5c55422a6684f0
  - logs/env-git-head.log sha256=0c87665fc2e360fb68c449e14b6a92508ffa3ec40aad6969d523a52fc2f74754
  - logs/env-git-status.log sha256=93562027c2abf289b421968691aa2598a20644a86d6d685fb8d4fd61c583edd7
  - logs/env-git-toplevel.log sha256=7641c2612ec68825506187de6d8ed0bfbf3fbb0cfe6473aa9b897f67fcfba8ca
  - logs/env-llc-version.log sha256=9cca751b118088f7fd22b3840b3fe346a86748c8c16312a15cfd8a398cb95ae7
  - logs/env-llvm-config-version.log sha256=93c907c4701a1c3e43df739ac51ac9ce307939c4faac4c4b70d5f5d04612881e
  - logs/env-opt-version.log sha256=cebbad9bd3f39dec9e648845ca5f8fda107f2640d9a42c2572be9e3fddc7b6ef
  - logs/env-python-version.log sha256=8c8edf5bea3a89f6b73e6300dca64ea0f66bb837288eb3c246c17c7b8b89bfb3
  - logs/env-tool-identity.log sha256=83941fdb93764fc0ab5c1113e2767bf124f6e3138174a18c8a4e0fc1992c4f55
  - logs/int-summary.log sha256=27eb9bddd6e9f76eced58e12f29853e75eac7850da67d8cac5f3faf7d1b1f018
  - logs/link-int-v1.log sha256=7ce2de1c8c7ba9ac834f7dcbd03b91c29d6da72036916f818782cc1ab8890921
  - logs/link-int-v2.log sha256=074251f19050e685006aa41045aaf2121cabe444adb3b11e2fb2afb78465862d
  - logs/link-migrationawait.log sha256=2be675ad22db0b7068131b174dd492f7d7c20a6d2db7f384fd9e78e9458cbd3e
  - logs/link-sens-call.log sha256=9fabde425bbbaf7b03bf4ad99794a8bccaa6a047efd3df8f073fb7e70242f3d9
  - logs/link-sens-nocall.log sha256=78548786198231c147453a8c0417c345e702dbffb8e03705fb776a2aad620abc
  - logs/llc-int-v1.log sha256=9664f213e4b22de4a3d4664ef97b9a3ad9cd5b4240245b064dcc1fb94e2d63d3
  - logs/llc-int-v2.log sha256=c36a11590bf906b858182f1ec6d56876495c0ff52259144a4e16b2f00b04ff52
  - logs/llc-migrationawait.log sha256=5bea43569819d4e3e632a928d13ca464c9c03039c32abccfd95e7f9ca9f300bf
  - logs/llc-sens-call.log sha256=7336316b4952f81e0ce2712efc0ebf8ab5cb4191d3fb2dfd5ea4d4fa3abfa5a3
  - logs/llc-sens-nocall.log sha256=f5776f40f4f499b7cca141985388c56fa7e0eeecaad9bc9167f918251d128135
  - logs/metadata-blob-compare.log sha256=213ae5786f5f52fdbff5a1362d80e0ef47db947988ce4355cb1309c544989b20
  - logs/metadata-inspector-completed.log sha256=41f71d67c3d1fa0fe6dbc7f83ef7e61be1762498df4a48e147b614285c5779b8
  - logs/metadata-inspector-pending.log sha256=21afddfec52c02fe0c364ce089c7b08517f10626afd274f21efa7976cc3e01c2
  - logs/metadata-inspector-step24.log sha256=e7139a22de471b7ae0d7063efcba3a5929ddf78545583fa7efea8bafcd6b44d2
  - logs/migration-summary.log sha256=f339b53f65699c94825c0d6d1fdf95acf0e8289762096bfd69619d5793376c37
  - logs/nm-int-v1.log sha256=67073c406fbafd1019a0125ea33f09a5efd81728657bea539b898e86b005e09f
  - logs/nm-int-v2.log sha256=415c0502fb61ace755fcc854b1d4f808b6f3b094e7252e43c8dc0a44b0e6b631
  - logs/nm-lib-migrationawait.log sha256=3c8996278d23dfadf96f4204235d0f6b660b727796d5b054c3b7fd9b92e4081a
  - logs/nm-lib-sens-call.log sha256=381a3780185f13c1431ce7bd0569178d97f29069ef01c9635a4c2f5614bf7b6f
  - logs/nm-lib-sens-nocall.log sha256=fd42020f7fff4604b02a7a1fc6bd02e9e13e422d33cfab61dddb018824516d5a
  - logs/nm-migrationawait.log sha256=f44f33eb95c37533b89fd0dc27b34139f055cdd0c4ac87715502c779de95385f
  - logs/nm-sens-call.log sha256=daf488d5e573bda5248de5decac66c4a4c401a7240b9ecfe5fd950bb45a2082e
  - logs/nm-sens-nocall.log sha256=7f9c847bfc50a6151ce4b7fb3e3abb56cd793e750a716b2d2dc25d80182fdbf1
  - logs/objdump-migrationawait.log sha256=833f34d20ab9431252d1c927302123cec004f8180264cbfd751c8687e3ef69a2
  - logs/objdump-sens-call.log sha256=930ea7d6e1250d509387aea86f8e4ec9e2a813f8d4bb5e193c6a439a229aa142
  - logs/objdump-sens-nocall.log sha256=447dc9929e3aee18df0260bd98a726be5ecee36e758f959191e0152c49f9133b
  - logs/opt-lower-int-v1.log sha256=c90e71cd2553763b2989bbb39902ced704edfecdaeec3ef5954fcb28332fd50c
  - logs/opt-lower-int-v2.log sha256=917a5c4d1a90bf913164e8c4e03f35c0ae69d0556c3920e4e024202285e6a8af
  - logs/opt-lower-migrationawait.log sha256=cc006256e826059bdbde4bf2d456d788ee75d73d320bab463cebc31f0e6fd5e5
  - logs/opt-lower-sens-call.log sha256=bb82146cd6a49adfaa137de67617c6b6728ac9401d067539c3c4429067fd665c
  - logs/opt-lower-sens-nocall.log sha256=16d246163eb067e4b7cb10d699745bd56ec77087b403ddcbfe1540e1c242be84
  - logs/opt-verify-int-v1.log sha256=1aff3d9d18eedb2676323e09bad0ad98eb3449175352b0776c8166439acaa6c8
  - logs/opt-verify-int-v2.log sha256=75cdd890553dce60952a05f0b4f292bc244cdec5eeb15403f3572069de59a5df
  - logs/opt-verify-migrationawait-lowered.log sha256=f44444ddfdc08bddf4deb64dd3af90ee9119e520c11bb9dd9282a2a857363b01
  - logs/opt-verify-migrationawait-pre.log sha256=67b006ff3f6d53e5e0abc32b305a764729adbb8208c4a992d83f356c9d2adb70
  - logs/opt-verify-sens-call-lowered.log sha256=b972d1218c713756f437c44b19a9fe029ad751a4f600745f29cbbb5b47b708d4
  - logs/opt-verify-sens-call-pre.log sha256=c76670e875c80899bfd5f6cb920e76918f480122658cc75d15ffd8271b7c72a8
  - logs/opt-verify-sens-nocall-lowered.log sha256=bbb48ed2fc8043e148d705871d4469aca8858e0207a984c8f5be4f59e825ac94
  - logs/opt-verify-sens-nocall-pre.log sha256=b276430f601b7537cf57e031deee2e9f80881117a61c89241a2d710e024ea74c
  - logs/regression-fastcompleted-001.log sha256=e35ed0d0e41545118ea978f225c8d7c288bb5caf955200b33e2866dc41dcca9b
  - logs/regression-migration-001.log sha256=56e69c373f2ceb09b78bd06c97dca12846517ede0d5caf2b48dd3b3fa840c529
  - logs/regression-migration-002.log sha256=d1d33c07e075bfec51a26ec84d72ba68dbcedaa346b9576049b73b45a3ea13bd
  - logs/regression-migration-003.log sha256=93fc8e255de33d457efadaafc188117847e4ba758b0b7d6fd649ea9234a30d7a
  - logs/regression-migration-seed0.log sha256=3be67326c5aa3e7386ebc7b3a322ad75478e8bb875642f40149ccc6e5c7c1f12
  - logs/regression-migration-seed10.log sha256=c7fba13a0415128336b262f287a31b0e75bcd5dfdf27741b07e13456c1ea3885
  - logs/regression-migration-summary.log sha256=5a9872e97b1f955d7ef94a6459fcf6c7ac50fb8410f8111cee775a267c1220b4
  - logs/regression-obtain-001.log sha256=fa356fcced3ec4dd4cc879901be243a4193bcb6005e4232f1250e2ff21d427a0
  - logs/regression-sens-nocall.log sha256=e12e499160ff5943193aba0a8fba32ca0600453ce6dbadd5807a7a30199e659b
  - logs/run-fastcompleted-001.log sha256=c6d2ce36f3dfff9d4d0cebecd3a604d21320b7bb18f2aaaab4989f09f8d70f8a
  - logs/run-migration-001.log sha256=a0cfe9adf913b1f3088b2e13d455fcc10f6e667039ef78f7abf71abc951c6e04
  - logs/run-migration-002.log sha256=b6485956a0818b1f842ce9a6af0222de2e34c28ac2a9f6e42624c4dde8e727fb
  - logs/run-migration-003.log sha256=821b62c13cdf9691d454e7a3edb1246ae0aa790f25f5dfcdcddcbe55f5fda5a1
  - logs/run-migration-seed0.log sha256=2f61d1d446d9d3cdf90bc50e1cea8f94ac8f2a96513f5321d5bcf073115c72e0
  - logs/run-migration-seed10.log sha256=bed45a7397c27abb35d89fa48465dd979697f185116db66d7365270a8cddf12f
  - logs/run-native-int-v1-01.log sha256=93fe68ba60877c66b21f952e2024512e409fe99536b996e66d93586f0b571430
  - logs/run-native-int-v1-02.log sha256=5a506956cb0b0626065b6cb0484316d4f91ba4f3c4051ff09eed83aaee3bfaa7
  - logs/run-native-int-v2-01.log sha256=82215aec06d155fffd94e4507fa3c5b5e40964ec432d39b542fc361517a0dddc
  - logs/run-native-int-v2-02.log sha256=bce3d5c6788e4840fed93f5b639cf614cb0c47f3409e0f38103f898961c554fe
  - logs/run-obtain-001.log sha256=1f7363fdb4c3e655ce36de2908cc0e5e1631b994d81d4015741d89d7839546e7
  - logs/run-sens-call.log sha256=c775d9a6b4f4f0add75ac003772f6b74a2263c69f63e29c07ca27eed6ed31210
  - logs/run-sens-nocall.log sha256=0ec3859bb0ec62cd2b18e0f4e481f4afe50ba831fe5aad4d98616149a4fda241
  - logs/sensitivity-summary.log sha256=64be891439da1ec9a7816d01839d2a1234ec7cc6646c92eb68af5eb961c20946
  - logs/task-start-compat-step29.log sha256=923e4ea6025bc4dc8db0ddbe2eb1eac583a3c483a68ad061080398b3859dd4dc
  - logs/unsupported-summary.log sha256=e406acc72f99d30f7e2b070585763dd67e2a9fb2d095dc6821906c6e6485c4c3
  - logs/verify-run2-stdout.txt sha256=492f5a5042c26b56e27298eed3f41241eb7983ddb60f3023453326bbfaa37d53
  - logs/verify-run3-stdout.txt sha256=c6a34ee47b7c1b001e5cd34582a43a28952c2996b4d48b70c9c50798b8df560e
  - logs/verify-run4-stdout.txt sha256=5cf0ab9ec2e976271fb9140e2bde6dc7133fb82d56c592f62e40ecbd8e1b335a
  - logs/verify-step29.log sha256=49228ed9c683c8248b4931df7c034378157f04faac6c6aee0d63f15496b092b6
  - logs/first-failed/migration-summary-firstpass.log sha256=2efef6fad6dec042e7f690963a00de6d0a540218056f5b6b566414cf69f0c0db
  - logs/first-failed/run-migration-001.log sha256=decf4b7d654e89d5e386adcdb68fb03b847487f0a4be2d5747ba0fee6b467e12
  - logs/first-failed/verify-firstpass.txt sha256=a888adcfba49610e80e9fdbc8b8cc83f93723a0befbb0c3a87069496b89852f0
  - logs/first-failed/verify-run3.txt sha256=c6a34ee47b7c1b001e5cd34582a43a28952c2996b4d48b70c9c50798b8df560e
- Evidence pointers (full logs under evidence root):
  - observation-step29.md — route (supervisor/A/probe_before/suspend/yield-ack/loop/gate/continuation B/probe_after/resume/42/cleanup on A), determinism argument for B!=A, frame/token correlation, lifetime and A-stack exclusions, fastcompleted/obtain/sensitivity controls, same-executable predicate receipt, preserved first failures, limits/non-claims.
  - logs/run-migration-001..003.log, logs/run-migration-seed0.log, logs/run-migration-seed10.log + logs/migration-summary.log — canonical traces (A/B TIDs inside the coroutine, same frame/token, A alive, single 42/35/45).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/trampoline/probes, no credit).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/register/token/probes).
  - logs/regression-*.log + logs/regression-migration-summary.log + migration_predicate29.py — same-executable predicate: migration traces exit 0, control traces exit 1 on missing probes.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/migrationawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first runner/verifier failures (verifier/runner-only defects, candidate unchanged).
  - logs/verify-step29.log — 149/149 PASS; logs/compat-step29.log, logs/task-start-compat-step29.log — backward-compatible PASS.
  - do-report-step29.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the route and the migration boundary); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly one controlled ordering is proven: the fixture gate holds completion until after registration, the in-coroutine probe_before/suspend, yield acknowledgement and loop work, so early/inline completion (including completion racing the register/suspend window, where a continuation could in principle enter before the suspend point) is NOT checked and NOT claimed; races of completion/cancellation/release/destroy, failure and cancellation paths, GC stress/concurrency, and measurements are NOT asserted.
- B distinct from A rests on the observed in-coroutine OS TIDs (probe_before==A, probe_after==B, A alive at probe_after) together with construction: fixture TCS `RunContinuationsAsynchronously` plus `TaskScheduler.Default` and a dedicated non-pool loop-owner thread A; arbitrary CLR scheduler behaviour outside this checked scenario is not proven.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `migration` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main migration traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the trampoline reprobe is a diagnostic claim-guard probe after done, not a delivery mechanism; the supervisor thread only joins A after the outcome and plays no part in resume delivery. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code.

<!-- end CHECK handoff -->
