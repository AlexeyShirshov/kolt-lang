# CHECK receipt — Step 35 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=35/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-35 freeze checkpoint pair (N=35/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 262a53ed3cf8b38f78041d436d32993dcd51f6a427d7472818dea030b567e237 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1565113/1565113; mtimes 2026-12-28 01:31:20 +0500 / 01:31:23 +0500.
- Git: ahead 4 (steps 31–34 local commits, not pushed); only status file modified-uncommitted; no step-35 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 262a53ed…567e237, superseding d64074e1… pair.

Proceed with independent CHECK of the frozen step-35 candidate (forced gen2 GC completed INSIDE the suspension interval at the same pending Task; afterwards the same frame resumed exactly once, returned seed + 35 and released resources exactly once; executor checks 234/234 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 35 boundary (complete, verbatim)

# PLAN — открыть шаг 35: проверить lifetime pending await при forced GC

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 34 закрыт (`N=34/r=1/n=1/3`), чистый HEAD `7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a`. Принят ровно один порядок: yield → teardown → завершение того же Task → реальный поздний continuation → отказ до обращения к освобождённому состоянию. Ограничения шага 33 относятся к его собственным прогонам и не отменяют этот результат. Ни один из шагов не доказывает безопасность конкурентного release или поведение при forced GC.

## Результат и приёмка шага 35

**Один воспроизводимый успешный pending `await` с принудительной сборкой мусора, пока сгенерированная Kolt-корутина приостановлена.** Проверяются сохранность Task и frame через сборку, прямое возобновление и освобождение ресурсов в том же процессе.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-GC-LIFETIME-1` — из `105-P1..4`, `105-E2`, `105-D2` | Реальный `Task<int>` остаётся pending после подтверждённого yield. В этом интервале фактически завершается принудительная managed GC; completion Task удерживается до её окончания. В течение сборки операция сохраняет действительный opaque rooted handle и приостановленную frame. | Наблюдения во время запуска связывают yield, факт состоявшейся сборки, состояние Task и жизненный цикл handle с той же операцией. Вызов `GC.Collect` в исходнике или сборка вне pending-интервала не засчитываются. |
| `105-GC-LIFETIME-2` — из `105-T`, `105-E1..2`, `105-D1` | После сборки результат **того же Task** проходит через реальный managed continuation → native C ABI trampoline. Та же сгенерированная корутина возобновляется ровно один раз, использует сохранённое значение и возвращает один проверенный результат без потерянного пробуждения. | Generated IR и события completion, claim, resume и результата отличают успешное продолжение от повторного запуска, результата из хоста или обращения к другому Task. Обычные ограничения прямого пути и loop affinity сохраняются. |
| `105-GC-LIFETIME-3` — из `105-P4`, `105-E2`, `105-D2` | После последнего использования приобретённые handles и frames освобождаются ровно один раз. К завершению сценария у операции не остаётся принадлежащих ей живых handles или frames; нет обращения через retired token. | События фактического освобождения и итоговое состояние ресурсов наблюдаются **до выхода процесса**. Это отличает cleanup от освобождения при завершении процесса; не требуется доказывать немедленную сборку самого объекта Task, у которого могут быть другие законные владельцы. |

DO выбирает способ вызвать и наблюдать GC, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Вывод ограничен проверенным порядком: **GC во время suspension не доказывает безопасность при перекрытии callback, release и destroy**, при ABA или произвольной нагрузке. Не засчитывать новую миграцию, concurrent completions, метрики или смешанный синхронный прототип. Исходные требования #105 остаются в силе.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=34 → N=35` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 35 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 35 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 35): .pdca/issue-104-105/rv1/step35/.
- Counters (from status): N=35, r=1, n=1/3; contract rv1. Step 34 closed N=34/r=1/n=1/3 @7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a preserved (accepted only the verified ordered late callback after teardown: yield → teardown while the same Task was WaitingForActivation → completion of the same CLR Task → actual invocation of the previously registered continuation → refusal before access to freed state, no resume and no repeated destroy, live direct path preserved, DT_TEXTREL confirmed non-blocking; Step 33 limits apply to its own runs and do not undo this result, and no step proves concurrent-release safety or forced-GC behaviour; #105 whole NOT accepted, campaign not done); outgoing Step 34 writer ses_d46dfd095ffe26J4B2Nvd75Jl5 idle/manual, no live handles. Step 35 opened by fresh sole writer ses_d46d1682affeptD1X9QSwIEGIr against primary-attested boundary pair sha256 d64074e1730c8270e458f65d99b33236ed2d4b7b58bc6a36b75127a8077f7009 (cmp exit 0, 1536026/1536026). Defect history for Step 35: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed/ (verifier first pass 232/234: preservation-snapshot check plus inherited late-segment scope overtaken by the gc block; candidate host/compiler/bridge/IR unchanged by instrumentation-only fixes fix_runner_note35.py/fix_verify35_late_scope.py); campaign history preserved (accepted late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 35 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One reproducible successful pending await with a forced managed GC while the generated Kolt coroutine is suspended (105-GC-LIFETIME-1..3): a real Task<int> stays pending after a confirmed yield; inside that interval a forced managed GC actually completes (the Task completion is withheld until it ends; the operation keeps a valid opaque rooted handle and its suspended frame); afterwards the result of the same Task passes through the real managed continuation → native C ABI trampoline, the same generated coroutine resumes exactly once using its preserved pre-await seed and returns one verified result with no lost wakeup; after last use the acquired handles/frames are released exactly once, no operation-owned live handles/frames remain before process exit, and no access goes through a retired token. Credited only for this verified ordering: GC during suspension does not prove overlap safety of callback/release/destroy, ABA, migration, general GC stress, concurrent completions, timings or a mixed synchronous prototype. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-LIFETIME-1 from 105-P1..4/105-E2/105-D2; 105-GC-LIFETIME-2 from 105-T/105-E1..2/105-D1; 105-GC-LIFETIME-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_gc_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 is byte-identical to the accepted Step 32–34 compiler (hash-checked unchanged); bridge sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 unchanged; generated @kolt_resume_token checks the bridge retired registry by pointer value BEFORE any getelementptr/load of the token and its retired branch only traces stage 10 and returns INT_MIN (verifier IR checks). Step 35 delta is the host mode=gc forced-GC interval only (host sha256 b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082, derived by adapt_host35.py from the pristine accepted Step 34 host). (2) GC interval on loop-owner A after proven yield (single is_completed completed=False, registration once, probe_before, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending): HOST_GC_BEGIN proves WaitingForActivation/acked=1/claim=0/resumeCount=0/bridgeReleaseBefore=0/bridgeResultBefore=0/continuationEnter=0/liveRoots=1/rootAllocated=True/sameTaskObject=True for the same handle=1/taskId=1/token/child/parent; 8388608 bytes of unreachable garbage are allocated (HOST_GC_GARBAGE_ALLOCATED, still pending); GC.CollectionCount(0/1/2) and GetTotalMemory(false) are read immediately before HOST_GC_FORCING; exactly one GC.Collect(2, GCCollectionMode.Forced, blocking:true, compacting:true) plus WaitForPendingFinalizers runs; HOST_GC_COLLECT_RETURNED then shows gen2Delta>=1 with gen2After-gen2BeforeCollect==gen2Delta (0→1 in both seeds, also gen0/gen1 delta 1), which is the documented CollectionCount way to determine that a collection actually occurred since the previous read, and the blocking forced form returns when finished — a bare source call or a collection outside the interval cannot satisfy the predicate/verifier checks; in the same returned line the SAME Task object is still WaitingForActivation (sameTaskObject=True against the pre-GC snapshot), the rooted handle is still allocated with liveRoots=1/releaseCount=0, child/parent frames are not done with tokenChildSame=True, tokenDone/outcome/claim/resumeCount and continuationEnter and bridge release/result are all 0 — i.e. the collection completed before any gate, result extraction or cleanup, with completion withheld. HOST_GC_COMPLETE_CONFIRMED (gcCompleted=1) precedes HOST_GC_COMPLETING_GATE; HOST_GC_GATE_COMPLETED may print before or after the pool continuation ENTER (concurrent stdout; causal order is collect < gate-request < ENTER < extract, checked by indices). (3) Same-Task direct resume after the collection: exactly one CLR_CONTINUATION_ENTER on a pool thread (distinct from A, A alive) with the same handle/taskId/token and antecedentStatus=RanToCompletion; CLR_CONTINUATION_IDENTITY binds the antecedent Task object (t.Id equal to the pre-GC snapshot, sameAsGcSnapshot=True); exactly one claimed resume of the SAME frame (CORO_PROBE_AFTER seq=1 with the pre-suspension childframe, claim=1 resume_count=1 origin=1, stage6 once, stage5 once for the ack, stage9 once for the refused live reprobe); TASK_RESULT_EXTRACT result=35 completed_before_extract=True and tokenResult=seed+35 (42/35) with resultExtracts=1 and no fault/cancel extraction; the done event signalled by the actual continuation and the supervisor join exclude a lost wakeup; no manual trampoline probe is the source of the resume. (4) Exactly-once cleanup observed before process exit: frames destroyed once each (destroys=2), HOST_TOKEN_RELEASE first=1 second=0 (bridgeTokenRelease=1), retired resume/ack probes refused with -2147483648 and retired claim unchanged at 1, HOST_RELEASE_PROBE second_ret=0 liveRoots=0 releaseCount=1 state_after_release=Missing — no operation-owned live handles/frames remain and no access goes through the retired token beyond those pointer-value probes; immediate collection of the Task object itself is not claimed (fixture TCS is a lawful other owner). Runs: gc seed7/seed0 exit 0 stderr empty, RESULT=OK mode=gc result=42/35 gcCompleted=1 gcGen2Delta=1. (5) Controls earn no gc credit: sequential Step 32 cancel regression on the same library (mode=cancel); retained Step 31 fault regression (-987654321 kind2/31031, cancel query negative); after-mode success regression on the same cancel executable (42/35 outcomeKind=0, live operations keep the direct CLR-to-native path); retained Step 33 race-success/race-cancel on fixture-race; retained Step 34 late mode (none_retired teardown refusal); fastcompleted result 42 claim=0 zero fault/cancel queries; obtain Task-only bridges 1/0/0/0/0/0. (6) Same-executable receipt: gc_predicate35.py accepts gc traces only under mode=gc (requiring each HOST_GC_* marker once, gen2 CollectionCount strictly increasing inside the interval with same-object pending retention, rooted-handle/frame validity before the gate, causal collect<gate<continuation<extract indices, single same-frame resume and exactly-one cleanup) and sequential/race/late traces only under their own modes, rejecting gc traces under after/cancel/fault/late, non-gc traces under gc and the fastcompleted control (9 accept / 13 reject in logs/regression-gc-summary.log). (7) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before the new GC code (GC.CollectionCount returns collections per generation since process start and is documented to determine whether GC occurred since a previous call; Forced blocking Collect returns when the collection is finished, generation 2 blocking waits for/triggering a blocking gen2 collection then returns), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24–34 artifacts hash-checked unchanged. (10) Preserved DO dev failures before freeze (candidate host/compiler/bridge/IR unchanged by their fixes): runner-note string-concatenation SyntaxError in the runner adaptation, fixed by fix_runner_note35.py before the first runner launch (candidate never ran broken); first verifier pass 232/234 failed only its own first-pass-preservation check (snapshot not yet copied) and the inherited Step-34 late-segment scope check overtaken by the intervening gc block (fixed instrumentation-only by scoping the segment to the late block end, fix_verify35_late_scope.py; first pass preserved in logs/first-failed/); final runner exit 0 failures=[]; final verify 234/234 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. The GC itself releases nothing: the token/handle validity is re-observed after the returned collection and cleanup runs only after the resumed result, exactly once.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46d1682affeptD1X9QSwIEGIr. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step35.md sha256=62ff445c5754751d68317855f22c729da25f1ea3488653d4dbe69dff3c8ed9a7
  - do-report-step35.md sha256=d1d93d819d0805ceb849725eb4ba111d347869165e4684f7e8d4af8d32fd4e21
  - run_step35.py sha256=899a13fd6d9fac370b9453aa0fc5d52bd776107383af42c27cbf842aace6b188
  - verify_step35.py sha256=1fe6fffc8fc374a3e9740f8a241040126bfc70d468ecb6a8d5152034d82aedde
  - collect_compat35.py sha256=ba8b8d83d182b81c8a27fde3b8e9314ee4d019a4ebca9e233248d3c628910997
  - gc_predicate35.py sha256=99d9c645fba51fb11d4f0e7d9c6a6ad0e016d33a7f12615d412e71ee4f2f09d0
  - open_status35.py sha256=a040f39144cf045a770a26b144402d45459ef190d2638e35003e7269ba2387eb
  - scaffold35.py sha256=2a0db6bd355c932a0986afae9df4d86baf1a569dba5b62115f53cae85593aa39
  - adapt_runner35.py sha256=f64cc8f9ba47c8d86b6fc562adffa344d34c7acd955f3cb08b4f318fffbc65ab
  - adapt_verify35.py sha256=87909f3f7cdfb38e77c86b15dd571a764e27330fda448c9f288b4edae74aa09d
  - adapt_host35.py sha256=d0f111e200dd51ab1cd80b98d1d57df340dc2f6ad9187e421fa09a7a4e05e6f1
  - adapt_predicate35.py sha256=c675728f1fad8b4e6c9f2655042ce55e2a5530709bb4c69154d9a8127e94a4ca
  - adapt_compat35.py sha256=ae2d52dcea6ce88bfffb4d917041b5e97ffe08564a623b6f3fea537d3e997261
  - fix_runner_note35.py sha256=8a57179de11a374a96767cdac317531040c16a4b51c1677dea3db3a1d8808db8
  - fix_verify35_late_scope.py sha256=48cdd2a94782dd67911bb5f2bbeffea50e0a4c33a1cbda8448669e7c4101c36f
  - make_packet35.py sha256=0d2e4a5adc5e8fcd4a27afdca72d710348db9c0a0028ad89e26a61451eb0d84d
  - compiler/kolt_gc_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - host/Program.cs sha256=b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082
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
  - inspector/Step35Inspector.csproj sha256=1b295d9a6b5389670fb2c8cc6d3ee4648614f6894d74f1202f26847fa6fc472d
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
  - build/gcawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/int-v1-lowered.ll sha256=767652c7ff440623e9e60a135998b250cdc9a535222958238b2c165f1a6de15d
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=fe327c136572786e65330ae170e5504ad541f95bcb94b417f838343c69e5e7e6
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libgcawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=4041ab9402ed1e8cbac8997173bfe08be2a774ac96cb44f1dd94970573478cf1
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=c3f68f0fe96c35c813334ca7aa73ee9e2c82c357b661f13776cf30638f1a9313
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/libgcawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=0321f8e26ee39a8fbc3287c20a810509fdf27c61e4ac61e5d21aefe0cbdb9f8a
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libgcawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - logs/artifact-manifest.log sha256=82da546614a242513bed2b7563c6e5a66bb9bf08d7c2be94db4319f06f76f55b
  - logs/build-fixture-cancel.log sha256=2cdce6c6143590c0c11fd74bf8deea79446da24116ce54862ed38c4d7e329d13
  - logs/build-fixture-completed.log sha256=4c100933108017e31dce5e47fb4bd5949471d265df1cf5b8b789f051dc9f3ffb
  - logs/build-fixture-fault.log sha256=7ab97e98a3c4485ac836f086112afa930965672e4a4a32f9cc8c068c13c1d9fd
  - logs/build-fixture-pending.log sha256=93d5b275cc38c1dee6a8c91f40dd2d7055ab5eb281778a3eb9cba81dca87adf1
  - logs/build-fixture-race.log sha256=f0bd4e4e661d62a6bc41b5d0e34be39e99dc0a3e47ced0e72533dc28b50a989e
  - logs/build-host-cancel.log sha256=0a360981ca7d9721313a41fdde947e3e8ff2d1bdd61b3b3b16c541e8a42dcfe3
  - logs/build-host-completed.log sha256=2813574675e770236b801de65229d38b2699281e4e6ff98b634b92172646b117
  - logs/build-host-fault.log sha256=8acfc275ee19cc4faca67c8888a070fa69df0b6b71ffb83456f08c72212134a8
  - logs/build-host-race.log sha256=57fa9edbe665dac3aebbcc2f83fc5580756f79fb6e0145c0e2dd0bb49271fa04
  - logs/build-inspector.log sha256=edccee01fe59ee8d6281ff658aef323d64958c607890a5b1439a79ac5f25c757
  - logs/compat-step35.log sha256=3bc3f589fdf33354dd07c5ecec2a1ea29dc0b3076d415d025c13df1ebb1d7b9b
  - logs/compile-int-v1.log sha256=7eb511da00618f3548b949117a00982775184a28f61ed5d0c4a4323d17c43a14
  - logs/compile-int-v2.log sha256=79bdf43597320cf13a966d85e43d238a7311f4d3a90b77de9e6ff9cdc613c333
  - logs/compile-migrationawait.log sha256=4d43fe5cadeea12548569af2760a81dce071d048048fc926b0f31d763941f1a8
  - logs/compile-no-metadata.log sha256=001fe8acd512ec25d71a861ada7fbd4da1b6b28afcc4d88afbb38070f23e5d4a
  - logs/compile-sens-call.log sha256=2e0bddfe9bd8211a0a2050b6794b24a3fcbd99f610145269ab896fb19c9cdd5e
  - logs/compile-sens-nocall.log sha256=b38bd4e716381f1cac065b5ca7ba7bc6dc5bba43ce68a816a958ab9712ae927e
  - logs/compile-tampered-metadata.log sha256=8fc5df56a66560e364cb85603e938bbb655a3a086fe63ddac4c7bc5b30a41ff3
  - logs/compile-u-await-in-return.log sha256=c8d75f81d97b9fa39caa03a960f464f054763bc3f90862071cc4fbcc1521f650
  - logs/compile-u-await-non-task.log sha256=7446a1b31fc55927128895ca6681e14e0739ed0173ba1ad6bcb4bbf6cb99bac4
  - logs/compile-u-other-member.log sha256=5165aa3a1825bc120bfd4436b51b0b0a764402f018e884a5e388bd570bc94378
  - logs/compile-u-suspend.log sha256=452cdd9192f09a8bfb4109af2fe63e4f7faf195ff75a519c03520368e22a7f36
  - logs/compile-u-suspending-call.log sha256=fa0c3164abf76b95a7ba71315be5e10d1275485bc1bc0bfb38f4b3557245e9a9
  - logs/compile-u-task-as-int.log sha256=2d96bcfd1552f51ca93dd7dd5906df9e3257a12b463f35ff3d6c83e30ee1a270
  - logs/compile-u-two-awaits.log sha256=2c9b077d58a5fdb0c477e7cdee062290cbd0d54ed6c41b4791b62e902b45a07b
  - logs/compile-u-unknown-call.log sha256=d21f1dfd1cb49c89d1412f601ac6adf380a341ad0e142c08139b50707cd23795
  - logs/env-dotnet-version.log sha256=ae7d9890215283d67e78b70562b1490879fa029ed035607585679dffee8012d6
  - logs/env-gcc-version.log sha256=112376390ed0f64ec4187a2df197b396f47d1d263e28bebba8b421427e9422c5
  - logs/env-git-branch.log sha256=cd82fb43e5ba0cfb138770fefe9c11c9083d8b96e576f0133679d4f1df40ea14
  - logs/env-git-head.log sha256=d8204048e635e6c97df4b0a47ab05d29cb0f56c5b0f74fe57e740204da906bd6
  - logs/env-git-status.log sha256=40f1fb22d12dcdefa2c6bd16eb953dd28273f3c73ba5ae9b0ac055aa2bb0af5a
  - logs/env-git-toplevel.log sha256=f245d24588a0a77e8d20ac57ed6f713d02088c9afe86a083224b196dc2e22ee1
  - logs/env-llc-version.log sha256=263e21464d85149cd7749b5ef53cf7c86454ee47985da3bf3a5fb336bb927bb3
  - logs/env-llvm-config-version.log sha256=be66b515887871182b104527bb8fa1fa4294eb720e38f3ec087d682623d33448
  - logs/env-opt-version.log sha256=6d3e62135628cebb9e69f6883ec9dd5dc751e342b1961e85375f76b76913884d
  - logs/env-python-version.log sha256=aecf28054bce018f0d7a13b6b6e81b9d7f22dc3dd1b4150bdecc6ee3371c4c07
  - logs/env-tool-identity.log sha256=af472ce37680505f45870a4ebf88e51c627e326636e920639b10b68091be09fb
  - logs/gc-summary.log sha256=e00d138cde89328ce303ab9c1b7bf7412501dfdda487f7aea75042562c703a3b
  - logs/int-summary.log sha256=754bd91db6a2f5430e11db650fa9b10d0111f3df3f35f3390f6f36ddc5be3ef1
  - logs/link-int-v1.log sha256=7164e87204d5709ace4e88fda23255fa0e16fbfd2ae0b57fd622145a3d271974
  - logs/link-int-v2.log sha256=e7dddd9ecaf27fa7e8453f746d4b13c4f265f4a08cd4e7c9def1a2e3b0209b0d
  - logs/link-migrationawait.log sha256=48c80dd9d8c0a8e49c00d9e05c3cdef99e82ae25a872fc63a667dc425ad6b490
  - logs/link-sens-call.log sha256=885590934ee02c17e9bc935a584416b58dc65fb8c2aa9f44379c0db157e6c5b1
  - logs/link-sens-nocall.log sha256=ef50a74aa72c3ecd0bc0e3ca21762ee76cbe934c24eb5984bc20b3ff4aeca678
  - logs/llc-int-v1.log sha256=ce5213ca6000887506e861afc5451f291c1aa781a1c037adfd57442ff1a1b141
  - logs/llc-int-v2.log sha256=4f1f503b3b7efade407bba09100ea2e3c656795e72d112b8186af85bf7b4dfce
  - logs/llc-migrationawait.log sha256=3a0853a88238df99b2c07c50338ab86b59d06653f41650940a1e4843fa7b4493
  - logs/llc-sens-call.log sha256=1e9c7e8e3c71bf1963a29d027a8eb2399e6e744fedf0ad65389f711170d53b1a
  - logs/llc-sens-nocall.log sha256=b4e8d9ca62ecd27ccf49460811ea97c638dc6cde71fe0f65881d2a8b8e85c9b9
  - logs/metadata-blob-compare.log sha256=7a36d279f60f50a6e6200d48787d77623b9d811680d4c0d98b671f4fc7e58cbd
  - logs/metadata-inspector-cancel.log sha256=a273efea54c04fbace04d16caf5610c6784067d7257e755a4fd757b742d3be18
  - logs/metadata-inspector-completed.log sha256=75f6138efe5e2e3134691d8c86d83e3a48c588762438ebc16b95f65933617afb
  - logs/metadata-inspector-fault.log sha256=656d6fe234a21715fca8b81e6f3bc7f373ee1900c5d426eba0359afbc5affeb5
  - logs/metadata-inspector-pending.log sha256=aec9ed84d8ae36da1583b5a0ef34034fc9278e4989005bdcba1fa9aa8e7fd819
  - logs/metadata-inspector-race.log sha256=21963371b366c686576c1d3db55426b558469e58b1bf5bbcb79205094f388e44
  - logs/metadata-inspector-step24.log sha256=22bccc9ee61d248e6bf0f863e630c3b3efadc6b3cad7982dadd70a573b27c61c
  - logs/nm-int-v1.log sha256=01677b4ea786cb0efdf5b715587b77037fafedb99a4ed0a502ec1761cf6107ce
  - logs/nm-int-v2.log sha256=6992685b8a5517a6bb22ecbb0120b5c8aa28abcf7af442e5363e99c44cc618f3
  - logs/nm-lib-migrationawait.log sha256=2aa1ca8986867a5e37688db1da4176ee3945d4a9ad6cd9125c9d0f9d824c9295
  - logs/nm-lib-sens-call.log sha256=8af0bff9292605d6bff8a2edca77c1f618708f35ccf6fe231eda0a54e7691e3f
  - logs/nm-lib-sens-nocall.log sha256=1dc766c778df54d23f95c5c9197a53a50f7a7f644929f549748b4f7c9cc1d2c9
  - logs/nm-migrationawait.log sha256=f64657dad25445f5c6c55e543be0e8d283bb5a8ce0e84d7cb4184c6920cb46a0
  - logs/nm-sens-call.log sha256=19885d76bac98661dbd529541a8af663ea76fbd56ec8c1d978453635a791fb80
  - logs/nm-sens-nocall.log sha256=73d30338eb80a28d02e3f42dface97cb6cb064f6cbebcdb2c58061f5bf0863d2
  - logs/objdump-migrationawait.log sha256=82a8bef0351ef208fdbca12f89d56a0e12b8951128aad2be791948cd54824061
  - logs/objdump-sens-call.log sha256=25a5c1eb82805d2271f65940db1840b982e1187258f09754a95855079b77b3f8
  - logs/objdump-sens-nocall.log sha256=a2959f9624818324e9ad20ec5435fc3325b8af334649b997e92ef5165b2ca424
  - logs/opt-lower-int-v1.log sha256=8d305605ebd9a347d447ddbbf7df4c0c156d85a389ad35c85b016f9b40d4ca52
  - logs/opt-lower-int-v2.log sha256=5799c0e4aa7f4800b768eb25138e97f59176deeafb058d43a83f21f60838512b
  - logs/opt-lower-migrationawait.log sha256=ed57d23f79b8f270c65c0dffaa3fc357a4b83ce390659368c63ab1b20f85d2e8
  - logs/opt-lower-sens-call.log sha256=e978c8702d82e006293f25a2580987357478f547af2d82e8cea27454ff011fc8
  - logs/opt-lower-sens-nocall.log sha256=b096d3941e675c077133b50332e373107f6d8a602793d5274193fbbbcf31ed1c
  - logs/opt-verify-int-v1.log sha256=32b5f1cd75bd5c36ce3f022dc26eba979657066e17c53543571558d9521602c4
  - logs/opt-verify-int-v2.log sha256=57b41637374635188607351851ddab3546cccde9315da15114693878e70c9d24
  - logs/opt-verify-migrationawait-lowered.log sha256=a89ca607cae5ca3705aa21c10685fea6ef361bb2e7ca3b02527697dcc694d5b0
  - logs/opt-verify-migrationawait-pre.log sha256=d40691330737b5870530ff087f3d6d82c93f4ed1469f943ba70ee85918ca7adb
  - logs/opt-verify-sens-call-lowered.log sha256=3ad42d09407b8c79911ca9b9549cf276c2da0cd02238a651d3fd7f47b61a85a4
  - logs/opt-verify-sens-call-pre.log sha256=536b6d8bb58d6bded96ef351c89cf82837882e99fdbc055628a2fbd8b6978b28
  - logs/opt-verify-sens-nocall-lowered.log sha256=790a592bce3a10a07fc6992eda7a6eeee18c817cf72ee2d9f116b7197d889c02
  - logs/opt-verify-sens-nocall-pre.log sha256=35eb2a82a51142577d94a7fbc5a8c2294bc7fe09030f21333dc657dce72c18ae
  - logs/regression-after-on-gc.log sha256=bee6a9e9dc5e4f9e1054fb3afbda07d6e1923a8a24309ffb9672a125c311de5a
  - logs/regression-after-on-late.log sha256=a814eb977de262bd0dd4cee9c7317b6c7316028e5b45eefa0b892bbf0ec4e2f7
  - logs/regression-after-seed7.log sha256=ac7e85f4eed7be58e95036bc2edd235842cba335a9ab070fb45843accdde4f80
  - logs/regression-cancel-on-fastcompleted.log sha256=ff7066820477a0ce58b68c9c95bc84cd261b1f05a4365e6966418f8f63d5f510
  - logs/regression-cancel-on-gc.log sha256=40df3e9a185f00e307efca9b4e69bbeae5b4dd0f4ea6ee63204d79adab0ea7d0
  - logs/regression-cancel-on-late.log sha256=35b83f83926e27e2547b3d2f3c3615e4e897b71a4ae99840365293b0b9f5d7b7
  - logs/regression-cancel-seed7.log sha256=d1ce967d90a6c6beb1821bab564adad286584fd9e7364ba336ab75334826b759
  - logs/regression-fault-on-gc.log sha256=d087d93381f1ac760e026e521e56104f90836fb1de981df1e59a99e0625c9ee2
  - logs/regression-fault-on-late.log sha256=6a492614226721ef651a9783b3e8a9a7fa4d40e1e000e0e38006dd6b2ed37f4a
  - logs/regression-faultreg-seed7.log sha256=4166d23145c6b7bbdb4c9c166193649ff126d06e8f2afac4dc7a8ec509a198bd
  - logs/regression-gc-on-after.log sha256=2626e46646e7991ce33cfad0f4b5475a8d19a0a340b15a0152e993400d2e128e
  - logs/regression-gc-seed0.log sha256=49d542ebbe861a7e9f5788148104d1b1147691fec7202ccb2a5d0c719db39a6a
  - logs/regression-gc-seed7.log sha256=a098a99c80302570579a5fb0a19859aeb966daf2aa52042f3deea6ec8c53c4ac
  - logs/regression-gc-summary.log sha256=3d205929f7380a086fc5caf9d7239c405e6fd755b8fb4bc444d7de44a9430931
  - logs/regression-late-on-after.log sha256=95cb497609749797bb83490cfb1a1eea5bab0cb74513e274ab2a54b76bb475ab
  - logs/regression-late-on-cancel.log sha256=cdd5e9ea547ce589f0643d01622a17e3e67ad113e390b5168f0a66ee6216060d
  - logs/regression-late-on-gc.log sha256=c658809370803834a347839d58689aa0e706f6fb4c51184797ba85cd33e7d85b
  - logs/regression-late-on-race-success.log sha256=fee5e2d1a0e7bf37a485aa6cabbf5c3972fa5c3c620a0ec8d8bc9cbc5ee87a47
  - logs/regression-late-seed0.log sha256=f03087ff347248625773cdf4bc81756715be0137d92c760fd5f909f9af574afa
  - logs/regression-late-seed7.log sha256=6a4e81e8810ec9244571904caa3b15422e8229448e807891be9c93c4b11505af
  - logs/regression-race-cancel-seed7.log sha256=95cf704d2e84a0e90764cf55884bfad5337936a85147096d3452e0de447a1e91
  - logs/regression-race-success-on-late.log sha256=bd0bec84f0e7c31059f6f91e2e3482e144ef498ebd54d01f743ec7356aaf1043
  - logs/regression-race-success-seed7.log sha256=75184e2eddaeddafb8995fdbaf78715411323d919575d58631c034bb8e015952
  - logs/run-after-seed0.log sha256=ede1eb1cc25f526b87bccc7cd8273aa98e3155f0b5c82b2aceaf13baa2c9f6d2
  - logs/run-after-seed7.log sha256=76dafdf79f1f87a4a74bbc22e71630752c043196f5070464be1547434ac9a388
  - logs/run-cancel-seed0.log sha256=42c3abea7ec45543d548b91cec2a2834a7431ad116324915949cf95b120f6187
  - logs/run-cancel-seed7.log sha256=73fdf694fe912b8a96bc7bfae46c4827c36a82aa6e82c444524a58e2c54da68f
  - logs/run-fastcompleted-001.log sha256=9075b6a99b093d8c17caececbbc330fb9fd43e928e3dc5bcb4acb3be1e54fe1c
  - logs/run-faultreg-seed0.log sha256=c787f12ec8a260e95b73a3aee43c959f8901fe0db4377ab06a87ba39ae669ab4
  - logs/run-faultreg-seed7.log sha256=3a03881a90e0bec6d477f5a8b46e446201d57aced80073d7d95a2c583b8e848d
  - logs/run-gc-seed0.log sha256=1e6ecbf596cc5321ec5af24d4a1a4cdaf79f8d689ee811a1e3905e7d4f68e7f1
  - logs/run-gc-seed7.log sha256=76d62b29dafde1c370b147fa5a3900e396dfd048afbd367d1f4d1980eb98cfad
  - logs/run-late-seed0.log sha256=d86153bf7d0dd8312ecb5d6f31f1e4c9e457043dfef3927b379af4161e4af2ad
  - logs/run-late-seed7.log sha256=16d7f522b027a5fea307538bf5ab3d50a12c3485cc305f29142eba16f3b9235d
  - logs/run-native-int-v1-01.log sha256=9add296db206a84364dd46af65d5b7394ae49010fec646acfb0f91d61a96507a
  - logs/run-native-int-v1-02.log sha256=b8a8c53151f25f6d9dc7a90e5338dc93f3024a3a1d7c857e5366bd519c8fd07c
  - logs/run-native-int-v2-01.log sha256=2f8534dca946977c3c8d62df673c540bfd04e455a5128c74506421b280f46fec
  - logs/run-native-int-v2-02.log sha256=6d9a94662a4c944ac7d2fc3f7ef19979f6be2f3e523d8b5d4417dd7e32b5a4bc
  - logs/run-obtain-001.log sha256=b532e77bb4785ff65c32dd1eb2dd21ec909d75dc3dcd240da56a6e886e4daa70
  - logs/run-race-cancel-seed10.log sha256=6f2a78ed77e9b9ab9309588777bdcf9567966ff90451d2296304e7fa5b198b52
  - logs/run-race-cancel-seed7.log sha256=f014e2f8587272a62ef80d20cbd3b44555d78cdb431d039950ad939bea443270
  - logs/run-race-success-seed0.log sha256=1bc774ac2f215b875b0224d86d36eb822c55545d34c55ee2d678af1e7ae853d6
  - logs/run-race-success-seed7.log sha256=d08b798693dac6da990025f46e81e04d68a1ef34fbde6a65ea586a61c9553fa5
  - logs/run-sens-call.log sha256=a9cfe217756e0751cccaa192838b4ed2ab1fe4bb35c11120ce9271aa941f295c
  - logs/run-sens-nocall.log sha256=07a6073d58ecbc9f939d1a48f1cb8b587e74e57c65fc34da81923625b3690582
  - logs/sensitivity-summary.log sha256=a1bcc740d97a3a59c984862d654a3e51e3074832af499eca14c220be3c97c595
  - logs/task-start-compat-step35.log sha256=40ee090f932c0c1f4847e4ea4f80de944e9bb59d223871c2114091e09f4b475e
  - logs/unsupported-summary.log sha256=bcfff5be923d276d57391cc8a0f2c47abe702603cbd28ea0e7c50421296abcfb
  - logs/verify-step35.log sha256=8fb51bd922168581c269e4917c1ef001bea0e0218baa2fdecb3c9ade54be288b
  - logs/first-failed/verify-step35-firstpass.log sha256=8f77ef76c546030c69a1091e8d4b3048903c538ca37e5f510a7bb544b0af2280
- Evidence pointers (full logs under evidence root):
  - observation-step35.md — GC-interval protocol and completion observation (CollectionCount rise inside the suspension interval), same-Task/frame retention, direct resume after the collection, exactly-once cleanup before exit, controls, predicate receipt, preserved dev failures (runner-note syntax fix; verifier first pass) and limits/non-claims.
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — credited gc traces (HOST_ACK_RETURN acked=1 -> 3 pending loop dispatches -> HOST_GC_BEGIN WaitingForActivation liveRoots=1 rootAllocated=True -> GARBAGE_ALLOCATED -> HOST_GC_FORCING -> HOST_GC_COLLECT_RETURNED gen2Delta=1 sameTaskObject=True taskStatusAfterGc=WaitingForActivation childDone=0 continuationEnter=0 -> HOST_GC_COMPLETE_CONFIRMED -> HOST_GC_COMPLETING_GATE -> same-Task RanToCompletion -> CLR_CONTINUATION_ENTER/IDENTITY same token/Task object -> stage1/stage6 claim once -> CORO_PROBE_AFTER same childframe seq=1 -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 -> DESTROY x2 -> TOKEN_RELEASE 1/0 + retired stage10 probes -> HOST_RELEASE_PROBE liveRoots=0 -> RESULT mode=gc claim=1 gcCompleted=1).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression on the same library (no gc credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (live direct path; no gc credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no gc credit).
  - logs/gc-summary.log — all gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-gc-summary.log + gc_predicate35.py — same-executable predicate: gc traces exit 0 only under mode=gc requiring a gen2 CollectionCount rise inside the pending interval + same-object retention + causal collect<gate<continuation<extract order + single same-frame resume + exactly-once cleanup; sequential/race/late traces only under their modes; cross-mode traces (incl. gc on after, after/cancel/fault/late on gc) and fastcompleted exit 1 (9 accept / 13 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/gcawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first verifier pass (232/234: preservation-snapshot check + inherited late-segment scope overtaken by the gc block; instrumentation-only fix, candidate unchanged).
  - logs/verify-step35.log — 234/234 PASS; logs/compat-step35.log, logs/task-start-compat-step35.log — backward-compatible PASS.
  - do-report-step35.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose how the GC is invoked and observed); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Only the ordered interval is exercised: confirmed yield (HOST_ACK_RETURN acked=1, 3 pending loop dispatches) -> one forced blocking compacting generation-2 collection while the same Task is still `WaitingForActivation` -> only then terminal completion of the same Task -> direct CLR continuation resume of the same frame exactly once. No overlap safety of callback/release/destroy, ABA, migration, concurrent completions, general GC stress/load, timings or mixed synchronous prototype is claimed or credited. The `HOST_GC_GATE_COMPLETED` print on A may precede or follow the pool continuation's ENTER print in stdout (concurrent prints); the credited causal order is collection-returned and completing-gate request strictly before continuation ENTER, as checked by indices.
- Completion of the collection is credited from the observed `GC.CollectionCount(2)` rise between the read immediately before `GC.Collect(2, GCCollectionMode.Forced, blocking:true, compacting:true)` and the read after its return (plus WaitForPendingFinalizers), the documented use of that API, with the Task still pending at both reads bracketing it. The preceding 8388608-byte unreachable allocation itself triggered a generation-0 collection in the observed traces (`gen0BeforeCollect=1` vs `gen0Before=0`); that incidental gen0 activity is not credited — only the forced gen2 count rise inside the interval is. A bare source call, or a collection outside the pending interval, would not satisfy the predicate/verifier.
- Rootedness during the collection is the prototype's existing mechanism, unchanged since Steps 28–34: the adapter Table entry holds `Entry.Task` and a Normal `GCHandle` (`IsAllocated=True`, `liveRoots=1` re-observed after the collection); native suspended frames are not managed-heap objects and are shown only to remain not-done with the same child pointer in the token. Immediate collection of the Task object itself is NOT claimed (the fixture TCS is a lawful other owner).
- After the resumed result, cleanup is the inherited generic success cleanup, observed before process exit: frames destroyed once each, token released 1/0, handle second release refused (`liveRoots=0`, `releaseCount=1`), retired resume/ack probes refused by the bridge pointer-value registry at stage 10 with claim unchanged. One token/handle cycle per process in this prototype; the retired probes after cleanup are diagnostic pointer-value refusals, not a delivery mechanism. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29–34.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main gc traces plus pre-/post-lowering IR and the preserved verifier first pass recorded in the observation.

<!-- end CHECK handoff -->
