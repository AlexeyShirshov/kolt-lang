# CHECK receipt — Step 39 READY recheck (evidence-round-1 freeze pair attested by primary)
READY for independent recheck CHECK: the round-1 freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash, every candidate pin carried in the frozen packet, and the round-1 evidence pins before assembling this receipt (mismatch would hold packaging). Counters N=39/r=1/n=1/3 unchanged (evidence-only round 1 spends no attempt); candidate library unchanged. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-39 evidence-round-1 checkpoint pair (N=39/r=1/n=1/3; candidate library and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1827674/1827674; mtimes 2026-12-28 02:59:32 +0500 / 02:59:39 +0500.
- Git: ahead 8 (steps 31–38 local commits, not pushed); only status file modified-uncommitted; no step-39 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to af3fb6a3…658ffce78, superseding c762f2c3… pair.

Proceed with recheck of step 39 (evidence round on the open 105-REPEAT-3 point): targeted natural-slot-reuse evidence on the unchanged library — query distinguishes generations 1 vs 9, but the state-changing ABI accepts only an IntPtr without generation; isolated probes on live cycle 9 mutated its state (isolated from the frozen traces). Whether this satisfies or bounds the requirement is for CHECK to determine. No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 39 boundary (complete, verbatim)

# PLAN — открыть шаг 39: повторные циклы pending `await` в одном процессе

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 38 закрыт (`N=38/r=1/n=3/3`), чистый HEAD `d6c0b47909e047f61903e8e554a44ae569c56eae`. Приняты замеры затрат с одной операцией на свежий процесс. Попытка выполнить серию внутри процесса выявила ограничение жизненного цикла экспериментального bridge, включая исчерпание реестра из 128 записей на pending-пути. Это не результат о скорости или безопасности повторного использования token. Шаг 38 не переоткрывать.

## Результат и приёмка шага 39

**Одна воспроизводимая серия последовательных pending `await` из фактического Kolt-исходника в одном процессе, без перезапуска bridge между операциями.** Каждый цикл завершается и освобождает свои ресурсы; закрытая операция не может стать действительной за счёт появления следующей.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-REPEAT-1` — из `105-P1..2`, `105-E2`, `105-D1` | Серия проходит прежнюю границу в **128 завершённых операций** в одном процессе. В каждом цикле реальный pending Task вызывает suspension; после подтверждённого yield его CLR continuation через native C ABI trampoline возобновляет ту же сгенерированную frame ровно один раз. Вызывающий получает один проверенный результат на операцию. | Записанные при запуске идентичность процесса и bridge, порядок циклов и связь `Task → token → frame → результат` отличают рабочую серию от запуска свежего процесса на каждый await или от подсчёта попыток вместо завершённых операций. |
| `105-REPEAT-2` — из `105-P3..4`, `105-E2` | Каждый цикл освобождает принадлежащие ему frame, rooted handle и ресурсы операции после последнего использования. Рабочие записи завершённых операций не накапливаются как активные. Сохраняемые служебные данные и границы их хранения указаны отдельно; одно увеличение лимита не считается исправлением жизненного цикла. | События выдачи и освобождения и число живых ресурсов на границах циклов показывают cleanup **до выхода процесса**. Отчёт отличает удерживаемое служебное состояние от утечки frame или handle. |
| `105-REPEAT-3` — из `105-P4`, `105-D2` | Идентичность завершённой операции не даёт доступа к состоянию следующей живой операции и не позволяет её возобновить или завершить. Проверяется защитное поведение поддерживаемой границы opaque token, без принудительного совпадения адресов или обращения к освобождённой памяти. | Наблюдения смены циклов и проверки допустимости token связывают отказ с прежней логической операцией, а нормальный claim — с новой. Вывод ограничен проверенной последовательностью и не выдаётся за доказательство безопасности конкурентного ABA. |

DO выбирает протокол идентичности и способ выполнить серию; CHECK — доказательство. Граница в 128 операций взята из наблюдавшегося ограничения, а не из цели по производительности. Сохранить фактические команды, версии, target, exit codes и число завершённых циклов.

Сохраняются Task-only, completed fast path и принятый прямой resume без ожидания, polling, libuv wakeup или Kolt scheduler. Этот шаг не засчитывает конкурентное переиспользование token, forced GC при перекрытии callback с release/destroy или повторные циклы completed fast path. Также остаются исходные требования к смешанному синхронному прототипу и его временным измерениям. **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=38 → N=39` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 39 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 39 candidate freeze, READY recheck receipt (evidence-round-1 freeze pair attested by primary; dispatch recheck CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD d6c0b47909e047f61903e8e554a44ae569c56eae.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 39): .pdca/issue-104-105/rv1/step39/.
- Counters (from status): N=39, r=1, n=1/3 (first attempt; no corrective rounds); contract rv1. Step 38 closed N=38/r=1/n=3/3 @d6c0b47909e047f61903e8e554a44ae569c56eae preserved (accepted only the await-cost comparison measured one operation per fresh process; the in-process series attempt revealed the bridge lifecycle limit incl. 128-record registry exhaustion — not a speed or token-reuse-safety result; 105-AWAIT-COST-1..3 + 105-E3 met on final recheck, #105 whole NOT accepted, campaign not done); outgoing Step 38 writer ses_d46a1dfe8ffeYyEiumVDQtxLoW idle/manual, no live handles. Step 39 opened by fresh sole writer ses_d468acdbdffeJOTrvQ3m9pcJ2C against primary-attested boundary pair sha256 2ef6c5318d8984ce1a49cd7223f85b9f4f874d9a69afe2762b80dfefd031cf9e (cmp exit 0, 1790262/1790262; superseding 0753132c pair). Defect history: none for Step 39 (no CHECK finding yet); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed* (first runner attempt: sequential-host build CS0136 local-scope conflicts + pending fixture lacking FaultPending for generic host branches, and a nocall control wrongly run on the coroutine library — host correctly reported the plain-int caller absent there; fixes via recorded fix_first_attempt39.py: sequential block wrapped in a local function RunSequential() with no renames/log-text changes, SequentialHost pointed at the accepted cancel fixture with host-cancel defines, nocall run removed from runner; bridge unchanged by those fixes. First sequential runs: all 200 cycles and 199 predecessor probes passed but the host pre-cleanup Expect wrongly demanded the token-release bridge delta before cleanup — logs/first-failed-seq/, fixed host-expectation-only via fix_bridge_delta39.py. Verifier first pass crashed on its own ownership-function search window (matched a header-comment mention) — logs/first-failed/verify-step39-firstpass.log, verifier anchor fixed to the definition signature, candidate unchanged); campaign history preserved (accepted Steps 1-38 artifacts unchanged, hash-checked).
- Form/scope: pdca-incremental campaign, Step 39 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One reproducible sequential series of more-than-128 completed pending await operations generated from actual Kolt source in one process, without restarting the bridge between operations; in every cycle a real pending Task causes suspension, after confirmed yield its CLR continuation through the native C ABI trampoline resumes the same generated frame exactly once, caller receives one verified result; each cycle releases its own frames, rooted handle and operation resources after last use before the next cycle, completed-operation work records must not accumulate as active, retained service data/storage bounds stated separately (merely raising the 128-record limit is not the lifecycle fix); a completed operation's former opaque-token identity must be rejected without access to, resume/termination of, or interference with the next live operation, without forcing address coincidence or accessing freed memory, sequential result not presented as concurrent ABA proof. Task-only, completed fast path and direct resume without waiting/polling/libuv wakeup/Kolt scheduler preserved; no concurrent token reuse, GC overlap, repeated completed-path cycles, speed or mixed prototype claimed. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-REPEAT-1 from 105-P1..2/105-E2/105-D1; 105-REPEAT-2 from 105-P3..4/105-E2; 105-REPEAT-3 from 105-P4/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Same generated path: compiler `compiler/kolt_repeat_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d byte-identical to accepted Step 37/38 compiler; source `samples/migrationawait.kolt` sha256 40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4; pre-IR sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b byte-identical to accepted Step 38 pre-IR; lowered IR differs only by ModuleID path line; library `build/librepeat.so` sha256 e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3 built with the NEW bridge `bridge/bridge.c` sha256 12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a via recorded patch_bridge39.py from the accepted Step 38 bridge. Canonical host `host/Program.cs` sha256 00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0 byte-identical; canonical controls on the new library: fastcompleted result 42 claim=0 no registration, after result 42 claim=1 exactly one direct resume, obtain Task-only. (2) Identity/lifecycle protocol chosen by DO: fixed pool of 8 token slots x88 B round-robin (704 B static), no per-operation heap token; per-creation generation in struct field +84 (layout stays 88 B, _Static_assert; generated offsets +0..+80 unchanged); live records removed at release; retired snapshots in a bounded 8-entry FIFO ring; ownership records bounded by the 8 pool slots, reset OPEN with the new generation on slot reuse, ACTIVE (OPEN/HELD) counted separately from retained slot records; token_release decided by live-record lookup by pointer value before any dereference (not_live_no_deref), singleton g_released_token guard removed. Bounds independent of cycle count. (3) Sequential series: run-sequential-200-seed7 (pid 772135) and run-sequential-140-seed1000 (pid 772147), each one process/one bridge load (HOST_LIB_LOADED once)/one loop-owner A; per cycle a fresh real pending Task (taskId==cycle), confirmed yield+ack before gate, loop dispatch while pending, gate 35, exactly one CLR continuation -> native trampoline resume of the same frame (probe_after seq=1 on a pool thread), verified result seed+35 distinct per cycle; bridge deltas 1 per cycle for read/is_completed/register/is_canceled/is_faulted/result/release-callback. (4) Cleanup per cycle before the next: destroy child+parent exactly once, tokenRelease 1/0, rooted handle already released by the generated segment (host second=0), retired resume/ack INT_MIN, bridge liveTokens=0 and ownershipActive=0 and liveRoots=0 at every cycle boundary (340/340 cycles); host Table entry removed, sequential mode does not accumulate continuation Tasks in the host list, fixture pending/lastTask overwritten per cycle. End-of-series retained service records: retiredRing=8, ownershipRetained=8, poolSlots=8, live/active 0. (5) Former-token rejection: 199+139 SEQ_PREV_PROBE presentations of the immediately preceding completed token (pointer value+generation only, never dereferenced in managed code) during the next live operation before its ack: resume/ack = INT_MIN stage 10, release = 0 not_live_no_deref, ownership close = 3 (DONE no-op), retiredClaim=1, observed generation unchanged, current operation untouched (claim/outcome/acked 0, frames not done, WaitingForActivation, live/active=1), then completing normally with its own result. Successive pointers distinct by pool round-robin (8 values, stride 88 B); no forced address coincidence; the same slot reused after 8 creations is a new live token by pointer-value identity — no concurrent ABA claim. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as in accepted steps; no new .NET API beyond the accepted host usage (no separate Context7 required); production C# untouched/not the route, .pdca prototype not in the production index, facts verified by reading/compiler/traces. Steps 24-38 artifacts hash-checked unchanged (runner pins + verifier). (7) Preserved DO dev failures (see counters above); final runner exit 0 failures=[], final verify 133/133 PASS (logs/verify-step39.log), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d468acdbdffeJOTrvQ3m9pcJ2C. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step39.md sha256=0a2ce4643a002dd4af5b815e3e432331cf5f8d16a18b696cde7c810c8d212d37
  - do-report-step39.md sha256=f5d3dbe3ff0c6325465d5ec706bbf4a2f00617bdfd535fca46e8b4cefff78b3c
  - open_status39.py sha256=5b4cfe592888b47a5a187d09f03bc4fd455efa79c51f5d0633c7c2079c4951bd
  - scaffold39.py sha256=1432c6da3c2069be0c0585e170add4ac5df04e58055919968fcfb401d47b2c2d
  - patch_bridge39.py sha256=ba2781ff5f7cdce5db9cbd0573fe4d4206baed2c4663bb6f2078054ea1b31fe1
  - patch_host39.py sha256=ed9d5e51fabd2e66df326d4e7d297a448192b44ce01eb0cf3319e4ceaeddffcc
  - fix_first_attempt39.py sha256=d9c4f68447adc95a1811e9f7707f05e91c6a68e6df131e2c7f20884556b1f745
  - fix_bridge_delta39.py sha256=e2bff254c74f62457812558ce39ada70dec45d26786956beef209b0e36141e5a
  - run_step39.py sha256=3db6d73df9568999652779171156b4cd5a953a140a74479d32854100245466f3
  - verify_step39.py sha256=720e31c6de576988b8fe9f07b7da6afe66d33e8e022313254a035391dc926114
  - collect_compat39.py sha256=69ff0834fa86e96d3f6f7345d224439a070e031653c5b4911b37183c8ce885e9
  - compiler/kolt_repeat_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - bridge/bridge.c sha256=12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a
  - host/Program.cs sha256=00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-sequential/Program.cs sha256=2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23
  - host-sequential/SequentialHost.csproj sha256=430823a4e7b5e85c93f9f35dc3da49346fc9ccaa273df7ff2a58629448575a1c
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step39Inspector.csproj sha256=96e1f7e25e89d89aa6d671c49658eb6b8f6dc6558758637d0f94525f536c465c
  - samples/int-v1.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - samples/int-v2.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - samples/migrationawait.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - samples/u-await-in-return.kolt sha256=80f9b410f1c4aec15a70e071ee98b52247448eefda038c5da0b6e18309aa7944
  - samples/u-await-non-task.kolt sha256=2c2646b36caab9879b719957557bccaf23470a5f19bf783e52bc366b00424141
  - samples/u-other-member.kolt sha256=0a2237857d0c267fa78e0549a1b4ed2805bda37d1fd4e740d835dd41770476b2
  - samples/u-suspend.kolt sha256=ce2c8aa6a559d854d679c2356f15a059d392501bd18b186c9b3bc26854e1956e
  - samples/u-suspending-call.kolt sha256=8c920e85af22e298764a2a0933b21bee91d4a066b4537ad0271850c3b35e5ab0
  - samples/u-task-as-int.kolt sha256=b82c7985c7881d963d2e3cdf55ec59fd390ae1bb688472592786b60ef698af37
  - samples/u-two-awaits.kolt sha256=386b46f5ad8c6d10285ab8911518891709cea5869cfb1a51cec49cc2b43e2fc0
  - samples/u-unknown-call.kolt sha256=d069f67b79e70331d05a535f132436519095ca142d5787a836a7f4ef5cc3330a
  - build/librepeat.so sha256=e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=0ae05f3c3f57c6ccc46fe15b9b7fb181002bfdbbf592de61d687b54968af8733
  - build/migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - build/migrationawait.o sha256=a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9
  - build/repeat-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - logs/artifact-manifest.log sha256=c8ab5ace5b8c21ef1f4abe8b8eee83259c644617d9dce7101b667b223222abb8
  - logs/build-fixture-cancel.log sha256=e43a1fdf492c20cbf96bfb6f818d9063add5bc3ad277b2336b5ca1e43ee866c9
  - logs/build-fixture-completed.log sha256=a9f40e28a31914ca97f403e1cd5d27892bc0f098fe495f83c2a9ff2cc3000246
  - logs/build-fixture-pending.log sha256=5295d660de40a71163a85796201899f1429081e1f532b24f9dbe922385ebd61e
  - logs/build-host-cancel.log sha256=712f5d1e2eb9966edce8b0a7fb707f8f4e5230731fa5c680c8846ec7ea690e71
  - logs/build-host-completed.log sha256=31e0f7233e47473b6f72245d5405173b34daed374154f544dd7e879520744713
  - logs/build-host-sequential.log sha256=0923813e6ec0db8c71803aac30df43d2b350823b4587b153c5ab320713927c16
  - logs/build-inspector.log sha256=8323779558cc2103dccf445be270affa97ed113d4b0e3882ebc234ce764b1ea0
  - logs/compat-step39.log sha256=3aa7324bf066d59cbb4b034e1cf3210659a1a3a194c285ce85be19533778a9e6
  - logs/compile-migrationawait.log sha256=34c9104abab64f6d2711e43e429861982ae1755171ddacc90dc610d2dada0857
  - logs/compile-no-metadata.log sha256=d7569448cffd62fdc6b313be56a72b20eaff684761bdac86ebd07f45a88fc2fd
  - logs/compile-tampered-metadata.log sha256=0c08b840c49afb9e6a1bf44b4ea8332a77fe1452b03836ba30995fc56e32c397
  - logs/env-dotnet-version.log sha256=deebeb70e08b79c4a5fb97c919137c152dc4e6cbd2871507392774437a9ac3b3
  - logs/env-gcc-version.log sha256=ab99692a65ddee15bbe5f637f13d7ede4123e4ba919356243c1e051428e55cbc
  - logs/env-git-branch.log sha256=cbee88b4fe97cef639d4ad6998b305a421f964d36cfeba8dc2f75890c1e10ca7
  - logs/env-git-head.log sha256=7b8e10da272522098a0c27052ce93dd549447e7b557b6fc8506131399ec6c969
  - logs/env-git-status.log sha256=45bf1f591faf5d0ac31d1edff050c2a671c744e2a42a93d78b35f971c19ec2d4
  - logs/env-git-toplevel.log sha256=d0c637c3cf1f99099ca4ecdcb64b64641d912976dff4286a28f86032bd0fc447
  - logs/env-llc-version.log sha256=5ca8d293dc4d1c3f21eee85ea2baed0b81e84c12a83288edd16c8b9342880524
  - logs/env-llvm-config-version.log sha256=92bac7530e960183fe93f2d00b14e858c302ad178a159793662ead9b1f5990a0
  - logs/env-opt-version.log sha256=84147f1ec7c73b6c94c430dc4b01ee0fcb16bc95ed97d3c4376cf3759390c67a
  - logs/env-python-version.log sha256=6990f005fe9d7d8a571e3d2161a6dfb59080be5e26fc8dd23b653711c8c4dfac
  - logs/env-tool-identity.log sha256=239bb513cc49a5c39c485ce2e4c02585da12c467a7fb9f27889726ecbc9262ef
  - logs/link-migrationawait.log sha256=281c0a3d4342a906d888b6a55c772618abb15e4c513cf26a9878d85073781695
  - logs/llc-migrationawait.log sha256=cf350efa07d11a00fca322fe1d450243c07b977d311cfc07b4aced0571ac3c2b
  - logs/metadata-blob-compare.log sha256=35375a7a4220c2424f14d3a379e4495b9e856614644a7bb13d54d46a00b06875
  - logs/metadata-inspector-cancel.log sha256=c46737cd49b56aaa7776fcc4d6b440e56d7d107f9e3e40ad1a162facfdca6d71
  - logs/metadata-inspector-completed.log sha256=e01f8423722c70ffc982159526dfc0854e74f85eab61cc1dd2d96f5d50810041
  - logs/metadata-inspector-pending.log sha256=84f263dee038c6974f87308ce0ef5c55ae0b3df6b138172662db13f242d09dcc
  - logs/metadata-inspector-step24.log sha256=6116ab94f792620656dfeb3c533be2cb648b51c6354e6763c9451ea186a4f3f9
  - logs/nm-lib-migrationawait.log sha256=0d8e770ebad772acc4d398eecf99d0d3c24444e7a1b171f68c0e0de16e17f0e3
  - logs/nm-migrationawait.log sha256=029141d64ebabf8a548082914ebac09b1685170ca80c6cf2ff0fdc062f6507a9
  - logs/objdump-lib-migrationawait.log sha256=bb2fabdc202a182987b73cf023f27e9b12618658c42f64bb16cbc36fdc85ab8e
  - logs/objdump-migrationawait.log sha256=768b278be277bed39cff250e20ab295bce5d3905c71a42a79d43157e2c64301a
  - logs/opt-lower-migrationawait.log sha256=03e4c6d8fe8d92c6fa53963e58a07d91f5f4d6c1ca55d895d5873979401963a6
  - logs/opt-verify-migrationawait-lowered.log sha256=9f203453e08ff10bb7c5b7186d37ee45fe74c5b7a1fd550914dfd780f8629469
  - logs/opt-verify-migrationawait-pre.log sha256=ad7963fc9e2c74c2b19f0aa4e82bc3427f035b3a9439225803b68133294d8935
  - logs/run-after-seed7.log sha256=2c1067c2f20a1260e9312cc3f0fcdcf8f0da96eeb7189cfad688dc11b6700cd3
  - logs/run-fastcompleted-001.log sha256=d20e696a8701a9d1fdc27d9c84d8bcd338ca6676c5d73b7320319d12bb9d783f
  - logs/run-nocall-001.log sha256=f110ba13a7cc367ecc9620fe9b695325b4ba6e67fc3fb93a09a4c2db746faa8d
  - logs/run-obtain-001.log sha256=ecbc365f1db4f7703b3532c7646775ac619a88d9cd575dd921adccb33d6fac5e
  - logs/run-sequential-140-seed1000.log sha256=7d0f8d486b7b57b68d21d8dfcbc084cef0315f85964527ce93607e81aead6ec2
  - logs/run-sequential-200-seed7.log sha256=ac1b29271f9bfb7629761951e0fe1d9211e5d5d56b67b158906aba130960190c
  - logs/seq-summary.log sha256=c4e53100777a7241136a8fad7f204adf66a39146b681837f21536ed88bbec77f
  - logs/step38-pins.log sha256=23585853a1d7ac48b524a89b32e3f61231e02db1606e9a1ea7dcdb809347fa62
  - logs/task-start-compat-step39.log sha256=a11eff47a1763d841189995ba46766f50cdf1c57a94c75a570455a2da1c1218e
  - logs/unsupported-summary.log sha256=e69806ce546648a77564c3736c777077f7365d08b758e0659753545b5cc0003d
  - logs/verify-step39-stdout.log sha256=1ff98a2075c3a861ae382cbdcaf02a49d0645dba6f4f9967b4615a09bd55ef33
  - logs/verify-step39.log sha256=bdd6484485d75ceda92764c44eb9d935dd275051c5017ad8752685f2f50513e6
  - logs/first-failed-seq/run-sequential-140-seed1000.log sha256=1dc28a2c2af040442b95a27213c04bff27d97c2f01d85933de176ba883206062
  - logs/first-failed-seq/run-sequential-200-seed7.log sha256=6615fe47da119a1a97044bde8d92d576bbb578d96b9cd6b128cc1e2d26ac2f62
  - logs/first-failed-seq/seq-summary.log sha256=1de262d32602967f569242ee1c431fa2cee8f17e86665cc0016e8f1728abbd63
  - logs/first-failed/build-host-sequential.log sha256=1023c9779b52691e01af84cf62b732e2a48776762167f5322711006c1e44361f
  - logs/first-failed/run-nocall-001.log sha256=f110ba13a7cc367ecc9620fe9b695325b4ba6e67fc3fb93a09a4c2db746faa8d
  - logs/first-failed/run-sequential-140-seed1000.log sha256=26b762c038fea66b9fc994402089319dd5453268aa4fffdcfd8fe2f7aaf23d63
  - logs/first-failed/run-sequential-200-seed7.log sha256=fdb65dcd72e88bf63194a3f251a6dba416a199c13967d8892e77b62f791a9d04
  - logs/first-failed/seq-summary.log sha256=47f9d623599617be4f960a595039fb3d8ecd33b7d3cdfd1b478d7ebc1e3a82ab
  - logs/first-failed/verify-step39-firstpass.log sha256=ae9c0dd85a5e5ede631d49a59e8bd932ee332f02c6cd678ea68531aa0e42428d
- Evidence pointers (full logs under evidence root):
  - observation-step39.md — identity/lifecycle protocol and retained-storage bounds, identical compiler/IR binding, canonical controls on the new bridge, both sequential series with per-cycle Task->token->frame->result linkage, per-cycle cleanup to zero active records, predecessor-probe protocol and its sequential-only limit, preserved dev failures and explicit non-claims.
  - logs/run-sequential-200-seed7.log, logs/run-sequential-140-seed1000.log — the two one-process series (SEQ_BEGIN/YIELD/PREV_PROBE/RESUMED/CLEANUP/CYCLE_OK/SUMMARY/RESULT per cycle, bridge TOKEN_CREATE/RELEASE and stage traces interleaved).
  - logs/run-fastcompleted-001.log, logs/run-after-seed7.log, logs/run-obtain-001.log — canonical completed/pending/obtain controls on the new bridge/library.
  - logs/seq-summary.log — canonical rows + both sequential RESULT lines + lib/bridge/compiler/host hashes.
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/repeat-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, objdump-lib-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 2 binding probes exit 1 no output.
  - logs/first-failed/ — first runner attempt (sequential build failure, nocall-on-coro-lib failure) + verifier first-pass crash; logs/first-failed-seq/ — first sequential runs (host bridge-delta expectation timing; all cycles passed).
  - logs/verify-step39.log + logs/verify-step39-stdout.log — 133/133 PASS; logs/compat-step39.log, logs/task-start-compat-step39.log — backward-compatible PASS; logs/step38-pins.log — accepted Step 38 artifacts hash-checked.
  - do-report-step39.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Round-1 evidence pins (verified at packaging)

  - check-report-step39-r1.md sha256=bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b
  - scout-step39-repeat-stale-token.md sha256=802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d
  - repeat-stale-token-natural-reuse-round1.md sha256=7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437
  - logs/round1/round1-summary.log sha256=f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac
  - round1-probehost/Program.cs sha256=53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff
  - build/librepeat.so sha256=e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3

## Prior CHECK r1 (verbatim)

## Вердикт: `not accepted` — шаг 39

Проверен замороженный кандидат `N=39 / r=1 / n=1/3`, `HEAD d6c0b47909e047f61903e8e554a44ae569c56eae`, с аттестованным checkpoint SHA-256 `c762f2c3aa3a6db532b642324deddb8683401971ccfc92df5389922bae2f9794`.

Критерии сверены с сохранённым PLAN и исходным #105. Они покрывают последовательный pending-путь, проверяемы и не противоречат задаче. Исключение **конкурентного** ABA из объёма шага не исключает естественную повторную выдачу слота в самой проверяемой последовательности.

| Критерий | Статус | Основание |
|---|---|---|
| `105-REPEAT-1` | `met` | `SequentialHost sequential …/librepeat.so 7 200` и `… 1000 140` — оба exit 0. В каждой серии один PID и одна загрузка моста; завершено **200** и **140** операций соответственно, больше 128. Трассы связывают реальный pending Task, подтверждённый yield до completion, один прямой CLR→native resume той же frame и один проверенный результат `seed+35` на цикл. `logs/run-sequential-*.log`; `logs/verify-step39.log:65–106`. |
| `105-REPEAT-2` | `met` | В **340/340** циклах до начала следующего освобождены обе frame, rooted handle и рабочая запись токена; живые токены, активные ownership-записи и rooted handles возвращаются к нулю. Отдельно учтены 8 слотов (704 Б), 8 retired-снимков и до 8 удержанных ownership-записей. Это освобождение рабочих записей, а не повышение прежнего лимита. `logs/seq-summary.log:7–8`; `observation-step39.md` §4. |
| `105-REPEAT-3` | `unverified` | **338** проб подтверждают отказ для непосредственного предшественника с **другим** значением токена. Но в серии на 200 циклов токен цикла 1 естественно совпал по значению с живым токеном цикла 9. В цикле 9 предъявили токен цикла **8**, а не сохранённый токен цикла **1**. Поколения различаются в трассе, но прогоны не показывают, различает ли их сама opaque-token граница при повторной выдаче. `logs/run-sequential-200-seed7.log:25–26,538–564`; `observation-step39.md` §§1, 5. |

**Подтверждённый пробел доказательства (`105-REPEAT-3`, блокирует приёмку):** имеющиеся прогоны не отличают отклонение старой идентичности после естественной повторной выдачи слота от принятия её как текущей. Фактический ошибочный доступ или resume не наблюдался; дефект реализации пока не подтверждён. Итог `133/133` не закрывает эту ветку.

Одиночные контроли Task-only, completed fast path и прямого pending resume на новом мосту прошли (exit 0). Сравнения с HEAD и стартовым baseline не обнаружили изменений production-кода, штатной сборки или существующих тестов. Вывод не распространяется на конкурентный ABA, forced GC, повторный completed-путь, производительность или смешанный прототип. **#105 остаётся открытым.**

**Маршрут: CHECK → DO, только сбор свидетельства.** Действие `repeat-stale-token-natural-reuse`, раунд 1: на неизменённой библиотеке сохранить идентичность завершённой операции и предъявить её через поддерживаемую opaque-token границу, когда её слот естественно выдан новой pending-операции. Зафиксировать фактические входы ABI, результаты проверок доступа/resume/ack/завершения и состояние новой операции до и после; изменяющие состояние пробы изолировать друг от друга. Не форсировать совпадение адресов и не обращаться к освобождённой памяти. Остальные прогоны не повторять. Кандидат и счётчики не менять; до приёмки не коммитить.

## Scout natural-reuse report (verbatim)

## Answer

- **Token layout and reuse:** The opaque token is a zeroed 88-byte pool slot. Fields include child/parent pointers and operation state at offsets `+0..+80`; the generation is at `+84`. The bridge maintains 8 pool slots, an 8-entry retired ring, live records, and ownership records. Cycle 1 and cycle 9 have the **same token pointer** (`0x72ff9c352480`) because allocation is round-robin over 8 slots, but different generations (1 and 9). Thus traces distinguish them by the bridge’s generation bookkeeping and cycle context; the opaque pointer value itself does not distinguish them. [bridge.c:52-63, 86-110, 149-202](.pdca/issue-104-105/rv1/step39/bridge/bridge.c); [sequential log:26, 38, 539, 551](.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Retained host identity and probe timing:** The host’s `Entry` retains the GCHandle, actual `Task<int>`, task ID, continuation, and token pointer; the token field is pointer-valued, not a saved pointer-plus-generation identity. In the sequential runner, each completed cycle releases its token before the next begins. During cycle 9, the explicit predecessor probe is for cycle 8’s token/generation (slot 7), not cycle 1’s identity. [Program.cs:230-240](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/host/Program.cs); [sequential log:539-560](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Boundary and recorded observations:** The host binds C ABI callbacks for task read, completion query, result extraction, release, continuation registration, fault/cancel queries and codes; token resume and yield-ack entry points accept an `IntPtr`. The runner records pending task status and token/parent/child identity, ack result/state, resume result/claim/result/done state, completion result, and lifecycle counters. On cycle 9, the saved cycle-8 pointer’s resume/ack return `INT_MIN`, release returns 0, while cycle 9 remains pending with claim/outcome/ack all zero before its own ack. [Program.cs:185-219, 230-240](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/host/Program.cs); [sequential log:551-561, 564-602](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Distinguishing stale cycle-1 identity while cycle 9 is live:** The existing sequential mode does **not** do this. Its cycle-9 stale probe uses cycle 8’s distinct slot, so it establishes rejection of the immediately preceding completed token, not rejection of the saved cycle-1 pointer after that pointer has been reused for cycle 9. No cited mode/entrypoint presents cycle 1’s saved pointer during live cycle 9; the log only shows the same pointer value allocated again at generation 9. [bridge.c:103-110](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/bridge/bridge.c); [sequential log:26, 539-560](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

- **Probe isolation:** Sequential cycles are ordered: cycle cleanup releases frames, token, and handle, and verifies zero live roots/tokens/active ownership before advancing. The predecessor probe occurs during the next operation’s pending phase; the log checks that its state is unchanged before that current operation’s ack and completion. This is isolation by sequencing, not independent cloned processes per probe. [sequential log:80-82, 95-106, 107-112](.pdca/issue-104-105/.pdca/issue-104-105/rv1/step39/logs/run-sequential-200-seed7.log)

## Pointers

- `bridge.c:149-202` — token struct, generation field, pool and registry declarations.
- `bridge.c:86-110` — documented lifecycle and pointer-only non-live handling.
- `Program.cs:230-240` — host-retained entry fields.
- `run-sequential-200-seed7.log:26, 539-560` — cycle-1/cycle-9 pointer reuse and cycle-9 predecessor probe.
- `verify-step39.log:65-81` — preserved verifier records 200 cycles, 199 predecessor probes, and successful checks.

## Unconfirmed

- I did not inspect a separate authoritative “checkpoint” file or independently verify its supplied SHA-256. The evidence directory listing did not show a checkpoint file; the preserved `seq-summary.log` records source/build artifact hashes, not that checkpoint hash.
- I did not inspect or hash the compiler source or sequential runner source outside the preserved evidence paths. No fresh runs, builds, or tests were performed.
- The preserved cycle-9 probe does not verify behavior for presenting the stale cycle-1 pointer after slot 0 has been reused.

## Contradictions

- None found in the cited evidence.

## Evidence round 1 report (verbatim)

# Evidence round 1 — `repeat-stale-token-natural-reuse` (шаг 39, #105)

Действие: evidence-only раунд 1 по маршруту CHECK → DO после
`not accepted` при `N=39/r=1/n=1/3`. Кандидат (компилятор, мост,
хосты, библиотека) и счётчики не изменяются; новых кандидатских
прогонов нет, только отдельные targeted-процессы probe-хоста на
неизменённой библиотеке. Вердикт не выносится; вывод ниже —
фактическое свидетельство и точный блокер для recheck CHECK.

Пришпиненные источники (дословно, researcher/check сессии как в
диспетче):

- CHECK `not accepted`: `check-report-step39-r1.md` (sha256
  `bd4b1eae34f8f5fd08ef4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b`);
  `105-REPEAT-1`/`105-REPEAT-2` met, `105-REPEAT-3` unverified —
  пробы подтверждают отказ для непосредственного предшественника
  с другим значением токена, но токен цикла 1 естественно совпал
  по значению с живым токеном цикла 9, а предъявили токен цикла
  8; дефект реализации не подтверждён, пробел доказательства.
- Scout: `scout-step39-repeat-stale-token.md` (sha256
  `802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d`):
  pointer value сам не различает цикл 1 и цикл 9, различает
  generation bookkeeping в трейсе; host identity — только
  pointer-valued IntPtr, не pointer+generation.

Идентичности замороженного кандидата сверены до действий
(runner `logs/round1/identity.log`, все match): компилятор
`72128018…db626c1d`, мост `12ddfa9a…b6950a`, canonical host
`00eb8e60…40072ea0`, sequential host `2fcd6e2b…18e23`, библиотека
`build/librepeat.so` `e6e04e0b…5cd3` (до и после раунда — та же),
pre-IR `541373ca…e31b`, plan `88f7baae…1254`, attested pair
`c762f2c3…9794` (status не трогался до freeze этого раунда).

## Метод (probe-only, отделён от кандидата)

Отдельный probe-хост `round1-probehost/Program.cs` — копия
замороженного sequential-хоста с патчами только probe-копии
(`patch_probehost39.py`, `fix_probe_resume39.py`; после патчей
sha256 `53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff`).
Замороженные bridge/compiler/library/hosts не изменены; библиотека
загружается по неизменному пути и хэшу, хэш сверён runner’ом до и
после (`logs/round1/identity.log`, `round1-summary.log`).

Каждый targeted-процесс исполняет циклы 1..9 обычного
sequential pending-пути на той же библиотеке. На цикле 1 хост
сохраняет логическую идентичность завершённой операции:
pointer value токена и его поколение (generation=1). Естественная
повторная выдача round-robin пула из 8 слотов не форсировалась:
в каждом процессе цикл 9 получил тот же pointer value слота 0
(`samePointerAsSaved=True`, `savedToken==curToken` во всех шести
процессах; в замороженной серии-200 это уже было на логах
строк 26/551). На живом цикле 9, до его ack, сохранённая
идентичность предъявляется ровно через один вид пробы на процесс
(state-changing пробы изолированы в отдельные процессы):

- `stale-query` (seed 7 и seed 1000): только query-записи
  `kolt_clr_token_generation`, `kolt_clr_token_is_retired`,
  `kolt_clr_token_retired_claim`, `kolt_clr_token_ownership_state`;
  затем обычное завершение цикла 9.
- `stale-resume`: `kolt_resume_token(savedPtr)` до ack.
- `stale-ack`: `kolt_token_ack_yield(savedPtr)` до легитимного ack.
- `stale-release`: `kolt_clr_token_release(savedPtr)`.
- `stale-close`: `kolt_clr_token_ownership_close_for_teardown(savedPtr)`.

Managed-хост сам IntPtr не разыменовывает; решения моста по
pointer value до разыменования — как в замороженном кандидате.
Слот токена — удержанная статическая память пула, не освобождённая
heap-аллокация; обращения к освобождённой памяти в раунде нет.

Прогоны: `run_round1_probe39.py` exit 0; шесть процессов exit 0,
`CHECK_FAIL` нет, stderr пуст; сводка фактов —
`logs/round1/round1-summary.log` (sha256
`f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac`).
Первая попытка stale-resume сохранена в `logs/first-failed-round1/`
(дефекты только ожиданий probe-хоста: relaxations без cycle==8 и
неучтённый фактический исход преждевременного resume; исправлены
`fix_probe_resume39.py`, кандидат не тронут).

## Фактические результаты (все процессы: savedGeneration=1, curGeneration=9, samePointerAsSaved=True)

Общее состояние до проб на цикле 9 (`STALE_BEFORE`): задача
`WaitingForActivation`, claim/outcome/acked = 0/0/0, liveTokens=1,
ownershipActive=1; generation-query по сохранённому pointer
возвращает **9** (`genMatchesSaved=False`), `isRetired=0`,
`retiredClaim=-1`, `ownershipState=0` (OPEN) — то есть все query
записи описывают **живой токен цикла 9**, а не retired цикл 1.

| проба | фактический ABI-вход | результат пробы | состояние цикла 9 после | завершение цикла 9 |
|---|---|---|---|---|
| stale-query (seed 7 и 1000) | query-записи выше по savedPtr | observedGeneration=9 ≠ saved 1; isRetired=0; retiredClaim=-1; ownershipState=0 | нетронуто: claim/outcome/acked 0/0/0, WaitingForActivation, live/active=1 | обычное: ack→gate→один resume, результат 50 (seed 15+35), origin=1 (`SEQ_CYCLE_OK cycle=9`) |
| stale-resume | `resume_token(IntPtr_savedToken)` | `-2147483647` (DEFERRED) | **outcome 0→1** mutated до outcome; acked=0, claim=0, задача ещё pending, frames not done | легитимный ack затем claim’нул и возобновил frame **преждевременно, пока Task ещё pending**: resume-сегмент получил `TASK_RESULT_WHILE_PENDING` (INT_MIN), tokenResult=`-2147483633` (=INT_MIN+seed15) вместо 50, origin=2, afterTid=loop TID; cleanup цикла выполнен |
| stale-ack | `ack_yield(IntPtr_savedToken)` | `-2147483647` (DEFERRED) | **acked 0→1** mutated; outcome=0, claim=0, pending, frames not done | обычное: gate→continuation resume ровно один раз, результат 50, origin=1 (`SEQ_CYCLE_OK cycle=9`) |
| stale-release | `token_release(IntPtr_savedToken)` | **1** (released) | liveTokens 1→0, retired-снимок цикла 9 (claim=0, generation=9), ownershipActive=1 (запись OPEN удержанна) | **завершение невозможно**: gate в RanToCompletion, continuation-refusal trampoline INT_MIN (stage 10 retired), parentDone=childDone=0 |
| stale-close | `ownership_close_for_teardown(IntPtr_savedToken)` | **1** (teardown won) | ownership OPEN→TEARDOWN_CLOSED (state=2), ownershipActive→0, liveTokens=1, claim/outcome/acked 0/0/0 | **завершение невозможно**: gate в RanToCompletion, continuation-refusal INT_MIN (stage 12 teardown_closed, трейс в логе), parentDone=childDone=0, liveTokens=1 |

Логи: `logs/round1/run-stale-{query-seed7,query-seed1000,resume-seed7,ack-seed7,release-seed7,close-seed7}.log`
(у каждого `STALE_BEFORE`/`STALE_*_PROBE` с точными входами и
состоянием до/после; resume/ack/query — с последующим
`SEQ_RESUMED`/`SEQ_CYCLE_OK` цикла 9, release/close — с
`STALE_*_TERMINATED` и `RESULT_EVIDENCE … cycle9Completed=False`).

## Точный блокер (вывод только для этой последовательной natural-reuse последовательности)

Поддерживаемая opaque-token граница **не может принять
сохранённую generation-aware идентичность завершённой операции**
на state-changing записях: ни одна из них не принимает поколение.

- Сгенерированные C ABI записи принимают только `i8*` токен:
  `@kolt_resume_token(i8*)`, `@kolt_token_ack_yield(i8*)`
  (компилятор байт-в-байт языка кандидата); мостовые
  `kolt_clr_token_release(void*)` и
  `kolt_clr_token_ownership_close_for_teardown(void*)` — только
  pointer; делегаты хоста `ResumeTokenFn(IntPtr)`.
- Сохранённый pointer цикла 1 на цикле 9 **ABI-идентичен**
  живому pointer цикла 9 (естественное совпадение значения
  round-robin слота, во всех пробах `samePointerAsSaved=True`).
  Предъявление его state-changing записям выше фактически
  предъявило живой токен цикла 9: resume/ack изменили его
  флаги, release/close завершили его операцию.
- Единственное generation-aware различение, доступное на
  границе, — query-уровень: `kolt_clr_token_generation(savedPtr)`
  возвращает поколение **живой** записи (9), не сохранённое (1);
  сравнение возвращённого значения с сохранённым хостом —
  единственный способ отличить логические идентичности, и он
  возможен только **до** любых state-changing предъявлений.
  Замороженный sequential-хост кандидата сохраняет только
  pointer (не поколение цикла 1 для цикла 9) и потому такого
  сравнения для повторно выданного слота не выполняет; его
  predecessor-probe цикла 9 адресовал различный pointer цикла 8.

Это не подмена сохранённой идентичности текущим токеном и не
принудительное совпадение адресов: совпадение возникло из
существующего round-robin пула кандидата, а несовпадение
поколений зафиксировано query-пробами в тех же процессах.
Вывод ограничен последовательной natural-reuse последовательностью
(слот 0: цикл 1 → цикл 9, seed 7; query также seed 1000) и не
является доказательством конкурентной ABA-безопасности или
её отсутствия вне этой последовательности. Кандидат при этом
не менялся; решение о критерии 105-REPEAT-3 — за recheck CHECK.

## Recheck scope and known limits (judge transparently)
- Recheck scope is the sole open point from CHECK r1: `105-REPEAT-3` unverified (105-REPEAT-1/2 met at n=1; criteria/evidence for those are in the frozen packet body above). Evidence round 1 (`repeat-stale-token-natural-reuse-round1.md`, verbatim above) was collected on the unchanged frozen library `build/librepeat.so` sha256 `e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3` by a separate probe harness (`round1-probehost/Program.cs` sha256 `53fb57a460c632f3d7f5bcd6d730ecd1da0f794ed2f0bb27fa8b3e5ba082f3ff`); candidate bridge/compiler/hosts and counters N=39/r=1/n=1/3 are unchanged, and no other candidate runs were repeated. Judge whether the round-1 factual evidence satisfies or bounds the former-identity requirement for the sequential natural-reuse sequence; DO offers no verdict.
- Factual round-1 outcomes to judge (from the verbatim report and logs/round1/): in six isolated processes the saved cycle-1 pointer (generation 1) was naturally the same pool-slot pointer as live cycle 9 (generation 9, samePointerAsSaved=True). Query entries returned current-slot facts (generation 9 != saved 1, isRetired=0, retiredClaim=-1, ownership OPEN) and left cycle 9 untouched to normal completion (result 50). Isolated state-changing presentations of the saved pointer value mutated the live cycle-9 operation: resume set outcome_ready before Task completion and the ensuing ack-claim resumed the frame while pending (TASK_RESULT_WHILE_PENDING, result INT_MIN+seed, origin 2); ack set acked before the gate (then normal completion 50); token_release returned 1 and removed the live cycle-9 record (continuation refused stage 10, frames not done); ownership close returned 1 OPEN->TEARDOWN_CLOSED (continuation refused stage 12, frames not done). The exact blocker recorded by DO: the supported state-changing C ABI entries accept only IntPtr with no generation parameter, so a saved generation-aware completed identity cannot be presented to them; distinction exists only as a host-side comparison of the generation query (9) against the saved generation (1) before any state-changing presentation, which the frozen sequential host does not perform for the reused slot.
- Limits preserved: the round-1 evidence covers only the sequential natural-reuse sequence (slot 0, cycle 1 -> cycle 9; query also at seed 1000, state-changing probes only seed 7, each in its own process) and makes no concurrent-ABA claim in either direction; no forced address coincidence (existing round-robin pool) and no freed-memory access (pool slot is retained static storage; managed code never dereferences the IntPtr itself). First probe-harness attempt preserved in logs/first-failed-round1/ (harness expectations only; candidate unchanged). No repeated completed-path cycles, GC-overlap, speed/time or mixed-prototype claim is introduced.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-round1-step39.log` was written after the pending packet was built, so it is not among the packet pins; its body binds `source_sha256=af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78` with `RESULT=PASS` (verified by this packaging script). Round-1 files (check-report/scout/evidence report/probe harness/logs) are pinned in the verbatim sections above by their stated sha256 values, all verified at packaging.

<!-- end CHECK handoff -->
