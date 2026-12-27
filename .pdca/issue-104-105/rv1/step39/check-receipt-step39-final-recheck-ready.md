# CHECK receipt — Step 39 FINAL recheck READY (corrective n=3/3 freeze pair attested by primary)
READY for independent final recheck CHECK: attested pair below (literal, supplied by driver); packaging verified pair/plan and every pin below against the frozen candidate before assembling this receipt (mismatch would hold packaging). Counters N=39/r=1/n=3/3; earlier attempts/results labelled history only. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-39 final corrective-attempt checkpoint pair (N=39/r=1/n=3/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0a9bf1a2f6c9f91e1cd4d652f2d0a1e1f2dc35f2ae4b49d37a110c8eac202246 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1855595/1855595; mtimes 2026-12-28 03:13:02 +0500 / 03:13:09 +0500.
- Git: ahead 8 (steps 31–38 local commits, not pushed); only status file modified-uncommitted; no step-39 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0a9bf1a2…ac202246, superseding a9bff48b… pair.

Proceed with final recheck of step 39 (attempt n=3/3): second correction — stale queries now refuse WITHOUT disclosing the current generation and without changing state, live operation completes normally; series 200+140 and verifier 173/173 as reported. Keep dispatch wording plain and brief (provider-filter interruption earlier in this checker session). No commit before acceptance; no push/PR without fresh approval.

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

- Packet kind: Step 39 final corrective candidate (attempt n=3/3), READY final recheck receipt (freeze pair attested by primary; dispatch final recheck CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md`. Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD d6c0b47909e047f61903e8e554a44ae569c56eae.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 39): .pdca/issue-104-105/rv1/step39/.
- Counters (from status): N=39, r=1, n=3/3 (current final corrective attempt; n=1/3 and n=2/3 preserved historically in snapshots/packets/receipts and labelled verdicts below); contract rv1. Defect key 105-repeat3-stale-token-alias-on-natural-reuse: confirmed at n=1 (CHECK r1 unverified, recheck r2 unmet — state-changing interference on natural slot reuse cycle1->cycle9); fix 1 at n=2 (generation-aware handle + resolve-before-access) removed state-changing interference; recheck r3 at n=2 confirmed recurrence on the read path (generation query returned current generation 9 for stale handle 0x8) — fix 1 recorded as failed-fix binding, not closed; fix 2 at n=3 (this candidate, bridge-only read/query refusal) is the last permitted attempt. Evidence round 1 spent no attempt.
- Form/scope: pdca-incremental campaign, Step 39 only, overlay pdca-dotnet inheriting pdca-coder (sections above). Criteria source: boundary PLAN inline (105-REPEAT-1 from 105-P1..2/105-E2/105-D1; 105-REPEAT-2 from 105-P3..4/105-E2; 105-REPEAT-3 from 105-P4/105-D2). Full original #105 preserved via scout refs.
- DO claims to judge: (1) Same Kolt source and canonical host as accepted Step 38 (hashes in pins); corrective compiler a1477e10… (generation-aware resume/ack prologues only vs Step 38 IR, verifier confinement); corrective bridge b3cd3118… (fix1 generation-aware handle/resolve + fix2 generation/is_retired query refusal -1 on stale generation, stale traces without record generation); library b2311c2d…. (2) Generation-aware boundary: host handle (generation<<3|slot); generated resume/ack resolve first (stage13 refusal before access on mismatch); every host-presented entry (getters, release, retired queries, ownership close/wait/state, generation) validates presented generation before dereference/state change/disclosure. (3) Comparable regressions: n=1 interference traces (logs/round1/, library e6e04e0b…), n=2 read-disclosure traces (logs/round1-n2/, savedGenObserved=9), n=3 refusal traces (logs/round1-n3/: stale query -1, resume/ack INT_MIN stage13 no mutation, release 0, close -1, live cycle 9 completes normally 50/1043 origin=1 in all six isolated processes). (4) Preserved paths rerun: canonical fastcompleted/after/obtain exit 0; sequential 200+140 one process each >128 cycles with per-cycle cleanup to zero live/active; verifier 173/173 PASS for this candidate (historical n=1 133/133 and n=2 157/157 labelled history in snapshots/logs); compat PASS backward-compatible confined to .pdca/. (5) Pinned LLVM14 absolute tools + LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as accepted steps.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Frozen candidate pins (sha256, computed and verified at packaging):
  - observation-step39.md sha256=e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0
  - do-report-step39.md sha256=54700ea36039a7d9397a8134ff31924365d341c89d7e052ecdb94cb167efee0e
  - check-report-step39-r1.md sha256=bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b
  - check-report-step39-r2.md sha256=c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02
  - check-report-step39-r3.md sha256=6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343
  - scout-step39-repeat-stale-token.md sha256=802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d
  - repeat-stale-token-natural-reuse-round1.md sha256=7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437
  - compiler/kolt_repeat_native.py sha256=a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504
  - bridge/bridge.c sha256=b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383
  - host/Program.cs sha256=00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-sequential/Program.cs sha256=2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23
  - host-sequential/SequentialHost.csproj sha256=430823a4e7b5e85c93f9f35dc3da49346fc9ccaa273df7ff2a58629448575a1c
  - round1-probehost/Program.cs sha256=f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea
  - round1-probehost/ProbeHost.csproj sha256=229b3efd66d4b9b93ab2e3ea90a27effdf3619379777eac3b1d8429fe6a9db58
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step39Inspector.csproj sha256=96e1f7e25e89d89aa6d671c49658eb6b8f6dc6558758637d0f94525f536c465c
  - check-packet-step39-pending-attestation.md sha256=f3c537e092dee98062f10b65d6ff0b064e1f8c29d9206957c0703018be2c522d
  - check-packet-step39-pending-attestation-n2.md sha256=0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d
  - check-receipt-step39-ready.md sha256=35bed14fa9962b91323ffe8e2ced3db7c8356aea1af322119ab9bbdf7cecc176
  - check-receipt-step39-recheck-ready.md sha256=1d578e8657b641006ef7e22af265e7b730e043a982554195fd0b46dcc972683a
  - check-receipt-step39-recheck-n2-ready.md sha256=2a4f26ed09f251d48eaa3d5b3e4d42b8b3e0b85702fafa2e4f7372c75562b5ae
  - build_packet39.py sha256=3024cef9c4478a29a37b1d7d45b9fcb1f1804659eeb2c9c0a9bec6db4c062eef
  - build_packet39_n2.py sha256=f7aca4855c595f403201161c34659be03e799078d71ec3b009a99ebd11e7e3f0
  - collect_compat39.py sha256=69ff0834fa86e96d3f6f7345d224439a070e031653c5b4911b37183c8ce885e9
  - copy_checkpoint_freeze39.py sha256=3fb1280a51af299beed46618435afb9da3262c30a316d6e87eea24c4a242e80d
  - copy_checkpoint_freeze39_n2.py sha256=6e8b16fedc9e76906f4795653458b73cb804a6cce90f84afa80ea52fb4d25f7d
  - copy_checkpoint_freeze39_n3.py sha256=4f483f31b5eec1d846da84fb9a22698b1f96873ac8dc93811293aabaa7318f3f
  - copy_checkpoint_round1_39.py sha256=a22d4631d6b54570ff0caf408ab7eee7c6a1418ab250d756af44c558cfd26ef0
  - corrective_open2_39.py sha256=ac161e4c2a6d190835cf3e3d7660591be5bbc94df5e702877462fc108e7dad82
  - corrective_open39.py sha256=854a7809771238fb997af3ddc656398f471c9a58fbb03032f2f99acd75b75b8c
  - debug_diff39.py sha256=4c4cfe93b6bad83ef1207116c0635ebc809db888189a0260ab376d2eddef7d71
  - fix_bridge_delta39.py sha256=e2bff254c74f62457812558ce39ada70dec45d26786956beef209b0e36141e5a
  - fix_bridge_n2_include39.py sha256=a0940c85df1a148e12793bb3039b340512405ca5371be398b666a798ef27ee32
  - fix_first_attempt39.py sha256=d9c4f68447adc95a1811e9f7707f05e91c6a68e6df131e2c7f20884556b1f745
  - fix_probe_postfix39.py sha256=a77d7b9ffbb0858060b781f3ef8191b9d8ef1d352f903088d8b1f22e760cdbe6
  - fix_probe_resume39.py sha256=1aa9ab25e2325049dbedb8288203a72bffcb50d45ed140589ea29fdc4a59e81e
  - fix_round1n2_runner39.py sha256=f015351223b839747b3ee87e508d6b2b7e7e44574c65caac229572705396a4bd
  - fix_verify39_n2_confined.py sha256=7cb58ab92e589b047eb5a96353c8286d9fb28584b1535811986dc41aade91734
  - fix_verify39_n2_confined2.py sha256=eb9c07cca86939545221953f3b4e70dd8f37afb0327bebc8cacee2be08f93ac3
  - freeze_round1_39.py sha256=0baf8ebf209afbe0de0f1c4745b0f143fd631e4fb62083e7c56352be94e44ce2
  - freeze_status39.py sha256=40403e81bbe30b7fe8f2b53a5ad871dca284ae6331f28a9e417761c742663b08
  - freeze_status39_n2.py sha256=34dfc7ca5fcb726843474ee3d5976df2cde5492dab05bf9fffacb13c497983be
  - freeze_status39_n3.py sha256=41ea3c71a525e3178931c52d3f39110853a7793b0416a22fd169a81e682a2ef7
  - make_ready39.py sha256=c8bd42554005beae596e8a1bb932cdb26864af5f5690e0e56409b5561e3a4e1c
  - make_ready_recheck39.py sha256=be65e049456415ebeef36277f5dbbf853d709ed9dea76f4231ae9cae93d84e85
  - make_ready_recheck39_n2.py sha256=0b511c6dd7dfc56b8b0fa2e5f59be4cd5ddbd352202e919565a04098a05b83f0
  - open_status39.py sha256=5b4cfe592888b47a5a187d09f03bc4fd455efa79c51f5d0633c7c2079c4951bd
  - patch_bridge39.py sha256=ba2781ff5f7cdce5db9cbd0573fe4d4206baed2c4663bb6f2078054ea1b31fe1
  - patch_bridge39_n2.py sha256=bd358dd75e32f0e2826761ce89490a66448ca9f1481f8ece6ed99563bfe599f0
  - patch_bridge39_n3.py sha256=51d44e190ac423cdc0517a01929cf0fb6063e7c6aba3507e805a684fa57729aa
  - patch_compiler39_n2.py sha256=4947f9e7501805f3c94ae1330feca3810d1d109fff8f6bc76b44bb942293ae56
  - patch_host39.py sha256=ed9d5e51fabd2e66df326d4e7d297a448192b44ce01eb0cf3319e4ceaeddffcc
  - patch_probehost39.py sha256=ffa4639f11112d644e843697d5e93ad9e73382817d207957411849b0d5c49024
  - patch_runner39_n2.py sha256=1d33d8f8754aac4a319c72fe6878eb6174b97cd1269f90aaa5466610fd906416
  - patch_verify39_n2.py sha256=eac482330d7f4377b2383d07f35e2f2fef3b2eeb0da0df0e1fcd6ede44c5a688
  - patch_verify39_n3.py sha256=c433a0fdf5af3c1cf94b60c169d4572d71ca9b54ddae38fd65bcd99e4c1b05ca
  - preserve_n1_39.py sha256=44c5754a8886f646237079e4bb4c22432501f9e979d566716968a76d6b2b4c54
  - preserve_n2_39.py sha256=e771d0a39d9c94263105828dd074c044f6d8c8e2ec440068660897e489df13c4
  - run_round1_probe39.py sha256=4fe26882e176e6e587bd8553e10c386f9f839bb704ce592230ef0b200249b8c7
  - run_round1_probe39_n2.py sha256=2f0f3068c42e9639a800da5f73dd2320f92a9959de669f3fe39b2a177d5805de
  - run_round1_probe39_n3.py sha256=103c2dca0ecd545d51c948e376c54a3b4bf2e4d8b1e00965900eb9a51f5bdcdb
  - run_step39.py sha256=0de13bb76a2bb3d0bb3cc8e66f00de08bf6b1468dad130a8e668370f1c482813
  - scaffold39.py sha256=1432c6da3c2069be0c0585e170add4ac5df04e58055919968fcfb401d47b2c2d
  - verify_step39.py sha256=4f2767ad9cfad5e632153d7c46e957c6b27b58694479efcd8d24a38303e59184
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
  - build/librepeat.so sha256=b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=8288f97fc690681ac428b370d2edba57cf81b5b035a8ba06773035f3f8a6fbf5
  - build/migrationawait.ll sha256=09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd
  - build/migrationawait.o sha256=cf0c5b912cb1b397675f5a9ab7958eb107c7b60a364a8ef916aef2f8a6f7af0c
  - build/repeat-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - logs/artifact-manifest.log sha256=7a98cc8213b8c1452653686b7660be998bb359c64f7c3da76b14d6d1b9d72d55
  - logs/build-fixture-cancel.log sha256=353b2a632aa9bc37b9e0e040b6fff3173a43a454897aba7e31f8dc4faa2344e8
  - logs/build-fixture-completed.log sha256=f8903c60ddc2d9ee0054cc37d992b3018c0d706c85b4dc036dbc9996b03accbf
  - logs/build-fixture-pending.log sha256=a37a0dc6785e9a51f71669e4b57e0dc4fa0c930d24e56e1aff9f88decfe7fec0
  - logs/build-host-cancel.log sha256=5da064e6e97239d680ca854d354022d642dc5351513885aafc5719e81e677d8d
  - logs/build-host-completed.log sha256=6389340809d467b0693de72f2b992fa92fb824a1608551dac0ea125ab4c19e9f
  - logs/build-host-sequential.log sha256=de7be9acb3815589651938df60738379a51d3851d124770219ec37b4e619483a
  - logs/build-inspector.log sha256=1999a45799417c989dec291afdd4cd6f7350550bd91635064a2d41df7822ac46
  - logs/compat-step39.log sha256=2b8f79f4b83caa6466ac49d0516c8f038b62e65824220f279a5fb304883615ad
  - logs/compile-migrationawait.log sha256=a268252652f10879cb6725e6ad6bf5ed19ea33caf092ec4385ea17e28095886a
  - logs/compile-no-metadata.log sha256=0252f8e6bd5e98d9b581a00b72d20c5e32ade1a27041d1fc589ce47df1d7b85c
  - logs/compile-tampered-metadata.log sha256=18fd8e502cf09c8e3faa78aeaeb51a3c536bbd40cc1e21824475b15637f5fb62
  - logs/env-dotnet-version.log sha256=939f556eddcd0b4eec4add4bd2d9921b5d35803a7acaadc8a890b49e31cdbc8f
  - logs/env-gcc-version.log sha256=6778c9e9b90bea11c4954046445389e6d2dadd464119a5c523bcbba56078b32d
  - logs/env-git-branch.log sha256=4a4fabb59533a9784f4c6916989eded9b11c1a449a10487b2239e5395c498354
  - logs/env-git-head.log sha256=e8e067a0dbd31a97d2cefaac1b0514bd60ecaabfde992f44759123a5ca055a09
  - logs/env-git-status.log sha256=f5d28f89f3f6b0db8cf11e7ce943ab1485ce7bb40e2c76489c0d00822707385f
  - logs/env-git-toplevel.log sha256=6077e834ca092f4a7a1fa9a7503c8175a1e47108d50aa9970dda5fc86638e83b
  - logs/env-llc-version.log sha256=ba0e94dffe882cf4f6da89e57ce605db47176fbc9e6df2a7d4efe1156bfd367b
  - logs/env-llvm-config-version.log sha256=a4539e95070679d100202fdb15d519b82e2bae8afcf1e7ccb6e175e041d42d71
  - logs/env-opt-version.log sha256=00a554b73fc7592d24c2024dd074fd5c1313740ab4e6cb72a87dda7648177a71
  - logs/env-python-version.log sha256=aace282f83e722df66057a5f5261b25744940ca0aea1718f9d49099c4a72b7b4
  - logs/env-tool-identity.log sha256=926ea3e1c35b3e7e64e01a14baa486eb9d3eff6c36072968c7beb3cbab27d9aa
  - logs/external-checkpoint-copy-freeze-step39-n2.log sha256=904c77630759f23fd88011435fd544bcbfe728c3dfec18f1cab8161de6c21151
  - logs/external-checkpoint-copy-freeze-step39-n3.log sha256=a90ce50b212925b8aeec9a5bcc405feb2a3f0a0a0034d4451b84fe382a710127
  - logs/external-checkpoint-copy-freeze-step39.log sha256=725d3043021ad63cf60319b1580897781ce0ddc672d76c6e1ac9c60b15eacc34
  - logs/external-checkpoint-copy-round1-step39.log sha256=800a1eb827a7f9221dd2f1d3566387fa75bdf0610bd1243b283e7c1a40ffe0b9
  - logs/link-migrationawait.log sha256=982fd8b973df3c25fe9ab97b0d43c067b0a9aa6d2c47fb9290baa636db63fe98
  - logs/llc-migrationawait.log sha256=b2938143aacbbeeda3e6513a86b4de6b0b4b63a0d924f8dc9f866d4d71c7e82e
  - logs/metadata-blob-compare.log sha256=48d2b8626153299b2e1d97eaeb8b7b8cc11c6ace7ef93190be3805fe4b981e01
  - logs/metadata-inspector-cancel.log sha256=328c8551999cec9827a3aa1c24c87257e574321447c4b02af90c0645424da8c2
  - logs/metadata-inspector-completed.log sha256=f4df962e914194c1223e6692261dd764aaae0d51a8066b62d5ed40a24fb799c7
  - logs/metadata-inspector-pending.log sha256=8dafa40fe54ba6b70cfc7337b3f2405f49af2c3e996072c06afbd344c2ee59c6
  - logs/metadata-inspector-step24.log sha256=8cd82261332bdd52ad06df662e0bc5a2b33ae1a3207d37c5fd722ab7363536ad
  - logs/nm-lib-migrationawait.log sha256=5a0dbffd03840225f7128d32e746f9af60d051adfec4b657a9be3004f8f5f54e
  - logs/nm-migrationawait.log sha256=e27ccb28e83501cef124af09e883b56b221982c53e4e367882279b961bb47d14
  - logs/objdump-lib-migrationawait.log sha256=12b16a0a7ad7f6f187a626046e40eb3990702207cc3a368228ea856cebc23b6b
  - logs/objdump-migrationawait.log sha256=ee551e383e83a1bba81029f22c58832a63b192ef2f856c00eb2f7d6dcadb7976
  - logs/opt-lower-migrationawait.log sha256=f4625953087ccef7256ade9887c9200b7932a5e42642e0349fb1026772f5f44e
  - logs/opt-verify-migrationawait-lowered.log sha256=1b57f11342d8133ffedfd687acd47574ab3cf20339437d5add5c9766e2399333
  - logs/opt-verify-migrationawait-pre.log sha256=7506a4ada0ddbbf12efd105c187e87067c1baadab1be12f18472b41df5d2deb2
  - logs/run-after-seed7.log sha256=04865e591b853337d493d052c2ea0157add2f0ff5e859306126602e28dc64114
  - logs/run-fastcompleted-001.log sha256=4776a11d334446eac2044d22e3635cef4f8ef7aba1649d02b57a1d70e46b1293
  - logs/run-nocall-001.log sha256=f110ba13a7cc367ecc9620fe9b695325b4ba6e67fc3fb93a09a4c2db746faa8d
  - logs/run-obtain-001.log sha256=61455cfae26aded2abc6ecbf50ba177d322b1b982d6ed0cc1e1c84250ed13667
  - logs/run-sequential-140-seed1000.log sha256=39c83096d4cbd74b9ce99772e14228e1566d9216a1264f2ccee1a8aa2e92b833
  - logs/run-sequential-200-seed7.log sha256=2408d3e1ce2a373d6231e68d8ea090c8083d42dda294652e9ebb540fef7f1455
  - logs/seq-summary.log sha256=8ee94bcb476cb956d74d1c3f192a14d08e22d0b592aa0b70d29a87789b40f8f2
  - logs/step38-pins.log sha256=4a02d70e0c8301626a03f86ebd31744bc791a3c16f6466f6dec0d6de997ff023
  - logs/task-start-compat-step39.log sha256=7cf5c5dbc6bf0d754582430243c61b1079dfc772864b76c99ef26a7a653d793f
  - logs/unsupported-summary.log sha256=b0bf6bf992f492cb3832bb49407432f5b5fea55dfaaa56404a4ae90f017c0353
  - logs/verify-step39-stdout.log sha256=0ea265eecbb124669df731002585edb35e0dfb5b9e693ac1ea08839bb5935917
  - logs/verify-step39.log sha256=0a7f17799cabbca495e0ad6654f89067816e67f186fafa21649c7e598c27abfc
  - logs/first-failed-round1-n2/round1-n2-summary.log sha256=b8385fdfb53ab2714375b74def7364581db7c8bd4979722059b5342d07c871ee
  - logs/first-failed-round1-n2/run-stale-query-seed7.log sha256=60cc48106adda3a764eb93e195c2440f40347ad1e13b1f0fa110545d932099f9
  - logs/first-failed-round1/round1-summary.log sha256=eae9d099e8220043137c80a76f859af45710b6163a3a1f4bf11571cbf5e76f90
  - logs/first-failed-round1/run-stale-resume-seed7.log sha256=92945825866cfb8a3748dfb264f36f75ec36f713b0156c47ac4016bd840e0656
  - logs/first-failed-seq/run-sequential-140-seed1000.log sha256=1dc28a2c2af040442b95a27213c04bff27d97c2f01d85933de176ba883206062
  - logs/first-failed-seq/run-sequential-200-seed7.log sha256=6615fe47da119a1a97044bde8d92d576bbb578d96b9cd6b128cc1e2d26ac2f62
  - logs/first-failed-seq/seq-summary.log sha256=1de262d32602967f569242ee1c431fa2cee8f17e86665cc0016e8f1728abbd63
  - logs/round1-n3/build-probehost.log sha256=12d2e25bb1eb7a85d1b1f6913a645a5d2d10e50422c0b4683e85ccd2d4944cfc
  - logs/round1-n3/identity.log sha256=6b34479477c0fb8eb78f0768f3951af22b31a94047ca7d31ad5c421116faba19
  - logs/round1-n3/round1-n3-summary.log sha256=3f1799d14c43dc50f6bf1bb01876e425281cca63624cb7f6357c4f4446689fc7
  - logs/round1-n3/run-stale-ack-seed7.log sha256=620298c05aa64756ed182de0d2c77a5ac18dd9a54908f76bfdad895e74504cac
  - logs/round1-n3/run-stale-close-seed7.log sha256=5b6ced970aa5cff7dd144bdc9b423b7fab3b7ed14ca53b7235e57fcabbaaadb8
  - logs/round1-n3/run-stale-query-seed1000.log sha256=54e5cee7bebde31dbc92945d569e12d5dc3008d75c8591679db368425468937e
  - logs/round1-n3/run-stale-query-seed7.log sha256=b434a76da91bfe50466f62801845a3c9b44e970ba0f1af598d67d9ab7e28c4e7
  - logs/round1-n3/run-stale-release-seed7.log sha256=f6c58d9a31e355f5ef111e453af6a19b59352e71c3efd2e41864f5fd8caac874
  - logs/round1-n3/run-stale-resume-seed7.log sha256=02be4e164e255a4fcb25dfee61076091077aa5a2f1a22e9358268194162886fe
  - logs/first-failed/build-host-sequential.log sha256=1023c9779b52691e01af84cf62b732e2a48776762167f5322711006c1e44361f
  - logs/first-failed/run-nocall-001.log sha256=f110ba13a7cc367ecc9620fe9b695325b4ba6e67fc3fb93a09a4c2db746faa8d
  - logs/first-failed/run-sequential-140-seed1000.log sha256=26b762c038fea66b9fc994402089319dd5453268aa4fffdcfd8fe2f7aaf23d63
  - logs/first-failed/run-sequential-200-seed7.log sha256=fdb65dcd72e88bf63194a3f251a6dba416a199c13967d8892e77b62f791a9d04
  - logs/first-failed/seq-summary.log sha256=47f9d623599617be4f960a595039fb3d8ecd33b7d3cdfd1b478d7ebc1e3a82ab
  - logs/first-failed/verify-step39-firstpass.log sha256=ae9c0dd85a5e5ede631d49a59e8bd932ee332f02c6cd678ea68531aa0e42428d
  - logs/first-failed/verify-step39-n2-firstpass.log sha256=1421801e91f109908f78d1662a1aeb83381297d61e6ca6e072a877ab8e62e8d7
  - logs/first-failed/verify-step39-n2-secondpass.log sha256=1421801e91f109908f78d1662a1aeb83381297d61e6ca6e072a877ab8e62e8d7
  - logs/round1-n2/build-probehost.log sha256=1628c68e60ca5f54a8889fef71d2e24ec8f6c700841f536cf75ea90cca324acc
  - logs/round1-n2/identity.log sha256=d1d2ba905d1af1f4fff2061bc34727465d71d6ed5964609c6bd55494e37b825e
  - logs/round1-n2/round1-n2-summary.log sha256=894e12c0b699cb9f105b96244196641ca26b9be39c629dddd4256c50106106b3
  - logs/round1-n2/run-stale-ack-seed7.log sha256=0c5740a26c15db0aeac9ca5397decbff2c9c0f8c72a081eea10de6e67d0c87b7
  - logs/round1-n2/run-stale-close-seed7.log sha256=7e37d035bea8c1c67894d1cc8f809ae76babaf592215dcad53386496043a8499
  - logs/round1-n2/run-stale-query-seed1000.log sha256=1de2c5804a2dc622d53232befca8b194e0e3d83d5d29a29dd1370cd82ec84e33
  - logs/round1-n2/run-stale-query-seed7.log sha256=2e9ca0ea545b63255bb210f194a8b0b67a6cf3ea09c48e1a085a72c9e1d4aa18
  - logs/round1-n2/run-stale-release-seed7.log sha256=f4878471a4de5b8b8ae9d7762250b38c630eac3ed6cb4b88f30280e91ee4c966
  - logs/round1-n2/run-stale-resume-seed7.log sha256=2797a7f00a7f8d152e3efc0beb8e1692edfed7c61649ac379b67c3e07f3594ad
  - logs/round1/build-probehost.log sha256=9791bc5afc11050ced7026ada20e2cc8675f69ba957444dc209c75b616cd7f21
  - logs/round1/identity.log sha256=01abad78ee8932af902cd68c765e7caf99de9723baf997658f2b14c97e72b925
  - logs/round1/round1-summary.log sha256=f48efebd87337c2152fee6aade854376a9eb3adec5768809e221a48d6e801dac
  - logs/round1/run-stale-ack-seed7.log sha256=1caf87002a0834b72e4125ecb179cb58c027a6cd3dd61eb5bebb9b06b14791f5
  - logs/round1/run-stale-close-seed7.log sha256=7587ff597a3b8c788f098103026be3b26b6437ad1827cebb7f7d7f0605208a1f
  - logs/round1/run-stale-query-seed1000.log sha256=92eb16eaa9d98b3f29e0632bf59469562dc8d7663894048efdb40bac1ec767c8
  - logs/round1/run-stale-query-seed7.log sha256=63bd5e75969295941c3f2587ae83bb3a1241a7de7bbadeea0f9b920820a94999
  - logs/round1/run-stale-release-seed7.log sha256=c9c4e6ca58fc337412ef9dd6e4896dfe68da19e7cd05993d79420e0a636b42b5
  - logs/round1/run-stale-resume-seed7.log sha256=629de84baeec453a0d2a9b8691ed7d646127209033ef64d656ea1b2795319051
  - n1-snapshots/bridge__bridge.c sha256=12ddfa9a4eaf5d3ba577aa967007d4a39f44518757be8c3b62b5f0d33db6950a
  - n1-snapshots/build__librepeat.so sha256=e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3
  - n1-snapshots/build__migrationawait-lowered.ll sha256=0ae05f3c3f57c6ccc46fe15b9b7fb181002bfdbbf592de61d687b54968af8733
  - n1-snapshots/build__migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - n1-snapshots/check-packet-step39-pending-attestation.md sha256=f3c537e092dee98062f10b65d6ff0b064e1f8c29d9206957c0703018be2c522d
  - n1-snapshots/check-receipt-step39-ready.md sha256=35bed14fa9962b91323ffe8e2ced3db7c8356aea1af322119ab9bbdf7cecc176
  - n1-snapshots/check-receipt-step39-recheck-ready.md sha256=1d578e8657b641006ef7e22af265e7b730e043a982554195fd0b46dcc972683a
  - n1-snapshots/check-report-step39-r1.md sha256=bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b
  - n1-snapshots/check-report-step39-r2.md sha256=c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02
  - n1-snapshots/compiler__kolt_repeat_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - n1-snapshots/do-report-step39.md sha256=f5d3dbe3ff0c6325465d5ec706bbf4a2f00617bdfd535fca46e8b4cefff78b3c
  - n1-snapshots/host-sequential__Program.cs sha256=2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23
  - n1-snapshots/host__Program.cs sha256=00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0
  - n1-snapshots/manifest.log sha256=c51a5644f5a6842682315bc469532efd00bb9cd0d70f1d29b15e3cf11d7a710f
  - n1-snapshots/observation-step39.md sha256=0a2ce4643a002dd4af5b815e3e432331cf5f8d16a18b696cde7c810c8d212d37
  - n1-snapshots/repeat-stale-token-natural-reuse-round1.md sha256=7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437
  - n1-snapshots/scout-step39-repeat-stale-token.md sha256=802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d
  - n1-snapshots/status-n1-frozen.md sha256=af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78
  - n2-snapshots/bridge__bridge.c sha256=f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510
  - n2-snapshots/build__librepeat.so sha256=7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666
  - n2-snapshots/build__migrationawait-lowered.ll sha256=8288f97fc690681ac428b370d2edba57cf81b5b035a8ba06773035f3f8a6fbf5
  - n2-snapshots/build__migrationawait.ll sha256=09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd
  - n2-snapshots/check-packet-step39-pending-attestation-n2.md sha256=0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d
  - n2-snapshots/check-receipt-step39-recheck-n2-ready.md sha256=2a4f26ed09f251d48eaa3d5b3e4d42b8b3e0b85702fafa2e4f7372c75562b5ae
  - n2-snapshots/check-report-step39-r1.md sha256=bd4b1eae34f8f5fd08ff4b58b4468acded8877c2258b34a4c4ffa1db5a1e516b
  - n2-snapshots/check-report-step39-r2.md sha256=c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02
  - n2-snapshots/check-report-step39-r3.md sha256=6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343
  - n2-snapshots/compiler__kolt_repeat_native.py sha256=a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504
  - n2-snapshots/do-report-step39.md sha256=e4f5554d724591268b873a9c45af89fb6b92deb3f7ec35e86910d9b6b17ede16
  - n2-snapshots/host-sequential__Program.cs sha256=2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23
  - n2-snapshots/host__Program.cs sha256=00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0
  - n2-snapshots/logs__round1-n2__round1-n2-summary.log sha256=894e12c0b699cb9f105b96244196641ca26b9be39c629dddd4256c50106106b3
  - n2-snapshots/logs__round1-n2__run-stale-query-seed7.log sha256=2e9ca0ea545b63255bb210f194a8b0b67a6cf3ea09c48e1a085a72c9e1d4aa18
  - n2-snapshots/manifest.log sha256=b4077a40113b39eb9ac07b97e25a492effc6292b1632ea60c1edbdae80d04d63
  - n2-snapshots/observation-step39.md sha256=04f10dff75a3ed839bbd71de8c5a168bcda15fc32f93a17079a1808a7816522e
  - n2-snapshots/repeat-stale-token-natural-reuse-round1.md sha256=7dccab7417aa3e7c27b85182516811749944156f52d7ea1b39385afdaa339437
  - n2-snapshots/round1-probehost__Program.cs sha256=f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea
  - n2-snapshots/scout-step39-repeat-stale-token.md sha256=802f291f43e738d858e7e7c4c7cc1763585411adbed69b480c12ed5f8146ca5d
  - n2-snapshots/status-n2-frozen.md sha256=a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7
- Evidence pointers:
  - observation-step39.md (§§9-10) — corrective history, protocol, probe outcomes, limits.
  - logs/round1-n3/round1-n3-summary.log + run-stale-*.log — post-fix2 refusal/no-disclosure probes with normal completion.
  - logs/round1-n2/round1-n2-summary.log + run-stale-query-*.log — n=2 read-disclosure regression baseline (savedGenObserved=9).
  - logs/round1/round1-summary.log + run-stale-*.log — n=1 interference regression baseline.
  - logs/run-sequential-200-seed7.log, logs/run-sequential-140-seed1000.log, logs/seq-summary.log — preserved-path series on corrected candidate.
  - logs/run-fastcompleted-001.log, logs/run-after-seed7.log, logs/run-obtain-001.log — canonical controls.
  - logs/verify-step39.log (173/173 current; historical n1/n2 logs in snapshots/first-failed), logs/compat-step39.log, logs/task-start-compat-step39.log, logs/step38-pins.log — verifier (current + labelled history), compat, accepted-artifact pins.
  - n1-snapshots/, n2-snapshots/ — preserved pre-fix candidates/evidence (manifests pinned above).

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

## Prior CHECK r2 recheck (verbatim)

## Вердикт: `not accepted` — шаг 39, повторный CHECK

Проверен неизменённый кандидат `N=39 / r=1 / n=1/3`, `librepeat.so` SHA-256 `e6e04e0b76bbfd8834c4e5b5fc0a594fdfee0c381b763d080cc56110a21e5cd3`. Аттестованный checkpoint: `af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78`. Раунд сбора свидетельств не израсходовал попытку.

| Критерий | Статус | Основание |
|---|---|---|
| `105-REPEAT-1` | `met` | `SequentialHost sequential …/librepeat.so 7 200` и `… 1000 140` — оба exit 0. В каждом процессе одна загрузка моста, больше 128 завершённых pending-циклов, один resume той же frame после подтверждённого yield и один проверенный результат на цикл. `logs/verify-step39.log:65–106`. |
| `105-REPEAT-2` | `met` | В **340/340** штатных циклов обе frame, rooted handle и активная запись операции освобождены до следующего цикла. Удержанные служебные записи ограничены восемью слотами и учтены отдельно. `logs/seq-summary.log:7–8`; `observation-step39.md` §4. |
| `105-REPEAT-3` | `unmet` | При естественной повторной выдаче слота сохранённый токен цикла 1 воздействовал на живой цикл 9. `resume` выставил `outcome` до завершения Task; последующий штатный ack преждевременно возобновил frame и дал `−2147483633` вместо `50`. Отдельная проба `ack` выставила `acked`, а `release` и `close` сорвали завершение корутины. `logs/round1/run-stale-resume-seed7.log:506–542`, `run-stale-release-seed7.log:506–517`, `run-stale-close-seed7.log:506–517`; `round1-summary.log:13–29`. |

**Подтверждённый блокирующий дефект** `105-repeat3-stale-token-alias-on-natural-reuse`, `N=39/r=1/n=1/3`; ранее исправлений по этому ключу не было. Запрос поколения показывает `9` вместо сохранённого `1`, но изменяющие состояние вызовы принимают только значение указателя и не отклоняют прежний токен. Шесть запусков `ProbeHost stalereuse` завершились с exit 0: это подтверждает сбор наблюдений, а не выполнение критерия.

Критерии покрывают заявленный объём и проверяемы. Контрпример получен **последовательно**, без принудительного совпадения адресов и без обращения к освобождённой памяти. Он не зависит от конкурентного ABA. Свидетельства штатного пути и совместимости остаются применимыми; выводов о конкурентном переиспользовании, forced GC и смешанном прототипе нет. #105 остаётся открытым.

**Маршрут: CHECK → DO, корректирующая работа.** Устранить возможность воздействия завершённой операции на новую через поддерживаемую opaque-token границу. Сохранить сопоставимую исполняемую регрессию: на текущем кандидате она фиксирует вмешательство при естественной повторной выдаче, на исправленном — отказ без изменения состояния и штатное завершение новой операции. Перепроверить затронутые критерии; до независимой приёмки не коммитить.

## Prior CHECK r3 recheck at n=2 (verbatim)

## Вердикт: `not accepted` — шаг 39, `N=39 / r=1 / n=2/3`

Проверен кандидат `librepeat.so` SHA-256 `7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666`, checkpoint `a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7`. Критерии PLAN покрывают последовательный сценарий и проверяемы.

| Критерий | Статус | Свидетельство |
|---|---|---|
| `105-REPEAT-1` | `met` | `SequentialHost sequential …/librepeat.so 7 200` и `… 1000 140` — оба exit 0. По **200** и **140** завершённых pending-операций в одном процессе на серию, с одним прямым resume той же frame и проверенным результатом на цикл. `logs/verify-step39.log:70–113`. |
| `105-REPEAT-2` | `met` | В **340/340** штатных циклов обе frame и rooted handle освобождены, живые токены и активные записи обнулены до следующего цикла. Удержанные служебные записи ограничены восемью слотами. `logs/seq-summary.log:7–8`; `logs/verify-step39.log:78–85,100–107`. |
| `105-REPEAT-3` | `unmet` | `ProbeHost stalereuse` — шесть процессов, все exit 0. По сравнению с `n=1` старый токен больше не меняет состояние через `resume`, `ack`, `release` и `close`; новая операция завершается нормально. Но в обеих query-пробах запрос по старому токену `0x8` возвращает поколение **9** новой живой операции вместо отказа. Это значение её текущей идентичности, а не просто сигнал несовпадения. `logs/round1-n2/round1-n2-summary.log:5–31`; `logs/round1-n2/run-stale-query-seed7.log:494–499`. |

**Подтверждено: `105-repeat3-stale-token-alias-on-natural-reuse` устранён не полностью.** Исправление №1 устранило наблюдавшееся вмешательство, но не закрыло доступ на чтение при естественной повторной выдаче слота. Итог `157/157` не опровергает конкретный результат query-пробы. Контроли Task-only, completed и прямого pending resume прошли; baseline-сравнения не выявили изменений production, штатной сборки или существующих тестов. Конкурентный ABA и forced GC не оценивались. #105 остаётся открытым.

**CHECK → DO, корректирующая работа.** Старый токен не должен возвращать состояние новой операции при повторной выдаче слота. Нужна сопоставимая исполняемая регрессия на чтение: зафиксировать текущий отказ критерия и затем подтвердить, что старый токен не раскрывает текущее поколение, а новая операция штатно завершается. До приёмки не коммитить.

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

## Evidence round 1 report — n=1 interference (verbatim)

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

## Round1-n2 summary log — n=2 read disclosure (verbatim)

# round1-n2 targeted evidence summary recorded_utc=2026-12-27T22:06:55Z
librepeat_sha256=7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666 unchanged_during_runs=True after=7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666
probehost_sha256=f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea
bridge_sha256=f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510
compiler_sha256=a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504

[stale-query seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-query savedToken=0x8 savedGeneration=1 savedGenObserved=9 genMatchesSaved=False savedIsRetired=0 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=808160
PROBE STALE_QUERY_PROBE cycle=9 savedToken=0x8 savedGeneration=1 observedGeneration=9 generationMatchesSaved=False isRetired=0 retiredClaim=-1 ownershipState=-1 curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 note=query_only_no_state_changing_entry_presented
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x76bcc8001050 parent=0x59aea8559e40 claim=1 resume_count=1 origin=1 continuationOsTid=808161 loopOsTid=808160 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-query seed=1000] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-query savedToken=0x8 savedGeneration=1 savedGenObserved=9 genMatchesSaved=False savedIsRetired=0 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=808172
PROBE STALE_QUERY_PROBE cycle=9 savedToken=0x8 savedGeneration=1 observedGeneration=9 generationMatchesSaved=False isRetired=0 retiredClaim=-1 ownershipState=-1 curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 note=query_only_no_state_changing_entry_presented
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=1008 expected=1043 result=1043 handle=9 taskId=9 token=0x48 generation=9 child=0x728084001050 parent=0x60119832a9b0 claim=1 resume_count=1 origin=1 continuationOsTid=808173 loopOsTid=808172 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-resume seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-resume savedToken=0x8 savedGeneration=1 savedGenObserved=9 genMatchesSaved=False savedIsRetired=0 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=808184
PROBE STALE_RESUME_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=resume_token(IntPtr_savedToken) result=-2147483648 afterClaim=0 afterOutcome=0 afterAcked=0 afterTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 parentDone=0 childDone=0 note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x7fa4e0001050 parent=0x5f910f51c460 claim=1 resume_count=1 origin=1 continuationOsTid=808185 loopOsTid=808184 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-ack seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-ack savedToken=0x8 savedGeneration=1 savedGenObserved=9 genMatchesSaved=False savedIsRetired=0 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=808196
PROBE STALE_ACK_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=ack_yield(IntPtr_savedToken) result=-2147483648 afterClaim=0 afterOutcome=0 afterAcked=0 afterTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 parentDone=0 childDone=0 note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x768950001050 parent=0x638ac5f57460 claim=1 resume_count=1 origin=1 continuationOsTid=808197 loopOsTid=808196 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-release seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-release savedToken=0x8 savedGeneration=1 savedGenObserved=9 genMatchesSaved=False savedIsRetired=0 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=808208
PROBE STALE_RELEASE_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=token_release(IntPtr_savedToken) result=0 afterLiveTokens=1 afterOwnershipActive=1 retiredClaimNow=-1 generationObservedNow=9 claimFieldNow=0 curTaskStatus=WaitingForActivation note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x7807b8003510 parent=0x5725a97b1360 claim=1 resume_count=1 origin=1 continuationOsTid=808209 loopOsTid=808208 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-close seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-close savedToken=0x8 savedGeneration=1 savedGenObserved=9 genMatchesSaved=False savedIsRetired=0 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=808220
PROBE STALE_CLOSE_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=ownership_close_for_teardown(IntPtr_savedToken) result=-1 afterOwnershipState=0 afterClaim=0 afterOutcome=0 afterAcked=0 afterTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x63dccef468c0 parent=0x63dccdfb39b0 claim=1 resume_count=1 origin=1 continuationOsTid=808221 loopOsTid=808220 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

RESULT=PASS failures=[]
note: n=1 regression baseline preserved in logs/round1/ (interference); this runner records post-fix refusal facts; verdict belongs to CHECK.

## Round1-n3 summary log — post-fix2 refusal (verbatim)

# round1-n3 targeted evidence summary recorded_utc=2026-12-27T22:12:05Z
librepeat_sha256=b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987 unchanged_during_runs=True after=b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987
probehost_sha256=f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea
bridge_sha256=b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383
compiler_sha256=a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504

[stale-query seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-query savedToken=0x8 savedGeneration=1 savedGenObserved=-1 genMatchesSaved=False savedIsRetired=-1 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=818999
PROBE STALE_QUERY_PROBE cycle=9 savedToken=0x8 savedGeneration=1 observedGeneration=-1 generationMatchesSaved=False isRetired=-1 retiredClaim=-1 ownershipState=-1 curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 note=query_only_no_state_changing_entry_presented
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x7ca660001050 parent=0x5e560c6bbe40 claim=1 resume_count=1 origin=1 continuationOsTid=819000 loopOsTid=818999 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-query seed=1000] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-query savedToken=0x8 savedGeneration=1 savedGenObserved=-1 genMatchesSaved=False savedIsRetired=-1 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=819025
PROBE STALE_QUERY_PROBE cycle=9 savedToken=0x8 savedGeneration=1 observedGeneration=-1 generationMatchesSaved=False isRetired=-1 retiredClaim=-1 ownershipState=-1 curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 note=query_only_no_state_changing_entry_presented
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=1008 expected=1043 result=1043 handle=9 taskId=9 token=0x48 generation=9 child=0x7391e4001050 parent=0x5af85e0f7e40 claim=1 resume_count=1 origin=1 continuationOsTid=819026 loopOsTid=819025 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-resume seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-resume savedToken=0x8 savedGeneration=1 savedGenObserved=-1 genMatchesSaved=False savedIsRetired=-1 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=819037
PROBE STALE_RESUME_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=resume_token(IntPtr_savedToken) result=-2147483648 afterClaim=0 afterOutcome=0 afterAcked=0 afterTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 parentDone=0 childDone=0 note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x714498001050 parent=0x5987d4607e40 claim=1 resume_count=1 origin=1 continuationOsTid=819038 loopOsTid=819037 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-ack seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-ack savedToken=0x8 savedGeneration=1 savedGenObserved=-1 genMatchesSaved=False savedIsRetired=-1 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=819061
PROBE STALE_ACK_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=ack_yield(IntPtr_savedToken) result=-2147483648 afterClaim=0 afterOutcome=0 afterAcked=0 afterTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 parentDone=0 childDone=0 note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x714864001050 parent=0x5814d9d7de40 claim=1 resume_count=1 origin=1 continuationOsTid=819062 loopOsTid=819061 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-release seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-release savedToken=0x8 savedGeneration=1 savedGenObserved=-1 genMatchesSaved=False savedIsRetired=-1 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=819073
PROBE STALE_RELEASE_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=token_release(IntPtr_savedToken) result=0 afterLiveTokens=1 afterOwnershipActive=1 retiredClaimNow=-1 generationObservedNow=-1 claimFieldNow=0 curTaskStatus=WaitingForActivation note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x7738dc001050 parent=0x642f463e7e10 claim=1 resume_count=1 origin=1 continuationOsTid=819074 loopOsTid=819073 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

[stale-close seed=7] exit=0 seq_cycle_ok=9 problems=[]
STALE_BEFORE STALE_BEFORE cycle=9 probe=stale-close savedToken=0x8 savedGeneration=1 savedGenObserved=-1 genMatchesSaved=False savedIsRetired=-1 savedRetiredClaim=-1 savedOwnershipState=-1 curToken=0x48 curGeneration=9 samePointerAsSaved=False curClaim=0 curOutcome=0 curAcked=0 curTaskStatus=WaitingForActivation liveTokens=1 ownershipActive=1 thread=4 osTid=819085
PROBE STALE_CLOSE_PROBE cycle=9 savedToken=0x8 savedGeneration=1 abiInput=ownership_close_for_teardown(IntPtr_savedToken) result=-1 afterOwnershipState=0 afterClaim=0 afterOutcome=0 afterAcked=0 afterTaskStatus=WaitingForActivation liveTokensAfter=1 ownershipActiveAfter=1 note=saved_pointer_value_ABI_identical_to_live_cycle9_token_pointer
CYCLE9 SEQ_CYCLE_OK cycle=9 completed=9 seed=15 expected=50 result=50 handle=9 taskId=9 token=0x48 generation=9 child=0x714e44001050 parent=0x5e1514967e40 claim=1 resume_count=1 origin=1 continuationOsTid=819086 loopOsTid=819085 liveAfter=0 ownershipActiveAfter=0 retiredAfter=8 ownershipRetainedAfter=8 allocRoots=9 releaseCount=9 bridgeTokenCreate=9 bridgeTokenRelease=9 invocations=9

RESULT=PASS failures=[]
note: n=2 read-disclosure regression preserved in logs/round1-n2/ (savedGenObserved=9); n=1 interference in logs/round1/; this runner records post-fix2 refusal facts; verdict belongs to CHECK.

## Final recheck scope, history and known limits (judge transparently)
- Final recheck scope is the confirmed defect `105-repeat3-stale-token-alias-on-natural-reuse` at attempt n=3/3 (last permitted attempt). History, labelled separately: n=1 candidate (library e6e04e0b…) CHECK r1 `not accepted` (105-REPEAT-3 unverified) and recheck r2 `not accepted` (unmet, confirmed interference on natural reuse); evidence round 1 (no attempt spent) recorded the interference; fix 1 at n=2 (generation-aware handle + resolve-before-access) passed state-changing probes but CHECK r3 at n=2 found recurrence on the read path (generation query returned current generation 9 for stale handle 0x8); fix 2 at n=3 (bridge-only: generation/is_retired handle-form refusal -1 on generation mismatch, stale traces without record generation) is the candidate under this final recheck. Earlier results (n=1 verifier 133/133, n=2 verifier 157/157) are history only; current verifier result for this candidate is 173/173 (logs/verify-step39.log sha256 0a7f17799cabbca495e0ad6654f89067816e67f186fafa21649c7e598c27abfc).
- Judge on the preserved comparable traces: n=1 interference (logs/round1/, verbatim round-1 report above), n=2 read disclosure (logs/round1-n2/, summary verbatim above: savedGenObserved=9 for stale 0x8), n=3 refusal (logs/round1-n3/, summary verbatim above: savedGenObserved=-1, isRetired=-1, resume/ack INT_MIN stage13 with no mutation, release 0, close -1, live cycle 9 completes normally in every process). Preserved paths on the current candidate: canonical fastcompleted/after/obtain exit 0, sequential 200+140 in one process each with per-cycle cleanup to zero live/active.
- Limits preserved: sequential natural-reuse sequence only (slot 0 cycle1->cycle9; query also seed1000); no concurrent-ABA claim in either direction; no forced address coincidence (existing round-robin pool; handles differ by generation by design); no freed-memory access (pool slot is retained static storage). Generated-internal pointer-form calls after a successful resolve are internal protocol, not an external presentation boundary. No repeated completed-path cycles, GC-overlap, speed/time or mixed-prototype claim.
- Freeze-log pin disclosure (verified at packaging): `logs/external-checkpoint-copy-freeze-step39-n3.log` was written after the status freeze in the same dispatch and binds `source_sha256=0a9bf1a2f6c9f91e1cd4d652f2d0a1e1f2dc35f2ae4b49d37a110c8eac202246` with `RESULT=PASS` (verified by this script; it is included in the computed pins below). Earlier packets/receipts (n1 packet/receipt, n2 packet/recheck receipt in pins) are historical attestation vehicles for their attempts, labelled as such.

<!-- end CHECK handoff -->
