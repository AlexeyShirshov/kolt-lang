# CHECK receipt — Step 32 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=32/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-32 freeze checkpoint pair (N=32/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5561901c5beaa8f80be07879dc467ca1cf0b8daa36e7b9fa207affb075094ac4 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1387681/1387681; mtimes 2026-12-28 00:45:16 +0500 / 00:45:16 +0500.
- Git: ahead 1 (step-31 local commit 531a2aa4e, not pushed); only status file modified-uncommitted; no step-32 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5561901c…b075094ac4, superseding 796a7a78… pair.

Proceed with independent CHECK of the frozen step-32 candidate (cancellation of the same Task after yield confirmation produced exactly one terminal canceled outcome with no successful value delivery; executor checks 132/132 as reported; resources retained until cancellation actually completed per plan). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 32 boundary (complete, verbatim)

# PLAN — открыть шаг 32: передать отмену CLR Task через native ABI

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 31 закрыт (`N=31/r=1/n=1/3`), чистый HEAD `531a2aa4e2dee710e9e758b7106fb40aabcd8e94`. Принят только путь `подтверждённый yield → Faulted → один native fault`. Отмена того же ожидаемого Task не проверена. Однократный release и отказ обращения к retired token на шаге 31 не доказывают безопасность конкурентного доступа или переиспользования адреса.

## Результат и приёмка шага 32

**Один воспроизводимый сценарий отмены pending `Task<int>` после подтверждённого yield:** `await` из фактического Kolt-исходника получает терминальный исход `Canceled` через прямой CLR → native путь. Отмена в этом сценарии не конкурирует с успешным completion или fault.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-CANCEL-1` — из `105-P1..3`, `105-E1..2`, `105-D1` | Сгенерированная корутина ожидает реальный pending Task и возвращает управление loop без ожидания или polling. После подтверждённого yield управляемая отмена переводит **тот же Task** в `Canceled`. Его managed continuation напрямую вызывает native C ABI trampoline с opaque operation token; после единственного синхронизированного claim возобновляется та же frame. | Исходник, generated IR и события запуска связывают Task, yield, запрос отмены, фактический `Canceled`, token и вход в сгенерированное продолжение. Отмена только continuation, синтетический статус в хосте или подтверждение запроса без терминального состояния не проходят. |
| `105-CANCEL-2` — из `105-P3`, `105-E2` | Сгенерированное продолжение обрабатывает исход отмены. Нативный вызывающий получает ровно один терминальный `canceled`, различимый от `fault` и `success`, без успешного целочисленного результата или managed unwinding через C ABI. | Состояние CLR Task, переданный через ABI исход и результат у нативного вызывающего связаны с одной операцией. Это отличает доставленную отмену от generic failure, начального значения или завершения только в хосте. |
| `105-CANCEL-3` — из `105-P4`, `105-D2`, `105-E2` | Запрос отмены сам по себе не освобождает Task handle, token или frame. Ресурсы действительны до последнего использования и освобождаются ровно один раз, без повторного resume, concurrent destroy или использования retired token в проверенном сценарии. | События завершения Task, claim, resume, последнего доступа и cleanup привязаны к тому же Task, token и frame. Команды, версии, target и exit codes позволяют воспроизвести жизненный цикл, не выдавая его за доказательство общей race- или GC-безопасности. |

DO выбирает способ управляемой отмены и представление исхода на ABI; CHECK — доказательство. Сохранить принятые пути. Для managed await остаётся прямой trampoline без libuv wakeup, выделенного ожидающего потока или Kolt scheduler; loop-affine работа остаётся у владельца loop.

Шаг не засчитывает миграцию при отмене, гонки completion/cancellation/release/destroy, поздние callback при teardown, ABA, GC-стресс, измерения или смешанный синхронный прототип. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=31 → N=32` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 32 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 32 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 531a2aa4e2dee710e9e758b7106fb40aabcd8e94.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 32): .pdca/issue-104-105/rv1/step32/.
- Counters (from status): N=32, r=1, n=1/3; contract rv1. Step 31 closed N=31/r=1/n=1/3 @531a2aa4e2dee710e9e758b7106fb40aabcd8e94 preserved (accepted only the ack->fault ordering: same Task Pending->Faulted after proven yield acknowledgement, one terminal native fault code 31031 bound to the fixture InvalidOperationException, no Task.Result access and no managed exception through the C ABI, DT_TEXTREL confirmed non-blocking; cancellation of the same awaited Task NOT verified by accepted materials, single release/retired-token refusal on Step 31 do not prove concurrent-access or ABA safety; #105 whole NOT accepted, campaign not done); outgoing Step 31 writer ses_d470c04f8ffepuYeOQem3eu1zX idle/manual, no live handles. Step 32 opened by fresh sole writer ses_d46fd8b54ffeaTfnY80z6zRxF6 against primary-attested boundary pair sha256 796a7a7889f764c405bd508b13f9543c3dc6492edb573e4e3c60e402c124978d (cmp exit 0, 1357656/1357656). Defect history for Step 32: none (no prior CHECK/fix/recurrence); campaign history preserved (accepted Step 31 fault path, Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 32 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Passing a genuinely Canceled CLR Task across the ABI without a managed exception crossing the C ABI boundary (105-CANCEL-1..3): real Task<int> awaited by the generated Kolt coroutine goes pending -> terminal Canceled only after the proven yield acknowledgement (a cancellation request alone is insufficient); direct CLR continuation -> native C ABI trampoline via opaque token wakes the same frame exactly once after ack with one terminal canceled outcome distinct from fault and success, no false integer result; handle/token/frame retained to last use, the cancellation request itself releases nothing, exactly-once claim/release/destroy, previously scoped retired-token protection; no credit for migration on cancellation, cancel at other orderings, completion/cancellation/release/destroy races, late teardown, ABA, GC stress, metrics or mixed sync prototype. Retained Task-only, fast path, pending success, handoff and fault paths preserved; on managed await direct trampoline without libuv wakeup, dedicated waiting thread or Kolt scheduler, loop-affine work stays on the loop owner. Full #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CANCEL-1..3, from 105-P1..4/105-E1..2/105-D1..2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 (successor of accepted Step 31 compiler, preserved hash-checked) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/fault/cancel/Step24 assemblies). (2) Generated protocol: Step-30 single synchronized claim point retained (internal @kolt_token_try_claim_resume, the module only cmpxchg on token+24, also exactly one in lowered IR; both entries retired-check by pointer value before any dereference, seq_cst flag store, fence, claim; deferred stage 4/5, claimed stage 6, refused stage 9, retired stage 10), Step-31 fault branch retained, Step-32 addition is exactly one expressive step in the resume segment: probe_after first, then kolt_clr_task_is_canceled branch BEFORE the faulted query and BEFORE any result extraction. Success branch extracts/releases/computes seed+value storing outcome_kind=0/outcome_code=0/cancel_flag=0 (+72/+76/+80). Fault branch calls kolt_clr_task_fault_code, releases once, stores outcome_kind=2/outcome_code/fault result -987654321. Cancel branch calls kolt_clr_task_cancel_code, releases the handle exactly once, stores outcome_kind=3, outcome_code, cancel_flag=1 (+80), result=-987654322 (+16) and never calls kolt_clr_task_result_i32/fault_code and never computes seed+value (block-verified in pre-lowering and lowered IR). (3) Host cancel ordering on dedicated loop-owner thread A: generated coroutine observes the task pending (single is_completed query completed=False), registers the continuation on the opaque token, probe_before on A, genuinely suspends and returns; host then proves the yield acknowledgement FIRST (kolt_token_ack_yield -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0), pumps 3 loop-dispatched items while Pending with bridgeRelease=0, prints HOST_CANCEL_REQUESTING taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0, and only then requests cancellation of the SAME task via fixture RequestCancelPending() (CancellationTokenSource.Cancel(); the fixture token callback synchronously transitions the same TCS via TrySetCanceled(token); the method returns 1 only when the same task is observed IsCanceled; HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled acked=1). The CLR continuation enters on a threadpool worker with antecedentStatus=Canceled for the same handle/taskId/token, calls the native trampoline directly, claims the single resume (origin=1), probe_after in the same frame/token on the continuation thread with A alive; the cancel segment maps the terminal Canceled state (TASK_CANCEL_QUERY/TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031) without accessing Task.Result/.Exception, then releases the handle (first and only release strictly after the extract), and the trampoline returns -987654322 normally to the managed continuation. Runs: cancel seed7 x2/seed0/seed10 all exit 0 with result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelExtracts=1, resultExtracts=0 faultExtracts=0 bridgeResult=0 bridgeIsFaulted=0, exactly one claim/resume/probe pair/cancel extract, live reprobe refused stage 9 with the same canceled result, destroys/token-release/handle-release exactly once, retired probes of both entries refused INT_MIN with unchanged retired claim snapshot; process exits 0 with empty stderr and no unhandled-exception text. (4) Controls earn no cancel credit: fault regression on the same library via FaultHost (result -987654321 faultKind=2 faultCode=31031 outcomeKind=2 cancelFlag=0, cancel query negative bridgeIsCanceled=1 bridgeCancelCode=0); after-mode success regression on the same cancel executable (CompletePending; result seed+35 outcomeKind=0 cancelFlag=0, exactly one result extraction); fastcompleted same module result 42 claim=0 with zero fault/cancel queries and no probes/registration; obtain Task-only bridges 1/0/0/0/0/0, pending after return+GC. (5) Same-executable receipt: cancel_predicate32.py accepts cancel traces under cancel (exit 0), the faultreg trace under fault (exit 0) and the after trace under after (exit 0), and rejects cross-mode traces plus fastcompleted/obtain controls (exit 1) although the three traces print result=-987654322/outcomeKind=3, result=-987654321/faultKind=2 and result=42 (logs/regression-*.log + regression-cancel-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1/result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER (host MODE differs cancel/nocall because entry ABI differs; recorded caveat as in Steps 27-31). (7) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet TrySetCanceled(CancellationToken) transitions to Canceled, token callbacks run synchronously inside Cancel(), IsCanceled/Status report terminal canceled; cancel extraction therefore reads Status/IsCanceled only and managed cancel callbacks never throw), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-31 artifacts hash-checked unchanged. (9) First runner pass exit 0 failures=[] (no preserved runner failure); first verifier pass 131/132 failed only its own first-pass-preservation check (snapshot not yet copied; candidate unchanged), preserved in logs/first-failed/; final verify 132/132 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs and no polling/synchronous wait for resume delivery (single is_completed query; cancel path performs no result extraction at all, and no release before the cancel extract).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46fd8b54ffeaTfnY80z6zRxF6. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step32.md sha256=fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c
  - do-report-step32.md sha256=8576432bdfcb6f4c8b6ea6c1332ce5f58d1cc0f450beabd26a6cbccc3292926a
  - run_step32.py sha256=69ef395293aa03717b108d8f0100d76991b2fe34684730af1a6e3c9e9dbd2470
  - verify_step32.py sha256=04b8c4866bcb2775bae30d63bf0f885fa22e0682d3a5de31a5629f3f6a7f4306
  - collect_compat32.py sha256=c29a36af19e7bb93ddbbde3218d99493a74f8fea47dc3198980cb3c07a1cbd09
  - cancel_predicate32.py sha256=473a12053616e94883dea7f7af5d2dbc1a5061778124c928cbf86d776ebd65c9
  - open_status32.py sha256=dfcc1b9bd0ff72e5afea3422a16338577f0f7b431ea01ba660289156f33933a2
  - scaffold32.py sha256=65b8c48e95357f34fcf487e827509e7ad3c555c3f505b6b9d2fca3b897515e98
  - adapt_runner32.py sha256=731edcb0350ec9c46c18eed34155438ee2aa5e5ebfbf36c96ce7a79ca78d8453
  - adapt_verify32.py sha256=226bcdc99ca12631f30a3f761444d309ef9d58f931d5a84cd3e0dcf13fd3ce4e
  - fix_adapt32.py sha256=781aa98a270d6da4dc16801f656d356acbf09a469e7610025bde7360447e1e53
  - make_packet32.py sha256=9638fb36cfe9a11c5303e2488067fadd411fbe795df8e1de127b41c63790ad9a
  - compiler/kolt_cancel_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - host/Program.cs sha256=057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step32Inspector.csproj sha256=78c2053e1776ee922e52ed4ea942655a3c0e9122863e3485272a1dcdcd6830c4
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
  - build/cancelawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/int-v1-lowered.ll sha256=b43933db3a1100586834c0c123d85ccc545a7736bc0c4cf2e18b6d0d4239fc0d
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=0320e7f33b17a162ad53fdd62cbc27d912b0bc5b9216f5ecfc79dca1796f39ad
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libcancelawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=dbc61260ee85534f1aa2080b1f028cef11d1731679fb0d2c68744a8e576a9174
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=0618588fae678cb9dc06831fec9551c04cb42aa476ffb5e63139c6d2bb3297db
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/libcancelawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=011ac7ce565a5aaa4c03ba87945ba7d58968234807e17416806bf9f3e3305e4d
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libcancelawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - logs/artifact-manifest.log sha256=14635b976493d7753f30a76cf49b7a4d735bea16ba88e85959e28d6157a5a0a0
  - logs/build-fixture-cancel.log sha256=24b1cfd8ba2e69e7eab3a57b5dc120ef9d128636be2079ff75d374ae8ba0af93
  - logs/build-fixture-completed.log sha256=81f5e5c25e43deccdf99e675d741b1aac58b5369852eb8b58101d92c75139806
  - logs/build-fixture-fault.log sha256=b4cdf345d01f023a468f037d04da3721a946b7b2da370e7f5f50a3ebff1fdfa7
  - logs/build-fixture-pending.log sha256=b981ca177cffb5eadd8a06c0ac481088ba682d61e7d94d48a8789dc1034ba370
  - logs/build-host-cancel.log sha256=cdbc33c54dc297f2456f07b143ea488e0a11d7193f52ed32f62e13326bb74081
  - logs/build-host-completed.log sha256=7ba703611757edb8e24cf88ead71d4652e8c43f3b912af1e30531cba9806bfdd
  - logs/build-host-fault.log sha256=68014e48d12818f6894e1e07ef8a05adb00c75e41daaecbdee17e828ad8f8f87
  - logs/build-inspector.log sha256=c4bda5f882f08bd0363da78f08d2ca1f17971b51e41855bb1f452a8d7305f964
  - logs/cancel-summary.log sha256=b107e96a9ea7d62ab24b63bdea181bf0afee14cb67272324e4f2bee1fcf8f1e4
  - logs/compat-step32.log sha256=ffb5daa39ac0b6e659308a65bff7f5faf3a69553ff552762fcb3e753baa18b90
  - logs/compile-int-v1.log sha256=f8abdc7d62aa650bf9aa3759bf85fca5c62d2af736d59c544dfc1b7c3d83d444
  - logs/compile-int-v2.log sha256=e4fac83b5e5a1cbb5285cfb2886b2c0cd1bbf8f136414e1bb914a24947686b83
  - logs/compile-migrationawait.log sha256=6ae5d1f15301864c2e96ad0b5c79f95bcace44322d1fe6f513bd926442ba6b7f
  - logs/compile-no-metadata.log sha256=8f07b437990f67f5c6af3a153de6e78d8cc223a02b06d0b5f38bca858e39d912
  - logs/compile-sens-call.log sha256=1c644c08bed4896c5c994a32b782ecba495d66322f73316e55c8a0719adcbc18
  - logs/compile-sens-nocall.log sha256=1de742d9fc14d877971a81160c4155daa0814c0d2703b9b8b54b305a46865c4d
  - logs/compile-tampered-metadata.log sha256=601e0799839f211a24375bc54d93ef4191bc7be059ad199df8f0b68e80f82942
  - logs/compile-u-await-in-return.log sha256=792b96d502f16bfdeb1353034aea2cfcbd26b7a66c732acbcd22de8ad6dbe7f1
  - logs/compile-u-await-non-task.log sha256=5a31184ddee370b08a62d1e842a5532f07944e2be2754d33a4a14d1bda2c4fee
  - logs/compile-u-other-member.log sha256=b908b63766830a9acdfb8a05168b6ff9de3499ff9a22aca2b9c3d7c95e5a2897
  - logs/compile-u-suspend.log sha256=eaa445274829f115bcd7687bd375c5a8aac9b623d56ac8210a541b614caa4809
  - logs/compile-u-suspending-call.log sha256=253cd666d5870f7d7266305de2f52103fea9bf3c11f2304071deedc853c0c02c
  - logs/compile-u-task-as-int.log sha256=1f650c80594b8adffe216ef6ccd8e4dee47ed7a740a1cfe39de4a65f8bb44a15
  - logs/compile-u-two-awaits.log sha256=7007eb568ae3748dc40ab975e36230cc33bd202c629586c3c35d88e0d6643555
  - logs/compile-u-unknown-call.log sha256=6c822818172a2527aeb63723ca95494f269b75a25086c3dbcfd974d5d11c47ca
  - logs/env-dotnet-version.log sha256=a986572c01fdd01978a10b9a8fa93660dc9ad537277b34fb75863d7f498562ef
  - logs/env-gcc-version.log sha256=9428cc7f38fc58cd079106e1670c262f97dcd4ae8ec36bb9b9b6a386f5c5516c
  - logs/env-git-branch.log sha256=e382c5dcbb546edfc06880358332f2d400d23be695cd8bc43095b4204160ae76
  - logs/env-git-head.log sha256=927597e6b7e8d7b1617717b358e3c7274fdb7799fd136214e03181464629436e
  - logs/env-git-status.log sha256=7c977247da5d751d183390ac695a3fc32c01da044299dcb8049a02bd02d8ec8b
  - logs/env-git-toplevel.log sha256=5eb55a4872d83446de81405f5ddcd6cfc1126084c1f3bcf5982d5abe5687891d
  - logs/env-llc-version.log sha256=2fe8434730dda39010fcfab7680763866fcac823678450508a10afe4782c6c2b
  - logs/env-llvm-config-version.log sha256=b19ed17982feaea4597a51d4f95948554ddf6f8c3fca2a5f5e5ec32e320ced7b
  - logs/env-opt-version.log sha256=a438def09e17febf64cb5a23b8dad6ff66d975a3bf47aa3d239d6f66b08521e0
  - logs/env-python-version.log sha256=7af9d58425bb8b8175e93ebcbfe04bcc92bdf5ab18f9f4f28503922cda9e0b02
  - logs/env-tool-identity.log sha256=b7478091efd458e4f2393e8871c10faa816b29fb03b39ba149acd433d9010f05
  - logs/int-summary.log sha256=d9d9d09a5bcff31b959e5c374dfc017cc0581abae8e35f50de94af11827ff812
  - logs/link-int-v1.log sha256=eabf565adee8b2c686928732b4c23831d0b5157f90e8dfdcc8f886e6acdc7fcc
  - logs/link-int-v2.log sha256=2061a15e444eb2126b87a7a6922c44b3d29056df42a10e319ad8417c57569f00
  - logs/link-migrationawait.log sha256=ff2b2d14cc63fc4e82a825f7741b688f8c2180db6f6e3a92cbcbe0b2384c4ec7
  - logs/link-sens-call.log sha256=c98c4c5df24c1a2bec1859b7b7a69019035db042101f07d2927f998e17803a03
  - logs/link-sens-nocall.log sha256=0e9ea5c6b13a07d9c35e42ad80d0b9b67d50a86111957623e4de6caf9543e860
  - logs/llc-int-v1.log sha256=d2e21e64b508751b98747eb03501cd80a4c18952d60506e349ab677b95067d09
  - logs/llc-int-v2.log sha256=35ea475b4ac79e8cdcae9f9d00012ba1153d11a1fd1e00a2623d096c1b65e04f
  - logs/llc-migrationawait.log sha256=7efb0f3bb5b499bf2839bb33d22510ab187e654d7617fa5ea8397ee18649eebb
  - logs/llc-sens-call.log sha256=10d440391bf0736a5691fa4b744e0f5c5f58c24cf002060a7eb6c68848f528ff
  - logs/llc-sens-nocall.log sha256=9a84708f57d862f4e4c890b391b3799a82c0e1d71ec8fce2fcdcbbc086f8877a
  - logs/metadata-blob-compare.log sha256=79596f46c2d26ffed982520c116aee9f19e4d101eeaa7b324b3d42695efc661b
  - logs/metadata-inspector-cancel.log sha256=9c249b5c9c68d30115cd193b39b0aae4bdafad7d0cb1ad19e7df4b0fc252264f
  - logs/metadata-inspector-completed.log sha256=a69eee86937626263e428a68ff56d8f931c9681e62300023a5921347e24fffb5
  - logs/metadata-inspector-fault.log sha256=1c8e3b47eaea6d87379c224cd5fc9a8cb75ebb09f8de2bec80e3ae38a42e88c0
  - logs/metadata-inspector-pending.log sha256=b076e9ce4e98b357a4515e9499a260a1476f6431f1802ea33791f6ba483e74cb
  - logs/metadata-inspector-step24.log sha256=6104d54333f74bbd8611c66efd91cb33334f98c8e6852ace5a40425e79b5e56f
  - logs/nm-int-v1.log sha256=403cddf00a3bc561b50c5b9f709c35c06dec437f8da040c7647770b0c95ee595
  - logs/nm-int-v2.log sha256=004d5cd50950c67c1f7daa23d9e821798d56ee3dd225de7aeb9fd6296a981e65
  - logs/nm-lib-migrationawait.log sha256=364104b598d4a43d1459f3d780d3bc6f9e602c94356ad511ffe8703762bd51f8
  - logs/nm-lib-sens-call.log sha256=3864daaf25109fc4c109760687afb597da51fb194c0c8e5e6d3ef8a1f3ef5bdb
  - logs/nm-lib-sens-nocall.log sha256=8c22fd27a72988021da54de8f99ebd58a0a5414b1d4623a71dd5614519f3f45b
  - logs/nm-migrationawait.log sha256=9817de3e0c436ad6140643a0738df99cf02d792329b44b565d2e8cd884a82b47
  - logs/nm-sens-call.log sha256=08fe69a7fd12397e43e8743f3935b1262e1c5a5c6d16ffd7e554d1ebd051f895
  - logs/nm-sens-nocall.log sha256=0f00015e84475f7069073e6933e5a15744152ab097225c956614b6071b56eab3
  - logs/objdump-migrationawait.log sha256=e83de105467da0778148bc03e8a849ddda660e381d133b14c56706d19c016663
  - logs/objdump-sens-call.log sha256=4c3d33ba7a97cb9c018aa092b61a7ddb0ac7249c835533edd018bbc4e61009b6
  - logs/objdump-sens-nocall.log sha256=57cac099252dfe0748dc6443a6f5e9f4af1bd5b4cae677e0dc2555de9c7cb14b
  - logs/opt-lower-int-v1.log sha256=5d4fb63f486aab8120432d3cc20b38a0340ba9572e2f2097f2ff7563741c7149
  - logs/opt-lower-int-v2.log sha256=738a171583951e93e3fe2523828ce9dec2ea6d47347116e899e3e8cd432ea31b
  - logs/opt-lower-migrationawait.log sha256=0d1ad94bc8973a16f920aabb61221c292b6830eb272c2ca027c44c6ea9a630a6
  - logs/opt-lower-sens-call.log sha256=4c0ce07df6462e70dccc1341f862aadac56c0d780c8fe2d1bedf7f1dc844e61f
  - logs/opt-lower-sens-nocall.log sha256=6092d08b88e414fcf48611da3cdf12341b65258dfccf82a52eae944ed77de622
  - logs/opt-verify-int-v1.log sha256=344535a7bbbbf3543d340f0229e32d62523880a1de6faaa0b9e9e4699acbbe48
  - logs/opt-verify-int-v2.log sha256=dc136b8effd22bd7d58632b9cb10af2296213d519eba4c5e4c1e33c996cd42d0
  - logs/opt-verify-migrationawait-lowered.log sha256=d64a6717268c4332ea0d725b42b9af5300f511deff00416126c4cd462a0cc83f
  - logs/opt-verify-migrationawait-pre.log sha256=ad5b6b26d06b67d36e3ba519a3a328de0a67e677b250c192247b94020da21565
  - logs/opt-verify-sens-call-lowered.log sha256=0fe958d175fe2693cc76cc1b783ebf947dc525d49afa48867aed84e0ab70190c
  - logs/opt-verify-sens-call-pre.log sha256=4daf924b50c154e65682bd5c045514d01af6086c6c034735f95d201c5028a8d0
  - logs/opt-verify-sens-nocall-lowered.log sha256=2180993f72bdfdf931cb10982c266494219cf6497c21a431ce8a9d1a675da72d
  - logs/opt-verify-sens-nocall-pre.log sha256=d42dd20d4b355cbc9bc28fdb12e7de9544b6bf5f1a0905ded95a82b546ef4cd3
  - logs/regression-after-on-cancel.log sha256=3bd3781c09895de13b362299d7e92c56c6ae5af19bfd22ab15da22749ea3bac7
  - logs/regression-after-seed7.log sha256=c05edbfcac518772142e35e49b0da2e878d2486fb45580282c776a8e93f217e3
  - logs/regression-cancel-001.log sha256=b434535730823ac30a5ae4e10a8fad4b38ab4cc361fa6e799fbb63e200efd7e4
  - logs/regression-cancel-on-after.log sha256=b9fa50d45a2825a10c5dd67150d109cfc16f7dad2f3576e97c43969f595f68cd
  - logs/regression-cancel-on-fastcompleted.log sha256=bbe3959f1192a1b129137f73a6a660f7eefd683bec924015aa2360c6c394f9d4
  - logs/regression-cancel-on-fault.log sha256=9c90c82e2cc4e71fa16d1b62ada101065410d3784043b798b78a59c9ef9cdb74
  - logs/regression-cancel-on-obtain.log sha256=6e1e315ce3242b4a500a779d363bd3785ba8621f0cbd39d0b59584ef09416f26
  - logs/regression-cancel-summary.log sha256=c0ecddec1b7573d23d49c0048aa63b56956da67a10e563457d2670ba95b5dd05
  - logs/regression-fault-on-cancel.log sha256=82de375407a8a423db953d09d52a23cc4c24e21c65fb5fc1867d20a5d56064dd
  - logs/regression-faultreg-seed7.log sha256=7570f92a0aeb8a117a62f04ad9273235e06d1ba89dde2482487dbdb2a052f9c3
  - logs/run-after-seed0.log sha256=952a613f71096e67ce2a7abb7549a3b33047dd60390d8a72da0159df95ab1797
  - logs/run-after-seed7.log sha256=c1407cc4c1789da841cbd6040bcebe3f153b26b166c598c94311b9ee6ccf8a18
  - logs/run-cancel-001.log sha256=8142d41a135218d0b3c393f8f847311e9754c4ea8bf0ca061bc06848fbae1cfd
  - logs/run-cancel-002.log sha256=fe0efa224f25ac39c77807c6e34d0319b6ad97d99804509e5366080f99afda26
  - logs/run-cancel-seed0.log sha256=424879286c41f89ba9712a860f52cad17be17e7c49f4bd07b07c072714e64b45
  - logs/run-cancel-seed10.log sha256=834a10866a3d0dad823cae45cf4bef49acc1de30b5581c9081d2002b96123d75
  - logs/run-fastcompleted-001.log sha256=4a4fdb9bd55aeee1ca348bfd0b3fb817e357842c1ad73033c7f99461b6510a78
  - logs/run-faultreg-seed0.log sha256=4a33e4ca6bbe136e979e3f810fa0f36d09f6790f09787fcf93cf191f9ea5e5d0
  - logs/run-faultreg-seed7.log sha256=1d8680907c667be1adc29a9ddef3d6021ca91b0b5fd008186d98e7cbddd72acc
  - logs/run-native-int-v1-01.log sha256=dce7678d12cbeef3d8f314f7c74bb054384f19e2cf171ad8ae02744b6ef50a3c
  - logs/run-native-int-v1-02.log sha256=3fdf3cbc0e2de087edeea62d52fcbdc44f93c0a03551699b7c5611aee554877b
  - logs/run-native-int-v2-01.log sha256=fddbf3ce2e9e5f3f4c4ca403e0c4b99c8e204c800cfedaf1db7a06a408ca32af
  - logs/run-native-int-v2-02.log sha256=3f436c7b7d9c0df1c60b93e8ce547f5785be6f3ff00608e51b1821da2a727368
  - logs/run-obtain-001.log sha256=68e210318ea9a6e25548eac296b3f8bbeb5dbbfd7db970f5d0d0b81427702fac
  - logs/run-sens-call.log sha256=7d5c39475504fff813a66d7b40ce008dab2fe1cd6b3bd72fdd35ca74693d4a31
  - logs/run-sens-nocall.log sha256=2b648e436648a1e52c51875784b9256461c7416a301759eada797bc38e52e6bd
  - logs/runner32-console.log sha256=ceccedb67fbe2102fb196a32d6cf56d43d59ace0315a4c8c20ecc577328a90f4
  - logs/sensitivity-summary.log sha256=8e09511e7913170f00f5f93fd89aa97004905c413aaecdf4ef50dbde01c56b85
  - logs/task-start-compat-step32.log sha256=251c56f1ede37420596389ecd25812b6a018b0ae7671285a98577b008c63734d
  - logs/unsupported-summary.log sha256=7beab5dc9d34ae5705831ff88ae8b170a8e9c6953f380ae84229f4727dad4981
  - logs/verify-step32.log sha256=86bcaacc624839abe6b393f172c254e75056fce09961929ce772d538137f588e
  - logs/verify32-console.log sha256=f5f6c34fde715818fb2f3611658a9ba511b872a2339e597c1d04d67c8870ea69
  - logs/verify32-console2.log sha256=63d4596077ef39582aba46ef7f34d878ed7df53d7fa717bf7a2b9e1729bd4453
  - logs/first-failed/verify-step32-firstpass.log sha256=34f7dd092ee07f5ea568f6fb3d4b60b143416085f78b1e2ed12e6396a9c7c575
- Evidence pointers (full logs under evidence root):
  - observation-step32.md — cancel protocol (is_canceled branch before fault/result, outcome_kind/code/cancel_flag token fields, sentinel outcome), ack-before-cancel ordering with request-vs-terminal-Canceled binding, retention-before-release lifetime, controls, predicate receipt, preserved first verifier pass, limits/non-claims.
  - logs/run-cancel-001.log, logs/run-cancel-002.log, logs/run-cancel-seed0.log, logs/run-cancel-seed10.log — cancel traces (ack stage11/5 first, HOST_CANCEL_REQUESTING with bridgeReleaseBefore=0, HOST_CANCEL_REQUEST_RETURNED taskStatus=Canceled, continuation antecedentStatus=Canceled, claim origin=1, probe_after, TASK_CANCEL_EXTRACT -> 32031, single release after extract, trampoline_result=-987654322, reprobe/retired tail).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction).
  - logs/cancel-summary.log — all cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-cancel-summary.log + cancel_predicate32.py — same-executable predicate: cancel traces exit 0 under cancel, faultreg under fault, after under after, cross-mode and control traces exit 1.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first verifier pass (131/132, preservation-check only; candidate unchanged; first runner pass exit 0).
  - logs/verify-step32.log — 132/132 PASS; logs/compat-step32.log, logs/task-start-compat-step32.log — backward-compatible PASS.
  - do-report-step32.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the controlled-cancellation method and the ABI outcome representation); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly one controlled ordering is exercised for the cancellation path (yield acknowledgement proven first, then the cancellation request on the same task, with the terminal Canceled state observed before the continuation runs). Cancel before the ack, inline cancellation, fault at other orderings, general completion/cancellation/release/destroy races, late teardown callbacks, GC stress/concurrency, arbitrary CLR scheduler behaviour, and measurements are NOT asserted; no migration credit is claimed on the cancellation path (the continuation thread is an observed consequence of the accepted Step 30 claim protocol, and migration proof remains the accepted Step 29 success-completion slice).
- The terminal canceled representation is the DO-chosen ABI mapping (result=-987654322, outcome_kind=3 (+72), outcome_code=32031 (+76), cancel_flag=1 (+80) only for Status=Canceled with IsCanceled observed on the same task; other statuses map to 0 and decode errors to 32039). It is distinguished from the retained fault outcome (result=-987654321, kind=2, code=31031) and the success outcome (seed+35, kind=0) by tested runs on the same canonical library/binary.
- Request vs terminal state: the fixture request returns success only when the same task is observed IsCanceled after Cancel(); host, predicate and verifier additionally require the gate status=Canceled, continuation antecedentStatus=Canceled and TASK_CANCEL_EXTRACT on the same handle/taskId. The first and only handle release occurs in the generated cancel segment strictly after the cancel extract; no general claim is made for cancellation racing completion, release or destroy (the checked scenario is non-racing per plan).
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token) outside the controlled path (no token is allocated between release and the probes) is NOT proven, and refusal in the checked scenario does not prove safety under concurrent reuse.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main cancel traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after the cancel outcome is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after ack/gate and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-31.

<!-- end CHECK handoff -->
