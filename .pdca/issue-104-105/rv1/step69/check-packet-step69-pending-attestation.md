# CHECK packet — Step 69 PENDING primary attestation (NOT a ready receipt)
PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.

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

mode: candidate

- Packet kind: Step 69 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD bdb5f420d051372527ac1b06c25d3a796aef533f.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 69): .pdca/issue-104-105/rv1/step69/.
- Counters (from status): N=69, r=1, n=1/3; contract rv1. Step 68 closed N=68/r=1/n=2/3 @bdb5f420d preserved (accepted local final-report scope only; whole-goal NOT accepted, sole mandatory remainder 105-D2/G1; #105 whole NOT accepted, campaign not done); outgoing Step 68 writer ses_d44cc4e7effeVK5mqLooi7F3HB idle/manual, no live handles. Step 69 opened by fresh sole writer ses_d44ba45a5ffe4uh19xQxC0EqeU against primary-attested boundary pair sha256 362bf8d6d327d31d5b6b37cda9f99feba8fcde9a4a90476ea5dcb52a09f109b8 (cmp exit 0, 3391627/3391627; mtimes 2026-12-28 11:10:05 +0500 / 11:10:10 +0500; superseding 99a2fe88 pair). Defect history for Step 69: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §7 and logs/first-failed/ (runner pass 1 raw-blob vs resolved-identity mismatch, build green runs not started; pass 2 runner ownershipActive expectation on POSTCOMPLETE, host Expects green; library sha unchanged between attempts); campaign history preserved (accepted final #105 report Step 68 incl. wg104 preservation scope; sequential retired refusal Step 39 fix1+fix2; #104 artifacts unchanged, hash-checked in runner pins and verifier §1).
- Form/scope: pdca-incremental campaign, Step 69 only, overlay pdca-dotnet (selected sections above). ONE protective-evidence scenario for 105-D2/G1 on the checked step-39 generation-aware prototype line: cycles 1..9 pending await on the actual generated Kolt path in one process per run; cycle 1 closed+released; cycle 9 (generation 9) reoccupies the same physical slot 0 (TOKEN_CREATE same pointer); while cycle 9 is live pending the closed generation-1 opaque identity is presented at current/stale/concurrent-hammer/post-completion stations; admission of the current identity is distinguished from refusal of the old before any right to access the new Task/frame/outcome; the new operation receives exactly one terminal outcome and one cleanup on the generated path. No physical-address coincidence provoked, no freed-memory access, no claim of general registry thread-safety or arbitrary GC orderings. Local Step 69 PASS permits a local commit only; STOP/done still requires an explicit independent PASS of the whole original goal (may be given in the same CHECK; a separate final CHECK gets no new step number). Full original #105 remains open until that whole-goal verdict; no production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline below (105-G1-1 from 105-D2 + whole-goal CHECK Step 68; 105-G1-2 from 105-D2/105-P4; 105-G1-3 from 105-E2 + whole-goal CHECK Step 68). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 39 fix2: compiler `proto/compiler/kolt_repeat_native.py` sha256 a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504 and bridge `proto/bridge/bridge.c` sha256 b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383 byte-identical (copies in proto/; accepted originals pinned unchanged); built library `build/librepeat69.so` sha256 b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987 byte-identical to the accepted Step 39 fix2 library `b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987`; pre-IR sha256 09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd identical to Step 39 n=2 pre-IR. Host `proto/host69/Program.cs` sha256 1afbeba84a27556d15a519ef6f8d8c0c999f65187fcdcc285d15ed0e14673ea8 is the accepted Step 39 probe host plus mode g1reuse only (patch_host69.py; original pinned f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea). Generated @kolt_resume_token/@kolt_token_ack_yield resolve the opaque handle FIRST (lowered IR lines 218/259; stale block traces stage=13 and returns INT_MIN before ownership/frame access — verifier IR checks); every bridge host entry revalidates generation per call before dereference/state change (resolve/live_for_presented, generation_of mismatch -1, is_retired, retired_claim, ownership try/close/wait/release/state, token_release, getters — verifier anchors). (2) Same slot / closed-prev vs live-new (105-G1-1): TOKEN_CREATE gen1 and gen9 share one slot pointer, slot 0, handles 0x8->0x48 (natural round-robin, no forced coincidence); cycle 1 completed+released (SEQ_CLEANUP cycle=1 destroys=2 tokenRelease=1/0); at cycle 9 live pending: G1_CURRENT_ADMIT_1 (resolve=current slot ptr, genQuery=9, ownershipState=OPEN, isRetired=0, child via current == yield child) then G1_STALE_REFUSE_1 (gen/isRetired/retiredClaim/ownershipState=-1, resolve=NULL, try/close/wait/tokenRelease/resume/ack all refused, stage=13 trace ordered between ADMIT_1 and REFUSE_1) then G1_CURRENT_ADMIT_2 (same resolved pointer, genQuery=9). Two different processes (seed 7, seed 1000) exit 0. (3) No effect / no substitution at subsequent access (105-G1-2): after every stale station the live operation is verified untouched (claim/outcome/acked/done/resume_count=0, frames not done, WaitingForActivation, liveTokens=1, ownershipActive=1, genQuery(current)=9); G1_HAMMER presents the stale identity from a second OS thread 300x12 times while cycle 9 is pending (all 3600 presentations refused, joined=True, other tid) with the operation untouched after join; G1_STALE_POSTCOMPLETE refuses stale again after the single outcome before cleanup (liveTokens=1). Equivalence justification in observation §5: the rejected entry never receives the slot pointer (resolve-first IR + per-entry revalidation on the same executable protocol, not a separate model). (4) Exactly one outcome + one cleanup on the actual generated path (105-G1-3): ack(current) -> gate CompletePending(35) ret=1 -> SEQ_RESUMED cycle=9 (pool continuation, origin=1, claim=1, resume_count=1, result seed+35 = 50 / 1043, exactly one TASK_RESULT_EXTRACT for the cycle-9 handle) -> POSTCOMPLETE (liveTokens=1) -> SEQ_CLEANUP cycle=9 (destroys=2, tokenRelease 1/0, handleSecondRelease=0, live/active=0); bridge deltas per cycle asserted inside the host (CHECK_FAIL-free) and re-parsed by runner/verifier; stage=13 traces 622 per process (2+600+2+18 decomposition in observation §3). (5) Controls earn no G1 credit by themselves: after seed7 (result 42 claim=1) and obtain Task-only on the same library; 2 binding probes exit 1 without output. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Context7 not needed (no new .NET APIs beyond accepted host); production C# untouched and not the route. (7) Preserved DO dev iterations before freeze: logs/first-failed/ (runner pass 1 raw-blob identity — resolved TypeRef identity matches descriptor, raw coded byte assembly-local; pass 2 POSTCOMPLETE ownershipActive expectation 1 vs actual 0=DONE, host green); library sha unchanged across attempts; final verify 86/86 PASS (logs/verify-step69.log sha256 ec91207ed85b7195d06696c3c7ec89374ba63f17a17d65d1ad8d3a5418ca9f45), compat + task-start-compat PASS backward-compatible confined to .pdca/ (9676 cumulative paths).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch; no done declaration.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d44ba45a5ffe4uh19xQxC0EqeU. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - build/capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/librepeat69.so sha256=b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987
  - build/metadata-descriptor-TAMPERED.json sha256=7e0431f04c426a90c3f406c6e02194089fa770e6dc368d89dea8ed86589006c3
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=23186ab1ef6bb8d78edc077dd4f1c45bebabe41449b2de353bcdc12650c93a2a
  - build/migrationawait.ll sha256=09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd
  - build/migrationawait.o sha256=cf0c5b912cb1b397675f5a9ab7958eb107c7b60a364a8ef916aef2f8a6f7af0c
  - build_packet69.py sha256=b6301a4b47dc8ec1230ebd0bd83a55f962bf274f035a9fd045f89af4ed474606
  - collect_compat69.py sha256=6a418817255e43a1ede9e876c73440be7f37ce9ee5042d28a9f8d6df032bcaae
  - copy_checkpoint_freeze69.py sha256=c83f1bf58c46be6931760b6e0a4427d2f939f32a7161a38f6feaaad361cf1d92
  - do-report-step69.md sha256=fc5329019f822fe2ba5a3ea4db2948424293de5fdb8463b0969165615506423b
  - freeze_status69.py sha256=bb0e577bcd8b4747cca37772c5908002444976f7b8e185c37dcca314729ef46e
  - logs/artifact-manifest.log sha256=b474ecc40194d24be5c7a8e4272529435b588771a59adb5976e6274a5a4f632b
  - logs/build-fixture-cancel.log sha256=1f7fb89ab97627620496995e3f15f2fe9c113138c54274d943d782e4acc23c3d
  - logs/build-host69.log sha256=48809aa94de8f9b711d0e6f014c9cd99853ff618c57c2337c04a2e7ce116ef2a
  - logs/build-inspector.log sha256=5f448a7241b86b250be1fe77ffb95d2d2f3006faea0a561e019d059321c7cd61
  - logs/compat-step69.log sha256=31cb24a49948f8bee9d284a761de1f5fd4f63c6024e20225bd01415c030df1bc
  - logs/compile-migrationawait.log sha256=74a83f6b7ba2b27223544c5ba40547bab2a3f392e11c2671ad2628f3e3fbf8b6
  - logs/compile-no-metadata.log sha256=830723c03f34256c1c6f499dadd4556c161231486531acd3be8868566e296ec2
  - logs/compile-tampered-metadata.log sha256=1df0d6bad336d7c94b51ca9c2cc118d5fee9dd54c7f6e3c58498f29ff97043ba
  - logs/env-dotnet-version.log sha256=cddabf2be8e6b257962afcf3e67cb3cf8b46e55b8ed0b534ef68906c2e71a3e2
  - logs/env-gcc-version.log sha256=45459b607234e7f56feaff553c7b259c19a4694759f52e84ec8a7eff4effddc3
  - logs/env-git-branch.log sha256=1fdaa59a462ddb0bff5dc035527bff33d930e4215850aee15607bf450a38733f
  - logs/env-git-head.log sha256=cea1b5578678a97c47346b87bd1d290a3d225f79a2326885fa5b16d64b5e5f45
  - logs/env-git-toplevel.log sha256=ddbb56101c54790e5c09435f8753a106bd289690df2ffc14da61037ecb7c3747
  - logs/env-llc-version.log sha256=81cb85b2088f8caff3dab0fbbeb1f2cf7a385fb9a61a066dd06cc251ad85cbfe
  - logs/env-llvm-config-version.log sha256=88752bb5fb8a1beae47cb3ee9776253e7a1bf07aebfe46a12d70aa0e28c71f0c
  - logs/env-opt-version.log sha256=4346df5eeb7b474ec2b3ce8f6d16ec82930b3720e090ee7d21c1b4aa7e35aa2b
  - logs/env-python-version.log sha256=5d315bcf4bba1c6c23dbbc38cd6b7175cc578b6878a29b3f041526726fa66d7f
  - logs/env-tool-identity.log sha256=6405a55b8258dcbdde461c88c6c4ba67b191f7bcadb23887cd389ff0a2642a0f
  - logs/first-failed/artifact-manifest.log sha256=a96dda31db7d031b8a08a616b7c8b7c293729e144d6dc1e8fa83f52076e1c5d3
  - logs/first-failed/build-fixture-cancel.log sha256=b34da9e9704473189493572e8f02dc4eafdb5870706f7cbb8c491380726ce62f
  - logs/first-failed/build-host69.log sha256=152388f6cccc0e1799d76a2e62d6b87a354e7110a61eb995e3c9e7eb82bdbc2c
  - logs/first-failed/build-inspector.log sha256=8a369c99b9861e57c10430386df2af2bb9d10178f01c22f290a81fb26b39261e
  - logs/first-failed/compile-migrationawait.log sha256=2406082de59256bc1527665696d3cd441c6eea130c1ffd7d754d484c56118826
  - logs/first-failed/env-dotnet-version.log sha256=d02dcba256653f75f84ab33f3c84dfd5c96ec004ce25cbcda922b7b153385827
  - logs/first-failed/env-gcc-version.log sha256=d9be303b241f856ae6d05d49ab8dd473e02cb1635ef38ab7f07472f70c02ce5d
  - logs/first-failed/env-git-branch.log sha256=376f9ef9165e0edee20b072513c60e4e989ade2a1726d8c4ce8167853c68428d
  - logs/first-failed/env-git-head.log sha256=9b7858091ad25864b29b8e5db0316009ce3d4e07e086376fe2332679d31ec9f0
  - logs/first-failed/env-git-toplevel.log sha256=26147f87215645e62046d0c10a55a75f165e3a75c0cc3b3ccff525fea45d2090
  - logs/first-failed/env-llc-version.log sha256=b73d7405909a055afd23c298cde63fe7971ec800865e5bd2c33f09589c54441e
  - logs/first-failed/env-llvm-config-version.log sha256=60588bc04d8c2ebd3601ab41b4eda4cfd90808a06d0677994dd62adf055f644f
  - logs/first-failed/env-opt-version.log sha256=e3b424b3ded7f83b1341a38b57fbad30d1990172295ccfbdcaa041c056524404
  - logs/first-failed/env-python-version.log sha256=161be8cdf47f3ad3955111acd4c35b7f2c4ad2091e8d6465db6eaa2a7dc92493
  - logs/first-failed/env-tool-identity.log sha256=5792e914db9b1f93e34f606838ddd50c6d785422083c1ad53c6d1a24aa9e6374
  - logs/first-failed/identity-pins.log sha256=4816b5cf52c2cac3b76e565661b3aa220bc8965c630c4a798d9c9eca29721794
  - logs/first-failed/link-lib.log sha256=33163729e40e063e04e380fd78013657e580b43c504e70518e8aa77b2d92dd64
  - logs/first-failed/llc.log sha256=a91c474d3a26e8f37eebebf475b0c4a82f6b5a9297ece06c57973a6e73090189
  - logs/first-failed/metadata-blob-compare.log sha256=0726b987681ef317c04fd271f6a7a98fe1c59a1217c20de7d54a0cbc7b35ce57
  - logs/first-failed/metadata-inspector-cancel.log sha256=53f097422a225c949b31a67335b229ab73ed38cb46e462ec430086e71a871ae5
  - logs/first-failed/nm-lib.log sha256=2773cb981d6aacf1a97893a432e20b451789873621fcc657693cfa2b8fa977fc
  - logs/first-failed/nm-obj.log sha256=c719aa32050a25a6b7ebcf5a827106054dd1da134a8fdb14a7f7961c1263bc79
  - logs/first-failed/opt-lower.log sha256=edd56e04a411be7497c4859913717ccc145fbfa8d4bcfe78c57253ffd93e479e
  - logs/first-failed/opt-verify-lowered.log sha256=710f9ea362d9e0e4e183ac1a55f17009b9e0d73b1f06cd1e2de28965138da594
  - logs/first-failed/opt-verify-pre.log sha256=7cbd1690b91802be8094606ec1ba330e1994ed25e487259501a2f586bed3ce44
  - logs/first-failed/run-g1reuse-seed1000.log sha256=2a3e70decb9614f774c83042a20c49f8fc5e724ecfc944e46a02aec9d73a877a
  - logs/first-failed/run-g1reuse-seed7.log sha256=43318cfbef0cdbdefd58d286ac1be967ddf1515afdf30b29b54a845d91c6b023
  - logs/first-failed/run-summary.log sha256=d55aae6fd2c8d9d739d30eaadf2bcba9985fe14b0675497fb194567f2efb204d
  - logs/first-failed/scaffold69-identity.log sha256=332f795e4f1886db94bf75c937f1701c6439a9be0c6b41ac06a1d091389ec20f
  - logs/identity-pins.log sha256=f6569e7e0d9d6b429315e6f84e6cda57782ca8ef6e7f9b24865aa68e5b43b4ce
  - logs/link-lib.log sha256=7f3a874f861f44be04b3a7f66680a6720cfcf9fab861449407e2c04061b9599b
  - logs/llc.log sha256=7ce0bacb2c45e032733554fef25cb62248c74eb9e6658182d4940f9bc31daa2f
  - logs/metadata-blob-compare.log sha256=05e2c81bda183014d2a291f1718fff1f6e1f44816c4b9895c5c4a8a8a0df550e
  - logs/metadata-inspector-cancel.log sha256=f3b1fcfeb40c79afa1937a34c35e19ae5f0facf2946cb55374f840c1fbd925f0
  - logs/nm-lib.log sha256=89d03fa47fb5e6308d4b7d3cc2ee04a06a7493d0240f299bd7b549b311ed4ec0
  - logs/nm-obj.log sha256=0c484535d21850d12e111785043055be2931c5356380b6dd862839f625bcf6ed
  - logs/opt-lower.log sha256=3330a0fc5c0d561ac22ea7c69c83081a67f5ef68a24b9c3600de9edb2f060958
  - logs/opt-verify-lowered.log sha256=6fb0306a00a6209e6739479962f33f285af011dccbf0636b8d551645158775aa
  - logs/opt-verify-pre.log sha256=02bd794e67e0c74db38dfcee2b0118caec0222d1b5254916bd3c7e8d7d837521
  - logs/run-after-seed7.log sha256=f4871653c9229fef07920a288ed3a8943052839af70778f7b5c96b3d3b3aff5d
  - logs/run-g1reuse-seed1000.log sha256=6db6803677bf36c544f7ee3aa0d9cdcd60ee68178dfddf36ed25bd145935e977
  - logs/run-g1reuse-seed7.log sha256=8435e26ca69fa4cd2912f7b4e6f970584dddbc6c5d6071699d5f6520fc0f2ef9
  - logs/run-obtain.log sha256=22e0a5e5db98f2e78b8ac2ccceac7ef6153d6a1f1ae15a3cc78c5095e0b38a66
  - logs/run-summary.log sha256=12c4c957750ac6ce8685b5a58aacec6837abd6fccdfbf3d663b60f2c3ef8b5f6
  - logs/scaffold69-identity.log sha256=332f795e4f1886db94bf75c937f1701c6439a9be0c6b41ac06a1d091389ec20f
  - logs/task-start-compat-step69.log sha256=dd403a2428346d93578f8ea53630d52193f8f97f0263f7605b90f5f30544d7ac
  - logs/unsupported-summary.log sha256=61a10af4ae783cb3a6ba46c58e6d7bfed6d5a5fd9e55c69a050e6a9ee8defdf5
  - logs/verify-step69.log sha256=ec91207ed85b7195d06696c3c7ec89374ba63f17a17d65d1ad8d3a5418ca9f45
  - observation-step69.md sha256=d053bba690d26aa1344bb23409693b830a29b5d702c1519b3635663b11854e3d
  - open_status69.py sha256=b38a10675d8a2a0734bf9ab3814e1d4c49866e20f3cf38fd7987635ffde1c74b
  - patch_host69.py sha256=706dad61d386aceac2d475ffc95723f0c99833986030ff76bdeeb51b55fd907c
  - proto/bridge/bridge.c sha256=b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383
  - proto/compiler/kolt_repeat_native.py sha256=a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504
  - proto/fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - proto/fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - proto/host69/ProbeHost.csproj sha256=229b3efd66d4b9b93ab2e3ea90a27effdf3619379777eac3b1d8429fe6a9db58
  - proto/host69/Program.cs sha256=1afbeba84a27556d15a519ef6f8d8c0c999f65187fcdcc285d15ed0e14673ea8
  - proto/inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - proto/inspector/Step39Inspector.csproj sha256=96e1f7e25e89d89aa6d671c49658eb6b8f6dc6558758637d0f94525f536c465c
  - proto/samples/migrationawait.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - run_step69.py sha256=e2ce73b366a02aa041454baf43d27c9b50fe237b03896d32d28efd62ddbeebea
  - scaffold69.py sha256=37b1cb9cb9d6a97cb72f27e2efa715b008a31ae7540143fafbae15f2b88472f4
  - verify69.py sha256=a980087e7318eb256329cf544aee43604f6b3c9722186a04ae6fcab929a66f43
- Evidence pointers (full logs under evidence root):
  - observation-step69.md — unchanged Step 39 fix2 protocol/boundary analysis, g1reuse scenario, G1-1/G1-2/G1-3 mapping with equivalence justification, preserved dev iterations and explicit non-claims (general thread-safety, arbitrary GC orderings, pointer-form post-resolve boundary).
  - do-report-step69.md sha256 fc5329019f822fe2ba5a3ea4db2948424293de5fdb8463b0969165615506423b — DO summary of runs and non-claims.
  - logs/run-g1reuse-seed7.log, logs/run-g1reuse-seed1000.log — credited traces (TOKEN_CREATE gen1/gen9 same slot -> SEQ_YIELD(9) -> G1_CURRENT_ADMIT_1 -> stage=13 -> G1_STALE_REFUSE_1 -> G1_CURRENT_ADMIT_2 -> G1_HAMMER 300x12 -> ack -> gate -> SEQ_RESUMED(9) result 50/1043 origin=1 -> G1_STALE_POSTCOMPLETE -> SEQ_CLEANUP(9) destroys=2 tokenRelease=1/0 -> RESULT mode=g1reuse cycles=9).
  - logs/run-after-seed7.log, logs/run-obtain.log — canonical controls on the same library (no G1 credit).
  - logs/run-summary.log sha256 12c4c957750ac6ce8685b5a58aacec6837abd6fccdfbf3d663b60f2c3ef8b5f6 — runner summary rows + library/bridge/compiler/host sha256.
  - logs/compile-*.log, opt-verify-*.log, opt-lower.log, llc.log, nm-*.log, link-lib.log — argv/exit per build stage; logs/unsupported-summary.log — 2 binding rejections.
  - logs/scaffold69-identity.log, logs/identity-pins.log, logs/metadata-blob-compare.log, logs/env-tool-identity.log — copy identity, pins, resolved-identity compare, pinned tools.
  - logs/first-failed/ — preserved runner pass 1 (identity) and pass 2 (expectation) snapshots.
  - logs/verify-step69.log — 86/86 PASS; logs/compat-step69.log, logs/task-start-compat-step69.log — backward-compatible PASS.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
