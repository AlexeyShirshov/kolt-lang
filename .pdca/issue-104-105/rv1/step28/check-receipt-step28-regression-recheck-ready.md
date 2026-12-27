# CHECK receipt — Step 28 READY REGRESSION RECHECK (regression pair attested by primary)
READY for independent REGRESSION RECHECK at n=2/3: the regression checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Prior CHECK r1, recheck (confirmed defect), evidence-only round 1, corrective recheck (behavior confirmed, regression receipt missing) and the regression-receipt round are included by exact reference/hash. Counters N=28/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no corrective work.

## Primary attestation — regression-evidence pair (literal, supplied by driver)

PRIMARY ATTESTATION — step-28 regression-evidence checkpoint pair (still N=28/r=1/n=2/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 27b97b703a38639759ca81fd0afdbc8d9d3718498d4becc3f307bc2a442f7b32 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-regression-step28.log`)
- cmp exit 0; sizes 1168394/1168394; mtimes 2026-12-27 23:42:41 +0500 / 23:42:45 +0500.
- Git: only status file modified-uncommitted; no step-28 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 27b97b70…2a442f7b32, superseding d9e7d7b5… pair.

Proceed with recheck of step 28 (attempt n=2/3, regression evidence): the SAME executable check applied to saved traces rejected the original trace with exit 1 (required 3 independent events before Task completion, found 0 — i.e. precisely for missing dispatch) and accepted all five corrected traces with exit 0; no rebuilds and no new runs performed. No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 28 boundary (complete, verbatim)

# PLAN — открыть шаг 28: первый pending `await` с прямым CLR → native resume

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 27 закрыт (`N=27/r=1/n=1/3`), чистый HEAD `69ac3dd47789e5d2e92dfcd783ee03547cb8465c`. Приняты вывод возможности suspension и fast path уже завершённого Task. Pending в том артефакте явно отклоняется, а не приостанавливается. Native hook шага 15 даёт опору для handoff, но не доказывает CLR completion или исполнение Kolt-корутины.

## Результат и приёмка шага 28

**Один успешный pending `await` из фактического Kolt-исходника:** сгенерированная native-корутина уступает управление, а реальное завершение CLR Task напрямую возобновляет ту же корутину. Проверяется один управляемый порядок: outcome публикуется **после подтверждения yield**.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-PENDING-1` — из `105-T`, `105-P1..2`, `105-E1` | Сгенерированный из Kolt код ожидает реальный pending `Task<int>` от `Reader.ReadAsync()`. Continuation регистрируется, корутина действительно приостанавливается и возвращает управление loop без синхронного ожидания или polling. Completion удерживается до подтверждённого yield и наблюдаемого прогресса loop, пока Task ещё pending. | Исходник, generated IR и события исполнения связывают тот же Task с регистрацией, приостановленным возвратом, прогрессом loop и последующим completion. Это отличает pending await от fast path, блокировки и hook-подмены. |
| `105-PENDING-2` — из `105-D1`, `105-P3`, часть `105-D2` | **Managed Task continuation вызывает native C ABI trampoline с opaque operation token.** Через него та же сгенерированная корутина возобновляется ровно один раз после подтверждения yield, без re-entry. Для доставки resume не используются libuv wakeup, выделенный ожидающий поток или Kolt scheduler. Допустим существующий CLR worker; loop-affine операции остаются на потоке-владельце loop. | Трасса связывает публикацию исхода после acknowledgement с continuation, token, trampoline и фактическим входом в сгенерированное продолжение. Она отличает прямой resume от callback, который лишь ставит работу в очередь исходного loop. |
| `105-PENDING-3` — из `105-T`, `105-E1` | Продолжение той же frame использует сохранённое до suspension значение из `seed=7` и фактический результат Task `35`. Нативный вызывающий получает один терминальный результат `42`. | Поток данных в generated IR и наблюдения до suspension и после resume отличают сохранённое значение от вычисления результата в managed fixture, хосте или другом frame. |
| `105-PENDING-4` — из `105-P3..4`, `105-E2` | В проверенном сценарии Task удерживается opaque rooted handle, а frame и operation token остаются действительными до последнего использования. Ресурсы освобождаются однократно, без одновременного resume/destroy. | События владения и освобождения привязаны к тому же Task, token и frame. Команды, exit codes, версии и target позволяют воспроизвести успешный путь, не выдавая его за доказательство безопасности при гонках или GC. |

DO выбирает реализацию, CHECK — доказательство. Сохранить Task-only и completed fast path. Шаг **не засчитывает обязательную миграцию A→B**, даже если конкретный запуск сменил поток: для неё остаётся отдельное доказательство OS TIDs внутри той же корутины при живом A. Также остаются раннее и inline completion, гонки, ошибки, отмена, GC, измерения и смешанный синхронный прототип.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений принятых артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** доступный .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=27 → N=28` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 28 с `pdca-dotnet`.**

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

- Receipt kind: Step 28 CORRECTIVE candidate (fix 1 at n=2/3, unchanged since corrective freeze), READY REGRESSION RECHECK after evidence-only regression round 1 (regression pair attested above; pending packet `check-packet-step28-pending-attestation.md` sha256 d3710c5b046b2d25bd9d3805ebae7dc792f598346e9fa4a2d5ab234e47f92781 is the corrective-attempt packet preserved in place, its last line is the end marker `<!-- end CHECK handoff -->`; every candidate pin below was parsed from that packet and re-verified against disk at packaging time; prior CHECK/round/regression files are pinned by exact hash below and in the file list). Superseded transports preserved unchanged in place: `check-receipt-step28-ready.md` sha256 96463e5da282e7a9a4a0b8b59a1a1f55d4dafbcb5d5bc9cbe691830dfa9723eb (first CHECK), `check-receipt-step28-recheck-ready.md` sha256 8c1dd3f7f166c8ea371967d891a859429ea23c46c90e8b631821ab788f9743a1 (round-1 recheck), `check-receipt-step28-corrective-recheck-ready.md` sha256 618e1e3131e58eccb6f9b9205eec31ae98949fa1c7cba7323f71d3f5c582431c (corrective recheck); this receipt supersedes them for the regression recheck round (candidate unchanged since corrective freeze).
- Prior CHECK history (to judge, not to re-derive silently): (a) CHECK r1 `check-report-step28-r1.md` sha256 0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f (ses_d473c3ed5ffed37RVyXbXnDzwj, `not accepted` at n=1/3): 105-PENDING-2..4 met; 105-PENDING-1 `unverified` (LOOP_PROGRESS = Task/token checks only); route CHECK→DO evidence-only round 1. (b) Round 1 `step28-pending-loop-dispatch-round1.md` sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37: frozen host has no dispatch mechanism in the yield→gate window; evidence-only stop with limits. (c) Recheck `check-report-step28-recheck.md` sha256 67f7952681c3045b2b18a5c5942d232121456d171337931babe881803410ebf2 (same CHECK session, `not accepted` at n=1/3): 105-PENDING-1 `unmet`; CONFIRMED blocking defect `step28-pending-loop-dispatch-absent` (first confirmation, no prior fixes); route CHECK→DO corrective at n=2 with comparable red/green required. (d) Corrective DO (n=2): sole candidate change in pending host mode (owner-thread queue pump of unrelated work between yield ACK and gate); comparable red/green preserved. (e) Corrective recheck `check-report-step28-corrective-recheck.md` sha256 a825558ae5e24af9bc92c6424dc0896fca7ddff7c91c1628dba894e603706011 (same CHECK session, `not accepted` at n=2/3): behavior fix CONFIRMED (5 runs ×3 owner works before gate; original host same argv/library exit 0/42 with 0 works); defect not reproduced, no new defect; 105-PENDING-2..4 met; 105-PENDING-1 `unverified` ONLY for the missing mandatory same-executable regression receipt per §Code evidence requirements (separate verifier PASS-absent/PASS-present ≠ recorded failure of the same predicate on the original); route CHECK→DO evidence-only round 1 (`step28-pending-loop-dispatch-regression-receipt`). (f) Regression round 1 (this receipt's new proof, below): one identical executable predicate on the preserved traces — red rejected exit 1 specifically for missing dispatch, green accepted exit 0 ×5; no rebuilds/reruns, candidate/counters unchanged.
- Criteria sources: boundary PLAN inline above (105-PENDING-1..4 for this step, from 105-T / 105-P1..4 / 105-D1 / part 105-D2 / 105-E1 / 105-E2). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (mandatory same-coroutine A→B migration with OS TIDs inside the same coroutine while A is live, early/inline completion, races, failure/cancellation, measurements, mixed synchronous prototype, both handoff orderings as CLR-completion claims) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK. The Step-15 native-hook handoff boundary stays distinct: no test-hook outcome publication is used or credited here; completion is delivered by the real CLR Task.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 69ac3dd47789e5d2e92dfcd783ee03547cb8465c.
- Status path: .pdca/status/issue-104-105.md (sha256 27b97b703a38639759ca81fd0afdbc8d9d3718498d4becc3f307bc2a442f7b32, == external copy, cmp exit 0 — regression pair attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 28): .pdca/issue-104-105/rv1/step28/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 28 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE successful pending await from actual Kolt source: a generated native coroutine awaits a real pending `Task<int>` from `Reader.ReadAsync()`, registers a continuation, genuinely suspends and returns control to the loop without synchronous wait or polling; completion is held until confirmed yield and observable loop progress while the Task is still pending; a managed Task continuation calls a native C ABI trampoline with an opaque operation token directly, and the same generated coroutine resumes exactly once after yield acknowledgement — no libuv wakeup, no dedicated waiting thread, no Kolt scheduler (an existing CLR worker is allowed; loop-affine operations stay on the loop-owner thread). CORRECTIVE (fix 1): after the confirmed yield and before the gate opens, the loop-owner thread pumps a queue of three real work items unrelated to resume delivery (library bytes/text reads with checksums and an in-memory payload checksum), each traced LOOP_DISPATCH_EXECUTED with taskState=Pending on the owner thread; this dispatch never delivers the resume, which still arrives only via the CLR continuation calling the native trampoline after gate completion. The continuation of the same frame uses the pre-suspension `seed=7` value and the actual Task result `35`; the native caller receives one terminal result `42`. The Task is held by an opaque rooted handle; frame and token stay valid to last use; resources are released exactly once with no concurrent resume/destroy. Mandatory A→B migration is NOT credited by this step. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- DO claims to judge — STATIC capability (source/IR-derived, judged separately from runtime): (1) Compiler `compiler/kolt_pending_native.py` sha256 eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387 is a general parser/emitter for the documented multi-function subset plus pending lowering; capability is inferred as in Step 27 (`readValue` directAwait=true/canSuspend=true; `caller` directAwait=false/canSuspend=true propagated; Task-only `obtainTask` canSuspend=false; no `suspend` marker in the canonical source and `suspend fun` rejected). Documented subset limits of this step: at most one await per function, the await is its only suspend point, and propagated suspension is supported only as a whole-return tail call in a single host-entry function — other shapes are rejected exit 1 (probes u-two-awaits, u-suspending-call).
- DO claims to judge — metadata binding: (2) A Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration. Inspector (System.Reflection.Metadata, metadata-only) over completed, pending and preserved Step 24 assemblies: resolved identity equal in all three — public static, 0 generic params, return TypeRef `Task`1` in `System.Threading.Tasks`, 1 generic arg `System.Int32`; completed raw blob `00001512390108` byte-identical to Step 24, pending blob differs only in the assembly-local coded TypeRef row byte (row 15 `0x3d` vs 14 `0x39`). Descriptor `build/metadata-descriptor.json` built from the completed assembly.
- DO claims to judge — generated coroutine IR + trampoline: (3) Pre-lowering IR `build/pendingawait.ll` sha256 5eedcf9827bfbc1a6a40b8d1812deec449b9aafd9014ae200996f513f22ee4d6 (8358 B): `@readValue.coro`/`@caller.coro` are real LLVM coroutine ramps (`coroutine.presplit`; coro.id/alloc/begin/save/suspend/done/resume/destroy/free/end — the accepted Step 9 pattern). Child pending branch: read_async -> single is_completed query -> `kolt_clr_task_register_continuation(handle, token)` -> `coro.suspend` -> return frame handle; completed branch keeps the Step-27 fast path (extract/release/add/store token result/final suspend). Resume segment: result_i32 -> release -> `add i32 %seed, %v` -> store token+16 -> final suspend. Parent ramp calls the child ramp with the same token, suspends itself when the child is not done, and on resume republishes the token result and marks token done. Exported plain-C-ABI trampoline `@kolt_resume_token(i8*) -> i32`: trace stage 1, claim guard on token+24 (0->1), `coro.resume(child)`, trace stage 2, `coro.resume(parent)` when present, trace stage 3, returns token result; a second entry sees claim!=0 and is refused at stage 9 without resuming. Lowering by the pinned LLVM 14 legacy coroutine passes (`opt --enable-new-pm=0 -coro-early -coro-split -coro-elide -coro-cleanup`; new-PM pass names are unknown to this opt — probe preserved in logs/probe-opt28.log) + verify pre/post exit 0; lowered IR `build/pendingawait-lowered.ll` sha256 6659556a413324ee26bc00d2f26b9f5adb026f313e8b46787966b553606acd86 contains outlined `.resume/.destroy/.cleanup` for both frames; seed is spilled to child-frame slot 4 before suspend and reloaded in the resume segment (`%seed.reload`, `add`). `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0 (link warning DT_TEXTREL from the lowered resumers table, exit 0, recorded in link log); `libpendingawait.so` sha256 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e (UNCHANGED by the corrective fix) exports caller/ramps/trampoline/helpers/obtainTask; bridge `bridge/bridge.c` only forwards registered callbacks plus token/trace ops (no Kolt body logic, no CLR call, no libuv).
- DO claims to judge — RUNTIME pending execution incl. corrective dispatch (the core slice): (4) Five pending-fixture runs of the CORRECTED host (seed 7 x3, seed 0, seed 10; logs/run-pending-001..003.log + seed0/seed10, each exit 0, order machine-verified): the task is created INSIDE the generated call (invocations 0 before/after callback registration, 1 inside) already `completed=False status=WaitingForActivation sameAsLast=True`; exactly ONE is_completed query (no polling); `CONTINUATION_REGISTERED` with `antecedentCompleted=False`; both ramps return handles with coro.done=0 (`HOST_AFTER_YIELD_RETURN`, `HOST_YIELD_OBSERVED parentDone=0 … childDone=0`) — a genuine suspension returning control to the loop with NO synchronous wait (no `.Result` read while pending can occur on this path — the adapter refuses it, and the trace contains no TASK_RESULT line before the gate) and NO polling. (5) CORRECTIVE loop dispatch (105-PENDING-1, the fix): after `HOST_YIELD_ACK` (loop-owner thread confirms yield) and BEFORE `HOST_COMPLETING_GATE`, the owner thread pumps three queued, unrelated-to-resume work items: item=1 lib-bytes (File.ReadAllBytes of the generated library + byte checksum), item=2 lib-text (File.ReadAllText + line count), item=3 payload-checksum (in-memory weighted checksum); each prints `LOOP_DISPATCH_EXECUTED item=<id> label=… <result> handle=<same> taskState=Pending thread=<owner> osTid=<owner>` followed by its LOOP_PROGRESS line (tokenDone=0, claim=0, continuationEnter=0, dispatched=<n>); only after the queue is empty (dispatched=3) does the host call `Reader.CompletePending(35)` (ret=1) on the same still-pending Task. The verifier recomputes items 1–3 expected results from the actual library artifact/payload and matches them in every run. This dispatch is host loop work only — it never delivers the resume. (6) Direct resume, exactly once (105-PENDING-2): the registered CLR continuation (`Task.ContinueWith`, `ExecuteSynchronously`, `TaskScheduler.Default`) enters on an existing CLR worker thread (recorded thread/OS-TID, consistent between CLR_CONTINUATION_ENTER and HOST_RESUME_OBSERVED) and DIRECTLY calls the exported native `@kolt_resume_token` with the opaque token pointer: RESUME_TRACE stage 1 (claim 0) -> child resume executes `TASK_RESULT_EXTRACT result=35` on the same handle/taskId (adapter re-checks completed_before_extract=True before the single `.Result` read) -> generated release ret=1 -> stage 2 (result=42, child_done=1) -> parent resume -> stage 3 (done=1) -> `CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=42`. Child/parent frame pointers in the traces are exactly the handles returned at yield (same frames). Exactly once: claim=1, continuationEnter=1; the deliberate trampoline reprobe after done is refused (stage 9, claim stays 1, no repeated result/release bridge calls, no re-entry). No libuv wakeup, no dedicated waiting thread and no Kolt scheduler participate in delivery — completion comes from the fixture TCS gate through the CLR Task; the host's single ManualResetEventSlim wait after gate completion is outcome observation, not resume delivery. Loop-affine operations (yield ack, dispatch pump, gate completion, both destroys, token release) run on the loop-owner OS thread in every run (verifier checks). The continuation running on a CLR worker thread is recorded evidence only: the mandatory A→B migration property (OS TIDs inside the same coroutine with A live) is explicitly NOT credited by this step. (7) Data flow (105-PENDING-3): seed is the runtime host argument (7->42 x3, 0->35, 10->45); the value computed before await is spilled into the child frame and reloaded in the resume segment, which adds it to the same Task's actual result 35 in native code; the native caller receives the single terminal token/trampoline result. (8) Lifetime (105-PENDING-4): strong `GCHandle` Normal roots the task from creation through registration/suspend to extraction in the resume segment (liveRoots=1); generated release exactly once there (host probe second_ret=0, state Missing); both frames destroyed exactly once via the exported `@kolt_coro_destroy` by the loop thread AFTER observed done of both frames and after the continuation completed (signaled outcome wait) — no concurrent resume/destroy in any trace, repeats guarded without native calls; token released exactly once by the bridge (1 then 0), after the destroys; frame/token valid to last use.
- DO claims to judge — comparable RED (original candidate): (9) The preserved original host source `sensitivity/preserved/red-old-host/Program.cs` sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e (byte-identical to the frozen n=1 host source) rebuilt by the runner (`logs/build-red-old-host.log` exit 0; apphost sha256 e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2, dll a197872a6e88072b25fac0ebe0ded2c2ba1a769dc7f7a62e2fcdd080cff1fe1e) against the SAME unchanged generated library: `logs/run-red-old-001.log` sha256 de58ee04109f886872895cecdaf1385f49867701006d6cfe1fbfa95327fba29e, exit 0, RESULT=OK result=42, LOOP_PROGRESS present, LOOP_DISPATCH_EXECUTED absent (0 occurrences), `loopDispatched=` absent from RESULT — the dispatch check fails on the original candidate and passes on the corrected one, with suspend/resume/42 otherwise identical. The first red attempt with an apphost-only copy failed exit 154 (missing colocated dll) and is preserved in logs/first-corrective-failed/; the full red output was then rebuilt from the preserved source (candidate unchanged by that recovery).
- DO claims to judge — REGRESSION RECEIPT round 1 (the new proof at this recheck): (10) ONE identical executable predicate `regression_loop_dispatch28.py` sha256 b17132e973858472feb7c8830fba401b9fa1063ce21f0fe7598f4d5049c85ec9 (evidence helper, not a deliverable change; NO mode flag — the preserved trace file is the case) was applied unchanged to every comparable trace: it requires trace exit 0 + RESULT=OK, HOST_YIELD_ACK (handle/token/thread/osTid), HOST_COMPLETING_GATE after ACK with the same token, exactly 3 LOOP_DISPATCH_EXECUTED events (items 1/2/3, labels lib-bytes/lib-text/payload-checksum, owner thread/osTid, taskState=Pending, positioned between ACK and GATE), and dispatch results recomputed from the frozen library artifact named in the trace argv (length/checksum/lines + payload weighted). RED (`logs/run-red-old-001.log`, trace sha256 de58ee04…): predicate exit 1, FAIL solely on `owner-loop-dispatch-present` with diagnostic `missing required owner-loop dispatch: count=0 expected=3` (all other checks PASS) — the original candidate is rejected by the SAME executable check precisely for missing dispatch. GREEN (`logs/run-pending-001/002/003.log`, `run-pending-seed0.log`, `run-pending-seed10.log`): predicate exit 0 PASS on each. Per-case logs `logs/regression-<case>.log` record exact argv/UTC/exit/stdout/stderr plus trace/predicate/library hashes; summary `logs/regression-summary.log` sha256 c6566df569dbe22f72e6ae6643fc9c037981d1a2fbbbad0ef7a513aa70f1a10d RESULT=PASS. No rebuilds and no new product runs were performed for this receipt (saved traces are the inputs); candidate/counters unchanged.
- DO claims to judge — controls: (11) Fastcompleted control on the SAME module (logs/run-fastcompleted-001.log): completed fixture -> done immediately, bridgeRegister=0, claim=0, continuationEnter=0, no RESUME_TRACE, result 42, destroys/token-release exactly once (the Step-27 fast path preserved inside the pending artifact). (12) Obtain control in the same module (logs/run-obtain-001.log, pending fixture): bridges read/isCompleted/result/release/register/tokenCreate = 1/0/0/0/0/0, handle to the still-pending task, Pending after return and after forced GC, release 1 then 0. (13) Same-path sensitivity (identical argv/input/output paths, signatures, bridge and the same pending-host binary; only the readValue body differs): call body runs the full pending route (now including dispatch) with invocations=1/result=42; const body (`return seed + 35` / `return 0`) gives invocations=0/bridgeRead=0/result=42 with no BRIDGE_ENTER, no coro in IR and all-false capability. Recorded caveat: the host MODE differs (pending vs nocall) because the caller ABI differs (coro handle vs plain i32), so this is a body-sensitivity control, not a single-variable runtime control; execution conclusions rest on the main traces and lowered IR. (14) Preserved integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26/27 compilers, observations, fixtures and samples hash-checked unchanged. (15) Refusals/binding: ten probes exit 1 `unsupported` with no output (suspend modifier, task-as-Int, await on non-task, unknown call, await in return expression, Reader.OtherAsync, two awaits in one function, suspension-capable call inside a direct-await function, missing metadata descriptor, tampered descriptor). (16) Verify 134/134 PASS (logs/verify-step28.log sha256 068124312f9e426290c78faa807dcd737a5ca0ac929bff55b9dbf73b07558eb0; first pass 122/124 and the first corrective red failure preserved — verifier/runner defects only, candidate unchanged except fix 1; probe-opt/smoke/first-runner failures preserved in logs/); compat + task-start PASS, backward-compatible (delta confined to .pdca/).
- Counters: Cycle N=28, Plan revision r=1, Attempt n=2/3 (corrective advance recorded at correction start for defect step28-pending-loop-dispatch-absent; CHECK r1, round 1 and recheck ran at n=1/3, corrective recheck and regression round at n=2/3), contract rv1 (evidence root rv1/step28/). Step 27 closed N=27/r=1/n=1/3 @69ac3dd47789e5d2e92dfcd783ee03547cb8465c preserved (fast-path slice only accepted, static capability judged separately from runtime, pending explicitly refused not suspended in that artifact, #105 whole NOT accepted, campaign not done); outgoing Step 27 writer ses_d47576f4cffeF5IoT97Waa0QDs idle/manual, no live handles. Step 28 opened by fresh sole writer ses_d4745dc82ffepUc9HpVyMiTQq8 against the primary-attested boundary pair sha256 9ba9e49f63781e64e1108588f5efccb8596f823f28eebe681b4b9be7a155c008.
- Defect history: `step28-pending-loop-dispatch-absent` — observed N=28/r=1/n=1 (CHECK r1 unverified, recheck confirmed `unmet`; first occurrence, no prior fix/recurrence in campaign history); fixes applied: 1 (corrective DO at n=2: owner-thread queue pump of unrelated work between yield ACK and gate in pending host mode, comparable red/green traces, regression receipt round 1 with the same executable predicate); last recurrence: none (not reproduced at corrective recheck n=2; regression receipt recorded); escalation: n/a (first fix). Campaign defect history otherwise preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d4745dc82ffepUc9HpVyMiTQq8. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 28 corrective candidate at n=2, unchanged since corrective freeze; pins parsed from the corrective packet and re-verified at packaging, plus prior-CHECK/round/regression files and post-packet bookkeeping scripts):
  - observation-step28.md sha256=83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6
  - do-report-step28.md sha256=40fd4060b4c10dd421762c77c03ff97a5f46b6c29c44e7710ddf4a616c764a80
  - run_step28.py sha256=13f71f1e995ee9fd79c576255ab628d93b9964ab26f56c0db2a0432b0ca35300
  - verify_step28.py sha256=474437b42fdf35484c75b427060cd88695204111f7d8f521ee10849e858e61f7
  - collect_compat28.py sha256=89c15ea801170c3a18d44536b9990cd5af76e759bdc0df57e0ddf962d50edcff
  - open_status28.py sha256=cad644fa413f17f80c1a0b247d3a6e0d58b836d357f3b3098aa4996a3806240d
  - make_compiler28.py sha256=d4f5bf98710735dad199697f34c181b53f164f376fd83f97019ba5dfb83c9acb
  - make_runner28.py sha256=6c970cdf8ec3352a8c9dcc64adc93cdcef753198668225e7f413f4dee7235808
  - make_verify28.py sha256=e1e2f617208476f54e146751164998e2dac93ece13bdb22cbe72a7dc2a2e3709
  - make_packet28.py sha256=2bf5a7ffb4f8cce20276376aaf30a575a54793996924b545f535a9580942d741
  - probe_opt28.py sha256=b3302ed44ff14fb6910e1ea60a4264a6fc99d3352c3e6987d1467d078aea361c
  - smoke28.py sha256=989cff4079571f5333018429bbcd33178891907a27be32106a23a6b85bf93bf3
  - compiler/kolt_pending_native.py sha256=eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387
  - bridge/bridge.c sha256=a15d862a461c13bf70b4fd12b9d03e83c3f2e94faa790b44a711f5d5c3027385
  - host/Program.cs sha256=ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118
  - host-completed/PendingCompletedHost.csproj sha256=9ce7d1e612a211c4d5cdeba1bab9f4ee77290d45ad4ee86a629cce0ab7f8c49f
  - host-pending/PendingPendingHost.csproj sha256=1be5490b6d0196cfee7603ce654d371283ac886b8bef2666c0c399492475545d
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step28Inspector.csproj sha256=f31c812a6abe7478bb1c678c61c3899551d9cb004e40202075bf70285d8c46c1
  - check-report-step28-r1.md sha256=0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f
  - check-report-step28-recheck.md sha256=67f7952681c3045b2b18a5c5942d232121456d171337931babe881803410ebf2
  - step28-pending-loop-dispatch-round1.md sha256=dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37
  - corrective_start28.py sha256=0b7df0c3a15a4d0714998f16d549790050ef6e545f16b4852ba7fd325da45632
  - round1_status28.py sha256=7fe590f2123dfa1aad11853aedfdd728ad522d8a5d82573a7981f366850f11ad
  - copy_checkpoint_round1_28.py sha256=dcf655f4f9aff4c044393bc72b1bdab46cbe96de5f730c5175ee22c61a936f78
  - make_packet28c.py sha256=3b38760a73b7ca3810b4d7e272eac66cc085989e7bf967ec44332264bd8f421d
  - build_packet28c.py sha256=96aec50ea51dcc7848016ee2218fe3ac1dd5033aaa0404e9f938ebea1841ac79
  - sensitivity/preserved/red-old-host/Program.cs sha256=802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e
  - sensitivity/preserved/red-old-host/RedOldHost.csproj sha256=93c04b9a191bddd362400dfb745524bf7b509dd6732d93aac1f955d3afb7e653
  - logs/first-corrective-failed/run-red-old-001.log sha256=ded98abf7761e89b808f68c57e177afea81aa445c627418173f537583fc8fc7d
  - samples/int-v1.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - samples/int-v2.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - samples/pendingawait.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - samples/u-await-in-return.kolt sha256=80f9b410f1c4aec15a70e071ee98b52247448eefda038c5da0b6e18309aa7944
  - samples/u-await-non-task.kolt sha256=2c2646b36caab9879b719957557bccaf23470a5f19bf783e52bc366b00424141
  - samples/u-other-member.kolt sha256=0a2237857d0c267fa78e0549a1b4ed2805bda37d1fd4e740d835dd41770476b2
  - samples/u-suspend.kolt sha256=ce2c8aa6a559d854d679c2356f15a059d392501bd18b186c9b3bc26854e1956e
  - samples/u-suspending-call.kolt sha256=8c920e85af22e298764a2a0933b21bee91d4a066b4537ad0271850c3b35e5ab0
  - samples/u-task-as-int.kolt sha256=b82c7985c7881d963d2e3cdf55ec59fd390ae1bb688472592786b60ef698af37
  - samples/u-two-awaits.kolt sha256=386b46f5ad8c6d10285ab8911518891709cea5869cfb1a51cec49cc2b43e2fc0
  - samples/u-unknown-call.kolt sha256=d069f67b79e70331d05a535f132436519095ca142d5787a836a7f4ef5cc3330a
  - build/int-v1-lowered.ll sha256=282eb50fc0f080519266d26d38fa9dcc48f65ddd6da32e435ed593ab625fde64
  - build/int-v1.ll sha256=863d5725285060bf0d110eac8f658cf3d1eaf7a1a478ff16f8e360e989e30510
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=55f8836920d571ab4657092c85719c006cdbddba782da2c2e9ca515fb9b395b1
  - build/int-v2.ll sha256=30764ba01a76f095ce777ba69cad384ed103e1ee8bf1e9b2a6087177c37bf3ce
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libpendingawait.so sha256=067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/pendingawait-capability.json sha256=bd88bbacb449b170c2971705c73b8dbb6de1a3f5f9986ec7b72bf88e85ee1cbe
  - build/pendingawait-lowered.ll sha256=6659556a413324ee26bc00d2f26b9f5adb026f313e8b46787966b553606acd86
  - build/pendingawait.ll sha256=5eedcf9827bfbc1a6a40b8d1812deec449b9aafd9014ae200996f513f22ee4d6
  - build/pendingawait.o sha256=02459c47718a4b8d007456c1e839978f75671cc2f55593dbe728affb655e7d54
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=b115626d440637a8457a8666caa87ccd3542f02cc0d5c81e9ff4ff437365adc2
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=2133e561c93dcff8a8cc720cdbfc13c186d2c143de9a91e9df67486c31637f7a
  - sensitivity/preserved/call/fast.o sha256=85aa2fa4c6419907a6c8e7cb95e2c5988c725ad8e0e07cd4fe787b686064969e
  - sensitivity/preserved/call/libpendingawait.so sha256=187a677aa1b65179fab24fb435459f70af4e6a7812eba4e10ef63c591ece045a
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=f60be8525a08c061ca0007f246691a19e7dbc2e23ec4142f888e541866b14cb5
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=e0c79d7bd95d6ca8e4b89c96a5ed660693b018e151a53326da6065f9d542d392
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libpendingawait.so sha256=00d6e4db104bc2006a733bfb3039c0e2b8bfdd2396b626d9ae774100b0a18569
  - logs/artifact-manifest.log sha256=179be85c9790a4e6082abfd3f27bef6cd655094adc633d5e4f9e2b46911a2a35
  - logs/build-fixture-completed.log sha256=d5a8ad3ad9c44c1d3ae22846896690dc5d2c5a65c80a6dfbc9947519ed52a252
  - logs/build-fixture-pending.log sha256=73804f49fef4079fe31957189528665312f802effd457271d56b51ed6844804d
  - logs/build-host-completed.log sha256=17a86022a24d4f63c6b01674c06a8c61ef65673e4282e0d4d605094e915605b2
  - logs/build-host-pending.log sha256=941905bfdf8fb409189adba0e557a33d9959fea8e50bee2d071275d31ab82f74
  - logs/build-inspector.log sha256=a71cee8e5a6c0711d6aaecfa355a818e95f0f1f92cf3b5a8dfc8e90d28bf6a97
  - logs/build-red-old-host.log sha256=c2d6149b4d111f6cb6cf47e19f57c638fd6564f16288982381f367aea19b2187
  - logs/compat-step28.log sha256=6205e69eeaf91dee6bd376a9bcfdccd666e517d0a81b568d7eabbd8a844b003c
  - logs/compile-int-v1.log sha256=6c3ac8c7b9fd866a99c0b6d50f6a70efd7741fad44c6b7e1977a3f3ded027c98
  - logs/compile-int-v2.log sha256=8d0cce86a4c57e67eb3bc7352c00802a2c30178f51f8012031ee227858ade8b7
  - logs/compile-no-metadata.log sha256=6a4dc546cd9b725dfae73efee61155bac5c3f0da022eac718f592f5ea278d0cf
  - logs/compile-pendingawait.log sha256=e89f3980091a78183c7e394e1906281a4e4224641c85c2145cfb1700994e279b
  - logs/compile-sens-call.log sha256=e2042520e4dffc25bffed0aa172b86cdba147ec052066cde833ea7fef4f8b043
  - logs/compile-sens-nocall.log sha256=b946413a5c21d077a34a361e06f4fc1da23a3855e404bf0575c50e623b1e4df8
  - logs/compile-tampered-metadata.log sha256=c82515ef9986ee9b599be9dc5926dbb24e9012975926515661c696e224924b81
  - logs/compile-u-await-in-return.log sha256=31a6f568475d64208844790e91402143fd85aa2daedaf830d05ebecc8e28a9e7
  - logs/compile-u-await-non-task.log sha256=9a57b2b4eb531e4bfe1a700536613f9f08a34dc45fa45fcccf2616eabcb5043d
  - logs/compile-u-other-member.log sha256=5c0805d3890688181f3778ba1c25b6f96aa007939422bd4dcc13235cb53f661b
  - logs/compile-u-suspend.log sha256=34030ac1008ad30b288614a1f24f526d09838db64aab1627a8fc732aefb8ded0
  - logs/compile-u-suspending-call.log sha256=cc3f4123ae0b920e6dfce46b5872bb5e61e6100515a2fc3c0ced0783e0759c03
  - logs/compile-u-task-as-int.log sha256=28577a5fa0d0367080418c1ce65da81532a7ef77bb71d4f61fb9759784d64290
  - logs/compile-u-two-awaits.log sha256=60d57ec2c273a0c6ed486ad4c32a54e4cb225dd6ab1aca14845080b7cba7e932
  - logs/compile-u-unknown-call.log sha256=c4f02c3cdfad5ba4a0f5dd184517a0510127224f7c0c2cd42dc71c84eec01e5b
  - logs/env-dotnet-version.log sha256=cf0bb756b1d157d92a5b7dc8d939524e687169e730862d69b6b0833576625bb6
  - logs/env-gcc-version.log sha256=a358c930b16addc2180f3e2b92d7e5f80a75a6715de4d9080c21a7fce7a1aa14
  - logs/env-git-branch.log sha256=532571233b19d9e7d2fb11229849f5589baef6efc86a71a07d8ce135e3abdcf0
  - logs/env-git-head.log sha256=9db9fb81dcf6f554c2cab2a958c287330070c77340906d3acb883ab5a4d7b2e2
  - logs/env-git-status.log sha256=b6d54cfba0db5c99ee2ca555e0a7a2a7dce8871a415f92378c0296c864c9f0c1
  - logs/env-git-toplevel.log sha256=f51bc83afe7dfb374c6b1435e05532ad97909c9cab452bc22cfd7b0db2a14921
  - logs/env-llc-version.log sha256=ca3c1ad091b7e1dcdeb6d2432f2be57731814b65bec20643e496962c409d07ab
  - logs/env-llvm-config-version.log sha256=dddf54774b5e110f88ff386bb7f305a501cce1a2911f4eb79a2934d97072c10b
  - logs/env-opt-version.log sha256=9c4980733da8eb4e11b456ac20a80e8b496a2826015610cee49ab69f32dd67e5
  - logs/env-python-version.log sha256=11fe477c48af2788d2c5de804e4d3069ea3d10cb9b2fc540b5063ac3e7692415
  - logs/env-tool-identity.log sha256=9c5c6683daf0d750a56fb1d19091fc2ec206d9da611e24c0a71b82d35007ac3f
  - logs/external-checkpoint-copy-freeze-step28-r1.log sha256=364b35e92bacd2389c28f8695aeb335443a3c349116dbb2ceb8b2b9debb49705
  - logs/first-smoke-failed.log sha256=d052eab32e13edc539773d1d47d0a4d2a951436dfdf61143f1f560e8cd46838e
  - logs/int-summary.log sha256=b87addf66a50022d1d480bef8160f514ffb0343e3e6b108bca726d7977df70ee
  - logs/link-int-v1.log sha256=7fb3522bfa06d3de4018a0c98ad1b8fd5076a34336db5cd769d26e42733eda7b
  - logs/link-int-v2.log sha256=c9048532520ea4facc66a97995ec74b2f3ed9e7bc2e2016ece0e374817c6595c
  - logs/link-pendingawait.log sha256=692979ad01f6c28be5290ff54c763d2017b6834e3b3c2465d172f0cd69610d13
  - logs/link-sens-call.log sha256=e32a14489a4f4e829d26442ca3b16248d37fa4f9807dc0c2edea087df56f0c48
  - logs/link-sens-nocall.log sha256=e52c7b604bd10b55a35a1b9afc7f7e87c73ac8336646f1e1f134d45dc02accdb
  - logs/llc-int-v1.log sha256=59a4ddb52591a2bc41d20a8dec3512c0b13f0eae70db1a86c045f09f82df6e95
  - logs/llc-int-v2.log sha256=952c4398f83fab1be443531e997ac97f75b6510ba0a130ed09c079ea3e3ba4b3
  - logs/llc-pendingawait.log sha256=6e77bf0e947070ef2795f160546080f65aed62075842e056a2539168a8560449
  - logs/llc-sens-call.log sha256=7efbb9291c1c1da4c36c448fe1832ab7b98d225e96e0c85926cd5cc76ff93886
  - logs/llc-sens-nocall.log sha256=edb7e1a43d724051e0fd304dd64bc84eaa70f8045dd8c2bf55b397d58553c149
  - logs/metadata-blob-compare.log sha256=799e00f9fb95dba98f4fa9d6d4db94999e4037bbb0119524c072aba693ab569e
  - logs/metadata-inspector-completed.log sha256=6d55c4229e263b79894a4194d6c0777089e98b09dd7d8505b40bbda1aacceea4
  - logs/metadata-inspector-pending.log sha256=fd90051dc60153949ce2684318f9c1a3e71ca13c3c43736c2146b405444ed9c5
  - logs/metadata-inspector-step24.log sha256=3d376b7cb5856d5d48e41fe41afebe1b4c942b22326c3ed7da2e576ba915db53
  - logs/nm-int-v1.log sha256=e4083e05cfcfbcbd06779fc970c9f62a1c75da1044bfe221a978243df1456a10
  - logs/nm-int-v2.log sha256=3efc67e4a513b0568c3e7cadecaa01a5522b581545cc404c0da49e7c69f36b69
  - logs/nm-lib-pendingawait.log sha256=fd6ebf2942b6426ad53bd92e444073f058310ec3bac574ae2dbf4d03dab64b3b
  - logs/nm-lib-sens-call.log sha256=f0291efb69707d2db89178bf7cc05dbabc3f5b7bbdc79bc5ac02b4d458bdc94a
  - logs/nm-lib-sens-nocall.log sha256=39383a9eff422d15b7b3d1ddae0158465034b60a22c29a9dae77461ec97ac1ea
  - logs/nm-pendingawait.log sha256=43fe68d38cdf8bbd0d618c9eb75f4f7e35195ca46129bbf4fd5cae456fc16238
  - logs/nm-sens-call.log sha256=580b7418b1345a861e050f63500d2756502e3f5572e702c3eaf091a593f943fa
  - logs/nm-sens-nocall.log sha256=6a65e744f8bfc1f20b3ae11769199a740963cf2686c65cb1f23f284cbe74ece6
  - logs/objdump-pendingawait.log sha256=bac95a1ce235d064f594b35ad1f7096907316e560a2d776f836340c1db6c2beb
  - logs/objdump-sens-call.log sha256=04b1004e8d804c5ebeb8f657b95d6fdb4d241bd8e57ef3ecb221b08f43dbdc94
  - logs/objdump-sens-nocall.log sha256=1104b68867bbdf720618a4e3dae1a712fccdf4a09eae6348c5299b5156d77662
  - logs/opt-lower-int-v1.log sha256=af21c572a109c2babfb889ad295c60ff6db3710ccb7a44c43b009730770ad066
  - logs/opt-lower-int-v2.log sha256=b2010f9df0da01db3c95fc6340ad5166f589bdccb06b6d9949bf4a63efe9b81a
  - logs/opt-lower-pendingawait.log sha256=7262cd91cd429f07e190b2b445bef093f405de4dcb92e1aa12811271405b2c86
  - logs/opt-lower-sens-call.log sha256=14294eb99649928181da0503518d3adc54e7d2674f507f8a11548224bfa8a09f
  - logs/opt-lower-sens-nocall.log sha256=294a078e2cde622cdec291ed26b96e4344b32b720c6ec392ddfc0d941b2a85d7
  - logs/opt-verify-int-v1.log sha256=5b28a4e5896155f56075e04a88442d243e2cbbd7af794bd89a78ec3b77ac8102
  - logs/opt-verify-int-v2.log sha256=f48b46df511be0540a99876c3c4c0a59dc701c945ac7b74b63edd6f94a19f18e
  - logs/opt-verify-pendingawait-lowered.log sha256=9e8719ef9b342038c446d466e35c97e5729c1928d078d8d2abce988627d6b255
  - logs/opt-verify-pendingawait-pre.log sha256=cbc4ce0a034c133ebe65944678f2693c01bc0d17a17bbbccdd7b74108e12c415
  - logs/opt-verify-sens-call-lowered.log sha256=19a41ba04a2fd5c25d0930666b3af6b0c08b526df6966f58325a679b7cc592ef
  - logs/opt-verify-sens-call-pre.log sha256=b66e95e543823c4119558c7ff5149169f5a33bf2ded75448a187663b5af6cc15
  - logs/opt-verify-sens-nocall-lowered.log sha256=3ac6bafa0ddf65a44837a500165bc22825d56a0cf1039e0d244cc550771f0193
  - logs/opt-verify-sens-nocall-pre.log sha256=a64b19b6ec2d89906a6d9ad6815df32d48fc8b57490767185a5d97a6cfe8170f
  - logs/pending-summary.log sha256=9e3b52ba20f5740db7d163a2d77baf7279eae09b2e824dc02ab1ba055865acf0
  - logs/probe-opt28.log sha256=acb30a1dcad798b1dc5e8cf4014412821433e532badaceff20299a6b3060c084
  - logs/run-fastcompleted-001.log sha256=b1296b5cfd50608c3b7549c87ca182be0b6aa3bee64b5d16cf4f68cf05288ffd
  - logs/run-native-int-v1-01.log sha256=d2c8d4d84858bdc837b942bf1a720d4f7c1d84099a167e47768e0330b98dbb19
  - logs/run-native-int-v1-02.log sha256=021490b1e8c295c460fbfc33e344989f97624566e8516213e64dd22a653ef450
  - logs/run-native-int-v2-01.log sha256=bb89884ebbcafc6d0b94bfa01339400c2816673ef4ecae381f4c7abf332f355c
  - logs/run-native-int-v2-02.log sha256=b196cc2f037db498f5f890a23b0529fc3f1703c067905c9986214e75d8ebcd32
  - logs/run-obtain-001.log sha256=fe60cf67bde02ba60f2ccef505b0bcb051818d2f08834caf2cd6a5c435d9bd9c
  - logs/run-pending-001.log sha256=9287c6beedda5524dfdc068b23fc837632b5245f57070b7d42ccc5de2afc1c02
  - logs/run-pending-002.log sha256=63bf8d22b152ad7f9c1cc1366def88f0f63d6bebdf9560384cb285b307b7dc52
  - logs/run-pending-003.log sha256=eee9d7c7213a7b081cabfc906b89e2cc4375d7179721178cbedd89de88b47a89
  - logs/run-pending-seed0.log sha256=ae1e04ba1f1b49390674dbfea304c999c02474a13187b2f14f96f4d9aee8df02
  - logs/run-pending-seed10.log sha256=f2c6ec05a73f984e4bc4fc4512f52836d9d43665fb5e7a38dc6ee55abe2ce2d2
  - logs/run-red-old-001.log sha256=de58ee04109f886872895cecdaf1385f49867701006d6cfe1fbfa95327fba29e
  - logs/run-sens-call.log sha256=3e012292a1c48332c22d68dac8aaf61ef82326eb7ac65d89062c3929654055e5
  - logs/run-sens-nocall.log sha256=30b9647f105aaf56c9a2aafbb3fb264c0d5872680324815322ddd8cb62b686b3
  - logs/sensitivity-summary.log sha256=9b24f69e1dfa9062fa15e767ddf744c6f0dc92523ba986da5224d5f86d8e786d
  - logs/task-start-compat-step28.log sha256=329d8ed94eb93e016e96ef8a25676a73fddaaa378b6d6c62583ee5861d1ff474
  - logs/unsupported-summary.log sha256=81791869023947a35d4a02d8a4fcdc08b5aaf358045d4073a6b11a7eb5aa8cb8
  - logs/verify-step28-first-failed.log sha256=66b17aa268e94ff7156a8f84ab75589356e3309dc9f51d5b5475ec5a87988787
  - logs/verify-step28.log sha256=068124312f9e426290c78faa807dcd737a5ca0ac929bff55b9dbf73b07558eb0
  - build_packet28.py sha256=cdae15dd6a4402cfd890ce2db585dd9cfccaf3ed83bc7eb2cb7e98cc351468fa
  - verify_packet28.py sha256=19f29db8af2efa5609002a23f2fccfee916d0d0bf3584c05652e09e32c4f4c26
  - make_ready28.py sha256=59315a914c5e05ea8cb0f6112fc154c8a21ff9e32da8fb1eb48d67880eb5e723
  - build_ready_receipt28.py sha256=6b6c79e299124bc14421dc31096ec5360a4e90a622c8262657e9371104b8dae7
  - freeze_status28.py sha256=bb20876337f3c0ad8a1f45f02a8e3875141d02a10f3730510df415896f27d7e9
  - copy_checkpoint_freeze28.py sha256=a2d3bb9546caf92f3fa977eed1ee25dfe3b2cd5264524c01683405a9ce9d4677
  - make_recheck28.py sha256=ca2b731bd27683a5834dbd154350394046f4cb578f5deb919d2c850fb3412870
  - build_ready_recheck28.py sha256=bca7f1d955a9062728561af10405d487bda3c508fb23e86b15c48baa4d31dfc2
  - freeze_corrective28.py sha256=835d6dd520ff040d8c6c418f61b12f5d73a753dbc89d1d3a7cb3b1409f239b7c
  - make_recheck2_28.py sha256=05b8b2024a8569810976f5794375561ebd672ce620f850a656bf0788c736f457
  - build_ready_recheck2_28.py sha256=f668e2b4dd96964cc72ca98fa4445a732002afce37c3539dff19f344342c3ade
  - sensitivity/preserved/red-old-host/out/PendingPendingHost sha256=e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2
  - sensitivity/preserved/red-old-host/out/PendingPendingHost.dll sha256=a197872a6e88072b25fac0ebe0ded2c2ba1a769dc7f7a62e2fcdd080cff1fe1e
  - check-report-step28-corrective-recheck.md sha256=a825558ae5e24af9bc92c6424dc0896fca7ddff7c91c1628dba894e603706011
  - regression_loop_dispatch28.py sha256=b17132e973858472feb7c8830fba401b9fa1063ce21f0fe7598f4d5049c85ec9
  - run_regression_receipt28.py sha256=82ac766ec4b2b9b40af6f07565fb79e151a675fee30cffd38fe83e7774b20301
  - regression_status28.py sha256=e35c8613f20546e5bc00b0b517336f49e1bf8b9784a1e93e10a73a5d7549a969
  - copy_checkpoint_regression28.py sha256=e62c5a8039528ae171b91460b0e27da4fe7ba29971c212ff8f938c3a7f6e6a8a
  - make_recheck3_28.py sha256=37a99b8b5d6ed57b26f5d648b1eae233dd1036616160717ebaca0bf9e7d61c6a
  - build_ready_recheck3_28.py sha256=4360e40481ef77acb38c88c855768fb054ed03872a31fffdc3886ec848255c4a
  - logs/regression-summary.log sha256=c6566df569dbe22f72e6ae6643fc9c037981d1a2fbbbad0ef7a513aa70f1a10d
  - logs/regression-red-old-001.log sha256=fe68c8b509e854de63521f5bfcc48dca3bf128118546f0635662ed71ec6dc14e
  - logs/regression-run-pending-001.log sha256=163b6709fd54cc850b4bcdfc870645e5ceaef59a8c9e437fadb3f403cc1023ea
  - logs/regression-run-pending-002.log sha256=9b5697ff6a0a88e3c09ca1f39b4c75a155d56a6a6cac004771dd60290c8d972e
  - logs/regression-run-pending-003.log sha256=1e88466fe9a7db104ec9deb531be0f486727c17aed6731f1439161fd47d47d46
  - logs/regression-run-pending-seed0.log sha256=e62d32cccdc85d97e4b3d9e57ad5c513b565e01feb432b8b5158861408923681
  - logs/regression-run-pending-seed10.log sha256=a58a97de40aa1885ff4e4bf712983b6ef128719f85c1201dd73b131b2707f78a
- Evidence pointers (full logs under evidence root, not summaries):
  - check-report-step28-r1.md, check-report-step28-recheck.md — prior CHECK verdicts verbatim (r1: 105-PENDING-1 unverified evidence-only; recheck: 105-PENDING-1 unmet, confirmed defect step28-pending-loop-dispatch-absent, route CHECK→DO corrective at n=2).
  - check-report-step28-corrective-recheck.md — corrective recheck verdict verbatim (behavior confirmed in 5 runs; defect not reproduced; 105-PENDING-1 unverified ONLY for the missing same-executable regression receipt; route CHECK→DO evidence-only regression round 1).
  - step28-pending-loop-dispatch-round1.md — evidence-only round-1 investigation on the unchanged candidate (no dispatch mechanism in the frozen host window; exact stop with limits) that the corrective fix then addressed.
  - logs/regression-summary.log + logs/regression-<case>.log (red-old-001, run-pending-001/002/003/seed0/seed10), regression_loop_dispatch28.py — regression receipt round 1: ONE identical predicate (no mode flag) on preserved traces; RED exit 1 solely for missing required owner-loop dispatch, GREEN exit 0 x5 with artifact-bound results; per-case argv/UTC/exit/stdout/stderr + trace/predicate/library hashes.
  - logs/run-red-old-001.log + logs/build-red-old-host.log, sensitivity/preserved/red-old-host/ (Program.cs byte-identical to the frozen n=1 host source, RedOldHost.csproj, out/ rebuild) — comparable RED: original host against the same unchanged library returns 42 with zero dispatch events; logs/first-corrective-failed/ — preserved apphost-only red failure (exit 154).
  - observation-step28.md (§11 corrective) — route, fixture/metadata binding, capability + pre/lowered coroutine IR with seed spill, ordered pending+dispatch traces, lifetime/destroy, fastcompleted/obtain/sensitivity controls, integer slice, refusals, preserved first failures, pinned toolchain/recipe, limits/non-claims.
  - logs/pending-summary.log + logs/run-pending-001..003.log, logs/run-pending-seed0.log, logs/run-pending-seed10.log — canonical GREEN traces (pending at yield, three independent events processed on the owner thread while Pending, outcome held, exactly one direct trampoline resume of the same frames, 42/35/45, loopDispatched=3); logs/run-fastcompleted-001.log — completed fast path same module; logs/run-obtain-001.log — Task-only control.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/{call,nocall}/ — same-path body control with preserved artifacts incl. capability JSONs.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/pendingawait-capability.json — exact resolved CLR declaration on three assemblies + inferred capability.
  - logs/compile-*.log, logs/opt-verify-*-pre.log, logs/opt-lower-*.log, logs/opt-verify-*-lowered.log, logs/llc-*.log, logs/nm-*.log, logs/nm-lib-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per stage; logs/unsupported-summary.log — 10 rejections.
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes (LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH, dotnet SDK 10.0.401, gcc 11.4.0), Step 24/25/26/27 + red-old preservation pins, artifact provenance.
  - logs/probe-opt28.log, logs/first-smoke-failed.log, logs/first-runner-failed/, logs/verify-step28-first-failed.log, logs/first-corrective-failed/ — preserved first failures (new-PM opt names, host build errors, runner marker/mode/path/pin defects, verifier defects, apphost-only red).
  - logs/verify-step28.log — 134/134 PASS independent recomputation from logs/artifacts (incl. dispatch results recomputed from the library artifact and the red/green contrast); logs/compat-step28.log and logs/task-start-compat-step28.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step28.log — corrective freeze cp/cmp exits 0, both sha256 d9e7d7b5…f23673302fb1, sizes 1159798/1159798; ../logs/external-checkpoint-copy-regression-step28.log — regression round-1 cp/cmp exits 0, both sha256 27b97b70…2a442f7b32, sizes 1168394/1168394 (supersedes d9e7d7b5… pair; round-1 pair b0770302… and freeze pair 163f8b82… logs preserved); regression pair attested above (literal).
  - do-report-step28.md — DO summary incl. corrective fix 1, runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route and the interop boundary); experimental subset forms (`task.await()` as whole val initializer, `OpaqueTask`, token layout, capability JSON) are documented prototype syntax, not a language claim, and the documented subset admits one await per function and one propagated tail-call parent; exactly one controlled ordering is proven — the fixture gate holds completion until after registration, suspension, yield acknowledgement and the dispatch pump, so early/inline completion (including completion racing the register/suspend window, where a continuation could in principle enter before the suspend point) is NOT checked and NOT claimed; races of completion/cancellation/release/destroy, failure and cancellation paths, GC stress/concurrency, and measurements are NOT asserted; the continuation thread differing from the loop thread in the runs is recorded observation only — mandatory A→B migration is NOT credited; token/bridge registry and host handling cover one token/handle cycle per process; the trampoline reprobe in the host is a diagnostic claim-guard probe after done, not a delivery mechanism (the corrective loop dispatch likewise never delivers resume — it is unrelated queued work pumped by the owner thread before the gate); the link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine resumers table. The regression predicate is an evidence-only helper over preserved traces (not a deliverable change): it binds dispatch results to the frozen library artifact named in each trace argv, and its red rejection is specific to absent dispatch (all other checks pass on the red trace).

<!-- end CHECK handoff -->
