# CHECK receipt — Step 65 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; there are no stale pins at step 65 — freeze/copy scripts were final before the packet). Counters N=65/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-65 freeze checkpoint pair (N=65/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0f8296315b5c41df79bc0399b8ba7ae16b0054bdb653c45312db931187db0df5 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3190447/3190447; mtimes 2026-12-28 10:09:08 +0500 / 10:09:11 +0500.
- Git: ahead 34 (steps 31–64 local commits, not pushed); only status file modified-uncommitted; no step-65 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0f829631…db931187db0df5, superseding 510878ef… pair.

Proceed with independent CHECK of the frozen step-65 candidate (cancel-path migration: the same Task transitioned to Canceled only after confirmed yield; the same coroutine recorded distinct OS TIDs inside itself on A and B with A alive; native received exactly one canceled outcome; executor checks 183/183 as reported). No commit before acceptance; no push/PR without fresh approval.

===== pdca references/check.md =====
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

## PLAN Step 65 boundary (complete, verbatim)

# PLAN — открыть шаг 65: подтвердить A→B при отмене после yield

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 64 закрыт (`N=64/r=1/n=1/3`), чистый HEAD `e82220065b1afc6f9667056ace8cd3b929a48633`. Шаг 29 подтверждает A→B при success, шаг 64 — при fault; оба только в порядке `after`. Шаг 32 подтверждает перенос отмены через ABI, но не resume на B. Ни один из этих результатов не подтверждает миграцию в `before` или `inline`.

## Результат и приёмка шага 65

**Один воспроизводимый сценарий `after`:** сгенерированная из Kolt корутина приостанавливается на A; после подтверждения yield тот же CLR Task переходит в `Canceled`. Та же корутина возобновляется на отличном OS-потоке B, пока A жив, и доставляет нативному вызывающему ровно один исход отмены.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-CANCEL-MIGRATION-1` — из `105-P1..2`, `105-E1..2`, с условиями `105-M1`, `105-D3` | Фактический Kolt `await` на A получает реальный pending `Task<int>`, приостанавливается и возвращает управление loop. Пока Task pending, наблюдается прогресс loop. Отмена разрешается только после подтверждения yield и переводит **тот же ожидаемый Task** в терминальное состояние `Canceled`. | Исходник, generated IR и события запуска связывают Task, suspension, прогресс loop, acknowledgement, запрос отмены и `Canceled`. Отмена только continuation или закрытие native-операции без отмены Task не засчитываются. |
| `105-CANCEL-MIGRATION-2` — из `105-M1`, `105-D1`, `105-D3` | Фактические OS TIDs записаны **внутри той же сгенерированной корутины** непосредственно до `await` и при входе в возобновлённое продолжение на пути отмены. TIDs различны, coroutine ID и frame совпадают, A остаётся жив во время resume на B. Resume идёт напрямую через CLR continuation → native C ABI trampoline с opaque token. | События исполнения связывают оба TID, жизнь A и вход в продолжение одной frame. TID managed callback или trampoline не заменяет TID внутри корутины; callback на B с resume на A не проходит. |
| `105-CANCEL-MIGRATION-3` — из `105-P3`, `105-E2` | Продолжение на B обрабатывает отмену того же Task. Нативный вызывающий получает ровно один `canceled`, отличимый от `fault` и `success`, без ложного целочисленного результата или managed unwinding через C ABI. | Трасса связывает фактический `Canceled`, исход на ABI, ветвь сгенерированного продолжения и терминальный результат. Статус, выданный хостом вместо resume, недостаточен. |
| `105-CANCEL-MIGRATION-4` — из `105-M2`, `105-P4`, `105-D2` | Передача владения frame синхронизирована: один claim и resume, без concurrent destroy. Task handle, token и frame действительны до последнего использования и освобождаются однократно. Ссылки в стек A исключены или защищены; loop-affine работа остаётся у владельца loop. | События claim, использования и cleanup связываются с той же операцией и обеими сторонами передачи. Рецепт фиксирует команды, версии, target и exit codes. |

DO выбирает организацию A и B и способ управляемой отмены, CHECK — доказательство. Сохраняется прямой путь без синхронного ожидания, polling, libuv wakeup, выделенного ожидающего потока или Kolt scheduler. Шаг не заменяет принятую success-проверку `7 + 35 = 42` и не делает миграцию обязательной для каждого await.

Не засчитывать `before`/`inline` migration, гонку отмены с completion, concurrent ABA, cleanup под forced GC или новые гарантии containment. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=64 → N=65` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 65 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready65.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 9ec6cdd1c1ab54ad0731c23f81c5f4809cb27f86176ff7649197b9a7b680f6e1.

## Cycle brief

mode: candidate

- Packet kind: Step 65 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD e82220065b1afc6f9667056ace8cd3b929a48633.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 65): .pdca/issue-104-105/rv1/step65/.
- Counters (from status): N=65, r=1, n=1/3; contract rv1. Step 64 closed N=64/r=1/n=1/3 @e82220065b1afc6f9667056ace8cd3b929a48633 preserved (accepted fault-path migration scope only — same Task became Faulted only after confirmed yield, in-coroutine distinct OS TIDs on A and B with A alive, fault extracted exactly once on B, verify 224/224; Step 29 confirms A->B for success and Step 32 confirms cancellation transfer through the ABI but not resume on B, neither confirms before/inline migration; #105 whole NOT accepted, campaign not done); outgoing Step 64 writer ses_d450434ffffe5coUOUilZrY2Om idle/manual, no live handles. Step 65 opened by fresh sole writer ses_d44f6db35ffe7Q5aFap8lQxTcZ against primary-attested boundary pair sha256 510878ef6b3f70fc8854fcdc461b2da99b92ca2075f35253aab4b0a76eed5811 (cmp exit 0, 3158894/3158894; mtimes 2026-12-28 10:03:59 +0500 / 10:03:59 +0500; superseding c3da97c0 pair). Defect history for Step 65: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed/ (runner first pass exit 0 failures=[]; regression-summary filename renamed by the runner adapt replace-all and corrected in the verifier before its first run, candidate traces unchanged; verifier first pass 182/183 — sole failure its own first-pass preservation check, snapshot logs/first-failed/verify-step65-firstpass.log kept verbatim via preserve_firstpass65.py, candidate traces/host/fixture/IR unchanged between verifier passes); campaign history preserved (accepted fault-migration Step 64, inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, cancellation transfer Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 32/64 pins).
- Form/scope: pdca-incremental campaign, Step 65 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible after scenario: the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop while loop progress is observed while the Task is pending; only after confirmed yield the same Task transitions to terminal Canceled, and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one canceled outcome. Actual OS TIDs are recorded inside the same generated coroutine immediately before await (probe_before) and at entry to its resumed continuation on the cancellation path (probe_after); TIDs distinct, coroutine ID/frame/token match, A alive during resume on B; resume goes directly through the CLR continuation -> native C ABI trampoline with opaque token (managed callback/trampoline/external caller TIDs do not substitute for the in-coroutine proof, and a callback on B with resume on A does not count); the continuation on B handles the cancellation of the same Task (exactly one canceled, distinguishable from fault and success, no false integer result, no managed unwinding through the C ABI); frame ownership transfer is synchronized (one claim, one resume, no concurrent destroy), Task handle/token/frame valid through last use, cleanup exactly once, A-stack references excluded or protected as stated in observation §3, loop-affine work stays on the loop owner. Direct path without libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler. This result does not replace the accepted success check 7 + 35 = 42 and does not require migration at every await. Credited only for this scenario: no claim for before/inline migration, cancellation/completion races, concurrent ABA, or cleanup under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CANCEL-MIGRATION-1 from 105-P1..2/105-E1..2 with 105-M1/105-D3; 105-CANCEL-MIGRATION-2 from 105-M1/105-D1/105-D3; 105-CANCEL-MIGRATION-3 from 105-P3/105-E2; 105-CANCEL-MIGRATION-4 from 105-M2/105-P4/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 32: compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 and bridge `bridge/bridge.c` sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b identical to Step 32; lowered IR differs only in the ModuleID path comment; library build/libcancelawait.so sha256 75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de identical to Step 32); single cmpxchg claim point with outcome/ack flags, cancel branch before fault branch and before result extraction, stage5 deferred ack trace, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_canceled query (verifier IR checks). No new fixture: cancelmig reuses the accepted Step 32 cancel fixture surface (fixture-cancel Reader.cs sha256 c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5, TCS with RunContinuationsAsynchronously + CancellationTokenSource registered TrySetCanceled, RequestCancelPending() 32031) on the existing CancelHost binary. Host `host/Program.cs` sha256 205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded (derived from the accepted Step 32 host by adapt_host65.py) adds only: mode cancelmig on the cancel ack-first path (cancelMode includes cancelMig), _cancelExtractOsTid recorded in the cancel-code callback, an explicit cancelmig probe_after Expect (distinct B + extraction thread == probe_after), and cancelMig/cancelExtractOsTid RESULT fields; all other modes unchanged. Context7 consulted before coding (/dotnet/runtime: TCS with RunContinuationsAsynchronously never runs continuations inline on the completing thread (canInlineContinuations=false), continuations scheduled asynchronously; TrySetCanceled(token) transitions the Task to Canceled); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield). (3) Migration interval (3 cancelmig runs exit 0): HOST_YIELD_ACK -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0 -> 3 LOOP_PROGRESS dispatches while Pending -> HOST_CANCEL_REQUESTING (WaitingForActivation, bridgeReleaseBefore=0) -> HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled acked=1 outcome=0 claim=0 (SAME handle) -> CLR_CONTINUATION_ENTER antecedentStatus=Canceled on distinct B (same token) -> THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True (aOsTid=A, continuationOsTid=B) -> stage1/stage6 claim origin=1 on B (single claim/resume) -> CORO_PROBE_AFTER tid=B != A, distinct=1, a_alive=1 (/proc check of A), same token/childframe/seq=1 (TID recorded inside the SAME generated coroutine at resume-segment entry; managed callback/trampoline/caller TIDs are bound to it by the predicate/verifier but do not substitute for it) -> TASK_CANCEL_EXTRACT exactly once on B (status=Canceled, isCanceled=True, code 32031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, cancelExtracts=1, faultExtracts=0) -> handle release once in the cancel branch strictly after the extract -> stage2/3 -> continuation trampoline result=-987654322 -> RESULT=OK mode=cancelmig result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 cancelMig=1 cancelExtractOsTid=B, stderr empty. Example run1: A=1605461 -> B=1605462. This distinguishes cancelmig (ack deferred stage5, loop Pending, cancellation after ack, B resume with distinct in-coroutine TIDs) from completed fast path (no suspend/outcome-held window), from cancelling only a continuation or closing the native operation without cancelling the Task (predicate requires terminal Canceled of the same Task in gate, continuation and extract), and from after-success/fault (distinct outcomes bound by extract markers); an error in the managed host instead of the resume, or a substituted native status, does not count (predicate requires the full marker chain and RESULT=OK). (4) Lifetimes (105-CANCEL-MIGRATION-4): values live across suspend are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (ack touches only bridge-owned token flags and returns deferred without resuming; between ack and the cancellation gate A runs loop work through the rooted handle, then blocks on the done event); the single cmpxchg claim winner on B (seq_cst both flags) is the only frame access on B; A touches token/frame again only after the B trampoline return signals the done event, and all loop-affine cleanup (destroy child/parent exactly once, token release 1/0, retired probes stage10 x2 INT_MIN) runs on loop owner A; Task handle rooted until the single generated release in the cancel branch on B (second host probe ret=0/Missing); the cancellation request itself releases nothing (bridgeRelease=0 before the gate, first release strictly after TASK_CANCEL_EXTRACT); token valid in the bridge live registry through last use (ack, claim, reprobe stage9 refused with claim/resume_count unchanged at 1); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); no repeated resume/concurrent destroy in the checked ordering. (5) Controls earn no migration credit: cancel regression (Step 32 ordering without cancelMig fields; rejected under cancelmig), fault regression (31031, outcomeKind=2), after success 42/35 (outcomeKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: cancelmig_predicate65.py sha256 82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b accepts cancelmig traces only under mode=cancelmig with the distinct-TID migration binding, cancel only under cancel, fault only under fault, after only under after; all cross-mode traces (incl. cancelmig rejecting the original Step 32 cancel traces) and control traces rejected (5 accept / 14 reject in logs/regression-cancelmig-summary.log). (7) Body sensitivity: same argv paths/cancel host binary, call body (cancelmig) invocations=1 result=-987654322 outcomeKind=3 cancelMig=1 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-32/64 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 0 failures=[]; regression-summary filename renamed by the runner adapt replace-all and corrected in the verifier before its first run (candidate traces unchanged); verifier first pass 182/183 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step65-firstpass.log via preserve_firstpass65.py), candidate traces/host/fixture/IR unchanged between verifier passes; final verify 183/183 PASS (logs/verify-step65.log; verifier sha256 1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d44f6db35ffe7Q5aFap8lQxTcZ. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat65.py sha256=a92e9109551c6cc8e8953eaa948305fa80767e3e609604b88abde46a329db8ca
  - adapt_host65.py sha256=162c81887b3607e9d1143858edd7f85aa5f353ae55c390c50dcb1a786d1736b0
  - adapt_predicate65.py sha256=c338c7fd2ec6516bf6aaf8101c59314cb63367bda1a783986eb66a7aa99d95e1
  - adapt_runner65.py sha256=5813962af984fd1dee2a03e6894d39eb02d927ab405200229df6d105b18c6d7b
  - adapt_verify65.py sha256=764c134efb1c42348c81aa6c7dd9560376f3073be11363cb0aa62d453b7d81aa
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - build/cancelawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=9bcfa1160f8033beddbf2fcd2f26f4f28df564a2d0ddba6648026b1d68fe6a60
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=5ffe9430025a4c48d0ac0ce73d0a6e9f3bf4c156a9e2f59f2a45cbd668aa63f4
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libcancelawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=df39177fd64d9f8531d4d95083136388e132c763c519d374d0f5f735db2ce55e
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet65.py sha256=5dc6e8eaf56007872a415623397ad12a2550753c3ea7bba8075483b17f8f7c25
  - cancelmig_predicate65.py sha256=82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b
  - collect_compat65.py sha256=a5cd599b0439d1a40d87ba99613256c51318d527be905578bfa295a2000826af
  - compiler/kolt_cancel_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - copy_checkpoint_freeze65.py sha256=cf15bc4be5252e552d46da9a647faf5af2a6a15dbd536945ac529f6937f8fb92
  - do-report-step65.md sha256=7a58bf60448d7d3d25390c0292a70b9014dff6345a4ebebe9d81a08693159d2b
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status65.py sha256=16d3de90794ce908d9f159118b8abbedf75c7734fa86692a57fa9d34adaf1f67
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host/Program.cs sha256=205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step65Inspector.csproj sha256=f77146cdd3ae099cc6a4b5b01ab96d6f13d9e5607312a2d2413e35686206c9fa
  - logs/artifact-manifest.log sha256=44c9d553ae519a0a662bd739c195ae7d578f5166d6a9c5516c879a5fe405d2b7
  - logs/build-fixture-cancel.log sha256=42ed61a07702fe959676a2e623e063b3709c397c1dcaa479def6ec46e794c30a
  - logs/build-fixture-completed.log sha256=2ae1b76d81e6be1d27772a8d686e792f2192030599ce99898c7335e4af9a0591
  - logs/build-fixture-fault.log sha256=1940d719bf122018eccb7ad69ecb7c957108b296e6b2a93e18d29e30a8f304e3
  - logs/build-fixture-pending.log sha256=a0db3d151c27410f40d15b53ed3cd29c6d63e8a3fc8711d52974a1fd6e121d9a
  - logs/build-host-cancel.log sha256=b14b4c35ac948ac43468bdd8b60b7cc3ecdfe5e6d0fd90a957dce9c7f599d522
  - logs/build-host-completed.log sha256=6efdb812dfc7831ff49da0d750993853e2e4d86edd1c1f80538338060a7d66be
  - logs/build-host-fault.log sha256=d1f0cd5fe2f0bf41bf37f4edb1d8761e2c6d7ccff628c406580e22baaebff512
  - logs/build-inspector.log sha256=96fcdeb9583c1c5891ebc4ef7bccd672a766ca946ba6af2b768d10da824ca60c
  - logs/cancelmig-summary.log sha256=4b9d3e85d867cc9dc18a89cb0d7736b032f5a370121098f1be8141cf4b3acb84
  - logs/compat-step65.log sha256=cb8cabbd45f4241ec04b03a5a2bb1ed2e51ac5bf851f5ca218641dd5a9e8ab97
  - logs/compile-int-v1.log sha256=3c28b9bd7818da32363334320fa371e2edeb595f390e3b627f1763ce7412c623
  - logs/compile-int-v2.log sha256=2df5afde2f1746691e150745a5283507d6d829a873ef0b6f46289d399e114f17
  - logs/compile-migrationawait.log sha256=2a129c525a93bf80c73d4f2bd4f0ed6f24cca2eec2ca820905b2c41cd22d631b
  - logs/compile-no-metadata.log sha256=099008f16d27fc7e97a2cdc11ad0b67224d45e57a38aa3bdff36020f7ad02ef1
  - logs/compile-sens-call.log sha256=b5d33f3f7a96a1fa278da568a96a32696a788903486497e8abb02355eea4a11f
  - logs/compile-sens-nocall.log sha256=f4ee65fe6477fefb7c99cc87aca67473a4397548633d21fcd507d4a1ee5a4032
  - logs/compile-tampered-metadata.log sha256=7ba6c8c58b5bfce9fe0f30b3b7e45202659129fb70d0df1028e5006c291ec10a
  - logs/compile-u-await-in-return.log sha256=bb67edb7ed8b21d8a08c40c9843cfb3cd34d0151a999b017730f01610d9a9964
  - logs/compile-u-await-non-task.log sha256=e6b393c901c23b5cccac1724ea6e1647c686ad548db493dab39f0f8f0eff97d9
  - logs/compile-u-other-member.log sha256=565fc3d1231787a18d5f7bec5479b73197b62c50e9e7a5b54eac4a2696322e9e
  - logs/compile-u-suspend.log sha256=4ddedaa34b18319d86c8dc66f9e3d17bdf57e0c95d3d723ce65bf377dd8932b4
  - logs/compile-u-suspending-call.log sha256=e9ac8eb5d5fe8f0ba22b42a2070b4ca78709a62e8d73363278304cf46fe9c1a0
  - logs/compile-u-task-as-int.log sha256=594d803b3a2b09b690444c211135a5d9eb2eb75ea3a41d71e329c18f86885a1d
  - logs/compile-u-two-awaits.log sha256=2d223229333d1166ad4400349192bd9413804cb8f6758278c1928633fffeb317
  - logs/compile-u-unknown-call.log sha256=75aa4b62d18acc391bb020f4c8d3268b30eba8f9a21995b3289ec90287baae92
  - logs/env-dotnet-version.log sha256=3af569fd214b0a2eaa6ec877af223d46535f2f46a698cafa8876419d45b94e46
  - logs/env-gcc-version.log sha256=d7a4f8d04b236b642c116ebf28eec60e48ca78e2540a8fa642238ad3a88382d2
  - logs/env-git-branch.log sha256=ef5f9805ae14381a4fe3f4c621f1a025c42e721f22215030cef533dc75f68fbd
  - logs/env-git-head.log sha256=e46bfd48a9ca67cdaf6ae5728780d00b527e1c6f0a7a81200401f13730e81997
  - logs/env-git-status.log sha256=8e3c439c52367a1750d9b911b1d7f7b85fff8e98ebb3c29d96ab63b34cbe2c64
  - logs/env-git-toplevel.log sha256=557c9b87f5dd4d004e75d498b6098305a9f2b1c3957541225187026d889b595d
  - logs/env-llc-version.log sha256=0bbe851f088a38e544bce69e339e753905e0cc82a466734b8816cef7b5ad9c78
  - logs/env-llvm-config-version.log sha256=508959b189212be60aa498d9edc71f23429b92370d6c6842f8b3f7b6d04c3b66
  - logs/env-opt-version.log sha256=3776e59a204707c33129aece90533385049840ed8b3b41170e5b2a2cce654a3d
  - logs/env-python-version.log sha256=9061484394e362b2dc18de58da8028c9cf3abb90252934419f752416bb09867f
  - logs/env-tool-identity.log sha256=30b0f244cf01dde3875d5a40a20bd84da8dc047968287703751bc6b52a87267b
  - logs/first-failed/verify-step65-firstpass.log sha256=4949a8083bdaa8fe3bc4dea8d14dd562b3451d64c5954b3814c5dce0d2206f1d
  - logs/int-summary.log sha256=d1faae4c197bb48d4a36a173807e597f6c08b088c18613151669937730c065f0
  - logs/link-int-v1.log sha256=0d5a849c249fcc9aaf53e356af550ec6d845247adfaac455602e0c9deb8573b9
  - logs/link-int-v2.log sha256=4e6b0f0e9fb286e2807ea5ca0ffe1b497dc30178b5789b3d0871f3b53ea79b1f
  - logs/link-migrationawait.log sha256=e39d36f101d5e415ad2301c2dc7a7f3255eb360e1a694e61fcf07445002c8567
  - logs/link-sens-call.log sha256=2865ee2e6a9df5f5bcbb87487d51bb1e2eebe83c844373e2bed9ea4e8d55df37
  - logs/link-sens-nocall.log sha256=9d342a70a683fed2832ccc9e9ca733738869ac1b5141c68721c9cf44292763a2
  - logs/llc-int-v1.log sha256=7985a16b85289e3721a8ae7ac9994096ce0cba343298fba6d271b17b860f6fce
  - logs/llc-int-v2.log sha256=49647f009148dda4d97336ddef43bd5d60c4c3409b5a2f125fff2c51a27f5e32
  - logs/llc-migrationawait.log sha256=35f398140b29a8f4912706bc48bdca22b2193bfb3209d67d376d5d1f0e20f4a3
  - logs/llc-sens-call.log sha256=8eceae176f0dd1c7fcbb178a2d879e254a109558d0cde1c70f7d32faec40d297
  - logs/llc-sens-nocall.log sha256=e3aca2c030717e98248562b3ccb858b8e8f43eb03e02f72d30979ccc308c756e
  - logs/metadata-blob-compare.log sha256=4a2704aa9bfb416763675f0d8cddb60abc8e975bbc1f07e32a0d9f315fb2c904
  - logs/metadata-inspector-cancel.log sha256=306c0f8339fd8a124a6700f2d752affd8a55b42b57a986c07c460ecefa783c1f
  - logs/metadata-inspector-completed.log sha256=f7a0d56ff3853317471e54af7a4259a9ae490f979f74b869dde9e28b286473e8
  - logs/metadata-inspector-fault.log sha256=06879c509293d9d0a6455158a1444bd4ac0eff24c34d85e51a0586ac93273551
  - logs/metadata-inspector-pending.log sha256=252fa784701095ab961bccf8cd5124b520b76027cd7dc3cd3492c06938d9a82f
  - logs/metadata-inspector-step24.log sha256=a9d965c0b386e57d43faade56ea0dab7635e47a5958d17790248261cc70e08da
  - logs/nm-int-v1.log sha256=22aac53652d51f19bcc7bcdc0bdc88297cafc9fc632b4e992056f2971185ade7
  - logs/nm-int-v2.log sha256=7bcb696fbfcf1eab3a9ec7a7f2a8440e35a5e68a755c6b3721adcaf15e360d70
  - logs/nm-lib-migrationawait.log sha256=94c6cc4d4202bb78cb78465325b77455c4366a7305cc62278f3c39d214b10b27
  - logs/nm-lib-sens-call.log sha256=d5437990810b91e3e5f96777a8a1a0f07ff0b25de56ea7b6a6de557dbd874572
  - logs/nm-lib-sens-nocall.log sha256=4537832e24c6e72564cb65e892d65f90360550b2c686ede6097e913e55d351b4
  - logs/nm-migrationawait.log sha256=a176c34979179e16ec887659387444611eb9c3d7cb26fcf42d403c2ebde20f51
  - logs/nm-sens-call.log sha256=1fe41cd66f87df44a0d67e504347b61a220281456517362e0ea0eda6d2a43aa5
  - logs/nm-sens-nocall.log sha256=b9356dd4f9c400f23f6b5d4621d142254107116fc3d4e12838fba27a0c3247c8
  - logs/objdump-migrationawait.log sha256=8941b0e9a6f3c0e2d1347db09fa62b208c8eae99a6d0b04c7d5d1c72546c251b
  - logs/objdump-sens-call.log sha256=19aad218bc43247d94cee5cc5a9473d738c93e99ff19571fcbcdb851ce1990ae
  - logs/objdump-sens-nocall.log sha256=842749a3b6b33927f000778358313ad3408a737715b096104e0b2e0bdc7b83fa
  - logs/opt-lower-int-v1.log sha256=78e65072c777e8922d92cd68294a6e513e04ac82ff742da760a9cda022e74398
  - logs/opt-lower-int-v2.log sha256=45174848379bcd3c7fc4a84982e1c19a8689f1f45e4a47f536ae1dc7c9199e11
  - logs/opt-lower-migrationawait.log sha256=7b84c766cccd96f1c325d64f8532e69bee8886c0f0bc5cd96320aa2230685606
  - logs/opt-lower-sens-call.log sha256=ac173c77f4ced234f4eda5af61f69b6821998dead76933652d6519c900eb47aa
  - logs/opt-lower-sens-nocall.log sha256=0e4e5265db2776d519e4a0468664e46cd62dcc7551048d021422b3cd335b3535
  - logs/opt-verify-int-v1.log sha256=b7c24b4e9e6d55439202807d5f25e8c5beacd3b7461131f18c427f20adf65f62
  - logs/opt-verify-int-v2.log sha256=e2e195bf5988b496ad28363002b4bdd88a93d95c13663310a7c11590ae8a5de2
  - logs/opt-verify-migrationawait-lowered.log sha256=84f576fa9c9ffa7085532f542f63dccf1afd3cc36e2bf6b82656703148f03637
  - logs/opt-verify-migrationawait-pre.log sha256=ef436f45efd15a9dd23675689e42b4d26e278995412c69fb1d0f3ecad447af6b
  - logs/opt-verify-sens-call-lowered.log sha256=da242af375f299cd79966b93f952fe4b34f0b93c1b5c17585fc1845f3285753a
  - logs/opt-verify-sens-call-pre.log sha256=90af8216ca516dda2b32fbd9bb134bc2bbc7f8c1e25103b06c0655d6d8ceab50
  - logs/opt-verify-sens-nocall-lowered.log sha256=aece2bce4b18c876cda6d11e578806e70dab5b063ced499d163002106b4dffbb
  - logs/opt-verify-sens-nocall-pre.log sha256=0ab29c2fb1bedebe1d69470931ff88aa9bc86b22a9f89290c79c7aa20cf9cdef
  - logs/regression-after-on-cancel.log sha256=ace8e615b032e4136f44054c523cbbd5ef85f883d6e72b671a70d689f948f171
  - logs/regression-after-on-cancelmig.log sha256=966373fe1c8aa7fd9d27bd94a93d8f6a57aa9891d09108d2c312563014ff12a9
  - logs/regression-after-seed7.log sha256=19e01f198062d1d4d84a1ec074c0d77b0f6ff6f29eb8932f7ecf8f6b2ab2a673
  - logs/regression-cancel-001.log sha256=e7a32b17f4955543ce04f3cfcb82f82323d2b9c72d40c11e3c9fcde14b0b6317
  - logs/regression-cancel-on-after.log sha256=b3004105b370ff4cc21d03e96475df0beea185b3817451c81db7a56d68a8cdb9
  - logs/regression-cancel-on-cancelmig.log sha256=1b492765f2b5ae71b6cce070d23a5ad5464b301f147579fe10a946b6b61b8d60
  - logs/regression-cancel-on-fastcompleted.log sha256=052fe834c2d99aff03ec48a7e4851795e150295ed3df4f206d2d94e172e61152
  - logs/regression-cancel-on-fault.log sha256=3123bd3b56815af61a202a8688fc49b41c5e389dc4380a083c52dc11c7583ed3
  - logs/regression-cancel-on-obtain.log sha256=ef2a83c4f8a10a27f9f439552fc3c0c56a65f9abaa6f303fc756463b20e67711
  - logs/regression-cancelmig-001.log sha256=ac8d34c6406157ee42229ade93953cb8d84a583731288cc4017b70e8b2fc65f3
  - logs/regression-cancelmig-on-after.log sha256=5a09ef3d3c77663e31cd4397cec606729c036aa8735f8e9cf032ee308cac577f
  - logs/regression-cancelmig-on-cancel.log sha256=f444f697c143eafebbb94a5b51ebbff854a4acab620b5882a42b240785f26a3f
  - logs/regression-cancelmig-on-fastcompleted.log sha256=1dbde9ce034cfa3c1e8b4083380b05d0f9964549310e57b3fdd63a3f7f98c017
  - logs/regression-cancelmig-on-fault.log sha256=f3c364ff29a98f0992a0e4090e1643c1d9d2fb7b378f71cc1088c36a3602425d
  - logs/regression-cancelmig-on-obtain.log sha256=fb91f0c860120a883b74482d6e26542177a6abc67d3f121149bae7833db473b4
  - logs/regression-cancelmig-seed0.log sha256=1df9f57ddc9161f7080003f6dbc09e837ad09bbf09e5e69bfda0910f6e6694ec
  - logs/regression-cancelmig-summary.log sha256=49f4620810b4f0d4bdbe5fe85ad7caf432dd2b167fe5235b20002c9611826aae
  - logs/regression-fault-on-cancel.log sha256=3e8287e96afa2ccf5376cb41ff390f056b041a99733992cc176056e1da598174
  - logs/regression-fault-on-cancelmig.log sha256=06e2fdf3c617362a4bab02e8e28392fb9e9fcf0a08f0d1e0b681e4a0fb258f30
  - logs/regression-faultreg-seed7.log sha256=9c69584ebeb5046602bdd281607ac8b467d326db9f870e8c06db4e11b1746b00
  - logs/run-after-seed0.log sha256=14059a731b829637c673061a84a55a07b75c206455d0562ae59ae2bc2b9599bb
  - logs/run-after-seed7.log sha256=7ba01bda6d62a428fdfd032a2f7248376faf9c9fc09cf482d978a8ad79551dcf
  - logs/run-cancel-001.log sha256=bce5bb1e00c0024411f08f1b1dab63803ae76cc8e97562478f4add0ad17f7398
  - logs/run-cancel-002.log sha256=10c564f75215626c384eea42c974e700d311828863599d653157b5dd83151a46
  - logs/run-cancel-seed0.log sha256=8f12b94ee8f14fb172185f80a25043a0177b7626c6376a1581673ec2d46c790e
  - logs/run-cancel-seed10.log sha256=a5083d280a0cdeb99882340ed772c47f2e97885e7670d03f4afdca1d1c368966
  - logs/run-cancelmig-001.log sha256=f95c40e017f303bf6c98723365765c29dd826aff89bf610e334bf63284f8700a
  - logs/run-cancelmig-002.log sha256=923d106d2eafa3069c0ee50eb1f5e677357322bbede3c8adeae979103be36316
  - logs/run-cancelmig-seed0.log sha256=a610e1159564dbdfa49948d035f957bf6106196ba4cd68b3e6b029a4254e3dbf
  - logs/run-fastcompleted-001.log sha256=35453ef381b402326068e93dda60ab32f4eb32111c853c1e0388ce79199c0493
  - logs/run-faultreg-seed0.log sha256=9d61c0b46db9afe720c051f83bcb81b0ac45684a121939ebdc920a372c553319
  - logs/run-faultreg-seed7.log sha256=297a1eec78fce912435a809c36f1fbeb637f4efe91c7d079c328dc049db38946
  - logs/run-native-int-v1-01.log sha256=b72b3eb717e0098ee1474cbe599d95e6107f200c6687704c5d49f91eda814ceb
  - logs/run-native-int-v1-02.log sha256=c5c4808b9eefb513fc0ce89ccb1be794664387eed79435d567a14385d3df815e
  - logs/run-native-int-v2-01.log sha256=75755b13411253a74e38c4fed9b8c702683030a8fc0f544848f7c0de17e4b6cf
  - logs/run-native-int-v2-02.log sha256=620d4dcd81fe9b138ff9d1464284501c38ce29e3196d27523f5bb29c776e7fd2
  - logs/run-obtain-001.log sha256=d6b5f7ee3993cc33d1f727dee504eebd563f69d2fccb8e426e7f0172425a61fe
  - logs/run-sens-call.log sha256=80cecd74beadafe039c0507c95c7a5252fc3b005bd1d4509c1e59285a2ebbe66
  - logs/run-sens-nocall.log sha256=091697f3ba02daff55c210ad933ea8767d6404c80e9c31781b119afec28a52da
  - logs/sensitivity-summary.log sha256=6b2ee74179c8c4b0e9638e3d4637c44365c2b805d28becd25c3307f628a635aa
  - logs/task-start-compat-step65.log sha256=f840c37089f590ff1ac12ccc4f84b6df0690731c73eb91b49f4517d031da9c36
  - logs/unsupported-summary.log sha256=26358ea9b27abb90ac48f9942bda0ddb108ae582f3ec68d67584fa342b35047b
  - logs/verify-step65.log sha256=259bd4d79c71ae05e7cc7a3cf848fb0b198413d5273cc1c8ad01d004dfe1fbc5
  - observation-step65.md sha256=63c408641f868742e42297e0a3382002b21b168ce18b68edabf9bd7690b44155
  - open_status65.py sha256=8eb83ce270681bd8a4cb77cd64d4c399ec60d142c72486a613440e77b0b15b88
  - preserve_firstpass65.py sha256=e489b0f26e3ecfccda9aef9ac5dd12ee02602b85542c26030c0b7300cfbfab91
  - run_step65.py sha256=f74496bade22323acd4110d21de1fe56b1d6c64acec52d98d4b4b02c0530abdb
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
  - scaffold65.py sha256=bad38a4a5a18376eb282847f16f755aa2af14ed0335a5418b674851e01692f90
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=3d69b5cee76123a01a2f41fa3249d793a6af6729ea32f4b18107d5e7a28fd522
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/libcancelawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=de2eca8102f368fcb7a3a4d072683de4cf4bc85e6b8e55f4ec398746dbef36cf
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libcancelawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - verify_step65.py sha256=1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84
- Evidence pointers (full logs under evidence root):
  - observation-step65.md — unchanged Step 32 protocol, host cancelmig delta, the pending-on-A -> probe_before -> ack-deferred -> loop-Pending -> cancel-after-ack -> continuation-on-B -> probe_after-distinct-A-alive -> cancel-extract-on-B causal chain, A-stack exclusion and lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (before/inline migration, cancellation/completion races, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-cancelmig-001.log, logs/run-cancelmig-002.log, logs/run-cancelmig-seed0.log — credited traces (TASK_QUERY completed=False -> CORO_PROBE_BEFORE on A -> suspend return -> HOST_YIELD_ACK stage11/stage5 -> HOST_ACK_RETURN deferred -> LOOP_PROGRESS x3 Pending -> HOST_CANCEL_REQUESTING same Task -> HOST_CANCEL_REQUEST_RETURNED Canceled -> CLR_CONTINUATION_ENTER on B antecedent Canceled -> THREAD_A_ALIVE A alive -> stage1/stage6 origin=1 -> CORO_PROBE_AFTER distinct B same frame a_alive=1 -> TASK_CANCEL_EXTRACT on B code 32031 -> stage2/3 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=cancelmig origin=1 cancelMig=1).
  - logs/run-cancel-*.log — accepted Step 32 cancel regressions on the same library (no migration credit; rejected under cancelmig).
  - logs/run-faultreg-*.log — fault regressions (31031, outcomeKind=2; no cancel credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, outcomeKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/cancelmig-summary.log — all cancelmig/cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-cancelmig-summary.log + cancelmig_predicate65.py — same-executable predicate receipts (5 accept / 14 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 182/183 (sole preservation-check failure); runner first pass exit 0 (no first-failed-runner snapshot needed); candidate changes between verifier passes recorded in observation §6.
  - logs/verify-step65.log — 183/183 PASS; logs/compat-step65.log, logs/task-start-compat-step65.log — backward-compatible PASS.
  - do-report-step65.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 65 candidate at N=65/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible after scenario — the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop while loop progress is observed while the Task is pending; only after confirmed yield the same Task transitions to terminal Canceled, and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one canceled outcome. Compiler `compiler/kolt_cancel_native.py` (sha256 `0fafaa4d…f232`) and bridge `bridge/bridge.c` (sha256 `0cca1b9f…0100`) are byte-identical to the accepted Step 32 artifacts (single synchronized claim with outcome/ack flags, cancel branch before fault branch and before result extraction, Step-29 in-coroutine probes; pre-lowering IR and library byte-identical to Step 32, lowered IR differs only in the ModuleID path comment). No new fixture: cancelmig reuses the accepted Step 32 cancel fixture surface (`fixture-cancel/Reader.cs` sha256 `c8514fb5…9deb5`, TCS with RunContinuationsAsynchronously + CancellationTokenSource registered `TrySetCanceled(cts.Token)`, `RequestCancelPending()` code 32031) on the existing CancelHost binary. The product delta is only the host (`host/Program.cs`, sha256 `205ccfc9…4ded`) mode `cancelmig` on the cancel ack-first path, plus `_cancelExtractOsTid` recorded in the cancel-code callback and `cancelMig`/`cancelExtractOsTid` RESULT fields; the proof delta is `cancelmig_predicate65.py` (sha256 `82dc4e9d…511b`), which — unlike the Step 32 predicate — requires distinct in-coroutine TIDs on the cancellation path and rejects the original Step 32 cancel traces under cancelmig.
- CANCEL-MIGRATION-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, the pending branch — not the completed fast path, where the fastcompleted control shows bridgeRegister=0/claim=0 and no probes), suspends and returns control to the loop (parentDone=0 at yield). The native caller then confirms the yield (`HOST_YIELD_ACK` -> stage11 -> stage5 deferred -> `HOST_ACK_RETURN ack_result=-2147483647 acked=1 outcome=0 claim=0`: outcome held, no claim/resume yet, stage4 absent), the loop progresses on A while Pending (3x `LOOP_PROGRESS taskState=Pending tokenDone=0 claim=0 bridgeRelease=0`), and only then the fixture cancels that SAME Task (`HOST_CANCEL_REQUESTING taskStatusBefore=WaitingForActivation bridgeReleaseBefore=0` -> `HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled acked=1 outcome=0 claim=0`, same handle). Source, generated IR (probe_before immediately before `coro.suspend`; single is_completed query) and runtime events link pending Task, suspension, loop progress, acknowledgement and the actual terminal Canceled, distinguishing this from the completed path (no suspend/outcome-held window), from cancelling only a continuation or closing the native operation without cancelling the Task (the predicate requires terminal Canceled of the same Task in the gate, the CLR continuation antecedent and the extract), and from a substituted native status (the outcome is bound to the Task's observed `Status=Canceled`/`IsCanceled=True` by the extract marker and RESULT fields, not asserted by the host alone).
- CANCEL-MIGRATION-2 evidence: actual OS TIDs are recorded inside the SAME generated coroutine immediately before the await (`CORO_PROBE_BEFORE … tid=<A> seq=1 match_a=1`, emitted by the bridge probe called from the generated initial segment) and at entry to its resumed continuation on the cancellation path (`CORO_PROBE_AFTER … tid=<B> seq=1 a_tid=<A> a_alive=1 distinct=1`, emitted by the bridge probe called first in the generated resume segment, before the `kolt_clr_task_is_canceled` query — both placements IR-verified). TIDs differ (example seed7 run1: A=1605461, B=1605462), coroutine identity matches (same token, same tokenChild/childframe across both probes, `CORO_PROBE_AFTER_OBSERVED tokenChildNow` still equal, seqs 1/1), and A is alive during the resume on B by two independent observations bound in the traces: the bridge /proc check at probe_after (`a_alive=1 procPath=/proc/<pid>/task/<A>`) and the managed `Thread.IsAlive` at continuation enter (`THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True aOsTid=<A> continuationOsTid=<B>`). Resume goes directly through the CLR continuation -> native C ABI trampoline with the opaque token (`CLR_CONTINUATION_ENTER antecedentStatus=Canceled` same token on B -> stage1 -> single claim stage6 origin=1 osTid=B -> resume); the managed continuation osTid, stage6 osTid and cancelExtractOsTid are bound EQUAL to the in-coroutine probe_after TID by host Expect, predicate and verifier, but they do not substitute for it — a trace whose continuation ran on A, or whose probe_after equals A, is rejected under cancelmig, and a callback on B with resume on A does not count.
- CANCEL-MIGRATION-3 evidence: the continuation on B handles the cancellation of the SAME Task. The resumed segment branches on `kolt_clr_task_is_canceled` before the fault query and before any result extraction and extracts the terminal Canceled state exactly once on B (`TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031 osTid=<B>`, handle/taskId equal to the continuation's, after `CORO_PROBE_AFTER`); the native caller receives exactly one terminal canceled outcome (`RESULT=OK mode=cancelmig result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 cancelMig=1 cancelExtractOsTid=<B>`, continuation trampoline_result=-987654322, cancelExtracts=1, resultExtracts=0/bridgeResult=0, faultExtracts=0) — distinct from fault (`-987654321`/kind 2/code 31031, preserved as the faultreg regression on the same library) and from success (not seed+35; the accepted `7 + 35 = 42` after-regression on the same library is preserved separately) — with no managed exception unwinding through the C ABI (cancel-code callback reads Status/IsCanceled only and never throws; an error in the managed host instead of the resume, or a single nonzero exit code, does not satisfy the predicate, which requires the full marker chain through RESULT/signal).
- CANCEL-MIGRATION-4 evidence: frame ownership transfer is synchronized — exactly one stage6 claim and one resume (claim/resume_count stay 1 through the live reprobe, which is refused at stage9), no concurrent destroy in the checked ordering; Task handle, token and frame remain valid through last use (handle rooted until the single generated release in the cancel branch on B, second host probe ret=0/Missing; the cancellation request itself releases nothing — bridgeRelease=0 before the gate and the first `BRIDGE_ENTER op=release` strictly after `TASK_CANCEL_EXTRACT`; token in the bridge live registry from create through ack/claim/reprobe until host release after destroys on A, tokenRelease=1/0; frame destroyed exactly once on A after the done signal, repeats guarded; retired token refused by the bridge registry without dereference, stage10 x2 INT_MIN, retiredClaim=1 unchanged). A-stack references are excluded/protected as recorded in observation §3: values live across suspend (seed, task handle) are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (the ack entry touches only bridge-owned token flags and defers at stage5 without resuming when outcome is unset; A then runs loop work and the cancellation gate through the rooted handle and blocks on the done event); B accesses the frame only after winning the single seq_cst claim (both-flags store/fence/load + one cmpxchg); A resumes touching token/frame and all loop-affine cleanup (destroys, token release, retired probes) only after the B trampoline return signals done — loop-affine work stays on the loop owner. The direct path has no libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler (continuation delivery is the CLR async scheduling of the RCA task to the thread pool, then the direct trampoline call).
- NOT proven and not to be credited: migration in `before`/`inline` orderings; cancellation/completion races; concurrent ABA/token-pointer reuse; cleanup under forced GC; new containment guarantees; other diagnostic accessors; races of release/destroy beyond the exercised ack->cancel ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A + thread-pool continuation B, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify65.py 183/183 PASS exit 0 over saved artifacts (runner first pass exit 0 failures=[]; regression-summary filename renamed by the runner adapt replace-all and corrected in the verifier before its first run, candidate traces unchanged; verifier first pass 182/183 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass65.py, candidate traces/host/fixture/IR unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step65.log` sha256 `bb1ba8d238f3c1c4c78b5296cfd9cf6f194e04f2c24cbbe47ae09d19aaa91f27`, binds `source_sha256=0f8296315b5c41df79bc0399b8ba7ae16b0054bdb653c45312db931187db0df5` with cp/cmp exit 0) and is therefore not a packet pin. Unlike step 64 there are no stale packet pins: `freeze_status65.py`/`copy_checkpoint_freeze65.py` were final before the packet was built, and all packet pins were verified live at packaging (`make_ready65.py` holds on any mismatch). This receipt's own builder `make_ready65.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
