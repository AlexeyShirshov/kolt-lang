# CHECK receipt — Step 67 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; there are no stale pins at step 67 — freeze/copy/verify-packet scripts were final before the packet). Counters N=67/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-67 freeze checkpoint pair (N=67/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2d62c97bbd50430d2cff1d09ede4fdddc62c02ef3040c43902c92c5537b61dad (identical on both copies, primary-computed)
- cmp exit 0; sizes 3315576/3315576; mtimes 2026-12-28 10:40:44 +0500 / 10:40:47 +0500.
- Git: ahead 1 (step-66 local commit fe57954d0, not pushed); only status file modified-uncommitted; no step-67 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2d62c97b…7b61dad, superseding 2e35b5ac… pair.

Proceed with independent CHECK of the frozen step-67 candidate (inline cancellation ordering: an initially pending Task became Canceled INSIDE the active registration call; the inline continuation deferred delivery until ack; afterwards the same frame resumed exactly once with the terminal canceled outcome; executor checks 271/271 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 67 boundary (complete, verbatim)

# PLAN — открыть шаг 67: доставить отмену при inline completion

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 66 закрыт (`N=66/r=1/n=1/3`), чистый HEAD `fe57954d0e035feb68ee924eb078132fcbfe22a4`. Принята отмена после возврата ramp, но до acknowledgement: callback на B опубликовал исход, а frame возобновилась на A. Это не inline cancellation и не миграция. Шаги 56 и 63 подтвердили inline-тайминг для success и fault соответственно; готовый контроль inline cancellation не подтверждён.

## Результат и приёмка шага 67

**Один воспроизводимый inline-cancellation сценарий:** реальный `Task<int>`, первоначально pending в Kolt `await`, переходит в `Canceled` внутри ещё не вернувшегося вызова регистрации. Его continuation публикует отмену inline; сгенерированная frame возобновляется ровно один раз только после подтверждённого yield.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-INLINE-CANCEL-1` — из `105-P1..2`, `105-D1..2` | Фактический Kolt-исходник компилируется в исполняемую native-корутину. Тот же Task, который наблюдался pending при выборе пути `await`, становится `Canceled` в активном вызове регистрации. Его реальный CLR continuation **вложенно, на потоке регистрации** вызывает native C ABI trampoline с opaque operation token до возврата из регистрации. | Исходник, generated IR и записанные при запуске состояние Task, границы регистрации, OS TID и вложенный вызов отличают этот случай от уже отменённого Task, callback другого потока между метками регистрации и `before` после возврата ramp. |
| `105-INLINE-CANCEL-2` — из `105-P3`, `105-E2`, `105-D1..2` | Inline-публикация откладывается: до acknowledgement нет claim, resume или терминальной доставки. После фактического yield и его подтверждения единственный синхронизированный claim приводит к одному resume той же сгенерированной frame. Native caller получает ровно один `canceled`, не `fault` или `success`; нет re-entry, потерянного исхода или managed unwinding через C ABI. | Последовательность `Canceled → inline publication → defer → yield/ack → claim → resume → native canceled`, связанная с тем же Task, token и frame, показывает реальную доставку, а не отмену только continuation или статус, подставленный хостом. |
| `105-INLINE-CANCEL-3` — из `105-P4`, `105-E2`, `105-D2` | Task handle, token и frame остаются действительными до последнего использования, включая активную регистрацию. Cleanup однократен; нет обращения через retired token в проверенном сценарии. | События владения и освобождения наблюдаются до выхода процесса. Рецепт фиксирует фактические команды, версии, target и exit codes. |

DO выбирает способ получить управляемую inline cancellation, CHECK — доказательство. Сохраняются прямой CLR → native путь без libuv wakeup, синхронного ожидания, polling, выделенного ожидающего потока или Kolt scheduler и loop affinity для соответствующих операций.

**Не засчитывать** миграцию в `before` или `inline`, прогресс loop в `before`, гонку completion/cancellation, concurrent ABA или cleanup под forced GC. Inline TID доказывает порядок регистрации, не перенос корутины. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=66 → N=67` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 67 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready67.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c.

## Cycle brief

mode: candidate

- Packet kind: Step 67 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD fe57954d0e035feb68ee924eb078132fcbfe22a4.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 67): .pdca/issue-104-105/rv1/step67/.
- Counters (from status): N=67, r=1, n=1/3; contract rv1. Step 66 closed N=66/r=1/n=1/3 @fe57954d0e035feb68ee924eb078132fcbfe22a4 preserved (accepted early-cancel scope only — cancellation published after ramp return but before acknowledgement, remained deferred with no resume, after ack the same frame resumed exactly once with the terminal canceled outcome, verify 225/225; this is not inline cancellation and not migration, Steps 56 and 63 confirmed inline timing for success and fault respectively, no ready inline-cancellation control confirmed; #105 whole NOT accepted, campaign not done); outgoing Step 66 writer ses_d44eae422ffebN0WHiG6KUY34f idle/manual, no live handles. Step 67 opened by fresh sole writer ses_d44dbbd9dffe0QwJoamlIteKCs against primary-attested boundary pair sha256 2e35b5aca019f0459b4c0c6bd50c2719ed4cf7ed060265c21e72ae07423e2d2d (cmp exit 0, 3282512/3282512; mtimes 2026-12-28 10:33:37 +0500 / 10:33:39 +0500; superseding 4d4fe179 pair). Defect history for Step 67: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed*/ (scaffold anchor asserts before candidate write; runner first pass exit 1 NameError STEP66 before any build/run — snapshots logs/first-failed-runner/ via preserve_runner67_firstpass.py, fix confined to adapt_runner67.py, runner restored from accepted Step 66 copy and re-adapted; adapt anchor stops + one runner summary-note regex corruption restored/fixed before any candidate run; verifier first pass 270/271 — sole failure first-verifier-pass-preserved, snapshot logs/first-failed/verify-step67-firstpass.log via preserve_firstpass67.py, candidate unchanged between verifier passes); campaign history preserved (accepted early-cancel Step 66, cancellation migration Step 65, fault migration Step 64, inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, cancellation transfer Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 32/64/65/66 pins).
- Form/scope: pdca-incremental campaign, Step 67 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible inline-cancellation scenario from the actual Kolt await: the SAME Task observed pending at await-path selection transitions to Canceled inside the still-unreturned registration call; its real CLR continuation nested on the registration thread calls the native C ABI trampoline with an opaque operation token before registration returns; runtime-recorded Task state, registration boundaries, OS TID and the nested call distinguish this from an already-cancelled Task, another thread's callback between registration marks, and before after ramp return. Inline publication is deferred: before acknowledgement no claim, resume or terminal delivery; after actual yield and acknowledgement exactly one synchronized claim leads to exactly one resume of the same generated frame; the native caller receives exactly one canceled, not fault or success, with no re-entry, lost outcome or managed unwinding through the C ABI; the sequence Canceled -> inline publication -> defer -> yield/ack -> claim -> resume -> native canceled is linked to the same Task, token and frame. Task handle, token and frame remain valid through last use including active registration; cleanup exactly once with no repeated resume, concurrent destroy or retired-token use in the checked scenario. Direct CLR -> native path without libuv wakeup, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler, loop affinity preserved. No claim for migration in before or inline, loop progress in before, a completion/cancellation race, concurrent ABA, or cleanup under forced GC (inline TID proves registration ordering, not coroutine transfer). Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-INLINE-CANCEL-1 from 105-P1..2/105-D1..2; 105-INLINE-CANCEL-2 from 105-P3/105-E2/105-D1..2; 105-INLINE-CANCEL-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 32/65/66: compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 and bridge `bridge/bridge.c` sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b identical to Step 32; library build/libcancelawait.so sha256 75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de); single cmpxchg claim point with outcome/ack flags, cancel branch before fault branch and before result extraction, stage4 deferred completion trace and stage5 deferred ack trace, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_canceled query (verifier IR checks). New fixture `fixture-cancelinline/Reader.cs` sha256 b25f04a3e8189fddf02a9db529824e9bb2144b476f2c489046bce61c8536880f (derived from the accepted Step 66 cancel fixture: TCS WITHOUT RunContinuationsAsynchronously + CancellationTokenSource registered TrySetCanceled; RequestCancelPending() returns 1 only on observed IsCanceled of the same Task). Host `host/Program.cs` sha256 21f900dfe6a038b0994f233494d9e2066dfd25e5262f9d41ec266054229cdf30 (derived from the accepted Step 66 host by adapt_host67.py) adds only: mode cancelinline on the separate host-cancelinline host (inline gate inside OnRegisterContinuationCallback before ContinueWith -> HOST_DEFERRED_OBSERVED_INLINE after ramp return -> ack origin=2), inlineCancel/inlineAlready/inlineGateRet RESULT fields, and explicit inline continuation/probe_after Expects; all other modes unchanged. Context7 consulted before coding (/dotnet/runtime: ContinueWith with ExecuteSynchronously on an already-completed antecedent may run before ContinueWith returns; TCS without RunContinuationsAsynchronously admits inline continuations, with it canInlineContinuations=false); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield). (3) Inline interval (3 cancelinline runs exit 0): TASK_QUERY_COMPLETED completed=False -> BRIDGE_ENTER register_continuation -> REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False/WaitingForActivation -> RequestCancelPending transitions the SAME Task to Canceled -> REGISTER_INLINE_GATE_DONE gateRet=1/taskStatusAfterGate=Canceled (same handle/taskId/token, osTid=A) -> CLR_CONTINUATION_ENTER antecedentStatus=Canceled nested on A during ContinueWith -> stage1/stage4 deferred (outcome=1 acked=0 claim=0 resume_count=0, no resume/extraction) -> CLR_CONTINUATION_DEFERRED trampoline_result=DEFERRED -> CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1 -> BRIDGE_EXIT register_continuation -> CORO_PROBE_BEFORE on A -> genuine suspend/ramp return HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 -> HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True outcome=1 acked=0 claim=0 cancelExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled -> HOST_YIELD_ACK -> stage11/stage6 claim origin=2 on A (single synchronized claim) -> CORO_PROBE_AFTER tid=A == probe_before == continuation osTid (distinct=0, a_alive=1, same token/childframe/seq=1) -> TASK_CANCEL_EXTRACT exactly once on A (status=Canceled, isCanceled=True, code 32031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, cancelExtracts=1, faultExtracts=0) -> handle release once in the cancel branch strictly after the extract -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> RESULT=OK mode=cancelinline result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647 loopDispatched=0, stderr empty. Example run1: A=1676412 for gate, continuation, probe_before, probe_after and extract. This distinguishes cancelinline (gate inside unreturned registration, continuation nested on A before CONTINUATION_REGISTERED, stage4 before suspend, origin=2, resume only after ack) from already-cancelled (query completed=False + gate-before False), from another thread's callback between registration marks (osTid==A asserted), from before (pool continuation after ramp return, Pending/0/0 at yield, before-ack markers absent here), from after (stage5 ack-first, origin=1), and from cancelling only a continuation or host-only completion (predicate/verifier require terminal Canceled of the same Task in gate, continuation antecedent and extract, plus the ack-claimed resume of the same frame); premature resume is excluded by claim/resume_count=0 and absent probe_after before ack, lost wakeup by the inline-deferred outcome being claimed exactly once after ack. (4) Lifetimes (105-INLINE-CANCEL-3): the inline gate/cancellation and deferred publication release nothing (bridgeRelease=0 in HOST_DEFERRED_OBSERVED_INLINE; first and only BRIDGE_ENTER op=release strictly after TASK_CANCEL_EXTRACT); Task rooted in a GCHandle until the single generated release in the cancel branch (second host probe ret=0/Missing), valid through the active registration call; token valid in the bridge live registry through last use (publication stage4, ack stage11/stage6, reprobe stage9 refused with claim/resume_count unchanged at 1); frame destroyed exactly once (child+parent on loop owner A, repeats guarded), token released exactly once (1 then 0), retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim 1 before/after), no repeated resume or concurrent destroy in the checked ordering; cleanup observed before process exit (SUPERVISOR_JOINED). Delivery is the ack claim, not a wait on the awaited Task. (5) Controls earn no inline-cancel credit: cancelbefore/cancelmig/cancel ack-first and before regressions (Steps 66/65/32; rejected under cancelinline), fault regression (31031, outcomeKind=2), after success 42/35 (outcomeKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: inlinecancel_predicate67.py sha256 81c3dd518dc3d5fb0c2ece66b2647f0d3c65dd377df61caf94205c8460fa04c1 accepts cancelinline traces only under mode=cancelinline (inline gate inside unreturned registration + nested continuation on A + stage4 deferred + origin=2 + inlineCancel binding required), cancelbefore only under cancelbefore, cancelmig only under cancelmig, cancel only under cancel, fault only under fault, after only under after; all cross-mode traces (incl. inline rejecting before/ack-first traces and vice versa) and control traces rejected (9 accept / 34 reject in logs/regression-inlinecancel-summary.log). (7) Body sensitivity: same argv paths/cancelinline host binary, call body (cancelinline) invocations=1 result=-987654322 outcomeKind=3 inlineCancel=1 inlineAlready=1 inlineGateRet=1 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-32/64/65/66 artifacts hash-checked unchanged. (10) Preserved DO dev iterations before freeze: scaffold67 anchor asserts stopped before candidate write (fixture derivation corrected, final derived sha256 stable); runner first pass exit 1 NameError STEP66 before any build/run (snapshots logs/first-failed-runner/ via preserve_runner67_firstpass.py; fix confined to adapt_runner67.py, runner restored from accepted Step 66 copy and re-adapted); adapt anchor stops + one runner summary-note regex corruption restored/fixed before any candidate run; verifier first pass 270/271 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step67-firstpass.log via preserve_firstpass67.py), candidate unchanged between verifier passes; final verify 271/271 PASS (logs/verify-step67.log; verifier sha256 90c867f988eda82bca67e73511ea4f18a39a399c604dfe1d390f74cd60419246), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d44dbbd9dffe0QwJoamlIteKCs. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_host67.py sha256=d76059433c80cae6ce1620a3b797e5a0b5b88f3668d378957b9529592b24b0b9
  - adapt_misc67.py sha256=bf9a7366deced789d9fc181d092b47c54c2306af1b9ce734844ede7f19f0884f
  - adapt_predicate67.py sha256=a8c14129c2bd99866fa60593d130ad2a125fe92a549fdf0fdb30c890e32b257a
  - adapt_runner67.py sha256=6f18c25802c14dbbdae22e4e54cd2981419c47d68f451c5f6502bab0c323b978
  - adapt_verify67.py sha256=ae1af3787dcb6c400996e7e4a117177afe4ef7e287ed43a0b6a027fad66de70f
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - build/cancelawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=e572498a5c39671c4a720633cf7336b9e996484aac7d1d2ad42bbac65057e86b
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=f33a596bc3684b48749f52b932d7ee3fbe7e9bf3c415970a323a9d87a750b231
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libcancelawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=557bd181922293845ac836ecb3455a384e7f806f43d1c4b2f45c33fdd44e9007
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet67.py sha256=ff2a6ff60a7a1ea669865c8cc34ec3f7a92952dba7342e3e769ca14bffb81253
  - collect_compat67.py sha256=28930b5d68ae995ab8068d2a691542b74950f1042511c17dde961a562cc57939
  - compiler/kolt_cancel_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - copy_checkpoint_freeze67.py sha256=c1e73f5c1036c75b0dcffd29b0b285ccbc6ac54eaf63118e7025987c79ac70a9
  - do-report-step67.md sha256=b9efa8cef420f634d9f70d50b1f15de00579c946d597d12e6ee36c184b260860
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-cancelinline/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancelinline/Reader.cs sha256=b25f04a3e8189fddf02a9db529824e9bb2144b476f2c489046bce61c8536880f
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status67.py sha256=e547bbd83744de5f8cc87bedef80a9b12a53471131dc033efd08509448293917
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-cancelinline/CancelInlineHost.csproj sha256=d2bc1f78d40958ac47eaf3c93bafff27dd7c8715c4a0eba60238797cdbc7dd26
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host/Program.cs sha256=21f900dfe6a038b0994f233494d9e2066dfd25e5262f9d41ec266054229cdf30
  - inlinecancel_predicate67.py sha256=81c3dd518dc3d5fb0c2ece66b2647f0d3c65dd377df61caf94205c8460fa04c1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step67Inspector.csproj sha256=0094edcd4a99b0c4351c30a89e3517c2915693300401a33bbbfdbde6615805c6
  - logs/artifact-manifest.log sha256=770531930981c3e1dec6ed368465fd91222f6f6591bf5672887b37421b9528dd
  - logs/build-fixture-cancel.log sha256=aa7789f44fb6fa6920d5933a12aa490561131f625c007fddc8193461a1106aa3
  - logs/build-fixture-cancelinline.log sha256=a5720836e4b8a1334312773b4667f81a9bfda0c06e3a607236bd0bc33aa40822
  - logs/build-fixture-completed.log sha256=49015d61edb464f3cdde50eb73504eb27c961c7c2cbe0b22424197ce22f567c0
  - logs/build-fixture-fault.log sha256=9ec200f201919361a4178ce9b438c9acf44e465b5cffa26fa20cff37a9d5596f
  - logs/build-fixture-pending.log sha256=e7ca497474700411a815219f7dd2b0695c60ec0e6bff1a4fc266f6150f2f9082
  - logs/build-host-cancel.log sha256=e43b1c871fe43422d610305c2585b8dde0039316051c5f39f465e8ccfaa0d6f6
  - logs/build-host-cancelinline.log sha256=836ff36f9aab4b66183d183daf3ca6bda2746f129c7687024fb36121b5003765
  - logs/build-host-completed.log sha256=5fa872b9e8aa3860b2ccb2868a107b69d944a1c860ec31a30d0e3821a69baf82
  - logs/build-host-fault.log sha256=a4d6373fdca45631bcf30d94395bf0245483f88a8128c42d6615b881e2e3f72a
  - logs/build-inspector.log sha256=28123b428e3d4f3f44e62908961bcfda5f531450078777fc312e8f9674d416a0
  - logs/compat-step67.log sha256=bc8bc1a2918cee796ce23a3832b2f8b506f64ef0bff63facf011f01ed7ef3f72
  - logs/compile-int-v1.log sha256=be14597ae370af5773b88a36c92179050ecb39e82d94d1b4684be70c2f23cea3
  - logs/compile-int-v2.log sha256=399b16b3e31bb02fd85c066159c0adb200dd2983bc7b46a06f530e8d6207877d
  - logs/compile-migrationawait.log sha256=4484864de3684e5a7828e330db505e3737541d5e47b4c756182512b11d75005d
  - logs/compile-no-metadata.log sha256=8f7ea641b17016981122ad33c36dee7a2b23a7717ed3178baa92fd513b0a69c2
  - logs/compile-sens-call.log sha256=2e98490f22352b36ff3fbad5251ed630cd890e14539aca4bef44958051790808
  - logs/compile-sens-nocall.log sha256=735e36d68273bca0985d5e4926b92df5c39f0f289080c611f4c7565099068f32
  - logs/compile-tampered-metadata.log sha256=94ba987dcade1f555290ccbf7ab1d750f006903aabce6089923cd5df41d7106c
  - logs/compile-u-await-in-return.log sha256=95b4cc452805074ccd2ad18822220bf38b523150e25287834c630975d9e0b86f
  - logs/compile-u-await-non-task.log sha256=73b1d5a771d14552a4f923bf1821263e60a95830cf30a412dee817c462e3e3a2
  - logs/compile-u-other-member.log sha256=422d269d178878c0cd7f530493d85dcc8c0248163f9b41eafd9757193de063c5
  - logs/compile-u-suspend.log sha256=d867cbfd1ea5b5b5025174bd8be4394ebb93395a0c6a821a08a0bf6c99687eef
  - logs/compile-u-suspending-call.log sha256=e418e99f9dfdc1817781d6893a59e313edbaed80bb9175f58ac5b36aeed189ff
  - logs/compile-u-task-as-int.log sha256=6192f0441bd85f3c8aa2c2670c63135e4625a3a7338ec51e624ce525adf60566
  - logs/compile-u-two-awaits.log sha256=206ea9fd57936275c8d953e4ac61c984e104a2f0947f65c2cc4f0fd8bad400d5
  - logs/compile-u-unknown-call.log sha256=72a8c62b8648adf2d5b49243901149bde606516baa39eaf2601c70226e7b0029
  - logs/env-dotnet-version.log sha256=8862049a7e2555218e93cebdb7c4b6ba220926e6040e7979c233234bca060292
  - logs/env-gcc-version.log sha256=5a9b88fd353e7c0423cf09a3f81c799bedec01a6de06a15d7bc06342bf81faa3
  - logs/env-git-branch.log sha256=4b9da6f66645b3b39d23a97d946aef50675f02ff8f62b5e0ed87e6904bbc9a02
  - logs/env-git-head.log sha256=cc8b8ab8ae0ca701259ff68d34b511a8c9b6eb887316971e7e69bf499b0e3413
  - logs/env-git-status.log sha256=145dbce9287589d74337da90ccd4f3346ba4b7413c0d83fa1a21053a43560d1d
  - logs/env-git-toplevel.log sha256=a37598e7108fb60c20c3e5c850bc89c91ad631a607f8af7b61eba8b6bd4ba109
  - logs/env-llc-version.log sha256=4854ada2f9513cb2cfd7e5172a43358a1fe393f4f0f5dfadff9c8e3d3cfd6f2b
  - logs/env-llvm-config-version.log sha256=ac17a996105b73df3350d3ee8cc7e9c567ad1d858e46a2ae33974fbe182a7021
  - logs/env-opt-version.log sha256=0364d0c4ec5afc8bd0500e41617222e83b1fdfe530b5b64286be99a50eb3dffc
  - logs/env-python-version.log sha256=2ac060da5eb97a3d54fa47f22a9b8eb4964ea6f72e39996893e560a620e97c8c
  - logs/env-tool-identity.log sha256=c04ad83a53643c001fee3a3f8459f4eae571a7f0e03687e9912bd8343617e7e4
  - logs/first-failed-runner/env-dotnet-version.log sha256=8481fa3ea79fccc926bb31f1737ee44f09f6fde6dc0a6ba0a2708dd9fa3704c7
  - logs/first-failed-runner/env-gcc-version.log sha256=997e3251b719f355c46222597f651b528a09121e0efa2cf6bfb603e949291dc2
  - logs/first-failed-runner/env-git-branch.log sha256=c7f4c81f180d8f1253b979cbc9123a534f7dec45b4de9ad55883ed90c1189ed3
  - logs/first-failed-runner/env-git-head.log sha256=956434c0f04aed0c3143a1c2880da9bfb9ddfb0c03d39c5eca09dbfd0f5f4a15
  - logs/first-failed-runner/env-git-status.log sha256=12c839c76ac12221333a1b98c3089e80772f59744339d51b0480c17143a5cbe0
  - logs/first-failed-runner/env-git-toplevel.log sha256=731cd4d37ed25fd49a8615234ac6c05bd1584eefe0b6fedec82f2ea27b06184e
  - logs/first-failed-runner/env-llc-version.log sha256=8dd81bea7a236646b4e16a35061feefc60c7b487bfa7ee0cc882a9052da78456
  - logs/first-failed-runner/env-llvm-config-version.log sha256=c4685f0fc55a20453d1ed52e39c17615caa0c668731c50aa1d58a46070304f7d
  - logs/first-failed-runner/env-opt-version.log sha256=12bed1f44c1b00c61315b85574a80a20ec07752309764dc1c2d42c817cb2187d
  - logs/first-failed-runner/env-python-version.log sha256=d8761228c5970696f2f5815157e9080b12a77891f0d6c195d13972cce28cce0f
  - logs/first-failed-runner/env-tool-identity.log sha256=144bc5c2254297dc0395627e313cdbb8332f3b8764ded64ccb36bea98f6df689
  - logs/first-failed-runner/firstpass-note.log sha256=8877a02224566d00412be9bc0ab9f3f8cbcd089ac85ce82fa38a10ab633d3070
  - logs/first-failed/verify-step67-firstpass.log sha256=4da6a89a6c55a79026ec683acec61d2cfce1be5913ba22715a1f776dd0bef186
  - logs/inlinecancel-summary.log sha256=89cf84bc81523999c00a015e49dd7612f232d0050c5ef4733a16d29e1d6594af
  - logs/int-summary.log sha256=20561836e4df4b1bd567734f1bb2893ab61aa84fa7f626bd49d8ba1caf78d853
  - logs/link-int-v1.log sha256=dce3c638c9189f75d75530029384a385bc0b20a7222150bd4f1f509bfb2a4ae9
  - logs/link-int-v2.log sha256=5cd8b451e7a6e7792b7cf9f26f03623c94f31fffb6172121a51b35581fd01efc
  - logs/link-migrationawait.log sha256=16f18689229abafe531e22590e111b0d73af5b9a953f0b1d0f6e1f95ff84cbc3
  - logs/link-sens-call.log sha256=5b9878ccb0bd1897d58fc8b24604eb9130366af4df55da8c5366584c35a89fde
  - logs/link-sens-nocall.log sha256=f7639ba20e0d31cc513ae82f133a038db4f1c8800fedb678a6067e6100787578
  - logs/llc-int-v1.log sha256=d0aa3511057b63774276dddd4ccbf62ebc4b8c13863d9497d17c0a3c04fee340
  - logs/llc-int-v2.log sha256=e8d0f89f79e0f350436a197e8b52dd5d00d1e7708ae0753e04dae00311502597
  - logs/llc-migrationawait.log sha256=48ff0f82807ca0c7d22616a4365aa016484bfd2eec26d3998cb11ca709d718de
  - logs/llc-sens-call.log sha256=9caf1c1d741f2781adf55ab306d70f7ac5c3454ecade7b138e5f579e1e323f9e
  - logs/llc-sens-nocall.log sha256=fb3641a7f3efcd6c37d97c5010a308d1a30ab9e7308394240eaee589ce19186a
  - logs/metadata-blob-compare.log sha256=bb830d4d4b2c56a9187e649b0e7e85271bca30b4ec841f2082c5b616bc592bc2
  - logs/metadata-inspector-cancel.log sha256=dc6f44b53e785db0f8877a15936e69bc8573ecacc2b79ca88566a5cd74dd64b2
  - logs/metadata-inspector-cancelinline.log sha256=f2ccf82cd136b0756c337712cce4ef2af7765f4399dccb4f679fa63cdc4dc131
  - logs/metadata-inspector-completed.log sha256=8ed51a402a12851ad72851a87fc4c393e45f119af818d0d2c5027467af1e59b3
  - logs/metadata-inspector-fault.log sha256=9566640a414be03818e9085e005a3e14cdc3a2ba8d144379ee497d9381c4fba6
  - logs/metadata-inspector-pending.log sha256=f7c7001851ef84bf0217a63753c4d56463d2e7afb20e2e041ecf47bfd6f24168
  - logs/metadata-inspector-step24.log sha256=487a7d977e431d6ef68d9b441c81208aab4af4d31d83a7efc22d9dc3076c0a1b
  - logs/nm-int-v1.log sha256=057e34df859041284363e46d43317c1f19a4027edf70dddffc30493d4f54983c
  - logs/nm-int-v2.log sha256=77b0c0dc8e9f4aa5e026bbd2fcc83a36cf7d3141070cdfb7f114a81e1cf4d72e
  - logs/nm-lib-migrationawait.log sha256=c00c46aa1c3d35268b54886de1155a888f913263c66f0a1e9d8b13c1ccf563c5
  - logs/nm-lib-sens-call.log sha256=024bd9817beaa3e9e1f9a6a184ddf521ed9d9ff3c6172bd339dca324574b8b08
  - logs/nm-lib-sens-nocall.log sha256=d03f032b099ce7643b6b8c074aa41dda6e3a2fa3c7931e191962503b6b4bcedc
  - logs/nm-migrationawait.log sha256=3d361001fad753f20948f4c3425ec5c369cdf01b02955ba59cf1fa685694cb9c
  - logs/nm-sens-call.log sha256=c16f214f3dcdadb66677d839664f0d8d8bf507ea8d9c1fd3ab4f0248be391de4
  - logs/nm-sens-nocall.log sha256=3523165fc91bc5962f5506ce151c301460011dc08bce9f7e7c91210c0d59b472
  - logs/objdump-migrationawait.log sha256=76920210a5dad6445d8f807d441b9d09ee9e999847af74ba23aa70a65c8d0ac1
  - logs/objdump-sens-call.log sha256=4d5343b6f3f35ec1e4d081ab1b5af34bbf8c91feadecdcd33d98df265ce17587
  - logs/objdump-sens-nocall.log sha256=6896d8ba4200145d3384a017444b6cedc66764e10bda9725f35ff17649780bb6
  - logs/opt-lower-int-v1.log sha256=278488ff8c7c6c252babc8f1f669f757ddfd6e1c83f7b9c80e01091e8553bb5e
  - logs/opt-lower-int-v2.log sha256=5318e87919f5ee8beef40ba17974b91aafa62ffbe0a3d9f6393401f6293ba92c
  - logs/opt-lower-migrationawait.log sha256=36d41b6d9042a1ebe97107de067a97b9f5b9183cfe427803d423cfe6da036ae0
  - logs/opt-lower-sens-call.log sha256=4f3b3bd1d66bb02611a4f06bed65a89d3b66b78a0be278c9e40bd743e16792b4
  - logs/opt-lower-sens-nocall.log sha256=93e8e4b854e3db5e19fdaf6d0fc63d030e9405e0ac35ea15c33a8fed0c756115
  - logs/opt-verify-int-v1.log sha256=565d19409b45ccfe39ad803c0af2e3027e81a6277bfe823491f1ce0e7986d024
  - logs/opt-verify-int-v2.log sha256=a85e5482c4c1a492732f92726f1c3b882f29d72ee086e91317a9f77f06a1f301
  - logs/opt-verify-migrationawait-lowered.log sha256=99c773ba3a953e69028c80db4baf6baed90c46eccef3143b16a74d6a1f6f4b7a
  - logs/opt-verify-migrationawait-pre.log sha256=612ddcabe7d2dc9e90ae72092a31ee25639109ca1059d09f34226f808c37d3ed
  - logs/opt-verify-sens-call-lowered.log sha256=872cfe6cfd1ed9597c2fe1d1c0163173700ea8198af82729c200f96d9b8c4e09
  - logs/opt-verify-sens-call-pre.log sha256=ad3dc70ae0b7cccc7a631594941be42d5df049196875c35b89033cbe02b01a0e
  - logs/opt-verify-sens-nocall-lowered.log sha256=7c54f81a2d4833022fcfb93e1f7ea5d8e77128704a7b23c88998704d3670793c
  - logs/opt-verify-sens-nocall-pre.log sha256=51676ba0cd7a723b7464916a17a506d6feb5b765bc911b199404e2cf2ed2a7aa
  - logs/regression-after-on-cancel.log sha256=26710cf45cd0c8fbc5a5e3c8a59f7198da6a3426d45c0394880791dc86eacee6
  - logs/regression-after-on-cancelbefore.log sha256=6b6cd2d9c286600f802bedd157a0a2a04f37f91698d07c04af4c854272618741
  - logs/regression-after-on-cancelinline.log sha256=6f2b50ffc931de40566ebeb1b067901d44c11c9595b12e8702d8f0e28761dac6
  - logs/regression-after-on-cancelmig.log sha256=8553e3e8871bc17bbf8b37c478af140029d42c47d71906c02cc1bac114bd5b03
  - logs/regression-after-seed7.log sha256=9e19e18f3c3d6bc4fdf2a1fe01a4437c5be4593ba27616c77d614d6870bd2a6d
  - logs/regression-cancel-001.log sha256=012ce9abc53703fcb78b35ba16f536287a1d5d4db9fb6a9996bac3f4fa0fee76
  - logs/regression-cancel-on-after.log sha256=060866c56a9366d7b2e2944d78b5c83ed36de045b116cd619eabd6d65312d120
  - logs/regression-cancel-on-cancelbefore.log sha256=2587acb94fe453ef9c5f476fa9313fb9c269351ac3751e4d59b0f39a9d2f66d3
  - logs/regression-cancel-on-cancelinline.log sha256=b1a60ac7e7cfbce2297ba6ec779c23d26c60c6b184587018b64ac3635ab5b1e6
  - logs/regression-cancel-on-cancelmig.log sha256=c2fc37d7fd96efb27b8b13688ec68cb95ce4140ea489b4349a0eb38bd3160f77
  - logs/regression-cancel-on-fastcompleted.log sha256=80e7c31b02324de8514fcdb7b638eac156bd4b19e5b728d5290155f753fb5f2d
  - logs/regression-cancel-on-fault.log sha256=39eca65bea678e7dad117ab200d3ec7769b7e8fbaae60e64c297d258894f1ef4
  - logs/regression-cancel-on-obtain.log sha256=e9e5ede19bc701b4f57d16522cdd9b8433aa65c2a22a8c925542830c383a1b95
  - logs/regression-cancelbefore-001.log sha256=cf5c109b9493e3fbb2b459fea4b1cda130d861415e7135a8baa59abee1e876d8
  - logs/regression-cancelbefore-on-after.log sha256=080b4f18f3a27e2c53ffd57be8f5f30c6837d07ecd437bbd8de817fcb3a8dfde
  - logs/regression-cancelbefore-on-cancel.log sha256=4fd26e24446a0d8ad19fdb06744e73edbdf69a35050fe34d88ffef009d4784e1
  - logs/regression-cancelbefore-on-cancelinline.log sha256=10f602cc4c98d93842c570621494400f23ab294a95053051b3532ca07f782259
  - logs/regression-cancelbefore-on-cancelmig.log sha256=20f43a8ba1927eae0f7e2557c86aa18ee3ae3ab596f7c6dcbee9a53a02026e85
  - logs/regression-cancelbefore-on-fastcompleted.log sha256=ac96503e6a81edc95387e1e2034f45f37f229f4be4ac89d4bd88b4e754d7584c
  - logs/regression-cancelbefore-on-obtain.log sha256=e968ea38a0a5fcc4aa31e59520ca32d1a477cb854b22762f476e05a27f172aec
  - logs/regression-cancelbefore-seed0.log sha256=74d374c821b09d21c468d067111693d191d3d6ddcb1a59a5232bbd1d10f3faea
  - logs/regression-cancelinline-001.log sha256=2d5dde0386bf5d8b0450b3a02f80610a68665a3e45814689a49d01c265a73096
  - logs/regression-cancelinline-on-after.log sha256=9ba3f8015822f0a465922ad012c7b31a3ea01542757e302d20a1a000e5ee9444
  - logs/regression-cancelinline-on-cancel.log sha256=02babb80e186508aa269b4af4a40730311246df1525b472a4ec18aae7de9016e
  - logs/regression-cancelinline-on-cancelbefore.log sha256=d31defcfd83e1429526f4b9cc738c4dc9d02713eeed21249e0e20a4c0243ba7c
  - logs/regression-cancelinline-on-cancelmig.log sha256=37cfa3577f95c20507604df5a5e8d09a57b4b8d66a0250f610a766e077d98e29
  - logs/regression-cancelinline-on-fastcompleted.log sha256=09dba3f44d0b600e408992b6b62481f7643152962ac0d7e0665153e536c16ba1
  - logs/regression-cancelinline-on-obtain.log sha256=900d10a58af1a65deda30661957f47ea7516abc8b15fbed04fea6698b283ff35
  - logs/regression-cancelinline-seed0.log sha256=b9e929e6929f4f4bfed86781f7d8111500d8b7c7605c2b40b010a1764556ec27
  - logs/regression-cancelmig-001.log sha256=3548b151fb85de90202def0f9c4eb899aaf98a55df84fdc9fee5360362fd38ca
  - logs/regression-cancelmig-on-after.log sha256=13adf6d237fd41d1cdb6442f241d45ee9a6e8f3869e09c4a932ac191bfae61de
  - logs/regression-cancelmig-on-cancel.log sha256=ee801361de154e4160df5325236909ec58d1d591b70209ba0c3850d0552e81be
  - logs/regression-cancelmig-on-cancelbefore.log sha256=0053f23a6b300476158f3bd0c67a703750f6e92e021f0c75e1a5c06e80ba27bc
  - logs/regression-cancelmig-on-cancelinline.log sha256=97ac1ba57d5a06215ce079ccca2835ea777d0f1c927dae4115fcbcfdad445133
  - logs/regression-cancelmig-on-fastcompleted.log sha256=926fa5e357b6f2b2570a3caa1711e602aff310e11193bb80397ce0a7ccfc7299
  - logs/regression-cancelmig-on-fault.log sha256=8aec503d90d5c6bcacb88bc15d5f0fcc8e324ca8d927f6c323dcea085cf72551
  - logs/regression-cancelmig-on-obtain.log sha256=05f5b67b7e7e5b2507c7b30e4fd9a3811211ad04542ffcfcecc7ca7496138f29
  - logs/regression-cancelmig-seed0.log sha256=7fc518230ff99421d994e16878f41b5dd663f007604d09a1a6b7c92188b57a5f
  - logs/regression-fault-on-cancel.log sha256=dd4b9f77d7cfd58030ea1c979c8c403f6ce0502ee46c269fc241b953887306f3
  - logs/regression-fault-on-cancelbefore.log sha256=440982bcfea4c46174fe2a958acf3fb4a844245ada8a6160b2c077473ac2f8bc
  - logs/regression-fault-on-cancelinline.log sha256=c7ccbb382ce6a821a63a8ce425de35c90702d3fa25fac361ac9b579dea7eb549
  - logs/regression-fault-on-cancelmig.log sha256=c704d82238ec926de1ebad9c2daf789632b5b8f3eec029d65808d93b134442eb
  - logs/regression-faultreg-seed7.log sha256=ac9e199d58b31b689b9132bed8e8b55ba5c27217d06c42808b05dae3c7cb320d
  - logs/regression-inlinecancel-summary.log sha256=b35e2578390f8603a5dfe34c5ba777790a8742cf62465b77a6f523a8e9d03a27
  - logs/run-after-seed0.log sha256=d4315e1aea339a5336561b22e1623db2353662104d1a4f4b97fff00464f57de8
  - logs/run-after-seed7.log sha256=b4aa8cf2b525d4037894efef3ed4b2da576117f0aa85471d650a6e6553690928
  - logs/run-cancel-001.log sha256=38a63d295dc35540c60a36a6f669753307058640ac80d7fdc0196679e43934f0
  - logs/run-cancel-002.log sha256=00a9cd63ff353e4805f030c6c234d667f6168c3a172c3c5c00e114d98aecbffc
  - logs/run-cancel-seed0.log sha256=8dba7b82811217cb3904fb144fec35c0eaae549f88d7bbacef8eb1fc67989339
  - logs/run-cancel-seed10.log sha256=ee193e7ef02194f09dfebd45ee2c304ce0b9b9df6f553cc3e2834fc75d7efbc1
  - logs/run-cancelbefore-001.log sha256=921a231556312195fc35ab2880352ed61eef7bf0d97f0c7fd8bb25ccead3331b
  - logs/run-cancelbefore-002.log sha256=64bcc090b5c6cb65795833a9d4318ecb63dc3f5668de2fa4b14c16418588f234
  - logs/run-cancelbefore-seed0.log sha256=380fefe4e045f808bcc67c1e1576e06f743995d34775b86ba18d71c5508819bc
  - logs/run-cancelinline-001.log sha256=80dad6f753b0038dd8a623c3863cd8fd26248863f3fd8bac167e67f6aee6c4ad
  - logs/run-cancelinline-002.log sha256=38bd48c56bb23afada9964a8136a266b4b598054f75d474c1bbe868282592abe
  - logs/run-cancelinline-seed0.log sha256=822c498133de07fb8f7aa94ce760e0e8a93c5bcb1252d3334b27dae190bfcd0f
  - logs/run-cancelmig-001.log sha256=b480c25958b7a874ab4a871f154687b18cb942bc91bf29217000a8f66b006a25
  - logs/run-cancelmig-002.log sha256=c061eb86b46026ef858216f8e6edb3ce5653c973ca5f48eb3576b3950dc58049
  - logs/run-cancelmig-seed0.log sha256=2f43b20115b54cf0f0a3dcbee854eae99539e390a3d02a32b082a5ec4e6a890b
  - logs/run-fastcompleted-001.log sha256=67d2945b054befa0f29ecac602fa9e856452785133b60d4515699bae64042565
  - logs/run-faultreg-seed0.log sha256=d4a9f1128db52e2e32e771ee9b2b077f8bc0d3c69c6968642d29b8de31faff96
  - logs/run-faultreg-seed7.log sha256=8a0fe41143bc3f68511e8b3ae1907f0f6b2dc45f7db7876cafbb3b00b7204971
  - logs/run-native-int-v1-01.log sha256=7dcc47d2a14ddd004d7e8eb1f8ed3f30154d92b84277eb843feea204570e59ea
  - logs/run-native-int-v1-02.log sha256=2bee753b828e8df9aa70b6532103ea791560883d62d8547e180ea7805dc2ea31
  - logs/run-native-int-v2-01.log sha256=0bbe6097a7cd33624b5b2af934dc0aacac925939c0a8119ae89fe60b0eaa584f
  - logs/run-native-int-v2-02.log sha256=b3ac6ca123bcb6bd11e6ff3d4ef8c205dc50160f33cf7ebb139435f7028a00e5
  - logs/run-obtain-001.log sha256=8489c99ffcb24e940b2b12c3bca7a532afe54a35629e886569b1580e1291237e
  - logs/run-sens-call.log sha256=9249af42f915324f76e5c40b06725cf001861d5edb6c89de208956ca9168dc6d
  - logs/run-sens-nocall.log sha256=38502817779499526f32d677ee658f777ebd269f05904db6a53239abf435f5a0
  - logs/sensitivity-summary.log sha256=721ff17b71fd506e7f029d31973bb088e67c27d9417f66f79a2cb8c7e8974306
  - logs/task-start-compat-step67.log sha256=cddf5f21d00f2ce7a32d7aea219fcb322f25a012025434e51f7f66577087f17b
  - logs/unsupported-summary.log sha256=1b4f81c9f276a6d8af6fbdfc40ab57de75822c697c6b2771a08b29119a52c080
  - logs/verify-step67.log sha256=b6750a8c70a5b42b12ada0f2c5f18a161f929c26dca78a20c79342e9c2f7f947
  - observation-step67.md sha256=5dc28255de9765496c4bdcc70cc45d20c795ae063286e866d5ed70b1cca8be75
  - open_status67.py sha256=990a3f158d52a2760423b85f74d52cdd50652f4c875d6ebe72e0ad4c816cdc44
  - preserve_firstpass67.py sha256=20cf4d20ce1d4236d76cbfbf5fe8470a2094e9b59ade6d6c68753ccd1c02ee0b
  - preserve_runner67_firstpass.py sha256=114b82b32db7069d483116905bd47fb0bfc73ca1a98646a390c4e7dfc68b4e09
  - run_step67.py sha256=cc1967289a734487d667cbaefc23781dc5d9b03ff79f2dced218fdcbfc9cce79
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
  - scaffold67.py sha256=6d4154b0eea6cf7f71acc6785f0e4158e26b90d445312a511009ce2d9d1cf04b
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=6c4fb3a40b58ecd1101dca64d76b8e95759d78997216d0aecd147ae9146e2b8b
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/libcancelawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=6dc03d98358fdc8dd7553aac1d8e7cfa6c9895a3bcfd59438bb5270a2dc3e5f9
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libcancelawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - verify_packet67.py sha256=a597c2c9b36b2d7a4b445884b31e38863af2fc09fc15cc3d2ff70ffd492e1bb6
  - verify_step67.py sha256=90c867f988eda82bca67e73511ea4f18a39a399c604dfe1d390f74cd60419246
- Evidence pointers (full logs under evidence root):
  - observation-step67.md — unchanged Step 32 protocol, fixture/host cancelinline delta, the pending-on-A -> inline-gate -> nested continuation stage4-deferred -> registration-return -> probe_before -> suspend -> ack-claim origin=2 -> probe_after-on-A -> cancel-extract-on-A causal chain, lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (migration in before/inline, loop progress in before, completion/cancellation races, ABA, forced-GC cleanup).
  - logs/run-cancelinline-001.log, logs/run-cancelinline-002.log, logs/run-cancelinline-seed0.log — credited traces (TASK_QUERY completed=False -> BRIDGE_ENTER register -> REGISTER_INLINE_GATE_BEFORE -> same Task Canceled -> CLR_CONTINUATION_ENTER nested on A antecedent Canceled -> stage1/stage4 deferred -> CONTINUATION_REGISTERED -> BRIDGE_EXIT register -> CORO_PROBE_BEFORE on A -> HOST_YIELD_OBSERVED Completed/1/0 -> HOST_DEFERRED_OBSERVED_INLINE -> HOST_YIELD_ACK stage11/stage6 origin=2 -> CORO_PROBE_AFTER on A same frame -> TASK_CANCEL_EXTRACT on A code 32031 -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=cancelinline origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1).
  - logs/run-cancelbefore-*.log — accepted Step 66 before-ordering regressions on the same library (no inline credit; rejected under cancelinline).
  - logs/run-cancelmig-*.log — accepted Step 65 ack-first migration regressions (no inline credit).
  - logs/run-cancel-*.log — accepted Step 32 cancel regressions (no inline credit).
  - logs/run-faultreg-*.log — fault regressions (31031, outcomeKind=2; no cancel credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, outcomeKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/inlinecancel-summary.log — all cancelinline/cancelbefore/cancelmig/cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-inlinecancel-summary.log + inlinecancel_predicate67.py — same-executable predicate receipts (9 accept / 34 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-cancelinline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed-runner/, logs/first-failed/ — preserved runner first pass (exit 1 NameError STEP66 before any build/run; fix in adapt_runner67.py only), verifier first pass 270/271 (sole preservation-check failure); candidate changes between passes recorded in observation §6.
  - logs/verify-step67.log — 271/271 PASS; logs/compat-step67.log, logs/task-start-compat-step67.log — backward-compatible PASS.
  - do-report-step67.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 67 candidate at N=67/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible inline-cancellation scenario — the actual Kolt await observes a real Task<int> pending at await-path selection; inside the still-unreturned registration call the SAME Task transitions to Canceled; its real CLR continuation nested on the registration thread calls the native C ABI trampoline with an opaque operation token before registration returns; the inline publication is deferred (no claim, resume or terminal delivery before acknowledgement); after actual yield and acknowledgement exactly one synchronized claim resumes the same generated frame exactly once; the native caller receives exactly one canceled, not fault or success, with no re-entry, lost outcome or managed unwinding through the C ABI. Compiler `compiler/kolt_cancel_native.py` (sha256 `0fafaa4d…f232`) and bridge `bridge/bridge.c` (sha256 `0cca1b9f…0100`) are byte-identical to the accepted Step 32/65/66 artifacts (single synchronized claim with outcome/ack flags, cancel branch before fault branch and before result extraction, Step-29 in-coroutine probes; pre-lowering IR byte-identical to Step 32). New fixture `fixture-cancelinline/Reader.cs` (sha256 `b25f04a3…880f`) is derived from the accepted cancel fixture with the TCS created WITHOUT `RunContinuationsAsynchronously` (CancellationTokenSource registered `TrySetCanceled(cts.Token)`; `RequestCancelPending()` returns 1 only on observed `IsCanceled` of the same Task); the accepted RCA fixture is retained byte-identical for before/ack-first regressions. The host delta is only mode `cancelinline` on the separate `host-cancelinline` host (`host/Program.cs`, sha256 `21f900df…cdf30`) mirroring the accepted Step 63 `faultinline` gate/order on the cancel path; the proof delta is `inlinecancel_predicate67.py` (sha256 `81c3dd51…04c1`), which accepts cancelinline traces only under cancelinline (inline gate inside the unreturned registration + nested continuation on thread A + stage4 deferred + origin=2 required) and rejects before/ack-first traces under it and vice versa.
- INLINE-CANCEL-1 evidence (judge from saved traces, no reruns needed): the actual Kolt await on A receives a real pending Task<int> (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, single query), enters `register_continuation` once on the opaque token, and inside that still-unreturned call on thread A the gate cancels the SAME Task (`REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False taskStatusBeforeGate=WaitingForActivation` -> `RequestCancelPending()` -> `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True taskStatusAfterGate=Canceled`, same handle/taskId/token, osTid=A); its registered CLR continuation then runs nested inline on A during `ContinueWith` (`CLR_CONTINUATION_ENTER antecedentStatus=Canceled`, osTid=A, A alive) and publishes the outcome through the native C ABI trampoline (stage1 -> stage4 `outcome=1 acked=0 claim=0 resume_count=0` osTid=A) strictly before `CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1` and `BRIDGE_EXIT op=register_continuation`; only then `CORO_PROBE_BEFORE tid=<A> seq=1 match_a=1`, genuine suspension and ramp return (`HOST_YIELD_OBSERVED … parentDone=0 taskState=Completed outcome=1 acked=0`). Runtime-recorded Task state, registration boundaries, OS TID (host asserts `CHECK_PASS inline continuation osTid=<A>`) and the nested call distinguish this from an already-cancelled Task (query would be completed=True and gate-before would not be False), from another thread's callback between registration marks (osTid != A), and from `before` after ramp return (there `HOST_YIELD_OBSERVED` is Pending/0/0, the continuation is a pool thread after ramp return and the before-ack markers are present; here they are absent and the continuation is nested on A inside registration). Terminal `Canceled` is observed on the same awaited Task in the gate, in the continuation antecedent and in `TASK_CANCEL_QUERY`/`TASK_CANCEL_EXTRACT`; the request alone without the observed terminal state is not credited.
- INLINE-CANCEL-2 evidence: the inline publication is deferred with no resume right — at `HOST_DEFERRED_OBSERVED_INLINE` (continuation trampoline already returned DEFERRED, `CLR_CONTINUATION_DEFERRED`): `inlineAlready=True inlineGateRet=1 outcome=1 acked=0 claim=0 resume_count=0 continuationEnter=1 continuationAfter=1 continuationResult=-2147483647 continuationOsTid=<A> cancelExtracts=0 resultExtracts=0 faultExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled`, no `CORO_PROBE_AFTER` yet, frame not re-entered. Only after `HOST_YIELD_ACK` does the single synchronized claim fire (stage11 -> stage6 `origin=2 claim=1 resume_count=1`, same token), resuming the SAME frame exactly once: `CORO_PROBE_AFTER` first in the generated resume segment (same token/childframe, seq=1, tid=A, distinct=0), then `TASK_CANCEL_QUERY status=Canceled` and `TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031` exactly once on A (`cancelExtractOsTid` == probe_after TID == continuation osTid, handle/taskId == continuation), no `Task.Result` access (bridgeResult=0, resultExtracts=0, faultExtracts=0); the native caller receives exactly one terminal canceled (`HOST_ACK_RETURN ack_result=-987654322`, `RESULT=OK mode=cancelinline result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647`, loopDispatched=0) — distinguishable from fault (`-987654321`/kind 2/code 31031, preserved as faultreg on the same library) and from success (not seed+35; accepted `7 + 35 = 42` after-regression preserved separately) — with no managed exception unwinding through the C ABI (cancel callbacks read Status/IsCanceled only, never throw; process exit 0 with empty stderr, the terminal outcome carried by token/ABI values). The trace `Canceled -> inline publication (stage4) -> defer -> yield/ack (stage11) -> claim (stage6 origin=2) -> resume (probe_after on A) -> native canceled`, linked to the same Task/token/frame, shows real delivery and distinguishes premature resume (claim/resume_count=0, no probe_after before ack), lost wakeup (the inline-deferred outcome is claimed exactly once after ack) and host-only completion (extraction performed by the generated cancel segment of the same resumed frame).
- INLINE-CANCEL-3 evidence: handle, token and frame remain valid through last use including the active registration call (gate, inline continuation and trampoline carry the same handle/taskId/token; frame's `probe_before` after the inline publication is the same child frame, `tokenChildNow` equals the yield child); the inline outcome alone releases nothing — `bridgeRelease=0` at the deferred observation and the first (single) `BRIDGE_ENTER op=release` strictly after `TASK_CANCEL_EXTRACT` (index-checked by runner, predicate and verifier); Task handle rooted (`GCHandle`) until the single generated release in the cancel branch (second host probe ret=0/Missing), cancel code extracted before that release; token valid in the bridge live registry through publication (stage4), ack (stage11/stage6) and the refused live reprobe (stage9, claim/resume_count unchanged at 1), released exactly once after destroys on A (tokenRelease=1/0); child/parent frames destroyed exactly once each on loop owner A (repeats guarded); retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim=1 before/after); no repeated resume, concurrent destroy or retired-token use in the checked scenario; all cleanup observed before process exit (`SUPERVISOR_JOINED`). Delivery is the ack claim, not a wait on the awaited Task. Recipe preserves actual commands, versions, target and exit codes per log.
- NOT proven and not to be credited: migration in `before` or `inline` (inline TID proves registration ordering, not coroutine transfer; resume on thread A is the claim protocol's observable consequence, not migration evidence; A->B acceptance remains with the separately checked `after` scenarios); loop progress in `before`; a completion/cancellation race; concurrent ABA/token-pointer reuse; cleanup under forced GC; races of release/destroy beyond the exercised ordering; migration at every await (not required); timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop-owner thread A, inline continuation on A, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14.0.0, gcc 11.4.0). Executor verification is verify67.py 271/271 PASS exit 0 over saved artifacts (runner first pass exit 1 — NameError STEP66 before any build/run, preserved under `logs/first-failed-runner/`; scaffold/adapt anchor stops and one runner summary-note regex corruption were fixed before any candidate run; verifier first pass 270/271 was solely its own first-pass preservation check, preserved under `logs/first-failed/` via preserve_firstpass67.py, candidate traces unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step67.log` sha256 `315ba57fbbe15d3940d5507c20467cd34e93c16df335a3d886c066c2c95ea258`, binds `source_sha256=2d62c97bbd50430d2cff1d09ede4fdddc62c02ef3040c43902c92c5537b61dad` with cp/cmp exit 0) and is therefore not a packet pin. There are no stale packet pins: `freeze_status67.py`/`copy_checkpoint_freeze67.py`/`verify_packet67.py` were final before the pending packet was rebuilt, and all packet pins were verified live at packaging (`make_ready67.py` holds on any mismatch). This receipt's own builder `make_ready67.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
