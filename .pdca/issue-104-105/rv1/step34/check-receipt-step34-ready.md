# CHECK receipt — Step 34 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=34/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-34 freeze checkpoint pair (N=34/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: d57706caeda7692a22e34e9c0f6b9e9f3ce60e1beba1b90ed28b30af78f0e15f (identical on both copies, primary-computed)
- cmp exit 0; sizes 1504267/1504267; mtimes 2026-12-28 01:17:57 +0500 / 01:17:57 +0500.
- Git: ahead 3 (steps 31–33 local commits, not pushed); only status file modified-uncommitted; no step-34 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to d57706ca…af78f0e15f, superseding 39782d51… pair.

Proceed with independent CHECK of the frozen step-34 candidate (actual late callback: after teardown the same CLR Task completed and invoked the previously registered continuation; it was rejected at the retired stage before dereferencing freed state, with no resume and no repeated destroy; executor checks 202/202 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 34 boundary (complete, verbatim)

# PLAN — открыть шаг 34: безопасно обработать CLR callback после teardown

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 33 закрыт (`N=33/r=1/n=1/3`), чистый HEAD `3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b`. Принято перекрытие попыток success и cancellation после yield, не одновременное исполнение внутренних CAS. Cleanup шёл после возврата trampoline; поздний callback после teardown не проверялся. Одиночный claim и последовательные retired-token probes не доказывают конкурентную безопасность.

## Результат и приёмка шага 34

**Один контролируемый сценарий позднего callback:** после teardown уже приостановленной операции настоящий CLR Task завершает работу, и ранее зарегистрированное продолжение получает уведомление. Позднее уведомление не возобновляет закрытую корутину и не обращается к освобождённому состоянию.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-LATE-CALLBACK-1` — из `105-P1..2`, `105-P4` | Корутина, сгенерированная из фактического Kolt-исходника, регистрирует continuation на pending Task и подтверждённо уступает управление. Операция проходит teardown, её frame уничтожается. **После этого** тот же CLR Task завершается и фактически вызывает ранее зарегистрированное continuation. | События запуска связывают исходник и generated IR с регистрацией, yield, teardown, состоянием Task и доставкой callback по одной идентичности операции. Ручная проба trampoline или отсутствие callback не засчитываются. |
| `105-LATE-CALLBACK-2` — из `105-P4`, `105-D2`, `105-E2` | Позднее уведомление безопасно отклоняется до обращения к освобождённому состоянию. Оно не получает право на resume, не выдаёт второй терминальный исход и не запускает повторный destroy. Для ещё живых операций сохраняется принятый прямой CLR → native путь. | Событие доставки и наблюдаемый отказ вместе с границей проверки жизненного цикла в артефакте отличают безопасное отклонение от обращения к retired operation или простого отсутствия записи о resume. |
| `105-LATE-CALLBACK-3` — из `105-P3..4`, `105-E2` | В проверенном сценарии у операции один терминальный исход. Приобретённые frame и handles освобождаются однократно после последнего использования. Если для безопасного отклонения ещё нужны данные callback, их срок жизни отделён от срока жизни уничтоженной frame. | События закрытия, последнего использования и освобождения связаны с той же операцией и наблюдаются до завершения callback. Команды, версии, target и exit codes позволяют воспроизвести этот порядок. |

DO выбирает реализацию жизненного цикла, CHECK — доказательство. Не предписывать формат token или механизм синхронизации. **Этот шаг проверяет callback после teardown, а не их конкурентное исполнение.** Гонки с release/destroy, безопасность при переиспользовании идентичности (ABA), forced GC, concurrent completions, метрики и смешанный синхронный прототип не засчитываются. Все исходные требования #105 остаются в силе.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=33 → N=34` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 34 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 34 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 34): .pdca/issue-104-105/rv1/step34/.
- Counters (from status): N=34, r=1, n=1/3; contract rv1. Step 33 closed N=33/r=1/n=1/3 @3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b preserved (accepted only overlapping success/cancellation attempt intervals after proven yield with exactly one winner per run, simultaneous internal TCS CAS explicitly NOT claimed, exactly one claim/resume/terminal outcome per run, DT_TEXTREL confirmed non-blocking; cleanup ran after trampoline return and a late callback after teardown was NOT verified; single claim and sequential retired-token probes do not prove concurrent safety; #105 whole NOT accepted, campaign not done); outgoing Step 33 writer ses_d46ee7ff7ffe4r0hJJZfKEW3m2 idle/manual, no live handles. Step 34 opened by fresh sole writer ses_d46dfd095ffe26J4B2Nvd75Jl5 against primary-attested boundary pair sha256 39782d5101d9bd6806e82a073754e7cfaef93a38b3ba63e129da3d532817dd3e (cmp exit 0, 1475109/1475109). Defect history for Step 34: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/dev-failed-runner1/ + logs/dev-failed-runner2/ (host compile typo; regression instrumentation stdout/status races) with candidate compiler/bridge/IR unchanged by their fixes; campaign history preserved (accepted race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 34 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One controlled ordered late-callback sequence (105-LATE-CALLBACK-1..3): a generated Kolt coroutine registers a continuation on a real pending CLR Task and control is confirmed yielded; teardown destroys the frame and releases operation state while the Task is still pending (callback-needed data lifetime separated as documented); only then does the same CLR Task terminally complete and actually invoke the earlier registered continuation; the late notification is safely refused before any access to destroyed frame/state with no resume claim, no second terminal outcome and no repeat destroy, bound by identity-identifying direct observation of the actual continuation delivery (not a manual trampoline probe, not mere absence of callback); still-live operations keep the accepted direct CLR-to-native path; one terminal outcome in the tested scenario with acquired frame/handles freed exactly once after last use. This step verifies a callback after teardown, not their concurrent execution: races with release/destroy, ABA, forced GC, concurrent completions, timings and mixed synchronous prototype are not claimed or credited. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-LATE-CALLBACK-1 from 105-P1..2/105-P4; 105-LATE-CALLBACK-2 from 105-P4/105-D2/105-E2; 105-LATE-CALLBACK-3 from 105-P3..4/105-E2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_late_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 is byte-identical to the accepted Step 32/33 compiler (hash-checked unchanged); bridge sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 unchanged; generated @kolt_resume_token checks the bridge retired registry by pointer value BEFORE any getelementptr/load of the token and its retired branch only traces stage 10 and returns INT_MIN (verifier IR checks). Step 34 delta is the host mode=late teardown-before-completion lifecycle only (host sha256 3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421, derived by adapt_host34.py from pristine Step 33 host). (2) Teardown protocol on loop-owner A after proven yield (single is_completed completed=False, registration once, probe_before, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending): HOST_LATE_TEARDOWN_BEGIN proves WaitingForActivation/acked=1/claim=0/resumeCount=0/bridgeReleaseBefore=0/continuationEnter=0 for the same handle=1/taskId=1/token/child and snapshot Task object; HOST_LATE_DESTROY_CHILD/PARENT destroy each suspended frame exactly once while still WaitingForActivation; token release exactly once (bridge retire-snapshot into its separate static registry, then free of the 88-byte token); adapter handle release exactly once (liveRoots=0); HOST_LATE_TEARDOWN_COMPLETE with retiredClaim=0 and continuationEnter=0 still proves nothing completed before teardown finished; only then HOST_LATE_COMPLETING_GATE + CompletePending(35). After token release the host never dereferences token/child/parent (verifier host-segment check); callback-needed data lives separately: bridge retired registry records (pointer value + claim snapshot) and the managed continuation closure (captured handle/taskId/token values plus the antecedent Task object delivered at invocation), both outliving the freed native token/frames in this ordered scenario; no new token is created between release and callback (bridgeTokenCreate stays 1), so no address reuse intervenes (ABA not claimed). (3) Actual late delivery and refusal: exactly one CLR_CONTINUATION_ENTER on a pool thread (distinct from A, A alive) with the same handle/taskId/token and antecedentStatus=RanToCompletion; CLR_CONTINUATION_IDENTITY binds the antecedent Task object (t.Id equal to the teardown snapshot, ReferenceEquals True); exactly one RESUME_TRACE stage=10 entry=resume_token for the same token; trampoline result -2147483648 observed by the continuation itself (CLR_CONTINUATION_AFTER_TRAMPOLINE + CLR_CONTINUATION_RETIRED) and signaled to the host (HOST_LATE_OUTCOME_WAIT); no stage1/6/9, no CORO_PROBE_AFTER, no TASK_RESULT/FAULT/CANCEL_EXTRACT, bridge result/release/fault/cancel counters stay 0 after registration, retired claim snapshot stays 0 before and after the callback, destroys stay 2, second token/handle releases return 0 — i.e. no resume granted, no second terminal outcome, no repeat destroy/release, distinguished positively from a manual probe (no HOST_TRAMPOLINE_REPROBE/HOST_RETIRED_PROBE in late traces) and from mere absence of callback (the registered continuation demonstrably entered). Runs: late seed7/seed0 exit 0 stderr empty, RESULT=OK mode=late result=none_retired claim=0. (4) Controls earn no late credit: sequential Step 32 cancel regression on the same library (mode=cancel); retained Step 31 fault regression (-987654321 kind2/31031, cancel query negative); after-mode success regression on the same cancel executable (42/35 outcomeKind=0, live operations keep the direct CLR-to-native path); retained Step 33 race-success/race-cancel on fixture-race; fastcompleted result 42 claim=0 zero fault/cancel queries; obtain Task-only bridges 1/0/0/0/0/0. (5) Same-executable receipt: late_predicate34.py accepts late traces only under mode=late (requiring teardown-before-completion indices, single identity-bound CLR delivery, exactly one stage10, zero claim/resume/extract/manual-probe markers) and sequential/race traces only under their own modes, rejecting cross-mode traces and the fastcompleted control (7 accept / 8 reject in logs/regression-late-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (7) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (a continuation registered on a pending task is not scheduled until the antecedent completes; with RunContinuationsAsynchronously continuations are queued asynchronously — observed on a pool thread), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-33 artifacts hash-checked unchanged. (9) Preserved DO dev failures before freeze (candidate compiler/bridge/IR unchanged by their fixes): runner attempt 1 host CS0103 compile typo (logs/dev-failed-runner1/, exit 1); runner attempt 2 inherited regression-instrumentation races — gate-done stdout print on A vs pool ENTER print ordering and race HOST_RACE_JOINED Table status vs continuation handle release (logs/dev-failed-runner2/) — fixed instrumentation-only in the Step 34 host/predicate/runner/verifier copies by ordering on the causal request-before-call markers (done prints remain field-checked) and reading race terminal status via the identical fixture Task object; final runner exit 0 failures=[]; first verifier pass 201/202 failed only its own first-pass-preservation check (snapshot not yet copied; candidate unchanged), preserved in logs/first-failed/; final verify 202/202 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Late callback itself releases/destroys nothing a second time; its only native effect is the pointer-value retired refusal.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46dfd095ffe26J4B2Nvd75Jl5. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step34.md sha256=2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c
  - do-report-step34.md sha256=0cce0ea14778224c65ff196a710b7778964121ef3a62f65ced047fec3ff3e6c3
  - run_step34.py sha256=a0b65faa9d53992c3edd9c6071c5551c63be205a08912d920cc6162dfa1af0f9
  - verify_step34.py sha256=e43cb7f7dde70bad1d6439eadab046abc7aa08cd4d7e79819bd06b136def066b
  - collect_compat34.py sha256=b57ce03175ff3cbaa9fbdfdc6887cd282174014c82703510221c023c9cfb7973
  - late_predicate34.py sha256=9a738857a106a1f838f85a4255a79152f78a0b4222874a0124401ad8bf9d7f66
  - open_status34.py sha256=2f00789b10896191997b3368eb8aa6c5d2f8c23f578f472ec26ecab55adb09a5
  - scaffold34.py sha256=fd91401bde9d214a0bb5691939d3ee089849e1f5ef034b7104d20cba42c823dd
  - adapt_runner34.py sha256=1bc1d4440dfa40d40c1174b7b8f925e9208cd9384b9f761117e4a29646155bda
  - adapt_verify34.py sha256=6a2d5fd627b483a1d7c360b888ce78846e5c7b2dd23439e9df3ac0d67f1b84af
  - adapt_host34.py sha256=15d393bc3cba090a11a78459dafa293e15fdcce2117cbe03f9cad97c9010a292
  - adapt_predicate34.py sha256=384d62c0e963a4c8fa5970129951f929618fe2655936ccf91b97467ffb02b4ff
  - make_packet34.py sha256=5524916920b93d4a337f832fd3a8a1e76fea19208946a70d870504800b72e421
  - compiler/kolt_late_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - host/Program.cs sha256=3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-race/RaceHost.csproj sha256=9f8b4ca1e80a40bc13e28076570c7da800aaf122d86d45733f325bfc971a384e
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-race/Reader.cs sha256=ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f
  - fixture-race/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step34Inspector.csproj sha256=f33c3873e9627b5972b6a833204cc8eaac926fa33de11cd9db7c3dc289321ee3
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
  - build/int-v1-lowered.ll sha256=48cc1dc1ba9a5731ab52bee132847bffb90dd37c5d134d18004ec0364a886d8b
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=98a1b9acd442da6c5cc85d8be662cab09eda672dc435cb91ae11092d33c7f2fb
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/lateawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/liblateawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=5fd6f8a2149a7aa3bbe9f699ea9fd2a4c4a3980b1ec28e321b8ce55415a15bdd
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=6315d65d962f01db4be45c6773fcf76d4a7c96c5cf4884fd49872a87448f0760
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/liblateawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=787d016c1c0c7951810ecc57c5c274a40dcf9778b37dc658d7d0075df588ee58
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/liblateawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - logs/artifact-manifest.log sha256=7546d246a39acb69da5e6b6933425fbaef1a143ea6285171dc22d89909920b91
  - logs/build-fixture-cancel.log sha256=c9c38d68ed9ff963ab6e38c2a98b096ef078a1f75a022807017cd8d31297f198
  - logs/build-fixture-completed.log sha256=7e44975fc4fc65bc1c53f33759f6293b5baf4653391d3d87949eea78dcb274a2
  - logs/build-fixture-fault.log sha256=b976d810fe1aee14f442883b239f37edc33ae0943f10a232f662eb1059f4c22b
  - logs/build-fixture-pending.log sha256=b270fef34082e1bdcb59a00d72fee614e8f2c685d14e2b337faa6815cadef711
  - logs/build-fixture-race.log sha256=969693ddf71b0be3495ee6192175b441673d9988764b10ad274a2ee9a42d0811
  - logs/build-host-cancel.log sha256=62fcf32ed0036ae89b23486b20e95d3f16dc63c4578e9c325eb89118e7c14b6f
  - logs/build-host-completed.log sha256=a9ad541e04c6aac33614220c73911a23c3aa378ea0c359de782cef7821dc2083
  - logs/build-host-fault.log sha256=c1facf2c9e73ff5760412301e16163f84167d92511883489db3788dc08c29d53
  - logs/build-host-race.log sha256=7c39ad4f6d166a1b631bc7b5a70347c3ce86e5b84bc24741c806fcae7163c791
  - logs/build-inspector.log sha256=1b671bf4944b86d451402ec6601060ebc0452b5f5a001ec138f9b8711eece7c5
  - logs/compat-step34.log sha256=b742d3046d06895507a0388046219e4ffe0acdd0fc2ffcbaf94c79acc7988312
  - logs/compile-int-v1.log sha256=b0b846c8eec534c449d485612e7d7aab36374cde0f9ea2bf1e6d4aaa45f4a002
  - logs/compile-int-v2.log sha256=b74a3952c7a6d03f43cc8b9ca667b6232519e58354e463542676a2f5dab76800
  - logs/compile-migrationawait.log sha256=0b478c2ddb6bce2d170a02e24bef3981a98dbf914f0f4248006da6c52bb81074
  - logs/compile-no-metadata.log sha256=5acb18e85b9b1a997a1aff781bc70f5d91272826f25148a54b4d43717f07a708
  - logs/compile-sens-call.log sha256=301edd3cfbba89c7e760fdc81677eedd788c865b4d76a7e775fe8544a8f23019
  - logs/compile-sens-nocall.log sha256=6b9da422b128bdb6b7f9aa48ae585b088dc26c8ccea54b7a3c2d886766cc13bc
  - logs/compile-tampered-metadata.log sha256=6e00d41e034a4fc375f79af1119a3454cdc5c55508e4b098d2cf3185a665659c
  - logs/compile-u-await-in-return.log sha256=01b7ff3ec36a2e0355a221bb980e52c66ba717d1fd3d884c2ee235bda1ef31de
  - logs/compile-u-await-non-task.log sha256=79a8fd27f2705303322554eb68568a3e7f284c49c2ff3e087680f9442545c23a
  - logs/compile-u-other-member.log sha256=3bdfc2699e00f9f2bdedfafa25b2a37f9c73d5dc17f326e0460ec8fd86e8a380
  - logs/compile-u-suspend.log sha256=cc50e6ef47e0759f868b5f2080c4182b9643d8a5fd99d6f5abaed1233cf9b46a
  - logs/compile-u-suspending-call.log sha256=8ab47ea3c093317d6736b3669bd143d85a2901d19a9ab1c580c2570322cc4621
  - logs/compile-u-task-as-int.log sha256=1ed60565472dff11b1bf8e82ea42c493987786c3cc6705387a1030822a4983d2
  - logs/compile-u-two-awaits.log sha256=4f9ea51e63b11287461bd657370290ac3d4934ff7edc6f39972c215635e4012b
  - logs/compile-u-unknown-call.log sha256=34589b4f56b6947b4aa532751286735f2e83f3eeb3f868bc9af15a3c4c203443
  - logs/env-dotnet-version.log sha256=294a430342b8d22b11822dc440e5ff5c2d69597c7b251d1724e0b2a7381bff1d
  - logs/env-gcc-version.log sha256=251e50ca05ea14ff5ea5ca8e23465fe0f37650951fd750721712b9d8a6c939c9
  - logs/env-git-branch.log sha256=3b6ce80014fa16c79f2e65830197d89b60e86e053618614d88c69bb811e6c6c9
  - logs/env-git-head.log sha256=a9b64075f955e405b8f1f3c44eb3f97f4fa3d056c93291cb8a1cb9b2e768a2d1
  - logs/env-git-status.log sha256=4d8ff9b2bea036c54a4ba203f04a61dad15d3d819e054340e9939b4fabb4ae2d
  - logs/env-git-toplevel.log sha256=9937dc98e2eb804ea21bef764993bb55f37883b45708a3d034605ebea4b0bc8b
  - logs/env-llc-version.log sha256=a17870a444477bfc8281ef7e3f9227c11ff7be726a138f8523c8b6ecc1f053bf
  - logs/env-llvm-config-version.log sha256=be4b641f7dd4189bde7631caab00337b727a1f314382fa341cdbdf827494e5e8
  - logs/env-opt-version.log sha256=3adaac44c13d699881445022766c0093ae8b28df28722b69926955c3c77ba41e
  - logs/env-python-version.log sha256=4c77da4bd70dfd00d1db334c246bbee439b959ddad9a16c15dffde06310e3ca0
  - logs/env-tool-identity.log sha256=bd8735e26ddda24842dc18e5b7a88f204fc24c9d88996326a5c8fbca744a07a0
  - logs/int-summary.log sha256=d24caba43d335c1410df66b33277b791c46c9d6e5dce0303a1719f980ea4fbdf
  - logs/late-summary.log sha256=07f4f7f4d2f3536e4fea389db45120b59eae340ff00eba3903b35b1765caaa95
  - logs/link-int-v1.log sha256=b2fc3284cf0282cff7d83099970bcde399e1ba6b7bc2b6d395ad85a7aff05a67
  - logs/link-int-v2.log sha256=94dc8e5aa05ea87c7209d2522aa2896428d164ffb81bcd0b52c007eb52dc0299
  - logs/link-migrationawait.log sha256=01c82cc116fc3a2f42f350386cf272ce7abf5f58f295fe95ab78219560b6a153
  - logs/link-sens-call.log sha256=2886b2749653286ff94d1ee063c7e8e4a3f495d102c0232183367ffd89537ca6
  - logs/link-sens-nocall.log sha256=4c49492a6693fd225ef19414c930ba5ec317c46e60ac41f3afc11d89690d9b09
  - logs/llc-int-v1.log sha256=0e969afabc46982ca11ed56bcbf7441081f797b0bd0afe511c7728a7cf3424fb
  - logs/llc-int-v2.log sha256=92f875805e8425fa5531b1d47d621268bb61a93e979ba280fd0db12007ebe52b
  - logs/llc-migrationawait.log sha256=01350ab4a209fcf082772d07b23360de4d4979b2f778b8df35d915fbda8d2159
  - logs/llc-sens-call.log sha256=f9258a2e7fde649f0003c0cfd184a72dbe1caade2eaf62ab2865ab8c3f1c04e4
  - logs/llc-sens-nocall.log sha256=4f22e4ed65f8886736a7ffbedb522bf26910677e1b80f163521f3cec3038e3f3
  - logs/metadata-blob-compare.log sha256=df78077a9f0da1bcd90f2a9eb0a09050ca93ef63629546242251ebcc03a9e4e4
  - logs/metadata-inspector-cancel.log sha256=690a7330a5023220d178bdca908770ff79fb8976edb99c04426e93aa69a53177
  - logs/metadata-inspector-completed.log sha256=de93852e528f9b1465c182eff33db5a0d8e3c7e3d69047679f1a708d162355d1
  - logs/metadata-inspector-fault.log sha256=a47f66b1518220f907b991bba1c276348683c0073fd6bcb8a33383b9d5c37410
  - logs/metadata-inspector-pending.log sha256=907d17e8d4fb3dd1caa29aa1af664e526e7032a9101fc8321b10ffb17dbab5e1
  - logs/metadata-inspector-race.log sha256=f7df4ede72d30531e276501b9a6d6555ae477b76ef9439687b610f09679d3949
  - logs/metadata-inspector-step24.log sha256=f6ba2f8a6ef992d4bf36b3ce15186da4c2d2f53d8a2e2dfd1b860e4caab9c3ca
  - logs/nm-int-v1.log sha256=fbb91ddfb2f67f47bb492a1ae45139e51a272ba43e98e5c5c792acdcd042063b
  - logs/nm-int-v2.log sha256=9392ab1a396a68dbeb42cb10c5945a843b4991a411c4befc8d579f785b63a208
  - logs/nm-lib-migrationawait.log sha256=ad35b1ce6ff15211f2f82b5612c632a694e7252cb605a02c3d4058a790f663a6
  - logs/nm-lib-sens-call.log sha256=06441c4a1cade0dfbcf9ebe4ddae5a335e7130a847c513b7ea01bca485ca6ce6
  - logs/nm-lib-sens-nocall.log sha256=a503fee78441d9964791cfd9e0078021db4b4dcd8122b0bdd2f7a068163fae59
  - logs/nm-migrationawait.log sha256=44927e3403f70efe376216265fee18b2270cf851c60eae2545f95ac71f993d06
  - logs/nm-sens-call.log sha256=b122ca7c299cb2c9d2f1ccc0cee664f946730bf7de557652cf0a9c98d7e97770
  - logs/nm-sens-nocall.log sha256=e22678c6632eefc96ea1dda68901ef495ad4df75d235bacd72a91864de58e1c4
  - logs/objdump-migrationawait.log sha256=030184c3b4e21cc9705bb29bff75b9a21722ab916890d76ac2017227a83e908e
  - logs/objdump-sens-call.log sha256=06752f3c7e4a259483a4d60b0b0ab1f099617e962e98f88fa9a49a76f59a15c4
  - logs/objdump-sens-nocall.log sha256=bf75010ab872cb19543915a52ceba9da6b12808b802a8ff5c0118e98255e0234
  - logs/opt-lower-int-v1.log sha256=fb606554dbdc3a5cce3507b12156a608d3379cb0e33c9b391479e057775cc395
  - logs/opt-lower-int-v2.log sha256=5b062b6aa441802d1c2e35fe7bc92420269c803f306f311ff54ca2ac69b6a3a6
  - logs/opt-lower-migrationawait.log sha256=aef1a47e8e5abbc7dbd68a9f6186974e480612380d2afcc87c553ebc14a83a7a
  - logs/opt-lower-sens-call.log sha256=b21b45dbf58c9386d025cf95599e1c64b1b318670a3d9d638fa35d0fe49d3c30
  - logs/opt-lower-sens-nocall.log sha256=eea7d29be15ac213e8f56a511a997d606adec2961fc8ad70569fdcb17ce5c1c0
  - logs/opt-verify-int-v1.log sha256=98b447f0c4fe611a58edf963085d37411501fcbfd4ca57f96a7ca444767cb2b1
  - logs/opt-verify-int-v2.log sha256=112cdc44c46c3d1f214a269379d4b2e6dffaf9d36bdac816f2a4617f59f8fe8f
  - logs/opt-verify-migrationawait-lowered.log sha256=1c0457c55f19e39fbc9f20c12205038c76c59adb91ab4b51263e310267ac9658
  - logs/opt-verify-migrationawait-pre.log sha256=56fe7d1dfc6f507950cbdb96143c1a55bc781a1b62c0020d456e4136830c07ef
  - logs/opt-verify-sens-call-lowered.log sha256=d8232a6f64b81c3b6913abaeb0415cac133279291614a8902079cc87a086ff52
  - logs/opt-verify-sens-call-pre.log sha256=a26aa11e589e8a5a02aa3b2bc572c84931a0f75cc8aa3bc7da77c6df68364092
  - logs/opt-verify-sens-nocall-lowered.log sha256=64f728caf2e4ca1ee4ce0abd6a20a956a9bc1925fa099789836e89aa6eba1844
  - logs/opt-verify-sens-nocall-pre.log sha256=cc79d1c66aef5d62d7a28c1bbf5ff824363741045ed4d4ba2964bfa8ae55b797
  - logs/regression-after-on-late.log sha256=8634dcaffda4f25fa2d915a270aa99f04009f73648e6e1a05da3339297eb9f08
  - logs/regression-after-seed7.log sha256=2ec1f7ce2ea910e1cafafe67753eb4cb1d494422bc973ded3df101005693e696
  - logs/regression-cancel-on-fastcompleted.log sha256=e83fcdfa20bedb35630f04f44d9ec7fd7175f5c157f824d4bb68dac010838fe1
  - logs/regression-cancel-on-late.log sha256=412d0b9a14d9fc901c0101c01ef1ebbe79f6d04b410d141ab3f6d3440b387301
  - logs/regression-cancel-seed7.log sha256=abaa5fd063c4b810726e1f78950d6a2cf2e57258a9917197d52ce345bdb4dfed
  - logs/regression-fault-on-late.log sha256=e1d60f28c4a60bc7e8f8df08e0d7c9c3e1e2b8d71a10903c2aa610d82afe6193
  - logs/regression-faultreg-seed7.log sha256=059d1fc34582794aa45a42e75cf6bd4171efb3609319102a06c3406267d8263f
  - logs/regression-late-on-after.log sha256=06541a33ec816fd86341c083bb048ea5715b0b5b206587eeecb91fa5284d4fb8
  - logs/regression-late-on-cancel.log sha256=51f3734fd189aa5a7cd13ff2e1723f2a033aec60a44a11b880e28b1092c0faf8
  - logs/regression-late-on-race-success.log sha256=f7c82caa0f6877bdf6a5b83966cc68d4c7280650074bbbb1149873df270aaedd
  - logs/regression-late-seed0.log sha256=676d48735d37b788522e8f12135891900a5e3e66d912bd483f8722eaef5c67ab
  - logs/regression-late-seed7.log sha256=12d44ea9c29dc18602e58f552a78906c73d3fadc20efcb45d3eadbc52fef1c3e
  - logs/regression-late-summary.log sha256=e41887e4e62b2373b08de84b400d772ca8e1ba83fe0e460a4c459e604990959e
  - logs/regression-race-cancel-seed7.log sha256=7403c0a5e9d23929ab33c1605eef07b4710edafaf6232d71023f9dd7089cf4f9
  - logs/regression-race-success-on-late.log sha256=c9ce4611a3bdee71e065cce4750beb8a1cc25fcf21b98fec112eaa377118f01b
  - logs/regression-race-success-seed7.log sha256=19a3052bfb1bdbab405cf5c3771de9017b38fda442d74c7bed6baba45eeafd10
  - logs/run-after-seed0.log sha256=873db5f1e8afe34e452d33d183c816964598b993b77fd0333fdb4a683b5d1966
  - logs/run-after-seed7.log sha256=35d8f314c068faed91726b3bc866e6d1f95493207bbd0e9b2d463e41f683990b
  - logs/run-cancel-seed0.log sha256=04ece5a99df2a3ee2871d0145f5f6bef1ac9b8b438ab395f2da2f89892eecde4
  - logs/run-cancel-seed7.log sha256=334b4c2743beb3e789f0f8bb6f78ab44d533797bc08096302e2b3749befdb290
  - logs/run-fastcompleted-001.log sha256=9478812347948f34660d83775ee9c5e07a2b81f0036f175229e4a0b4223affb9
  - logs/run-faultreg-seed0.log sha256=4f365e2ab3da25a594cb089f4c1869c8255230881a0cba738593f87cfa08eeb7
  - logs/run-faultreg-seed7.log sha256=047914dda4589165ac285e2d676a6a3eacc1c69a72ef5d08f128391a927583a5
  - logs/run-late-seed0.log sha256=f84a91daebc9db27707fa2928b3fd769f7f38eb984e02fd0c46633128e43ba0b
  - logs/run-late-seed7.log sha256=297b6a708964ca19032d4a258d7eb9ed0778c753c71e86ceeef4f0fda00ad776
  - logs/run-native-int-v1-01.log sha256=668b50c7e7b8bee9f2c9bf971d826d212214375e9d25ff920830f068790dbf70
  - logs/run-native-int-v1-02.log sha256=2c968bbca4035e044f8132d5c1df385bbf36bd4987b3f2d2659f1c444a69b1bb
  - logs/run-native-int-v2-01.log sha256=5352c0f66818ece658115522af11a915f2f90a4c97da40a9dd839e6fafda0b31
  - logs/run-native-int-v2-02.log sha256=2aba6aff608f84bc04bff26c9692fa34512524f01e4da7290652bfa75aa9fc36
  - logs/run-obtain-001.log sha256=74a53da37c73ace1a402a4fda5a8b603beeb4e3927a3fdaf42fe6944a1f1d9f7
  - logs/run-race-cancel-seed10.log sha256=3487555e2efd093cc8d38048823042de1e9177ed9e5db23c384105c7c90faaa0
  - logs/run-race-cancel-seed7.log sha256=180b07a34a05732d2210e1fbe3b687341b97573626a380c8712697222d5f0667
  - logs/run-race-success-seed0.log sha256=ba23a6b88de71e33ea135ea8341f8c179adeeb01a9394129ee573e971c1a9d87
  - logs/run-race-success-seed7.log sha256=88fbac4b296494904bec2b2e7273f52e1065b67c0ecb8d6a977ff5cdb5a0391c
  - logs/run-sens-call.log sha256=3f46fc8562f72e2615e88c6d406b851b5f42aa833e4a06578ff2acb98f1e7a32
  - logs/run-sens-nocall.log sha256=03db7c3587808acc1e16aee4832a52700ee0e58f5b0236ff138b7c1b05257734
  - logs/sensitivity-summary.log sha256=d840596d6b8a940d5ff5abc339012a873d77f7a1d64e0c0ebaa7e8ced104293c
  - logs/task-start-compat-step34.log sha256=93e6eb020da837deb91bfb281138713d6c817a9cb13d06ebe7784d07027f6d14
  - logs/unsupported-summary.log sha256=db977fd343a09334ed3146c5a38fb4bcecc4ada383737b37216cd94c3229da71
  - logs/verify-step34.log sha256=923a798f41f8229e885905fa868eeea476b5a8e28966a59a8818a3549f00f454
  - logs/dev-failed-runner2/late-summary.log sha256=aaa1b7fa9d69bf7e9a49204425c71a96c0fb062601c405599d17a6166e95f7fa
  - logs/dev-failed-runner2/regression-after-seed7.log sha256=bffd35df2608b8f742980d6908c3177f356df8da12f80dc86b21b3b98eb52f8d
  - logs/dev-failed-runner2/regression-late-summary.log sha256=1acdd06caf377ec8c498d1a92114e47c60064d9cf9fe1e77f7147607a845d9a4
  - logs/dev-failed-runner2/run-after-seed7.log sha256=6d2e5f1c7722ffa4d8663087f3c4ac6441d2735e1a223f8e04e2d927c11ad13b
  - logs/dev-failed-runner2/run-faultreg-seed0.log sha256=63435f586bc09f2c05add920d6e18140c258a5efccbe50f4284bb1d6aa82cdcb
  - logs/dev-failed-runner2/run-race-cancel-seed10.log sha256=94bdc1e76fe324ea46ae86c3d9178fed355944e73867e206bbcd74fcbb6fd6c5
  - logs/dev-failed-runner2/run-race-success-seed0.log sha256=d9fa2013989b2aebfbed8b0f325648a622d0e353e1b68989721911f1aaa5bf45
  - logs/first-failed/verify-step34-firstpass.log sha256=be5e7c835abca5095bb3f5618aeb9796dcea1042c970348021a3e1f8c68c2914
  - logs/dev-failed-runner1/build-host-cancel.log sha256=9d7b14d9e4c8a7f2b1fc8fce421962b021b52d97d43e714b0da65255ad7aa0cd
  - logs/dev-failed-runner1/build-host-completed.log sha256=540df9a702611e7e637ce42debb8c6d67c091794c4ca2853ff421ac92ffa71b5
  - logs/dev-failed-runner1/build-host-fault.log sha256=b062bdbaf4b70337ba9026921c24cd67aa3ea54be776f4a68cbaf98bbdc50150
  - logs/dev-failed-runner1/build-host-race.log sha256=b23672834ddd3f2f9efd7733aa426bb732d92a835f89d8dff2338c7237a9c40a
  - logs/dev-failed-runner1/run-late-seed0.log sha256=7479629453116df0597967b6403cd256a6b04cd113ae11b5b794ad99fdea486f
  - logs/dev-failed-runner1/run-late-seed7.log sha256=e05afc7831fc476806c32d70d1fba24a2b626bb0af1c64d763f6581200f33372
- Evidence pointers (full logs under evidence root):
  - observation-step34.md — teardown protocol and separated callback-data lifetimes, yield->teardown->completion->actual-continuation ordering, stage10 refusal before dereference, exactly-once accounting, controls, predicate receipt, preserved dev failures (runner1 compile typo; runner2 instrumentation races) and first verifier pass, limits/non-claims.
  - logs/run-late-seed7.log, logs/run-late-seed0.log — credited late traces (HOST_LATE_TEARDOWN_BEGIN WaitingForActivation claim=0 -> DESTROY_CHILD/PARENT x1 each -> TOKEN_RELEASE/HANDLE_RELEASE x1 -> TEARDOWN_COMPLETE continuationEnter=0 -> COMPLETING_GATE -> same-Task RanToCompletion -> CLR_CONTINUATION_ENTER/IDENTITY same handle/taskId/token/Task object -> stage10 resume_token -> trampoline_result=-2147483648 -> retired claim 0/0, destroys=2, RESULT mode=late result=none_retired claim=0).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (live direct path; no late credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no late credit).
  - logs/late-summary.log — all late/sequential/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-late-summary.log + late_predicate34.py — same-executable predicate: late traces exit 0 only under mode=late requiring teardown indices + identity-bound single CLR delivery + exactly one stage10 + zero claim/resume/extract/manual-probe markers; sequential/race traces only under their modes; cross-mode traces and fastcompleted exit 1 (7 accept / 8 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/lateawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/dev-failed-runner1/, logs/dev-failed-runner2/ — preserved pre-freeze DO dev failures (host compile typo; regression instrumentation races) with instrumentation-only fixes; logs/first-failed/ — preserved first verifier pass (201/202, preservation-check only; candidate unchanged).
  - logs/verify-step34.log — 202/202 PASS; logs/compat-step34.log, logs/task-start-compat-step34.log — backward-compatible PASS.
  - do-report-step34.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the lifecycle implementation and synchronization protocol); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Only the ordered sequence is exercised: confirmed yield -> teardown on loop-owner A while the same Task is still `WaitingForActivation` -> only then terminal completion of the same Task -> actual invocation of the earlier registered continuation on a CLR pool thread. No simultaneous teardown/callback race, release/destroy race, ABA, forced GC, concurrent completions, timings or mixed synchronous prototype is claimed. The `HOST_LATE_GATE_COMPLETED` print on A may precede or follow the pool continuation's ENTER print in stdout (concurrent prints); the credited causal order is teardown-complete and completing-gate request strictly before continuation ENTER, as checked by indices.
- Destroying the suspended child/parent frames in teardown resumes nothing (bridge extract/release counters unchanged at destroys, observed in traces); cleanup exactly-once and no access to destroyed state are asserted only within this ordered scenario. General concurrent destroy/retired safety is NOT asserted.
- The late outcome is the DO-chosen retired refusal (`result=none_retired`, trampoline `-2147483648`, claim snapshot 0 before/after), distinct from the retained live terminal mappings (success seed+35 kind=0; fault -987654321 kind=2/code=31031; canceled -987654322 kind=3/code=32031) which remain proven by same-library regression runs for still-live operations. No second terminal outcome is produced for the destroyed coroutine.
- Callback-needed data separation: retired refusal reads only the bridge static retired registry (pointer value + claim/result snapshot taken at release) and the managed continuation closure (captured handle/taskId/token values plus the antecedent Task object delivered at invocation), both of which outlive the freed 88-byte token allocation and destroyed frames in this ordered scenario; no new token is created between release and callback (`bridgeTokenCreate=1`), so no address reuse intervenes. The general ABA case (stale pointer aliasing a later live token or racing a later allocation) outside the controlled path is NOT proven. The Task object itself necessarily remains owned by the fixture TCS until the late completion; what teardown releases is the operation frame/token and the adapter `GCHandle`/table root (`liveRoots=0` observed).
- GC behaviour while suspended is not stressed: the Task is rooted by a Normal `GCHandle` until teardown release exactly as in Steps 28-33 (the obtain control's forced GC is not a suspend-GC proof for the late path); arbitrary CLR scheduler behaviour beyond the observed pool delivery is NOT asserted.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main late traces plus pre-/post-lowering IR and the preserved failed dev attempts recorded in the observation.
- One token/handle cycle per process in this prototype; the second token/handle release attempts after the late callback are diagnostic pointer-value no-ops (ret=0), not a delivery mechanism; host waits only observe the actual continuation's retired classification and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-33.

<!-- end CHECK handoff -->
