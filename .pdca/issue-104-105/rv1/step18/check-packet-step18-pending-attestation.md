# CHECK packet — Step 18 PENDING primary attestation (NOT a ready receipt)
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

## Overlay: pdca-coder sections applicable to Step 18 (verbatim)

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

## PLAN Step 18 boundary (complete, verbatim)

# PLAN — открыть шаг 18: измерить suspend/resume без файлового I/O

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-coder`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #104/#105 не меняются.

**Принятая опора.** Шаг 17 закрыт (`N=17/r=1/n=2/3`), чистый локальный HEAD `89882b0c507611050b570f3dcdaafe3db48c3c90`. Приняты восемь ячеек O0/O2 × direct/runtime-indirect × две ABI-совместимые цели на реальном чтении, включая код и frame-метрики. Эти прогоны не дают изолированного времени suspend/resume. Шаг 15 дал управляемый native completion hook без `uv_fs_read`, но не замер времени. Принятые шаги не переоткрывать.

## Результат и приёмка шага 18

**Одна сопоставимая серия измерений времени suspend/resume на восьми вариантах принятой матрицы, с управляемым завершением вместо файлового I/O.** Измеряется исполнение сгенерированной корутины, не standalone host и не рукописная подмена. Основание — `104-O2`: изолировать suspend/resume, чтобы файловая задержка не скрывала эффекты компиляции.

| ID | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-ISO-TIME-1` | Все восемь вариантов выполняют один и тот же контролируемый сценарий: корутина уступает управление, подготовленный исход публикуется после подтверждения yield, та же frame действительно возобновляется один раз и выдаёт проверенный результат. В обоих уровнях выполнен coroutine lowering; runtime-indirect остаётся косвенным **в измеряемом коде**. | Артефакты сборки, машинный код и наблюдения запуска связывают ячейку, выбранную цель, yield и resume. Источник completion указан явно: этот путь не вызывает `uv_fs_read` и не ждёт libuv worker pool. |
| `104-ISO-TIME-2` | Для каждой ячейки получено время в **нс на подтверждённую пару suspend/resume**: интервал от вызова entry до возврата приостановленной корутины хосту плюс интервал от вызова resume до возврата из продолжения. Промежуток ожидания между ними не входит. | Зафиксированные при замере границы интервалов, длительности и число проверенных пар позволяют отличить стоимость этих участков от времени всей операции. Явно указано, какие dispatch, allocation, adapter или validation операции попали внутрь границ; результат не называется временем одной инструкции. |
| `104-ISO-TIME-3` | Сравнение использует одинаковые границы, входные данные, порядок completion и условия запуска во всех ячейках. Отчёт показывает повторные наблюдения после прогрева, разброс и предел различимости измерений. | Сырые длительности, знаменатели и условия позволяют сопоставить результаты и оценить влияние таймера, измерительного кода и шума. Компиляция, startup, прогрев, подготовка completion между интервалами и отдельный destroy вне границ не входят. Неразличимая на фоне шума разница так и отмечается; порога ускорения нет. |

DO выбирает реализацию контролируемого завершения и средство измерения, CHECK — способ доказательства. Recipe фиксирует фактические команды, exit codes, версии и target. Результаты этой серии нельзя выдавать за задержку реального чтения.

**Обязательный остаток #104:** native stack для entry/resume/destroy отдельно от persistent frame, с различением статических оценок, наблюдённых пиков и неизвестных границ; полный раздельный учёт затрат на чтение; handwritten LOC и оговорка о libuv worker pool; итоговые выводы об ABI, рекомендация и оценка интеграции; синхронный baseline #62. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Среда:** закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`), без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath. Не полагаться на системный `llvm-config` или `PATH`.
- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без CLR/Kolt-интеграции, изменений штатной сборки, production-кода или тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций или публикации. Outgoing ACT фиксирует **`N=17 → N=18` до открытия шага новым executor**. Вести `.pdca/status/issue-104-105.md` и свидетельства под `.pdca/issue-104-105/`; назначенный внешний checkpoint обновить и использовать после независимой аттестации primary.

**Передать executor шаг 18 с `pdca-coder`.**

## Cycle brief

mode: candidate

- Packet kind: Step 18 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 89882b0c507611050b570f3dcdaafe3db48c3c90.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 18): .pdca/issue-104-105/rv1/step18/.
- Counters (from status): N=18, r=1, n=1/3; contract rv1. Step 17 closed N=17/r=1/n=2/3 @89882b0c5 preserved. Defect history: none for Step 18 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 18 only, overlay pdca-coder. ONE comparable suspend/resume timing series on the same eight generated matrix variants with controlled completion after acknowledgement instead of file I/O. Native stack, total read costs and #105 out of scope.
- Treatment (exact): common input accepted Step17 post-lowering sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; O0=`opt -passes=default<O0>`+`llc -O0`, O2=`opt -passes=default<O2>`+`llc -O2` (pic x86_64-pc-linux-gnu), pinned LLVM14 absolute paths with LD_LIBRARY_PATH caveat for extracted tools; objects/IR byte-identical to Step17 canonical (pins below). Host identical g++ -O2 both variants, linked WITHOUT -luv/--wrap; seed=63 warmup=500 measured=2000; cell order O0(direct/small,direct/large,indirect/small,indirect/large) then O2 same; sequential processes.
- Hook: adapter_submit_read returns 0 source=HOOK, never calls uv_fs_read; no file in argv; executable/object undefined symbols contain no uv_*; LIBUV_CALLED_TOTAL=0/READ_CALLBACK_TOTAL=0 asserted per cell. Publish happens AFTER pending acknowledgement (yield_confirmed), writes tag=1 count=15 first='h' payload `hook-step18-ok\n` into the operation record.
- Intervals: entry_ns t0(before entry call)->t1(after suspended return); resume_ns t2(before adapter_resume_or_destroy(handle,false))->t3(after continuation return); pair_ns=entry+resume ns per confirmed pair. gap_ns=t2-t1 (ack/publish prep) excluded; destroy separately timed after t3, excluded; printf TIMING between iterations excluded. Inclusions per interval are enumerated in observation-step18.md and run logs (dispatch, malloc, adapter calls/getters, validation, timestamp capture). Result is not time of one instruction.
- Indirect ENTRY proof: call_entry_indirect machine code `callq *%rax` at O0/O2 (objdump in logs), runtime selected_fn_ptr equals chosen ramp ptr in every TIMING line; resume dispatch via frame table is a separate path inside resume_ns only.
- Criteria sources: boundary PLAN inline above (104-ISO-TIME-1..3; from 104-O2). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d481fa8eeffecjHp6uiqWj3o46. Independence is driver's to verify.
- Known limits (DO claims): timer floor ~21 ns min / calibration median 22-32 ns, observed quantum ~11 ns; direct-vs-indirect and O0-vs-O2 median differences within ~1-2 quanta are NOT claimed distinguishable; one whole-process noisy cell (run-003 O0/direct/large pair median 152 ns) preserved not excluded; native stack/total read costs/#105 not claimed.
- Frozen candidate pins (sha256):
  - src/host.cpp sha256=8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9
  - run_timing.py sha256=723ca54f29ab133dbd305f984b6c31a97d4d8bd5ccc9a11b2519927c70dd9068
  - verify_step18.py sha256=4028af7042832327152e1d512f877f21b927ef8408e305c87c206f441b9b67cc
  - probe_wrongseed.py sha256=bfacfcd5296bf171354ef2fa46ec2483c471b3e0211d45849ed266aaa5fe0cb9
  - collect_compat18.py sha256=5632a07cf6e8f570a7f97cabf7829e82655c2e93ddd8681ef52aa7fc6e4ca9b9
  - observation-step18.md sha256=aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8
  - do-report-step18.md sha256=a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5
  - build/run-001/o0.ll sha256=7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88
  - build/run-001/o2.ll sha256=6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b
  - build/run-001/o0.o sha256=f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0
  - build/run-001/o2.o sha256=63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925
  - build/run-001/host-o0 sha256=f654e9da2007e0fc8e9de0bfbdef1b8cdccff043dfe0fb94ab5833ebdb72d23f
  - build/run-001/host-o2 sha256=f36ebd965a6e83378fc5cc1bd0cb9f2346a795901c5610922ea1c34eab1e9380
  - logs/run-step18-run-001.log sha256=862da960eb8d7a77bafcf89ec646cd25c4be6b6c72571b7f398382b78ecd8dd8
  - logs/run-step18-run-002.log sha256=1fc24d096202aea29d3900351bb0e03d933ed367d51cde79d92c08d93aaa0b91
  - logs/run-step18-run-003.log sha256=84e106984f53aac76d6e83f2b2eeb493cc019c70d6d734002eb4de14ccd3a73b
  - logs/verify-step18.log sha256=0489d99488f2b0359b1b89ce7c7ad938723fc68b10aaedebea6f77431a55e410
  - logs/verify-step18-first-failed.log sha256=bd32d1c34b6f476fa0d2a9cac6736e5adac5b4862538b47643f5844105532d22
  - logs/probe-wrongseed-step18.log sha256=3b8e56b2b8d3a6aee45ab696b0446d8f59c2a1b6b86e2fc16acec1b1b767ddc0
  - logs/compat-step18.log sha256=3fea30f068580538045b18ce75e9266917a41f68ff581fbdb3014c9d264a5b4e
  - logs/task-start-compat-step18.log sha256=ad9ab2c9bf85e93a9cfb78ec8ad7ab95decf940c1410633139434a17ee1486fe
- Evidence pointers (full logs under evidence root):
  - logs/run-step18-run-001/002/003.log — 190/190 PASS each (opt/llc/objdump/nm exits, host builds, 8 cells exit 0, raw TIMING lines + recomputed stats/sums; denominators 2000 confirmed pairs/cell).
  - logs/verify-step18.log — 278/278 PASS independent recomputation from raw TIMING lines + objdump/nm re-reads (no timing reruns). logs/verify-step18-first-failed.log — verifier's own first 277/278 (probe-log text check bug), candidate unchanged.
  - logs/probe-wrongseed-step18.log — 15/15 expected-negative (generated result_valid=false, exit 1, zero confirmed pairs).
  - logs/compat-step18.log, logs/task-start-compat-step18.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (17 commits, 709 paths .pdca-only).
  - observation-step18.md / do-report-step18.md — boundary definitions, inclusions, tables, limits, reproduction.

<!-- end CHECK handoff -->
