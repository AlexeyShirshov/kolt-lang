# CHECK receipt — Step 28 READY RECHECK (round-1 pair attested by primary)
READY for independent RECHECK: the round-1 checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Prior CHECK r1 (not accepted, evidence-only) and the round-1 investigation are included by exact reference/hash for CHECK to judge the route. Counters N=28/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no corrective work.

## Primary attestation — round-1 pair (literal, supplied by driver)

PRIMARY ATTESTATION — step-28 evidence-round-1 checkpoint pair (N=28/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: b0770302ca3a0b357a53d6ee368ff22b7e8557aab4e604717d4eda7e2928b1f0 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1144762/1144762; mtimes 2026-12-27 23:32:23 +0500 / 23:32:27 +0500.
- Git: ahead 2 (steps 26–27 local commits, not pushed); only status file modified-uncommitted; no step-28 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to b0770302…eda7e2928b1f0, superseding 163f8b82… pair.

Proceed with recheck of step 28 (evidence round): source reconciliation shows that between yield confirmation and gate opening the unchanged host only polls Task/token state and does NOT process queued work — so a rerun of the frozen candidate cannot produce loop-dispatch evidence; confirming the loop-progress requirement would need a host change, whose route (new attempt within this revision vs separate step/recorded limitation) is for CHECK to determine. Confirmed so far: real suspension, direct resume of the same frame via trampoline from the CLR continuation, result 42, repeated resume rejected; A→B migration remains NOT credited. No commit before acceptance; no push/PR without fresh approval.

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

- Receipt kind: Step 28 candidate freeze, READY RECHECK after evidence-only round 1 (round-1 pair attested above; pending packet `check-packet-step28-pending-attestation.md` sha256 d2ded1ccd928df041a9f207dd68e3e10f197f104816cd463d0fdd97468d125d6 preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every candidate pin below was parsed from that packet and re-verified against disk at packaging time; prior CHECK r1 and round-1 files are pinned by exact hash below and in the file list).
- Prior CHECK (to judge, not to re-derive silently): `check-report-step28-r1.md` sha256 0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f (CHECK session ses_d473c3ed5ffed37RVyXbXnDzwj, verdict `not accepted` at N=28/r=1/n=1/3): 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met; 105-PENDING-1 `unverified` solely because the three LOOP_PROGRESS entries show only host Task/token state checks, not event-loop work processing while the same Task is pending (`logs/run-pending-001.log:17–46`); no product defect confirmed; route CHECK→DO evidence-only round 1, action `step28-pending-loop-dispatch`. NOTE: the prior ready receipt `check-receipt-step28-ready.md` (sha256 96463e5da282e7a9a4a0b8b59a1a1f55d4dafbcb5d5bc9cbe691830dfa9723eb) is the superseded first-CHECK transport for that r1; this recheck receipt supersedes it for the recheck round (candidate unchanged).
- Round-1 evidence-only finding (for CHECK to judge the route): `step28-pending-loop-dispatch-round1.md` sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37 — read-only investigation of the unchanged frozen candidate (host Program.cs sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e; libpendingawait.so 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e; host exe e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2; run-pending-001.log 0b2f04408c74294d115ec25ba4b323d4247a106e8521ff08ff1c0cb325902a0a) establishes: (a) in the frozen host's only pending mode, between HOST_YIELD_ACK (Program.cs:442–444) and Reader.CompletePending (Program.cs:459) the loop-owner thread executes only the LOOP_PROGRESS diagnostic cycle (Program.cs:445–454: QueryState + print + Expect); (b) no Queue/Timer/SynchronizationContext/Post/Send/Run/Dispatch mechanism exists in the frozen host or bridge (the only wait is _doneEvent.Wait after the gate, Program.cs:465); (c) preserved traces therefore contain only Task/token checks in that window — a rerun of the frozen candidate cannot produce loop-dispatch evidence; (d) permitted routes considered and rejected with reasons: existing host modes (no dispatch), a separate probe host on the same library (substitutes the host — forbidden under evidence-only), external LD_PRELOAD/debugger/signal instrumentation (work would be enacted by the shim/debugger inside a foreign syscall, not by the candidate's loop — not honest candidate evidence), and repeats with external pause/backpressure (the frozen code has no window waiting on an external event). Exact conclusion of round 1: producing the requested trace requires a substantive change to the frozen host (a required-deliverable change: a pending mode processing real work unrelated to resume delivery on the loop-owner thread between yield acknowledgement and gate opening); evidence-only work therefore stopped with recorded limits, no substitute host, no product work, no reruns, candidate/counters unchanged. Whether confirming the loop-progress requirement needs a new attempt within this revision, a separate step, or a recorded limitation is for CHECK to determine (per primary attestation); DO takes no verdict on the route.
- Criteria sources: boundary PLAN inline above (105-PENDING-1..4 for this step, from 105-T / 105-P1..4 / 105-D1 / part 105-D2 / 105-E1 / 105-E2). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (mandatory same-coroutine A→B migration with OS TIDs inside the same coroutine while A is live, early/inline completion, races, failure/cancellation, measurements, mixed synchronous prototype, both handoff orderings as CLR-completion claims) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK. The Step-15 native-hook handoff boundary stays distinct: no test-hook outcome publication is used or credited here; completion is delivered by the real CLR Task.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 69ac3dd47789e5d2e92dfcd783ee03547cb8465c.
- Status path: .pdca/status/issue-104-105.md (sha256 b0770302ca3a0b357a53d6ee368ff22b7e8557aab4e604717d4eda7e2928b1f0, == external copy, cmp exit 0 — round-1 pair attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 28): .pdca/issue-104-105/rv1/step28/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 28 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE successful pending await from actual Kolt source: a generated native coroutine awaits a real pending `Task<int>` from `Reader.ReadAsync()`, registers a continuation, genuinely suspends and returns control to the loop without synchronous wait or polling; completion is held until confirmed yield and observable loop progress while the Task is still pending; a managed Task continuation calls a native C ABI trampoline with an opaque operation token directly, and the same generated coroutine resumes exactly once after yield acknowledgement — no libuv wakeup, no dedicated waiting thread, no Kolt scheduler (an existing CLR worker is allowed; loop-affine operations stay on the loop-owner thread). The continuation of the same frame uses the pre-suspension `seed=7` value and the actual Task result `35`; the native caller receives one terminal result `42`. The Task is held by an opaque rooted handle; frame and token stay valid to last use; resources are released exactly once with no concurrent resume/destroy. Mandatory A→B migration is NOT credited by this step. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- DO claims to judge — STATIC capability (source/IR-derived, judged separately from runtime): (1) Compiler `compiler/kolt_pending_native.py` sha256 eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387 is a general parser/emitter for the documented multi-function subset plus pending lowering; capability is inferred as in Step 27 (`readValue` directAwait=true/canSuspend=true; `caller` directAwait=false/canSuspend=true propagated; Task-only `obtainTask` canSuspend=false; no `suspend` marker in the canonical source and `suspend fun` rejected). Documented subset limits of this step: at most one await per function, the await is its only suspend point, and propagated suspension is supported only as a whole-return tail call in a single host-entry function — other shapes are rejected exit 1 (probes u-two-awaits, u-suspending-call).
- DO claims to judge — metadata binding: (2) A Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration. Inspector (System.Reflection.Metadata, metadata-only) over completed, pending and preserved Step 24 assemblies: resolved identity equal in all three — public static, 0 generic params, return TypeRef `Task`1` in `System.Threading.Tasks`, 1 generic arg `System.Int32`; completed raw blob `00001512390108` byte-identical to Step 24, pending blob differs only in the assembly-local coded TypeRef row byte (row 15 `0x3d` vs 14 `0x39`). Descriptor `build/metadata-descriptor.json` built from the completed assembly.
- DO claims to judge — generated coroutine IR + trampoline: (3) Pre-lowering IR `build/pendingawait.ll` sha256 5eedcf9827bfbc1a6a40b8d1812deec449b9aafd9014ae200996f513f22ee4d6 (8358 B): `@readValue.coro`/`@caller.coro` are real LLVM coroutine ramps (`coroutine.presplit`; coro.id/alloc/begin/save/suspend/done/resume/destroy/free/end — the accepted Step 9 pattern). Child pending branch: read_async -> single is_completed query -> `kolt_clr_task_register_continuation(handle, token)` -> `coro.suspend` -> return frame handle; completed branch keeps the Step-27 fast path (extract/release/add/store token result/final suspend). Resume segment: result_i32 -> release -> `add i32 %seed, %v` -> store token+16 -> final suspend. Parent ramp calls the child ramp with the same token, suspends itself when the child is not done, and on resume republishes the token result and marks token done. Exported plain-C-ABI trampoline `@kolt_resume_token(i8*) -> i32`: trace stage 1, claim guard on token+24 (0->1), `coro.resume(child)`, trace stage 2, `coro.resume(parent)` when present, trace stage 3, returns token result; a second entry sees claim!=0 and is refused at stage 9 without resuming. Lowering by the pinned LLVM 14 legacy coroutine passes (`opt --enable-new-pm=0 -coro-early -coro-split -coro-elide -coro-cleanup`; new-PM pass names are unknown to this opt — probe preserved in logs/probe-opt28.log) + verify pre/post exit 0; lowered IR `build/pendingawait-lowered.ll` sha256 6659556a413324ee26bc00d2f26b9f5adb026f313e8b46787966b553606acd86 contains outlined `.resume/.destroy/.cleanup` for both frames; seed is spilled to child-frame slot 4 before suspend and reloaded in the resume segment (`%seed.reload`, `add`). `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0 (link warning DT_TEXTREL from the lowered resumers table, exit 0, recorded in link log); `libpendingawait.so` sha256 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e exports caller/ramps/trampoline/helpers/obtainTask; bridge `bridge/bridge.c` only forwards registered callbacks plus token/trace ops (no Kolt body logic, no CLR call, no libuv).
- DO claims to judge — RUNTIME pending execution (the core slice): (4) Five pending-fixture runs (seed 7 x3, seed 0, seed 10; logs/run-pending-001..003.log + seed0/seed10, each exit 0, order machine-verified): the task is created INSIDE the generated call (invocations 0 before/after callback registration, 1 inside) already `completed=False status=WaitingForActivation sameAsLast=True`; exactly ONE is_completed query (no polling); `CONTINUATION_REGISTERED` with `antecedentCompleted=False` (registration on the still-pending task, from the generated pending branch, before suspend); both ramps return handles with coro.done=0 (`HOST_AFTER_YIELD_RETURN`, `HOST_YIELD_OBSERVED parentDone=0 … childDone=0`) — a genuine suspension returning control to the loop with NO synchronous wait (no `.Result` read while pending can occur on this path — the adapter refuses it, and the trace contains no TASK_RESULT line before the gate) and NO polling. (5) Outcome held until confirmed yield (105-PENDING-1, as far as the frozen candidate goes): after the yield return, the loop-owner thread records `HOST_YIELD_ACK` and THREE `LOOP_PROGRESS` iterations, each `taskState=Pending tokenDone=0 claim=0 continuationEnter=0`; only then does the host call `Reader.CompletePending(35)` (ret=1). The token publishes result/done only in trampoline traces stage 2/3. Prior CHECK r1 found this window to contain only Task/token checks, not event-loop work processing; round-1 (above) reconciles the frozen source: the host contains no dispatch mechanism in this window at all. (6) Direct resume, exactly once (105-PENDING-2): the registered CLR continuation (`Task.ContinueWith`, `ExecuteSynchronously`, `TaskScheduler.Default`) enters on an existing CLR worker thread (recorded thread/OS-TID, consistent between CLR_CONTINUATION_ENTER and HOST_RESUME_OBSERVED) and DIRECTLY calls the exported native `@kolt_resume_token` with the opaque token pointer: RESUME_TRACE stage 1 (claim 0) -> child resume executes `TASK_RESULT_EXTRACT result=35` on the same handle/taskId (adapter re-checks completed_before_extract=True before the single `.Result` read) -> generated release ret=1 -> stage 2 (result=42, child_done=1) -> parent resume -> stage 3 (done=1) -> `CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=42`. Child/parent frame pointers in the traces are exactly the handles returned at yield (same frames). Exactly once: claim=1, continuationEnter=1; the deliberate trampoline reprobe after done is refused (stage 9, claim stays 1, no repeated result/release bridge calls, no re-entry). No libuv wakeup, no dedicated waiting thread and no Kolt scheduler participate in delivery — completion comes from the fixture TCS gate through the CLR Task; the host's single ManualResetEventSlim wait after gate completion is outcome observation, not resume delivery. Loop-affine operations (yield ack, loop progress, gate completion, both destroys, token release) run on the loop-owner OS thread in every run (verifier checks). The continuation running on a CLR worker thread is recorded evidence only: the mandatory A→B migration property (OS TIDs inside the same coroutine with A live) is explicitly NOT credited by this step. (7) Data flow (105-PENDING-3): seed is the runtime host argument (7->42 x3, 0->35, 10->45); the value computed before await is spilled into the child frame and reloaded in the resume segment, which adds it to the same Task's actual result 35 in native code; the native caller receives the single terminal token/trampoline result. (8) Lifetime (105-PENDING-4): strong `GCHandle` Normal roots the task from creation through registration/suspend to extraction in the resume segment (liveRoots=1); generated release exactly once there (host probe second_ret=0, state Missing); both frames destroyed exactly once via the exported `@kolt_coro_destroy` by the loop thread AFTER observed done of both frames and after the continuation completed (signaled outcome wait) — no concurrent resume/destroy in any trace, repeats guarded without native calls; token released exactly once by the bridge (1 then 0), after the destroys; frame/token valid to last use.
- DO claims to judge — controls: (9) Fastcompleted control on the SAME module (logs/run-fastcompleted-001.log): completed fixture -> done immediately, bridgeRegister=0, claim=0, continuationEnter=0, no RESUME_TRACE, result 42, destroys/token-release exactly once (the Step-27 fast path preserved inside the pending artifact). (10) Obtain control in the same module (logs/run-obtain-001.log, pending fixture): bridges read/isCompleted/result/release/register/tokenCreate = 1/0/0/0/0/0, handle to the still-pending task, Pending after return and after forced GC, release 1 then 0. (11) Same-path sensitivity (identical argv/input/output paths, signatures, bridge and the same pending-host binary; only the readValue body differs): call body runs the full pending route with invocations=1/result=42; const body (`return seed + 35` / `return 0`) gives invocations=0/bridgeRead=0/result=42 with no BRIDGE_ENTER, no coro in IR and all-false capability. Recorded caveat: the host MODE differs (pending vs nocall) because the caller ABI differs (coro handle vs plain i32), so this is a body-sensitivity control, not a single-variable runtime control; execution conclusions rest on the main traces and lowered IR. (12) Preserved integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26/27 compilers, observations, fixtures and samples hash-checked unchanged. (13) Refusals/binding: ten probes exit 1 `unsupported` with no output (suspend modifier, task-as-Int, await on non-task, unknown call, await in return expression, Reader.OtherAsync, two awaits in one function, suspension-capable call inside a direct-await function, missing metadata descriptor, tampered descriptor). (14) Verify 124/124 PASS (logs/verify-step28.log sha256 96cfcbdabdf2bf596e68c747fbbf79716108478818faeccb464e2ecf11bae506; first pass 122/124 preserved — verifier-only defects, candidate unchanged; probe-opt/smoke/first-runner failures preserved in logs/); compat + task-start PASS, backward-compatible (delta confined to .pdca/).
- Counters: Cycle N=28, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step28/). Step 27 closed N=27/r=1/n=1/3 @69ac3dd47789e5d2e92dfcd783ee03547cb8465c preserved (fast-path slice only accepted, static capability judged separately from runtime, pending explicitly refused not suspended in that artifact, #105 whole NOT accepted, campaign not done); outgoing Step 27 writer ses_d47576f4cffeF5IoT97Waa0QDs idle/manual, no live handles. Step 28 opened by fresh sole writer ses_d4745dc82ffepUc9HpVyMiTQq8 against the primary-attested boundary pair sha256 9ba9e49f63781e64e1108588f5efccb8596f823f28eebe681b4b9be7a155c008. CHECK r1 not accepted (evidence-only) at the same counters; round 1 spent no attempt and changed no counters.
- Defect history: none confirmed for Step 28 (CHECK r1 finding 105-PENDING-1 loop-dispatch is an evidence gap, `unverified`, not a confirmed product defect; round-1 investigation recorded on the unchanged candidate). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d4745dc82ffepUc9HpVyMiTQq8. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 28 pending slice, unchanged since freeze; pins parsed from the pending packet and re-verified at packaging, plus prior-CHECK/round-1 files and post-packet bookkeeping scripts):
  - observation-step28.md sha256=a3f3541d0d6e5bd51dda6fed23d18810aa5d96ddf8a64f046ba15d7c11a422ce
  - do-report-step28.md sha256=3bc08fa09acb5d408884350dec7b76548815f1a94ac55e322d42b88d81eab866
  - run_step28.py sha256=eef68ff64991cfcbc26dd35a48cb947adbceecc373a4d2f9713eceed19b4d9ce
  - verify_step28.py sha256=187bb8d4e319871663c952cf74ff3700461c563b534cf30ee2a1d10f5cf4b979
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
  - host/Program.cs sha256=802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e
  - host-completed/PendingCompletedHost.csproj sha256=9ce7d1e612a211c4d5cdeba1bab9f4ee77290d45ad4ee86a629cce0ab7f8c49f
  - host-pending/PendingPendingHost.csproj sha256=1be5490b6d0196cfee7603ce654d371283ac886b8bef2666c0c399492475545d
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step28Inspector.csproj sha256=f31c812a6abe7478bb1c678c61c3899551d9cb004e40202075bf70285d8c46c1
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
  - logs/artifact-manifest.log sha256=98d0252541904840520a4c4540857af4eebcd3bb895639bbf8b8ae6916753cbc
  - logs/build-fixture-completed.log sha256=ddd85f1b030f14ae26f96bbc3527ddef3001ab7eedbba4b5e060ed9a65f88580
  - logs/build-fixture-pending.log sha256=790adc97da6e5d59f4f507556a2a44a9171efaf8e7cf870fb4c4ac74dd543543
  - logs/build-host-completed.log sha256=be3caafe3056ba49894a3ff7a3eda2e57487a76690ffad21a71ae5e0a6422ab3
  - logs/build-host-pending.log sha256=4eab70383bd23d07177e213d0b81ecb4c23ed2e87800cb835c244d7badbc1551
  - logs/build-inspector.log sha256=09302c2dc0ba9e6754060def09e41c93d68a839c88c33e6d19028d0711b70b34
  - logs/compat-step28.log sha256=76626597128b1a9a71f1d2a427e48809564628a5b6af46406d66338d0ba1bed0
  - logs/compile-int-v1.log sha256=d3beb6a4f8deefe42b7b9ecd8d561da3ca96d656580f6a9a3b6147767cd7c3cb
  - logs/compile-int-v2.log sha256=4eac42116823a39282c00d6cc44a384dbf91116722f5149df7199b7faf227319
  - logs/compile-no-metadata.log sha256=c37f9e8d9dc0535ceaa22cf3532ec483e383dc71de180300a8d2f7cae75082d1
  - logs/compile-pendingawait.log sha256=1fe42a0a625ab70ac78e1789bba1bf2b34ecaeffe2ce59fb4f6e759fd2e244e5
  - logs/compile-sens-call.log sha256=96b8489ebc6a9a0257419c4e84a3dae25e44026086af5f5ef70b71fd7457ba1b
  - logs/compile-sens-nocall.log sha256=7f81633f7cc556599de37b87dc2868442b078cbbe832c4544ed57d4e7231a3ab
  - logs/compile-tampered-metadata.log sha256=c65901f6019039c1bc22952cfede081b80b44b805afe468fd73b2060d0bf4f68
  - logs/compile-u-await-in-return.log sha256=a1e15bc11887f64e055e9a0ca7d021450f46b1dda2ac9f3a47d3637829f5b332
  - logs/compile-u-await-non-task.log sha256=d9fb030b94aeea497e88bc4e432d740e2e44bed68ff94cb97a79ca2c5c162c30
  - logs/compile-u-other-member.log sha256=b39db9ed21414d141a099cea92af84b22dc00dc7fbf33b6d7542601162644032
  - logs/compile-u-suspend.log sha256=907a8dcd799eea85ed43086683315601d8de7bd82e39caf6f0aba5d6d20f903d
  - logs/compile-u-suspending-call.log sha256=89039186a5495131e23aafd68e3ec2fe79eeb92411bd9a9f26a3c398d71e4956
  - logs/compile-u-task-as-int.log sha256=df18541252aeede3086d7f2b145f3b1aae4bbbde2b1a77f91199998005b23809
  - logs/compile-u-two-awaits.log sha256=8b8f3c3f25a053cc4d73941f156c04a105d355292fea34c37d8cf8287b5edba9
  - logs/compile-u-unknown-call.log sha256=19dfb21f091bdc946c583837dee2661de5c17f5329d9d951c0dc5fe2219b2389
  - logs/env-dotnet-version.log sha256=1e433593de12b9281be27b1520d7e8fdfaee3bbcf0d5086ec2bc8523a11c55a3
  - logs/env-gcc-version.log sha256=c7192bd9258508db972cdc27a742cd6189e0db0c120f337116e11cbb852dffe4
  - logs/env-git-branch.log sha256=fa9afff683c50b0a3ec77ed09303ab68dc445c51313216d894f182e2aa752a86
  - logs/env-git-head.log sha256=f3da6b35d2f3127402b6ef2e362537f716bf8a42ed114470de8a1ccd3fcc6a62
  - logs/env-git-status.log sha256=2328373dda3e56d2b6892e50da0011aed45f162b6f61c6eb7997f54be52adbaf
  - logs/env-git-toplevel.log sha256=0b95d809ca463d87e3152211dbf5c88d5e9c66faa0d6e92c5f3c3a8fd22c4152
  - logs/env-llc-version.log sha256=527c590ba2065bbd3631086a204ac20edcee86337afe498ef2d912932aea5972
  - logs/env-llvm-config-version.log sha256=2767fa80fdf9d50f1d1c4357aed90c164e5026145f20c721b83df0af1f3e57f9
  - logs/env-opt-version.log sha256=d28282b46bdf7b2b834761f261246edd7c48c1560d0f4449fac02c54eb2e9e69
  - logs/env-python-version.log sha256=b83659abf3e895e149cd7ffed00eb6ad5402e7fda3b8964ddce80c4a10f5f3ff
  - logs/env-tool-identity.log sha256=f2b2fd07f97cfb949c75f1755b7cb8a16ca51d2efe28ebac07ae95c9a65a3765
  - logs/first-smoke-failed.log sha256=d052eab32e13edc539773d1d47d0a4d2a951436dfdf61143f1f560e8cd46838e
  - logs/int-summary.log sha256=3616ae6a3484ab20903307a71096eedfa451d676c6087100c33676b16f472f95
  - logs/link-int-v1.log sha256=f455022613a72aad601c539f00b77a6278dac677a7321acb3996bd12bb01091e
  - logs/link-int-v2.log sha256=b7dc2abb2b75356435ec683a1d9d6a2000b2a84a742a82e2b5d27434416210d0
  - logs/link-pendingawait.log sha256=2ac3c4669460ea23ed122b6b37c598544827a8e0d520d08979bd99eeadfb224e
  - logs/link-sens-call.log sha256=15f3ac4826eef2d7b0f70c432ebc6a1dd87a16232614baa13d9e2de6d28b3cd3
  - logs/link-sens-nocall.log sha256=6acbf6e1d826d0ba090d28722f883f0d12d8bef51b3bc9cc7a5954a0ff5031e2
  - logs/llc-int-v1.log sha256=226af5751267ce7b31359c860cd957316be79cd84d6263eb23fa01b4e4b82a8f
  - logs/llc-int-v2.log sha256=2d96f3f243597f2613d9408dda24585df54443ea555913603afda654e16d5bef
  - logs/llc-pendingawait.log sha256=adc023b1c317bc325dc82f7d08d7c536ff2b01b306c77305846efaae502fb50e
  - logs/llc-sens-call.log sha256=37e7980efc176ae1677a89914ea1c33aa82d925d32e55b7183612ebb97216cfb
  - logs/llc-sens-nocall.log sha256=f6ad3b9c4b3f19c1e5bf86a9e842247eb05e3823de01f46480ee1474e5859b17
  - logs/metadata-blob-compare.log sha256=25fc86c6aba163cfa2bb861575d7a1db8e6022c64f4f6950a2dea905df8f6feb
  - logs/metadata-inspector-completed.log sha256=ca00d9dc7da829c55415a9e603386b307c703e8a1cbec2ac5028d538f01fba4d
  - logs/metadata-inspector-pending.log sha256=7fc81aa0b0a819df9b5ee65ed9215f198f4c693d31b25abb0719b95cbf179ba7
  - logs/metadata-inspector-step24.log sha256=34e4eac414827384ee36dca3ef34c249fba6cf5f909412deea631305e58b0138
  - logs/nm-int-v1.log sha256=7370540fd8fbc61444ff6b419715e29a4f6ed66bc82d68807b75772bc785ac78
  - logs/nm-int-v2.log sha256=be9ed42baf156bf667d34cda576fca7b6a52ed442914551cb9c53d59a7ed2a88
  - logs/nm-lib-pendingawait.log sha256=6ba5cbe3667ac85f8f2b2bd4b432bd046ec70409a97a70be635d1b1ad2f8e17e
  - logs/nm-lib-sens-call.log sha256=f5d83cb909b9569822364b19c6b26205b1437408a612f737784cc629dffa5f57
  - logs/nm-lib-sens-nocall.log sha256=1a8fc1fffc740268d11b9b781a5491fe4ca480c48c7d41331a75f233c41f2560
  - logs/nm-pendingawait.log sha256=a9837908e0e1cd3cd98c8e2aaa934ef9573d02dede9ad0284c5c1b6aba6a7c5f
  - logs/nm-sens-call.log sha256=2ced60048cf66dee344e6fd66e6ba960a26fd0f8feb5ef4c95ad5b34a0c741dc
  - logs/nm-sens-nocall.log sha256=de31ae491941b401dfb66038637f290a2ab2477caabf7cf6ce9ee3d5a32834ff
  - logs/objdump-pendingawait.log sha256=a45ab3b78e3cdd96654c4f41a88be95465b203098b46c3b735d2fdc8ab398c86
  - logs/objdump-sens-call.log sha256=e335b5637f539893b6b734eb65e3f02536ac48b2bb3f6da5fb251901f3e70fdb
  - logs/objdump-sens-nocall.log sha256=d340ea9047900a00cb5a00410e540313667590e623862fba0ac2096098c2b262
  - logs/opt-lower-int-v1.log sha256=4bc39fcf0c1c97809a60419abafd6ead5990a3f8e4263d541acc5907ebd35f8c
  - logs/opt-lower-int-v2.log sha256=b3ac8241524795762b35adfdc3054afabfbfa8a7913eaa7517a6953a2de66559
  - logs/opt-lower-pendingawait.log sha256=841082f239f92f6a8521183f565794593cfcdc99bc2b2e3e22cae7aff9cbe8d5
  - logs/opt-lower-sens-call.log sha256=44de33eee05783ab6aaed511e5607c70777b8f67b36294516a38cb7022a64409
  - logs/opt-lower-sens-nocall.log sha256=6f9c9f70a70cdc47d66427b8cb796e05d177be001e7aad3e9b9c15a61e948625
  - logs/opt-verify-int-v1.log sha256=da30969bb278a14f3b7b570e304b30c3241b6a3a0f35fe5b80c8ce70654db807
  - logs/opt-verify-int-v2.log sha256=379fca9fe14ebd6b3a9a2335b4cb39f5b41d258084aefa5803ddb994efe5f7a3
  - logs/opt-verify-pendingawait-lowered.log sha256=3d0223cb04a3f388a9f645bc2933748a1b1fefaa00f196fff565428465b093b8
  - logs/opt-verify-pendingawait-pre.log sha256=c24469e94a2dde03ed7849a724dfd1ed395f887ed6e2974583be3f0006ce5cc2
  - logs/opt-verify-sens-call-lowered.log sha256=dbcbfa4293ec46360cb206c0e717287d062354932ef6584cbd83fc384744ba6d
  - logs/opt-verify-sens-call-pre.log sha256=934a0f1423e419fe410b8ac3f5811e7a6b8190467b703ccd7a45d6fd2aef748a
  - logs/opt-verify-sens-nocall-lowered.log sha256=73a9efe11c9920111c04cc229021e9d10237f11a214f2c0360407e5135f7743c
  - logs/opt-verify-sens-nocall-pre.log sha256=7961d59acf4abaf8e0f2dc54c136aa2197b9546a0ff38fb751dc47eb28c2baa3
  - logs/pending-summary.log sha256=3ce08099dd2a95bfbeadec5a1a3d1aca391e3924cfe99bad790d8f9104848412
  - logs/probe-opt28.log sha256=acb30a1dcad798b1dc5e8cf4014412821433e532badaceff20299a6b3060c084
  - logs/run-fastcompleted-001.log sha256=7c173bd388782fdb6a0d7854728b2955ea68803f876579f980f1b5092a3e7fb8
  - logs/run-native-int-v1-01.log sha256=09d0d0048113342106d341a22437ab7de360739a52ebbf55b76671e56acee695
  - logs/run-native-int-v1-02.log sha256=a8ec2594690cb199f752e971d8b9922f93df8f6ba214d629b62c2e303779135a
  - logs/run-native-int-v2-01.log sha256=7facbbcbaa057f4e2dac18916a2808f1af3364a6af54e34c72e203b7b3a3f46b
  - logs/run-native-int-v2-02.log sha256=a73117e611a8dcb750eb370b16cb67193aef2878c55f2daafb241bd9fcdc9e04
  - logs/run-obtain-001.log sha256=51ff5d682839f2c1be300ac93126a63fb0ae967dcc64c091e3a6df62d41b8c1b
  - logs/run-pending-001.log sha256=0b2f04408c74294d115ec25ba4b323d4247a106e8521ff08ff1c0cb325902a0a
  - logs/run-pending-002.log sha256=bf8704dfe523af34cbf4e4cf7aa18a44e673e74d3b76e1e8180c04a478980e7a
  - logs/run-pending-003.log sha256=c1480abced75f0dedf9badb68c5593bf08bfd9779df99d1f16064617ed2ca450
  - logs/run-pending-seed0.log sha256=ff79f31ec62861a21debf5f3b8d7ea198e388d492e3f6a4f1a88003838c110ac
  - logs/run-pending-seed10.log sha256=39e74586a6b94bcf5366fb9e9df34307cb970c2b1a35295684e439d1968c210e
  - logs/run-sens-call.log sha256=6891a5cf0bd057cb82ee645851636a6213df0123659df44ad1c439cea91bd828
  - logs/run-sens-nocall.log sha256=f24d9b13a72c64a1fe601d301fbcdd8c13fdcd1ee0e427022c437bc0c480053b
  - logs/sensitivity-summary.log sha256=884e202b6b110a139744d28f7c2902d3eeb0ae89aca973a82d62815affbac7ec
  - logs/task-start-compat-step28.log sha256=7d84f3049784b09314a39aa6688978bf3392771fec38f2d851bc5cf1123fc8f0
  - logs/unsupported-summary.log sha256=30207fc1dc8eedd3261fa86d06dd8243eb65fa898deb5b0e113890c508637efa
  - logs/verify-step28-first-failed.log sha256=66b17aa268e94ff7156a8f84ab75589356e3309dc9f51d5b5475ec5a87988787
  - logs/verify-step28.log sha256=96cfcbdabdf2bf596e68c747fbbf79716108478818faeccb464e2ecf11bae506
  - build_packet28.py sha256=cdae15dd6a4402cfd890ce2db585dd9cfccaf3ed83bc7eb2cb7e98cc351468fa
  - verify_packet28.py sha256=19f29db8af2efa5609002a23f2fccfee916d0d0bf3584c05652e09e32c4f4c26
  - make_ready28.py sha256=59315a914c5e05ea8cb0f6112fc154c8a21ff9e32da8fb1eb48d67880eb5e723
  - build_ready_receipt28.py sha256=6b6c79e299124bc14421dc31096ec5360a4e90a622c8262657e9371104b8dae7
  - freeze_status28.py sha256=bb20876337f3c0ad8a1f45f02a8e3875141d02a10f3730510df415896f27d7e9
  - copy_checkpoint_freeze28.py sha256=a2d3bb9546caf92f3fa977eed1ee25dfe3b2cd5264524c01683405a9ce9d4677
  - check-report-step28-r1.md sha256=0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f
  - step28-pending-loop-dispatch-round1.md sha256=dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37
  - round1_status28.py sha256=7fe590f2123dfa1aad11853aedfdd728ad522d8a5d82573a7981f366850f11ad
  - copy_checkpoint_round1_28.py sha256=dcf655f4f9aff4c044393bc72b1bdab46cbe96de5f730c5175ee22c61a936f78
  - make_recheck28.py sha256=ca2b731bd27683a5834dbd154350394046f4cb578f5deb919d2c850fb3412870
  - build_ready_recheck28.py sha256=bca7f1d955a9062728561af10405d487bda3c508fb23e86b15c48baa4d31dfc2
- Evidence pointers (full logs under evidence root, not summaries):
  - check-report-step28-r1.md — prior CHECK r1 verbatim (not accepted; 105-PENDING-1 unverified loop-dispatch, 105-PENDING-2..4 met, no product defect confirmed; route CHECK→DO evidence-only round 1).
  - step28-pending-loop-dispatch-round1.md — round-1 read-only investigation on the unchanged candidate: frozen host window lines, absence of any dispatch mechanism, trace identity limits, considered routes (existing modes / probe host / external instrumentation / repeats) with rejection reasons, and the exact stop conclusion (a rerun cannot produce loop-dispatch evidence; a host change would be required-deliverable work outside evidence-only).
  - observation-step28.md — route, fixture/metadata binding, capability + pre/lowered coroutine IR with seed spill, ordered pending traces (register/suspend/yield-ack/loop-progress/gate/continuation/trampoline stages/reprobe), lifetime/destroy, fastcompleted/obtain/sensitivity controls, integer slice, refusals, preserved first failures, pinned toolchain/recipe, limits/non-claims.
  - logs/pending-summary.log + logs/run-pending-001..003.log, logs/run-pending-seed0.log, logs/run-pending-seed10.log — canonical ordered traces (pending at yield, outcome held through 3 loop-progress events, exactly one direct trampoline resume of the same frames, 42/35/45); logs/run-fastcompleted-001.log — completed fast path same module; logs/run-obtain-001.log — Task-only control.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/{call,nocall}/ — same-path body control with preserved artifacts incl. capability JSONs.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/pendingawait-capability.json — exact resolved CLR declaration on three assemblies + inferred capability.
  - logs/compile-*.log, logs/opt-verify-*-pre.log, logs/opt-lower-*.log, logs/opt-verify-*-lowered.log, logs/llc-*.log, logs/nm-*.log, logs/nm-lib-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per stage; logs/unsupported-summary.log — 10 rejections.
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes (LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH, dotnet SDK 10.0.401, gcc 11.4.0), Step 24/25/26/27 preservation pins, artifact provenance.
  - logs/probe-opt28.log, logs/first-smoke-failed.log, logs/first-runner-failed/, logs/verify-step28-first-failed.log — preserved first failures (new-PM opt names, host build errors, runner marker/mode/path/pin defects, verifier defects).
  - logs/verify-step28.log — 124/124 PASS independent recomputation from logs/artifacts; logs/compat-step28.log and logs/task-start-compat-step28.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step28.log — original freeze cp/cmp exits 0, both sha256 163f8b82…ac5b74c83d9db99, sizes 1135804/1135804; ../logs/external-checkpoint-copy-round1-step28.log — round-1 cp/cmp exits 0, both sha256 b0770302…eda7e2928b1f0, sizes 1144762/1144762; round-1 pair attested above (literal).
  - do-report-step28.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route and the interop boundary); experimental subset forms (`task.await()` as whole val initializer, `OpaqueTask`, token layout, capability JSON) are documented prototype syntax, not a language claim, and the documented subset admits one await per function and one propagated tail-call parent; exactly one controlled ordering is proven — the fixture gate holds completion until after registration, suspension and yield acknowledgement, so early/inline completion (including completion racing the register/suspend window, where a continuation could in principle enter before the suspend point) is NOT checked and NOT claimed; races of completion/cancellation/release/destroy, failure and cancellation paths, GC stress/concurrency, and measurements are NOT asserted; the continuation thread differing from the loop thread in the runs is recorded observation only — mandatory A→B migration is NOT credited; token/bridge registry and host handling cover one token/handle cycle per process; the trampoline reprobe in the host is a diagnostic claim-guard probe after done, not a delivery mechanism; the link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine resumers table. Round-1 limit (the recheck question): the frozen host polls Task/token state between yield acknowledgement and gate opening and processes no queued work there; producing loop-dispatch evidence would require changing that host (required-deliverable work), whose route CHECK is to determine — no such change is included in this frozen candidate.

<!-- end CHECK handoff -->
