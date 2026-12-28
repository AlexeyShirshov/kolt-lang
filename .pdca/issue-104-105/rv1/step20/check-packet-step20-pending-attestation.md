# CHECK packet — Step 20 PENDING primary attestation (NOT a ready receipt)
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

- Packet kind: Step 20 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 931e353f53a6879b3202f5ff6c87d1bf0952717e.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 20): .pdca/issue-104-105/rv1/step20/.
- Counters (from status): N=20, r=1, n=1/3; contract rv1. Step 19 closed N=19/r=1/n=1/3 @931e353 preserved. Defect history: none for Step 20 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 20 only, overlay pdca-coder. ONE reproducible separated allocation report for successful real uv_fs_read through the generated coroutine in the single accepted O0/direct/small configuration from Step 17. Mandatory #104 remainder (handwritten LOC split, libuv worker-pool caveat text, ABI/GO-NO-GO conclusions, sync baseline #62) stays open; #105 not opened.
- Treatment (exact): common input accepted Step17 post-lowering sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; O0=`opt -passes=default<O0>` + verify + `llc -O0` (pic x86_64-pc-linux-gnu), pinned LLVM14 absolute paths with LD_LIBRARY_PATH caveat for extracted tools; o0.ll/o0.o byte-identical to Step17 canonical run-001 (pins below). Host20 (`g++ -std=c++20 -O2 -Wall -Wextra -Werror host20.cpp o0.o -o host20 -luv`, NO --wrap) identical in all runs; seed=67 warmup=20 measured=100; sequential processes. Canonical exe sha256 38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1 (24136 B), alloctrace.so sha256 bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4 (47200 B), byte-identical across runs 001-003.
- Scenario per iteration (claimed): ITER_BEGIN (preparation incl. field reset + buffer memset) -> call_entry_direct_small -> ramp frame malloc -> adapter_submit_read (SUBMIT_BEGIN/END around uv_buf_init+uv_fs_read rc) -> coro.suspend return (RAMP_RETURN done_before=0) -> YIELD/stage INFLIGHT -> uv_run worker completion -> CALLBACK_BEGIN result=20 -> REQ_CLEANUP (uv_fs_req_cleanup) -> OUTCOME tag=1 count=20 -> RESUME (done_after=1, generated store=true) -> DESTROY (frame freed) -> ITER_COMPLETE ok=1. uv_fs_open before iteration 0 and uv_fs_close after the last iteration are OUTSIDE the per-read boundary (once per process); warmup iterations 0-19 excluded by SNAPSHOT at iteration=20; denominator = ok=1 iterations >=20 = 100/run. Every window's 14-mark sequence is asserted by runner.
- Accounting means (DO claims; CHECK judges): LD_PRELOAD interposer alloctrace.so intercepts PLT malloc/calloc/realloc/free/memalign/aligned_alloc/posix_memalign/valloc/pvalloc/strdup/strndup/reallocarray process-wide (exe + libuv loop + libuv workers), records 136B entries (seq, func, requested size, ptr/oldptr, tid, iter/stage, caller0=exact wrapper return address, caller1/2=backtrace used only when caller0 is non-exe, module headers from dl_iterate_phdr). Host emits marks only (weak symbols; no printf/string allocation in window; static Op). seq order == file order (spinlock). Dropped-reentrant counter: 10 at SNAPSHOT, unchanged at HOST_END in every run (0 after snapshot). Classification is a partition with priority frame(ramp caller + ptr==handle) > request(uv_fs_read bufs heap-copy callsite) > buffer(ptr==embedded buffer) > libuv(caller0 libuv, or caller1 libuv when caller0 non-exe; loop/worker sublabel by tid) > adapter(exe adapter_/host caller) > unattributed; frees inherit the producing allocation's category. Shared storage counted once: frame event once by ptr==handle; uv_buf descriptor copy inside req is memcpy into embedded storage, not an allocation; Op embedding listed once structurally.
- DO-observed results (claims to judge): measured per successful read in EACH run (and pooled 300): frame alloc=1.000000/40.000000 requested bytes, frame free=1; request=0/0, buffer=0/0, adapter=0/0, libuv=0/0, unattributed in windows=0/0 (alloc/bytes). Spread degenerate: every measured iteration frame=1x40B (caller suspend_read_small+32, phase entry_pre_submit), all other categories 0. Warmup (context): frame 20x40B, others 0. No event with tid != loop tid exists in any whole-process trace. Frame free matched 1/read via ptr inheritance.
- Structural embedding (claimed, from HOST_START + libuv disassembly in run logs): static Op 1704B; read_req uv_fs_t 440B @480 (open @40, close @920, same objects reused all reads); buffer capacity 64B @1365; uv_buf_t 16B @1432; payload 20B/read is fixture length, not an allocation. System libuv 1.43.0 (/lib/x86_64-linux-gnu/libuv.so.1.0.0 sha256 553416c6997adcb8b61eb6a15747736f5deccc6a79e5dca0e7747ba96703c750): uv_fs_read with nbufs<=4 (cmp $0x4,%r8d) memcpy's bufs into embedded req+0x178 (our nbufs=1); heap bufs copy only in nbufs>4 branch (callsite present, return offsets logged); threadpool queue node embedded @req+0x168.
- Zero vs unobservable (required): zeros above are measured zeros WITHIN interposed PLT coverage, for request/buffer additionally forced by embedded/reused storage on this call path. Explicitly NOT observed by this means (unknown, not zero): glibc-internal allocations not crossing a PLT entry point (internal allocator users incl. stdio growth inside libc), ld.so internals, pthread internals/thread stacks (mmap), mmap allocations generally, libuv allocations through a libc intermediary deeper than caller1 (would fall to unattributed; none occurred in windows), allocations in submit-rejected/generated-cleanup branches (not taken on success path; generated-cleanup count=0), whole-process startup/open/close/threadpool-init allocations (outside per-read windows, present in traces, excluded by boundary). Worker execution of the read itself is libuv threadpool mechanism (embedded queue in disassembly); the tid performing pread is NOT directly logged — the claim is only that worker-tid PLT allocations in windows are zero, with a positive-control probe proving off-loop INFLIGHT allocations are observable.
- Probes: worker_probe (spawned thread mallocs 1234/77B during INFLIGHT stage -> both events observed off-loop tid, stage=2 iter=0); wrong-seed seed=0 (host exit 1 expected-negative, 0 successful, frame 40B still observed); no-preload (host exit 0 OK but trace absent = unobservable, never a measured zero).
- Comparison with Step 17 frame-only (context only): same byte-identical o0.o/fixture/seed/series; Step17 frame 1/read 40B via --wrap ramp-window, caller offset 32; Step20 definitions differ (interposer + handle/caller), host differs as declared. Not an equivalence proof; no pooling across definitions.
- Criteria sources: boundary PLAN inline above (104-READ-ALLOC-1..3; from 104-E3/104-ST3). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d47ebe0bdffe3nyH6tkkxyjWyr. Independence is driver's to verify.
- Frozen candidate pins (sha256):
  - src/host20.cpp sha256=3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7
  - src/alloctrace.c sha256=56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a
  - run_alloc20.py sha256=6f7175a35a990a62aabe7c42d72cda5fb617f91dbe7e499ce0f968106e966b53
  - verify_step20.py sha256=31caeb5990240084767cef89c1300d0678548d1d764da70065e4885d12651e48
  - probe_semantics20.py sha256=6f4a96fe0fad015672140b0e4aa0aff64df9d6575efbac42c89cd579c51f1c99
  - collect_compat20.py sha256=d6c9a25becb3a3a51099f6476b9c2ad294fa1d3d35c6e9df1575cfa8f067efd9
  - probes/worker_probe.cpp sha256=47e27844e20a03f6e6712cacac23d4be9b6589b76076cd452b9bbb24d7cb8f8a
  - observation-step20.md sha256=0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f
  - do-report-step20.md sha256=8b40c012828e06443c0d2098255346e24f3a03cbaea3cb722f1cdb80e3c4dea6
  - build/run-001/o0.ll sha256=7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88
  - build/run-001/o0.o sha256=f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0
  - build/run-001/host20 sha256=38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1
  - build/run-001/alloctrace.so sha256=bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4
  - build/run-001/trace.bin sha256=d2a9f6d53e7f77718683336c524d0636209b273401e33999042f66107857d8f6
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
- Evidence pointers (full logs under evidence root):
  - logs/run-step20-run-001/002/003.log — 73/73 PASS each (llvm versions/g++ versions, opt/llc/nm/objdump exits, libuv disasm structure, interposer+host builds, host run exit 0 seed=67 warmup=20 measured=100, binary traces build/run-00X/trace.bin, measured/warmup tables, phase split, spread, dropped counters). logs/run-step20-run-001-first-failed.log (+v2/v3) — pre-freeze tooling iterations (interposer compile atomic type; backtrace caller0 wrong frame; backtrace skips frame-less ramp), final candidate byte-identical across runs.
  - logs/verify-step20.log — 58/58 PASS independent recomputation from artifacts (own classifier on traces, pins, cross-run byte identity, runner-log/analysis agreement, libuv structure; no read reruns).
  - logs/probe-semantics-step20.log — 13/13 (worker positive control off-loop INFLIGHT allocations observed; wrong-seed expected-negative; no-preload unobservable). logs/probe-semantics-step20-first-failed.log — probe parser KV line-combining bug first pass.
  - logs/compat-step20.log, logs/task-start-compat-step20.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (19 commits, 814 paths .pdca-only, ignored step20 = 43 at compat recording).
  - observation-step20.md / do-report-step20.md — boundary, accounting coverage, partition rule, structural embedding, per-category results, worker scope, explicit gaps/remainder, reproduction.

<!-- end CHECK handoff -->
