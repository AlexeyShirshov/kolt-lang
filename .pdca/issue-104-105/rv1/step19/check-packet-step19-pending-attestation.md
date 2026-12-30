# CHECK packet — Step 19 PENDING primary attestation (NOT a ready receipt)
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

- Packet kind: Step 19 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 0cac535ee3db86f8ab8969e720f68cd8e31b8f04.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 19): .pdca/issue-104-105/rv1/step19/.
- Counters (from status): N=19, r=1, n=1/3; contract rv1. Step 18 closed N=18/r=1/n=3/3 @0cac535 preserved. Defect history: none for Step 19 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 19 only, overlay pdca-coder. ONE comparative native-stack report for entry/resume/destroy on the same eight generated matrix variants with controlled completion without file I/O. Persistent frame (40/72B align 8) reported separately, never as stack. Total read costs, handwritten LOC, libuv worker-pool caveat, ABI conclusions/recommendation and sync baseline #62 remain #104 remainder; #105 not opened.
- Treatment (exact): common input accepted Step17 post-lowering sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; O0=`opt -passes=default<O0>`+`llc -O0`, O2=`opt -passes=default<O2>`+`llc -O2` (pic x86_64-pc-linux-gnu), pinned LLVM14 absolute paths with LD_LIBRARY_PATH caveat for extracted tools; objects/IR byte-identical to Step17 canonical (pins below). Host (step19/src/host.cpp) identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror -mno-red-zone host.cpp <obj> -Wl,--wrap,malloc -Wl,--wrap,free`, no -luv; seed=63 warmup=500 measured=2000; cell order O0(direct/small,direct/large,indirect/small,indirect/large) then O2 same; sequential processes, one main thread. Canonical exe: host-o0 sha256 0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41 (30632 B), host-o2 sha256 42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22 (30448 B), byte-identical across runs 001-003.
- Hook: adapter_submit_read returns 0 source=HOOK, never calls uv_fs_read; no file in argv; executable/object undefined symbols contain no uv_*; LIBUV_CALLED_TOTAL=0/READ_CALLBACK_TOTAL=0 asserted per cell. Publish happens AFTER pending acknowledgement (yield_confirmed), writes tag=1 count=15 first='h' payload `hook-step19-ok\n` into the operation record.
- Dynamic method (DO claims; CHECK judges): per phase, baseline_sp = RSP in main immediately before the phase call statement (same thread); flag+iter_max set/reset before call, cleared immediately after return. Sampled host functions (__wrap_malloc/__wrap_free and adapter_*) read RSP as first statement (after endbr64, sample_alloc=0 verified in this exe) and record depth=baseline_sampled_RSP difference, point counts/maxima while flag active. Excluded: reset/resolve, done-checks, ack/publish between phases, printf between iterations, compilation/startup, other threads (none). Per-iteration entry/resume/destroy depths are printed (baselines and min_sample_sp included per line) and never summed. Point counts per iteration asserted by host (points_ok) and by runner totals: malloc_wrap=free_wrap=submit=tag=count=first=store=1, live_word 8/0, live_checksum 1/0, cleanup_once=publish_rejected=0 on the covered successful path.
- Static method (bound to same exe): frame_alloc(F) = RSP decrease from F entry to first call/unconditional-jmp/ret in llvm-objdump -d layout order (push=8, sub rsp imm); chain depth to sampled-callee entry = 8 per call level (tail-jmp inherits, +0) + caller frame_allocs on covered path. Own-function frames and whole-chain depths are reported separately in observation/run logs. Below-RSP scan: no negative disp(%rsp) operand in listed generated/host functions in exe; host built -mno-red-zone; no mov rsp,rbp frame in generated chain functions.
- DO-observed results (claims to judge): measured depths (min=median=p10=p90=p99=max, stdev=0, n=2000/cell, identical in warmup and across 3 runs) EQUAL static chain depths to sampled-callee entry: O0 direct small 88/72/72, O0 direct large 88/120/120, O0 indirect small 104/72/72, O0 indirect large 104/120/120, O2 direct small 72/56/8, O2 direct large 72/120/8, O2 indirect small 72/56/8, O2 indirect large 72/120/8 bytes (entry/resume/destroy). Per-point maxima equal the phase value for sampled points of that phase.
- Unknowns NOT recorded as zero (required): entry_total = table value + UNKNOWN_malloc (additional depth inside libc __real_malloc after __wrap_malloc tail-jmp entry; lower bound 0, upper bound unknown); destroy_total = table value + UNKNOWN_free likewise. Resume covered path: sampled adapters are leaf frame-0 no-call bodies in this exe, so additional depth beyond their entry is proven 0 for those bodies (covered zero from disassembly, distinct from unknown). Unsampled points cleanup_once/publish_rejected (count 0 on covered path) have NO observed maximum (host printed initial 0 is not a depth) and none is claimed. Observed peak is NOT a proven worst case.
- Uncovered/alternate paths (boundary of both methods): entry submit-rejected branch (not taken with hook 0); O0 .resume cleanup/free branch present in code but not taken on covered path; O0 destroy-before-completion validation branch (sequence here destroys after completed resume, slot0 empty -> free path); separate .cleanup bodies exist at O0 and are absent as symbols at O2, not entered as separate functions on covered paths. Real uv_fs_read/libuv/libc-interior depths are not measured.
- Indirect ENTRY proof: call_entry_indirect in measured exe has single `callq *%rax` at O0/O2, no direct target call; runtime selected_fn_ptr equals chosen ramp ptr in every STACK line; resume dispatch via helper frame slots (O0 call slots / O2 tail jmpq table) is a separate path inside resume only.
- Criteria sources: boundary PLAN inline above (104-STACK-1..3; from 104-O1/104-O3). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d47fd0cfdffe1kkEOxFOcoOW9v. Independence is driver's to verify.
- Frozen candidate pins (sha256):
  - src/host.cpp sha256=42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721
  - run_stack.py sha256=a9ab972476b788e139a7afe7195764f57b91a3ffeca4f24be80528ec7e7e0f3d
  - verify_step19.py sha256=e82f505c2b41e26214905dc91c2ea1c3d0a626463c6c609138a2b085888e222f
  - probe_wrongseed.py sha256=696930c504bee98ac9e2c563d42064bbfa10c1d5f536d08f04beac2a775432ab
  - collect_compat19.py sha256=0d324f1c1d974d681c1735fc300947434439e64d8c180c94cf0d160f04428062
  - observation-step19.md sha256=798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109
  - do-report-step19.md sha256=aae29010273a3aed920f2656f565e718729f4ee9d090de80113d1362008c917a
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
  - logs/verify-step19.log sha256=75c58a06768fd83021b24318f2eef41e0bd7d59dd0f9b7719d3277cd9798efb0
  - logs/verify-step19-first-failed.log sha256=ab2618dc6094d8f8202d8eaea195fe55c33a874a09abb2fc245a52bd90d8cc00
  - logs/probe-wrongseed-step19.log sha256=b7e31d381ae619999274365e3a4e03cc0d1f8e672305f702e2244c5d03014741
  - logs/compat-step19.log sha256=9a7f7ea04c1b2a300b6d198eeb222972120a1db422320ddc9824f3cb4b5d1fba
  - logs/task-start-compat-step19.log sha256=71de72bc0fc2b42efee89cc0d324f577ad929e33210379fee436060a8bdb029d
  - logs/compat-step19-first-failed.log sha256=c353cc73a9e5bad287bc9d6ddf022c83905968976ef97bc1b4bbd441c3008f35
- Evidence pointers (full logs under evidence root):
  - logs/run-step19-run-001/002/003.log — 437/437 PASS each (opt/llc/nm/objdump exits, host builds with wrap+mno-red-zone, static frame tables + chain terms per cell, 8 cells exit 0, raw STACK lines with baselines/point-ok + recomputed stats; denominators 2000 confirmed measured iterations/cell). logs/run-step19-run-001-first-failed.log (+002/003 first-failed) — runner parser first pass 433/437 (sample register %r9), candidate exe hashes unchanged.
  - logs/verify-step19.log — 257/257 PASS independent recomputation from artifacts (pins, exe objdump static frames, all raw STACK lines, header stats, point totals; no stack reruns). logs/verify-step19-first-failed.log — verifier's own 257/259 (required sample in generated helper), candidate unchanged.
  - logs/probe-wrongseed-step19.log — 18/18 expected-negative (generated result_valid=false, exit 1, zero confirmed, depths equal static on the failed iteration).
  - logs/compat-step19.log, logs/task-start-compat-step19.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (18 commits, 772 paths .pdca-only, ignored step19 = 34 at compat recording). logs/compat-step19-first-failed.log — compat script pin typo first pass, accepted artifacts unchanged.
  - observation-step19.md / do-report-step19.md — method definitions, own-frame vs chain tables, per-phase unknown segments, uncovered branches, limits, reproduction.

<!-- end CHECK handoff -->
