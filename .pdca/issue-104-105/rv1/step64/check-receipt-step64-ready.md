# CHECK receipt — Step 64 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; the two disclosed stale bookkeeping-script pins are explained in Ready scope). Counters N=64/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-64 freeze checkpoint pair (N=64/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c3da97c0e62a4c5c7c7a01c6e953bffac1fd6d8ef21908cbd1d18bbe75e4a627 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3129737/3129737; mtimes 2026-12-28 09:55:17 +0500 / 09:55:17 +0500.
- Git: ahead 33 (steps 31–63 local commits, not pushed); only status file modified-uncommitted; no step-64 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c3da97c0…e4a627, superseding 844476e0… pair.

Proceed with independent CHECK of the frozen step-64 candidate (fault-path migration: the same Task became Faulted only after yield confirmation; distinct OS TIDs recorded inside the same coroutine on A and B with A alive; the fault was extracted exactly once on B; executor checks 224/224 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 64 boundary (complete, verbatim)

# PLAN — открыть шаг 64: подтвердить A→B для fault после yield

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 63 закрыт (`N=63/r=1/n=1/3`), чистый HEAD `0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816`. Принят inline-fault с доставкой после yield, не миграция. Шаг 31 отдельно подтвердил настоящий fault после yield, а шаг 29 — A→B для успешного completion с `7 + 35 = 42`. Ни одно из этих свидетельств не подтверждает перенос fault-пути.

## Результат и приёмка шага 64

**Один воспроизводимый сценарий `after`:** сгенерированная из Kolt корутина приостанавливается на A, тот же CLR Task переходит в `Faulted` после подтверждения yield, а та же корутина возобновляется на отличном OS-потоке B, пока A жив. Нативный вызывающий получает один fault.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-FAULT-MIGRATION-1` — из `105-P1..2`, `105-E1..2`, с условиями `105-M1`, `105-D3` | Фактический Kolt `await` на A получает реальный pending `Task<int>`, приостанавливается и возвращает управление loop. Fixture удерживает fault до подтверждения нативным вызывающим, что корутина уступила управление. Затем **тот же Task** переходит в `Faulted`. | Исходник, generated IR и события запуска связывают pending Task, suspension, прогресс loop, acknowledgement и фактический fault. Это отличает сценарий от completed path, ранней публикации или подставленного native-статуса. |
| `105-FAULT-MIGRATION-2` — из `105-M1`, `105-D1`, `105-D3` | Фактические OS TIDs записаны **внутри той же сгенерированной корутины** непосредственно до `await` и при входе в её возобновлённое продолжение на fault-пути. TIDs различны, coroutine ID и frame совпадают, A жив во время resume на B. Resume идёт напрямую через CLR continuation → native C ABI trampoline с opaque token. | Наблюдения во время исполнения связывают идентичность frame, оба TID и жизнь A с фактическим входом в продолжение. TID managed callback, trampoline или внешнего caller не заменяет внутрикоровутинное доказательство. |
| `105-FAULT-MIGRATION-3` — из `105-P3`, `105-E2` | Продолжение на B обрабатывает fault **того же Task**. Нативный вызывающий получает ровно один терминальный fault без success, cancellation или managed unwinding через C ABI. | События связывают исключение Task, переданный исход, выполнение сгенерированной ветви отказа и результат вызывающего. Ошибка в managed host вместо возобновления или один ненулевой exit code не засчитываются. |
| `105-FAULT-MIGRATION-4` — из `105-M2`, `105-P3..4`, `105-D2` | Передача владения frame синхронизирована: один claim и resume, без concurrent destroy. Task handle, token и frame остаются действительными до последнего использования; cleanup однократен. Указано, как исключены или защищены ссылки в стек A, а loop-affine работа остаётся на владельце loop. | События claim, использования и освобождения привязаны к той же операции и обеим сторонам передачи. Команды, версии, target и exit codes позволяют воспроизвести именно этот порядок. |

DO выбирает организацию A и B, CHECK — доказательство. Сохраняется прямой путь без libuv wakeup, polling, синхронного ожидания, выделенного ожидающего потока или Kolt scheduler. Этот результат **не заменяет** принятую success-проверку `7 + 35 = 42` и не требует миграции при каждом await.

Не засчитывать миграцию в `before`/`inline`, отмену на B, другие диагностические accessor, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=63 → N=64` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 64 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready64.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2.

## Cycle brief

mode: candidate

- Packet kind: Step 64 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 64): .pdca/issue-104-105/rv1/step64/.
- Counters (from status): N=64, r=1, n=1/3; contract rv1. Step 63 closed N=63/r=1/n=1/3 @0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816 preserved (accepted inline-fault scope only — inline delivery after yield with throwing Message read under protection, native received exactly one fault after one claim/resume, cleanup exactly once, verify 183/183; Step 63 confirmed inline-fault delivery after yield, not migration; Step 31 separately confirmed a real fault after yield and Step 29 A->B for successful completion with 7 + 35 = 42, neither confirms fault-path transfer; #105 whole NOT accepted, campaign not done); outgoing Step 63 writer ses_d4510a62affeLNiIN1fpKCd5qn idle/manual, no live handles. Step 64 opened by fresh sole writer ses_d450434ffffe5coUOUilZrY2Om against primary-attested boundary pair sha256 844476e0f1d4e1d93eb0d1aa1bf171504b2ce6cb5ec90943147b269d3d68757e (cmp exit 0, 3099068/3099068; mtimes 2026-12-28 09:49:18 +0500 / 09:49:23 +0500; superseding ee701919 pair). Defect history for Step 64: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed/ (runner first pass exit 0 failures=[]; adapt_runner64 anchor assert stopped before any candidate write, anchor fixed in the adapt script only; verifier first pass 223/224 — sole failure its own first-pass preservation check, snapshot logs/first-failed/verify-step64-firstpass.log kept verbatim via preserve_firstpass64.py, candidate traces/host/fixture/IR unchanged between verifier passes); campaign history preserved (accepted inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31/61/62/63 pins).
- Form/scope: pdca-incremental campaign, Step 64 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible after scenario: the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop; the fixture holds the fault until the native caller confirms the yield, then the same Task transitions to Faulted and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one fault. Actual OS TIDs are recorded inside the same generated coroutine immediately before await (probe_before) and at entry to its resumed continuation on the fault path (probe_after); TIDs distinct, coroutine ID/frame/token match, A alive during resume on B; resume goes directly through the CLR continuation -> native C ABI trampoline with opaque token (managed callback/trampoline/external caller TIDs do not substitute for the in-coroutine proof); the continuation on B handles the fault of the same Task (no success, cancellation, or managed unwinding through the C ABI); frame ownership transfer is synchronized (one claim, one resume, no concurrent destroy), Task handle/token/frame valid through last use, cleanup exactly once, A-stack references excluded or protected as stated in observation §3, loop-affine work stays on the loop owner. Direct path without libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler. This result does not replace the accepted success check 7 + 35 = 42 and does not require migration at every await. Credited only for this scenario: no claim for migration in before/inline, cancellation on B, other diagnostic accessors, concurrent ABA, or cleanup under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-FAULT-MIGRATION-1 from 105-P1..2/105-E1..2 with 105-M1/105-D3; 105-FAULT-MIGRATION-2 from 105-M1/105-D1/105-D3; 105-FAULT-MIGRATION-3 from 105-P3/105-E2; 105-FAULT-MIGRATION-4 from 105-M2/105-P3..4/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 31/61/62/63: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Steps 31/61/62/63; library build/libfaultawait.so sha256 e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1 identical to Steps 61/62/63); single cmpxchg claim point with outcome/ack flags, fault/success branches, stage4/stage5 deferred traces, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_faulted query (verifier IR checks). No new fixture: faultmig reuses the accepted plain-fault fixture surface (fixture-faultdiag Reader.cs sha256 92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a, TCS with RunContinuationsAsynchronously, FaultPending() 31031) on the existing FaultHost binary. Host `host/Program.cs` sha256 924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5 (derived from the accepted Step 63 host by adapt_host64.py) adds only: mode faultmig on the plain-fault ack-first path (faultMode includes faultMig), _faultExtractOsTid recorded in the fault-code callback, an explicit faultmig probe_after Expect (distinct B + extraction thread == probe_after), and faultMig/faultExtractOsTid RESULT fields; all other modes unchanged. Context7 consulted before coding (/dotnet/runtime: TCS with RunContinuationsAsynchronously never runs continuations inline on the completing thread (canInlineContinuations=false), continuations scheduled asynchronously; ContinueWithCore with TaskScheduler.Default schedules on the thread pool); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield), HOST_YIELD_OBSERVED taskState=Pending outcome=0 acked=0 claim=0 at yield. (3) Migration interval (3 faultmig runs exit 0): HOST_YIELD_ACK -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0 -> 3 LOOP_PROGRESS dispatches while Pending -> HOST_FAULTING_GATE -> HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1 outcome=0 claim=0 (SAME handle) -> CLR_CONTINUATION_ENTER antecedentStatus=Faulted on distinct B (same token) -> THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True (aOsTid=A, continuationOsTid=B) -> stage1/stage6 claim origin=1 on B (single claim/resume) -> CORO_PROBE_AFTER tid=B != A, distinct=1, a_alive=1 (/proc check of A), same token/childframe/seq=1 (TID recorded inside the SAME generated coroutine at resume-segment entry; managed callback/trampoline/caller TIDs are bound to it by the predicate/verifier but do not substitute for it) -> TASK_FAULT_EXTRACT exactly once on B (status=Faulted, System.InvalidOperationException kolt-step31-fixture-fault, code 31031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, faultExtracts=1) -> handle release once in the fault branch -> stage2/3 -> continuation trampoline result=-987654321 -> RESULT=OK mode=faultmig result=-987654321 faultKind=2 faultCode=31031 origin=1 faultMig=1 faultExtractOsTid=B, stderr empty. Example run1: A=1580390 -> B=1580407. This distinguishes faultmig (ack deferred stage5, loop Pending, fault after ack, B resume with distinct in-coroutine TIDs) from completed fast path (no suspend/probes), from inline (registration-internal fault, stage4, origin=2, same-thread), from before (fault before ack, stage4, origin=2), and from after-success (distinct TIDs but faultKind=0/result=seed+35); an error in the managed host instead of the resume, or a single nonzero exit code, does not count (predicate requires the full marker chain and RESULT=OK). (4) Lifetimes (105-FAULT-MIGRATION-4): values live across suspend are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (ack touches only bridge-owned token flags and returns deferred without resuming; between ack and fault gate A runs loop work and the fault gate through the rooted handle, then blocks on the done event); the single cmpxchg claim winner on B (seq_cst both flags) is the only frame access on B; A touches token/frame again only after the B trampoline return signals the done event, and all loop-affine cleanup (destroy child/parent exactly once, token release 1/0, retired probes stage10 x2 INT_MIN) runs on loop owner A; Task handle rooted until the single generated release in the fault branch on B (second host probe ret=0/Missing); token valid in the bridge live registry through last use (ack, claim, reprobe stage9 refused with claim/resume_count unchanged at 1); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); no repeated resume/concurrent destroy in the checked ordering. (5) Controls earn no migration credit: faultinline regression (Step 63 inline ordering, origin=2, same-thread A, 31061), faultbefore regression (Step 62 before ordering, origin=2, 31061), faultdiag regression (Step 61 after ordering distinct TIDs but code 31061/mode binding), plain fault regression (31031 without faultmig fields), after success 42/35 (faultKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: faultmig_predicate64.py sha256 c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98 accepts faultmig traces only under mode=faultmig with the distinct-TID migration binding, faultinline only under faultinline, faultbefore only under faultbefore, faultdiag only under faultdiag, plain fault only under fault, after only under after; all cross-mode traces (incl. faultmig rejecting same-thread inline/before fault traces) and control traces rejected (8 accept / 31 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/fault host binary, call body (faultmig) invocations=1 result=-987654321 faultKind=2 faultCode=31031 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/56/61/62/63 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 0 failures=[]; adapt_runner64 anchor assert stopped before any candidate write (anchor fixed in adapt script only); verifier first pass 223/224 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step64-firstpass.log via preserve_firstpass64.py), candidate traces/host/fixture/IR unchanged between verifier passes; final verify 224/224 PASS (logs/verify-step64.log; verifier sha256 ddb187d7271dfad8e3df55bb166fa5f16f020fda7964566d0eec5441b5fcf157), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d450434ffffe5coUOUilZrY2Om. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat64.py sha256=3293aa329b9a4d3600dfe4a62599a9d524fa4b691e5015cff9ce23bd295441e5
  - adapt_host64.py sha256=8e3709d3d8685b0dfb1337001fc1a96ef1edb32f7e3ad9e190d43c9a3b2f884b
  - adapt_predicate64.py sha256=59a48a6802c6ec7b7a2d7332444680b618fb501c88b1e1937c37cc69fa0ca4ef
  - adapt_runner64.py sha256=ae2b0f702892e4c40e680d7fcb17497dfac48bda4cca0f4647616ebd337e855b
  - adapt_verify64.py sha256=af92ec549e181498359f475f059c9114e4b309e2b740ca1102853210d496f7f5
  - bridge/bridge.c sha256=e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5
  - build/faultawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=ef6cc1b997efadc2237792a389ca3d9ce477f1d271ed3a6c2cc87aec7563dd23
  - build/int-v1.ll sha256=8299938ae73d7faadf5e48551e2f675d0d8fbf39cfc6b459bc2f2bcc7ff9d8bc
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=b49f8a7d834b17eeda0081438ef5a5dca73b609fddd0f261d0d5e76dbf2d44cd
  - build/int-v2.ll sha256=e94599610bfade8223620550b5e4e000e64c26f40bfa3757b35eeb3e13e343c2
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libfaultawait.so sha256=e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=0f2e3af56d20b746517f41bd931349c459da398ce2aa5a8d7dc574e4e44f98aa
  - build/migrationawait.ll sha256=5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad
  - build/migrationawait.o sha256=da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet64.py sha256=af116694d418149e4da4aafb6002d07ca6fd8e8991823a3280272b094aec3cf4
  - collect_compat64.py sha256=a2c5b39cc68da60c07479a9faf55e109536cf0ba32cfa37bca8e952c16373d03
  - compiler/kolt_fault_native.py sha256=0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0
  - copy_checkpoint_freeze64.py sha256=f08626f3e730ca945ca72c7b8a1478cd803e53e8d8545a9ce0319cf040ac00e0
  - do-report-step64.md sha256=fe3391f013b5b8c36bdcbab5a94cfeb1df2c4eafd2f3541271e05e3d1a8885d4
  - extract_anchors64.py sha256=6ada77693916f3a9ed0a86cba1b457750aba078eb9f1988af0383ae056186407
  - extract_anchors64b.py sha256=69b1b195141f3a0ad72367363fe52d7d18adc416ed99035821b8de28f9856028
  - faultmig_predicate64.py sha256=c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-faultdiag/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-faultdiag/Reader.cs sha256=92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a
  - fixture-faultinline/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-faultinline/Reader.cs sha256=bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status64.py sha256=44d51520a8e2ff4c050200882fd84283a3571e9d4109b1f7672b96460d17c043
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=3ef93dd368372a26ed456d8863a61f679bf3ad62787e4456613ba6275bfa9b71
  - host-inline/FaultInlineHost.csproj sha256=0b1ecd2a58de0ca4f25eacb7310224d72308358c801860fedf8b23a3a85c16e0
  - host/Program.cs sha256=924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step64Inspector.csproj sha256=e41c258723e706d7b9edc27068ccc4a11885a73ed6d58ad75794c8ee9826a557
  - logs/artifact-manifest.log sha256=4a657369b730aee2594c45d833b1a549742a622cbb8b071adc5fc672fbea9270
  - logs/build-fixture-completed.log sha256=6e1c90bc3241105f92ba8fb936015cf779e4d935a576be9c919771ca904517d4
  - logs/build-fixture-faultdiag.log sha256=abffd5c05e7dc9ba56a8e87a99f2d2a2bb3f52b448369d22930227bd446f7579
  - logs/build-fixture-faultinline.log sha256=b3831dd34e095d640b1f4df8f14f5e7e58734dfc570ad392dfe4060086ee3005
  - logs/build-fixture-pending.log sha256=e12e2d02e6dcfc333e1a17b04b4b7def81e397697efa8168774aee41a287606e
  - logs/build-host-completed.log sha256=3f4f52a0409bcb857988029a22634e62b0e8ee10e8330c5f5c34a0223bb25a76
  - logs/build-host-fault.log sha256=d806a09587fb45dab981e78d81e13de38773b58dd67e320288e1e12e2d1e1d46
  - logs/build-host-inline.log sha256=359fa28219d8b35bc086cec1417794836447a030a4eb240fa0256ef6fdff1945
  - logs/build-inspector.log sha256=e269ef4561be2d459096e557b3cede5d08524a975b4e97e39ccba673413b891f
  - logs/compat-step64.log sha256=f4e2635c84eb44db0becbac8580fa4f6fd302aa4a3abe602de666e57b6b0de57
  - logs/compile-int-v1.log sha256=43826aae548d1908e34e3d1bfc322ded6dee8ac97c64e4fe48a61327c8283e0e
  - logs/compile-int-v2.log sha256=e1570e858b49e220d061fce999dce558aa26cdcffc00db8643c8afdafcfe08d2
  - logs/compile-migrationawait.log sha256=e57e8cb931256a7eeb01b1ba67266f7d905a66f14e6da39bf31c7cf26753592b
  - logs/compile-no-metadata.log sha256=5ea0e0283b74da8db9da53112684db27c39473dcb40c64dd09e3687e05860ac7
  - logs/compile-sens-call.log sha256=df2d663f7669ce6b3a6f225365ff6004427f14c65803e63326a369ac8cf6463f
  - logs/compile-sens-nocall.log sha256=a961f06a98f4092b2ba99cc1a5e6dd98bf2a8e8c8691747ea5a2e39efba3ba34
  - logs/compile-tampered-metadata.log sha256=75cd99eb7968253bd7af0daf5b3d5f63305090e49d68bfb6a90929747462a12d
  - logs/compile-u-await-in-return.log sha256=36b7d0950b86b355bf3bdc5927af92b047d57247aacde0688229810557990d6b
  - logs/compile-u-await-non-task.log sha256=4a15674ca86719154ac8b74a9d3c81a603c4c5a948ffbb25233fc0eb4b332ca1
  - logs/compile-u-other-member.log sha256=4c1beaf89af451ba194ec7f8ea633752099548204631356361342c424616f1d0
  - logs/compile-u-suspend.log sha256=f24cdfc3cfc862913a104fd88931f31624fcc2b46761928bcb48c4165d0e9484
  - logs/compile-u-suspending-call.log sha256=fd8101e1b62d195a0c9c347d3f40f100523455a0103c58f3aa9e3d5f39ac2756
  - logs/compile-u-task-as-int.log sha256=6429836a6cf8e3d9b26b5fc6114ea96b02586050b95f83c89d3f097f8d82fbfe
  - logs/compile-u-two-awaits.log sha256=143de583eaacd4c17c4733966e03e4676d828297514da17f614c1a8520b1f752
  - logs/compile-u-unknown-call.log sha256=4e416413231817e7d092b76de17badd08c48e8ca3227c5995997aad1a8b35e3b
  - logs/env-dotnet-version.log sha256=3373b085870d72b5988b6a2c1952d36c85b89e75ae149538b6ea7ce58d6419ac
  - logs/env-gcc-version.log sha256=f324ce0b0464c4f88a4feda5e03b3d4dbeaeb92b005b69e6e9fc24392005e29d
  - logs/env-git-branch.log sha256=ae96b22ef925219ce5fbb782dde04ec94048c64f4216a83a77cac461ce067fba
  - logs/env-git-head.log sha256=85015ad10cf763abce2e2c3ad393b3524e5e9df603c1d85a32c3b26bcdeb7847
  - logs/env-git-status.log sha256=8422ba0c9ab58444eef78be7074ed5122ff30257633345e9233280779a8d5c24
  - logs/env-git-toplevel.log sha256=7b07954dddd27609d7cf235385b33f71d2eeb9ad708b8f6f59059833327e0f8f
  - logs/env-llc-version.log sha256=bc874fc1df36684327f56b6042489aea56dc64484afa21f5f83eb46fb2fbad56
  - logs/env-llvm-config-version.log sha256=ec0f1d1bc304a2fdc2c3fe366e24c1d44ab43af4a281d25763c7fc32a9af5fbe
  - logs/env-opt-version.log sha256=87d30bcb869a86bf956491dc649221bbb7ffe009f6ff94368cbfdee5f6b362f6
  - logs/env-python-version.log sha256=4d87374ac37a22973a81bf75f6ea4357444afd91770de3c4460ad76faa1cd2ea
  - logs/env-tool-identity.log sha256=6a8862ae996669e7d33a0cd2d2e2d9f80bc331adc44ddf2b1df619efd55487f7
  - logs/fault-summary.log sha256=4aa8e1b58e44fb7e65ea9727c2785d0d276192f0adede6f518bf737103fe386a
  - logs/first-failed/verify-step64-firstpass.log sha256=903f86d6c16dbb8e450d05de3504ff8210d215467a4fb1deb38b5a88ac7e14e5
  - logs/int-summary.log sha256=a192e97a98bddb7aef874cdf039eed925e003c04c71f04b81b8ec76ae885dbb9
  - logs/link-int-v1.log sha256=98a7d8af87f54914ecb4233886c40eea418916400eb00cab7e6ca58f7a24bdf2
  - logs/link-int-v2.log sha256=0e376b39a50ad3ca8cea4c4fc9c4677073b8becd56f8b7aeb56f827cb265e2ed
  - logs/link-migrationawait.log sha256=8fa0cd73b45e1e5bf7bb6dccb6b180553c4bdc09d101eebd0eb66a0f1b6ab39e
  - logs/link-sens-call.log sha256=05cf558bbed577b1e12331e2da6f4dca43e204654e09990a943b10ae432073d7
  - logs/link-sens-nocall.log sha256=f045d180975a5a97e5b0d9ce9e5a218a5d7dcbda0cf53a7090289f1727617af1
  - logs/llc-int-v1.log sha256=e22ccbe4bce93d97ef56e22390cde731e2c0f0b226fa84d180dfc7771246533f
  - logs/llc-int-v2.log sha256=51572473e1439979dfe3321ffa471265d56d91c6a10e501898c003c6eba75fba
  - logs/llc-migrationawait.log sha256=51b583dadd4f72eb1d95acd5142e71212fdb935da572359867ce7ff24e3ba755
  - logs/llc-sens-call.log sha256=0cd90d8eab99c599d8d4218f2bb56eb09be1108047a3e4e80bdd6259ba14cd27
  - logs/llc-sens-nocall.log sha256=fdd5dcec0b834d50ffdc03a347ae83edff7a503ad278d02df5f21a3e8387d213
  - logs/metadata-blob-compare.log sha256=dc3e8f0c432bbd78fbe347cb84b831a18a0fb6d61486765ed5be2e8196c60a88
  - logs/metadata-inspector-completed.log sha256=beaf941a858e209c9c76a0673023f1de22515199d963f13ea7ce0f815afa7408
  - logs/metadata-inspector-faultdiag.log sha256=0bf0f6574fdf0c2992cebac8464e0a85d0d12ebb40489bc2bd51a89939de0438
  - logs/metadata-inspector-faultinline.log sha256=7f14790ac81d00fac8b7484b52cc9d0b782a33a6ea744f049288fb2ae49ef769
  - logs/metadata-inspector-pending.log sha256=f49bc66252170be318e928069a4167e2ca05c0f612544aea242979b9a169da3e
  - logs/metadata-inspector-step24.log sha256=64d9df4e11b6fa68fc3b4e93980db4c00383fc7777a28fc7c3966c0af8ab256b
  - logs/nm-int-v1.log sha256=7280debc02e6dfd26b25424643b78b3d49cba5359f426f375d4e8b12a090098e
  - logs/nm-int-v2.log sha256=3e2b4a5e78587770da3300d7f5d4c13ef9d717c51c0f5eec678e2634e870d6fc
  - logs/nm-lib-migrationawait.log sha256=ff559afe50514794c15b7fbead52ee3dae914614c70497040cf8964f0874be6c
  - logs/nm-lib-sens-call.log sha256=fc37119cac4a11ce95473d65ae7737d33ea177394e5fe36c2d104f8cabfe065a
  - logs/nm-lib-sens-nocall.log sha256=1b669b68de01e381752918e43faec815fa38aaa48f1a44de3e379de2de388bb6
  - logs/nm-migrationawait.log sha256=23a7cac980f6ec09998d71c8d05f414e8fee99ea77e1b1fc7dd63c80a5b35e6a
  - logs/nm-sens-call.log sha256=89809d67e1b33912ffea8d3cbef19d6b905491d461027f063916e32209b9900e
  - logs/nm-sens-nocall.log sha256=17bdd4306adb0bb9a4b9a9094b330c73b41813d1a55130c4dc398ef465c84a00
  - logs/objdump-migrationawait.log sha256=51f083c3847db50afd42c58158343310fd22658cb16dc89094ec68b7ea2d14f8
  - logs/objdump-sens-call.log sha256=7ffc29789b4d71293e6877345e73d8acdc51191e5f45ed178c31bccd738f5c9c
  - logs/objdump-sens-nocall.log sha256=8739390442cdd502b1ebc0b1b4c0b07d6ae46c4f28c41615de16ae4d3a5ca0e8
  - logs/opt-lower-int-v1.log sha256=50a62c06711265b2e307971aa9a88d8d01f0ecf7f6b28542849798ddc5a991b6
  - logs/opt-lower-int-v2.log sha256=302e6fee577152b1a9ff25eb29c3a8e9623ecc86e744d88ac3c11eca9812f6ac
  - logs/opt-lower-migrationawait.log sha256=b52d172f6a5de4eb50071d2b00b4c0a5e1f07a57a979f9336a2b306952db9079
  - logs/opt-lower-sens-call.log sha256=793d71b5957d9a88137ea6e7bccb44de69fd0f0f0c29c030cff30676a960d138
  - logs/opt-lower-sens-nocall.log sha256=fa81e767be822231b4c7c200de246ea65f89284549f383698f3d19322489869a
  - logs/opt-verify-int-v1.log sha256=3ccf3d1b9e8c30ee7ec184a54848c1d2ff1cc665cf0704df0f02c011e7d131e7
  - logs/opt-verify-int-v2.log sha256=f606ee610a1ab67d7f84282f217d3570c27464f31080e3a0ed348024e7b7342c
  - logs/opt-verify-migrationawait-lowered.log sha256=9879cf0b7a5761e70a82c8a681be0f106382908fc97eb073a23900a545fd4f92
  - logs/opt-verify-migrationawait-pre.log sha256=3e3581e94b8192e664c32945357c6fd50f86cee28fbc23906ba9453f17b67711
  - logs/opt-verify-sens-call-lowered.log sha256=1402ba29804145e43272aa0a9163916acd5ed7a142f3666fd643bd5afcbd5a00
  - logs/opt-verify-sens-call-pre.log sha256=89ad294525d8b3ed79bf0ff7cd21bab4fcf0792cda0b8b4de6b99a23aa630c76
  - logs/opt-verify-sens-nocall-lowered.log sha256=b7c17387e73743a6ce861c9d26a34eb2b8e2ad5bbd82866f621379c5f75eec22
  - logs/opt-verify-sens-nocall-pre.log sha256=6efa5d3408484586e2f141d814794c1aa95032f6703a42c89f53103878b3f93d
  - logs/regression-after-on-faultdiag.log sha256=44e35e95d1a321e4e004768a84bf05aead4bfc40aca4e996edf01ad460d457ea
  - logs/regression-after-on-faultinline.log sha256=ad057107a5cd89a7e9e7504995b9a07385bf0648f5daf22b0de4c889c502d4ad
  - logs/regression-after-on-faultmig.log sha256=6d18c8cbc972796215dc458e20335b176e32e405ce5b0329573abab813b9c1fc
  - logs/regression-after-seed7.log sha256=4f45135941da7b5ca2042999a91ee41f873fb8043736ad99fc6c3af7d62f719a
  - logs/regression-fault-on-faultdiag.log sha256=b7df0bd35aadfb66360172c4ce583cedc713a9f5714f04a5f908bf4b9b06c6f0
  - logs/regression-fault-on-faultinline.log sha256=ef1b147e3ed17b5d19c234623c5c6ebc9d2165a0b3dc6b1e5eaef0a92c1b42a7
  - logs/regression-fault-on-faultmig.log sha256=b560a51fedf98f21b0f46d525782b074c9243c997c2106c760ebb69a45d3fac3
  - logs/regression-fault-summary.log sha256=06df8de81186f5a6e315c2a725acc5afc6770eac77af3f070b41e868a1ce48e9
  - logs/regression-faultbefore-001.log sha256=43b8391298b052ed86bf608b165fbc81996d6852f4a11b3f684f315e3d6bde08
  - logs/regression-faultbefore-on-after.log sha256=cade0aad286623ba675d3fbe596fab11588acb10895a47f30d6e966b2f42da86
  - logs/regression-faultbefore-on-faultdiag.log sha256=d7fce2463da9ae5ac5b50f5b442a00a11cfb8fa029d9d46808aab53d75813e4d
  - logs/regression-faultbefore-on-faultinline.log sha256=449e1c2831c69bdaace24e18d98a4c331d861dd212215ffa44e688e3b615a342
  - logs/regression-faultbefore-on-faultmig.log sha256=2c075a57ff3d144d7801da7d441dcdad283097aee8950663182e6265e673bbc0
  - logs/regression-faultdiag-001.log sha256=403525330fbbab4851ce266f483602eda9b7fbce93b6c5b805f7855df36fb13d
  - logs/regression-faultdiag-on-after.log sha256=13b915d33a58309d684688e754ce3fdaf7708afb3631f46acb8f49b854768cd1
  - logs/regression-faultdiag-on-fastcompleted.log sha256=1ca76c75b3ad4feb891f8e692bf3e38d44172573d8a0742dcf9560708aefb3e8
  - logs/regression-faultdiag-on-fault.log sha256=c38dfd62fb7bf91741f4686286c951e175993a6b6541e1757adf5bb6bad7042f
  - logs/regression-faultdiag-on-faultbefore.log sha256=41e368ea42c7e47a23bfad315daf3b74d89d56d83c8146537cded7ddf592ec77
  - logs/regression-faultdiag-on-faultinline.log sha256=e9da761ab5afa495aab3be2dadbf3b9a88b46048f28619def68a2c383c016dc0
  - logs/regression-faultdiag-on-faultmig.log sha256=8bbd1389fa03570e9571e0deda6a86328f19c35edfe834354665cdb716124647
  - logs/regression-faultdiag-on-obtain.log sha256=36ad5f7201fa0ab191f6e9cd466a04bfee5f2fd510d61e5e8b6a5a5666e2cf21
  - logs/regression-faultinline-001.log sha256=c4319f1ee7e28b170ced893738b5c1a476ff66dbc0b51161c692b11c9e44be7a
  - logs/regression-faultinline-on-after.log sha256=2fda4e8f89ed005145fb2ad39da7175c439bf8f7ab2e1a70f1bbc742c9120272
  - logs/regression-faultinline-on-fastcompleted.log sha256=2400684ebb02cbb6cd70bf0856d5dd5556eece155b9f128dd113700da21537d6
  - logs/regression-faultinline-on-faultbefore.log sha256=a699858806e58a33b0b27de6ead0f9e5f1298831644aad360963c4dc93ac577e
  - logs/regression-faultinline-on-faultdiag.log sha256=dfadcf52fe938a69a88e4cee0c8be6ce9780d27903b3e6ceacbb3947db8f9a7c
  - logs/regression-faultinline-on-faultmig.log sha256=b5218867fb49a0c058115217a9de92c12b983a521ae28ae2f34377d2dcb1383c
  - logs/regression-faultinline-on-faultreg.log sha256=6dbe062a1d0fd89d7c77e25b35f8b8ce33fcd490d8b2df5d2e94d6230bcd624f
  - logs/regression-faultinline-on-obtain.log sha256=d0037bff25d1e491280afa4bd33606989b4810462d9d04e0968c2857a5fc76d7
  - logs/regression-faultinline-seed0.log sha256=9208f9f734d547731f16e5b81afcd4b27ea4279685d1a6275fb7049d3d5ce58e
  - logs/regression-faultmig-001.log sha256=c42b6511fec3acd4cc76ab105c112cf4f4033d1b14093ae4bec8c357bf272325
  - logs/regression-faultmig-on-after.log sha256=5374de2e9b9700a19f0d0113e5ed0302dfc654c3af6214a0e5908ddd50b274e4
  - logs/regression-faultmig-on-fastcompleted.log sha256=134318e91da24977882d4a362221c5d320982e3745f6af036cd81fcee70894e1
  - logs/regression-faultmig-on-faultbefore.log sha256=bdd3637703babb0beaf5f1c0285ad0598f4b68db2fb5ba02943e44f887ca1da1
  - logs/regression-faultmig-on-faultdiag.log sha256=50e7ea56e178f5b6fb80182d117f4053366a66b00b81a5f30c22eb7bcf6ef4f3
  - logs/regression-faultmig-on-faultinline.log sha256=0a2b4cac51c50b405cf9c0c7cd616155e0695bc6dd904d06011eb18450e50763
  - logs/regression-faultmig-on-faultreg.log sha256=7d16d42622a6c59a613fd9d4ef71705d3afbf2ff874cd9336be53ed23d66cff1
  - logs/regression-faultmig-on-obtain.log sha256=b9e7570c2c612bf03b41910eeb09214413b842de4db9879de4005b124c5ccbff
  - logs/regression-faultmig-seed0.log sha256=c38606af6e1fc27d477397037c9330c27f8891020872faae4f8b83f807c73029
  - logs/regression-faultreg-seed7.log sha256=6e371e9305a127432a58924305c8e1ea22a95f9cfcd189aaf322222330efd56b
  - logs/run-after-seed0.log sha256=5b7ed7ff4cd32422a4b29e8f1556c132ac79e9bd862f0b78292a6ceac5eafdcf
  - logs/run-after-seed7.log sha256=f4a68d5af167c4dde442c4d72fd3352073c76b11c29157582b4e0e39ab744451
  - logs/run-fastcompleted-001.log sha256=63f0a668951613c84623b354e085db2cb4dba498cd1e8fc1765a63615f00ee03
  - logs/run-faultbefore-001.log sha256=618d356033d5fab8a8c81000afd9f8b6f337bea52e62bdd0fd94d11ca9072c0f
  - logs/run-faultbefore-002.log sha256=3ca1e85e2c312283bf77cac7dc2244167e26b45dfa58d04f5e88e05210a29cc8
  - logs/run-faultbefore-seed0.log sha256=0549e7113961928c253b93587d255017aae476cc79bfa82f3d24dfcee2b376a4
  - logs/run-faultdiag-001.log sha256=3a9bd38d9e11e9276e00c9fc7698dd755d268e14bb3f91e8958b054ab6aec2c7
  - logs/run-faultdiag-002.log sha256=e3a378c804b6d7771904782077258bb21e7fc97118199f71ec573543e2838e63
  - logs/run-faultdiag-seed0.log sha256=8d900a91e071e2b4eb7375b25bd4dc74045d49445e78154a66046d8f8ca47a89
  - logs/run-faultinline-001.log sha256=3777a12b60d7a9486042550cbaaa0082e300f6df8e8b0ebc24fc4422220e1a94
  - logs/run-faultinline-002.log sha256=41cfd81d9cc434588a8e9e432a2243044c85b709caa769efbcc2f8d0ccc2fc49
  - logs/run-faultinline-seed0.log sha256=01d845b5ca571008c126e813537ba8f5a7d85b9331b0c12dc295199d26082952
  - logs/run-faultmig-001.log sha256=1dd3a8ef9f5f1195e55e8056635a66356f434f8caa47c9a6b1ba932a66ad3f9d
  - logs/run-faultmig-002.log sha256=3b7765edc737e4581447e57790ed3916ed49ddc799c5d217c15fb7ce0e5b3928
  - logs/run-faultmig-seed0.log sha256=b7761ee722ea43072a14461446bfa85ae93c2444343af2d6aa7d4c36bb12a84c
  - logs/run-faultreg-seed0.log sha256=405b4cc57f4d1135dabf507304e7fea79914bfca921508d4a34ef080209f032d
  - logs/run-faultreg-seed7.log sha256=8ec0171ee0cd355935d8dbe44f4c85c154786ebdad7daaf23b07992505106883
  - logs/run-native-int-v1-01.log sha256=24016cbd1ffba594464f6d6ee3481d87b29473c473260c1cbda230f2bc87b20a
  - logs/run-native-int-v1-02.log sha256=a385e9e9862c33aa4b6ca81de6f95b53740f5baf3c448755371a25b98835064a
  - logs/run-native-int-v2-01.log sha256=45e6d83e1fca35fb74a93ae42e3cbe1b3cfc3bc4dca717c12dd89a3557d1ff32
  - logs/run-native-int-v2-02.log sha256=3418d0ceeac1144758da35dd6afb2a5845736395a673d1b4fac15565b9c2225b
  - logs/run-obtain-001.log sha256=a69b01b23e7a7fee50704051d03b3db977ea38efbf3195d0395447854ef03227
  - logs/run-sens-call.log sha256=49ebf407bcd50a1735f41c45000d87648749725244675ab63bb3bd1e30652f92
  - logs/run-sens-nocall.log sha256=7d19840b1905fb698d0b82843a4d12d0e64698d5d9a47d5d8c7a727f06e633a7
  - logs/sensitivity-summary.log sha256=d0309a05d1f321e9a8946a2c884a1ba7323806d2791c3ec188ec6749644f34fa
  - logs/task-start-compat-step64.log sha256=4cc44ee747963adc9ff76db0c55edfa16b177db3df505c223a3e653a7940dd17
  - logs/unsupported-summary.log sha256=324665a1507eaf9f45efc9408503546bcf8c39a4691c56353a2a82983f97fb11
  - logs/verify-step64.log sha256=46caa72c7684fe06a044394192242559ca0e220f22e692a8cbdc93896d66564d
  - observation-step64.md sha256=db707fb1107397a23869e2ee8a545f03cae0dcb5720162a47d315b21ac3c38fc
  - open_status64.py sha256=227bc3e9121f8431dfab86d72a41ddaaf9de654f821174b87b0030d9ef69abf4
  - preserve_firstpass64.py sha256=2a92d05ac1a2b6e8aef18caf60dd9cd429ec1741a83a3a357fceb51148b37963
  - run_step64.py sha256=1931828cfed23ca9ee70ec83327a4ba824494ffebcbc8f9254d2603b5c7b565f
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
  - scaffold64.py sha256=7ce7a2380e754bb9206bace33337807ad6b5083f7e6cff0ce64d1b8692c5bf2f
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=f342ed740f9ed9acd543b847d7479303174537a64e653d53d9124e5ba68a0ea8
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=c0af6d61c387bbbb806995421fabbcc9feaa66388267752fc113185c7d1e7521
  - sensitivity/preserved/call/fast.o sha256=5bce8b0cb59501742ef7470aec0ebe8459e9eab474644de646eab172258d5fdc
  - sensitivity/preserved/call/libfaultawait.so sha256=af89d198b13cb0f154a38347eaf15c2c4bf3cfd452ca8dee79c4e35d8e7231b3
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=3ae9bb9a8bfc12127e88094ba79a9a552572082db13bca51e43bb27b58ea7137
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=d2911d9b6da4c94e1e2ab9de7531e6490584499d38dc540dca4f2a6d34cdf475
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libfaultawait.so sha256=6053eef8ea14f1da735bd17d6636726eb14fa60b4938a7adbd39368519296d82
  - verify_step64.py sha256=ddb187d7271dfad8e3df55bb166fa5f16f020fda7964566d0eec5441b5fcf157
- Evidence pointers (full logs under evidence root):
  - observation-step64.md — unchanged Step 31/61/62/63 protocol, host faultmig delta, the pending-on-A -> probe_before -> ack-deferred -> loop-Pending -> fault-after-ack -> continuation-on-B -> probe_after-distinct-A-alive -> fault-extract-on-B causal chain, A-stack exclusion and lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (before/inline migration, cancellation on B, other accessors, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-faultmig-001.log, logs/run-faultmig-002.log, logs/run-faultmig-seed0.log — credited traces (TASK_QUERY completed=False -> CORO_PROBE_BEFORE on A -> suspend return -> HOST_YIELD_ACK stage11/stage5 -> HOST_ACK_RETURN deferred -> LOOP_PROGRESS x3 Pending -> HOST_FAULTING_GATE same Task Faulted -> CLR_CONTINUATION_ENTER on B antecedent Faulted -> THREAD_A_ALIVE A alive -> stage1/stage6 origin=1 -> CORO_PROBE_AFTER distinct B same frame a_alive=1 -> TASK_FAULT_EXTRACT on B code 31031 -> stage2/3 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultmig origin=1 faultMig=1).
  - logs/run-faultinline-*.log — accepted Step 63 inline-ordering regressions on the same library (same-thread A; no migration credit).
  - logs/run-faultbefore-*.log — accepted Step 62 before-ordering regressions (origin=2; no migration credit).
  - logs/run-faultdiag-*.log — accepted Step 61 after-ordering regressions (origin=1, 31061; no faultmig credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions (31031, no faultmig fields; no migration credit under faultmig predicate).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultmig/faultinline/faultbefore/faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + faultmig_predicate64.py — same-executable predicate receipts (8 accept / 31 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-faultinline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 223/224 (sole preservation-check failure); runner first pass exit 0 (no first-failed-runner snapshot needed); candidate changes between verifier passes recorded in observation §6.
  - logs/verify-step64.log — 224/224 PASS; logs/compat-step64.log, logs/task-start-compat-step64.log — backward-compatible PASS.
  - do-report-step64.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 64 candidate at N=64/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible after scenario — the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop; the fixture holds the fault until the native caller confirms the yield, then the same Task transitions to Faulted and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one fault. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31/61/62/63 artifacts (single synchronized claim with outcome/ack flags, fault branch before result extraction, Step-29 in-coroutine probes; pre-lowering IR and library byte-identical to Steps 31/61/62/63). No new fixture: faultmig reuses the accepted plain-fault fixture surface (`fixture-faultdiag/Reader.cs` sha256 `92dd4a60…ac28a`, TCS with RunContinuationsAsynchronously, `FaultPending()` code 31031) on the existing FaultHost binary. The product delta is only the host (`host/Program.cs`, sha256 `924626a8…16ff5`) mode `faultmig` on the plain-fault ack-first path, plus `_faultExtractOsTid` recorded in the fault-code callback and `faultMig`/`faultExtractOsTid` RESULT fields; the proof delta is `faultmig_predicate64.py` (sha256 `c2160860…863a98`), which — unlike the Step 31–63 predicates — requires distinct in-coroutine TIDs on the fault path.
- FAULT-MIGRATION-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, the pending branch — not the completed fast path, where the fastcompleted control shows bridgeRegister=0/claim=0 and no probes), suspends and returns control to the loop (parentDone=0 at yield). The native caller then confirms the yield (`HOST_YIELD_ACK` -> stage11 -> stage5 deferred -> `HOST_ACK_RETURN ack_result=-2147483647 acked=1 outcome=0 claim=0`: outcome held, no claim/resume yet, stage4 absent), the loop progresses on A while Pending (3x `LOOP_PROGRESS taskState=Pending tokenDone=0 claim=0`), and only then the fixture faults that SAME Task (`HOST_FAULTING_GATE` -> `HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1 outcome=0 claim=0`, same handle). Source, generated IR (probe_before immediately before `coro.suspend`; single is_completed query) and runtime events link pending Task, suspension, loop progress, acknowledgement and the actual fault, distinguishing this from the completed path (no suspend/outcome-held window), from early publication before/inline (stage4/origin=2, gate markers and same-thread traces are rejected under faultmig), and from a substituted native status (the fault is bound to the Task's stored `System.InvalidOperationException("kolt-step31-fixture-fault")` by the extract marker and RESULT faultType/faultMessage, not asserted by the host alone).
- FAULT-MIGRATION-2 evidence: actual OS TIDs are recorded inside the SAME generated coroutine immediately before the await (`CORO_PROBE_BEFORE … tid=<A> seq=1 match_a=1`, emitted by the bridge probe called from the generated initial segment) and at entry to its resumed continuation on the fault path (`CORO_PROBE_AFTER … tid=<B> seq=1 a_tid=<A> a_alive=1 distinct=1`, emitted by the bridge probe called first in the generated resume segment, before the `kolt_clr_task_is_faulted` query — both placements IR-verified). TIDs differ (example seed7 run1: A=1580390, B=1580407), coroutine identity matches (same token, same tokenChild/childframe across both probes, `CORO_PROBE_AFTER_OBSERVED tokenChildNow` still equal, seqs 1/1), and A is alive during the resume on B by two independent observations bound in the traces: the bridge /proc check at probe_after (`a_alive=1 procPath=/proc/<pid>/task/<A>`) and the managed `Thread.IsAlive` at continuation enter (`THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True aOsTid=<A> continuationOsTid=<B>`). Resume goes directly through the CLR continuation -> native C ABI trampoline with the opaque token (`CLR_CONTINUATION_ENTER antecedentStatus=Faulted` same token on B -> stage1 -> single claim stage6 origin=1 osTid=B -> resume); the managed continuation osTid, stage6 osTid and faultExtractOsTid are bound EQUAL to the in-coroutine probe_after TID by host Expect, predicate and verifier, but they do not substitute for it — a trace whose continuation ran on A, or whose probe_after equals A, is rejected under faultmig (see the `faultmig-on-faultinline`/`faultmig-on-faultbefore` receipts).
- FAULT-MIGRATION-3 evidence: the continuation on B handles the fault of the SAME Task. The resumed segment branches on `kolt_clr_task_is_faulted` before any result extraction and extracts the terminal fault exactly once on B (`TASK_FAULT_EXTRACT status=Faulted innerType=System.InvalidOperationException innerMessage=kolt-step31-fixture-fault faultCode=31031 osTid=<B>`, handle/taskId equal to the continuation's, after `CORO_PROBE_AFTER`); the native caller receives exactly one terminal fault (`RESULT=OK mode=faultmig result=-987654321 faultKind=2 faultCode=31031 origin=1 faultMig=1 faultExtractOsTid=<B>`, continuation trampoline result=-987654321, faultExtracts=1, resultExtracts=0/bridgeResult=0) — no success (not seed+35; the accepted `7 + 35 = 42` after-regression on the same library is preserved separately), no cancellation, and no managed exception unwinding through the C ABI (fault-code callback never throws; an error in the managed host instead of the resume, or a single nonzero exit code, does not satisfy the predicate, which requires the full marker chain through RESULT/signal).
- FAULT-MIGRATION-4 evidence: frame ownership transfer is synchronized — exactly one stage6 claim and one resume (claim/resume_count stay 1 through the live reprobe, which is refused at stage9), no concurrent destroy in the checked ordering; Task handle, token and frame remain valid through last use (handle rooted until the single generated release in the fault branch on B, second host probe ret=0/Missing; token in the bridge live registry from create through ack/claim/reprobe until host release after destroys on A, tokenRelease=1/0; frame destroyed exactly once on A after the done signal, repeats guarded; retired token refused by the bridge registry without dereference, stage10 x2 INT_MIN, retiredClaim=1 unchanged). A-stack references are excluded/protected as recorded in observation §3: values live across suspend (seed, task handle) are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (the ack entry touches only bridge-owned token flags and defers at stage5 without resuming when outcome is unset; A then runs loop work and the fault gate through the rooted handle and blocks on the done event); B accesses the frame only after winning the single seq_cst claim (both-flags store/fence/load + one cmpxchg); A resumes touching token/frame and all loop-affine cleanup (destroys, token release, retired probes) only after the B trampoline return signals done — loop-affine work stays on the loop owner. The direct path has no libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler (continuation delivery is the CLR async scheduling of the RCA task to the thread pool, then the direct trampoline call).
- NOT proven and not to be credited: migration in `before`/`inline` orderings (the Step 62/63 same-thread fault traces are regressions here and are rejected under faultmig); cancellation on B or its discrimination; other diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads are not exercised as migration evidence — plain fault path reads only the stored exception type/message under protection, messageDiag=ok); concurrent ABA/token-pointer reuse; cleanup under forced GC; races of completion/cancellation/release/destroy beyond the exercised ack->fault ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A + thread-pool continuation B, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify64.py 224/224 PASS exit 0 over saved artifacts (runner first pass exit 0 failures=[]; adapt_runner64 anchor assert stopped before any candidate write, anchor fixed in the adapt script only; verifier first pass 223/224 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass64.py, candidate traces/host/fixture/IR unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log and stale-pin disclosure (verified explicitly at packaging): the pending packet was built before `freeze_status64.py`/`copy_checkpoint_freeze64.py` were finalized, so their packet pins are stale (packet sha256 `44d51520…d17c043` and `f08626f3…ac00e0`); their live hashes (sha256 `47d0f95bcaf5cb03372cc3a62fbb96bf6a5a2eae96b8fcdda476e2e0027db09c` and `8c1cfe21ac2c2ed4dee9fb5dd5f85ff154104e3906c27a12706359cf35aec81c`) were re-verified at packaging by `make_ready64.py` from the live files, and their executed outputs are the attested freeze pair and the freeze log below — these bookkeeping scripts do not affect candidate behavior. The freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step64.log` sha256 `e3045af68297d4483324ee4898e566c8fbda6103ab1784303a1d636156f4eb58`, binds `source_sha256=c3da97c0e62a4c5c7c7a01c6e953bffac1fd6d8ef21908cbd1d18bbe75e4a627` with cp/cmp exit 0) and is therefore not a packet pin. All other 220 packet pins were verified live at packaging. This receipt's own builder `make_ready64.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
