# CHECK packet — Step 26 PENDING primary attestation (NOT a ready receipt)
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

## Cycle brief

mode: candidate

- Packet kind: Step 26 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 84ab475fca4be204e7c899d75e1e1676336166f1.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 26): .pdca/issue-104-105/rv1/step26/.
- Counters (from status): N=26, r=1, n=1/3; contract rv1. Step 25 closed N=25/r=1/n=1/3 @84ab475fca4be204e7c899d75e1e1676336166f1 preserved (synchronous integer slice only accepted, #105 whole NOT accepted, calls/Task/suspension not checked, campaign not done); outgoing Step 25 writer ses_d477e6318ffegcJ4HxBXmAsPqQ idle/manual, no live handles. Step 26 opened by fresh sole writer ses_d476c309cffehcgp4mmVAYy3T3 against primary-attested boundary pair sha256 95bbb1104db0e30226bd9fc29ce51cf5fde5d62a07c54521842d2f71367e2291 (cmp exit 0, 1007256/1007256). Defect history for Step 26: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 26 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE Task-only path (105-TASK-ONLY-1..3): a function from actual .kolt source calls InteropProbe.Reader.ReadAsync(): Task<int> from generated native code and returns an opaque handle to the still-pending Task WITHOUT suspension; handle roots the same managed Task while usable and is released exactly once after last use. Await/migration and all remaining 105-T/P/M/E/D/S are NOT credited; no pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-TASK-ONLY-1..3, from 105-T, 105-P1..4, 105-D4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_task_native.py` is a general parser/emitter for the documented two-shape subset; a Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration (inspector on System.Reflection.Metadata over both the pending fixture and the preserved Step 24 dll: resolved Task`1/System.Threading.Tasks/I4 identity equal; raw blob differs only in the assembly-local coded TypeRef row byte 15 vs 14 — first raw-blob failures preserved). (2) Generated IR declares @kolt_clr_reader_read_async and obtainTask calls it then returns ordinarily; opt/llc/nm/link exit 0; no llvm.coro intrinsics in IR. (3) Three fresh host processes: InvocationCount 0 before registration AND after registration, 1 only inside the generated call (CALLBACK_AFTER_READER pending=True sameAsLast=True); HOST_STATE_AFTER_RETURN=Pending strictly before HOST_COMPLETING_GATE; Pending again after forced GC on the same handle; after gate the same handle Completed/result=35 (managed observer only, labelled); release first=1, second=0 with count staying 1, query after release Missing. (4) Same-path sensitivity: identical argv/paths/signature/bridge/host, only body differs — call body invocations=1/bridge=1 vs return-0 body invocations=0/bridge=0 with no BRIDGE_ENTER. (5) Integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 25/24 artifacts hash-checked unchanged. (6) Six negative/binding probes exit 1 unsupported with no output. (7) Verify 49/49 PASS (first pass 47/49 preserved, verifier-only defects); compat + task-start PASS backward-compatible.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d476c309cffehcgp4mmVAYy3T3. Independence is driver's to verify.
- Frozen candidate pins (sha256):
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
- Evidence pointers (full logs under evidence root):
  - observation-step26.md — route, fixture/metadata binding (incl. coded-row explanation), generated IR, ordered traces, handle lifetime, sensitivity, negatives, recipe, limits/non-claims.
  - logs/run-task-001..003.log + logs/task-summary.log — canonical ordered traces (return-before-completion).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control.
  - logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json — exact resolved CLR declaration.
  - logs/compile-*.log, opt-verify-*.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 6 rejections.
  - logs/first-runner-failed/, logs/sensitivity-summary-first-misparse.log, logs/verify-step26-first-failed.log — preserved first failures.
  - logs/verify-step26.log — 49/49 PASS; logs/compat-step26.log, logs/task-start-compat-step26.log — backward-compatible PASS.
  - do-report-step26.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
