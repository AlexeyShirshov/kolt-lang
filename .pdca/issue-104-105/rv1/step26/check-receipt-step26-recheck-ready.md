# CHECK receipt — Step 26 RECHECK READY (evidence round 1 `step26-clr-root-lifecycle`; round-1 pair attested by primary)
READY for independent RECHECK by the same checker session named in the brief: the round-1 checkpoint pair below was attested by the primary (literal attestation supplied by driver, reproduced verbatim); packaging verified pair/original/frozen-candidate/round-1 pins before assembling this receipt (mismatch would hold packaging). Counters N=26/r=1/n=1/3 unchanged (evidence-only round 1 spent no attempt). Packaging only: candidate, status and counters unchanged, no new runs.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-26 evidence-round-1 checkpoint pair (N=26/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 23841128a77c90cc88dba98acaafeaf41ada506a982aa1eee09a79fbfb1b795a (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step26.log`)
- cmp exit 0; sizes 1038062/1038062; mtimes 2026-12-27 22:48:02 +0500 / 22:48:02 +0500.
- Git: ahead 1 (step-25 local commit 84ab475fc, not pushed); only status file modified-uncommitted; no step-26 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 23841128…fb1b795a, superseding 23760905… pair.

Proceed with recheck of step 26 (evidence round: scout observation bound to the frozen build and the three saved traces — adapter source shows GCHandle.Alloc receiving exactly the Task returned by ReadAsync(), first release deleting the entry and calling Free(), repeated release exiting without a second Free(); traces are consistent with that order but are not a low-level CLR trace and do not cover concurrent release — limits preserved). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 26 boundary (complete, verbatim)

# PLAN — открыть шаг 26: получить CLR Task из нативного Kolt без приостановки

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet` — этот шаг проверяет реальный CLR interop из сгенерированного native-кода. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 25 закрыт (`N=25/r=1/n=1/3`), чистый HEAD `84ab475fca4be204e7c899d75e1e1676336166f1`. Принята цепочка `.kolt` → LLVM IR → native для целочисленной арифметики; вызовы, Task и suspension не проверялись. Шаг 24 подтвердил сигнатуру CLR fixture по метаданным, но не вызов её тела. Ни один из этих шагов не переоткрывать.

## Результат и приёмка шага 26

**Один исполняемый Task-only путь:** функция из фактического Kolt-исходника вызывает `InteropProbe.Reader.ReadAsync(): Task<int>` из сгенерированного native-кода и возвращает вызывающему opaque handle к ещё незавершённому Task, **не приостанавливаясь**. Это сторона *“Getting the task alone must not suspend”* из `105-T` и `105-D4`, не приёмка await.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-TASK-ONLY-1` — из `105-T`, `105-P1..3` | Изолированный прототип генерирует LLVM IR и исполняемый native-код из фактического `.kolt`. Вызов в исходнике связывается с точной CLR-декларацией `Reader.ReadAsync(): Task<int>` и при исполнении действительно вызывает её тело. | Исходник, метаданные, generated IR и события запуска связывают вызов с Kolt-программой. Получение Task заранее в хосте, распознавание имени fixture вместо компиляции тела или CLR-only вызов не проходят. |
| `105-TASK-ONLY-2` — из `105-T`, `105-P2`, `105-D4` | При удерживаемом completion Kolt-функция возвращается обычным вызовом, пока Task ещё **pending**. Получение и возврат Task не выводят suspension и не используют синхронное ожидание, polling или await continuation. | Порядок фактического CLR-вызова, возврата native caller и разрешения completion фиксируется во время исполнения. Состояние того же Task при возврате и форма сгенерированного пути отличают обычный возврат от уже завершённого Task, ожидания или скрытого suspend. |
| `105-TASK-ONLY-3` — из `105-P3..4` | Возвращённый handle непрозрачен и удерживает тот же managed Task корнем, пока вызывающий вправе им пользоваться. После последнего использования handle освобождается однократно. Сценарий воспроизводим; экспериментальные ограничения задокументированы. | События выдачи, использования и освобождения, связанные с тем же Task, отличают корректный срок жизни от преждевременного release или утечки. Рецепт фиксирует фактические команды, версии, target и exit codes. |

DO выбирает изолированный путь связывания и межъязыковую границу; production parser/binder и stage-0 `koltc` не обязательны. CHECK выбирает доказательство. Сохраняется рабочий арифметический срез; расширение экспериментального поднабора описывается явно.

**Не засчитывать** вывод suspension у await и его прямого вызывающего, completed/pending await, direct CLR completion, оба порядка handoff, миграцию той же корутины A→B с `7 + 35 = 42`, гонки, GC или смешанный синхронный прототип. Все исходные требования #105 остаются неизменными.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production compiler/frontend/backend/stdlib, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET-инструментарий и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=25 → N=26` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на него только после независимой аттестации primary.

**Передать executor шаг 26 с `pdca-dotnet`.**

## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)

## Decision to inform
Can a future Kolt native backend implement a suspending file read using LLVM coroutine lowering and libuv without a custom scheduler, green threads, CLR or GC? Measure the compiler and runtime work needed before choosing a backend.

## Standalone experiment
1. Write an isolated C++20 generator using the LLVM C++ API (IRBuilder). Emit a minimal function representing a Kolt suspend call directly in LLVM IR. Do not use C++ co_await, Clang-generated coroutine IR as input, or a hand-written state machine. No Kolt compiler integration or changes to the normal build.
2. Emit LLVM coroutine intrinsics for the chosen ABI, including suspension, resumption and destruction. Verify the module, run LLVM coroutine lowering, emit a native object and link it with a small libuv adapter and test host. Save IR before and after lowering. Identify which state LLVM preserves and which allocation and cleanup operations the generator must supply.
3. Submit uv_fs_read against a known file through the libuv C API. Return control to the caller while pending. Drive uv_run in the host. Pass the result from the callback to the generated continuation on the loop thread. Use a local value computed before suspension to validate the bytes after resumption.
4. Model tracked ownership explicitly. Document who owns the frame, request and buffer at each step. Keep them alive until the operation has actually finished, including after a cancellation request. Define the point at which the caller can reuse the buffer. Identify invariants a future Kolt checker must enforce.

## Acceptance and evidence
- [ ] Provide standalone build and run commands, versions, target, IR snapshots and a trace showing submission, return to caller, callback, exactly one resumption and verified result.
- [ ] Exercise immediate submission failure (no callback), asynchronous failure and cancellation. Allow deterministic fault injection. Check exactly-once cleanup, no late access or double resume, and clean loop shutdown.
- [ ] Report allocations and bytes per read over repeated runs after warm-up. Separate frame, request, buffer and adapter costs from libuv internals. State measurement gaps and exclude compiler and startup costs.
- [ ] Report handwritten code size separately for IR generation and runtime glue. Explain how libuv worker-pool file I/O affects the result.
- [ ] Recommend whether to proceed. Identify remaining work, blockers and estimated integration effort. Distinguish observed lifetime behavior from static ownership guarantees that still need a compiler.

## LLVM optimization and indirect calls
Use the [Zig 0.14 async limitations](https://ziglang.org/documentation/0.14.0/#Async-Functions) as hypotheses to test for this backend.

- [ ] Compare O0 and O2 with required coroutine lowering enabled in both. Run the same read directly and through a runtime-selected function pointer. Use two ABI-compatible targets with different amounts of live state across suspension. Confirm in the emitted code that the indirect case remains indirect.
- [ ] For each case, compare IR and machine code, generated code size, frame allocations and bytes. Identify retained spills, inlining and allocation elision where observed. Isolate suspend/resume cost with a controlled completion path so file latency cannot mask compiler effects.
- [ ] Report native stack usage of entry, resume and destroy paths separately from the persistent coroutine frame size and alignment. Document measurement method, distinguish static estimates from observed peaks, and flag unknown bounds. Explain how the caller or callee obtains correctly sized storage when the target is unknown at compile time. Verify both targets resume and clean up correctly.
- [ ] Summarize the implications for Kolt's native calling convention and whether indirect calls require extra allocation or ABI changes.

No general Task library or production backend commitment. Related work: #85 and #92.

[LLVM coroutines](https://llvm.org/docs/Coroutines.html) · [libuv filesystem API](https://docs.libuv.org/en/v1.x/fs.html)

## Native handoff baseline for #105

[ADR 0004](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/kolt/adr/0004-async-interop.md) · [Guide](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/guide/async.md) · PR #106

- [ ] Document the generated resume and destroy entry points, frame ownership and the exact point where the caller knows the coroutine has yielded. Show which thread owns the libuv loop and which operations must stay there.
- [ ] Add a deterministic early-completion test using a native test hook. Publish completion before suspension is acknowledged and again in the opposite order in a separate run. Demonstrate no re-entry into an active frame, no lost wakeup and exactly one resume. Report which parts can be reused by #105.
- [ ] Keep this baseline independent of CLR and Kolt. Cross-thread execution of Kolt code belongs to #105.

## Synchronous native baseline after #62
- [ ] Emit a synchronous integer kernel via LLVM IRBuilder over preallocated unmanaged storage, using the same workload and checksum as #62 where practical. Export a C ABI entry point usable by ordinary P/Invoke. Keep this standalone, without Kolt compiler integration.
- [ ] Record ABI, optimization level, transition-free native baseline and reproducible artifacts for #105. Do not duplicate the GC benchmark or expand into a production backend.

## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)

## Question
Can a native coroutine compiled from Kolt source call a CLR method, await its Task<T> without blocking the native event loop, and resume on a different OS thread with the correct result?

Keep #104 standalone. Reuse its findings about LLVM coroutine lowering and libuv. #85 is a self-hosting audit and does not guarantee this capability.

## Target Kolt source (proposed syntax)
```kotlin
import InteropProbe.Reader

fun readValue(seed: Int): Int {
    val task = Reader.ReadAsync()
    val value = task.await()
    return seed + value
}
```

Provide a small C# fixture returning Task<int> with controllable completion. Getting the task alone must not suspend. Infer suspension from await in this example and its direct caller. Verify that the pre-await local survives. Use an integer first to isolate scheduling and lifetime from string marshalling.

## Prototype boundary
- Identify missing compiler support first. Build the minimum isolated path from actual Kolt source to native code for this sample and document any experimental restrictions. Show generated IR or equivalent evidence. A hand-written C++ coroutine or a CLR-only Kolt method can help test components but cannot satisfy the end-to-end goal.
- Use CLR interop for the call and a managed adapter to observe completion. For an already completed task, extract the outcome directly. For pending work, register a continuation, suspend the native coroutine and return control to the loop. No synchronous waits or polling.
- Keep managed objects rooted via opaque handles. Support cross-thread native resumption using an existing execution facility such as a CLR worker. Keep libuv operations that require loop affinity on the owning loop. If using uv_async_send, drain queued records despite coalescing. Returning all continuations to the original loop thread cannot satisfy the migration requirement. Define the registration/suspension handshake to prevent premature or duplicate resume. Transport success, exceptions and cancellation safely across the ABI.
- Specify ownership and release points for the native frame, pending operation and managed handles. Handle late callbacks after cancellation or teardown.

## Mandatory cross-thread resumption
- [ ] Force a pending await on OS thread A. After confirmed suspension, resume the same native coroutine on a distinct OS thread B while A remains alive. Record and assert different OS thread IDs inside the coroutine immediately before and after await. Correlate by coroutine ID. A callback on B followed by resumption on A fails this test. Migration must be supported, not forced for every await.
- [ ] Verify that the saved local and result are visible on B. Establish synchronized ownership transfer of the suspended frame, with no concurrent resume or destruction. Document how thread-affine resources and pointers into the original thread's stack are excluded or protected. Exercise completion and cancellation races across threads.

## Acceptance evidence
- [ ] Reproducible build/run steps and a trace from the Kolt call through CLR completion back to the native caller with the expected result. Demonstrate loop progress while the task is pending.
- [ ] Test immediate and delayed success, completion during registration, failure, cancellation and concurrent completions. Verify exactly one terminal outcome per operation, no lost wakeups, no leaked handles or frames, including under forced GC.
- [ ] Measure added allocations, handle counts and interop transitions for immediate and pending paths. Summarize remaining compiler/runtime work and feasibility.

No production scheduler, general Task library or changes to #104.

## Direct CLR completion and native resume

[ADR 0004](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/kolt/adr/0004-async-interop.md) · [Guide](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/guide/async.md) · PR #106

- [ ] Demonstrate direct resumption via a managed Task continuation calling a native C ABI trampoline with an opaque operation token. Use an existing CLR worker if needed. Show that the managed await path works without a libuv wakeup, a dedicated waiting thread or a Kolt scheduler. Keep loop-affine work on the owning loop.
- [ ] Trace both orderings of outcome publication and suspension acknowledgement, including inline completion during registration. Require a synchronized single claim before resume, no re-entry into a running frame, and no use of a retired token. Exercise cancellation racing completion and prove safe handle release under GC.
- [ ] For the mandatory migration test, hold completion until the native caller confirms suspension on A. Arrange execution on distinct B while A remains alive. ConfigureAwait(false) alone cannot guarantee this. Record the native thread IDs inside the same coroutine and verify seed 7 plus result 35 yields 42. Separately verify the already-completed fast path without forcing a thread switch.
- [ ] Show that returning a Task alone does not infer suspension. Compare it with awaiting the same Task and calling the suspending wrapper. Record any unsupported compiler steps explicitly.

## Mixed synchronous execution prototype — follow-up to #34 and #62
- [ ] Compile a small actual Kolt source sample containing a managed caller, an LLVM-generated synchronous native kernel and a managed call from native through a reverse P/Invoke adapter. Demonstrate managed → native → managed → native → managed execution with correct results; generate boundary glue in the isolated prototype, not by replacing the Kolt kernel with handwritten C++.
- [ ] Reuse #62 methodology: ordinary P/Invoke (no SuppressGCTransition), equivalent allocation-free IL/native kernels, forced blocking GC and timestamped progress. Measure transition overhead, native progress during suspension, managed callback/re-entry delay and batch-size crossover separately. Compare without forced GC and report inconclusive cases.
- [ ] Exercise scoped shared and exclusive mutable access to stable unmanaged buffers (lend / lend mutable as experimental contracts, not production ownership syntax support). Verify in-place updates, lifetime and no retention; explicitly distinguish runtime checks from static guarantees. Use opaque rooted handles for managed references, pin movable storage when required, and contain exceptions across ABI boundaries. #34 experimental GC is optional and must not be assumed safe or required; any optional zero-copy CLR-array test must state its prerequisites and limitations.
- [ ] Document a minimal rule for selecting eligible native regions and show generated IL/LLVM IR and transition stubs; reject unsupported managed operations or route them through explicit adapters. No general automatic partitioner, production LLVM backend, production ownership checker or custom GC integration in 0.2.0. Preserve existing async and cross-thread acceptance criteria.

## Prior CHECK r1 (complete, verbatim: check-report-step26-r1.md sha256 babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6)

## Вердикт: not accepted — шаг 26

Проверен замороженный кандидат `N=26 / r=1 / n=1/3` на `experiment/104-105-native-async`, HEAD `84ab475fca4b`. Аттестация primary совпадает с журналом копирования checkpoint. Критерии `105-TASK-ONLY-1..3` соответствуют исходному #105 в границах этого шага, не противоречат друг другу и проверяемы.

| Критерий | Статус | Основание |
|---|---|---|
| `105-TASK-ONLY-1` | `met` | Компиляция `.kolt`, `opt -passes=verify`, `llc` и линковка завершились с кодом 0. Чтение CLR-метаданных подтвердило точную сигнатуру `Reader.ReadAsync(): Task<int>`. В контрольных запусках с теми же путями сборки тело с вызовом дало 1 вызов моста и 1 вызов fixture, тело `return 0` — 0 и 0; оба запуска завершились с кодом 0. `logs/metadata-inspector-pending.log`, `logs/run-sens-{call,nocall}.log`. |
| `105-TASK-ONLY-2` | `met` | Во всех трёх запусках `TaskOnlyHost call <libtask.so>` (код 0) `obtainTask` вернул handle к тому же `Pending` Task до открытия gate. Сгенерированный путь — обычные вызов и возврат; трасса и наблюдение адаптера подтверждают получение без suspension, ожидания, polling или регистрации continuation. `logs/run-task-001..003.log`, `logs/objdump-obtain-task.log`, `observation-step26.md` §§1, 3–4. |
| `105-TASK-ONLY-3` | `unverified` | Непрозрачный ID, идентичность Task, результат `35`, первый release `1`, повторный `0` и последующий `Missing` наблюдались во всех трёх запусках. Рецепт и ограничения задокументированы. Но выживание Task после GC не изолирует корень адаптера от ссылок fixture. А `Missing` и `liveRoots=0` не отличают фактическое освобождение CLR-корня от удаления записи из таблицы с утечкой `GCHandle`. `logs/run-task-001..003.log`, `observation-step26.md` §§2, 5, 7–8. |

**Finding — `105-TASK-ONLY-3`, блокирующий пробел доказательства:** фактическое удержание и однократное освобождение корня остаются `unverified`. Дефект реализации не установлен. Совместимость с task-start baseline и сохранение арифметического среза подтверждены; полные GC-гарантии, await и межпоточное возобновление этим CHECK не проверялись и не засчитываются.

**Маршрут: CHECK → DO, evidence-only**, действие `step26-clr-root-lifecycle`, раунд 1. Нужна привязанная к замороженному адаптеру проверка, что непрозрачный ID соответствует сильному CLR-корню именно возвращённого Task, первый release освобождает этот корень, а повторный не освобождает его снова. Подойдёт трасса операций CLR handle либо точечное семантическое наблюдение по собранному адаптеру, связывающее выделение и освобождение с уже записанными событиями. Остальные прогоны повторять не нужно. Кандидат и счётчики не менять; коммит до приёмки не выполнять.

## Round-1 independent scout observation (complete, verbatim: step26-clr-root-lifecycle-observation.md sha256 3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7; scout session ses_d47645c65ffeKOwZTCIKDBhJx8)

## Answer

- **Непрозрачный ID связан с корнем именно `Task`, возвращённого `Reader.ReadAsync()`.** В callback сначала выполняется `Task<int> task = Reader.ReadAsync()`, затем `GCHandle.Alloc(task, GCHandleType.Normal)`, а та же переменная `task` записывается в `Entry` вместе с корнем и `TaskId`. Callback возвращает ID этой записи. Это подтверждает исходник адаптера; это **не трасса низкоуровневых операций CLR handle**.
- **Связь подтверждена наблюдением на собранном адаптере:** трасса показывает `pending=True sameAsLast=True`, после возврата — `state=Pending taskId=1 lastTaskId=1`, и после принудительного GC — `state=Pending liveRoots=1 allocRoots=1`. В той же трассе первый release возвращает `1`, счётчик становится `1`, повторный возвращает `0`, счётчик остаётся `1`.
- **Повторный release защищён проверкой таблицы:** первый вызов удаляет ID до `e.Root.Free()`; повторный не находит ID и сразу возвращает `0`. В `Program.cs` синхронизации/lock вокруг таблицы не видно; гонки или конкурентный release этими свидетельствами не проверяются.

## Pointers

- `.pdca/issue-104-105/rv1/step26/host/Program.cs:32-43` — `Entry` содержит `GCHandle Root`, `Task<int> Task`, `TaskId`; таблица и счётчики.
- `host/Program.cs:59-74` — callback вызывает `Reader.ReadAsync()`, создаёт `GCHandleType.Normal` для локальной переменной `task`, сохраняет тот же объект в таблице и возвращает ID.
- `host/Program.cs:90-100` — release: отсутствующий ID возвращает `0`; найденная запись удаляется, её root освобождается, счётчик увеличивается.
- `host/Program.cs:147-163` — проверки ID, Task ID, pending-состояния и удержания после forced GC.
- `host/Program.cs:183-199` — first/second release и последующий `Missing`.
- `.pdca/issue-104-105/rv1/step26/logs/run-task-001.log:20,27,31,38-45` — фактическая трасса: `sameAsLast=True`; pending после возврата и GC; первый release `ret=1`; второй `ret=0`; `releaseCount=1`.
- `logs/task-summary.log:1-4` — три запуска, каждый с `exit=0`, `allocRoots=1`, `releaseCount=1`.
- `.pdca/issue-104-105/rv1/step26/observation-step26.md:64-109,154-158` — описание fixture/метаданных и порядка трасс; первичные строки запуска приведены выше.

## Unconfirmed

- Codegraph не нашёл скрытый файл `host/Program.cs` в индексе при запросе symbol navigation; исходник сверил непосредственно по файлу.
- Нет отдельной трассы CLR handle allocate/free; подтверждение — исходник плюс семантические события собранного адаптера.
- Трассы не устанавливают поведение при конкурентных вызовах `Release`, поскольку lock/синхронизация не наблюдается.

## Contradictions

- Не обнаружены.

## Round-1 identity binding log (complete, verbatim: logs/round1-binding-step26.log sha256 de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f)

# step26 round1 binding recorded_utc=2026-12-27T17:47:46Z
action=step26-clr-root-lifecycle round=1 evidence-only (no builds/reruns/candidate mutation)
check_report_step26-r1.md sha256=babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6
scout_observation sha256=3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7
host_dll build/host-out/TaskOnlyHost.dll sha256=16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e size=14848
host_apphost build/host-out/TaskOnlyHost sha256=158122537d1f17b8a8cbcef31399a753b792bffb83898fa2d1abdc8d64a61e54
PASS status-pair 23760905cc031c62defc16df79f28af63f023c0b787cba61045f670e3d18b098
PASS status-cmp
PASS git-head
PASS git-branch
PASS git-toplevel
PASS check-r1-pin-content
PASS scout-pin-content
PASS pin-host/Program.cs 9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7
PASS pin-host/TaskOnlyHost.csproj 26302f5d8077fc1f23abd783d2761d8e2673cb7d095e34858e48cbfcaa3cabfc
PASS pin-fixture-pending/Reader.cs 2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5
PASS pin-observation-step26.md 688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6
PASS pin-do-report-step26.md ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4
PASS pin-check-packet-step26-pending-attestation.md 75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73
PASS pin-check-receipt-step26-ready.md 2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f
PASS pin-logs/verify-step26.log 454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627
PASS pin-build/metadata-descriptor.json e878a9fd13955500d7efa027a1a1d5e48d58d0018a3655bb7eeaf0f8bc87ec7b
PASS pin-build/fixture-out/InteropProbe.dll ed322d6358a3b6c4113be4e5bf0cfa7f657c9a1baa34c69429271293a2e2c67d
PASS host-dll-exists 16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e
PASS host-apphost-sibling
PASS build-host-exit0
PASS build-host-argv
PASS descriptor-resolved
PASS src-anchors-order read=63 alloc=66 store=67 remove=96 free=97
PASS src-single-callsite
PASS src-no-lock-observed recorded as limit: no synchronisation around Table observed in source
PASS run-001-exit0
PASS run-001-host-exe-argv
PASS run-001-trace-events missing=[]
PASS run-002-exit0
PASS run-002-host-exe-argv
PASS run-002-trace-events missing=[]
PASS run-003-exit0
PASS run-003-host-exe-argv
PASS run-003-trace-events missing=[]
binding PASS
limits: no low-level CLR handle allocate/free trace exists in the preserved evidence; lifecycle binding rests on the pinned source (single task variable -> GCHandle.Normal -> Entry store; Remove before Free; missing id returns 0) plus the assembled adapter's recorded traces. No lock/synchronisation around Table is observed in source; concurrent Release behaviour is NOT established by this evidence and is not claimed. GC survival alone does not isolate the adapter root from fixture references (per CHECK r1); the binding is the source-level identity of the same task variable.

## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
- First ready receipt (superseded by this recheck receipt, preserved unchanged): `check-receipt-step26-ready.md` sha256 `2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f`.

## Cycle brief

mode: candidate

- Receipt kind: Step 26 RECHECK (evidence round 1), READY. Intended checker: the same CHECK session ses_d4765c474ffeXUR43BqCyf2DrD that issued r1 `not accepted` (inline above). Pending packet `check-packet-step26-pending-attestation.md` sha256 75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73 preserved unchanged; first ready receipt `check-receipt-step26-ready.md` sha256 2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f preserved unchanged.
- What changed since r1: NOTHING in the candidate. Evidence-only round 1 added proof artifacts (`check-report-step26-r1.md`, scout observation, evidence file, binding log, status bookkeeping); counters N=26/r=1/n=1/3 unchanged, no attempt spent, no builds/reruns. Every frozen packet pin was parsed from the pending packet and re-verified against disk at packaging time (mismatch would have held); candidate pins are identical to the freeze (observation 688520dc…2cd2bf6, compiler 0ed87be4…b164537, host/Program.cs 9fc25b69…03c7).
- Criteria: judge `105-TASK-ONLY-3` on the round-1 lifecycle binding below (that was the sole blocking `unverified` at r1; no product defect was confirmed); `105-TASK-ONLY-1`/`105-TASK-ONLY-2` were `met` at r1 on the preserved original evidence (not rerun in round 1 — recheck decides reuse/sufficiency). PLAN/originals inline above; all other #105 requirements preserved, NOT a whole-goal CHECK.
- Round-1 proof (`step26-clr-root-lifecycle`, evidence file `step26-clr-root-lifecycle-round1.md` sha256 8f00cae859c24834a086796b3db0d39e22c703d172155b2860d541cf4348b3ff, binding log `logs/round1-binding-step26.log` sha256 de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f inline above): independent scout observation (verbatim above, session ses_d47645c65ffeKOwZTCIKDBhJx8) bound by the executor read-only — inspected `host/Program.cs` sha256 9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7 matches the frozen packet pin; assembled `build/host-out/TaskOnlyHost.dll` sha256 16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e sits beside the apphost used in all three trace argvs, and `build-host.log` (exit 0) binds that build to the same pinned csproj. Source anchors (line-verified): the single `task` variable flows `Reader.ReadAsync()` -> `GCHandle.Alloc(task, GCHandleType.Normal)` -> `Entry{Root, Task, TaskId}` store returning that entry's id; `Release` removes the entry BEFORE `e.Root.Free()` and a missing id returns 0 without touching any root, so a repeated release cannot free the same root again. Preserved traces (no rerun: logs/run-task-001..003.log, each exit 0) consistently show sameAsLast=True, Pending after return and after forced GC, Completed/result=35 on the same handle, release ret=1 then ret=0 with releaseCount staying 1, then Missing.
- Identity binding: the round-1 binder re-verified the attested freeze pair `23760905…e3d18b098`, HEAD, frozen pins (candidate, first ready receipt, packet, descriptor, fixture dll, verify log) BEFORE writing its evidence and held on mismatch (none); packaging re-verified all packet pins + round-1 hard pins (incl. host DLL sha256 above) again. Candidate content is therefore the same frozen candidate judged at r1.
- Limits preserved verbatim (do not upgrade): there is NO low-level CLR GCHandle allocate/free trace in the preserved evidence and none was created in round 1 — binding rests on the pinned source identity of the single task variable plus the assembled adapter's recorded traces, consistent with that order; GC survival alone does not isolate the adapter root from fixture references (r1 finding); no lock/synchronisation around the adapter Table is observed in source, so concurrent Release behaviour is NOT established and not claimed; traces do not cover concurrent release. Full GC guarantees, await and cross-thread resumption remain out of scope and uncredited.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 84ab475fca4be204e7c899d75e1e1676336166f1.
- Status path: .pdca/status/issue-104-105.md (sha256 23841128a77c90cc88dba98acaafeaf41ada506a982aa1eee09a79fbfb1b795a, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new runs/commit/remote/publication.
- Evidence root (Step 26): .pdca/issue-104-105/rv1/step26/.
- Counters/defects: N=26, r=1, n=1/3 unchanged (evidence-only round spent no attempt); defect history unchanged — r1 finding `105-TASK-ONLY-3/clr-root-lifecycle` recorded as unverified evidence gap, no product defect confirmed, no fix applied.
- Git policy: NO commit before independent recheck acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main.
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d476c309cffehcgp4mmVAYy3T3 (DO/evidence writer; CHECK r1 author ses_d4765c474ffeXUR43BqCyf2DrD distinct, scout ses_d47645c65ffeKOwZTCIKDBhJx8 distinct). Independence is the driver's to verify.
- Frozen candidate + round-1 pins (packet pins re-verified, round-1 artifacts pinned at packaging):
  - observation-step26.md sha256=688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6
  - do-report-step26.md sha256=ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4
  - run_step26.py sha256=d6c24b918ca5a0a07e658115ee0fdb884d123843efcb27e6152ff718edaad896
  - verify_step26.py sha256=55538073705a16839ba0aeb2a3548695b95ccc2ebaaab565db72c5e559682639
  - collect_compat26.py sha256=7bdd8ed0b26c765fe970771d20434d77e202f766b6cdd2a7249c9a77a2b9429c
  - open_status26.py sha256=d99c1003f79eac19cce8d286fb999164f65ad9819d917e87a675a8f309c8bb62
  - compiler/kolt_task_native.py sha256=0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537
  - bridge/bridge.c sha256=eb2b76bc80043ea6751779410f294550a98285d9d265007cfe075011549bcce9
  - host/Program.cs sha256=9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7
  - host/TaskOnlyHost.csproj sha256=26302f5d8077fc1f23abd783d2761d8e2673cb7d095e34858e48cbfcaa3cabfc
  - fixture-pending/Reader.cs sha256=2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8a552bf7a2253004ddea42caa610d1000008fd514833da7555ba50e169fdeded
  - inspector/Step26Inspector.csproj sha256=0167991fe75d5392a293ebab6d67680fdd92940160a26814579a99af34dbfe80
  - samples/int-v1.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - samples/int-v2.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - samples/obtain-task.kolt sha256=c959fda8ed3fac76e150c6f85544381a6fec06be2b8cdef2794fb9d782808b73
  - samples/u-await.kolt sha256=6badd1d9c8d20b1d8b8d0cd39d6d020c6203f3d73243bf3aec68ae277d78c27e
  - samples/u-other-member.kolt sha256=0a2237857d0c267fa78e0549a1b4ed2805bda37d1fd4e740d835dd41770476b2
  - samples/u-suspend.kolt sha256=453ee82c4bfe349d98e45cb51da668063581ae02d8e9d77903281252eac13508
  - samples/u-task-as-int.kolt sha256=b82c7985c7881d963d2e3cdf55ec59fd390ae1bb688472592786b60ef698af37
  - build/int-v1.ll sha256=84d2cfaf6825d93db61862919044fe4dd1c0616e78447dc2bba484f2386b9682
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2.ll sha256=37aab8a9706c7c41aa56aec07ab8dc864da0253e95323842b710b985c1e683ba
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libtask.so sha256=686c0422d40706da665206580e8b875eb91493154ba64a9e8ee8a00ed67ecbbf
  - build/metadata-descriptor-TAMPERED.json sha256=9ab468afc53d9105908be781fe003e177515cc4a086d2cb1f9f17f3c3ccffba9
  - build/metadata-descriptor.json sha256=e878a9fd13955500d7efa027a1a1d5e48d58d0018a3655bb7eeaf0f8bc87ec7b
  - build/obtain-task.ll sha256=e931b90b5296b8d0a25d4a99f1a7716387441966827f0b32d9d069ce9469cab1
  - build/obtain-task.o sha256=8fd5c6c6acb7cb69307563c1ba1f131026f385316e650df83af7d1324840cc0c
  - sensitivity/preserved/call/libtask.so sha256=1cfc9e4e341e705f4400d64f994b33b588c131da7bbb4e6faedae98759efa188
  - sensitivity/preserved/call/task.kolt sha256=c959fda8ed3fac76e150c6f85544381a6fec06be2b8cdef2794fb9d782808b73
  - sensitivity/preserved/call/task.ll sha256=0e3dca63c873cf3221f6160329a48471d71940fa82cacda29cad1150a8b38661
  - sensitivity/preserved/call/task.o sha256=4135941946ef254f5ec2af032e8f4530bfd583fceef45479868469fa729ac459
  - sensitivity/preserved/nocall/libtask.so sha256=5f2716039b6592bfa3640eb9355d3c0bb1e8a0f232b9020db9c41a27d82b6a04
  - sensitivity/preserved/nocall/task.kolt sha256=81d5f6a51a76d3024a80b9cc9caea20dd91d6f050b2a73a75ebc780f074210d6
  - sensitivity/preserved/nocall/task.ll sha256=3ebfabe909f33b4216041852f807fece45d5de99431cac38d0135aa5b5ceb328
  - sensitivity/preserved/nocall/task.o sha256=4ed19876ab01f099180f6687648521fa979d769a017447b416797e628795cbc5
  - logs/artifact-manifest.log sha256=344f3413f946c57027b4fdc815664c5ba15ff1e1354c052a7c887da29bec1766
  - logs/build-fixture-pending.log sha256=181d80cbe442a4b6fbd285dd144a6af8bb059a3d6f2700e9ea2ef7f8eac5d758
  - logs/build-host.log sha256=1bab3b770498cd8bae55832285fd93f5c41a94a0bb0414cbd752205d793d68d4
  - logs/build-inspector.log sha256=ef3a56bb8b50f2badd718388656ae2f437e5432c76fd38ef0f27bcd55a5d35e2
  - logs/compat-step26.log sha256=ca5b23732250c42d4ff3f2b1ad1bf77c21a7037b134917d21661c963cb4b32f7
  - logs/compile-int-v1.log sha256=d17070d0562038f325cad9351ed35ad0420f499302e5163f24bc86b011f45d05
  - logs/compile-int-v2.log sha256=5b86f82be6abb7e0ef21c04f9cb5cbb591c8117c9ecae00b0907bd3c7ddc6821
  - logs/compile-no-metadata.log sha256=64db2cd6c491b73d583835ab30f57da54b8fabe4effe399cab76fc728f9623a9
  - logs/compile-obtain-task.log sha256=333b959ab1080bc889c30a259f6c85f0bcb66a1357f769972ee7c3e5f5a49c3d
  - logs/compile-sens-call.log sha256=5c90d22ecbe5ca63737ab8e4e5b1de625fe689e5f7b1f9462cd79e7e8f81db4f
  - logs/compile-sens-nocall.log sha256=889740fd1a505a7e1b0291b64228efb10556b931fc6ca5fdad3058d22b33a8f6
  - logs/compile-tampered-metadata.log sha256=8b5c21b7645449ccb533e6c462ddf16a440307f120f7fd48b319da8d1a83dddd
  - logs/compile-u-await.log sha256=7661627db43991ad644e8aa18524b6b716a3740a746f6c4cb3bdc705055171dc
  - logs/compile-u-other-member.log sha256=773e40e5cdd8dde3511a02bfcab3f7648e2235884208fdeb634f4c779baf43c0
  - logs/compile-u-suspend.log sha256=b2cbe55d5dca550e0fe0a89ab364a60cc3897d96f200531aff67a0eaf9daa0e7
  - logs/compile-u-task-as-int.log sha256=9d371a515a160b470aba7b1138432c22666efb0ad4f446f1587fefadf12231d1
  - logs/env-dotnet-version.log sha256=f9acca91092b0dddc9f835bb3362f46000ad0f52fdacef51cd1a6c6287cf22d3
  - logs/env-gcc-version.log sha256=ec6eeb86c1a2b4915ec77ab562efb4401299778e68ef0c6d3115c3f2b574a916
  - logs/env-git-branch.log sha256=ca1294d79c01af7d346c74fb8ad9c605a3514c07aff63341a4b4a17d09f9f737
  - logs/env-git-head.log sha256=8394dba9cd88b4885cf034a69f491a70c487c38e354a34f2bc95ab7de87c5ef9
  - logs/env-git-status.log sha256=b13848ae831a2a62ce6aa59cebb5b69df00f6e00e23d4f4f1d0047eeaaca258a
  - logs/env-git-toplevel.log sha256=84a8b46d78450bc29ee9cc6836bcc47ee982017b5fd3dc7753e4c24868e21ccd
  - logs/env-llc-version.log sha256=b49bfb6dc6c63f623fc17f1d44d7afc4a8b9ff084b3453bc8b2d0e3282d7902d
  - logs/env-llvm-config-version.log sha256=34921d3de3b612c08d49e125cfe77b7f3ce802f586aa65059f7c1b10758db82c
  - logs/env-opt-version.log sha256=d2108aa0e140cadef410e02b1d3843a8ddcc7c37d1601167eea9dccb4bab0a38
  - logs/env-python-version.log sha256=c87f2801bdb08c8e33532f05e6a856f30531d43217e2662fcf8952a4b1101905
  - logs/env-tool-identity.log sha256=cab540bbc628547b90efc1c1f1da80940f8621cb59413b253229d6dd08406db6
  - logs/int-summary.log sha256=311ae72d47377948fbe0ebbb4a4f64bee2a1de99007ee094bb103b7452438e2f
  - logs/link-int-v1.log sha256=9c1e15e7b76dafc7cdfc0ae6c17e9cb5c9f6354dfa7a7dab2d09a68c1f216d7a
  - logs/link-int-v2.log sha256=4f997a4e2734290c662b130af5586e459994c8ed5ed00a2f6cff8ceef70dd671
  - logs/link-obtain-task.log sha256=79602783bd0ecdaeaf850334c913f9b4240d9626caf7610bfa7ca62c37d5b85e
  - logs/link-sens-call.log sha256=35a01059c7ef8aeb1ab5ce9086775169f8cd3261c872e047761fa000bcde527b
  - logs/link-sens-nocall.log sha256=021c92debe3676a1f94f765e7218f80e4d7710e9701fc893de218e58b1e1f3ac
  - logs/llc-int-v1.log sha256=e1c38865fa9be4ae8dea64c6712ee9b9fc80faee1924d84d1bcce9e4977d480c
  - logs/llc-int-v2.log sha256=fc99c0ce2003d3828f6130969c5bc688d3727c36c931cfbff40262c309258d59
  - logs/llc-obtain-task.log sha256=d34c9a7f26127c5757913b70f8f3b79a40a50fbc431048e140be3e729d3b273d
  - logs/llc-sens-call.log sha256=03e5b875726718690299d0dd38c776e866e9a49448e8588a5c98713d9ab11489
  - logs/llc-sens-nocall.log sha256=03aa054acb242d075f8555beee7c5fa5dc5a087e3d96e6624a984629e369fe54
  - logs/metadata-blob-compare.log sha256=f7087c894d210997ba8000865d9e8da5284f14a8312c549033e088fdae98bbe1
  - logs/metadata-inspector-pending.log sha256=82f1f24e6e781ec7addc9feee64025247327bbef1c0642e687ec90550edee1b3
  - logs/metadata-inspector-step24.log sha256=267f610b77049183ae9e0359a4cf202fad2502db21810165ed23c3d5d52329a8
  - logs/nm-int-v1.log sha256=29e3d33a58d8a6ccc71111d782e83ceae6a3fc41e8cf792960701e5978ba5288
  - logs/nm-int-v2.log sha256=0505b595c7746297dc83d3ad39942859c5ca27a0161eda91aea077a56ac9de8f
  - logs/nm-lib-obtain-task.log sha256=7cb0a3a3de9dbc10da519888de738d3de8b49d16542b5ac04ff818e60df87b0f
  - logs/nm-lib-sens-call.log sha256=e78502afa2115dabf35fba901eb728af96c799ee1e59af5c255a2cc1d9d8f021
  - logs/nm-lib-sens-nocall.log sha256=906f907a3ea47f6d05e210e7bc2171168de218ece7d81f81b76000306482cc7c
  - logs/nm-obtain-task.log sha256=9f49e4e832ed9e847ad992708c24555bb311586cb1d44db9111b7d578de4c6e8
  - logs/nm-sens-call.log sha256=a3476423181544c903ae684d9a6d363621e73de78322f008adec97d529c9c8d8
  - logs/nm-sens-nocall.log sha256=f8dfa5fc4078edf3c643bf829186e95aae6e44f37b05d5fb7d88984b5ef73a85
  - logs/objdump-obtain-task.log sha256=b7315ddf82ce43e1b028203106088d0a15da7e25e2f856ee90dae9ed76215514
  - logs/objdump-sens-call.log sha256=38dfeccc8bfc0e3810b8bb1067bfab4ded73ec957d0a6281e1334461f5731fa6
  - logs/objdump-sens-nocall.log sha256=377363278425081a0fa9232b9fe44670c87e4f1ccdadeba706b3f3db31321ec5
  - logs/opt-verify-int-v1.log sha256=d66957b96417c51952fa667d2fc4f45ef7412c03851060f7ba82026b422a9c30
  - logs/opt-verify-int-v2.log sha256=f48568d5ae7cbffb0c16e6d1e565760999fba6899042f7bb8ad5ddbac0e5ad69
  - logs/opt-verify-obtain-task.log sha256=614bb2671a06e2ea282c87c9d732ace34386698965810d36fdcc4e90c8be0550
  - logs/opt-verify-sens-call.log sha256=30dd5c23310dae696ed9a4fba3a8e85a10d1f872740c5bb8964a004a956264d2
  - logs/opt-verify-sens-nocall.log sha256=f8665fb00c89ec501db5661c1cb8719e5a16d4e684a7b6ac54aad523ed18003e
  - logs/run-native-int-v1-01.log sha256=3a7fe89c2ef6f504056beac17dfa0fb30688f089453beae4406ebfaedde273d5
  - logs/run-native-int-v1-02.log sha256=4aeb66b4616a04fc17fb2205a7cdc1952367ea27776117b0e6fab37027bee9a6
  - logs/run-native-int-v2-01.log sha256=91eaa840942d6ef82f8f170e6280ea845bee536c65a70a224275331f23f6440a
  - logs/run-native-int-v2-02.log sha256=1b2fe5d9f5fc9b585c2e3c4ca550ba1c7c418d97f041effa5f8db4a1cce3a37a
  - logs/run-sens-call.log sha256=cecd9b20e89004acd3983855d162171e6990dee0ae23130c95f0b16d8953b2db
  - logs/run-sens-nocall.log sha256=e890cb76e409a0e02fe0cdfffc12e33a0c6f5fdab117eb7ac6a2992c786df589
  - logs/run-task-001.log sha256=16e1fb8dff009a1b76ca18656ddcd16b77bb9053df172af752b6f710a927e9f7
  - logs/run-task-002.log sha256=fe9bd6fc5beff49335b320bb4553218edbede8271d97def8f7832db31952a689
  - logs/run-task-003.log sha256=b8fe9e714fe1240c8daf5c95ec99517c9c73041c77474ea5c1062e89a9e8a385
  - logs/sensitivity-summary-first-misparse.log sha256=4505f45105f545e7062b9b5e2be982a533f6d2f00bd01df8434341e4f2ac1cc5
  - logs/sensitivity-summary.log sha256=1094951f2da832e6eb6e73856174cadfe9961e3289c73566f97d902178fbdc7e
  - logs/task-start-compat-step26.log sha256=6bf2ae05f738fba22867de21430cc3b1e02e6c9cc3c86d0a08ff96ce5930643a
  - logs/task-summary.log sha256=5a0f37bb86a40999a8fbaca6aef30663d8c7061944c0508298550cf530706998
  - logs/unsupported-summary-first.log sha256=de2e045db49150e14e9a9b12acdaa62cefb80ca071f10d874ed8b1171a4b23b5
  - logs/unsupported-summary.log sha256=ab65f3bd44596f7cfc69ec0e26600b956805ea04ba44dc87ce684acc87ef655a
  - logs/verify-step26-first-failed.log sha256=f4dbec42ccd78f93b148cf287ba2abba2e8de6a5795319cdb6615f9439b47e41
  - logs/verify-step26.log sha256=454b194da28c1c86dfde962d34ab15010959a42989e2650b64f05574f2fdc627
  - check-receipt-step26-ready.md sha256=2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f
  - check-report-step26-r1.md sha256=babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6
  - step26-clr-root-lifecycle-observation.md sha256=3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7
  - step26-clr-root-lifecycle-round1.md sha256=8f00cae859c24834a086796b3db0d39e22c703d172155b2860d541cf4348b3ff
  - logs/round1-binding-step26.log sha256=de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f
  - build/host-out/TaskOnlyHost.dll sha256=16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e
  - evidence_round1_26.py sha256=e1d6d9caae2d017826d406b0769f81c2445c06793dd8e3472a7da9779adfa205
  - round1_status26.py sha256=e4d3c2f97df67834c61a096a369a4ad0b8a837e000665c8ac793ccc106f39352
  - copy_checkpoint_round1_26.py sha256=c4778c624254b102a4fbff1d1acffe7173670eab8ea762e26f50de4b75e3f3fc
  - build_packet26.py sha256=407ed183ef589bd59775ad21e6a7f022448282bf6591076c0d8344d2166a6309
  - freeze_status26.py sha256=fef1c827e7dddd9eb27b949bea3e7655d4af327334090cc822411af8efe793b5
  - copy_checkpoint_freeze26.py sha256=db5bab244bf89f3d838a2700d00604db209cfa41d857a27cf963356c387f0660
  - build_ready_receipt26.py sha256=d643f42e6a0a9431ad501e627338cb3024ac24eb34ea02f01c8a008fb7c8551c
- Evidence pointers (full logs under evidence root, not summaries):
  - step26-clr-root-lifecycle-round1.md — round-1 evidence report (pinned sources, binding list, preserved limits).
  - step26-clr-root-lifecycle-observation.md — independent scout observation (also inline above).
  - logs/round1-binding-step26.log — read-only binding computations (pair/pins/DLL/source anchors/trace fragments; also inline above).
  - check-report-step26-r1.md — prior CHECK r1 verdict (also inline above).
  - observation-step26.md, do-report-step26.md — original frozen candidate claims/evidence (105-TASK-ONLY-1/2 met at r1; metadata binding, generated IR, 3 traces, same-path control, integer slice, refusals, pinned toolchain).
  - logs/run-task-001..003.log, logs/task-summary.log, logs/metadata-*.log, logs/sensitivity-summary.log, logs/int-summary.log, logs/unsupported-summary.log, logs/verify-step26.log (49/49 PASS), logs/compat-step26.log, logs/task-start-compat-step26.log, logs/artifact-manifest.log, logs/env-tool-identity.log — original run evidence (unchanged since freeze).
  - ../logs/external-checkpoint-copy-round1-step26.log — cp/cmp exits 0, both sha256 23841128…fb1b795a, sizes 1038062/1038062, HEAD/branch recorded; pair attested above (literal).
  - ../logs/external-checkpoint-copy-freeze-step26.log — original freeze pair 23760905…e3d18b098 (superseded by the round-1 pair above for status identity; candidate pins unchanged).
- Limits (unchanged): isolated prototype route only; Task-only obtain path with interactive-style fixture gate; await/continuation, suspension inference, cross-thread migration, completed fast-path, failure/cancellation and races remain unclaimed preserved requirements of #105; round 1 reran nothing and created no low-level CLR trace.

<!-- end CHECK handoff -->
