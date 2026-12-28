# CHECK receipt — Step 25 RECHECK READY (evidence round 1 `step25-body-only-same-path`; round-1 pair attested by primary)
READY for independent RECHECK by the same checker session named in the brief: the round-1 checkpoint pair below was attested by the primary (literal attestation supplied by driver, reproduced verbatim); packaging verified pair/original/frozen-candidate/round-1 pins before assembling this receipt (mismatch would hold packaging). Counters N=25/r=1/n=1/3 unchanged (evidence-only round 1 spent no attempt). Packaging only: candidate, status and counters unchanged, no new runs.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-25 evidence-round-1 checkpoint pair (N=25/r=1/n=1/3; counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e0ed1a85a6dc1d245c85464cee1a53d39ad1d4781fcc55663a0daea4266f2917 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step25.log`)
- cmp exit 0; sizes 984479/984479; mtimes 2026-12-27 22:25:16 +0500 / 22:25:18 +0500.
- Git: ahead 2 (steps 23–24 local commits, not pushed); only status file modified-uncommitted; no step-25 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e0ed1a85…daea4266f2917, superseding b9ab176a… pair.

Proceed with recheck of step 25 (same-path control evidence gathered on the frozen candidate: identical paths, commands, signature and arguments (7,5) in both variants, only the .kolt function body differs in a temp copy; both builds and all 12 commands exit 0; IR changed and native result 19 → 51 — closing the prior bodies+paths confound). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 25 boundary (complete, verbatim)

# PLAN — открыть шаг 25: первый исполняемый Kolt → native срез #105

**Форма:** `pdca / incremental`, по исходному `plan-r1`. **Overlay:** `pdca-coder` — на этом шаге проверяется генерация и исполнение native-кода, без CLR-вызова. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 24 закрыт (`N=24/r=1/n=1/3`), чистый HEAD `b013c37a8661c2b0eda5a68e78336282531a1d40`. Подтверждены синтаксические ограничения действующего frontend. `KSE0008`, `KSE0017`, связывание и вывод suspension остаются непроверенными; наблюдавшийся отказ нельзя называть ошибкой CLR binding. Это не блокирует изолированный прототип. Шаг 24 не переоткрывать, принятые артефакты #104 не менять.

## Результат и приёмка шага 25

**Один исполняемый синхронный срез:** фактическая `.kolt`-функция с параметрами `Int`, локальным значением и целочисленным результатом компилируется в сгенерированный LLVM IR и исполняется как native-код. Это проверяет цепочку, нужную для вычисления результата будущего `readValue`, до добавления Task и suspension.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-SRC-NATIVE-1` — из `105-P1`, `105-T` | Изолированный прототип принимает фактический Kolt-исходник и выпускает LLVM IR и исполняемый native-артефакт. Нативный вызов с аргументами, переданными во время исполнения, даёт результат по исходной функции. | Исходник, IR, native-артефакт и результат вызова связывают вычисление с компиляцией `.kolt`, а не с CLR-only исполнением или рукописной подменой тела. |
| `105-SRC-NATIVE-2` — из требования *actual Kolt source* в `105-P1` | Поддерживаемое смысловое изменение тела функции при тех же аргументах приводит к соответствующему изменению сгенерированного вычисления и нативного результата. Выдача заранее заготовленного ядра для известной fixture не засчитывается. | Сопоставимые входы, сгенерированные артефакты и результаты исполнения отличают зависимость от **тела исходника** от выбора готового кода по имени образца или подстановки ожидаемого ответа. |
| `105-SRC-NATIVE-3` — из `105-P1` и границ изолированного прототипа | Поддерживаемый поднабор Kolt и экспериментальные ограничения указаны явно. Неподдерживаемые конструкции не заменяются молча успешной заглушкой. Рецепт воспроизводит именно компиляцию и нативный запуск, с фактическими командами, версиями, target и exit codes. | Граница поднабора и наблюдаемые результаты дают CHECK возможность отличить поддерживаемую семантику от неподдерживаемого входа и от сбоя среды. |

DO выбирает реализацию; **production parser/binder и stage-0 `koltc` не являются обязательным маршрутом**. CHECK выбирает доказательство. Исторические сведения о JDK не устанавливают блокер для всех разрешённых маршрутов.

Этот шаг **не принимает** полный образец `Reader.ReadAsync()`/`await`, вывод suspension, CLR interop или миграцию. Все исходные `105-T/P/M/E/D/S` остаются обязательными, включая direct CLR completion, fast и pending paths, оба порядка handoff, resume **той же** корутины на другом живом OS-потоке с `7 + 35 = 42`, гонки и смешанный синхронный прототип по #62.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и артефактов #104. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохранить `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=24 → N=25` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 25 с `pdca-coder`.**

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

## Prior CHECK r1 (complete, verbatim: check-report-step25-r1.md sha256 f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51)

## Вердикт: `not accepted` — шаг 25

`N=25 / r=1 / n=1/3`. Оценён замороженный кандидат на `b013c37a8661c2b0eda5a68e78336282531a1d40`. Аттестация primary и журнал `cmp` согласуются: обе копии checkpoint имеют SHA‑256 `b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e`.

Критерии `105-SRC-NATIVE-1..3` из `plan-step25-boundary.md` покрывают заявленный синхронный срез, непротиворечивы и проверяемы. Полная приёмка #105 этим шагом не подменяется.

| Критерий | Статус | Основание |
|---|---|---|
| `105-SRC-NATIVE-1` | `met` | Журналы фиксируют цепочку `.kolt` → LLVM IR → объект → нативный вызов. Компилятор, `opt -disable-output -passes=verify`, `llc -O0 -mtriple=x86_64-pc-linux-gnu` и линковка `gcc` завершились с кодом 0. Все 13 нативных запусков завершились с кодом 0 и дали результаты, совпавшие с независимым вычислением. См. `step25/logs/{compile,opt-verify,llc,link}-v1.log`, `native-summary.log` и `verify-step25.log`. |
| `105-SRC-NATIVE-2` | `unverified` | При одинаковой сигнатуре и аргументах `(7, 5)` изменились вычисление в IR и результат (`19 → 51`). Но `compile-v1.log` и `compile-v2.log` показывают, что одновременно изменились пути входа **и** выхода. Проверка отсутствия буквальных имён образцов и ожидаемых результатов не исключает выбор ядра по другому признаку пути. |
| `105-SRC-NATIVE-3` | `met` | `step25/observation-step25.md` фиксирует границы поднабора, команды, LLVM 14.0.0 и target `x86_64-pc-linux-gnu`. Все пять отрицательных проб завершились с кодом 1, диагностикой `unsupported` и без выходного `.ll`; см. `step25/logs/unsupported-summary.log`. |

**Находка — `105-SRC-NATIVE-2`, блокирует приёмку, `unverified`:** эксперимент показывает различие между двумя сборками, но не изолирует изменение тела. Дефект реализации не подтверждён. Журналы совместимости не показывают изменений production-кода, штатной сборки или существующих тестов. Выводы ограничены проверенным синхронным поднабором: переполнение, Task/await, CLR interop и межпоточное возобновление здесь не проверялись.

**Маршрут: CHECK → DO, только сбор доказательств.** Действие `step25-body-only-same-path`, раунд 1: на неизменном кандидате собрать и запустить два варианта во временной области, меняя только тело функции в одном и том же входном файле. Сохранить одинаковые команды, пути выхода, сигнатуру и аргументы `(7, 5)`; зафиксировать изменившиеся операции IR, результаты свежих нативных сборок и коды выхода. Остальные проверки не повторять. Счётчики не менять; коммит — только после приёмки.

## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
- First ready receipt (superseded by this recheck receipt, preserved unchanged): `check-receipt-step25-ready.md` sha256 `aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f`.

## Cycle brief

mode: candidate

- Receipt kind: Step 25 RECHECK (evidence round 1), READY. Intended checker: the same CHECK session ses_d477a064dffedrK3qbAR6ODGyK that issued r1 `not accepted` (inline above). Pending packet `check-packet-step25-pending-attestation.md` sha256 7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832 preserved unchanged; first ready receipt `check-receipt-step25-ready.md` sha256 aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f preserved unchanged.
- What changed since r1: NOTHING in the candidate. Evidence-only round 1 added proof artifacts under `round1/` + `logs/round1-*` + the evidence file; status bookkeeping recorded CHECK r1 and the round (counters N=25/r=1/n=1/3 unchanged, no attempt spent). Every frozen packet pin was parsed from the pending packet and re-verified against disk at packaging time (mismatch would have held); candidate pins are identical to the freeze (observation 9b0a40c0…c8ec0a26, compiler 55ad73d4…74106da).
- Criteria: judge `105-SRC-NATIVE-2` on the round-1 same-path proof below (that was the sole blocking `unverified` at r1; defect was not confirmed); `105-SRC-NATIVE-1`/`105-SRC-NATIVE-3` were `met` at r1 on the preserved original evidence (not rerun in round 1 — recheck decides reuse/sufficiency). PLAN/originals inline above; all other #105 requirements preserved, NOT a whole-goal CHECK.
- Round-1 proof (`step25-body-only-same-path`, evidence file `step25-body-only-same-path-round1.md` sha256 6c7dfc320f594e14f9447681ca64b55f0ebc50acfec7a5b359b4dd69c13cd604): isolated temporary area `round1/work/`; IDENTICAL input path `round1/work/compute.kolt`, output paths `compute.ll`/`compute.o`/`host.c`/`native-compute`, identical argv at every stage (`python3 .../compiler/kolt_native.py <in> <out.ll>`; `$OPT -disable-output -passes=verify <ll>`; `$LLC -mtriple=x86_64-pc-linux-gnu -filetype=obj -O0 <ll> -o <o>`; `$LLVM_NM <o>`; `/usr/bin/gcc -O2 -std=c11 -Wall -Wextra -Werror <host.c> <o> -o <exe>`; `<exe> 7 5` — argv strings verified byte-identical between variants from the saved logs), identical signature `fun compute(a: Int, b: Int): Int {` and arguments `(7, 5)`. Between variants ONLY body lines 2-3 of that same temporary input file were edited in place; the host file was generated once from the v1 IR signature and reused unchanged for v2 (sha256 f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce before and after).
- Round-1 raw results: 12/12 runs exit 0; input diff is body-only (`a * 3 + b` / `return t - 7` → `a * 5 + b` / `return t + 11`; input sha256 c1d563af…ff223626 → 5561b818…a8a95, i.e. the frozen sample contents, now via ONE path); IR changed at the same work path (`mul i32 %a, 3` + `sub i32 %v2, 7` → `mul i32 %a, 5` + `add i32 %v2, 11`; preserved IR sha256 1faa9d36ecc7b024645e231afb27d33a9d03f627659e579e4a42c674ae63639f → df46fec10aac29672221c025f5ab08ad3512df1e1d57e32ee78986d1bbd10626); fresh native result at (7, 5): 19 → 51. Preserved per-variant snapshots `round1/preserved/v{1,2}/` (kolt/ll/o/host/native); manifest `logs/round1-artifact-manifest.log` sha256 5b073b4fb169091b4b9d66d8a6907319875bf12bb4caf28f1e44d0ff8aa5fab7.
- Identity binding: the round-1 runner re-verified frozen pins (candidate, first ready receipt, packet, IRs, samples, verify log) and the attested freeze pair `b9ab176a…43b7d32e` BEFORE the same-path runs and held on mismatch (none); packaging re-verified all packet pins + round-1 hard pins again. Candidate content is therefore the same frozen candidate judged at r1.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD b013c37a8661c2b0eda5a68e78336282531a1d40.
- Status path: .pdca/status/issue-104-105.md (sha256 e0ed1a85a6dc1d245c85464cee1a53d39ad1d4781fcc55663a0daea4266f2917, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new runs/commit/remote/publication.
- Evidence root (Step 25): .pdca/issue-104-105/rv1/step25/.
- Counters/defects: N=25, r=1, n=1/3 unchanged (evidence-only round spent no attempt); defect history unchanged — r1 finding `105-SRC-NATIVE-2/body-only-same-path` recorded as unverified evidence gap, no product defect confirmed, no fix applied.
- Git policy: NO commit before independent recheck acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main.
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d477e6318ffegcJ4HxBXmAsPqQ (DO/evidence writer; CHECK r1 author ses_d477a064dffedrK3qbAR6ODGyK distinct). Independence is the driver's to verify.
- Frozen candidate + round-1 pins (packet pins re-verified, round-1 artifacts pinned at packaging):
  - observation-step25.md sha256=9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26
  - compiler/kolt_native.py sha256=55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da
  - run_step25.py sha256=5995cf6d3a945ad0788c1acc57e47f78287b3eb0d27494f57adf1cafd9bcf2d8
  - verify_step25.py sha256=c886f1076073fe879c385ba34c1e4b60c0fe21b012123c76e71c6d80eb108542
  - logs/verify-step25.log sha256=08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa
  - samples/u-await-member.kolt sha256=c3c1f94eab2c84f5b171580a962b128e19ff65a1d8b23cb193a48bf6ff40530a
  - samples/u-string.kolt sha256=446e532aa676ff1e9df11c4e155e88a288cae720dcb5db8febbda73fdb48137e
  - samples/u-suspend.kolt sha256=b978552471be7ba8e44d17c4ff1f4c7f6ac835937a3da28966fa0266e4a3f6ad
  - samples/u-task-return.kolt sha256=dd06477cae456ed72c2a83a7125e5eba31c194193c3fbca9dbe75d3b7709b75e
  - samples/u-unknown-name.kolt sha256=c2d9db7ad3f9e9a56b361bf83a7f9794f178a83095fe5b37bde00968889388e9
  - samples/v1-compute.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - samples/v2-compute.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - samples/v3-compute.kolt sha256=d8abd178a85a8618777884612de292ee2b07cf650b842ff6080e914f28030bdb
  - build/host-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-v3.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/v1.ll sha256=76fb9f1363767a6e736862b9237b138461ca112dd2ce6be9986a7cb0f5de4450
  - build/v1.o sha256=fc6f966104c13a6a3c57e1298551106b1181949ce8333f5340a9bb3af029d952
  - build/v2.ll sha256=bf2f7bca83c992ef36d5a233c1becb891eaabe0ca5fff344a8bac786c8aa4b24
  - build/v2.o sha256=dd175f9050669a37a0deba29cc43db12250bbd5282b297d6347764953d021c38
  - build/v3.ll sha256=4703c9613e444a583b9bd2736f8e394fec2b773973cb48831e3004aa56324f00
  - build/v3.o sha256=9cfa97d2e8b7009e813efada51b429d5caac55fca98f39e3c7b4ea9bae59f007
  - build_observation25.py sha256=359a12ee3bc64e24206fb024113c8eefc2fbea3751f7517a5d361a4e58633d2c
  - collect_compat25.py sha256=dd1ab646f9449cb7c7b11cbed45c2d869cb83dccaa9a1920af4b3ff8b6221909
  - open_status25.py sha256=8e47b843ef11b68fadb713e4b8591d8ec41bfa86dae0187641fbc4b5c9bdafd8
  - logs/artifact-manifest.log sha256=ea124a7481065ea4776878da029dcc5fff4960a753e00ce22bd1c27b5ae5db79
  - logs/compat-step25.log sha256=31ecb2826db3687522f25e0a8731bd937fe283facd614b34327f90ba3d7d194c
  - logs/compile-u-await-member.log sha256=594755b0dbff77085f9513ba06ccd32dbc72a7d7221d6daccee52e13f4728be3
  - logs/compile-u-string.log sha256=2abf71154f91960d817940ccbc214d60fadc940a7517e6007a65cd06a3b2393c
  - logs/compile-u-suspend.log sha256=2e69011645864ead89d29bb809b82d5ecc572b5867259f7db88ae6f7ca94e045
  - logs/compile-u-task-return.log sha256=60a5490ab55eee9fb559109b145b053252d76fa9369fcbc0e7ea9dce73e070b6
  - logs/compile-u-unknown-name.log sha256=102e049dea4a556b991a07b1ebe9e269034a9fd125eb9d0c4fe02615e3131eda
  - logs/compile-v1.log sha256=ac8bbdae25efdd9264e4a9100867fd994c0167543e0aa6e63c1cf4cd04f71a51
  - logs/compile-v2.log sha256=3307ac762a8be940eea06c405fce0bf1f5dc7559a483c55d03ffc81fd79481dd
  - logs/compile-v3.log sha256=3097324015553ef7c18836f20c8d98b7df929b3a84a8b6543c3bec901de28aff
  - logs/env-gcc-version.log sha256=e43368a4822d0fe4ab63d602608d5eff7eb34742aa08602cbefcaa954b07003b
  - logs/env-git-branch.log sha256=0d34d838ec26a6d50e22c130b4ee9f4eb9fbb1c04c456a5def692da5578fb529
  - logs/env-git-head.log sha256=efbd608ae1d82b5031371519d4ae3a79845bc643624d9d5706e10e34e06e202f
  - logs/env-git-status.log sha256=2ea742fd00a0b048597a09fb6c417b34e7c612f6e4121479e3b82e0df6c48fb7
  - logs/env-git-toplevel.log sha256=e32341addb9d15025a715a4f172847a8d29363eea0cbbcea02d6e1ba877e55e3
  - logs/env-llc-version.log sha256=d3fed0eacf94bbf63562f5791379d365d94be5e45087ec538f070e9c98c1ebf4
  - logs/env-llvm-config-version.log sha256=83b733df7479f98756485392dc5355949156b1cbb3f81c1d3fb2d9a1af34b6b6
  - logs/env-opt-version.log sha256=daec0bd905b32dababb2796810eb3cf96b9535511bc89b695b9e54a51d2835ac
  - logs/env-python-version.log sha256=d363919b4f0abce5af898a8e8ffd88ed0d17a806dc199b7735b11b4b136ec79d
  - logs/env-tool-identity.log sha256=f0a5008c9ce0d30d84751f02cffa5c0e8ab2d0abf4903582c4780cf9117066d3
  - logs/link-v1.log sha256=a1f17b4019ffad7607ebe44e8679757ae128e1d1754baa153e4271c97cfdb6aa
  - logs/link-v2.log sha256=4762e8e9c7ac951dbe7bc70d0a7e2107c6d04e16a6ec6a35d900c2cdf1ea3bb4
  - logs/link-v3.log sha256=c07ae64e456866cf4d25b06e4cb5ebbaaf0cc6b10d015aabc9140b685adba244
  - logs/llc-v1.log sha256=12927284a37489b1b5d775a06d4bd8d5cada06bcb0564d9b49b9d6b8e2661e10
  - logs/llc-v2.log sha256=6559328444b8ae05d97f1d97f9cdb9d5c103915172ba15dad77dc9f4ef536b96
  - logs/llc-v3.log sha256=175d951566821746b816a3fce2960733928689faae1f6fb42139261c80e67e32
  - logs/native-summary.log sha256=832843aee2f288edbc5685eebb69bae19506f3badab07700dfca2e79cf5b4c84
  - logs/nm-v1.log sha256=2c5e9b8ab5f351ce0499fa519185c4962469ea89029edcb5587f90851b312b28
  - logs/nm-v2.log sha256=6ddf25e233aa5c63aa4008ecd0cdaf712f62e4b6d5a4dadf118f8fff2a4b511d
  - logs/nm-v3.log sha256=73924423a4b8d606b7d225aee319ec40e6b53bae0ab3bd05474108f7b4ab0389
  - logs/objdump-v1.log sha256=7b3a97e990801c7fa65b990419dda71aa61a054527c98b9e86b7f233c8c4f36b
  - logs/objdump-v2.log sha256=77166f3e9e0422cc5996d7f8a6158f15b41d1b3bcb14e0de969eddf98f0e4615
  - logs/objdump-v3.log sha256=13e7ec6c94d2f288e8736a4e0e6df2b6a655d14dc536be00d80764fff8dcaa17
  - logs/opt-verify-v1.log sha256=997f34cf762cdff868951190054da3c6a9b1975749f2bf127ffd6c8ddf0a68f8
  - logs/opt-verify-v2.log sha256=ce31fa969242253241fd1946328989076249adb5d8a4aa708cd6df3999637077
  - logs/opt-verify-v3.log sha256=bf0996ef7d0b6903ae1887b6f845230d9607abb9a4a0a6bb970d83265bcd4018
  - logs/run-native-v1-01.log sha256=30ad55b82351b7e6f2c27bd5764844bef185a0cdaa7613c9ada90604d5163724
  - logs/run-native-v1-02.log sha256=b3bf376a227244c17ba676b7546926b2f09552c5b432892937bfc3d7bfcb0c0b
  - logs/run-native-v1-03.log sha256=e4c4d1a69b0a42996ab401e6e6d1e88cecd30bd5e0cf678fd13bdf036ec866e9
  - logs/run-native-v1-04.log sha256=b93751339c349efb9dcf1b1e9b667e434ff48f0edf2d3100061e83ecfe9e741c
  - logs/run-native-v1-05.log sha256=732ec9f2bb79454e6898c12b845a75e04090c9cd7ba9bb3942f7d553d1a4c69a
  - logs/run-native-v1-noargs.log sha256=a7369129817d3bdda1ed6f40f08e0170f86e689602efa3eaa730bee31563806b
  - logs/run-native-v2-01.log sha256=72f82a6f41517bae4c7dea6c4160dc3fe85689b090d5036bc51162d116cd7f03
  - logs/run-native-v2-02.log sha256=48ab1837af215ef15fe21c654aee3c3b1fa89f4c6ebe08b6f179f43196fea073
  - logs/run-native-v2-03.log sha256=356c4043eb7af063dd3e072801617b5cfb7e5234ef14445f37bbd9661de89524
  - logs/run-native-v2-04.log sha256=c10cba115f7db9ed732804d360e0682fc872de2578b455a3c20c4fe8746090c3
  - logs/run-native-v2-05.log sha256=e9513fd1eb53ccf8631220fed792715565e4ddabc55915f7c631997c4f622f24
  - logs/run-native-v3-01.log sha256=e05546a5fcb9f6914bd3e49d2c5a2acd702fabfc98ce64376de4225cc570ffb1
  - logs/run-native-v3-02.log sha256=3f444356a292590471acdcbc189be53de99f55ba1bc5930e66264b19b3a8d19c
  - logs/run-native-v3-03.log sha256=bc51d4be39b27510c92eacb066d4566b947917ffb609d03b098514f2f8a7f0d1
  - logs/task-start-compat-step25.log sha256=7a33666745d4cc0f16a090271b3fd62f7c95adb431b834beddd14446f257fb87
  - logs/unsupported-summary.log sha256=748807f48bb3b0c04787d4e5be81d67637fa004b3e589af17fa95872d2f2eaed
  - do-report-step25.md sha256=783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea
  - check-receipt-step25-ready.md sha256=aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f
  - check-report-step25-r1.md sha256=f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51
  - step25-body-only-same-path-round1.md sha256=6c7dfc320f594e14f9447681ca64b55f0ebc50acfec7a5b359b4dd69c13cd604
  - logs/round1-artifact-manifest.log sha256=5b073b4fb169091b4b9d66d8a6907319875bf12bb4caf28f1e44d0ff8aa5fab7
  - round1/preserved/v1/compute.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - round1/preserved/v1/compute.ll sha256=1faa9d36ecc7b024645e231afb27d33a9d03f627659e579e4a42c674ae63639f
  - round1/preserved/v1/compute.o sha256=938983591a4c119cb800e8533dbe6622d9637323507c5757117cd48de24be2a1
  - round1/preserved/v1/host.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - round1/preserved/v1/native-compute sha256=66d19a4f54949b2ff4fd6f5ddb05447474d046e666e928902875b7be3be09682
  - round1/preserved/v2/compute.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - round1/preserved/v2/compute.ll sha256=df46fec10aac29672221c025f5ab08ad3512df1e1d57e32ee78986d1bbd10626
  - round1/preserved/v2/compute.o sha256=d7ec167a2ed5861541b599aa43a595167cd346df869ff2be8a6855e0ddfa214b
  - round1/preserved/v2/host.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - round1/preserved/v2/native-compute sha256=9cdc50a3adc5adc47af4ac91dbe7c7854dc506d4dae9b5200912d55bd17dbaff
  - round1/work/compute.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - round1/work/compute.ll sha256=df46fec10aac29672221c025f5ab08ad3512df1e1d57e32ee78986d1bbd10626
  - round1/work/compute.o sha256=d7ec167a2ed5861541b599aa43a595167cd346df869ff2be8a6855e0ddfa214b
  - round1/work/host.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - round1/work/native-compute sha256=9cdc50a3adc5adc47af4ac91dbe7c7854dc506d4dae9b5200912d55bd17dbaff
  - logs/round1-bodyonly-v1-compile.log sha256=90ad2ec2a27833b98c671262a6a108b1de1152ece0ea24c1c49ae4e1478c4136
  - logs/round1-bodyonly-v1-link.log sha256=8ac6faaa22f29a5025d673dc96973b1ac57d207940c842893c07bea68a61b721
  - logs/round1-bodyonly-v1-llc.log sha256=d261a4507477f1302b0bce527e59ae4836dd165b011938b2799edf9312322986
  - logs/round1-bodyonly-v1-native-7-5.log sha256=4e056ab4389db71521339ce3e9bf2f55b483f0199d2e27614fcb19cb4c1a40c0
  - logs/round1-bodyonly-v1-nm.log sha256=580dd51d6f1a74519b69b33586010d8725e2c3a4bab3dc285937346aa0c53c5a
  - logs/round1-bodyonly-v1-opt-verify.log sha256=2e8e026aa347a9d2787513af6b76bc7a12e06bdf2244dffee3dd2a05379545c4
  - logs/round1-bodyonly-v2-compile.log sha256=23d1fa616bd4fbd53e311e6f5e89044e0bd1b47647c47e63b1a9e7b0057be335
  - logs/round1-bodyonly-v2-link.log sha256=ec19518fa1aa3f6743f2ee7b43db173ab13f60a43c4dff80987e8867ecf3b6d1
  - logs/round1-bodyonly-v2-llc.log sha256=e769d25b05773e82571e1395becf0b8261e13639d352d7e1f9d2bc0d0b0c6086
  - logs/round1-bodyonly-v2-native-7-5.log sha256=f495f4c8d33d369488739c4fa8d208a72b4eef82ea5d049d6714ea41ef83ba21
  - logs/round1-bodyonly-v2-nm.log sha256=dbf7f81c987502a0e36607b8b23c350bdd59ed089e0997e954887499270f7eff
  - logs/round1-bodyonly-v2-opt-verify.log sha256=2a4b4f3b9210f2471482d0f0be4991b5aa5fb486b8558e06b57db899a8add533
  - evidence_round1_25.py sha256=600858957ed5478f17bc5c2cdab83ffe9f087215f53c92dbcb4394011d6727a4
  - round1_status25.py sha256=16a8275259ceebc46af81bd8244c7deb03cedfdc63c8fc0c18e8d50f2cfb556d
  - copy_checkpoint_round1_25.py sha256=85aae25b1832d4787668e8546eb9e4c75e25ce14297c5e2d9e74c6c79677c5a9
  - build_packet25.py sha256=d683ae816ae761c1a7df146c3eeaf564a24c77eceb608c7057559dc1ff4f1863
  - freeze_status25.py sha256=44ba17593865ddd6df3b47453e0f3713704ed8fef5be9bcdb379a615e89fd5c1
  - copy_checkpoint_freeze25.py sha256=ea35c38033a713f51a0311edf7107506ed799673da0aecc682d7eed1b317d0a8
- Evidence pointers (full logs under evidence root, not summaries):
  - step25-body-only-same-path-round1.md — round-1 proof (identity binding, same-path method, input/IR diffs, raw exits/results, preserved artifacts, limits).
  - logs/round1-bodyonly-{v1,v2}-{compile,opt-verify,llc,nm,link,native-7-5}.log — 12 runs argv/exits/raw outputs; argv byte-identical across variants.
  - round1/preserved/v{1,2}/{compute.kolt,compute.ll,compute.o,host.c,native-compute} + logs/round1-artifact-manifest.log — preserved snapshots and hashes.
  - check-report-step25-r1.md — prior CHECK r1 verdict (also inline above).
  - observation-step25.md, do-report-step25.md — original frozen candidate claims/evidence (105-SRC-NATIVE-1/3 met at r1; subset, IR, 13 native runs, 5 refusals, pinned LLVM 14 toolchain).
  - logs/verify-step25.log (128/128 PASS), logs/native-summary.log, logs/unsupported-summary.log, logs/compat-step25.log, logs/task-start-compat-step25.log, logs/artifact-manifest.log, logs/env-tool-identity.log — original run evidence.
  - ../logs/external-checkpoint-copy-round1-step25.log — cp/cmp exits 0, both sha256 e0ed1a85…daea4266f2917, sizes 984479/984479, HEAD/branch recorded; pair attested above (literal).
  - ../logs/external-checkpoint-copy-freeze-step25.log — original freeze pair b9ab176a…43b7d32e (superseded by the round-1 pair above for status identity; candidate pins unchanged).
- Limits (unchanged): isolated prototype subset only; Task/suspension/CLR interop, full Reader.ReadAsync() and all other #105 requirements unclaimed and preserved; round 1 reran only the bounded same-path action at (7, 5), no other checks.

<!-- end CHECK handoff -->
