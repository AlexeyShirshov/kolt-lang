# CHECK packet — Step 40 corrective n=2 PENDING primary attestation (NOT a ready receipt)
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


## PLAN Step 40 boundary (complete, verbatim)

# PLAN — открыть шаг 40: исполнить смешанную синхронную цепочку #105

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и все исходные критерии #105 сохраняются.

**Принятая опора.** Шаг 39 закрыт (`N=39/r=1/n=3/3`), чистый HEAD `df7a33ec421ab4e999a5d5b9a81466f342266e24`. Приняты 340 последовательных pending-циклов и отказ устаревшего handle при естественном переиспользовании в проверенном сценарии. Это не доказывает конкурентный ABA или безопасность перекрытия с forced GC. Синхронный baseline #104 даёт native-only опору, но не доказывает CLR-вызов.

## Результат и приёмка шага 40

**Один исполняемый образец из фактического Kolt-исходника, демонстрирующий `managed → native → managed → native → managed` с правильным результатом.** Это функциональный срез `105-S1`: managed caller вызывает сгенерированное LLVM-ядро, оно вызывает managed код через reverse P/Invoke, продолжает нативное вычисление после callback и возвращает результат managed caller.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-MIXED-SYNC-1` — из `105-S1`, `105-S4` | Изолированный прототип компилирует фактический Kolt-образец. Показаны generated IL для managed caller, LLVM IR для синхронного native kernel и сгенерированные transition stubs для данного сценария. Рукописная fixture или host может предоставлять среду исполнения, но не заменяет Kolt-ядро или сгенерированную связку. | Исходник, generated IL/IR/stubs и загруженные артефакты связывают обе стороны границы с Kolt-программой и отличают её от рукописной демонстрации тех же вызовов. |
| `105-MIXED-SYNC-2` — из `105-S1`, с сохранением `105-S2` | В одном синхронном вызове фактически наблюдаются все пять звеньев цепочки. Вход managed→native использует ordinary P/Invoke без `SuppressGCTransition`; вызов из native в managed проходит через reverse P/Invoke. После callback нативное продолжение использует его результат, и итоговое значение наблюдается у исходного managed caller. | События, записанные во время исполнения, связывают переходы и значения с одним вызовом. Они отличают вложенный callback и последующий возврат от отдельных, несвязанных запусков или результата, вычисленного только в хосте. |
| `105-MIXED-SYNC-3` — из `105-S1`, часть `105-S4` | Для образца явно описана граница допустимого native-региона и то, какие managed операции доступны только через явный adapter. Рецепт воспроизводит генерацию и запуск с фактическими командами, версиями, target и exit codes. | Описание и артефакты показывают, что исполнил сгенерированный регион, а что сделал adapter. Это подтверждает выбранную границу образца, не общий автоматический partitioner. |

DO выбирает реализацию, CHECK — доказательство. **Шаг не засчитывает** временные сравнения по #62 с forced blocking GC и без него, `lend` / `lend mutable`, полную проверку eligibility или containment исключений на отказных путях. Принятые async-результаты сохраняют свои границы; успех синхронной цепочки не доказывает безопасность конкурентного ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=39 → N=40` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 40 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 40 corrective candidate freeze at n=2, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD df7a33ec421ab4e999a5d5b9a81466f342266e24.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 40): .pdca/issue-104-105/rv1/step40/.
- Counters (from status): N=40, r=1, n=2/3 (corrective DO started at n=2; N/r unchanged); contract rv1. CHECK r1 (ses_d4662ab24ffeZGNDLtN5awMylG, check-report-step40-r1.md sha256 3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15) verdict not accepted at n=1/3 on attested freeze pair 10e278df…a2e643: 105-MIXED-SYNC-2 met, 105-MIXED-SYNC-1 unmet (key 105-mixed-sync-managed-caller-not-from-kolt), 105-MIXED-SYNC-3 unmet (key 105-mixed-sync-boundary-dllimport-mismatch); both keys first confirmed at n=1, no prior CHECK fixes (verified absent from defect history before editing); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 020bc7f0…dc385, status-n1-frozen.md = attested pair 10e278df…). Step 39 closed N=39/r=1/n=3/3 preserved; outgoing Step 39 writer ses_d468acdbdffeJOTrvQ3m9pcJ2C idle/manual. Step 40 opened by fresh sole writer ses_d4668071bffe5HTi7tn0p9NnBP against boundary pair 1c60c0e6196da734ae78899338b3e2cf8cc7b2a45b320473c4ef0f92d0da48d3.
- Form/scope: pdca-incremental campaign, Step 40 corrective only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Correct the n=1 candidate so the initial managed caller is generated from the actual Kolt sample with demonstrable provenance Kolt source -> generated managed IL/assembly -> traced invocation; a handwritten host/fixture may load and invoke the generated managed entry and provide the explicit adapter environment but must not itself implement the managed caller that invokes the native kernel. Preserve the one-call chain managed → native → managed → native → managed, ordinary P/Invoke entry metadata, reverse-P/Invoke callback, native continuation using the callback result, and final result at the original managed caller on both seeds. Correct native-region-boundary.md and related bindings so the transition description exactly matches executed artifact metadata (no absent DllImport argument claimed). No #62 timing, lend, eligibility, exception-containment, concurrent-ABA or forced-GC claims. Full original #105 remains open; no production/normal-build/existing-test changes.
- Criteria sources: boundary PLAN inline above (105-MIXED-SYNC-1 from 105-S1/105-S4; 105-MIXED-SYNC-2 from 105-S1 with 105-S2 preserved; 105-MIXED-SYNC-3 from 105-S1 part 105-S4). Full original #105 text preserved via scout refs.
- DO corrective claims to judge: (1) Two-region Kolt sample `samples/mixedsync.kolt` sha256 cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb (@native kernel: Adjust then mid*2+5; @managed managedCaller: whole-return kernel(seed)) compiled by NEW successor compiler `compiler/kolt_mixed_native2.py` sha256 96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69 (n=1 compiler preserved unchanged in n1-snapshots; Adjust bound by inspector descriptor blob 00010808; 8/8 probes exit 1 with no IR and no generated managed source, including unannotated, @managed-Adjust and @managed-non-tail). (2) Generated managed caller provenance: compiler emits `build/generated/ManagedCaller.cs` sha256 364008d964dbd543f84de380cd64fbe3fd01b6e3fe0fd6ae8f0d3605db33f35c + csproj sha256 fcd04bea517ec19a60973fed5e15aa78d132e747c42d3974bffeaaba443867d3; built MixedGenerated.dll sha256 18f3f83d1f51f188b743ba252a628a98d18e9e5cded2914ad6f363905ffc8205. Generated IL: managedCaller traces LINK1, calls Native_kernel P/Invoke (DllImport EntryPoint=kernel CallingConvention=Cdecl + UnmanagedCallConv CallConvCdecl; no suppress-GC-transition callconv in source or IL; no such DllImport argument exists or is claimed), traces LINK5. Handwritten host (host/Program.cs sha256 86527959c4c4814a05c033b65c36fb7fc1527dd68b3719fa55b297abbc83c701) contains no kernel P/Invoke and no NativeCaller; its IL calls only MixedGenerated.ManagedCaller.managedCaller and registers the rooted adapter delegate via the generated setter. Comparable regression: n=1 IL (snapshots) Main->Program.NativeCaller vs n=2 IL host->generated caller->Native_kernel. (3) Generated LLVM IR `build/mixedsync.ll` sha256 fb852305db7b3995d0707851346f5f62be1db12445df2466fdde01b7d2599aa7 defines @kernel + generated transition stub/setter (no native @caller); kernel order transition-return -> stage-2 trace(mid) -> mul -> add -> ret; library sha256 c43a509e1701718386627f0bb61db4c00a3046983b227979e47a3cf08f0da9a4 with logging-only bridge (unchanged). (4) Runtime through the generated caller, one synchronous call per fresh process on one OS thread: LOADER_ENTER -> LINK1 (generated, seed) -> kernel-enter -> transition-enter -> LINK3 callback arg=seed -> fixture mid -> transition-return -> native continuation stage2(mid) -> kernel result -> LINK5 (generated, final) -> LOADER_RETURN; seed7 7->22->49, seed1000 1000->3001->6007; callback=fixture=1, traceCalls=5. (5) Boundary corrected: native-region-boundary.md sha256 073d384ec2c5c67dc565b511cd4eaecc0a7a0fb8c3ba8613f39e06524fca4e4b quotes the exact generated DllImport/UnmanagedCallConv declaration, states DllImportAttribute has no SuppressGCTransition named argument and none is claimed, and confines the claim to the sample regions (@native arithmetic+adapter; @managed whole-return forwarding), not a general partitioner. (6) Pinned LLVM 14.0.0 absolute tools + recorded LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; Context7 re-consulted for the reused P/Invoke/callconv and delegate APIs; code-graph-mcp CLI absent from PATH (recorded), no production C# touched, semantic facts via inspector on both assemblies. (7) Preserved failures: n=1 logs/first-failed* (snapshots cover key traces) and n=2 logs/first-failed-n2/ (NETSDK1022 duplicate Compile items in generated csproj + 63-char pin, fixed by fix_n2_first40.py); final runner exit 0 failures=[], verify 150/150 PASS (logs/verify-step40.log sha256 2926c47b…bd565), compat + task-start-compat PASS.
- Git policy: no commit before independent recheck acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d4668071bffe5HTi7tn0p9NnBP. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step40.md sha256=18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1
  - do-report-step40.md sha256=1306533bc6c2fe098071571fec200c18974fc1e7d3cf7b53b5d0502ca1db5729
  - native-region-boundary.md sha256=073d384ec2c5c67dc565b511cd4eaecc0a7a0fb8c3ba8613f39e06524fca4e4b
  - check-report-step40-r1.md sha256=3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15
  - corrective_open40_n2.py sha256=cebd5bf67740b6b188877c3d96816390fd7a47c9c475cfab59cc84dde1869ed8
  - preserve_n1_40.py sha256=e0e8f5aeaca83aab9f4382e6b9cb6ee936ab6d7094173e64ff469b1ca6b3f3d0
  - fix_n2_first40.py sha256=70762d865156650c5eed74a0f697d6919d026bf671d857572f2a257b7667adf5
  - run_step40_n2.py sha256=5dc2b878d46cfb7c1525cb932ab8ff33c39fa6701bd07003402706cc0c474250
  - verify_step40_n2.py sha256=354af6d26f6121c3254f74b9c66f94ed71746af6b41dd6388c9e3b4de9d4c283
  - collect_compat40.py sha256=74fa940d23a93882cf57eb0a2dc6e71cc75e9834b99675a0bb0e24a526ed6047
  - compiler/kolt_mixed_native2.py sha256=96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69
  - bridge/bridge.c sha256=4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea
  - fixture/SyncProbe.cs sha256=8ab9ff16b2a6b3e49680bcc5e1d3be9cd1568743c8248e3c9da846eb720a76d5
  - fixture/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - host/Program.cs sha256=86527959c4c4814a05c033b65c36fb7fc1527dd68b3719fa55b297abbc83c701
  - host/MixedHost.csproj sha256=9636039b85fffdd6b2ea4fd1e4be5a6f7c2b09d2fd148955d259c495d0b51544
  - inspector-il/Program.cs sha256=f2e6e580ec1f1ed952400bb71bacba9568f0939c79ef218a151ef421e08960c9
  - inspector-il/Step40Inspector.csproj sha256=77ba3d131bf7d9c46525470826093c59a6dc49cfbace1dfec0ea84deeefa6cbd
  - n1-snapshots/manifest.log sha256=020bc7f08726a1e5975bcb416a142a9b55205c901244c3ab6f669c05856dc385
  - samples/mixedsync.kolt sha256=cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb
  - samples/u-await.kolt sha256=b5c05d2d8fe2cb265eb98cbb3261c42ce4cd89dbf25b4243af6224e3035b3080
  - samples/u-managed-adjust.kolt sha256=96576365c67e08aaadfcf88d675c609496fd34f385bc90a36be78295b43c8720
  - samples/u-managed-nontail.kolt sha256=e6fced06886b27678d5e26362e69e170a5a0cf7860a1e29619fc2090dc5327fa
  - samples/u-no-import.kolt sha256=d7abeaa21874459140b9e295a415e9c5697d361cc924cfa44272e424d372a642
  - samples/u-unannotated.kolt sha256=921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
  - samples/u-unknown-managed.kolt sha256=dbdce8049760485c70970b494704b470c58ef04f6258fcd0f63a93394ef1cf38
  - build/libmixedsync.so sha256=c43a509e1701718386627f0bb61db4c00a3046983b227979e47a3cf08f0da9a4
  - build/metadata-descriptor-TAMPERED.json sha256=437705f2a447e1369fa632fa3ffd24fb5cba24c5d9b33ad2a1f397d9224038b2
  - build/metadata-descriptor.json sha256=9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
  - build/mixedsync-capability.json sha256=83046131951249361dc60d97d43c4b4deabd5bd66753b5f975f57d87827edd2e
  - build/mixedsync.ll sha256=fb852305db7b3995d0707851346f5f62be1db12445df2466fdde01b7d2599aa7
  - build/mixedsync.o sha256=798d46536bf15096e10cc2214e762d305fceccb5fd5ad5efdd798d853fcad27a
  - build/generated/ManagedCaller.cs sha256=364008d964dbd543f84de380cd64fbe3fd01b6e3fe0fd6ae8f0d3605db33f35c
  - build/generated/MixedGenerated.csproj sha256=fcd04bea517ec19a60973fed5e15aa78d132e747c42d3974bffeaaba443867d3
  - logs/artifact-manifest.log sha256=2fa4c061be7b0d5739c3145fbca4a84d9261a9ea6b402c11c7189ee16e1a7d26
  - logs/build-fixture.log sha256=20e653fd8fa08214d283c32cb0280ed722f8cddcbf1697543cdd4c7ba30f03d3
  - logs/build-generated.log sha256=bda0d6c426fb68cc8f526d8ea7e0fff5914684ce823f36f7d03c36b207da7207
  - logs/build-host.log sha256=7560b59092086ac69139253290f119d30220d2e8cf5b7595bdfa29a436854004
  - logs/build-inspector.log sha256=cd5f1512c7d99c9a469ec20d35cc5bb6ad57cdd86d0f6af2242040e24e039934
  - logs/compat-step40.log sha256=2f3643248535134f7dce61ebd38bb7fc4e388150eb789ed5267572db4d9add74
  - logs/compile-mixedsync-n2.log sha256=91303b8533638582bf05d7d4ef6ba302c0d7dd08c64c94d2a7177b878926d472
  - logs/compile-mixedsync.log sha256=8c83ee6337c45c1ba5651ab567e11768399edf26975b97ce12db64b8ec6a5e95
  - logs/compile-probe-no-descriptor.log sha256=ce738bd89eac2b61d6d0e2b9b8aa48f99623cf0ad43cea2025610484d2d6d44f
  - logs/compile-probe-tampered-descriptor.log sha256=6ec3c1dd38701de0f18926a975a64b0569bf9d2239b7b26a190500871acddc1e
  - logs/compile-probe-u-await.log sha256=b48dcee694f7ea49b9beeb39655fc54eb4be67c02bf1dafc48f1c79affd1e421
  - logs/compile-probe-u-managed-adjust.log sha256=6cf5532bbac1b0aad82173d726125d48d7a705fa0ea231bd1a0e898307b09d53
  - logs/compile-probe-u-managed-nontail.log sha256=b5e4e3e48186f2e8842bbfdad0b9839e91c62387ba9c517238bf12accd9cda6b
  - logs/compile-probe-u-no-import.log sha256=b9334bf91470f7c6a2cc60d31cbb3fd23ed64683c9c4c3c80c5d00910849622a
  - logs/compile-probe-u-unannotated.log sha256=ab8393d7b88faee65c5c758911531bbafca413051867c4e6d2997e0acb4cec6f
  - logs/compile-probe-u-unknown-managed.log sha256=ba0ea3739b0d88d78ef4e6289062a9197d79f512e86e85798f7df1654d7fdd83
  - logs/env-dotnet-version.log sha256=8ad26bd13a6e1cb29d1b6dc121da62749369374421492642399fc05b34c43b90
  - logs/env-gcc-version.log sha256=d64cb49f93904fc5c730ea49251837852620046d7cf15532693ce3244d43142c
  - logs/env-git-branch.log sha256=16502b1fc03b36765b7a6bef03a114069dae10b66c69a4ab7c52f5733d62a539
  - logs/env-git-head.log sha256=4e93d16f844487ea435dfd62adff57faa363c06ed6c31e33161f9e334570d56f
  - logs/env-git-status.log sha256=0648f385a026b92880f667f823755ab17c218784d042a9432b8bdc352f8a7c01
  - logs/env-git-toplevel.log sha256=0af7760c503ba31500de6643f790c29a76979b8f2481f51f5f94acb2dc6df9ed
  - logs/env-llc-version.log sha256=8628fac94ce23b0079798816d56bf1ac025e07d9935b41066b9cd75570b1aaad
  - logs/env-llvm-config-version.log sha256=feffb1793bcd3a2c60c935df2a6606fb4f9b80c1476d7d64f8db22c34b860ba6
  - logs/env-opt-version.log sha256=ad6211fc1454f4bad1ac589f476f9919c152eb68caae048ac6ca6ac4f8c45e4f
  - logs/env-python-version.log sha256=5626eec52b17fb0deee9dcfff02473ebc7d77f0a6ba253b438a76df841e777a2
  - logs/env-tool-identity.log sha256=c8a56b7398c32f9e473c26f2b6ad25fbd81a21620e1a6dd14cbc897645245f29
  - logs/external-checkpoint-copy-freeze-step40.log sha256=0dcbad09bfc78f1cabc13551ea23e17602db7e1fc1a1a3ef4d154f58713c8ebd
  - logs/gcc-link-mixedsync.log sha256=362db9725345167c4f51a2406c6b01ae35b2b0c11775ef6bfb5c696bbee7bce5
  - logs/generated-managed-source.log sha256=75195346eb9b2b56e0e22b4d0a148751b8e4f1386fc8ed80c097a675ba6137f1
  - logs/il-inspector-generated.log sha256=80345e24d8326998b52027b1245b6af164b0eefe3a8d2d26fcd8f2570786a4d7
  - logs/il-inspector-host.log sha256=860c1a0ddc5bc7b71a670c042dd0e2542b2a9c9c60dad54a4904aaebca9f7a0b
  - logs/llc-mixedsync.log sha256=d72eb8a7967d8313fd92238496b25b3444ff5c954d9c82fd890691aee972f970
  - logs/metadata-inspector-fixture.log sha256=1c909873f0f9502543097cc2675fba1d4d0179e79a022c2fbdfa8271e572cd0b
  - logs/metadata-inspector-generated.log sha256=0b92cc96482013d1b9f81125ccaf89ddfaf648e1911d5bd5b2a0b7f7376edec2
  - logs/metadata-inspector-host.log sha256=9ecb3da0ed5324acad2ac666e8fe7918aeaa1b6963f7ca2608918ec669cd180b
  - logs/mixed-summary.log sha256=3226a024f1d89c7697fe19955d3e9c0976cc4924561aa8bfac45b77ea85f6d0d
  - logs/nm-lib-mixedsync.log sha256=a0bc89936816f061e094b94956ae43427161e3ba23098e173c50ab7399d6d632
  - logs/nm-mixedsync.log sha256=6a472fd1a651107dacdecfc7e91144eafb4844e7bea3433cc172e43ad100eb77
  - logs/objdump-lib-mixedsync.log sha256=85098917a9d18041bc395425181d7e5de553605abaed46a8d135e9216e441d95
  - logs/objdump-mixedsync.log sha256=5378a2b1ba7634a9574952f0a056cbcd6b1af0ff12c36f04ffc84c813465ae11
  - logs/opt-verify-mixedsync.log sha256=6c025b13f663e8daa170f4f963fcbba784d03ab8c8f98aa44e2f75f863f81df0
  - logs/run-mixed-seed1000.log sha256=dc2f85eb48087e9601ae849bf8448bd7baab1e01a7d07c77fd63128317d13145
  - logs/run-mixed-seed7.log sha256=6ef3d52d01e7d3d234411ca8943d73e2e17196e5b1955dd5740c5bf9bf38dfe9
  - logs/run-usage-badseed.log sha256=c797e27a7d2f8560c408f82f7cd60a5acc72aea21b6132a1167f2318dbc747cc
  - logs/run-usage-noargs.log sha256=0c64b5c764353d8626fbc927667c05f5877f3234d4543fd200d7e5050f96cc35
  - logs/step39-pins.log sha256=19c83e08ec06b2b4588de48b4c6540069d95ac61084ff1a90a6dbc9b6b4e80c9
  - logs/task-start-compat-step40.log sha256=d82d2c6c1a5e4b7d4df974a5dc4b9b857dccd1ce70027fdac21068689a7b06de
  - logs/unsupported-summary.log sha256=9295d62deb54cc5fc26a280d36f2202fa583272f867a472601a88c960091a84f
  - logs/verify-step40.log sha256=2926c47b45356bd2511bbfb259f70f09e9598b4e982f72083bf58af9ab4bd565
  - logs/first-failed/build-host.log sha256=3ee40c0af839a734c9a1aad3f7ba531ac675f3973b52aecc62ef6d68a48d8666
  - logs/first-failed/build-inspector.log sha256=aa4b1a713d8b389dd0fbf1350e4e0799b48f7422b0c6f2793d7fa024cdcbf76c
  - logs/first-failed/compile-mixedsync.log sha256=c02ff67ec34ec733cdbd0788b622d445db152c8cee5877a912aaa26f6744df2a
  - logs/first-failed-n2/build-generated.log sha256=64b51adb1fb97c7f0b3b1a97f94f0c791b07341ed23e0adf0906e924babe5dac
  - logs/first-failed-n2/build-host.log sha256=2b1bcfed420a1cb0dc6c010486c36d0b09ed99fb601d9fca1da6c22063e1e7d3
  - logs/first-failed-n2/compile-mixedsync-n2.log sha256=e1c83d0599ef3fc9add6b12f8fca423b4634a5a1f09d94a1da0c859446735aef
  - logs/first-failed-n2/run-mixed-seed1000.log sha256=9d9240cdf7cf285eab9fb8cc697ee9b5cfdf08947e34948c78a67bb35c739e02
  - logs/first-failed-n2/run-mixed-seed7.log sha256=066ace1fd459cd53101adb672c904708d95b3573c22e759727ae60a34ec7dc59
  - logs/first-failed-n2/step39-pins.log sha256=75f2c82c803b2fa0dd4c4a635c2c2e24de29e6dcd7fd49837ab0e5625c421539
  - logs/first-failed2/build-host.log sha256=d816b0ad3214d0e946b089c4eb24b6cca28b1c0e6ae203c9eac39905243ae508
  - logs/first-failed2/build-inspector.log sha256=07a7a7993580f4431fef3890ff96c366d5f4991fcb76442d0609eb8de88dfd14
  - logs/first-failed2/compile-mixedsync.log sha256=bbe66b2e74c3cce78922c4227ee555005753c16244ced01720901e9a1ec8c4a2
  - logs/first-failed2/il-inspector-host.log sha256=65b57d7f2369411203a0bf2157765f847e0162c48381b56efca3c7f42311aa57
  - logs/first-failed2/metadata-inspector-fixture.log sha256=a053ae0a98efa681630452d719153aadf8d59c500bdced6d513ff3d69460d76e
  - logs/first-failed3/pre-expand-il-inspector-host.log sha256=7ebb160fb22485113adf233200546141a37ff794417bb18f9b9debbac858cfed
  - logs/first-failed3/pre-expand-mixed-summary.log sha256=0bef00b2a2577f78d51cec0354295649b98d0648b509ab34e48a7c43f722a13b
  - logs/first-failed3/pre-expand-run-mixed-seed7.log sha256=d3778b5f9d865f0e599690ab4214bfc6e2dfe603bd662b525d3243ccc957947d
  - logs/first-failed4/verify-step40-first.log sha256=6cd9b91e39fbd643c7d8e1b6779f1c76f23db5a8398d6b3c8abdf873c41fdfd5
- Evidence pointers (full logs under evidence root):
  - observation-step40.md — corrective §0 (keys, snapshots, comparable regression), two-region sample/compiler, generated IL provenance (§2), IR/stub and both runtime chains through the generated caller (§3), corrected boundary (§4), preserved failures, environment/compatibility, limits.
  - native-region-boundary.md — exact generated P/Invoke declaration, no-absent-argument correction, sample regions vs adapter-only operations.
  - check-report-step40-r1.md — literal CHECK r1 verdict (not accepted at n=1) with both confirmed keys.
  - logs/run-mixed-seed7.log, logs/run-mixed-seed1000.log — LOADER->LINK1(generated)->native->LINK3->native-continuation->LINK5(generated)->LOADER chains with values.
  - logs/generated-managed-source.log — compiler-generated ManagedCaller.cs/csproj with hashes (provenance from Kolt).
  - logs/il-inspector-generated.log, logs/metadata-inspector-generated.log — generated caller IL/metadata: managedCaller->Native_kernel, EntryPoint=kernel, Cdecl/[CallConvCdecl], no suppress.
  - logs/il-inspector-host.log, logs/metadata-inspector-host.log — handwritten host IL: calls only the generated entry, no NativeCaller/kernel EntryPoint.
  - logs/mixed-summary.log — both RESULT lines + usage negatives + all candidate hashes incl. generated cs/csproj/dll.
  - logs/compile-mixedsync-n2.log, opt-verify-mixedsync.log, llc-mixedsync.log, nm-*.log, objdump-*.log, gcc-link-mixedsync.log; logs/unsupported-summary.log — 8 probes exit 1, no IR/managed output.
  - logs/first-failed-n2/ — first n=2 runner attempt (csproj Compile duplication); n1-snapshots/ — preserved n=1 candidate/evidence incl. Program.Main->Program.NativeCaller IL regression.
  - logs/verify-step40.log — 150/150 PASS; logs/compat-step40.log, logs/task-start-compat-step40.log — backward-compatible PASS; logs/step39-pins.log — accepted artifacts + n1 snapshots hash-checked.
  - do-report-step40.md — DO summary of the correction and non-claims.
- CHECK independence/evidence note: candidate frozen at n=2; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO (a further correction would be n=3 only per base counters).

<!-- end CHECK handoff -->
