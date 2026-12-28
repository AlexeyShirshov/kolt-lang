# CHECK packet — Step 24 PENDING primary attestation (NOT a ready receipt)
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

### Tests are judged on the applicable complete scope

Prove the required scope with actual selected and executed cases. Report skips and missing provider
prerequisites explicitly; compare any skip budget against the applicable complete scope, not a filtered
subset. Keep separately required coverage and integration gates distinct. Report only applicable
metrics and configured thresholds. A broken mutation harness yields no score; a controlled mutant
can demonstrate a specific assertion but cannot stand in for a required full score. Justify surviving
mutants against the criterion where mutation is required.

If discovery and results use different identifiers, retain the mapping for the actual build,
runner, target and selection. An exact transitive join (discovery ID → unique display name →
TRX result ID) can establish case identity. Show both links and full one-to-one coverage,
including parameterized cases. Counts alone, collisions or missing links leave those cases
unverified. A join cannot replace a specifically required native-ID receipt.

### Coverage comparison and report reuse

Bind baseline and candidate to their respective inputs; source equality is not comparability. Compare
the same measurement basis: metric, scope, exclusions, instrumentation, provider and relevant
environment. Report the denominators, including new branches in the candidate; attribute branch
deltas only with a defensible mapping. A filtered diagnostic report cannot satisfy a complete gate.
Combine reports only with comparable configurations and preserved branch data.

Retain raw reports immutably. Reuse valid baseline, raw and summary evidence while their relevant
inputs remain equivalent. A summary failure does not invalidate valid raw coverage; use it to
recover the still-needed report. Neither a new attempt nor a CHECK continuation invalidates evidence.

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


## PLAN Step 24 boundary (complete, verbatim)

# PLAN — открыть #105: шаг 24, определить пробел компиляции на реальном Kolt-образце

**Форма:** `pdca / incremental`, по исходному `plan-r1`. **Overlay шага 24:** `pdca-dotnet` — проверяется действующий .NET frontend и связывание с фактической CLR-декларацией. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и все исходные критерии #105 сохраняются.

**Решение границы.** Открыть #105 локально. Независимый CHECK шага 23 отдельно подтвердил **полный gate #104**, ACT закрыт (`N=23/r=1/n=2/3`, принятый локальный HEAD `65a4c180e8251d6e7321ae925b1e27329a9c28de`). Это и есть отдельное решение PLAN о переходе к #105, не завершение кампании. Принятые артефакты #104 использовать только как опору, **не изменять**.

## Результат и приёмка шага 24

**Один воспроизводимый отчёт о границе поддержки текущего компилятора на фактическом Kolt-образце `Reader.ReadAsync(): Task<int>`.** Это выполняет первый пункт `105-P1` — *“Identify missing compiler support first.”* Нужен результат для точного образца, а не повтор вывода разведки о том, что в просмотренном `src/compiler` не найден LLVM backend.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-BASE-1` — из `105-T`, `105-P1`, `105-D4` | Воспроизводимые входы на Kolt различают получение Task без await, ожидание Task в образце с сохранённым `seed` и прямой вызов ожидающей функции. Для проверки связывания используется фактическая CLR-декларация `InteropProbe.Reader.ReadAsync(): Task<int>` из изолированной fixture. Отличия от предложенного синтаксиса явны и не меняют смысл сравнения. | Исходники и метаданные fixture позволяют отличить проверку нужной декларации и трёх форм вызова от несвязанного имени, C++-замены или CLR-only демонстрации. |
| `105-BASE-2` — из `105-P1`, `105-T` | Для каждого входа установлен последний подтверждённый этап текущего пути и первая наблюдаемая граница: синтаксис, связывание, вывод suspension у функции и прямого вызывающего, либо target lowering — в зависимости от того, что действительно достигнуто. Отклонение образца допустимо как результат диагностики, но недостигнутые этапы не объявляются проверенными. | Фактические входы, версии, команды, exit codes, диагностика или полученные артефакты различают ограничение языка, проблему с метаданными, недостающее lowering и сбой среды. |
| `105-BASE-3` — из `105-P1` | Отчёт указывает, какой подтверждённый пробел нужно закрыть первым для изолированного Kolt → native пути и что пока неизвестно. Существующие `GetAwaiter`-проекции `dll2klib` и CLR state machines в `bir2cir` описаны как managed support, **не** как native support и **не** как отсутствие всякого `.await()`. | Сопоставление результатов образца с текущими границами компилятора и принятыми handoff/ABI #104 показывает, что можно использовать и чего ещё нет. Отсутствие находок в `src/compiler` не выдаётся за глобальное отсутствие прототипов. |

DO выбирает способ получить диагностику, CHECK — доказательство. Шаг не требует заранее работающего native lowering и не засчитывает end-to-end исполнение. Сохраняются все `105-T/P/M/E/D/S`, включая реальный Kolt → native, direct CLR completion, принудительный resume **той же** корутины на другом живом OS-потоке с `7 + 35 = 42`, fast path, гонки и смешанный синхронный прототип по #62. Диагностика не даёт права сузить эти требования.

## Ограничения и передача

- **Область:** до любой записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. Только изолированные входы, fixture и свидетельства; без изменений production compiler/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104. Действует дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- **Среда:** использовать доступный локальный инструментарий. Закреплённый user-local LLVM 14 и его loader-условия сохраняются; provisioning и `sudo` запрещены. Сведения о JDK исторические: не объявлять его текущим блокером без относящегося к этому шагу наблюдения. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4` — `make verify-frontend`, exit 0, 32 passed; это не проверка образца #105 и не full gate.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без fetch, tracking-изменений, push, PR, записей в issues, merge или публикации. Outgoing ACT фиксирует **`N=23 → N=24` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой проверки primary.

**Передать executor шаг 24 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 24 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 65a4c180e8251d6e7321ae925b1e27329a9c28de.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 24): .pdca/issue-104-105/rv1/step24/.
- Counters (from status): N=24, r=1, n=1/3; contract rv1. Step 23 closed N=23/r=1/n=2/3 @65a4c180e8251d6e7321ae925b1e27329a9c28de preserved (accepted, separate full #104 gate accepted, campaign not done); outgoing Step 23 writer ses_d47be6d36ffepTo1w0gEMG56tR idle/manual no live handles. Defect history for Step 24: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 24 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible diagnostic report on the current compiler boundary for actual isolated Kolt samples against actual CLR declaration InteropProbe.Reader.ReadAsync(): Task<int> (105-BASE-1..3): obtain Task alone, await with local seed, direct caller of awaiting function; last confirmed stage + first observable boundary per input distinguishing syntax/exact binding/suspension inference/target lowering/environment; managed dll2klib GetAwaiter + bir2cir CLR state machines as managed support only; first gap to close + unknowns. NO native execution claim, NO CLR-only/C++ substitute, accepted #104 artifacts unchanged, no production/normal-build/existing-test changes, no provisioning.
- Criteria sources: boundary PLAN inline above (105-BASE-1..3, from 105-T/105-P1/105-D4). Full original #105 text preserved (all 105-T/P/M/E/D/S, incl. real Kolt-to-native, direct CLR completion, forced cross-thread resume 7+35=42, fast path, races, mixed sync prototype) — this diagnostic step does not narrow or credit them.
- DO claims to judge: (1) Fixture declaration observed exactly by metadata (InteropProbe 1.0.0.0; Reader public static sealed; ReadAsync public static, 0 generic params; sig blob 00001512390108 = GENERICINST CLASS TypeRef-row14 Task`1 x I4). (2) Frontend CLI actually run (21 runs, per-run logs): a-obtain exit0 accepted; b-await exit1 KFE0002(5,27) call-on-non-name; b2-member exit0 accepted syntactically; c-direct exit1 same callee KFE0002; d-generic exit1 KFE0002(3,20); e-suspend exit1 KFE0002(3,1)+(5,27); p-proposed exit1 KFE0002(4,32)+(5,27). frontend check = parse+ownership only (no binding). (3) Semantic binder NOT run: Kolt.Semantic.dll absent (test-s exit1), stage-0 needs Java (build.sh need_kotc), java -version observed exit127/FileNotFound in this dispatch only as relevant environment evidence; no provisioning. Binder KSE0008 (unsupported Task<int> return decode; only Int32/Boolean/Void) and KSE0017 (member access beyond IntArray.size) are PREDICTED from exact sources and labelled as such, never as observed. (4) Suspension inference absent in slice (no suspend syntax admitted; coroutines out-of-scope frontend-foundation:62; types Int/Boolean/Unit :33; CLR primitive signatures :36) — direct caller gets no suspension. (5) Managed GetAwaiter (dll2klib AddAwaitBridge) + bir2cir AwaitPlan cold-core = managed CLR support, not native, not absence of managed await. (6) Verify 80/80 PASS after preserved first-failed 72/80 (wording); compat + task-start PASS (backward-compatible, delta confined to .pdca/).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d47a6a95fffeQ2LM7S8s5wV62S. Independence is driver's to verify.
- Frozen candidate pins (sha256):
  - observation-step24.md sha256=e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e
  - do-report-step24.md sha256=6f1d41d6928ff90ee60f3bf562b80262be6a25d09d3d44400a1a129355c5ffc4
  - samples/a-obtain-task.kolt sha256=70a5a511b1178975f0f9579696df1f03567d2ddf796ed33e13b8b301236ce290
  - samples/b-await-seed.kolt sha256=722d633ea20cd3a63ee1b3191748f38606a8fdf94d897fa9228f1c71bca5d83c
  - samples/b2-await-member.kolt sha256=5c9e66a55304acfca8ebb39f9a54d51967dbd4ed7bb67f9123dd029e10b26053
  - samples/c-direct-caller.kolt sha256=e6b68741f3a40d14d67660d6e979bce2c80e384b795a004fca5889bd8081a3d4
  - samples/d-generic-task-type.kolt sha256=841772d529ec781c2cfff6ea0a5a4c3945bb9002f3af12b7f7a61c2bd4a0c6f0
  - samples/e-suspend-modifier.kolt sha256=b09c0b1f361c631076f82d0fd44fd88fbd03f12919f7184aa871aebbda10e979
  - samples/p-proposed-syntax.kolt sha256=543f77c007b83d5b3acb8326bdf7a80f0a9682785165dd78c7a54348074479f9
  - fixture/Reader.cs sha256=13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0
  - fixture/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture/out/InteropProbe.dll sha256=6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4
  - inspector/Program.cs sha256=a4ab7a8f73cfc06eb43b1d4a1d4b032f34e4415c29e17094cff9216a84ff46d9
  - run_step24.py sha256=588bbe3a09a597dcac03e6f6a805ac804f64cfac917c4d8dcb5d581f69f7e299
  - run_inspector2.py sha256=b365971c402c1e68a1e7828ceec7c0f9ea21e383ba6722c8d9cd39f9641d17d1
  - verify_step24.py sha256=f63f65013ab50a6a11158738aa198cfe91056052fdcbf8902f19783bbd50dc7f
  - collect_compat24.py sha256=431a079420da8d53fb18252efb780c53a40d75736eba8ed6db685d96e364640b
  - logs/verify-step24.log sha256=96cab8e0f6e1e29e0de948468ac5c0cbab6c727d3adcdd6d70e85ee9c6a339ad
  - logs/verify-step24-first-failed.log sha256=5039ad0034945d21a779248a2460d4a4eace8a94bb322095389530a249ee0ad9
  - logs/compat-step24.log sha256=59c714c13de89b9ac90816c0c1a77183e36d5527275cf6c22e438550dfd62ecf
  - logs/task-start-compat-step24.log sha256=a6fc7841641285a0dc2d71dc9d53a2819c74672fc42a58006b3e0eee6a29cd2d
  - logs/frontend-summary.log sha256=dbdbf309e25d081ef756224da68e803e6b060e964e3054c14fc6be754267dc53
  - logs/metadata-inspector2.log sha256=60c3525e5ad5009b6f1f5bcccdafe6f9c9be20cdb5a16c7f9d21bda5ce7c3288
  - logs/env-compiler-identity.log sha256=e277e773624053c4b8cfa02b3a073e2fa3bb291bc6f5a8d138e71a9bd256d983
- Evidence pointers (full logs under evidence root):
  - observation-step24.md — diagnostic report (fixture metadata decode, per-form stages/boundaries, predicted-vs-observed separation, managed-vs-native, first-gap order, unknowns, repro).
  - logs/run-frontend-*.log (21) + logs/frontend-summary.log — argv/exit/diagnostics/AST per sample.
  - logs/metadata-inspector2.log, logs/build-fixture.log, logs/env-compiler-identity.log, logs/env-java-version.log — declaration identity, compiler/environment identities.
  - logs/verify-step24.log — 80/80 PASS; logs/verify-step24-first-failed.log — preserved 72/80 first pass (wording mismatches in verifier/report, samples unchanged).
  - logs/compat-step24.log, logs/task-start-compat-step24.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - do-report-step24.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO. Binder conclusions labelled PREDICTED must be judged as unverified-by-run unless CHECK obtains binder evidence through its route.

<!-- end CHECK handoff -->
