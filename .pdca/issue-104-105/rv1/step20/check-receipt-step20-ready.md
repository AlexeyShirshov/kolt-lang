# CHECK receipt — Step 20 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=20/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-20 freeze checkpoint pair (N=20/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step20.log`)
- cmp exit 0; sizes 782570/782570; mtimes 2026-12-27 20:25:08 +0500 / 20:25:10 +0500.
- Git: ahead 1 (step-19 local commit 931e353f5, not pushed); only status file modified-uncommitted; no step-20 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c692ecd5…20628e8b, superseding 98ca691b… pair.

Proceed with independent CHECK of the frozen step-20 candidate (separate allocation accounting on real reads, O0/direct/small: 3 series × 100 successful reads after warmup — exactly 1 frame allocation and 40 requested bytes per read; for request/buffer/adapter/libuv no new allocations registered within the observed interception window — reported as zero within coverage, explicitly NOT proof of absence of calls outside interception; total counted once, no double-counting — as reported). No commit before acceptance; no push/PR without fresh approval.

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

## Overlay: pdca-coder sections applicable to Step 20 (verbatim)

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

## PLAN Step 20 boundary (complete, verbatim)

# PLAN — открыть шаг 20: раздельный учёт аллокаций реального чтения #104

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-coder`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #104/#105 не меняются.

**Принятая опора.** Шаг 19 закрыт (`N=19/r=1/n=1/3`), чистый HEAD `931e353f53a6879b3202f5ff6c87d1bf0952717e`. Его наблюдения о native stack относятся к управляемому completion без libuv и не являются worst case. Шаги 16–17 уже измерили **frame** на реальном чтении: `1 allocation/read`, `40` или `72` запрошенных байта на чтение. Это не раздельный учёт request, buffer, adapter и libuv. Принятые шаги не переоткрывать.

## Результат и приёмка шага 20

**Один воспроизводимый раздельный отчёт по аллокациям успешного реального `uv_fs_read` через сгенерированную корутину.** Для этого шага достаточно одной принятой конфигурации **O0 / direct / small** из шага 17. Остальные ячейки не нужно повторять для закрытия этой части `104-E3`.

| ID / источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-READ-ALLOC-1` — из `104-E3`, `104-ST3` | Выполнены повторные серии одной нагрузки после прогрева. В выборку входят подтверждённые успешные чтения через реальный libuv с исполнением сгенерированного продолжения и корректным завершением. Границы учёта охватывают ресурсы операции от подготовки до cleanup. | Сведения о конфигурации, числе чтений и стадиях операции отличают измеряемую серию от прогрева, standalone host и hook без файлового I/O. Отдельно указано, входят ли в границу файловые open/close и какие ресурсы переиспользуются между чтениями. |
| `104-READ-ALLOC-2` — из `104-E3` | Отчёт раздельно показывает **число выполненных выделений на чтение** и **запрошенные байты на чтение** для frame, request, buffer, adapter и libuv internals в пределах наблюдаемого охвата. Общая аллокация, содержащая несколько ресурсов, учитывается один раз. | Наблюдения, полученные во время запуска, связывают выделения, размеры и категории с измеренной серией. Встроенное или заранее выделенное storage отделено от новых allocations; размер структуры, размер heap-блока и пик памяти не подменяют запрошенные байты. |
| `104-READ-ALLOC-3` — из `104-E3` | Отчёт указывает охват, разброс по сериям и пробелы атрибуции, в том числе для libuv и его worker threads. Подтверждённое отсутствие выделений отличается от ненаблюдаемого вклада. | Сырые счётчики, число чтений и описание охвата позволяют воспроизвести нормализацию и отличить измеренный ноль от пропуска. Неатрибутируемые события и неизвестные границы указаны явно, а не распределены по категориям предположительно. |

**Семантика замера:** знаменатель — число завершённых успешных чтений в измеренной серии. Компиляция, startup и прогрев исключены; влияние измерительного кода и границы учёта повторных выделений описаны. Сопоставлять с frame-only результатом шага 17 только при совпадающих условиях и определениях. Порога экономии нет. DO выбирает средство учёта, CHECK — доказательство; рецепт сохраняет фактические команды, exit codes, версии и target.

**Обязательный остаток #104:** handwritten LOC отдельно для IR generation и runtime glue, оговорка о libuv worker pool, итоговые выводы об ABI и GO/NO-GO с оценкой интеграции, синхронный baseline #62. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Среда:** закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`), без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath. Не полагаться на системный `llvm-config` или `PATH`.
- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений штатной сборки, production-кода или тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=19 → N=20` до открытия шага новым executor**. Вести `.pdca/status/issue-104-105.md` и свидетельства под `.pdca/issue-104-105/`; назначенный внешний checkpoint обновить и использовать только после независимой аттестации primary.

**Передать executor шаг 20 с `pdca-coder`.**

## Cycle brief

mode: candidate

- Receipt kind: Step 20 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step20-pending-attestation.md` sha256 c41a42af95f5902b34b267184c2845f5e6437f5b02e23f01394e68b19bddcaac preserved unchanged in place).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b, == external copy, cmp exit 0 — attested above)
- Evidence root (Step 20): .pdca/issue-104-105/rv1/step20/
- Form/scope: pdca-incremental campaign issue-104-105, Step 20 only; overlay pdca-coder; ONE reproducible separated allocation report for successful real uv_fs_read through the generated coroutine in the single accepted O0/direct/small configuration from Step 17 (repeated post-warmup series; denominator = completed successful measured reads; compilation/startup/warmup excluded). No savings threshold. Comparison against the Step 17 frame-only result only under matching conditions/definitions. Mandatory #104 remainder (handwritten LOC split for IR generation vs runtime glue, libuv worker-pool caveat, ABI conclusions and GO/NO-GO with integration estimate, sync baseline #62) stays open; #105 not opened.
- Treatment definition (exact): common input = accepted Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (pre sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; gen17 sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638). O0 = `opt -passes=default<O0>` + verify + `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`; o0.ll/o0.o byte-identical to Step 17 canonical run-001 (pins below). Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; no provisioning/downloads/sudo/external new tools. Host20 build (identical all runs): `g++ -std=c++20 -O2 -Wall -Wextra -Werror step20/src/host20.cpp <o0.o> -o host20 -luv` (NO --wrap); interposer: `gcc -O2 -g -fPIC -shared -fno-omit-frame-pointer -Wall -Wextra -Werror step20/src/alloctrace.c -o alloctrace.so -ldl -lpthread`; canonical artifacts (byte-identical across runs 001-003): host20 sha256 38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1 (24136 B), alloctrace.so sha256 bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4 (47200 B). Execution per run sequential: `LD_PRELOAD=<alloctrace.so> ALLOC_TRACE_PATH=<build/run-00X/trace.bin> <host20> <input.txt> 67 20 100` (seed 67, warmup 20, measured 100; fixture `libuv-host-step2-ok\n` 20 B, first byte = seed+41).
- Scenario per iteration (claimed): ITER_BEGIN (preparation incl. field reset + buffer memset) -> call_entry_direct_small -> ramp frame malloc -> adapter_submit_read (SUBMIT_BEGIN/END around uv_buf_init+uv_fs_read; rc in mark) -> coro.suspend return (RAMP_RETURN done_before=0) -> YIELD/stage INFLIGHT -> uv_run worker completion -> CALLBACK_BEGIN result=20 -> REQ_CLEANUP_BEGIN/END (uv_fs_req_cleanup) -> OUTCOME tag=1 count=20 -> RESUME_BEGIN/END (done_after=1, generated store=true) -> DESTROY_BEGIN/END (frame freed) -> ITER_COMPLETE ok=1 read_n=20. Exactly one resume/destroy/cleanup per iteration (host counters + mark sequence asserted by runner). uv_fs_open before iteration 0 and uv_fs_close after the last iteration are OUTSIDE the per-read boundary (once per process; their events sit in whole-process traces outside windows and enter no category). Warmup iterations 0-19 excluded by SNAPSHOT mark at iteration=20; denominator = ok=1 iterations >=20 = 100/run (equals host SUCCESSFUL_MEASURED_READS).
- Accounting means (exact, DO-owned): LD_PRELOAD interposer intercepts PLT malloc/calloc/realloc/free/memalign/aligned_alloc/posix_memalign/valloc/pvalloc/strdup/strndup/reallocarray process-wide (executable, libuv loop thread, libuv worker threads, libc, others — unlike Step 17 --wrap, libuv-internal PLT calls are visible). Records are 136B entries (seq, kind, func, requested size [calloc/reallocarray = nmemb*size], ptr/oldptr, tid, iteration/stage [TLS for host thread, atomic globals inherited by workers], caller0/caller1/caller2, plus MODULE header records from dl_iterate_phdr). caller0 = exact wrapper return address (__builtin_return_address(0) in the noinline interposed function) because generated ramp code has no .eh_frame and backtrace() skips it (observed in preserved first-failed iterations); caller1/caller2 from backtrace() are trusted by the classifier only when caller0 is non-executable. Emission under spinlock (seq order == file order); thread-local reentrancy guard; dropped counter exported: 10 at SNAPSHOT, unchanged at HOST_END in every run (0 added after snapshot; the 10 are startup/warmup coverage). Host emits marks only in-window (weak symbols, no printf/std::string/exception allocation in the loop; summary printf after HOST_END) and allocates no heap per read by construction (single static Op in BSS). Interposer adds backtrace+write work per event (timing not measured or claimed; sizes/success unaffected — all 360 iterations succeed under preload).
- Classification (partition, exactly one category per allocation event; frees inherit the producing allocation's category by pointer, realloc removes oldptr): (1) frame — caller0 in exe inside symbol suspend_read_small AND ptr==handle of that iteration; (2) request — caller0 in libuv at a uv_fs_read bufs heap-copy return site (nbufs>4 branch); (3) buffer — exe caller AND ptr==embedded Op buffer; (4) libuv — caller0 in libuv, or caller1 in libuv when caller0 is non-exe (loop/worker sublabel by tid); (5) adapter — exe caller in adapter_*/host window functions; (6) unattributed — everything else (libc-internal without libuv frame, instrumentation, other modules, ramp-other). Shared storage counted once: the frame event is counted once (host storing the handle is not a second allocation); the uv_buf_t copy libuv makes by memcpy into the request is not an allocation; Op/request/buffer embedding is one reused storage, listed structurally once and never added to requested bytes.
- DO-observed results (claims to judge): measured per successful read in EACH run (and pooled 300): frame alloc=1.000000, requested bytes=40.000000, free=1 (sublabel ramp+32, phase entry_pre_submit); request alloc=0 bytes=0; buffer 0/0; adapter 0/0; libuv 0/0; unattributed-in-windows 0/0. Spread degenerate: every measured iteration in every run has frame=1x40B and zeros elsewhere (runner spread tables; verifier recomputes). Warmup context (not in denominator): frame 20x40B per run, other categories 0. No calloc/realloc/memalign/strdup-class events recorded in measured windows at all. No event with tid != loop_tid exists in any whole-process trace (verifier). Frame requested bytes = malloc size argument; glibc usable chunk size, frame layout size (40B/align8 per accepted Step 17 for the byte-identical object) and peak RSS are NOT claimed and do not substitute requested bytes.
- Structural embedding (claimed, HOST_START in run logs + libuv disassembly in run logs): static Op sizeof=1704 (BSS, one per process); read_req uv_fs_t sizeof=440 @offset 480 (open_req @40, close_req @920 — same three objects reused every iteration); buffer capacity 64B @1365 (same array, memset per iteration); uv_buf_t sizeof=16 @1432 (uv_buf_init per submit); payload 20B/read is fixture length, not allocation or capacity. System libuv 1.43.0 (/lib/x86_64-linux-gnu/libuv.so.1.0.0 sha256 553416c6997adcb8b61eb6a15747736f5deccc6a79e5dca0e7747ba96703c750): uv_fs_read disassembly shows nbufs<=4 branch (cmp $0x4,%r8d) memcpy'ing bufs into embedded req+0x178 (our nbufs=1), heap bufs copy only in the nbufs>4 branch (callsite present; return offsets logged), threadpool queue node embedded @req+0x168.
- Zero vs unobservable (explicit): request/buffer/adapter/libuv zeros are measured zeros WITHIN the interposed PLT coverage, for request/buffer additionally forced by embedded/reused storage on this call path (nbufs=1 embedded branch; static Op). Explicitly NOT observed (unknown, never recorded as zero): glibc-internal allocations that never cross a PLT entry point (internal-allocator users incl. stdio buffer growth inside libc), ld.so internals, pthread internals and thread stacks (mmap), mmap allocations generally; a libuv allocation through a libc intermediary deeper than caller1 would land in unattributed (conservative gap; none occurred in windows); reentrant-capture drops before SNAPSHOT (10, startup/warmup — unattributed by construction, excluded by the snapshot boundary); submit-rejected/generated-cleanup branch allocations (not taken on the covered success path; generated-cleanup count=0); whole-process startup/open/close/threadpool-init allocations (present outside windows, excluded by the declared boundary). Worker execution: the tid performing pread is NOT directly logged; the claim is bounded to (a) no worker-tid PLT allocation/free events anywhere in the three traces, (b) the positive-control probe below proving off-loop INFLIGHT allocations are observable, (c) libuv threadpool queueing structure in disassembly.
- Semantic probes (claimed): (1) worker positive control — spawned thread mallocs 1234B and 77B while stage=INFLIGHT/iter=0; both events observed with tid != loop tid, stage=2, iter=0 (mechanism sees the exact worker situation); (2) wrong-seed seed=0 — host exit 1 (expected-negative), 0 successful iterations, ITER_COMPLETE ok=0, frame allocation 40B still observed; (3) no-preload — same host exit 0 RESULT OK with trace file absent (absence is unobservable, never a measured zero).
- Comparison with Step 17 frame-only (context only, not equivalence): same byte-identical o0.o, fixture, seed and warmup/measured counts; Step 17 frame = 1 allocation/read, 40 requested bytes/read, ramp caller offset 32 via --wrap ramp-window classification; Step 20 uses interposer + RA0/handle classification and a declaredly different host (static Op, marks-only window). Numerical coincidence under different definitions is context, not a control; no pooling across definitions.
- Counters (from status): Cycle N=20, Plan revision r=1, Attempt n=1/3, contract rv1. Step 19 closed N=19/r=1/n=1/3 (ACT completed, accepted, commit 931e353f53a6879b3202f5ff6c87d1bf0952717e); Steps 1-19 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 20 candidate — no product defect recorded (formal runs 73/73 x3). Pre-freeze tooling iterations preserved, final candidate byte-identical across runs: (1) first run FAIL — interposer compile error (atomic_int64_t in C) left preload missing (host ran trace-less); logs/run-step20-run-001-first-failed.log preserved; (2) second pass FAIL — caller0 taken from backtrace pointed into the interposer itself; logs/run-step20-run-001-first-failed-v2.log preserved; (3) third pass FAIL — backtrace skipped the frame-less generated ramp (caller attributed to call_entry_direct_small), fixed by exact __builtin_return_address(0) caller0; logs/run-step20-run-001-first-failed-v3.log preserved; (4) probe semantics first pass FAIL — probe's own KV parser on a combined line (probe printf split afterwards); logs/probe-semantics-step20-first-failed.log preserved. Campaign defect history (incl. closed Step 16/17/18 keys) preserved in status; no recurrence in this step.
- Criteria sources (exact refs): Step 20 boundary PLAN `.pdca/issue-104-105/rv1/plan-step20-boundary.md` sha256 450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f (104-READ-ALLOC-1..3, from 104-E3/104-ST3; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 19 @931e353f53a6879b3202f5ff6c87d1bf0952717e (step19 host sha256 42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721; step19 observation sha256 798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109) and Step 17 (`step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; `step17/ir/post-lowering.ll` sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; `step17/ir/pre-lowering.ll` sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; `step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; Step 18 host `step18/src/host.cpp` sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; Step 15 hook host sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 98ca691b40a7d51902acef7046ba29265e420e67ef0821ae6c8381f4cd756252 (cmp exit 0, 763660/763660; log `../logs/external-checkpoint-copy-boundary-step20.log`), superseded as current record by the attested freeze pair above. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen candidate (Step 20, source-bound; runs 001-003 IR/object/exe/interposer byte-identical by sha256, o0.ll/o0.o identical to Step 17 canonical run-001):
  - src/host20.cpp sha256=3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7
  - src/alloctrace.c sha256=56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a
  - run_alloc20.py sha256=6f7175a35a990a62aabe7c42d72cda5fb617f91dbe7e499ce0f968106e966b53
  - verify_step20.py sha256=31caeb5990240084767cef89c1300d0678548d1d764da70065e4885d12651e48
  - probe_semantics20.py sha256=6f4a96fe0fad015672140b0e4aa0aff64df9d6575efbac42c89cd579c51f1c99
  - collect_compat20.py sha256=d6c9a25becb3a3a51099f6476b9c2ad294fa1d3d35c6e9df1575cfa8f067efd9
  - build_packet20.py sha256=d4e947fc765f1fbc20e4abb220ae11a42bba0184aff2711c9e9a9bd5c4b2fd30
  - probes/worker_probe.cpp sha256=47e27844e20a03f6e6712cacac23d4be9b6589b76076cd452b9bbb24d7cb8f8a
  - observation-step20.md sha256=0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f
  - do-report-step20.md sha256=8b40c012828e06443c0d2098255346e24f3a03cbaea3cb722f1cdb80e3c4dea6
  - check-packet-step20-pending-attestation.md sha256=c41a42af95f5902b34b267184c2845f5e6437f5b02e23f01394e68b19bddcaac
  - build/run-001/o0.ll sha256=7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88
  - build/run-001/o0.o sha256=f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0
  - build/run-001/host20 sha256=38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1
  - build/run-001/alloctrace.so sha256=bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4
  - build/run-001/trace.bin sha256=d2a9f6d53e7f77718683336c524d0636209b273401e33999042f66107857d8f6
  - build/run-002/trace.bin sha256=1e2694783b7bd38819f8222b93ca3e4932d84f7fda8b18e43a30dacf471a090a
  - build/run-003/trace.bin sha256=5b7a9bab2799ea4770fdb42c5097809f0a40a888e7b82261b87a8ad9246ef150
  - logs/run-step20-run-001.log sha256=4ae4edf7d403b4084a37a781f206b58facd88eddd398c42c39e3654f74138125
  - logs/run-step20-run-002.log sha256=2c4350bb08ac573350ed0d1ccce065c5fd1ff3cd28212cdbb1704cc71bd93e00
  - logs/run-step20-run-003.log sha256=d2c4bceced81443760cd74a04db0dcfb9207229cadea08180e33c3de6ec8278a
  - logs/run-step20-run-001-first-failed.log sha256=52f0668549c3799516711badb452d483ef16a96b6a2316eb7acaaa551d3c9497
  - logs/run-step20-run-001-first-failed-v2.log sha256=37496ca35e20988f77cc0ffd5cb4c7b492e9d7b1a692b74e16a53ea2dff1fc4d
  - logs/run-step20-run-001-first-failed-v3.log sha256=63481e0ba00b55ec9e9b82b725752a49218d6f87225507853468a94726c6f783
  - logs/verify-step20.log sha256=24131ef60604b7f7358707bd380e1f97dea5d41f2520c4f9a183cab7c7265102
  - logs/probe-semantics-step20.log sha256=b02869e616a7756120452a1236212558703ddd2e8ad635bb14c434a48629afec
  - logs/probe-semantics-step20-first-failed.log sha256=7d8d68ad35b9f90eaf14e96d844bb410ab9a826e5325184b0787d976901bbcf1
  - logs/compat-step20.log sha256=714bf22b03c1321ec0820d305aa6e0f45a932f9e704a285755eecd894ae5dae3
  - logs/task-start-compat-step20.log sha256=c5d4133b8689a489ae715be2b78db01a2b79a18850d59faa04ed45965370a402
- Evidence pointers (all under evidence root; full logs and binary traces, not summaries):
  - logs/run-step20-run-001.log / -002.log / -003.log — per run: tool versions (llvm-config/opt/llc 14.0.0 with LD caveat, g++ 11.4.0, gcc, python3), opt/verify/llc exits 0, object inspections (llvm-nm -S/-u, llvm-objdump -dr) exit 0, direct-small caller shape in object disassembly, libuv uv_fs_read disassembly structure checks (nbufs<=4 cmp, embedded bufs @0x178, heap-callsite return offsets), interposer+host builds exit 0 with recorded argv (no --wrap), exe nm/ldd records, host run exit 0 (seed=67 warmup=20 measured=100; HOST_START structural sizes/offsets; summary KV incl. TRACE_DROPPED), binary trace build/run-00X/trace.bin persisted, measured/warmup category tables, phase split, per-iteration spread, dropped-at-snapshot/host-end values; checks 73/73 each. Vacuous-run guard: denominator asserted three ways (host KV, trace ITER_COMPLETE ok count, window count) and raw-event partition recount vs classifier sums.
  - logs/run-step20-run-001-first-failed.log (+v2/v3) — preserved pre-freeze tooling failures (interposer build atomic type + missing preload; backtrace caller0 indexing; backtrace skipping the frameless ramp). Final candidate after fixes is byte-identical across runs 001-003.
  - logs/verify-step20.log — 58/58 PASS (exit 0), no read reruns: independent recomputation from the three binary traces with the verifier's own classifier (totals per category, warmup frame, denominator, dropped zero after snapshot, worker-tid census over whole traces), pin hashes, cross-run byte-identity of exe/so/object/IR, runner-log MEASURED-line and analysis.json agreement, libuv embedded-branch re-check, probe-log and worker-trace reparse.
  - logs/probe-semantics-step20.log — 13/13 PASS: worker positive control (off-loop tid, stage=INFLIGHT iter=0, sizes 1234/77 observed), wrong-seed expected-negative (host exit 1, ok=0, frame 40B observed), no-preload (host exit 0 OK, TRACE_PRESENT=0, trace absent). logs/probe-semantics-step20-first-failed.log — preserved probe-parser first pass.
  - logs/compat-step20.log — backward-compatible vs HEAD 931e353f...: exit 0 PASS, touches confined to status + step20/, no test/src/production touches, accepted Step 9/10/15/17/18/19 product hashes unchanged.
  - logs/task-start-compat-step20.log — cumulative from a35bd10c...: exit 0 PASS; 19 commits (Steps 1-19); 814 tracked paths confined to .pdca/, no violations; ignored step20 inputs 43 at compat recording (count is at that log's recording time).
  - DO method notes: Context7 consulted before code — glibc (/websites/sourceware_glibc_manual_html_node: backtrace/backtrace_symbols_fd safety, dladdr/dl_iterate_phdr module ranges, dlsym RTLD_NEXT interposition) and libuv (/libuv/libuv: uv_fs_read async threadpool semantics, uv_fs_req_cleanup deallocates only libuv-owned memory). Time/suspend-resume duration is not measured or claimed (retained Step 18 timing evidence is separate and not reused); sequential single-read-at-a-time workload only.
  - Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
  - Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47ebe0bdffe3nyH6tkkxyjWyr. CHECK independence is the driver's to verify from trusted run metadata.
  - Known limits: zeros are bounded by interposed PLT coverage (non-PLT glibc/ld/pthread/mmap allocations unobservable — listed above, never written as measured zeros); caller1 attribution depth limited (caller2 recorded, unused); pre-snapshot reentrant drops (10) unattributed, zero added after snapshot proven by counter; worker pread tid not directly logged (bounded claim + positive control + disassembly queue structure); rejected/error branch allocations not covered; whole-process/startup/open/close/threadpool-init allocations outside the per-read boundary are excluded by definition, not zero in process; results under this toolchain/libuv 1.43.0/ABI/host only, x86_64-pc-linux-gnu, one sequential read at a time. Handwritten LOC, ABI conclusions/GO-NO-GO and sync baseline #62 remain #104 remainder; #105 not opened. Step 20 dir ~2.1MB bounded at observation time (packaging adds this receipt).

<!-- end CHECK handoff -->
