# CHECK receipt — Step 22 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=22/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-22 freeze checkpoint pair (N=22/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0 (identical on both copies, primary-computed)
- cmp exit 0; sizes 854910/854910; mtimes 2026-12-27 20:55:47 +0500 / 20:55:49 +0500.
- Git: ahead 3 (steps 19–21 local commits, not pushed); only status file modified-uncommitted; no step-22 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0d051f08…8b4bf15e0, superseding 1eb220af… pair.

Proceed with independent CHECK of the frozen step-22 candidate (synchronous IRBuilder integer kernel executed from a native host via C ABI; O0 and O2 each verified on 16 cases — returned state, buffer checksum and progress marks match the #62 reference computed from source files; timings stored as ns per batch without managed/native transition; GC benchmark NOT repeated; artifact checks 202/202 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## Overlay: pdca-coder sections (verbatim, exact headings)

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

## PLAN Step 22 boundary (complete, verbatim)

# PLAN — открыть шаг 22: синхронный native baseline #104 для #105

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-coder` — изолированный native-эксперимент, без .NET-компонента. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии не меняются.

**Принятая опора.** Шаг 21 закрыт (`N=21/r=1/n=1/3`), чистый локальный HEAD `ee8e4481942447b6c81e24b2d42489c70ef87876`. Приняты раздельный handwritten LOC и оговорка о worker pool; неизмеренные величины не приписаны LLVM. Исходники #62 восстановлены как tracked-артефакты под `.pdca/issue-62/rv1/gc/`. Это эталон нагрузки и проверки результата, а не готовый baseline #104.

## Результат и приёмка шага 22

**Один воспроизводимый transition-free baseline:** синхронное целочисленное ядро, сгенерированное LLVM IRBuilder, вызывается нативным хостом через C ABI и работает над заранее выделенным unmanaged storage. Результат сопоставляется с #62 там, где это практически применимо.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-SYNC-NATIVE-1` — из `104-N1` | Исполняется именно LLVM-сгенерированное синхронное ядро. Экспортированный C ABI пригоден для ordinary P/Invoke; записаны сигнатура, представление аргументов и результата и контракт предоставленного вызывающим storage. CLR-вызов для этого шага не нужен. | Исходник генератора, IR, нативный артефакт и результат вызова различают сгенерированное ядро и рукописный эталон #62. |
| `104-SYNC-NATIVE-2` — из `104-N1` | Для сопоставимых случаев workload и результаты совпадают с эталоном из `kernel.c` и `Program.cs` #62: 4096 элементов `uint32`, начальные значения `j+17`, `j=i&4095`, unsigned-рекуррентность `x=(x^a[j])*1664525u+1013904223u`, одинаковые seeds и перенос состояния между batch. Сверены возвращённое состояние и checksum всего буфера. Отличия, в том числе в progress stamps, явно описаны. | Зафиксированные входы, размеры batch и вычисленные результаты позволяют проверить совпадение. Числовой checksum получают из эталонного исполнения или эквивалентной сверки, а не предполагают по пересказу разведчика. |
| `104-SYNC-NATIVE-3` — из `104-N2` | Для выбранных размеров batch записан воспроизводимый замер **нс на завершённый batch** при нативном вызове ядра, без managed/native transition. Указаны ABI, LLVM-версия, target, фактический уровень оптимизации, команды и exit codes. | Длительности и число завершённых вызовов, сопоставленные с проверенными результатами, отличают исполнение ядра от измерения setup или пустой обвязки. Артефакты пригодны как опора для #105. |

**Семантика замера:** повторные серии после прогрева; знаменатель — число проверенных завершённых batch данного размера. Граница — нативный вызов ядра до возврата; компиляция, startup, выделение и начальная подготовка storage, прогрев и отдельная сверка результатов вне этой границы. Указать разброс, влияние измерительной обвязки и предел различимости. Если используется `batch=0`, его время остаётся временем вызова, а не временем на итерацию. Порога ускорения нет. Функциональное совпадение с #62 не означает сопоставимости времени с его P/Invoke/GC-замерами.

DO выбирает реализацию и измерение, CHECK — доказательство. Не повторять GC-бенчмарк #62 и не добавлять production-интеграцию. Итоговые выводы об ABI и `104-E5` — GO/NO-GO, оставшаяся работа, блокеры и оценка интеграции — остаются за пределами шага. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Среда:** закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`), без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath. Не полагаться на системный `llvm-config` или `PATH`.
- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений штатной сборки, production-кода или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=21 → N=22` до открытия шага новым executor**. Вести `.pdca/status/issue-104-105.md` и свидетельства под `.pdca/issue-104-105/`; назначенный внешний checkpoint обновить и использовать после независимой аттестации primary.

**Передать executor шаг 22 с `pdca-coder`.**

## Cycle brief

mode: candidate

- Receipt kind: Step 22 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step22-pending-attestation.md` sha256 b8bc7b517dd4e78062065d30aca64609bede71b158e17b9b7ae0c4f127e05b6f preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here). #62 reference sources (exact refs, hashes verified at packaging): `.pdca/issue-62/rv1/gc/kernel.c` sha256 66c775cc5b606c44f7e0f7371b8b213f208e6ae5ff9cdccedafe03607f43e224, `.pdca/issue-62/rv1/gc/Program.cs` sha256 7fa0ae130b63b2c0c618f262202831bdd8a3bbabb51ed57d4d5de954936ece3f, `.pdca/issue-62/rv1/gc/report.md` sha256 175f13a8e728d99536fb2ad2447916a1f857a7a284b430619b95d2f688309767.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD ee8e4481942447b6c81e24b2d42489c70ef87876.
- Status path: .pdca/status/issue-104-105.md (sha256 0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging dispatch; no new tests/commit/provisioning/remote/publication.
- Evidence root (Step 22): .pdca/issue-104-105/rv1/step22/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 22 only; overlay pdca-coder. ONE transition-free synchronous native baseline: LLVM IRBuilder integer kernel, ordinary-P/Invoke-suitable C ABI over preallocated unmanaged storage, native host only. No GC benchmark, no CLR/Kolt integration, no #105, no production/normal-build/existing-test edits, no provisioning. ABI GO/NO-GO conclusions (104-E5) stay outside this step.
- Criteria: 104-SYNC-NATIVE-1..3 in boundary PLAN inline above (from 104-N1/104-N2).
- DO claims to judge (all numbers source-derived, none guessed): (1) generated kernel — gen22.cpp IRBuilder only, exported `sync_kernel_batch(i32* i32 i32 i64*)` matching #62 C/DllImport shape, SysV register evidence in master objdump, storage contract and stamp positions in observation; objects define only `sync_kernel_batch` with `U stamp`. (2) equivalence — 16 cases × O0/O2 vs compiled unmodified #62 kernel.c `batch` plus independent pure-Python recomputation from kernel.c/Program.cs (4096 uint32, j+17, j=i&4095, recurrence, carried seeds, returned state + whole-buffer hash*31 checksum, stamp counts/sentinels/monotonicity); stamp values differ by run time, names differ, negative-n extra case stated. (3) timing — native call boundary only (external stamp, call, external stamp; internal progress stamps inside), warmup then reset x=1 chained measured batches, denominator = refchain-confirmed completed batches per invocation; pooled medians/means/sd/p99/min-max and ~50 ns n=0 harness floor (not subtracted) in observation; O0 = opt default<O0>+llc -O0, O2 = opt default<O2>+llc -O2, host g++ -O2 constant; no equivalence claimed to #62 P/Invoke/GC timing; no speedup threshold.
- Environment: pinned user-local LLVM 14 (1:14.0.0-1ubuntu1.1) absolute paths, LD_LIBRARY_PATH for extracted tools / baked rpath for generator binary recorded in master log; no sudo/provisioning/downloads; Context7 /llvm/llvm-project v14 consulted before API use.
- Counters: Cycle N=22, Plan revision r=1, Attempt n=1/3, contract rv1. Step 21 closed N=21/r=1/n=1/3 @ee8e4481942447b6c81e24b2d42489c70ef87876 preserved; Steps 1-21 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 22 candidate — none (no prior CHECK/fix/recurrence in this step; first-attempt runner link failure preserved in evidence, not a CHECK defect key). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47cd6d4bffeOHvZNz1oTGDRJ9. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 22):
  - src/gen22.cpp sha256=2c05f3bdfbce2e4f4cb380a08de19c9f00409d640bc06a319937e262c06d06c6
  - src/host22.cpp sha256=2500611c1dbf2a281a7723b46a73fcb6991c0919f61687ab0638726be2ed88ce
  - ir/sync_kernel.ll sha256=552105a9c88af6183a96dbe24fad9fbb5453d2eb69f468d6a3fc271943e5a3b0
  - build/o0.ll sha256=938e866055bfed80ac210467da34bfda730f0f28d14ce46f28bcd0f60d565ef0
  - build/o0.o sha256=b1b7defae9af339ac75a188e043a1dcfd70ad310000d9689e16b42dc299de644
  - build/o2.ll sha256=7276def7b3aba31220341322e66a918d92f8a5aa715ee36b05817e92bd8066c6
  - build/o2.o sha256=66debef684559f11ad8ad32516543a23d4019b68019debeeaaf00fabef41bfdc
  - build/kernel_ref.o sha256=9d909fdfbcb60e657bf6b0d451af7c697d1329e6fc771e6053b1bdcefae75200
  - observation-step22.md sha256=f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873
  - do-report-step22.md sha256=4d4aa81eed1018bc396a3f9cc48ea69045d954f96c871ae8e1a51e3415511460
  - check-packet-step22-pending-attestation.md sha256=b8bc7b517dd4e78062065d30aca64609bede71b158e17b9b7ae0c4f127e05b6f
  - build_run22.py sha256=3ad811ee96b4db1967bcf149461d50bff1fa015a1492d40749e47b407fde8518
  - verify_step22.py sha256=201a9036615ccf22a84bbfc38b49fd74c50ced5abd224eae570efc9d4451e62f
  - collect_compat22.py sha256=4586aeeecdb72905176191303563df8907c61c0abe71c5a65934a691baf862ff
  - open_status22.py sha256=c928092d7c9f4f242b07a9758573792e68e5d2e5060fb3df8a463f84ba0ba982
  - freeze_status22.py sha256=4a5ed5305aefca9366d83de62983acfaf72b628a8fd4126befde991dfc88d25e
  - copy_checkpoint_freeze22.py sha256=ed99ded6cff1a1122a3f93fb17f88078cceaa3a63bd0e8e589f2a8983a92cbc0
  - build_packet22.py sha256=ed88a69154b15f09f6d58be2c5cfee747c6c8f2ce642cb46b99cf9d7801537e4
  - logs/run-step22.log sha256=8f3563123f24657ec9ca6cdfd53391eaedba82885ddff19efc694efd46455fec
  - logs/run-step22-first-failed.log sha256=6c5c22c26a568f06d66ad800ba247db3b06ec741113e36b65b23454d2e67a3c7
  - logs/verify-step22.log sha256=add22ae0b0b6a504bbd0a4ff45a1ce39879dfb77ad866861f3f1c13001eb2bac
  - logs/verify-o0.log sha256=bd08d6fa7cbba6400e226fca9cd99026e6a57edaa978b0a11db9989e41f3cfa8
  - logs/verify-o2.log sha256=bd08d6fa7cbba6400e226fca9cd99026e6a57edaa978b0a11db9989e41f3cfa8
  - logs/compat-step22.log sha256=a5637a0a62d0a92bb46b86e99dad67f416f8eb316b1f7aff11764730be00bb34
  - logs/task-start-compat-step22.log sha256=f2b6a0c2d7247c9979cb64cc434fb4fe63046569e924ff2b8019be506e3c9ce1
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step22.log — master argv/exit log (llvm-config/opt/llc versions, gen build+run, kernel_ref gcc build, opt/verify/llc/nm/objdump/readobj per variant, host builds, verify/refchain/timing invocations) RESULT=PASS exit 0; logs/run-step22-first-failed.log — preserved first attempt (timing-host link exit 1, runner FileNotFound exit 1) before same-attempt fix.
  - logs/verify-o0.log, logs/verify-o2.log — 16 CASE lines each vs #62 batch (returned state, buffer checksum, stamp slots/sentinels/monotonicity; values are CLOCK_MONOTONIC of that run).
  - logs/refchain-n{0,256,4096,65536,1048576}.log — #62 C reference final states for timed chains (source-derived checksums, never guessed).
  - logs/timing-{o0,o2}-run{001,002,003}-n{0,256,4096,65536,1048576}.log — raw per-batch ns lines, 30 invocations.
  - logs/verify-step22.log — 202/202 PASS recomputation/statistics from raw logs (exit 0).
  - logs/compat-step22.log — backward-compatible vs HEAD: PASS exit 0, only status modified vs HEAD.
  - logs/task-start-compat-step22.log — cumulative from a35bd10c25993937e578e981adc92c2c908fc7a4: PASS exit 0; 21 commits, 891 tracked paths .pdca-only.
  - ../logs/external-checkpoint-copy-freeze-step22.log — cp/cmp exits 0, both sha256 0d051f08…8b4bf15e0, sizes 854910/854910, HEAD/branch recorded; pair attested above (literal).
  - observation-step22.md / do-report-step22.md — binding, ABI/storage contract, equivalence, timing table and limits, failed runs.
- Known limits: timings bound to pinned LLVM 14 objects/host, stated sizes and this host/run conditions; ~50 ns n=0 harness floor not subtracted; stamp values are run timestamps (positions/counts compared, values not); O0/O2 host constant g++ -O2; no #62 transition/GC timing equivalence; ABI GO/NO-GO and integration conclusions remain #104 remainder; #105 not opened.

<!-- end CHECK handoff -->
