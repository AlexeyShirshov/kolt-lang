# CHECK receipt — Step 19 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=19/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-19 freeze checkpoint pair (N=19/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step19.log`)
- cmp exit 0; sizes 746852/746852; mtimes 2026-12-27 20:05:58 +0500 / 20:06:02 +0500.
- Git: ahead 1 (step-18 local commit 0cac535ee, not pushed); only status file modified-uncommitted; no step-19 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 6ef35be5…9e215783, superseding 11525daf… pair.

Proceed with independent CHECK of the frozen step-19 candidate (static estimates + observed native-stack peaks per phase across all 8 cells — entry 72–104 B, resume 56–120 B, destroy 8–120 B; persistent frame reported separately 40/72 B alignment 8; internal malloc/free contributions and upper bounds explicitly NOT established, peaks are NOT worst case — as reported). No commit before acceptance; no push/PR without fresh approval.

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

## Overlay: pdca-coder sections applicable to Step 19 (verbatim)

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

## PLAN Step 19 boundary (complete, verbatim)

# PLAN — открыть шаг 19: native stack для entry, resume и destroy

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-coder`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #104/#105 не меняются.

**Принятая опора.** Шаг 18 закрыт (`N=18/r=1/n=3/3`), чистый HEAD `0cac535ee3db86f8ab8969e720f68cd8e31b8f04`. Принята калибровка времени suspend/resume для конкретного стенда с управляемым completion, не для реального чтения. Она не устанавливает причины межпроцессных сдвигов, эффекты оптимизации или расход native stack. Layout `40/72 B`, alignment `8 B` из шага 17 относится к persistent frame, не к стеку. Принятые шаги не переоткрывать.

## Результат и приёмка шага 19

**Один сравнительный отчёт по native stack для entry, resume и destroy сгенерированной корутины на восьми ячейках O0/O2 × direct/runtime-indirect × small/large.** Использовать сопоставимое управляемое завершение без файлового I/O. Отдельно показать статические оценки, наблюдённые пики и неизвестные границы.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-STACK-1` — из `104-O1`, `104-O3` | В каждой ячейке фактически исполнены entry до приостановленного возврата, resume до возврата продолжения и destroy. Обе цели правильно возобновляются и освобождают ресурсы. В обоих уровнях выполнен coroutine lowering, а косвенный **входной** вызов остаётся косвенным в измеряемом коде. | Артефакты сборки и машинный код различают варианты; события исполнения связывают три фазы с той же операцией, frame и выбранной целью. |
| `104-STACK-2` — из `104-O3` | Для каждой фазы отдельно приведена статическая оценка расхода стека в байтах с указанной границей анализа. Непокрытые участки цепочки вызовов и неизвестные верхние границы обозначены явно. | Анализ привязан к сгенерированному машинному коду и охваченным путям. Оценка собственной функции отличима от оценки всей цепочки; неизвестный вклад не записывается как ноль. |
| `104-STACK-3` — из `104-O3` | Для каждой фазы и ячейки отдельно приведён наблюдённый пик дополнительной глубины native stack в байтах относительно исходного уровня перед вызовом на том же потоке. Persistent frame size и alignment указаны отдельно для соответствующего варианта. | Наблюдения, снятые во время исполнения, связывают исходный уровень и наибольшую зафиксированную глубину с конкретным вызовом. Снимок layout или размер allocation не заменяет динамические данные. |

**Семантика замера:** единица наблюдения — один вызов фазы в подтверждённом цикле; пики entry, resume и destroy не суммируются. Сохраняются одинаковые границы фаз и условия сравнения, число повторов, разброс, охват и влияние измерительного кода. Указать, какие вложенные вызовы и особенности ABI покрыты, включая возможные обращения ниже stack pointer, если они влияют на результат. Наблюдённый пик не является доказанным worst case. Компиляция, startup, ожидание между фазами и стеки других потоков не входят. Порога улучшения нет; выводы ограничены проверенным `x86_64-pc-linux-gnu` стендом.

DO выбирает метод анализа и измерения, CHECK — доказательство. Полный раздельный учёт затрат на реальное чтение, handwritten LOC, оговорка о libuv worker pool, выводы об ABI, рекомендация и оценка интеграции, а также sync baseline #62 остаются обязательными. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Среда:** закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`), без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath. Не полагаться на системный `llvm-config` или `PATH`.
- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений штатной сборки, production-кода или тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=18 → N=19` до открытия шага новым executor**. Вести `.pdca/status/issue-104-105.md` и свидетельства под `.pdca/issue-104-105/`; назначенный внешний checkpoint обновить и использовать после независимой аттестации primary.

**Передать executor шаг 19 с `pdca-coder`.**

## Cycle brief

mode: candidate

- Receipt kind: Step 19 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step19-pending-attestation.md` sha256 2683bdd174d0473850569fb371120c019f5b3f9eea991585ab5a46fede39409b preserved unchanged in place).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783, == external copy, cmp exit 0 — attested above)
- Evidence root (Step 19): .pdca/issue-104-105/rv1/step19/
- Form/scope: pdca-incremental campaign issue-104-105, Step 19 only; overlay pdca-coder; ONE comparative native-stack report for entry, resume and destroy on the same eight generated matrix variants with controlled completion without file I/O. Per phase separately: static estimate in bytes bound to generated machine code with analysis boundary stated, and observed peak of additional same-thread native-stack depth relative to pre-call baseline. Persistent frame size/alignment reported separately for the corresponding variant and never substitutes dynamic data. Observed peak is NOT a proven worst case. Compilation, startup, inter-phase wait and other threads' stacks excluded. No improvement threshold; conclusions limited to the verified x86_64-pc-linux-gnu stand. Full separate accounting of real-read costs, handwritten LOC, libuv worker-pool caveat, ABI conclusions/recommendation/integration estimate and sync baseline #62 remain #104 remainder; #105 not opened.
- Treatment definition (exact): common input = accepted Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (gen17 CoroEarly->CoroSplit->CoroElide->CoroCleanup already applied; pre sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; gen17 sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638). O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`; O2 = `opt -passes=default<O2>` then same llc at `-O2`; objects/IR byte-identical to Step 17 canonical run-001 (pins below). Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; no provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror -mno-red-zone step19/src/host.cpp <variant.o> -Wl,--wrap,malloc -Wl,--wrap,free -o <exe>` (no -luv; -mno-red-zone and --wrap are declared Step 19 host choices, generated object unchanged). Canonical exe run-001 (byte-identical across runs 001-003): host-o0 sha256 0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41 (30632 B), host-o2 sha256 42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22 (30448 B). Execution per cell identical and sequential: `<exe> 63 500 2000 <direct|indirect> <small|large>` (seed 63, warmup 500, measured 2000); order O0(direct/small,direct/large,indirect/small,indirect/large) then O2(same). Conditions recorded per run log (uname x86_64, cpu, loadavg before/after).
- Measured-site construction: synchronous host main thread (single thread), no file argument. Per iteration: reset + one-time resolve_target + point-count snapshot OUTSIDE phase windows; ENTRY window flag set immediately before the entry call statement (direct call_entry_direct_small/large or indirect call_entry_indirect(selected_fn,...) in generated object) — ramp: malloc(frame 40/72 via __wrap_malloc), coro.begin, large 8x adapter_live_word, coro.save, hook adapter_submit_read (silent, returns 0, NO uv_fs_read), coro.suspend return (done_before=0, submit_source=HOOK=3). Then pending check + yield acknowledgement + single hook publish (tag=1, count=15, first_byte='h'=104, payload `hook-step19-ok\n` in operation record) OUTSIDE all windows. RESUME window: exactly one adapter_resume_or_destroy(handle,false); continuation getters tag/count/first x1, validation, large term recomputation + 1 adapter_live_checksum, adapter_store_result_valid=true (done_after=1). DESTROY is its own separate window after the done-check: exactly one adapter_resume_or_destroy(handle,true) (destroy_count=1). One STACK printf per iteration AFTER destroy (between iterations, outside windows). Peaks of entry/resume/destroy are recorded separately and NEVER summed.
- Dynamic method (exact, DO-owned): baseline_sp per phase = RSP read in main immediately before that phase's call statement (printed per iteration as entry/resume/destroy_baseline_sp; runner checks all three equal within an iteration and constant within the process, and min_sample_sp == baseline-depth). Named host functions on the covered path (__wrap_malloc, __wrap_free, adapter_submit_read, adapter_live_word, adapter_live_checksum, adapter_outcome_tag, adapter_outcome_count, adapter_copied_first_byte, adapter_store_result_valid, adapter_cleanup_request_once, adapter_publish_submit_rejected) call probe_sample(point) as FIRST statement: reads RSP (in this exe the instruction `movq %rsp,%r8|%r9` sits right after endbr64, sample_alloc=0 statically verified for all 11 points in both variants), and while a phase flag is active records depth=baseline_sp-sampled_RSP into iter/total/point maxima and counts. Host asserts per-iteration point deltas (points_ok) and runner asserts totals: malloc_wrap=free_wrap=submit=tag=count=first=store=1, live_word 8 (large)/0, live_checksum 1/0, cleanup_once=publish_rejected=0 per iteration on the covered path. Measurement influence on depth: sampled functions have frame_alloc=0 and no stack-moving prologue before the sample in this exe (statically checked), so probes add instructions/time only, no stack depth at sample points; wrappers tail-jmp to __real_malloc/__real_free (PLT), adapters are leaf no-call bodies (disasm-checked). No timing is claimed in Step 19.
- Static method (bound to the same exe artifacts): frame_alloc(F) = RSP decrease from F entry to first callq/unconditional jmp/ret in `llvm-objdump -d` layout order (push=8, sub rsp imm; pop/add negative), parsed from THIS executable (full tables + min_rsp_disp + call targets in run logs). Chain depth to a sampled callee's entry = 8 per call level (return address; tail-jmp levels inherit the caller's return address and add 0) + sum of caller frame_allocs along the covered path. Own-function frame vs whole-chain estimate are distinguished (own frames: O0 direct caller 8, indirect caller 24, ramp small/large 56/56, .resume 40/88, .destroy 40/88, helper 8; O2 direct 8, indirect 8, ramp 40/40, .resume 40/104, .destroy 0/0 tail-jmp-free, helper 0 tail-jmpq; all sampled host functions 0 — both variants, from exe). Below-RSP scan over listed functions: no negative disp(%rsp) operand (minima >=0 or none) and no mov %rsp,%rbp frame in generated chain functions; host compiled -mno-red-zone so host locals move RSP. Async signal delivery stack use is outside the synchronous chain and is not sampled (measured calls raise no signals).
- DO-observed results (claims to judge): measured per-iteration depths are CONSTANT per cell/phase (min=median=p10=p90=p99=max, stdev 0, n=2000 measured and same in 500 warmup, identical across 3 runs) and EQUAL the static chain depths to sampled-callee entry: O0 direct small entry 88 / resume 72 / destroy 72, O0 direct large 88/120/120, O0 indirect small 104/72/72, O0 indirect large 104/120/120, O2 direct small 72/56/8, O2 direct large 72/120/8, O2 indirect small 72/56/8, O2 indirect large 72/120/8 bytes. Per-point maxima equal the phase value for sampled points of that phase (entry: malloc_wrap/submit/live_word; resume: tag/count/first/live_checksum/store; destroy: free_wrap).
- Unknown contributions NOT recorded as zero (explicit): entry_total = table value + UNKNOWN_malloc (additional depth inside libc __real_malloc after __wrap_malloc tail-jmp entry; additional >=0, upper bound UNKNOWN, never written as 0); destroy_total = table value + UNKNOWN_free likewise. Resume on the covered successful path: sampled adapters are leaf frame-0 no-call functions in this exe, so additional depth beyond their entry is proven 0 by disassembly for those bodies (a covered zero from code, distinct from an unknown contribution). Points cleanup_once/publish_rejected have count 0 on the covered path: NO sample exists for them, no maximum is claimed (the host's printed initial 0 for unsampled points is not an observed depth). Observed peaks are NOT proven worst cases.
- Uncovered/alternate paths (analysis boundary): entry submit-rejected branch (cleanup/publish/store in ramp when submit<0) not executed with hook 0; O0 .resume cleanup/free branch present in code but not taken on the covered path (its depth-to-free-entry would be the same resume-frame arithmetic plus UNKNOWN_free); O0 destroy-before-completion validation branch inside .destroy not executed in this sequence (destroy follows completed resume with empty slot0 -> free path); separate .cleanup bodies exist at O0 and are absent as symbols at O2 and are not entered as separate functions on covered paths (destroy-window point counts confirm no adapter calls there). Real uv_fs_read/libuv/libc-interior stack depths are NOT measured.
- Indirect ENTRY proof: call_entry_indirect in the measured exe is a single `callq *%rax` at O0 and O2 with no direct target call (objdump in run logs); runtime selected_fn_ptr equals the chosen ramp address (HOST_START) and repeats in every STACK line of indirect cells; direct callers call their ramp directly. Resume dispatch via generated helper frame slots (O0 call *(%rax)/*8(%rax) / O2 tail jmpq *(%rdi,%rsi,8)) is a separate path counted only inside resume.
- Counters (from status): Cycle N=19, Plan revision r=1, Attempt n=1/3, contract rv1. Step 18 closed N=18/r=1/n=3/3 (ACT completed, accepted, commit 0cac535ee3db86f8ab8969e720f68cd8e31b8f04); Steps 1-18 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 19 candidate — no product defect recorded (formal runs 437/437 x3). Evidence-tooling first failures preserved, candidate exe/source hashes unchanged at each fix: (1) runner first pass 433/437 — parser only recognized `mov %rsp,%r8` samples, live_word/store use %r9; logs/run-step19-run-00X-first-failed.log x3 preserved, exe sha256 before/after identical (host-o0 0cbc6526..., host-o2 42723b97...), rerun 437/437; (2) verifier first pass 257/259 — its sample_at_entry check wrongly included generated adapter_resume_or_destroy (not a sampled host function); logs/verify-step19-first-failed.log preserved, verifier only fixed, rerun 257/257; (3) compat first pass FAIL — pin typo for step9/gen.cpp in collect script only; logs/compat-step19-first-failed.log + task-start twin preserved (accepted-artifact hashes inside were already matching), rerun PASS. Campaign defect history (incl. closed Step 16/17/18 keys) preserved in status; no recurrence in this step.
- Criteria sources (exact refs): Step 19 boundary PLAN `.pdca/issue-104-105/rv1/plan-step19-boundary.md` sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8 (104-STACK-1..3, from 104-O1/104-O3; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 18 @0cac535ee3db86f8ab8969e720f68cd8e31b8f04 (step18 host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; step18 observation sha256 6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a) and Step 17 @89882b0c507611050b570f3dcdaafe3db48c3c90 (`step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; `step17/ir/post-lowering.ll` sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; `step17/ir/pre-lowering.ll` sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; `step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; Step 15 hook host `step15/src/host.cpp` sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 11525daf447c36bad0467cbb15164a31c7fea66b5c9a0ef787f26b1053e31314 (cmp exit 0, 729015/729015; log `../logs/external-checkpoint-copy-boundary-step19.log`), superseded as current record by the attested freeze pair above. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen candidate (Step 19, source-bound; run-001..003 IR/objects/executables byte-identical by sha256, o0/o2 objects+IR identical to Step 17 canonical run-001):
  - src/host.cpp sha256=42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721
  - run_stack.py sha256=a9ab972476b788e139a7afe7195764f57b91a3ffeca4f24be80528ec7e7e0f3d
  - verify_step19.py sha256=e82f505c2b41e26214905dc91c2ea1c3d0a626463c6c609138a2b085888e222f
  - probe_wrongseed.py sha256=696930c504bee98ac9e2c563d42064bbfa10c1d5f536d08f04beac2a775432ab
  - collect_compat19.py sha256=0d324f1c1d974d681c1735fc300947434439e64d8c180c94cf0d160f04428062
  - build_packet19.py sha256=f01ff4af6fb5c5fa428a8643cf4c608262615fa2436eb06d2f13994ce207ced6
  - observation-step19.md sha256=798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109
  - do-report-step19.md sha256=aae29010273a3aed920f2656f565e718729f4ee9d090de80113d1362008c917a
  - check-packet-step19-pending-attestation.md sha256=2683bdd174d0473850569fb371120c019f5b3f9eea991585ab5a46fede39409b
  - build/run-001/o0.ll sha256=7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88
  - build/run-001/o2.ll sha256=6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b
  - build/run-001/o0.o sha256=f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0
  - build/run-001/o2.o sha256=63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925
  - build/run-001/host-o0 sha256=0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41
  - build/run-001/host-o2 sha256=42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22
  - logs/run-step19-run-001.log sha256=f67b92c20f47b34cd1dd716697f74122693cb325ac11c57b464ec40a1a490f4e
  - logs/run-step19-run-002.log sha256=f83d12ba2892a89e770f665926aaa4eae94d26f59f2512073547768691e71916
  - logs/run-step19-run-003.log sha256=737e59c1b2aadeb959ae38e2dea610ae9c2e67a12374751e04cbffd139ec6bdf
  - logs/run-step19-run-001-first-failed.log sha256=33ac822558684b87d08b3364950ee0fe000eed44ee67ac613b799b4534aa98ab
  - logs/run-step19-run-002-first-failed.log sha256=a45dc8ad7cb81638a17a0d53c19000c647096412af9dc36d0084747fe8df82ab
  - logs/run-step19-run-003-first-failed.log sha256=54ef93a4742fcf5516133e3a7f2ef7fa0206faa0e93f55738613c2358fbeb744
  - logs/verify-step19.log sha256=75c58a06768fd83021b24318f2eef41e0bd7d59dd0f9b7719d3277cd9798efb0
  - logs/verify-step19-first-failed.log sha256=ab2618dc6094d8f8202d8eaea195fe55c33a874a09abb2fc245a52bd90d8cc00
  - logs/probe-wrongseed-step19.log sha256=b7e31d381ae619999274365e3a4e03cc0d1f8e672305f702e2244c5d03014741
  - logs/compat-step19.log sha256=9a7f7ea04c1b2a300b6d198eeb222972120a1db422320ddc9824f3cb4b5d1fba
  - logs/task-start-compat-step19.log sha256=71de72bc0fc2b42efee89cc0d324f577ad929e33210379fee436060a8bdb029d
  - logs/compat-step19-first-failed.log sha256=c353cc73a9e5bad287bc9d6ddf022c83905968976ef97bc1b4bbd441c3008f35
  - logs/task-start-compat-step19-first-failed.log sha256=1368af0f911a9c3394cdb0f9294685010b17e8b911e42edcd04eab06adba642f
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step19-run-001.log / -002.log / -003.log — per run: opt/verify exits 0 both variants; llc exits 0; object inspections (llvm-nm -S/-u, llvm-objdump -dr, llvm-readobj --sections) exit 0; host builds exit 0 with recorded argv (g++ -O2 -mno-red-zone + --wrap malloc/free, no -luv); exe nm defined includes __wrap_malloc/__wrap_free, exe nm-u has no uv_* and has malloc/free via __real_*; exe objdump -d exit 0 with static_frame_alloc_exe / static_sample_alloc_exe / static_min_rsp_disp_exe / static_call_targets_exe tables and per-cell static_chain terms; 8 cell executions exit 0: checks 437/437 each. Raw per-iteration STACK lines (entry/resume/destroy depths, three baseline SPs, three min sample SPs, ok, points_ok, handle, selected_fn_ptr, done flags, result_valid, counts) embedded in command records — 2500 lines per cell process (500 warmup + 2000 measured), nothing dropped. Header stats per cell recomputed by runner from measured lines (quantile = linear interpolation at q*(n-1); all depth stats constant).
  - Static results (from exe in run logs, independently re-parsed by verifier): own frames O0 direct caller 8, indirect caller 24, ramp 56/56, .resume 40/88, .destroy 40/88, helper 8; O2 direct 8, indirect 8, ramp 40/40, .resume 40/104, .destroy 0/0, helper 0; sampled host functions frame 0 and sample_alloc 0 at both variants; no negative disp(%rsp) in chain functions; ramp calls __wrap_malloc + adapter_submit_read (+8x adapter_live_word large); resume calls tag/count/first/store (+checksum large); destroy O0 calls __wrap_free, O2 tail-jmps __wrap_free; helper O0 callq *(%rax)/*8(%rax), O2 jmpq *(%rdi,%rsi,8); .cleanup bodies present O0 only and not entered on covered paths.
  - Persistent frame layout (runner-checked in IR): small 40B/align8, large 72B/align8 both variants; malloc retained in ramps at 40/72 — heap frame, reported separately from native-stack depths.
  - logs/probe-wrongseed-step19.log — semantic probe (expected-negative): seed 0 (expected byte 41 != hook 'h'=104) for O0/direct/large, O2/indirect/small, O2/indirect/large gives host exit 1, RESULT=FAIL_HOOK_STACK_PAIRS, zero confirmed pairs, generated result_valid=0 with resume_count=1/destroy_count=1, and the single iteration's depths equal that cell's static values (88/120/120; 72/56/8; 72/120/8); 18/18 PASS.
  - logs/verify-step19.log — 257/257 PASS (exit 0), no stack reruns: pin hashes, cross-run byte-identity vs Step 17 canonical, independent exe objdump static-frame re-parse + chain formulas, STACK recount (counts, all-ok/points, depths==independent static, baseline equality + min-SP arithmetic, live counts, summary point counts/totals/samples, header-stats recomputation tolerance 0.11 float formatting), nm-u no-uv re-read, first-failed preservation checks, probe/compat PASS. logs/verify-step19-first-failed.log — preserved 257/259 verifier-logic first pass.
  - logs/compat-step19.log — backward-compatible vs HEAD 0cac535ee...: exit 0 PASS, touches confined to status + step19/, no test/src/production touches, accepted Step 9/10/15/17/18 product hashes unchanged. logs/compat-step19-first-failed.log (+ task-start twin) — preserved pin-typo first pass.
  - logs/task-start-compat-step19.log — cumulative from a35bd10c...: exit 0 PASS; 18 commits (Steps 1-18); 772 tracked paths confined to .pdca/, no violations; ignored step19 inputs 34 at compat recording (count is at that log's recording time).
  - Versions/target in run logs: g++ 11.4.0 (host), kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1), uname x86_64 WSL2, AMD Ryzen 7 5800HS; selection per formal run = 2 opt + 2 verify + 2 llc + 8 object inspections + 2 host builds + 2 exe nm + 2 exe nm-u + 2 exe objdump + 8 executions of 2500 iterations (no stale executable, no zero-selection; vacuous-run guard: denominator 2000 confirmed measured iterations + depth==static asserted per cell/phase, point counts asserted per iteration by host and in totals by runner).
  - DO method notes: Step 19 is the successor measurement context to Step 18 (same generated targets, same hook-after-acknowledgement discipline, synchronous no-libuv context) with only declared host changes: fixed-point RSP probes, -mno-red-zone, --wrap malloc/free; silent adapters keep printf cost outside phase windows (STACK printed between iterations); Context7 (/websites/gcc_gnu_onlinedocs_gcc, extended asm output operands) consulted before first use of inline asm RSP reads; --wrap is the accepted Step 17 technique (Context7 GNU ld gave no match; binding proven by executed point counts).
  - Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
  - Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47fd0cfdffe1kkEOxFOcoOW9v. CHECK independence is the driver's to verify from trusted run metadata.
  - Known limits: observed peaks are maxima over sampled points on the covered successful path only (seed 63, hook completion, this stand), NOT proven worst cases over all paths/inputs; libc malloc/free interior depths and their upper bounds are UNKNOWN (not 0); alternate branches listed above are statically bounded as stated but not dynamically measured; real-read (uv_fs_read/libuv worker) stack depths not measured; async signal stack use not sampled; results under this toolchain/ABI/host only, x86_64-pc-linux-gnu. Full per-read cost accounting, handwritten LOC + libuv worker-pool caveat, ABI conclusions/recommendation/integration estimate and sync baseline #62 remain #104 remainder; #105 not opened. Step 19 dir ~61MB bounded (three PASS run logs + three first-failed duplicates ~10.4MB each).

<!-- end CHECK handoff -->
