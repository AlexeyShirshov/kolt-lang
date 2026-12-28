# CHECK receipt — Step 62 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=62/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-62 freeze checkpoint pair (N=62/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: fa0b9066f92f3ae9718f06c2f51b191da8b6430a073c278b757294af61cccc02 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3016533/3016533; mtimes 2026-12-28 09:27:52 +0500 / 09:27:52 +0500.
- Git: ahead 31 (steps 31–61 local commits, not pushed); only status file modified-uncommitted; no step-62 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to fa0b9066…61cccc02, superseding 00f87273… pair.

Proceed with independent CHECK of the frozen step-62 candidate (early fault ordering: fault published after ramp return but before acknowledgement; after ack the same frame resumed exactly once; the throwing-Message diagnostic did not substitute the terminal fault; executor checks 137/137 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 62 boundary (complete, verbatim)

# PLAN — открыть шаг 62: доставить async fault, опубликованный до yield acknowledgement

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 61 закрыт (`N=61/r=1/n=1/3`), чистый HEAD `a90f00a8a4f7ec7b0d023e2de2de2d1dc3baf605841`. Шаг 61 подтвердил async `Faulted` с бросающим `Message` в порядке `after`; шаг 56 подтвердил раннюю публикацию для успешных исходов, но не доставку fault. Обязательная миграция A→B остаётся принята в сценарии шага 29 с completion после подтверждённого yield и не переносится на `before` или `inline`.

## Результат и приёмка шага 62

**Один воспроизводимый async fault в порядке `before`:** реальный Task из Kolt-образца переходит в `Faulted` после возврата native ramp, но до подтверждения yield. Протокол сохраняет исход до acknowledgement, затем доставляет его через одно возобновление той же frame. Используется уже проверенный класс диагностической помехи — исключение с бросающим `Message`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-EARLY-FAULT-1` — из `105-P1..3`, `105-D1..2` | Сгенерированная Kolt-корутина ждёт реальный pending Task и уступает управление. CLR continuation того же `Faulted` Task публикует fault через native C ABI trampoline **после возврата ramp, но до yield acknowledgement**. Исход откладывается без преждевременного resume или повторного входа в frame. | События запуска связывают Task, token и frame с возвратом ramp, фактическим `Faulted`, публикацией и acknowledgement. Они отличают `before` от `after`, inline-регистрации и синтетической публикации из native host. |
| `105-EARLY-FAULT-2` — из `105-P3`, `105-E2`, `105-D2` | После acknowledgement единственный синхронизированный claim приводит к одному resume той же frame и одному терминальному native `fault` исходного Task. Проблемный `Message` либо читается под защитой, либо не используется; вторичная ошибка диагностики не подменяет исход и не пересекает C ABI. | Трасса deferred → acknowledgement → claim → resume → fault отличает доставку от потери пробуждения, ложного success или cancellation. Защищённое чтение и намеренный отказ от чтения отмечаются раздельно; во втором случае срабатывание getter не засчитывается. |
| `105-EARLY-FAULT-3` — из `105-P4`, `105-E2`, `105-D2` | Task handle, token и frame действительны до последнего использования. Cleanup однократен; использование retired token в проверенном порядке отсутствует. | События владения и освобождения относятся к той же операции и наблюдаются до выхода процесса. Рецепт фиксирует команды, версии, target и exit codes. |

DO выбирает способ управлять публикацией и диагностику, CHECK — доказательство. Сохраняются прямой CLR → native путь и запреты на libuv wakeup для await, синхронное ожидание, polling, выделенный ожидающий поток и Kolt scheduler. Шаг не засчитывает inline-fault, миграцию на fault-пути, другие accessor, concurrent ABA или новые гарантии cleanup при forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Перед переходом сверить фактический HEAD с коммитом закрытого ACT: переданный идентификатор содержит 43 hex-символа, обрезать его по предположению нельзя. После сверки outgoing ACT фиксирует **`N=61 → N=62` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 62 с `pdca-dotnet` после сверки границы.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready62.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 8da2aee1c0a9fc83d2c927c20d268e0af3c33ddd7e32e1afcba672e33d16ac60.

## Cycle brief

mode: candidate

- Packet kind: Step 62 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 62): .pdca/issue-104-105/rv1/step62/.
- Counters (from status): N=62, r=1, n=1/3; contract rv1. Step 61 closed N=61/r=1/n=1/3 @a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841 preserved (accepted async-diagnostic scope only — after confirmed yield the same Task transitioned to Faulted with a throwing Message, protected diagnostic read did not substitute the outcome, native received exactly one fault after one claim/resume, cleanup exactly once, verify 99/99; Step 61 confirmed async Faulted with throwing Message in the after ordering and Step 56 confirmed early publication for successful outcomes but not fault delivery; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 61 writer ses_d452a2c93ffe9Dbs9MXWTw0Nt2 idle/manual, no live handles. Step 62 opened by fresh sole writer ses_d451d414bffen2eUFxxDSZlJkU against primary-attested boundary pair sha256 00f8727382a15537a77ee2934f2df4e700948394499a1478b728dfc8c45cf64d (cmp exit 0, 2989218/2989218; mtimes 2026-12-28 09:21:59 +0500 / 09:22:02 +0500; superseding 144912bc pair). Defect history for Step 62: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed*/ (runner first pass exit 1 build-host-completed CS0117, fixed by COMPLETED_FIXTURE guard in host only, snapshot logs/first-failed-runner/; verifier first pass 136/137, sole failure its own first-pass preservation check, snapshot logs/first-failed/, candidate unchanged between verifier passes); campaign history preserved (accepted async-diagnostic Step 61, early-payload Step 56, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31/61 pins).
- Form/scope: pdca-incremental campaign, Step 62 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible async fault in the before ordering: the actual Kolt await suspends on the pending real Task<int> and yields control; after native ramp return but before yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; the CLR continuation of the same Faulted Task publishes fault through the native C ABI trampoline after ramp return but before yield acknowledgement, the outcome is deferred with no premature resume or frame re-entry; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame and one terminal native fault for the original Task; the problematic Message is read under protection (evidence distinguishes a protected caught Message-read failure from an intentional decision not to read it; in the latter case the getter throwing on this path is not claimed), secondary diagnostic error does not substitute the outcome or cross the C ABI; trace deferred → acknowledgement → claim → resume → fault linked to one operation; Task handle, token and frame remain valid through last use, cleanup exactly once with no retired-token use in the checked ordering; qualifications preserved: direct CLR → native path without libuv wakeup for await, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler. Credited only for this scenario: no claim for inline-fault delivery, fault-path migration, other diagnostic accessors, concurrent ABA, or new cleanup guarantees under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-EARLY-FAULT-1 from 105-P1..3/105-D1..2; 105-EARLY-FAULT-2 from 105-P3/105-E2/105-D2; 105-EARLY-FAULT-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 31/61: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Steps 31/61); generated entries, single cmpxchg claim point with outcome/ack flags, fault/success branches and stage4/stage5 deferred traces retained. Fixture `fixture-faultdiag/Reader.cs` sha256 92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a is byte-identical to accepted Step 61 (BadMessageException + FaultPendingBadMessage on the same TCS Task). Host `host/Program.cs` sha256 cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214 (derived from the accepted Step 61 host by adapt_host62.py) adds only: mode faultbefore (gate before ack, deferred observation print, ack-claim expectations origin=2, probe_after on thread A, RESULT early/deferred/continuationResult fields) plus a COMPLETED_FIXTURE guard on the gate call (dev fix, see (10)); protected Message read, plain fault and after paths unchanged. Context7 consulted before coding (/dotnet/runtime: RunContinuationsAsynchronously continuations are scheduled asynchronously, never inline on the completing thread; TrySetException transitions the underlying Task to Faulted); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_YIELD_OBSERVED Pending/outcome=0/acked=0, HOST_FAULTING_GATE_BEFORE_ACK acked=0, same handle/taskId throughout. (3) Early-fault interval (3 faultbefore runs exit 0): the SAME Task faults after ramp return (HOST_FAULT_GATE_DONE_BEFORE_ACK faultRet=1 taskStatus=Faulted acked=0), CLR_CONTINUATION_ENTER antecedentStatus=Faulted same handle/taskId/token on a pool thread (≠A, A alive), stage1→stage4 outcome=1 acked=0 claim=0 resume_count=0 (deferred without resume/re-entry), trampoline_result=DEFERRED, HOST_DEFERRED_OBSERVED_BEFORE_ACK faultExtracts=0 resultExtracts=0 bridgeFaultCode=0 bridgeIsFaulted=0, then HOST_YIELD_ACK→stage11→stage6 claim origin=2→CORO_PROBE_AFTER same frame on A (afterTid=beforeTid=A≠continuation)→TASK_FAULT_QUERY Faulted→DIAG_MESSAGE_GETTER_ATTEMPT exactly once on thread A (getter actually read after ack, not presumed; verifier binds its thread to THREAD_A_ENTER and orders it after HOST_YIELD_ACK/CORO_PROBE_AFTER and before TASK_FAULT_EXTRACT)→TASK_FAULT_EXTRACT caught-threw code 31061→handle release once→stage2/3→HOST_ACK_RETURN ack_result=-987654321→reprobe stage9 refused (same fault, claim/resume_count stay 1)→destroys once→token release 1/0→retired stage10 x2 INT_MIN→RESULT=OK mode=faultbefore result=-987654321 faultKind=2 faultCode=31061 origin=2 loopDispatched=0, stderr empty. This distinguishes before (stage4/origin2) from after (stage5/origin1) and from inline (continuation on pool thread, not inside registration), and a caught Message-read failure from not reading it (in-getter marker present exactly once, after ack). (4) Lifetimes (105-EARLY-FAULT-3): Task rooted until the single generated release after fault extraction (second host probe ret=0/Missing); diagnostic data extracted before release; token valid until release after destroys on loop owner A; destroy child/parent exactly once (repeats guarded); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); all cleanup observed before process exit. (5) Controls earn no early-fault credit: faultdiag after regression on the same library (origin=1, 31061), plain fault (31031, messageDiag=ok), after success 42/35 (faultKind=0), fastcompleted claim=0, obtain Task-only. (6) Same-executable receipt: earlyfault_predicate62.py sha256 1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c accepts faultbefore traces only under mode=faultbefore, faultdiag only under faultdiag, plain fault only under fault, after only under after; all cross-mode (incl. faultbefore↔faultdiag) and control traces rejected (5 accept / 9 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/host binary, call body (faultbefore) invocations=1 result=-987654321 faultKind=2 faultCode=31061 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/61 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 1 failures=[build-host-completed, run-fastcompleted-001] (CS0117: unguarded FaultPendingBadMessage call in shared host under COMPLETED_FIXTURE; snapshots logs/first-failed-runner/), fixed by #if COMPLETED_FIXTURE guard only (same form as Step 61 gate; fault-build behavior unchanged), final runner exit 0 failures=[] (runner sha256 12962e980fe6dd204acc5368d0b66c9e912569e17ceef06be3a9b3d0521723aa); verifier first pass 136/137 — sole failure first-verifier-pass-preserved (snapshot did not exist before that pass), snapshot logs/first-failed/verify-step62-firstpass.log, no verifier fixes needed and candidate (host/fixture/IR/logs) unchanged between verifier passes; final verify 137/137 PASS (logs/verify-step62.log; verifier sha256 b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d451d414bffen2eUFxxDSZlJkU. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat62.py sha256=42aecda359170bcedb39d51f898e56eed2daccaedc03866575e114d6563ff19e
  - adapt_host62.py sha256=31f91886ab47eb5b63f4549228bf0e6583845592ef8ce900d20a99bb79619a9d
  - adapt_predicate62.py sha256=5e2693325218a80ecf6e06b931c3bad868650b8880eaf7403941fc0bd198b24f
  - adapt_runner62.py sha256=1609a94697cfc2ead236188f97506c1d88b555e08219a731a921cf9cde0db7ad
  - adapt_verify62.py sha256=adc22c481e6b0f19243a8e0912dcdbe17cdf0e1bb62c12905076f00cc2a6918c
  - bridge/bridge.c sha256=e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5
  - build/faultawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=88575e00e725cc833f612b1efad14502b07ead3adf85b88b7570a301d11b1c04
  - build/int-v1.ll sha256=8299938ae73d7faadf5e48551e2f675d0d8fbf39cfc6b459bc2f2bcc7ff9d8bc
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=3c36b41ec0d3af7b12f06ff2a310b66b0b7624e79894dedb7df5c422d9178d2e
  - build/int-v2.ll sha256=e94599610bfade8223620550b5e4e000e64c26f40bfa3757b35eeb3e13e343c2
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libfaultawait.so sha256=e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=3ff5750fea34e53e29201549ab25b1e735fb44cebde0c6322ce7e377216b5b36
  - build/migrationawait.ll sha256=5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad
  - build/migrationawait.o sha256=da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet62.py sha256=8269840534db444569e75d1fc8d7c185040a80134e860f9dc50658bbc62e5bb0
  - collect_compat62.py sha256=ae0fc2a0580f01594cb7499803fe0489edcb6be67d8119fafb1ef6b709a98443
  - compiler/kolt_fault_native.py sha256=0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0
  - copy_checkpoint_freeze62.py sha256=3a830cb3a66bbca526dd06727002a50805f156c467d0fb8982b20a7ef31c4957
  - do-report-step62.md sha256=509b1aa691cc82f0f58ca02e9a322ba3c0006e92bc181263f6ff839577185422
  - earlyfault_predicate62.py sha256=1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c
  - fix_packet_sha62.py sha256=42411bee33694215ab8aa8ae121f2ce99b3a2b925eb643058b47058b89dff774
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-faultdiag/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-faultdiag/Reader.cs sha256=92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status62.py sha256=122fb2994c4eaae3e80df21501cdeba8bbd0dc2fb89a5ffcfa659ccc9c70f07b
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=3ef93dd368372a26ed456d8863a61f679bf3ad62787e4456613ba6275bfa9b71
  - host/Program.cs sha256=cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step62Inspector.csproj sha256=5e7796639af39478c2761c1ac842e1372f6c2e5c8d59dfcd2ab576224d030178
  - logs/artifact-manifest.log sha256=484c413d18d071187947009fe30d57f91b888cdd8c52f7ed4448ad1c13919340
  - logs/build-fixture-completed.log sha256=eb3762c076468a15a8a5162b132d1025d87218c77ba9a92558e272bf76d9dad3
  - logs/build-fixture-faultdiag.log sha256=6794c2f381b9409bcb6a43a7e8a77210299936e7c41aa488e9a5704884a6cc43
  - logs/build-fixture-pending.log sha256=0bc81940c57cd5bb454be81aa80c0796cbcfbab6c6de75bed7616b769909d2e9
  - logs/build-host-completed.log sha256=66a73272bd9d80564ad39b644cd14034cbbba06491900e94f719233d7495e1e4
  - logs/build-host-fault.log sha256=1447c3370f66d277786b51584529fdc314d22b213888a9ff98097ec03cb8924f
  - logs/build-inspector.log sha256=6b89cfe8df98167958d98fc106f6f8d9e4a3b08246f9c0c40b0126d4c4d1a426
  - logs/compat-step62.log sha256=3a77cfe4ef3239416e3ff5ffe483f335ea9623dab13775cf4d34ca87d97b5e3a
  - logs/compile-int-v1.log sha256=4cf650e27531289147306adf81b223ecd289cf533d0d14d63657c8c53b2d56e1
  - logs/compile-int-v2.log sha256=fa98ed3fcd7de9b10e5ce904303855210a25ed3eec3048435655358ded94e545
  - logs/compile-migrationawait.log sha256=ca14cf7644ee81cbf58ddb01be267bc53112a44ca98b9b281ebfe8be75e282e7
  - logs/compile-no-metadata.log sha256=04a88669e1c8ec1e4913be1f2e55221ef34d05110a64e684a6806c10570cdbb7
  - logs/compile-sens-call.log sha256=f3a7b5c2e372212dcfaf564d45e6a4293c3df189185a6bc87a7fdfc02133f75d
  - logs/compile-sens-nocall.log sha256=2c1a4b26e6d5a8eb4dcd7332a302ce710f641848d69d9d8f1f0f7a1ba417acc0
  - logs/compile-tampered-metadata.log sha256=f9c076eef1ae5bb882e04be68f310c239cc9d9ab12d13a282f92bba26d96c2bd
  - logs/compile-u-await-in-return.log sha256=4f2de666542a7238cc344a5957c06545001e5d1302ac375e4e67f7c942e1672b
  - logs/compile-u-await-non-task.log sha256=ef51dcf12e468b7ff0c23ea08585716738636ddde6a170c1a7de8cf60d8c16e4
  - logs/compile-u-other-member.log sha256=0a0b298674ad21e678ba81faedf07b554de6ff3f846146a0ca15a1b874943332
  - logs/compile-u-suspend.log sha256=c01c04d86f871839cf0c84e4e049db44f4c6f21c6986eed7929f9274d3756302
  - logs/compile-u-suspending-call.log sha256=ec3ff321e04e4ea63992e551bf60335500206f2acad09216fdc26c0462e60492
  - logs/compile-u-task-as-int.log sha256=66cdc633babb9abc4607434795d2e5736dd99fa5f3486bd3944f259403c1158f
  - logs/compile-u-two-awaits.log sha256=d703f627c2d051ae8a7b17d8e8426ed0340adb85606d01e3ca54705ea7f5cf96
  - logs/compile-u-unknown-call.log sha256=a1dd3662813dd71ccfbcef941bea60b881bf32dbfb0a459b2c4fa6fe038951cd
  - logs/env-dotnet-version.log sha256=3676630ff21581c999e4668a245581966c8779cdbcd6b0e151ae3f051a2a303d
  - logs/env-gcc-version.log sha256=50d139b9c0a6a7859a172e2ce4ef727f83297fdc6f21399edffb1ab0464dc35e
  - logs/env-git-branch.log sha256=0ab9b1251fdae41b7619c3fd3fe93927c98e32ab765b899fe9512f6c4cf3d4b9
  - logs/env-git-head.log sha256=bcbed382b03e2a4ffc7f2b07e00520c03d1ebc6ed4887d0bea29ff5e3ac62fd3
  - logs/env-git-status.log sha256=da5dc9923ad743e7e190d158a10a70bac5c1486ea53dec11626e151d7660453a
  - logs/env-git-toplevel.log sha256=9ac12848fde14a9d3e3bfe66b08d435972e743ae4b1cb49c13e6f377efc7f072
  - logs/env-llc-version.log sha256=1af7380009c430c69f0b824cac0aaf46e62449cd21dc4bec7be1a2231473d829
  - logs/env-llvm-config-version.log sha256=93c43efe4c84f299aaa00384cf03d253d77f6ba9148cb209236eee8022837818
  - logs/env-opt-version.log sha256=b3860ce043315c0dba5f41c1ce4e1e9d5d8548606307b3c74cc11a3aa3ca38fa
  - logs/env-python-version.log sha256=d9a069b9592e622651ecb7fa94bce6a2d957327a94621c56adfb1630cad13c2d
  - logs/env-tool-identity.log sha256=b845965186b38367da185363eb747c363d6fe8d4516b762af75b818de4a913e7
  - logs/fault-summary.log sha256=daebf5ba7c2a23955562d250c246663084d9e34306df4a77cf1452d11f5c95f0
  - logs/first-failed-runner/build-host-completed.log sha256=a024de2a85735fcf7f40abfe4730a89dd2e10cf525d6c39cf93d1c2bc52c69c3
  - logs/first-failed-runner/fault-summary.log sha256=d101c58e95715bf1f8365657fe34332fc4d9ddf6d504832c731846542383a3a7
  - logs/first-failed-runner/run-fastcompleted-001.log sha256=80a343e583ca47651e38cd07a40a9fb7bc2095aa338257bd2190503c8e057618
  - logs/first-failed/verify-step62-firstpass.log sha256=9be63c8790ba6758ec52be456290133ded0f1b803f16ca593691f1dd2ed21203
  - logs/int-summary.log sha256=bc9c6767d7f1c3777ae00e716ccc95aaaf06e38e39169d733f2320af91bb10ed
  - logs/link-int-v1.log sha256=f63afac0a6df4e26250b7c2de5e5cf9f2f69e482561d624ad365cbd9326e1547
  - logs/link-int-v2.log sha256=6762798edead0da4d1a18e3d48b58a2e896b2e84747c45ca9bde023835f1b4b1
  - logs/link-migrationawait.log sha256=affcb285281c66e755587112416cb8749fa87b60d0a26ad2c4c80cd99058a7c2
  - logs/link-sens-call.log sha256=d1ca400c0ac84fd1897f8a5a71cbd69da2c27c388b6d8e5d827aae9d478d0b8f
  - logs/link-sens-nocall.log sha256=fd4600bd04e858fb2a834640b894937f32bbd2d6cc0af7678adf277fb14d7301
  - logs/llc-int-v1.log sha256=71ef31fc5254393401a3d3080410585e38800d3a30d3e5f13edda88d6d20297e
  - logs/llc-int-v2.log sha256=21f966affaf7fe22be7e9b32534658b874d0ab13f2b732fa9a06d88e88277917
  - logs/llc-migrationawait.log sha256=d3f3fc054fd1e518b71bdb2efd21d4940fd5330e805adf1c79ac43fe46dcb869
  - logs/llc-sens-call.log sha256=944933e430cf48346d52bff5be4c593c6e5c42bc77a633fe1d7a2d1622274e82
  - logs/llc-sens-nocall.log sha256=5b7c1a298bdc33c046d4ddcbf538f62e86d6d2f9ce8bfdd8febe497a8e47fbc4
  - logs/metadata-blob-compare.log sha256=99d17fc88faf13384e164bac64815710d53752752fee50a23ad8a3dbb4b2eee1
  - logs/metadata-inspector-completed.log sha256=189ef28c2eaf5af635e07c41508f14ac2a000a59ec6b2929e17ffd98249657d4
  - logs/metadata-inspector-faultdiag.log sha256=07da78b63e759ed95cb3f9104616e09af7acd83562e78456138e684d9c10e19a
  - logs/metadata-inspector-pending.log sha256=a9eff538d983ae369e6a3974e3c5bc6f92133a19a52974bd3ea77d500b3c81e1
  - logs/metadata-inspector-step24.log sha256=654e0b4320e987ba08bd11d06379cb830c1328dff5a25d29eb476039bd99d641
  - logs/nm-int-v1.log sha256=a5c1039a11c447a91137e6ace7fdef366f017ca74aa4a759614675e1d6ba22ac
  - logs/nm-int-v2.log sha256=be778d2cf4b48e3d41fe023d21129692bfbd9a1762f2a9e58eaf64dea1a15dd2
  - logs/nm-lib-migrationawait.log sha256=7b05971f9102ad1c06b6143770c4ddc51ce8a5aed7fcceabb2eb631b2351ad91
  - logs/nm-lib-sens-call.log sha256=fc10e484106395c3aa6cb11bb6b97b5cdeb31d4b1c247112dcb4a68a12b5c67f
  - logs/nm-lib-sens-nocall.log sha256=5ce889fec4472bdfb1d0864a17fb2c7ba2d2f9f85a1e5da5acc0a09bcdddffda
  - logs/nm-migrationawait.log sha256=2dcd6581b4c7ed54812d8b7d56f9d40e1ec0615906aafe9f7c0e02b184989d5f
  - logs/nm-sens-call.log sha256=626bf6feef518aab2d29708ef9f318926bae9fa611e50c5d80e5962f2adbf104
  - logs/nm-sens-nocall.log sha256=fce9a136dc0751ecd34c8814fa0db7fc88701baa0362968de0a69a831e41d656
  - logs/objdump-migrationawait.log sha256=53a8821f26cbe6fe58e5942fa1940dedd2030da86d493e1fc204f22ef29ef0ad
  - logs/objdump-sens-call.log sha256=653a50130afd2c2acd7e3e8485c47110d538360b0d61b0202da125018e07310d
  - logs/objdump-sens-nocall.log sha256=05599eb4136adc1521fd4871c7e6a2f122c31d65fc0c9bce39a1d13907edacd7
  - logs/opt-lower-int-v1.log sha256=eb26eb98299fc1446cfce402af4498fed3cd6a86114cd00da8fe63338b52eba3
  - logs/opt-lower-int-v2.log sha256=fa917bb63c0ee2fecc3503264d910971c01e5cb2871e9945cfcb031ba2e64196
  - logs/opt-lower-migrationawait.log sha256=9f2bf204f36309fe9e9fce1981f8de602babe0e892499abad16350a6da64b80d
  - logs/opt-lower-sens-call.log sha256=d93851b262b4272848a64dc6a8a51c064b6bed8e1a41e84667ce7c7c5934e475
  - logs/opt-lower-sens-nocall.log sha256=7411175e3bd340d81739a6371dc2c95bae4581acac6a6621b6d29a9a13fadd8e
  - logs/opt-verify-int-v1.log sha256=e18047ea9d2621a3d4974a8c0281b34461ea11fd872b6b617c2fb0e005940b01
  - logs/opt-verify-int-v2.log sha256=57516fcb3ca28e35e869be0700df7feb03642419ea9bfd7135bdd60a66adb758
  - logs/opt-verify-migrationawait-lowered.log sha256=d57f45d6ef159a82814e1e9b706505459a65a84a35cae5a652ecfd2f65a7c496
  - logs/opt-verify-migrationawait-pre.log sha256=9addc86ad5fe7ac6065f5ff23b61927616400846ada8480ea50f161d900b18c9
  - logs/opt-verify-sens-call-lowered.log sha256=3f639bba2f769ffdccdf073ecc04115671ef200fecd2bd8221be5aefb363eb4f
  - logs/opt-verify-sens-call-pre.log sha256=0e5b84fe6ad3e72d4b88e5ea41543c851c141db8738d6803346bc17766b84b8e
  - logs/opt-verify-sens-nocall-lowered.log sha256=540365f478da1de0fccf589ba525a22392e3177d0a4291aa231aba56716af3e6
  - logs/opt-verify-sens-nocall-pre.log sha256=15431c7b9b062a39e66441c2920cf4b64d4c2867ef99ef71a5f0f612826e65e1
  - logs/regression-after-on-faultdiag.log sha256=cef28aab227cecf48993734b4921ddbdb4b150279c86062691d4988ece182278
  - logs/regression-after-seed7.log sha256=c40b23882b97a7d97a509a168066bf9e5b4a7d8f6ddf5922a424089f2bce5960
  - logs/regression-fault-on-faultdiag.log sha256=7b0646eeb5370e49df9cc012575192d74d5fbae955002482425f862f3078d7c0
  - logs/regression-fault-summary.log sha256=421e454dfaaf403ecd5fa88a7c1c692eafacd60a72a11af5e08ae5a39164c16a
  - logs/regression-faultbefore-001.log sha256=bc1315e6ad071b9743ca0341e36dd48696bdd1c5d39de141da87e757f17ec5b7
  - logs/regression-faultbefore-on-after.log sha256=763ec254f4ed55e231a2f1b08f8128af82c5661db06be1cd7b5f1f7a63e432b8
  - logs/regression-faultbefore-on-faultdiag.log sha256=5c3a6e04102dd1912a6afe8e00cc3a5a55f93dd80cc868419743037501f4b17a
  - logs/regression-faultbefore-seed0.log sha256=3fb68c98f6e79bb4a6384240c9535eb5869e83fe6745ada66092057f2ae4f5e7
  - logs/regression-faultdiag-001.log sha256=388348e785213c5a0daa5d7c1c6d34a66b87d5731022ff97e31ad4a1455cbc31
  - logs/regression-faultdiag-on-after.log sha256=b257198e713722e73a86bf074d10f44e79222bdad181dd50d4cf1d3bb4d6a1e2
  - logs/regression-faultdiag-on-fastcompleted.log sha256=05979a48d5afdb1c87fb2cec64acfe73c6e6050598f3f93154bf9d36dfdd42db
  - logs/regression-faultdiag-on-fault.log sha256=a16fd0dc59be9a30c98cd1ddf8caa548fa6edaeb348cd05a156da55bd2fca593
  - logs/regression-faultdiag-on-faultbefore.log sha256=aaf5d25885208166b237c5998f19508893805dc2b9290e8ae77d3077e28c44f7
  - logs/regression-faultdiag-on-obtain.log sha256=6d9febdc453eee787b592e8ac2166ea9966fcaa869a4b7b8488ca396f91690bc
  - logs/regression-faultreg-seed7.log sha256=719f1d10f739b02fc7e9c5135032f7dad8f89b04f76482110e36a5c4c972d424
  - logs/run-after-seed0.log sha256=322d820f096bf0769461532e8b8563a13d13b8df5d4f731b4947c36da8a4b4bc
  - logs/run-after-seed7.log sha256=1c58321d487d5cec3a2635730a772fd398fbb417736f3af22c1e44b1ea3a4b49
  - logs/run-fastcompleted-001.log sha256=f498c5464b78803d8f865ccd59d718a203ca663e37608525da0f6efd1550a144
  - logs/run-faultbefore-001.log sha256=2ba4444fda071ba147f723423ac859018bb19512347ccb08db6e21ed142855c5
  - logs/run-faultbefore-002.log sha256=9823394296decbe633b972d55c4ca1548de39ab1db852ad95f129c351ae1703b
  - logs/run-faultbefore-seed0.log sha256=8357682249f734b5f0fbf9d53d4d277e126ba0d95f8708408cbc1559e8ff1610
  - logs/run-faultdiag-001.log sha256=e158311e7bc56d0cba3b21c6e8831a139cd7327404063eb72742a429da051a3d
  - logs/run-faultdiag-002.log sha256=9f0a4a0172a76e2b7e869489c20a0bf9da540cccf4f3239a9955e967eee3bf14
  - logs/run-faultdiag-seed0.log sha256=46f66c826f65522f1edc683e22cc4ac59742fba968d2bc9a79c0da6f4ad69f78
  - logs/run-faultreg-seed0.log sha256=416c88bbec61cbcb839663c79463896953becacfac88c6b8775528c027fe5348
  - logs/run-faultreg-seed7.log sha256=616e7872fc9aa3d3369eda31b79c9add67fae0500a6cac7d82b68f624065fcf1
  - logs/run-native-int-v1-01.log sha256=e3cf4810e7013c1edb72877b6863a80c12e6a43a1a8af448826a6354d723a942
  - logs/run-native-int-v1-02.log sha256=b0e63e728210463e7b708f449e324271cded111258dfd47f83ffa0f59ec1bfac
  - logs/run-native-int-v2-01.log sha256=afce3c2e5a33a3e3dfb65dac5aeb7eaa68501e4d0d81df8e21a0273f2f0ebd89
  - logs/run-native-int-v2-02.log sha256=bef470050c4f2a7c9e0ed2c996ba4bbf1feb9b80559443a0cc34337de331e9f1
  - logs/run-obtain-001.log sha256=bf903aa6be54835435142f4b1141f4744617c6a479a17de9cbcbd88808436e60
  - logs/run-sens-call.log sha256=d7f9cd0027e0fd7b6ee0dddb2156290cf922e68c60452b8cdd6eaae6f71f8323
  - logs/run-sens-nocall.log sha256=f0ccb30b4de8afaf9262943ca6a257138bfab22d9149238fa99b5fd7e424b8c5
  - logs/sensitivity-summary.log sha256=7d5ab2db16957212aca663d2f9074f9adea75688fde7df195d45205bfa3e9d08
  - logs/task-start-compat-step62.log sha256=1e288c584a748deee69b7686aa226c7b775e98f84e0adacfcec747deabb627e9
  - logs/unsupported-summary.log sha256=9930917ff046008ab754cdb04758d98e55520e4b1e9ed5cdf9728ec0bc6fcbff
  - logs/verify-step62.log sha256=0739001a225984c1810fc4969fd38656428d24d7aba2adf49e8c0ba4565cc473
  - observation-step62.md sha256=d1b180fa984c437e1086fc5074a5f5550106a5d8b4d0af1aed9c39d0c389dbc3
  - open_status62.py sha256=96fc34abf91b11d07eadd64c4363b7605432b8e849bc542e86609670b0b8ce3d
  - run_step62.py sha256=12962e980fe6dd204acc5368d0b66c9e912569e17ceef06be3a9b3d0521723aa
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
  - scaffold62.py sha256=fd18634eaa57783893c3a9b39cb675e995ba7263b91e6bb19217cae1d6b5d7cf
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=aae289c2d031b6ead6f6acc57a73a92576ab89f2fdc63c84c83a140ab18d928c
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=c0af6d61c387bbbb806995421fabbcc9feaa66388267752fc113185c7d1e7521
  - sensitivity/preserved/call/fast.o sha256=5bce8b0cb59501742ef7470aec0ebe8459e9eab474644de646eab172258d5fdc
  - sensitivity/preserved/call/libfaultawait.so sha256=af89d198b13cb0f154a38347eaf15c2c4bf3cfd452ca8dee79c4e35d8e7231b3
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=5717a4c6aee506c2758b36683db6da8537df3421ab3c49d6c2b5ae5147018b10
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=d2911d9b6da4c94e1e2ab9de7531e6490584499d38dc540dca4f2a6d34cdf475
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libfaultawait.so sha256=6053eef8ea14f1da735bd17d6636726eb14fa60b4938a7adbd39368519296d82
  - verify_step62.py sha256=b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366
- Evidence pointers (full logs under evidence root):
  - observation-step62.md — unchanged Step 31/61 protocol, host faultbefore delta, the ramp-return→Faulted→stage4-deferred→ack-claim→getter-after-ack causal chain, per-resource exactly-once cleanup, controls/predicate, preserved dev iterations and explicit non-claims (inline, migration, arbitrary accessors, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-faultbefore-001.log, logs/run-faultbefore-002.log, logs/run-faultbefore-seed0.log — credited traces (HOST_YIELD_OBSERVED -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted -> CLR_CONTINUATION_ENTER/stage4 deferred -> HOST_DEFERRED_OBSERVED_BEFORE_ACK acked=0 no extraction -> ack stage6 origin=2/probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> HOST_ACK_RETURN fault -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultbefore origin=2).
  - logs/run-faultdiag-*.log — accepted Step 61 after-ordering regressions on the same library (origin=1, no early credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions (31031, messageDiag=ok, no getter attempt; no early credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultbefore/faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + earlyfault_predicate62.py — same-executable predicate receipts (5 accept / 9 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed-runner/ — preserved runner first pass (build-host-completed CS0117 exit 1; fault traces already exit 0); logs/first-failed/ — preserved verifier first pass 136/137 (sole failure its own preservation check); candidate changes between passes recorded in observation §6.
  - logs/verify-step62.log — 137/137 PASS; logs/compat-step62.log, logs/task-start-compat-step62.log — backward-compatible PASS.
  - do-report-step62.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 62 candidate at N=62/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible async fault in the before ordering — the actual Kolt await suspends on the pending real Task<int> and yields control; after native ramp return but before yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; its CLR continuation publishes the fault through the native C ABI trampoline after ramp return but before yield acknowledgement and the outcome is deferred with no premature resume or frame re-entry; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame and one terminal native fault for the original Task, with the problematic Message read under protection. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31/61 artifacts (fault branch before result extraction, single cmpxchg claim with outcome/ack flags and stage4/stage5 deferred traces; pre-lowering IR identical); the fixture `fixture-faultdiag/Reader.cs` (sha256 `92dd4a60…ac28a`) is byte-identical to accepted Step 61; the product delta is only the host (`host/Program.cs`, sha256 `cd6d43c8…faa214`) mode `faultbefore` (plus a COMPLETED_FIXTURE guard on the gate call).
- EARLY-FAULT-1 evidence (judge from saved traces, no reruns needed): after the ramp returns (`HOST_YIELD_OBSERVED` Pending/outcome=0/acked=0/claim=0, probe_before seq=1 on thread A, same token/child frame) the gate faults the SAME Task before ack (`HOST_FAULTING_GATE_BEFORE_ACK acked=0`, `HOST_FAULT_GATE_DONE_BEFORE_ACK faultRet=1 taskStatus=Faulted acked=0 outcome=1 claim=0`); the actual registered CLR continuation enters with `antecedentStatus=Faulted` on the same handle/taskId/token on a pool thread (≠A, A alive) — the Faulted state is the antecedent Task's own, not a native-status injection (the generated fault branch is selected by `TASK_FAULT_QUERY status=Faulted`), and it is neither the after ordering (stage5, origin=1, ack before gate) nor inline (continuation is a pool thread after ramp return, not inside registration on A). The continuation trampoline publishes then defers: stage1→stage4 `outcome=1 acked=0 claim=0 resume_count=0`, `trampoline_result=-2147483647`, `CLR_CONTINUATION_DEFERRED`, with `HOST_DEFERRED_OBSERVED_BEFORE_ACK` showing faultExtracts=0/resultExtracts=0/bridgeFaultCode=0/bridgeIsFaulted=0 — outcome preserved until acknowledgement with no premature resume, no frame re-entry and no diagnostic extraction yet.
- EARLY-FAULT-2 evidence: only after that deferred observation does the host acknowledge yield (`HOST_YIELD_ACK`→stage11→stage6 single claim origin=2); the same generated frame resumes exactly once on thread A (`CORO_PROBE_AFTER` same frame/token, afterTid=beforeTid=A≠continuation osTid) and the native caller receives exactly one fault belonging to the original Task (`HOST_ACK_RETURN ack_result=-987654321 acked=1 outcome=1 claim=1`, `RESULT=OK mode=faultbefore result=-987654321 faultKind=2 faultCode=31061 origin=2 earlyFault=1 deferredBeforeAck=1 continuationResult=-2147483647`, faultExtracts=1, resultExtracts=0/bridgeResult=0, no false success/cancellation and no managed unwinding through the ABI). Diagnostic independence is shown, not assumed: the Message getter is ACTUALLY read after ack on the resume thread A (exactly one `DIAG_MESSAGE_GETTER_ATTEMPT` printed from inside the getter, managed thread equal to `THREAD_A_ENTER`, ordered after `HOST_YIELD_ACK`/`CORO_PROBE_AFTER` and before `TASK_FAULT_EXTRACT`) and its throw is caught protected (`messageDiag=caught-threw`, fallback `<message-getter-threw>`, second exception `System.InvalidOperationException`/`second-exception-from-Message-getter-step61-diag` recorded; code 31061 bound to the original `InteropProbe.BadMessageException` type). This distinguishes a caught Message-read failure from an intentional decision not to read it — had the getter not been read, the attempt marker would be absent and no caught-threw claim could be made. The faultdiag after regression on the same library (origin=1, stage5) and the plain fault regression (31031, `messageDiag=ok`, no getter attempt) show the orderings/branches are distinguishable on one binary.
- EARLY-FAULT-3 evidence: the rooted Task handle is released exactly once by the generated fault segment only after fault extraction (second host probe ret=0/Missing, releaseCount=1); diagnostic data is extracted before that release; the token remains valid until its release after the exactly-once child/parent destroys on loop owner A (tokenRelease=1/0); a live reprobe is refused (stage9, claim/resume_count stay 1, no second outcome) and retired-token entries are refused without dereference (stage10 x2, INT_MIN, retiredClaim=1 unchanged) — no retired-token use in the checked ordering. Full argv/cwd/exit/UTC, dotnet 10.0.401, gcc 11.4.0, pinned user-local LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH and target x86_64-pc-linux-gnu are preserved per run in `logs/`.
- NOT proven and not to be credited: inline-fault delivery; migration on the fault path (the ack-path resume on thread A is a consequence of the claim protocol, not migration evidence); arbitrary diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads — only the `Message` read is protected here); cancellation on this path; concurrent ABA/token-pointer reuse; new cleanup guarantees under forced GC; races of completion/cancellation/release/destroy; timings/measurements or a mixed synchronous prototype; A-to-B acceptance (remains with the Step 29 after-yield scenario). Results are limited to the exercised scenario and environment (single loop-owner thread + one pool continuation, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14, gcc 11.4.0). Executor verification is verify62.py 137/137 PASS exit 0 over saved artifacts (runner first pass exit 1 was the completed-host CS0117 from the unguarded gate call, preserved under `logs/first-failed-runner/` and fixed by a COMPLETED_FIXTURE guard only; verifier first pass 136/137 was solely its own first-pass preservation check, preserved under `logs/first-failed/`, no verifier fixes, candidate unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the pending packet was built after `freeze_status62.py`/`copy_checkpoint_freeze62.py` were authored, so both scripts ARE among the packet pins (sha256 `122fb2994c4eaae3e80df21501cdeba8bbd0dc2fb89a5ffcfa659ccc9c70f07b` and `3a830cb3a66bbca526dd06727002a50805f156c467d0fb8982b20a7ef31c4957`, re-verified live at packaging); the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step62.log` sha256 `62f6fc74962e7530cea8ad7f8866462645a052c58b6347b4c8fec9e933cb1c56`, binds `source_sha256=fa0b9066f92f3ae9718f06c2f51b191da8b6430a073c278b757294af61cccc02` with cp/cmp exit 0) and is therefore not a packet pin. This receipt's own builder `make_ready62.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
