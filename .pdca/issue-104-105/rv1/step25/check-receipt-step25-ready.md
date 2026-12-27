# CHECK receipt — Step 25 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/rendered-original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Counters N=25/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-25 freeze checkpoint pair (N=25/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e (identical on both copies, primary-computed)
- cmp exit 0; sizes 976103/976103; mtimes 2026-12-27 22:20:39 +0500 / 22:20:42 +0500.
- Git: ahead 2 (steps 23–24 local commits, not pushed); only status file modified-uncommitted; no step-25 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to b9ab176a…43b7d32e, superseding 8df4119a… pair.

Proceed with independent CHECK of the frozen step-25 candidate (a real .kolt function with integer arguments compiled to LLVM IR and executed natively; control body edit changed BOTH IR and result for the same arguments (7,5): 19 → 51 — distinguishing source compilation from a ready-made stub; five unsupported constructs rejected with diagnostics and no output artifact; Task, suspension and CLR interop NOT checked — out of step scope, as reported). No commit before acceptance; no push/PR without fresh approval.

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

## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."

## Cycle brief

mode: candidate

- Receipt kind: Step 25 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step25-pending-attestation.md` sha256 7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832 preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every pin below was parsed from that packet and re-verified against disk at packaging time).
- Criteria sources: boundary PLAN inline above (105-SRC-NATIVE-1..3 for this step, from 105-P1/105-T). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (direct CLR completion, fast/pending paths, both handoff orders, same-coroutine cross-thread resume 7+35=42, races, mixed synchronous prototype) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD b013c37a8661c2b0eda5a68e78336282531a1d40.
- Status path: .pdca/status/issue-104-105.md (sha256 b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 25): .pdca/issue-104-105/rv1/step25/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 25 only; overlay pdca-coder (selected sections above). ONE executable synchronous slice: an isolated prototype accepts an actual .kolt function (Int parameters, a local value, Int result), emits generated LLVM IR and a native artifact, and a native call with runtime arguments yields the source function's result; a supported body edit at the same arguments changes both the generated computation and the native result; unsupported constructs are explicitly rejected with no silent stub. Task/suspension/await, CLR interop, the full Reader.ReadAsync() sample, suspension inference and migration are NOT accepted by this step. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104 artifacts unchanged.
- DO claims to judge — OBSERVED (from run logs, source-bound): (1) Prototype compiler `compiler/kolt_native.py` sha256 55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da is a general recursive-descent emitter over the documented subset (Int params/result, val/var locals, int literals, parentheses, unary +/-, binary + - *; output written only after full parse/check); verifier checks its source contains no sample names/per-fixture bodies/hard-coded expected results. (2) Source edit binding: v1 `val t = a * 3 + b; return t - 7` and v2 `val t = a * 5 + b; return t + 11` share the identical signature line `fun compute(a: Int, b: Int): Int {`; generated IR differs in computation (v1 `mul i32 %a, 3` + `sub i32 %v2, 7`, sha256 76fb9f1363767a6e736862b9237b138461ca112dd2ce6be9986a7cb0f5de4450; v2 `mul i32 %a, 5` + `add i32 %v2, 11`, sha256 bf2f7bca83c992ef36d5a233c1becb891eaabe0ca5fff344a8bac786c8aa4b24); per variant `opt -passes=verify` exit 0, `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0, `llvm-nm` shows `T compute`, `llvm-objdump -d` disassembles `<compute>:`, gcc-linked generated host (symbol/arity parsed from the IR `define`) exit 0. (3) Native runtime results (independent-evaluator-recomputed by verifier): v1 at (7,5),(0,0),(-3,4),(10,-2),(123,456) = 19,-7,-12,21,818; v2 at the same arguments = 51,11,0,59,1082 — every fixed-argument result changes with the body edit, distinguishing source compilation from a ready-made stub or fixture-name kernel selection; v3 two-local generality probe = 40,32,-16 at (7,5),(-3,4),(10,-2); 13 native runs exit 0 total, plus a no-argument usage probe exit 2 recorded as expected-negative, not a success. (4) Refusals: five unsupported samples (suspend function, Task<Int> return, `.await()` member access, string literal, unknown name) each exit 1 with an `unsupported` diagnostic and no output .ll created (logs/unsupported-summary.log + per-sample compile logs). (5) Toolchain: pinned user-local LLVM 14.0.0 by absolute paths ($HOME/.local/llvm-14/usr/lib/llvm-14/bin/opt|llc|llvm-config|llvm-nm|llvm-objdump) with recorded `LD_LIBRARY_PATH=$HOME/.local/llvm-14/usr/lib/llvm-14/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, target x86_64-pc-linux-gnu, gcc 11.4.0 host link only; no install/download/sudo. Context7 (LLVM LangRef/llc) consulted before the emitter; its version caveat recorded, pinned `--version` logs govern. (6) Verify 128/128 PASS (logs/verify-step25.log sha256 08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa); compat + task-start PASS, backward-compatible (cumulative delta confined to .pdca/, 1076 tracked paths, 24 commits since a35bd10c25993937e578e981adc92c2c908fc7a4).
- Counters: Cycle N=25, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step25/). Step 24 closed N=24/r=1/n=1/3 @b013c37a8661c2b0eda5a68e78336282531a1d40 preserved (accepted diagnostic scope only, #105 whole NOT accepted, KSE0008/KSE0017/binding/suspension unverified, campaign not done); outgoing Step 24 writer ses_d47a6a95fffeQ2LM7S8s5wV62S idle/manual, no live handles. Step 25 opened by fresh sole writer ses_d477e6318ffegcJ4HxBXmAsPqQ against the primary-attested boundary pair sha256 8df4119afd8298dcc3569703845ae3ba620e44b6dad189a8bce9f3af04fc2517.
- Defect history: none for Step 25 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d477e6318ffegcJ4HxBXmAsPqQ. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 25 slice; pins parsed from the pending packet and re-verified at packaging, plus post-packet bookkeeping scripts):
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
  - build_packet25.py sha256=d683ae816ae761c1a7df146c3eeaf564a24c77eceb608c7057559dc1ff4f1863
  - freeze_status25.py sha256=44ba17593865ddd6df3b47453e0f3713704ed8fef5be9bcdb379a615e89fd5c1
  - copy_checkpoint_freeze25.py sha256=ea35c38033a713f51a0311edf7107506ed799673da0aecc682d7eed1b317d0a8
- Evidence pointers (full logs under evidence root, not summaries):
  - observation-step25.md — subset boundary, actual .kolt sources, generated IR + controlled-edit diff, native results table, unsupported rejections, pinned toolchain/recipe, limits/non-claims.
  - logs/native-summary.log + logs/run-native-*.log (13 + noargs expected-negative), logs/compile-*.log, logs/opt-verify-*.log, logs/llc-*.log, logs/nm-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per run.
  - logs/unsupported-summary.log + logs/compile-u-*.log — 5 rejections (exit 1, `unsupported` diagnostic, no output artifact).
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes, recorded LD_LIBRARY_PATH, artifact provenance (incl. native executables build/native-v{1,2,3}).
  - logs/verify-step25.log — 128/128 PASS independent recomputation (independent .kolt evaluator, IR/host binding, refusal and compat checks); logs/compat-step25.log and logs/task-start-compat-step25.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step25.log — cp/cmp exits 0, both sha256 b9ab176a…43b7d32e, sizes 976103/976103, HEAD/branch recorded; pair attested above (literal).
  - do-report-step25.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route; no production-route claim is made); i32 wrapping arithmetic with argument sets far from overflow; the C host is generated from the emitted IR signature and performs no computation beyond argument parsing/printing; Task/suspension/await, CLR interop, generics, member access, calls and control flow remain unclaimed preserved requirements of #105; no end-to-end Reader.ReadAsync() native path is asserted by this slice.

<!-- end CHECK handoff -->
