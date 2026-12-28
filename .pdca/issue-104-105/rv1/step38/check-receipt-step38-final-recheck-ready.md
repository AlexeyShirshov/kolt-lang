# CHECK receipt — Step 38 READY final recheck (final corrective freeze pair attested by primary)
READY for independent final recheck CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=38/r=1/n=3/3 from status (current final corrective attempt; n=1/3 / 71/71 and n=2/3 / 78/78 references in the packet-derived body are historical and labelled separately, current verifier result is 83/83); prior CHECK reports r1+r2 pinned verbatim in the packet body with both keys' histories (step38-e3-feasibility-and-remaining-work closed at n=2 recheck; step38-await-cost-2/pending-callback-zero-attribution first occurrence at n=2, not a recurrence, corrected report-only at n=3). Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-38 final corrective-attempt checkpoint pair (N=38/r=1/n=3/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1762111/1762111; mtimes 2026-12-28 02:35:30 +0500 / 02:35:30 +0500.
- Git: ahead 7 (steps 31–37 local commits, not pushed); only status file modified-uncommitted; no step-38 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0753132c…ff49c3e5, superseding cc9170fa… pair.

Proceed with final recheck of step 38 (attempt n=3/3): report correction withdraws the zero attribution of pending resume-callbacks (measurements, sources and the previously CHECK-accepted feasibility conclusion unchanged; verifier over saved artifacts 83/83 PASS as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 38 boundary (complete, verbatim)

# PLAN — открыть шаг 38: затраты completed и pending `await` в #105

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 37 закрыт (`N=37/r=1/n=1/3`), чистый HEAD `3d3f70aeffffb5a791ba7bd175c7a718d532781f`. Принято перекрытие доставок двух независимых Task в двух наблюдённых прогонах. Оно не доказывает общую потокобезопасность, ABA-безопасность или поведение при перекрытии с forced GC. Для замера используются уже принятые успешные completed и pending пути, а не результаты шага 37 как численный baseline.

## Результат и приёмка шага 38

**Один сравнительный отчёт по `105-E3`: добавленные аллокации, число handles и межъязыковые вызовы на одну успешную операцию в completed fast path и pending direct-resume path.**

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-AWAIT-COST-1` — из `105-E3`, `105-P2`, `105-D1` | Обе серии исполняют сгенерированный из реального Kolt путь с одинаковым вычислением и проверенным результатом. Completed Task обрабатывается без suspension; pending Task подтверждённо приостанавливает корутину и доставляет результат прямым CLR → native resume. | Артефакты и события запусков связывают исходник, режим fixture, состояние Task, результат и cleanup с измеренной серией. Они отличают два пути от Task-only, CLR-only или запуска с неверно размеченным режимом. |
| `105-AWAIT-COST-2` — из `105-E3` | Для обоих путей приведены наблюдённые **аллокации на операцию** и отдельно добавленный вклад await/interop, с разделением managed и native там, где он наблюдаем. Указана база сравнения — получение Task без await при сопоставимом режиме fixture либо наблюдаемое раздельное отнесение затрат на получение Task и на await. Несопоставимые итоги не вычитаются. | Сырые счётчики и границы атрибуции отличают затраты fixture/создания Task от добавленной обвязки. Для pending явно указан охват участвующих потоков; ненаблюдаемый вклад не записывается как ноль. |
| `105-AWAIT-COST-3` — из `105-E3`, `105-P3..4` | По каждому пути указаны число созданных rooted handles на операцию и наблюдённый пик одновременно живых handles. Отдельно приведены **вызовы через ABI на операцию** по направлениям native→managed и managed→native. Единица перехода в этом отчёте — вход в межъязыковой вызов; обычный возврат не считается новым вызовом. | Наблюдения связывают создание и освобождение handles и фактические пересечения ABI с теми же операциями. Opaque operation tokens не смешиваются с rooted handles; подсчёт вызовов не выдаётся за трассу внутренних CLR-переходов. |

**Семантика замера:** повторные серии после прогрева; знаменатель — проверенные успешно завершённые операции соответствующего режима. Указать границы от начала операции до cleanup, сопоставимые условия, число операций, разброс и влияние измерительной обвязки. Компиляция, startup, прогрев и независимая работа тестового хоста исключены. Порога ускорения или экономии нет. Отчёт фиксирует, что эти измерения говорят об осуществимости и оставшейся compiler/runtime-работе, не обобщая за пределы стенда.

DO выбирает средства учёта, CHECK — доказательство. Рецепт сохраняет фактические команды, версии, target и exit codes. Этот шаг не засчитывает сочетание forced GC с конкурентным teardown, безопасность переиспользования token или смешанный синхронный прототип. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=37 → N=38` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 38 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 38 candidate freeze, READY final recheck receipt (final corrective freeze pair attested by primary; dispatch final recheck CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3d3f70aeffffb5a791ba7bd175c7a718d532781f.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 38): .pdca/issue-104-105/rv1/step38/.
- Counters (from status): N=38, r=1, n=3/3 (current corrective round 2; n=1/3 first attempt and n=2/3 corrective attempt preserved historically); contract rv1. Step 37 closed N=37/r=1/n=1/3 @3d3f70aeffffb5a791ba7bd175c7a718d532781f preserved (accepted only overlapping deliveries of two independent Tasks in two observed runs; neither proves general thread-safety, ABA safety or forced-GC overlap behavior; 105-MULTI-COMPLETE-1..3 met, #105 whole NOT accepted, campaign not done); outgoing Step 37 writer ses_d46b0cd5cffePXPyCwh60lsI1q idle/manual, no live handles. Step 38 opened by fresh sole writer ses_d46a1dfe8ffeYyEiumVDQtxLoW against primary-attested boundary pair sha256 9357d9bf8342c5eadb7825c6e031dc2fd020c0d0c1f0193549f2deec7707a326 (cmp exit 0, 1718967/1718967; superseding 8c204f59 pair). Defect history for Step 38: key step38-e3-feasibility-and-remaining-work — first occurrence at N=38/r=1/n=1 in CHECK ses_d4699acb6ffeKV3uBieiqQOv9K (check-report-step38-r1.md pinned verbatim): 105-AWAIT-COST-1..3 met, mandatory 105-E3 feasibility/remaining-work conclusion unmet, no prior fixes; corrective DO at n=2 (report-only fix 1) added observation §9 and the do-report corrective section, preserving CHECK limits (+248 B is a process-median difference not an isolated continuation/resume-callback measurement; completed median 0 does not prove individual callbacks allocate zero), with frozen candidate inputs/source/IR/raw measurements unchanged and no reruns (n=1 report snapshots preserved as observation-step38-n1.md/do-report-step38-n1.md). Recheck CHECK at n=2 (check-report-step38-r2.md pinned verbatim) closed that key (105-E3 met) and confirmed a NEW key step38-await-cost-2/pending-callback-zero-attribution (first occurrence at n=2, not a recurrence): §3 of the n=2 snapshot attributed zero allocations to pending resume callbacks from the completed series, although pending is_completed runs before yield and the post-resume group is is_canceled/is_faulted/result/release, which the process-wide counter does not isolate. Corrective round 2 at n=3 (report-only fix 1 for the new key, this packet) corrects ONLY that §3 attribution in observation + do-report (withdrawn wording recorded, unobserved contribution not zero), preserving §9, all raw measurements/logs, source/IR and candidate behavior, with no reruns (n=2 snapshots preserved as observation-step38-n2.md/do-report-step38-n2.md). Preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed* (first in-process loop construction failed on the accepted bridge single-token-cycle-per-process envelope — 500/1000 completed token releases per batch via g_released_token address reuse, pending OWNERSHIP_RESUME_UNKNOWN after the 128-record registry cap — snapshots in logs/first-failed-loop/; measurement construction changed to one measured operation per fresh process with token-free warmup, candidate path unchanged; verifier first pass 66/71 and second 66/70 failed only verifier/report anchors — cmpxchg counted in comments, short token_create disassembly window, continuationEnterDelta looked up in BATCH instead of SERIES, unicode minus in a reported number, idle delta wrongly assumed zero everywhere — snapshots in logs/first-failed/, verifier/report anchors fixed, candidate unchanged; corrective verifier first pass 77/78 failed only a line-wrapped phrase lookup in the verifier, snapshot verify-step38-corrective-firstpass.log, verifier anchor fixed, candidate unchanged); campaign history preserved (accepted Steps 1-37 artifacts unchanged).
- Form/scope: pdca-incremental campaign, Step 38 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One comparative cost report on identical generated computation/result from the already accepted successful completed and pending paths (not step37 numeric outcomes as baseline): repeated post-warmup series with confirmed-operation denominators, observed allocations/op split managed/native where observable, added await/interop contribution against a comparable obtain-only baseline without subtracting incomparable totals, rooted handles created/op and observed peak live handles, ABI entry crossings/op by direction native->managed and managed->CLR-continuation->native (unit = entry into a cross-language call, ordinary return not another call), opaque tokens distinguished from rooted handles, operation boundary through cleanup, threads/coverage and instrumentation overhead, variance and unobserved contributions explicit (not zero). No speedup threshold; no ABA/GC-overlap/migration/mixed claim. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-AWAIT-COST-1 from 105-E3/105-P2/105-D1; 105-AWAIT-COST-2 from 105-E3; 105-AWAIT-COST-3 from 105-E3/105-P3..4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Same generated path both series: compiler `compiler/kolt_cost_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 byte-identical to accepted Step 37; pre-IR sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b byte-identical to Step 37; library `build/libcostawait.so` sha256 6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32 identical to the accepted Step 37 library hash; canonical traces on the same library: fastcompleted (already-completed Task, no suspension/registration, result 42, claim=0) and after (genuine suspension after confirmed yield+ack, gate completion, direct CLR continuation -> native trampoline resume exactly once, result 42, claim=1) in logs/run-fastcompleted-001.log and logs/run-after-seed7.log. (2) Measurement construction: quiet host `costhost/Program.cs` (no Console in callbacks/ops, verifier-checked) measuring GC.GetTotalAllocatedBytes(true) process-wide precise deltas around exactly one measured operation per fresh process after token-free warmup (30 obtains + direct callback calls + dummy ContinueWith + null-token trampoline probe); operation boundary through cleanup (destroy x2, token_release 1, table empty); denominator = confirmed operations only. (3) Managed allocations/op (200 processes/mode): await-completed median 120 mean 120.000 (120x200); obtain-completed median 120 mean 123.480; await-pending median 392 mean 392.920 (392x194, 368x4, 456, 608); obtain-pending median 144 mean 146.080. Added await contribution vs comparable obtain-only on the same fixture: completed median 0 (mean -3.480, obtain outliers), pending median 248 (mean 246.840); incomparable totals are not subtracted. Sub-split of the pending 248 inside registration/resume segments is explicitly unobserved, not zero. (4) Native requested bytes/op: await modes token calloc 88 + child frame malloc 40 + parent frame malloc 32 = 160, freed in cleanup; obtain 0; allocator rounding, runtime native allocations and stdio buffer explicitly unobserved (not zero); bridge registries are static 128-record arrays. (5) Handles/tokens: rooted handles created 1/op and releaseCount 1/op in all four series, observed peak live 1, end empty; opaque token_create 1/op in await modes, 0 in obtain, counted separately from rooted handles. (6) ABI crossings/op (entry unit, returns not counted): native->managed completed 4, pending 7, obtain 1; managed->native generated path completed 1, pending 2 (host->caller + continuation->trampoline), obtain 1; host-protocol managed->native completed 7, pending 9, obtain 0 — all verified per-process from bridge/host counter deltas in logs/cost-runs/. (7) Threads/coverage: completed all callbacks on the loop thread (pool delta 0, 200/200); pending read/is_completed/register on dedicated loop-owner A (3) and resume callbacks is_canceled/is_faulted/result/release on a CLR pool thread (4, 200/200), canonical same-library trace shows afterTid != aTid; quiet host does not print the continuation TID (stated limit). (8) Variance/instrumentation: idle snapshot delta 0 in 778/800 processes, 80..4200 in 22 (runtime background); bridge printf/fflush is native instrumentation whose time cost is not measured and which allocates no managed memory; canonical printing-host string allocations are explicitly outside this quiet measurement (not zero). (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, target x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as in accepted steps; Context7 /dotnet/runtime consulted before the allocation APIs; codegraph first for production C# (production untouched, .pdca prototype not in index). Steps 24-37 artifacts hash-checked unchanged (runner pins + verifier). (10) Preserved DO dev failures: first in-process loop (logs/first-failed-loop/, diagnosis in observation §2), verifier passes 66/71 and 66/70 (logs/first-failed/); final runner exit 0 failures=[], final verify for the CURRENT attempt (n=3) 83/83 PASS (logs/verify-step38.log sha256 e014785cea4eacb1a36bebd2d30f03b0f028eccf29f60870d362a640a153923c); historical results labelled separately — n=1: 71/71 (sha256 cadc9527d37307441998207207ad80db94d97dc4aee5abae7c3015dd3daf7194, preserved in logs/first-failed/verify-step38-n1.log), n=2: 78/78 (preserved in logs/first-failed/verify-step38-n2.log), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46a1dfe8ffeYyEiumVDQtxLoW. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step38.md sha256=bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18
  - do-report-step38.md sha256=8241b30abaed6ea58586e2fc15e6ef9dd98da70c2b773ff85962d822c7a8138e
  - observation-step38-n1.md sha256=3348b17da85a731d94c47af4825eb8177958ecb0e7dc12d594a57af72f0bf3ab
  - do-report-step38-n1.md sha256=e4e84e938f8b377d5eb708264f0a05dd633ad98c4a44ec8f3f5944ff898295cf
  - observation-step38-n2.md sha256=d22f57e16553c13a688894ea9fb8b309be177211a7d1bd4ac29b967456b7ab7d
  - do-report-step38-n2.md sha256=60050d9a8e6cdd592b1f455869768fc0c8fd574b2a5c26104272fb87b3b31dfb
  - check-report-step38-r1.md sha256=304f3555960d20aeae603e67d6bbbc0b208574e31d1c7995a51ceed2c27a0427
  - check-report-step38-r2.md sha256=1a5702b58c4aa9322e3227c6e296c5c0eb909f7c9f5a5eb71007c7dc79edfc6e
  - check-packet-step38-pending-attestation-n1.md sha256=3ad0ee8aaee05b13ca6450069e1afcad22e2704b9af99ffc0b1caa153ed5fbb1
  - check-packet-step38-pending-attestation-n2.md sha256=302abcce70070747c9596fa96b8186e5fd167b2eb128959856ac11684bec55b4
  - check-receipt-step38-ready-n1.md sha256=932620bf115ef6781752adc216d42f243a6cc730f2e7501090ac5bdd4c3c6b27
  - check-receipt-step38-recheck-ready-n2.md sha256=aab0cc25e6e24e71538da97a1bef3e7a20828c81dc019fdf8ec4e95369f0426d
  - status-n1-frozen.md sha256=5a6bb238261c9f7fd3ca83d3c34c82ccb2395674db72de4489f2f71e15838c4b
  - status-n2-frozen.md sha256=cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8
  - check-blocker-recheck38-transport.md sha256=3000061c229109ed03e9129160f3df9b04bf4b1ac7a1df18f8144c7a3e5fc5d3
  - run_step38.py sha256=c5a864eed92931dec3189cc6ff32d972155557adb34d8f5a255cdcda8419fa2e
  - verify_step38.py sha256=530d8a8c38462628c0dad4b92f19e90bde13b4321f5eaed91b117a0c8e0d2192
  - collect_compat38.py sha256=86f8f743642c7ff922dcc0363bb6ad1920514a434951b87e8deb32b75e8078f9
  - scaffold38.py sha256=b230807cecfcebbc403d83dd3108a73ef3de7607c1e49ecfe3b91f14e0f9433e
  - open_status38.py sha256=370c6afbecd33b2cd166e3be9d9f060778c965c7a1c9c7d603aa11a464086d06
  - corrective_open38.py sha256=1f05e552710faafed2b9f2b96eda817a7dcae6df1c1d4d653187bf4d40470566
  - corrective_open3_38.py sha256=d3f03c2ea0f1da5a5e58e984032640b8cdd50315637f1a93d8943535f83aa5b0
  - freeze_status38.py sha256=a0dda51f013a5764fd7d428a645e985f2937941f05357ab544a28776e2717013
  - freeze_round2_38.py sha256=7d5727b1fd22ebf90968c31483df15e7c5c9aa7a33fee79a0a97be6547354c54
  - freeze_round3_38.py sha256=74299d67289e81f1285a289d2ae33f5ae8c07bdce6fe9632abb061efa7b2a5db
  - copy_checkpoint_freeze38.py sha256=d1500d277cd9cc00f685e29809db744db7109a0e1a965a74f07f0db2f6320fc7
  - make_ready38.py sha256=0c90cb82f308bcb37b1b54d5d2881abebbbef7e8c4d8acdad6faf97e176c6536
  - make_ready_recheck38.py sha256=9ac23fe1c2dc74d36ca512ac596264ab18d8bb01f89ae97f4b00cb49456d22d2
  - patch_ready_recheck38.py sha256=c3051b9773e149d5ab0b948ed919f8795ce0a5ab67223f0ab93e8a3dde1da378
  - patch_freeze38_round3.py sha256=0ae03abbe8078d138e54160b898c27700c486aae66b1ec815b525bde3ba39b82
  - patch_costhost38.py sha256=3617dafef17d218d44d27b911cb469ebc9cd62dcb1dd7a736dff5532dbbcd9d7
  - patch_runner38.py sha256=d0761ce07611e018e878eaaeef78bd76e9acae8bcba48a8f0da24f0f7a6a9588
  - debug_fields38.py sha256=657413c640498246ba2d13a4e2cdabf4b1f71aae35999ddde3dd283e39d57aca
  - compiler/kolt_cost_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - bridge/bridge.c sha256=b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  - host/Program.cs sha256=00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - costhost/Program.cs sha256=5889fd4a49f8e722c22de65e47de177e21c0131e0a41e6bbcc98dff302998fb9
  - host-cost-completed/CostCompletedHost.csproj sha256=197d973aea0fb8d8c7a273639f3bb8e2bf09ab630629db037431c1315842379b
  - host-cost-pending/CostPendingHost.csproj sha256=8ddd54eb841bc9b18eafc276c2e851b5d7dc2eef09597937944590e9ed22fb76
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step38Inspector.csproj sha256=cf5870ee47bcb5db17fb92d29e6674f0727e21bbc9c80f00af82d7c5c6cd4c41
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
  - build/costawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/libcostawait.so sha256=6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=89a9f1352384f5f9e4544358fefb7a377851ef2c87f8cc3f6f1b008209d761d9
  - build/migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - build/migrationawait.o sha256=a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9
  - logs/artifact-manifest.log sha256=8c64417e751a1f51f3613f32a6a4e837c869b9529809ba46c4174b8f6ee42045
  - logs/build-fixture-cancel.log sha256=f24b8aa326059e300d82b5f6493547c5658895d7c697447c742244e927d252ed
  - logs/build-fixture-completed.log sha256=10d8edc9e8068b4262f897d2ca6165dac7a8bef69e92b5bb1319eccdc4c460d3
  - logs/build-fixture-pending.log sha256=78797bfedb0338c1e9c49f6b32e325654c1978dbf17cb9ecca71ea18f585e399
  - logs/build-host-cancel.log sha256=230473db9c2ca0b2ffa2e2df4edcf6c94486c325867953b29e035ae6b6c68d45
  - logs/build-host-completed.log sha256=5d7944998b7b3cc108cb9f920977782586d27bdfdeeea9da8b57859c6193371c
  - logs/build-host-cost-completed.log sha256=e776581cf0a51605e3504d5ddda0a6ea068f70c0c771925bdc6a436ada066fb9
  - logs/build-host-cost-pending.log sha256=1c53f011ac127af9e50826ffbde5ef3af032844968a8f7c8ef6152f0d9afa472
  - logs/build-inspector.log sha256=133cd682288c423d8bb88ec0b03a69b0d312db11a7eac622c896109ce15d4146
  - logs/compat-step38.log sha256=054d7f22d9c2963718f78bd4f5241453dd9263dff87bd5746ad88886146b1db8
  - logs/compile-migrationawait.log sha256=51a1b18be0e4342b36987a733a2793d8e4fa02f1bc6c8d565fcd9c77c045926b
  - logs/compile-no-metadata.log sha256=9340822cff28fe86f5c78009574295167141b42d66db3c610c8a85fae2ec900a
  - logs/compile-tampered-metadata.log sha256=6091b1a8b99664d110a88fb6a6fa699174d89f1a7a41052f721813a70550f6de
  - logs/cost-await-completed.log sha256=3baf9f1cf0ae3fde9933e90334013e3d186b1c50e7cc8ff48ee5c169160cd439
  - logs/cost-await-pending.log sha256=5b27ae41016e013623c7e23f8912a44ad1fce3e40cce4820f9776bc473ba35e3
  - logs/cost-obtain-completed.log sha256=d81a2da5a646e0570b69a0a0b2f2b01b065e86fc9cd0d6e44772d7a65b3ba168
  - logs/cost-obtain-pending.log sha256=5f214f85aaba10bfa65b1f64692fbad44e3ddf070524635ac875ca1f09c6d539
  - logs/cost-summary.log sha256=933a51a24e4a2ca329356cb2b313fec304bbb2287b799140e4155846bdcc6c00
  - logs/env-dotnet-version.log sha256=22d2a0650dc2b3189656ddfc4dc281b8caa42ac4e86f78915f86920eeb4ef46a
  - logs/env-gcc-version.log sha256=83daf3d4bcf27b1c53893ea56246866dde81cf8ffe31b29fae6517c106f6bf8e
  - logs/env-git-branch.log sha256=ccf5317dfb0f233ab9f14ebe181a042d495d2e2985c3c27a2ef74d98b48a29a9
  - logs/env-git-head.log sha256=5e9af8a1257237be993d0a87f1418900ff637aed39c75d932d4ecee8d752a29a
  - logs/env-git-status.log sha256=e8bc702fb2461c44161008942362e20dccde23130d566a561cd072ed01e9723f
  - logs/env-git-toplevel.log sha256=dcaed4bb0cc604349202061df8a4900af9d7420ec09a91b45761fff7b12e8e36
  - logs/env-llc-version.log sha256=b62834aceedf19da4e678d93e2ece9698edf79b6a9c3e94ac976ef38f554d015
  - logs/env-llvm-config-version.log sha256=c3624923cb7f57da1a9bfd82440a5d55165ed2cb77b431a8b8aa943e518d0942
  - logs/env-opt-version.log sha256=b5db0295ba4da20c2eabab9387de348c2385eb0348b76d3c29e8199b8ab28c79
  - logs/env-python-version.log sha256=1762de51d633c6adae534de97734d7850b38111f9de39afda81702a071969c29
  - logs/env-tool-identity.log sha256=01206eb17d7109f29f8298a6ff9ea9f89100bb867cf059826157af14d257fc0a
  - logs/external-checkpoint-copy-freeze-step38.log sha256=f16a65dfd2c35d98156601fa0fe5e9a8be9f2d6ce88bc9497e1395e14ebb9fa3
  - logs/link-migrationawait.log sha256=af2a1357832a71469e9391cbd82917b47aeee2eacf024826bb819a0972e87754
  - logs/llc-migrationawait.log sha256=3904caea47ecc0006ec688db7b97f5aa97d5177c4c1f03123f84563971e02b0f
  - logs/metadata-blob-compare.log sha256=d67d533062ce35d435395fdf1b2edf2d7d06f36f6b724d157c0f6760527de96b
  - logs/metadata-inspector-cancel.log sha256=0062ea55c5232890e728041fc944401bf0ee442b31037fcdb0180ab23d4f215d
  - logs/metadata-inspector-completed.log sha256=a96e644206c7f21f140cac4e6fce7341df5b5451340dfb255d0c51941078d9e7
  - logs/metadata-inspector-pending.log sha256=dd69c49c98cac2720359a0176ab0d86ea42ae6cd63e15179c2f274853d760a82
  - logs/metadata-inspector-step24.log sha256=a13772ed4117575856a0fe5b12022f25fb557155c45e9ef3bd91842adea882d8
  - logs/nm-lib-migrationawait.log sha256=cbb1b4fdcd02fda93b9d4394e7df23cee1f45ce4c6fc55ead8683645c819944e
  - logs/nm-migrationawait.log sha256=65e3257db4ef464a9600eae85a86d7c462cf6d0f731888b67c8ffe1e47cc9f45
  - logs/objdump-lib-migrationawait.log sha256=cf9a5b2306df6dc3a8ca4cd8bf4c9cf6504640ee5615d53eac4e78136fc77b64
  - logs/objdump-migrationawait.log sha256=200c99a34f5c835da338cea81b985fc7c3a5060e444db392ed926afd72a0e3d8
  - logs/opt-lower-migrationawait.log sha256=d22ee66ba0e51dfe36713ec94d82feca3550576f774781324646645d9e0682eb
  - logs/opt-verify-migrationawait-lowered.log sha256=a91120160aca64d439dce7e08577bf82dadef500fce50013b82875a6d610b816
  - logs/opt-verify-migrationawait-pre.log sha256=b1810141f846ba47976fff4526ec123126e9acdec495f59323a0672b7563a1c1
  - logs/run-after-seed7.log sha256=c32f960b3139f23c95fcee962e871f9df76ce5464c076ff454ddfd4ba90edab2
  - logs/run-fastcompleted-001.log sha256=1a6469fabdbd67949d3d9c6843a4694bdca364c3a6f1dd8233aee141d55c73c6
  - logs/run-obtain-001.log sha256=71e9635652e47f2c925c167661e98206182c9bea39cbffb211b6eea707bf0ee8
  - logs/step37-pins.log sha256=e31a0d5c5c2537f2b6761744016d9e6eab2026b0e5e23e2bd8d49e7c7dbaba34
  - logs/task-start-compat-step38.log sha256=ef1b4807466380fe8aa57fee990fe5fdeffe069769d071f572d986b9b3280779
  - logs/unsupported-summary.log sha256=049f8ed17e8bc573edb564b732db60eec6e25ca30f5c645f458c489416b65e12
  - logs/verify-step38-stdout.log sha256=6d9c23feeb54eb162ef425c9e6e669157cdfc2c2d4aa5f054b2ccd61fb07fca1
  - logs/verify-step38.log sha256=e014785cea4eacb1a36bebd2d30f03b0f028eccf29f60870d362a640a153923c
  - logs/first-failed/external-checkpoint-copy-freeze-step38-n1.log sha256=1b1643dfc25dde5c29471c11f10cb1354e3534dc7f8d6c57dc5ee8c4f018f53c
  - logs/first-failed/external-checkpoint-copy-freeze-step38-n2.log sha256=f16a65dfd2c35d98156601fa0fe5e9a8be9f2d6ce88bc9497e1395e14ebb9fa3
  - logs/first-failed/verify-step38-corrective-firstpass-summary.log sha256=1b51f2e3987d9b116c8bfea5b9cb442c269884e95f36a00ca9034bd591cda4b5
  - logs/first-failed/verify-step38-corrective-firstpass.log sha256=9de2bd9cf4696b6fcc6dcba3f5f395bc1d850d2ea065f74d3b4b8e3235081486
  - logs/first-failed/verify-step38-corrective2-firstpass-summary.log sha256=7f7d37aa117a491934061b194a97a166e8047c796e77a41e264a4155dabda70a
  - logs/first-failed/verify-step38-corrective2-firstpass.log sha256=78ca5e056e9b329577b5281b26705d34f52177e3115882ca038d16418169a234
  - logs/first-failed/verify-step38-firstpass.log sha256=54a9a526f51c2400ff4826cf6ad861e6f78299d42cc3edd9cd58a1bdd90410e1
  - logs/first-failed/verify-step38-n1.log sha256=cadc9527d37307441998207207ad80db94d97dc4aee5abae7c3015dd3daf7194
  - logs/first-failed/verify-step38-n2.log sha256=5579c926fdbe3c8924f67705b1e67506dcb5a68178bf249dd0019c284eedb5cf
  - logs/first-failed/verify-step38-secondpass.log sha256=2fa53b83a9eb37e7bfade0c18cd2105a1cc8b0b0a57e60cf8ae25f5c2421500c
  - logs/first-failed-loop/cost-await-completed.log sha256=3baf9f1cf0ae3fde9933e90334013e3d186b1c50e7cc8ff48ee5c169160cd439
  - logs/first-failed-loop/cost-await-pending.log sha256=5b27ae41016e013623c7e23f8912a44ad1fce3e40cce4820f9776bc473ba35e3
  - logs/cost-runs/cost-await-completed-000.log sha256=f29834a13b0e760c0c6e467bad00ee74ad70ec1e91106d9d134487e73bd78503
  - logs/cost-runs/cost-await-completed-001.log sha256=b8c04f2c06a063cecabd8571dfe1615510a6fa9fdc8b87781c9bcfcf2ef0d990
  - logs/cost-runs/cost-await-completed-002.log sha256=105f632ea08bcaec580e7774bae4f1f392b2a2959eaa0bc5823c6db0af60d65a
  - logs/cost-runs/cost-await-completed-003.log sha256=d73f543c46cb533048b845ff1e0a4876ddff5c87594b59dd320dca6d0c0bd4dd
  - logs/cost-runs/cost-await-completed-004.log sha256=1fd10fd1304d286f988f09c15f501b86c2b82ea9a4cf8101098b811272aa2bdf
  - logs/cost-runs/cost-await-completed-005.log sha256=2b529222dd8780f8786fa2a9d1020251ad6e38faac0b97a595bbfec9ffdc07ef
  - logs/cost-runs/cost-await-completed-006.log sha256=5dbbeaff05f0b9cacbcfbf5b221820e1036fc7791cf6cfdb6095f0f78c23a3ef
  - logs/cost-runs/cost-await-completed-007.log sha256=d6a337baa9bfc0320e9811a9f24976a37c72a1953b5ad94b4cd672a5e63e43a3
  - logs/cost-runs/cost-await-completed-008.log sha256=68a66c1feb8c37117bdb506ca183f05622ae73be9a4525ed10fc8f742da6a987
  - logs/cost-runs/cost-await-completed-009.log sha256=c267f312f035d18ca715425dbdaed47b4d5c450651a09b71420d539651df4295
  - logs/cost-runs/cost-await-completed-010.log sha256=dd0ca914e3d702e8b013686c57c5a34ddbfe4c18c5727af1e18cd09eb3176963
  - logs/cost-runs/cost-await-completed-011.log sha256=ac8834cf9e35f5d1ccfa0811423def93e050227c222ae6047c6aac347fa18e9d
  - logs/cost-runs/cost-await-completed-012.log sha256=37b08fdba6da678c105bb291f1ea77e2c54364ff2a3b7c6ab6f611456a6d81b9
  - logs/cost-runs/cost-await-completed-013.log sha256=eb2baafcdf4b95b1bfa4c0f6eceb7287b49753b6e201b8c1d30e509ff35a6468
  - logs/cost-runs/cost-await-completed-014.log sha256=44002caded1bbc676d94581a4497cae40426ee2c51a9bd116f348e90fe5d2dfa
  - logs/cost-runs/cost-await-completed-015.log sha256=8e47789993aa9710a4f298ce3f7848cb3f00f5453ce1c600ea3585d340130a0a
  - logs/cost-runs/cost-await-completed-016.log sha256=78c4e0ef575e355be360abc1626f41b231516c94af25321db877216301eca231
  - logs/cost-runs/cost-await-completed-017.log sha256=51769cab03dca259cdde7c0c10f272ea8d00d540df7719967f76963515e13c89
  - logs/cost-runs/cost-await-completed-018.log sha256=c2da4e837b53e3e13be8ed7e548b75915b537ef335129e325e967170182f84ff
  - logs/cost-runs/cost-await-completed-019.log sha256=c2a5daefe2292682cd6816c52dbd0ecacbfb906c682e8e28e7ba5830e2a4a798
  - logs/cost-runs/cost-await-completed-020.log sha256=f93d8bd5aa502379b99e39e1f94cc545925e3cd1e79f17d49aeeb1ba4f036ec7
  - logs/cost-runs/cost-await-completed-021.log sha256=1fcdc5b622d8d6a249153e9a71db2ddb978bed25ada245345150b57464d31da7
  - logs/cost-runs/cost-await-completed-022.log sha256=6a1c5a1fcf098d7fc35ea67abc9de77480c33d5d94dce6029371ce8711bbc256
  - logs/cost-runs/cost-await-completed-023.log sha256=8c071f10082aa614714de7f70065eca30a8d0c7bdd313fbfcb2ac95330310138
  - logs/cost-runs/cost-await-completed-024.log sha256=6f142852f591771c9693583b094ba5a5026250c8e6ac3c914fae111bbdaa9973
  - logs/cost-runs/cost-await-completed-025.log sha256=2c3d6655292f746feaa3dc1d11216d042163574b3eecf9757c32e4756437d312
  - logs/cost-runs/cost-await-completed-026.log sha256=ed763d110820c68a11cc2e6c26e517765011acafd98a0f39bf4fef52c9832d21
  - logs/cost-runs/cost-await-completed-027.log sha256=94acafb901a8a8037187d35b03a78738ea9b9330bd5c97db70855eee28eb343c
  - logs/cost-runs/cost-await-completed-028.log sha256=c6e678c186d8a67c5c303c28a6d9b87cff8126b851d08e848741e9ff42ceb586
  - logs/cost-runs/cost-await-completed-029.log sha256=b9a99bfed7873420decfc20a80db7dd9c11a176608e0b81f56572f25416c187a
  - logs/cost-runs/cost-await-completed-030.log sha256=b4fedb4af5538a3a0c6cb028a7e02803fd3c9d21b16b863ecf558ab0c4931705
  - logs/cost-runs/cost-await-completed-031.log sha256=c4cefb35af519ee0278c58bc6799f496042f342efa0e67977d0509403d1fa6a7
  - logs/cost-runs/cost-await-completed-032.log sha256=eddca65af9b9967aba41065dc83159f9fd379bc4eaf6aaa64a788a8570afe68c
  - logs/cost-runs/cost-await-completed-033.log sha256=6bd675637d56ef9e70db46de0d2ea12569668109238ff49abad9c0078fa6b538
  - logs/cost-runs/cost-await-completed-034.log sha256=caa8333e4e89883ccbd5246f7f3158dd930e6b00ac2ceee483e4ffde9d26d666
  - logs/cost-runs/cost-await-completed-035.log sha256=9d79a1b414be8d6d7db05e7dee132967107f38526461a71c4ca0d715e6f6da6f
  - logs/cost-runs/cost-await-completed-036.log sha256=db193beab98924cfc912f8e21fb75f90f28fb2dabef31c81f27947ce0d13e75f
  - logs/cost-runs/cost-await-completed-037.log sha256=227e4551eb0d6f9296c43f384c7e3827a90c39adf64d01f7b775c27b822e9a45
  - logs/cost-runs/cost-await-completed-038.log sha256=dab2107f0938ea5b8cf72889413e0b2149df1dae63503f54a5e47abc7f39f6fd
  - logs/cost-runs/cost-await-completed-039.log sha256=70d30a572bad5d10166be7915490704bfdd785332fae421fb90bd8a08cec9bf1
  - logs/cost-runs/cost-await-completed-040.log sha256=aef91447251d4eac62e39ecb82d7f8a2d803c38d686945384aa494ac89b6b172
  - logs/cost-runs/cost-await-completed-041.log sha256=0e4f83c0bd9e8493c9bbbab7807a7f69d7956d838f1f179dd38a272c75fbdd38
  - logs/cost-runs/cost-await-completed-042.log sha256=0b4926bc92dbb4ef20bb9c8b9207d88430ea4387b7fac56d4c0016ccef9dea7d
  - logs/cost-runs/cost-await-completed-043.log sha256=eba1d1eaf623cf54f1f75a53d8a30c5637a93f2d1e0ddc6d46882962b355a055
  - logs/cost-runs/cost-await-completed-044.log sha256=55f55ad6ec1f3ddec256e5f078d9060183de0cdedddebe8663da528897659f64
  - logs/cost-runs/cost-await-completed-045.log sha256=cc0bf17367575eaeedae8836a637ffb8955f706e18fa08068ccaeb33c5f936ab
  - logs/cost-runs/cost-await-completed-046.log sha256=b3ea6a55445ef65b0b5731d36605dd65f0f94935c0ded332164f7251d3dc390d
  - logs/cost-runs/cost-await-completed-047.log sha256=8d01fc5a121bd5487b1fc00e405eef56fcb703d53940f9213b089f5276853e32
  - logs/cost-runs/cost-await-completed-048.log sha256=c3d819e4e31cd19e82fc1e82a2aaf2ab4239167659f5d6d90378e2a1aa4d96cd
  - logs/cost-runs/cost-await-completed-049.log sha256=76cc23d9c552cccb06864178c7e48edb0ba01035aa8be34656d95b3d8cd1c74d
  - logs/cost-runs/cost-await-completed-050.log sha256=59a8a7a841ec77157cb97d28e6b9b34005efc49f797a8ebeb49ff5f17a0b8bdc
  - logs/cost-runs/cost-await-completed-051.log sha256=a516963f8a0b3e2c6f238b57462a38b56784eaef8103adec2e6cb6b9ff57d1d8
  - logs/cost-runs/cost-await-completed-052.log sha256=622ff5c7014918192bcfc0b18b3b2e7c9ba1203d0682ac13a755afc13ebadcb0
  - logs/cost-runs/cost-await-completed-053.log sha256=633586603804df57b4c6d0d032de00376694b9e47ee849273347f5ec2e0d68b1
  - logs/cost-runs/cost-await-completed-054.log sha256=630b4bf8918274c7fe3bfba1da8851a8981d622498bd7462c65e24ad72a80ff2
  - logs/cost-runs/cost-await-completed-055.log sha256=d7bcc93af45ee6c63e14a593dc5c4de77fb3a4c3d58c80764d8ec3753ec70cb1
  - logs/cost-runs/cost-await-completed-056.log sha256=93dd3c451cfad1f1d5fb0e5ca3b955d7a121aeecd52f9fdeab0e0ec2f4e5e2ff
  - logs/cost-runs/cost-await-completed-057.log sha256=52581ced4585ed477ef9ec5b198c7ac22453da609c9a0fdff25b52e01b97ef46
  - logs/cost-runs/cost-await-completed-058.log sha256=779b9078d55a376b1c2755bee3a2796f618a40887b076f91e9415f213827928f
  - logs/cost-runs/cost-await-completed-059.log sha256=d7e3be57dc05dc456d66c945ae65309d4b2106f9b7f9a23bbdc35341af9e19d9
  - logs/cost-runs/cost-await-completed-060.log sha256=6d6374a56e632d7b113ebb5f42c588aed82316ee16a0ed0d8fe727e3f13bacd6
  - logs/cost-runs/cost-await-completed-061.log sha256=0f3966354bf662df5cd84415fa0f241156a1de8187dbe175b52a0102690a1e95
  - logs/cost-runs/cost-await-completed-062.log sha256=c9d09070ef195f7fee27cd2df8886caa32dfb1ccfce095914431305cf8bd0c84
  - logs/cost-runs/cost-await-completed-063.log sha256=42ea19e2e8e78fd01a03c92f05bb5905bed8a8df984a3a1806321a85c4a06752
  - logs/cost-runs/cost-await-completed-064.log sha256=483fcfd5a8d129de91bab5fdb40350ee2edfd27099d03db016ea3e812d3d8132
  - logs/cost-runs/cost-await-completed-065.log sha256=e2456b8ef8c8cedcc3040e318c30adad1b7db3500b5fff1698051828f072616f
  - logs/cost-runs/cost-await-completed-066.log sha256=1f9708c331173d327691613bcc4ccbba88c3acfbb3d69c0fcd4a42fb5d072bd3
  - logs/cost-runs/cost-await-completed-067.log sha256=4bd0ccec5c1873d8de87de33690dae5d11b5d51e20a136b43d71c850bc4cd4b9
  - logs/cost-runs/cost-await-completed-068.log sha256=fe647b2fca85334d39bff32c82e733f2bc7bd8ec8092166cdde8d9a4165dba6b
  - logs/cost-runs/cost-await-completed-069.log sha256=008ff5a53be5a2eb376612a828a276e0b67748b0cda120b6493539d382e57318
  - logs/cost-runs/cost-await-completed-070.log sha256=b1dd85273192e28197c230a774ea3c86f4b49482218a7e76ab59dc15e041c83b
  - logs/cost-runs/cost-await-completed-071.log sha256=ad2338bfa06ce90173e02805d0b53e36ba2ac1d5a6350d064edab0eca95f2619
  - logs/cost-runs/cost-await-completed-072.log sha256=b8308e9732571f161c077b7c8cf889c4325049d6cacc3886c08639aec59d09f5
  - logs/cost-runs/cost-await-completed-073.log sha256=ec70048823f60a2f751d039b2fea4cea3f63e52aa6fdc1188dd20cc847a6f9b0
  - logs/cost-runs/cost-await-completed-074.log sha256=e7e712dfdc8e0fcd7dbae3680b3eb143ed1df3a1421658618fc8f49c7686f45e
  - logs/cost-runs/cost-await-completed-075.log sha256=8ad1a883a5e4a6b53daab8b559c29c6117ee3046247d1da4546734a8465441ce
  - logs/cost-runs/cost-await-completed-076.log sha256=6d7afc3614f992baadad2b9d077a80f7a50645c16dc73735237154e777c6ab21
  - logs/cost-runs/cost-await-completed-077.log sha256=38191f3666fc8ed6fd6020ad8df74d5e0bf8b023506bd1265297e34184073c32
  - logs/cost-runs/cost-await-completed-078.log sha256=999eb73d973d2fa0ef0e2f1dc94493b4bdef123dc450657b6f4f92a1a9516d8a
  - logs/cost-runs/cost-await-completed-079.log sha256=58fb79f4d59f3e848ae8da064634f4cef9a9e3b69a38d08839f1cc836ebbaeb2
  - logs/cost-runs/cost-await-completed-080.log sha256=c8de01a474ae832b5400efd67f00e4596e227dbf46e500fe3d5e89c485eb500f
  - logs/cost-runs/cost-await-completed-081.log sha256=93094bacc2c03f242920ee51dea111e5e6b322dab53cf27a3663eb8bf1c4917b
  - logs/cost-runs/cost-await-completed-082.log sha256=54e055efdcc74abbf5ab73b78824d5780f09441394c5ff37b78219d8ed323da7
  - logs/cost-runs/cost-await-completed-083.log sha256=cab8ee0d6bd5f3d8246141f4a6b080457fd0ca704e273bf578993026597b051a
  - logs/cost-runs/cost-await-completed-084.log sha256=b718e7417207435b65b092d2f11da5702f4df31cbffb11e2a372ba65112e8f8c
  - logs/cost-runs/cost-await-completed-085.log sha256=eb7a6c35807cb9c08073913e981dd63ffdfcc429195d3afb3d131e45d13fbbe6
  - logs/cost-runs/cost-await-completed-086.log sha256=73ff15c727d68aea5d4f6f38e7f15a85ecda74cff7a030c3d03de73e81d32a9f
  - logs/cost-runs/cost-await-completed-087.log sha256=e146858254a7294cf42d5265b64803a45ae41ee7cf34fcedcbe7c5efc88cb1f1
  - logs/cost-runs/cost-await-completed-088.log sha256=596e225c5fab03e9eb7ae0bc0da75780bff12477b3ac9b0eeae46a4c090c963d
  - logs/cost-runs/cost-await-completed-089.log sha256=887bfad392cb09ed963c4098efd85be5a1be36e5ba8c0957759b2a5e8aada91e
  - logs/cost-runs/cost-await-completed-090.log sha256=db8e9f463e4e037c89d00cb00f0e3227d8454a39e6da30abb31739c82143849c
  - logs/cost-runs/cost-await-completed-091.log sha256=878ab23c11da32974ff63f4f37fa29f956aa551682c1da5e2c4854131613ff06
  - logs/cost-runs/cost-await-completed-092.log sha256=69eeb47361c8d9e587ffa4fc877bead3144978caca87702ba028c86809e6c902
  - logs/cost-runs/cost-await-completed-093.log sha256=eb16633f77a44fb9368ac38313c0ea7c3b77e7f5577ac91cc5ff9c6737f2d437
  - logs/cost-runs/cost-await-completed-094.log sha256=f1229f463eabb6cadf7d301960c0ad94ecd564e15b6d03da7471ebc9a019f32f
  - logs/cost-runs/cost-await-completed-095.log sha256=a9272f66118cebf8c305669db15705e1aef7b64a2b2bd66b2e3c9671be5e44b7
  - logs/cost-runs/cost-await-completed-096.log sha256=aacda9ae245ca83bfb04ffb01138a856386f7c77eae88fe462b9330f47a65b34
  - logs/cost-runs/cost-await-completed-097.log sha256=b1c70b0bbea30ca08eb7eecd37f30dfe159af178a0f88c5692e85c818abb884c
  - logs/cost-runs/cost-await-completed-098.log sha256=6714ac23a5490e1f4f046550a337feb7b140f3381e8b2f1682f2b7375d815f05
  - logs/cost-runs/cost-await-completed-099.log sha256=947617d5a782ebcb4a4c95fe838400952d2e39458b7fe54f9335ef82848a1830
  - logs/cost-runs/cost-await-completed-100.log sha256=662e54f8178782de74b8f0aded548721b1d897e8869dabc3584def22c0892fac
  - logs/cost-runs/cost-await-completed-101.log sha256=d47eaecf076bf7d3ae040c359905c57ae7d82ac120d6b31b032fcb984d08c7d2
  - logs/cost-runs/cost-await-completed-102.log sha256=3b2e31e0f2c0bd98281e0e2c9622a5286d544edb2c1a5078a7ecbdbc1d3653fb
  - logs/cost-runs/cost-await-completed-103.log sha256=ed04658d32cd96ac46555f7f8bc266e2a5d49ca21c3331b14b8c4d0080aa5eb0
  - logs/cost-runs/cost-await-completed-104.log sha256=2a5fd401e84a46ddfc8b1864c4c2be9f6725823ebf6d8fbc6a27e9fdf47ec3f5
  - logs/cost-runs/cost-await-completed-105.log sha256=11ac15e3c4d160a855f3a86be733bb81c81d1003698caa0a627717c588f030ed
  - logs/cost-runs/cost-await-completed-106.log sha256=525b6c6251dbf1d030cd1962fca5085d061fcb0e707861305b24fb3ed530ea36
  - logs/cost-runs/cost-await-completed-107.log sha256=b80039e4353a5038137d07ebea497c631080fc3fc3a9680d13ceb797c1195835
  - logs/cost-runs/cost-await-completed-108.log sha256=a728cf13e34107cd045c25f8e18fbe1ccc75d3f08b07c35fac6d233f8a975bf1
  - logs/cost-runs/cost-await-completed-109.log sha256=f353d9b6b3694b645f5984f6fda452c1c2547a078d815138b14e2fdabf33e9e9
  - logs/cost-runs/cost-await-completed-110.log sha256=d0b18e68807f749849c2b439abe9db7a522ffa8492710ce349db761579cbaa8c
  - logs/cost-runs/cost-await-completed-111.log sha256=3743771576e7ea4f1cdddbf48577884109c4fd0d801a0362232758716a6041cd
  - logs/cost-runs/cost-await-completed-112.log sha256=16f18a99876986ef285f5300ad26ec318754c997dc123ec0fbdee5eaedeca3be
  - logs/cost-runs/cost-await-completed-113.log sha256=6cbeed62741c706f64037b34ba40ee4c0a68338a765229c9e83f5a7296e2f62b
  - logs/cost-runs/cost-await-completed-114.log sha256=9d284cd13446d8cfc89ddc25521815472a8c2de975d1e335b21eb8c36440987b
  - logs/cost-runs/cost-await-completed-115.log sha256=c452a29943e186902245a4efc35765363a1000c459fe4dc878adeffca90a0246
  - logs/cost-runs/cost-await-completed-116.log sha256=1e90b912ab46fdb856cff19e2962bcc9c4c8e0533348fed9a029a0a94aac9984
  - logs/cost-runs/cost-await-completed-117.log sha256=e5a51fef73a3ada75546cc384de0223f8a4cbea3e8461a033039f3c4861d5c9e
  - logs/cost-runs/cost-await-completed-118.log sha256=ef21ba172c6436c02a7b7147138551767b7e8887e0c553b19e002bbabe26c3cc
  - logs/cost-runs/cost-await-completed-119.log sha256=93d0cb46e6c5d2e703c7e857fd455ce466e47a59198b8b0fa67ff8b3061c313c
  - logs/cost-runs/cost-await-completed-120.log sha256=809e27dbbeca5bf6e181c6a622aa765bb67b3fb3f2bb57b5928ebbd6983581c6
  - logs/cost-runs/cost-await-completed-121.log sha256=a38801115ae758fbaa36b11ecf77e8fe0755d7401cf71dbbcbb8637c93f26302
  - logs/cost-runs/cost-await-completed-122.log sha256=d182dc4654676effb4732b1a643b05adebdfd04a706c0ca0241749cd8f72d947
  - logs/cost-runs/cost-await-completed-123.log sha256=455ae3ea16cf63ef61615856738779d80cf5579b958b86e05766cc94a3aac778
  - logs/cost-runs/cost-await-completed-124.log sha256=13516d2c62178b375a2592a8c709dc49f8e33029228ed01f71337e371ded2ebc
  - logs/cost-runs/cost-await-completed-125.log sha256=2577ca450cc45317227df84380b35b760f54b6b8bb0cd0126c23f9e854ce7952
  - logs/cost-runs/cost-await-completed-126.log sha256=a3c8a51d6ccb2afd1c996e555cbaa082d62f87d4442ee9bfc31f6c0531c4de87
  - logs/cost-runs/cost-await-completed-127.log sha256=3a3af7011856606592685415f6a7ec2c26ea628b38460d195ae5cddf7a223983
  - logs/cost-runs/cost-await-completed-128.log sha256=93013d50aa4a39131b645bec91606a0e9703436db16d747995075b3ec1342a19
  - logs/cost-runs/cost-await-completed-129.log sha256=0b6df24cf018afd87b2e2a09c05d724bf097aa2f38de020ca2bc148b8e970b71
  - logs/cost-runs/cost-await-completed-130.log sha256=18d5614863e73b2ee2ecdd905533ea4286d135b808e2a1c1332b6cdb62ae6e2f
  - logs/cost-runs/cost-await-completed-131.log sha256=30e4e66a14182f79a973382674fa0a3ca8ca88e3ae5119586811fe4823a7d495
  - logs/cost-runs/cost-await-completed-132.log sha256=d88e3859caf51d99dd21cb1fd2bc1f411fd46b5aed0583b333296b6d1f7983c0
  - logs/cost-runs/cost-await-completed-133.log sha256=7b0e9052706d488c394b20a642edc438eeac68bb734b1e217c3202fe0566312a
  - logs/cost-runs/cost-await-completed-134.log sha256=4885053ce38d5dbc5b1365d0651f4fa77d149cf5ed3643d80f621fa698c29d2c
  - logs/cost-runs/cost-await-completed-135.log sha256=bfa17f28e2a44f620191992fa66060aae4f0704b2e310958d58c65b8bcdaa553
  - logs/cost-runs/cost-await-completed-136.log sha256=30536236e89aba1844e3fe34c8624f8349420e15bacdf9b8648cfabb796f01b0
  - logs/cost-runs/cost-await-completed-137.log sha256=8bf4a20ae71fd771c09ebe62cfc0cc3cc599ca05c13743c202d1fe6badb03c80
  - logs/cost-runs/cost-await-completed-138.log sha256=ca41f1330d006ea7a7d1e3d6219fb895cab578864455a62a4a1037ee370b6a2e
  - logs/cost-runs/cost-await-completed-139.log sha256=319aad92d325ff7fd4697d49c17f840205da37362e164711322430a5f1fc575d
  - logs/cost-runs/cost-await-completed-140.log sha256=31955d7026ff4311cf705a6eecf22ad19e39948c4e724864a2350d442c28fa13
  - logs/cost-runs/cost-await-completed-141.log sha256=0e6a242944558d920e570a319a6c9b8872f70d3165c290a8270c842a97a84685
  - logs/cost-runs/cost-await-completed-142.log sha256=78f26279b9fb13c1298fa96c53a045d78fb3c397cc9133e95857faab621704a6
  - logs/cost-runs/cost-await-completed-143.log sha256=102cbdebebe1277074fc756ff704bc1e126d99036e1ae9c0cc6e35cf30ae69c6
  - logs/cost-runs/cost-await-completed-144.log sha256=faf85c8fbebc5e5bdddd67020e68fe204141bd00a65f47ac6708fd05c195ae5d
  - logs/cost-runs/cost-await-completed-145.log sha256=59043425e02945a25068e89ee23f6c1194ecb99b08c8ea89f6e2096230a3d4a8
  - logs/cost-runs/cost-await-completed-146.log sha256=7a529b7edaca54354f253d01dd57848f03403aa749e00fbc10cf247ab9bc403b
  - logs/cost-runs/cost-await-completed-147.log sha256=f56ba19c645112cbe7aadf1f11e4736a832677266a12a5130f0fcfb986eaf89d
  - logs/cost-runs/cost-await-completed-148.log sha256=f7ab23d2316595b9f0b5b215f656aaef79064b602420c09b3af058f69655c123
  - logs/cost-runs/cost-await-completed-149.log sha256=2b06c54258fa151f3e25e4fbd1a45dd9d20e814f16c7a457a118969313d5c101
  - logs/cost-runs/cost-await-completed-150.log sha256=68c4fe4be8947ede1dfc99d31c8023571c0c0668c5127d67360fc1dfde3e9cd1
  - logs/cost-runs/cost-await-completed-151.log sha256=b9e6e02555c3bb791d7cbb15d9469ee405340729a8ef430e83beb0e57bff2fc4
  - logs/cost-runs/cost-await-completed-152.log sha256=f3b40dafd8cf10bf4eccc5508721d39b28a5576fda954bd4bd0438fef67c3dfa
  - logs/cost-runs/cost-await-completed-153.log sha256=2f6d648a31824ecc513bbc537e68c51762ed15ff6f6e48576953de1a1d0f7ea2
  - logs/cost-runs/cost-await-completed-154.log sha256=c2ed5ce69df79ec84d28579a20dddfca6d054fdcd23e2fb9f6d5923483353d65
  - logs/cost-runs/cost-await-completed-155.log sha256=dd1fb22e239d00bde76de87155324da289e660252fd3f7335ef317d24a15b0ef
  - logs/cost-runs/cost-await-completed-156.log sha256=773ac33471856460baf4d721edd65e197e16db05973e7157507b0fdcbc162a07
  - logs/cost-runs/cost-await-completed-157.log sha256=481fe4a938159a40671d67264fe6d0067454e3eed5f9fd5ebc477a95773c136d
  - logs/cost-runs/cost-await-completed-158.log sha256=ce0ea7a89b37f22fecd06e1adaae9f95c3c203f175b2e609987c713e0b67a9f2
  - logs/cost-runs/cost-await-completed-159.log sha256=5937f311f17d2b4821b7a6131554f0d690642b6cfcf9c73d656b354c2db7fed7
  - logs/cost-runs/cost-await-completed-160.log sha256=3afb7146660355140b64b78b3f0e1d8dde5609674049330c149737a226fbcb5a
  - logs/cost-runs/cost-await-completed-161.log sha256=f72c6d38506b9b939fd90ca1aeaf1f96f75b4a7102d2128bd776a4fc0dc3d87f
  - logs/cost-runs/cost-await-completed-162.log sha256=07ac9a09a170c4f8cc7e955f41144c7df2681628bec6d281ff6ca3248cd96eb9
  - logs/cost-runs/cost-await-completed-163.log sha256=aa4f6dd9d92572c3eef0d8a4a983c3e170433986a75f453c457c3771df7d0640
  - logs/cost-runs/cost-await-completed-164.log sha256=ca9b6b2385aee942cdcc1b6435d65dafebcd20f88acf4f94d7e4eced8db515eb
  - logs/cost-runs/cost-await-completed-165.log sha256=9210bfd5bb4104ad76be9a97d60725afd3136d0b14e68fb0628684d9504a2906
  - logs/cost-runs/cost-await-completed-166.log sha256=3c874e685e18db707660478c4679b889d56157858ddd32d0504aa998fa04ff55
  - logs/cost-runs/cost-await-completed-167.log sha256=5868fcf24a45d26ea0ec32c09ff1dfaba33ff681c3ba8e088fb08c2b071e1924
  - logs/cost-runs/cost-await-completed-168.log sha256=f24aed540bf88eeae31792b691dcb51704ce07fb73529d6d06d692225a04172e
  - logs/cost-runs/cost-await-completed-169.log sha256=e3b6954bd11d25b493b8051aa0b9db9d6baa51863239ebd059feffc08534a41a
  - logs/cost-runs/cost-await-completed-170.log sha256=3709143245cb66941c5360a9671cd41143338a4f8998a33c8e9b9f97a4ae0ddd
  - logs/cost-runs/cost-await-completed-171.log sha256=0d57d06f1a5bf29cfd341a689d1efff16a58eaa046c8dcc1b74126ec8ec9eb2c
  - logs/cost-runs/cost-await-completed-172.log sha256=343333db1841d81fc65ef8a90bb2dea4223299b7e35943cfee3440301ef6533d
  - logs/cost-runs/cost-await-completed-173.log sha256=d93a302ea51f297b9c1e9920fc8291da9f8ea73321dd7a81ab5cc8494f6e00ae
  - logs/cost-runs/cost-await-completed-174.log sha256=de0ae583166f5f6097ec01b0064d6d5d6f3813195d692ea73e8c3a3bd71be282
  - logs/cost-runs/cost-await-completed-175.log sha256=c837c92dfedb342d3a821ff8898cd0fad89140a107e8889a6724490f4498bb14
  - logs/cost-runs/cost-await-completed-176.log sha256=9f6913232746b9a807d05e04d8560b0d0f82c7af4455c634494b8108cfcba17e
  - logs/cost-runs/cost-await-completed-177.log sha256=d5cc7d84bf24e1b85b8399eba8fc434e2e6c009655fd52454359caed38023e82
  - logs/cost-runs/cost-await-completed-178.log sha256=a4ff24b13a41c082b8e25aecf79ab7264a785affad5660951581f9280056b4f0
  - logs/cost-runs/cost-await-completed-179.log sha256=63482278f7919bcbd3cc7c6e55df0df5ab25ad4bd2930f9dd38e8d1eec39c184
  - logs/cost-runs/cost-await-completed-180.log sha256=bac891cf78ef21152810b02a2e79a643f9a797bc0a057ff42461aa3b57614f57
  - logs/cost-runs/cost-await-completed-181.log sha256=6ecdec1113953f11f48febe9723b517e922771fb344dddee95fdeda74d13782d
  - logs/cost-runs/cost-await-completed-182.log sha256=80dac03882c71604c5db6d2911b654a362185a9288850e01353eb54858ca610d
  - logs/cost-runs/cost-await-completed-183.log sha256=ac805795fa20f4176dbc643ab0513f17949551b32950e8425ae0b7bf6bc32b9d
  - logs/cost-runs/cost-await-completed-184.log sha256=64a24d8dcede0e6277f15a1c908e3d7e7a683343c26f3ea757a21261be590a11
  - logs/cost-runs/cost-await-completed-185.log sha256=e8d268fd69cf32aebb95ab7d8360db6e0daba4a450d2612c9c01e05f3cb0c022
  - logs/cost-runs/cost-await-completed-186.log sha256=39db9d7380e4462753f92dd2e920abb584d88ab22913e1a78da16d4b4f4c63ad
  - logs/cost-runs/cost-await-completed-187.log sha256=229716a86981d8b51bec0f49ba0fa97aacb42bbb7bcb58c47a1e5042d7582e5d
  - logs/cost-runs/cost-await-completed-188.log sha256=715ff9e84dc3055e71b0a4d42883538b57707f9f0fe221dc8a62cbf657fabf45
  - logs/cost-runs/cost-await-completed-189.log sha256=c55cf8f20d62cc4df9455357ce0ae51b8a5fea44873d31dc1c820a5f74b884de
  - logs/cost-runs/cost-await-completed-190.log sha256=367ed7dbc2fce5728047bc5eba1110897687329e0c78f8377e18b3d9bd5685c8
  - logs/cost-runs/cost-await-completed-191.log sha256=5d5040928aa6e7767aab6d5478228b694ab7a39969b71fb3a2e1823a46e5e45c
  - logs/cost-runs/cost-await-completed-192.log sha256=2ea00eb120070ce969040948a2020402fdae074ff3178925229ed83ab2128c8f
  - logs/cost-runs/cost-await-completed-193.log sha256=6cd08024bc216df8d32c322a6f1795b20d066694bcb29d38c42c0cc4d90f5e8f
  - logs/cost-runs/cost-await-completed-194.log sha256=1b22cbe0507fe3464fd3f9e876842834bf9233554c7a3a79891c3fa3e8544b9b
  - logs/cost-runs/cost-await-completed-195.log sha256=9212f56cfde0874b0995223a30443f45e9c119d91914e500bb0bec6bb5c1ea93
  - logs/cost-runs/cost-await-completed-196.log sha256=6f9e5b6526661d1811ab9f3f746e538c5042019057397332eabc3607b2480e18
  - logs/cost-runs/cost-await-completed-197.log sha256=c1e5d0acba20f57daee6a07328b19087e6b95b2cefc8cf1381dc15cfd9624022
  - logs/cost-runs/cost-await-completed-198.log sha256=f7899ee30a5b5d4ff4611576672aeef5d84eb683dcdaa1d3cef2c96ca55739b2
  - logs/cost-runs/cost-await-completed-199.log sha256=37b810d8beb84e273f3051a49524e05789794d3d968641e23ab43361daef23b0
  - logs/cost-runs/cost-await-pending-000.log sha256=c3a142388d2c64898f2df936f3c7ae00721d4664559227bc5f18eae2e5b4a3ac
  - logs/cost-runs/cost-await-pending-001.log sha256=5d3fd78d7641f7474be5c766dae63cfec4632e0ca8f60c1ca1f255d5b5d4913f
  - logs/cost-runs/cost-await-pending-002.log sha256=c6d7455aa41c839d6aa2cdcd677c1de62b7a85447c234f8899fba4894c1a8a90
  - logs/cost-runs/cost-await-pending-003.log sha256=91cfd11884cb4ff2be5abd218b143cf86b91c028a2cb8e6bc25c5f22f78c1b00
  - logs/cost-runs/cost-await-pending-004.log sha256=06e1299a0440e132af19d81d9bf3c0dac1bbe79b64fb015a68e98e4f68d75b91
  - logs/cost-runs/cost-await-pending-005.log sha256=7861b033d4e0443b1dc6612426b4251a3d19138530ce584646e631e700ea1600
  - logs/cost-runs/cost-await-pending-006.log sha256=fab096762f0e59961318e493816dc830411834f28f171e3ed66bc0bbd56e85f0
  - logs/cost-runs/cost-await-pending-007.log sha256=aa32219c0fa919866ee08a3095b741b222de15479686b69048fb514ac86e5905
  - logs/cost-runs/cost-await-pending-008.log sha256=65d5afa285c5b253337e6a9a4afb6ce6a74dc3c941425ff3f136d8923b4ee9a8
  - logs/cost-runs/cost-await-pending-009.log sha256=e15b2cca5f83cd38fde55051db65ecddec8b93edee8295acf737e7054c912453
  - logs/cost-runs/cost-await-pending-010.log sha256=94e1862399f6e7adea2b7a0707e922a516fa646d22cefa20d43809eb8e6d5f36
  - logs/cost-runs/cost-await-pending-011.log sha256=b04bc3bbd94670b9ddc6144da03563a7f22bca02c343bfd52e2554a6a775352e
  - logs/cost-runs/cost-await-pending-012.log sha256=6a2d0de042426ec1edcd73195cc56ce698996c4b791a8379eddc06e0296d4a6e
  - logs/cost-runs/cost-await-pending-013.log sha256=93677e9017d52c68476ee5f8490be1d02cc2744e45491b7e42e66a6423775d0b
  - logs/cost-runs/cost-await-pending-014.log sha256=ccd820bc5e73fec06b6cc2850ce3ae13d17050b1676504cbff8e79ba842ca2c0
  - logs/cost-runs/cost-await-pending-015.log sha256=dea29c01f44893389cd641b4f02d1fd1eef3653bde1500570b43c50b85a19041
  - logs/cost-runs/cost-await-pending-016.log sha256=67d921aa419423844cc78feb3e4c55492197d5f701e4be2ac5cd56aabf777158
  - logs/cost-runs/cost-await-pending-017.log sha256=06f6e8ad16ad5dbc5081ba53fcf64c84043a20428549165220181fc32330adb7
  - logs/cost-runs/cost-await-pending-018.log sha256=d6572abf1a9b648eccf600a9001d2e3a902024e8ae406fc1853c23d2d167c577
  - logs/cost-runs/cost-await-pending-019.log sha256=98def5313ebc4c39be82691fdf1235912ae7d5a1db2785fc9556935d651476a9
  - logs/cost-runs/cost-await-pending-020.log sha256=16d92d6b9e78dd5f6322a610ea436c488af76483ca28f8b42fe748a150f43226
  - logs/cost-runs/cost-await-pending-021.log sha256=0713d7390df282fda56df69ae6195079e3d6b7b51c17366cc487367c3904df3e
  - logs/cost-runs/cost-await-pending-022.log sha256=e788e80b09ff7b8bb9d6b70ef6eb6cdecc57570e6b69872869402927af3a1e76
  - logs/cost-runs/cost-await-pending-023.log sha256=0376b132c93c7b362d79754bc4c0300e2607a0c2e4b5b85474641d7fd2d98fd4
  - logs/cost-runs/cost-await-pending-024.log sha256=e3b7f94ace654337a4bf429084e80a891905669ac358c131a28aea4d8ebbdc96
  - logs/cost-runs/cost-await-pending-025.log sha256=d87f08bed461a616db73067fbac740d0b0c2611ea8bd98053a450dd539b1b4f5
  - logs/cost-runs/cost-await-pending-026.log sha256=45456865cd522d148c3f9938e59eb65f317bb198b26b2ca6d820583b70b40604
  - logs/cost-runs/cost-await-pending-027.log sha256=dd585a9d541b7040a7d048f911296e105d1572268dfc27a19020b3034144e44f
  - logs/cost-runs/cost-await-pending-028.log sha256=1f02fe6bf4676085e358370e548755586dae14253d57641e5d0a11d42826a1de
  - logs/cost-runs/cost-await-pending-029.log sha256=e1f1489a0fd64e188bc52cb6cf1ee7bab548aaa778f8591b50e43412a42bb3f9
  - logs/cost-runs/cost-await-pending-030.log sha256=aaec256825f9a6e04b7b7c2cbc2a072743c81e4805e8258e6b6ea806dcf93bb8
  - logs/cost-runs/cost-await-pending-031.log sha256=073f26fc8e294107ab5d6c5014c519163a86862062311bfed78bbe5b94594ce5
  - logs/cost-runs/cost-await-pending-032.log sha256=e6db5376aa9965a86499bb489971c076571ebad22d7d3f368967d6281df33aa0
  - logs/cost-runs/cost-await-pending-033.log sha256=1ec883e89e70c4c329da9010ab4dd2110d73318aa2126f7e4b4ee4ddb693b4dd
  - logs/cost-runs/cost-await-pending-034.log sha256=366f1719477ac8a11dcae5904ed1084480bb252ad0d49e1a64ef7453a9784992
  - logs/cost-runs/cost-await-pending-035.log sha256=f6c92a35bdf743e6f440d8e9a11198b66acdf60d826fd9dd6e85c36c29db4d12
  - logs/cost-runs/cost-await-pending-036.log sha256=0a0ab6cef435e162faee5cdaa8d5696fad30c155717738a4640152f223c82e90
  - logs/cost-runs/cost-await-pending-037.log sha256=3684ecb078837001b516829ebf4b37a58f03aadeceb2dcde07d99a70bb19bb66
  - logs/cost-runs/cost-await-pending-038.log sha256=236b619144ddabcfb73c698ba4c5c7f16f3e5dedb43d5696c50fd3067410585a
  - logs/cost-runs/cost-await-pending-039.log sha256=bb161b4d77798fcfffd9e89428e7d1c3f2e9632e5ebd2c8113b779381031d9bb
  - logs/cost-runs/cost-await-pending-040.log sha256=64dbb44edaa6ed82754b251eba6b98baf0db432da9a043f8c712f10c3ea717ac
  - logs/cost-runs/cost-await-pending-041.log sha256=702642ab8eea62c59fbf399a74aab378f1ceccf00d895228aee340f1b822067f
  - logs/cost-runs/cost-await-pending-042.log sha256=d0dae0ee641aa1108c23ca499da13605130ea26847f3781811be464f627a4019
  - logs/cost-runs/cost-await-pending-043.log sha256=6b420f62977a339a5d5cc9bde096fe6cb3b47144e79004d381cbbf0c9b507978
  - logs/cost-runs/cost-await-pending-044.log sha256=9af0d0ad25e9dfc2f3c2b3c05852ab21816a729f6ccfcf67b83db7a5c36e1cd9
  - logs/cost-runs/cost-await-pending-045.log sha256=16ebb47ff7ab2bae8b47f453b15859d292a9224dc02379bf41e951e557c7b6bc
  - logs/cost-runs/cost-await-pending-046.log sha256=fcedda1ab8294286833251d65ce265533005332ef44353882c10d0a73dd7937d
  - logs/cost-runs/cost-await-pending-047.log sha256=ae41637ec31843b7bb846bbbdd3f581380e1d517ccb963717d443423b1dfb39d
  - logs/cost-runs/cost-await-pending-048.log sha256=b7bde7007aa986163d56a306bd68c735e3bf27641bcad65d6109ad1323829769
  - logs/cost-runs/cost-await-pending-049.log sha256=b2d395c9dfeb59e1e839bad564cbff12c51ec29712c08623a569fed6a385043b
  - logs/cost-runs/cost-await-pending-050.log sha256=3b8ed6eccd7b67b7efb2e16f2760ae350b82013fa2e9d8dcc77d09497c96f628
  - logs/cost-runs/cost-await-pending-051.log sha256=3545833fe0ac5f292d4e9c115436388e083f8dabf5d59d3ee73f263b4e33b673
  - logs/cost-runs/cost-await-pending-052.log sha256=fdebb8eb103ec8a8ae2da4b44b2c8fc459d9bbaa50b0eb8e43c205f96142d41d
  - logs/cost-runs/cost-await-pending-053.log sha256=c23626d90b54f7fe835fcd8c2b0a9e3a8731e92b5f41d2664befe68bc4eddaee
  - logs/cost-runs/cost-await-pending-054.log sha256=fc0ee36fc4a1573f4f82c817d554713508ee054c8e2f20ed5acfbab087b05dad
  - logs/cost-runs/cost-await-pending-055.log sha256=812cb0a263485b1240210522425c7cd4e890111d504a824b8b693275955ba14b
  - logs/cost-runs/cost-await-pending-056.log sha256=298634dda584406bb55592b4b699a13e15ca6d2c30a6e0fe3c556298bdaa3403
  - logs/cost-runs/cost-await-pending-057.log sha256=26578693b2854ecab9fe637aa18c4c5058f38c5773da82652abc0e1a6634678f
  - logs/cost-runs/cost-await-pending-058.log sha256=0db3cbfae86d03c4b5ae9cef6ebf7d1007bddac432622c19b11b2155a4c05d65
  - logs/cost-runs/cost-await-pending-059.log sha256=32712b713fa400e2abc329dbdc1a20f27ca8bb89fea44700fe8ca673ec00a6b1
  - logs/cost-runs/cost-await-pending-060.log sha256=6aed4a5264d7802cc70176b11ef4e434e19576fa1973bdc8674faa4f1b4fc248
  - logs/cost-runs/cost-await-pending-061.log sha256=45ffbce3812a167a1085d1338b0eac004b3f8e0fec0c5fdfaee5e166c33ad065
  - logs/cost-runs/cost-await-pending-062.log sha256=2e6189299d7a46398e8de634b44da5e095cbdb4e87547eacab029b059115d1c2
  - logs/cost-runs/cost-await-pending-063.log sha256=fd9b296fc6829f29f142f0c05b152305c77294fcbb18f6587a7965b05b30fc15
  - logs/cost-runs/cost-await-pending-064.log sha256=04946f2d697d43f90fe3078229606feaaba9354170da1c4690001abda47bdbde
  - logs/cost-runs/cost-await-pending-065.log sha256=bfdbf611f1a4d9bc321f9d576052df1f4bdb6ef412837436ac7ae16a05f75192
  - logs/cost-runs/cost-await-pending-066.log sha256=1e5049b2991107206bb66b2d606d25811d8995a45fafdbca843898dec0c19381
  - logs/cost-runs/cost-await-pending-067.log sha256=aa19bb6a32992649949547a8d58d0c64064b954081adf389bcbb5c2a703e7628
  - logs/cost-runs/cost-await-pending-068.log sha256=34e358c212595c454769ee1634a982354d2c081b0dc9e61210d022d24d6bdfb9
  - logs/cost-runs/cost-await-pending-069.log sha256=5c6c2563dd12b1d5524b2ddeb0152f0018edce5abfd5ef7194a212a89223a246
  - logs/cost-runs/cost-await-pending-070.log sha256=0fbbcbfade4727d5e924bd3c9ec38e69c4a87db4852344f5697011a71ebd3ed4
  - logs/cost-runs/cost-await-pending-071.log sha256=a9a4e225648c213fedd5661dca330890d505bd4bc86ec7303a38c1db78575b1c
  - logs/cost-runs/cost-await-pending-072.log sha256=f7082671f903e7e7650a6df3ce64348fe3d44649de8674cc688e03a66e323621
  - logs/cost-runs/cost-await-pending-073.log sha256=bf9ea90c29ccd0e6b7c17c685fbef0b8bff0b658fcc03f00ca0def22a7be9c97
  - logs/cost-runs/cost-await-pending-074.log sha256=bfa7d17887bc57109b7968d8164edc95864e5859b68d242e7cee0935939c57bb
  - logs/cost-runs/cost-await-pending-075.log sha256=629a6653c18c0bb34a49dc41929478b0ba5bc8eb56dbe902b2808d382ae6f747
  - logs/cost-runs/cost-await-pending-076.log sha256=ccaa31ee873c683ec9c27ebf00d1c1c37a9da98a61fbb6e9ae0481303c57b178
  - logs/cost-runs/cost-await-pending-077.log sha256=a1c38a047d79119ecf6a258816946214dcddd4f08478cfade2d103cc9b3fe3f7
  - logs/cost-runs/cost-await-pending-078.log sha256=e5cefadc64d5cb59a06261cf4493b068102b4ed7ee92502a31e1472d18e65a88
  - logs/cost-runs/cost-await-pending-079.log sha256=ae7405cf10520ac03aa757a150e6bc17bf738a851719b7633a9c8ea8c3c565aa
  - logs/cost-runs/cost-await-pending-080.log sha256=215724da3954fba89ba65bc644649c1a342e67ad3402413977efdf4b192df55e
  - logs/cost-runs/cost-await-pending-081.log sha256=2d1042b1eb16c6a6ecd04e307c45dcb4de504d34d13a67e9e7484a7bf7fe6673
  - logs/cost-runs/cost-await-pending-082.log sha256=bae90fa6ff8eba8013e98b4c93ff55cfe285f2232ae28c25134a96e83a6f83da
  - logs/cost-runs/cost-await-pending-083.log sha256=54c859d95201f7a2f495f136aa9466515229cf24a8404f7d827164a2f197e88c
  - logs/cost-runs/cost-await-pending-084.log sha256=e36b3163cff901e649605a6802f738f0ef0a27588fd7b568a11e475390e601dc
  - logs/cost-runs/cost-await-pending-085.log sha256=9359540f3e7eb7b243a5fc2d920f22beefb92a1ab43095e1a60714a72080f3ec
  - logs/cost-runs/cost-await-pending-086.log sha256=2185f0c7ec21c2bfd1076aaec2f0d7e6c8a15281e595819c34f03b8ccc4ca439
  - logs/cost-runs/cost-await-pending-087.log sha256=8f6cc9e39a80470607273a9158b7cdd00f4c1ac0aad884d56e269699cba6a54d
  - logs/cost-runs/cost-await-pending-088.log sha256=8300314ab2394fa147a3c7e9e206bcfa2da9958161a4912d934bf1595cc3fad7
  - logs/cost-runs/cost-await-pending-089.log sha256=ee7bd88dbf8cbf65f3e6da8b67fa167374e496a590d193dedfb41e453a110021
  - logs/cost-runs/cost-await-pending-090.log sha256=ee4cffd6b83c8d2dc484af46451bd33adcf8ff207fc1ca65125ae5ecb61de8a8
  - logs/cost-runs/cost-await-pending-091.log sha256=4805f0ed2aba58132354548c8069b9d0561cf4dbe9a5b104615b331b107d5d0b
  - logs/cost-runs/cost-await-pending-092.log sha256=16f7b4798ccefa1a6bef7196a0c31646779273dea1c2e964329e12029fc563ea
  - logs/cost-runs/cost-await-pending-093.log sha256=cad314d12efb0943d566aa12c7c7f24febb3c242f5acb94ded3afc7d781b7f04
  - logs/cost-runs/cost-await-pending-094.log sha256=5e472fc7b8c594bb4525f15b864d984adaa8ae61e088da00be2878e966286718
  - logs/cost-runs/cost-await-pending-095.log sha256=0a8b9e2a0fed7caf7d82a9ada89b293284b4b2d5f8ebf37139c10454e5e97a2e
  - logs/cost-runs/cost-await-pending-096.log sha256=8d93801b3b104f5a6c32dbb0d5a5516cec137bf5372ddd84f0ac9443ea9c84d2
  - logs/cost-runs/cost-await-pending-097.log sha256=9e4500d78148cd2d1316900f6be9833bc5f393d8b9b233a0d54cc35edcccaedc
  - logs/cost-runs/cost-await-pending-098.log sha256=eeb3374c15925d028acd6a849955e85fd422f042d2c45c871dd4a17582a376fc
  - logs/cost-runs/cost-await-pending-099.log sha256=a3bbeb52750a29e92974fe97a954a557e606c8f73ebf37769d351eab511f83a8
  - logs/cost-runs/cost-await-pending-100.log sha256=d9474ba8211529d967778acb2feb1b55ea370ae1df0bd043eae4c9cb5cd63c49
  - logs/cost-runs/cost-await-pending-101.log sha256=47d754df7817847f8791f8d12a09346181e0b1fb4682957fa1e3ab2c9875310d
  - logs/cost-runs/cost-await-pending-102.log sha256=ccb177223052a521074b73d0b5caf3d9147ef49a8e5461dd368aea1cc549c77c
  - logs/cost-runs/cost-await-pending-103.log sha256=abc7abc8837ee4da1def64956881ebd12bc55e3819c22fd9d8b041837007c9b8
  - logs/cost-runs/cost-await-pending-104.log sha256=9fcf7d0a2597bb88b33bd6d6a903d50899b1ced1e4f52c74b6e5fd554acaaf0a
  - logs/cost-runs/cost-await-pending-105.log sha256=f3c2b88bdbc9aba3a898362ba68c5107bdb07a99bf7d4efd593360fa9e204b82
  - logs/cost-runs/cost-await-pending-106.log sha256=79a7763851f6312db7ed8a39eef2b0d9aa0e63c29b26c38a2e6abec910d78685
  - logs/cost-runs/cost-await-pending-107.log sha256=3539a911fb102f1f7f298c46be779b089b12d844b5207abb56aad69e1f4ae184
  - logs/cost-runs/cost-await-pending-108.log sha256=ab328a8234f01a5b0fffd9287b1fdc4151d47e4fa7edfa66f50309a51b0f791b
  - logs/cost-runs/cost-await-pending-109.log sha256=6d8ade58042cded0c01fa3bf40c3ec1ad1b14b427ee5322f38b907a1dd230794
  - logs/cost-runs/cost-await-pending-110.log sha256=1bb999c9bafb91056acc513e89fd322cdc4a842c06eb18fa7039a72c4f072a90
  - logs/cost-runs/cost-await-pending-111.log sha256=64d0168dbefac35d4d222209fcc98c15d4b89c16c0f9de4aebae0e342f36fc1b
  - logs/cost-runs/cost-await-pending-112.log sha256=6526f4e3c88032b97e33edcb9a12ce8a57170b266b24e772d526ed4f239e6b1a
  - logs/cost-runs/cost-await-pending-113.log sha256=c87f65e9d0e226ad0940e949cbcfbc7fd26d06520190f030edd9d69cfcbe2e6d
  - logs/cost-runs/cost-await-pending-114.log sha256=eb33e4d28ba335ffeefd966523844e924f57ea7937c2ad9ee1dd1aae8f282b8e
  - logs/cost-runs/cost-await-pending-115.log sha256=b8cfbc8a58de79446701e7660025192ce11c0b3df86413479523c8abe28135b5
  - logs/cost-runs/cost-await-pending-116.log sha256=b32dc8e3927306e5472ea3a741da2244ac5efc13ea1719934a39ccc89d230586
  - logs/cost-runs/cost-await-pending-117.log sha256=4c1f4b949074648ed7c5ee77dba5103a60ecd2d12a3bc04f0051a380a9d434c5
  - logs/cost-runs/cost-await-pending-118.log sha256=d636ac94440ce9da3329dbb21d9e6e53e3e458092945eed7a0e4c58f06147617
  - logs/cost-runs/cost-await-pending-119.log sha256=3712c904001e0b85fa61593deffe2ffcf925b30793c4cd7d405c28176579b49b
  - logs/cost-runs/cost-await-pending-120.log sha256=da8d143e82374716803646c4717685dd52a277c3b17262a38ac7771543bba242
  - logs/cost-runs/cost-await-pending-121.log sha256=5663ecf51cd96fd59904f6c3c25afc033a36979d871930bb966bc10acbfdc071
  - logs/cost-runs/cost-await-pending-122.log sha256=38cf6b3dd305dee64b91e4495e539da18f66a24bf2283d3f78f2b23dec295940
  - logs/cost-runs/cost-await-pending-123.log sha256=db698afed8eadfbea960a2422b6d46e79dd34c8dccceb5b3f227dce913a5b641
  - logs/cost-runs/cost-await-pending-124.log sha256=639dc02598b8862ed4d54ed6169bf139b8cca0bf1091c41453cf47c159b28b94
  - logs/cost-runs/cost-await-pending-125.log sha256=691d99c8f3d86518f3862d8689ba7f630b5d3d8b7857aaf05a2b2ffa2fdfe071
  - logs/cost-runs/cost-await-pending-126.log sha256=a2dc297af09412f358354e5ea6f5f8b9e2d3f4c76a91e5ad92d60a6d3c22dc6a
  - logs/cost-runs/cost-await-pending-127.log sha256=7a48d0c8a84c17f8917536ba05bfb96711bd5ec85a4e06be1996947d82400ba2
  - logs/cost-runs/cost-await-pending-128.log sha256=f2b34b36d6055610c2256eb8a593db64f9fd6eb0ed603df1e5f56a6949e4fc17
  - logs/cost-runs/cost-await-pending-129.log sha256=c34b2173598da09701d5b09ec6c0099b8effdeaa882e78b1a67035c2f56c5e2a
  - logs/cost-runs/cost-await-pending-130.log sha256=66481475923756b574cf52fb9304e69496943037f296bfc0a3b1c2903389eb2d
  - logs/cost-runs/cost-await-pending-131.log sha256=286595c0a111aacf6fcf9b36f6890008f9349f61f829a6dd3f9d7f9e48ee4fa7
  - logs/cost-runs/cost-await-pending-132.log sha256=d37aecb781187c33fd9ea3e1b8f61bab9013d47abc9c9f01c5d0bd64e07a761d
  - logs/cost-runs/cost-await-pending-133.log sha256=6ce85f15918f724bdea0c3de46b5be16ec922f2b7a2a814e35a5e6b63eb323bb
  - logs/cost-runs/cost-await-pending-134.log sha256=169ae516964015470a79340f84e1ee1424ac2921f927f27c9ae3b56b8458c9b5
  - logs/cost-runs/cost-await-pending-135.log sha256=c3586621ed82381cc445d3cac518ba5d51eed56358fc66149ebc7b9ab20f6f7e
  - logs/cost-runs/cost-await-pending-136.log sha256=0fcea37d978859b8fd8603419ea599cbd6716156b55386eddd0833b380460bd3
  - logs/cost-runs/cost-await-pending-137.log sha256=daa5a4c56f8dbbfb56fc3cae0fa5c9407606eeaca60368b38a514323a684eb55
  - logs/cost-runs/cost-await-pending-138.log sha256=7fe71914313fce6f6cb31ec66882fd6ed10c41eb9287124af266c4d6fe7aceb6
  - logs/cost-runs/cost-await-pending-139.log sha256=cbc98410fc7723448c5fbfffb6275a49b50b6eb65b7ff3472a74e2e7880309ad
  - logs/cost-runs/cost-await-pending-140.log sha256=9502378b4b1fb0ac66aa74521ecbe7bf547807dd88bf6d25b10493e5d3c20713
  - logs/cost-runs/cost-await-pending-141.log sha256=9d9775d3f3c2b839148c61c28cb6ce2a1763e7bd74153d8928029d3c06efbb14
  - logs/cost-runs/cost-await-pending-142.log sha256=92b336ac683d0bf9d03a4583e5a12972ae967dcbb9a46c08b2e2720ee75c086c
  - logs/cost-runs/cost-await-pending-143.log sha256=a86214877506bfac8d3f7b5d01b2d518a988867e05967e2f67d9877db89166f9
  - logs/cost-runs/cost-await-pending-144.log sha256=929b674af40c25904743e42100389d659de5356a91920619ccfef050091ff8fc
  - logs/cost-runs/cost-await-pending-145.log sha256=7337844a26ed6cefcfe3c835209c72ae74a9ae1293adb785241958c9159f0414
  - logs/cost-runs/cost-await-pending-146.log sha256=1860feaf504069ecff5d00f66b12e8160e12784e9a45ab1dc20683b0aa1223ba
  - logs/cost-runs/cost-await-pending-147.log sha256=186e6fd1c0bb2968309110b0affc9b33ceb672c2c5f0eb580ae68d2ee3bedbc0
  - logs/cost-runs/cost-await-pending-148.log sha256=d40810d4004c70c4d4a3e5e54f7784fa5c74f31f2d06711f8a010edb89f1e6fb
  - logs/cost-runs/cost-await-pending-149.log sha256=c8dc112dc234bf667688c66edc3362820bcdb3a0d098ab164f9d56044ff0bbdc
  - logs/cost-runs/cost-await-pending-150.log sha256=7191f5fe6d9d03da47b630083e99b5077dfe49e8c99cce6b0d9a7e60e00656ec
  - logs/cost-runs/cost-await-pending-151.log sha256=f5c6d03c8621209cb86ec4c45403adc61d005a9b3cfdcb3194f9f86e4a0f16a1
  - logs/cost-runs/cost-await-pending-152.log sha256=c8b88dc109b778d6e916305667e48b8d46c5c37e1a01a3e8c05ad18d0c82782e
  - logs/cost-runs/cost-await-pending-153.log sha256=8f28efa87696a68fc8e1bc015dafe10dc98ae0c8e17c40873636b4e591e26bc2
  - logs/cost-runs/cost-await-pending-154.log sha256=bacfa2488dc1f6c14b39bc7ba2de7744fb8d89d1e5a5bbd692326c0c8c2796d8
  - logs/cost-runs/cost-await-pending-155.log sha256=e496da1cfdad6fa6cd3781844e34f71dd2fc33cc9e8c12357ab27bcdddde41e2
  - logs/cost-runs/cost-await-pending-156.log sha256=6bcde2ed6b98afda452a620396bf1837bcb2ff2b825a884f1cf6885bb314f943
  - logs/cost-runs/cost-await-pending-157.log sha256=d7d65e394da66ad1d456af825f5caecae772033122800426e1eb789a27a38fb3
  - logs/cost-runs/cost-await-pending-158.log sha256=fb92ae030e47ead11d3c3275c87b5a32e16da6140fa799bb3e800efd61060f28
  - logs/cost-runs/cost-await-pending-159.log sha256=8d9791629ea78fc717fc31e5409108431002fde71eb4c3553402794e9392e536
  - logs/cost-runs/cost-await-pending-160.log sha256=29735cc6e4c90bfdc5eedfcf68d3509012f845a44653b91d005b96d7b1456d08
  - logs/cost-runs/cost-await-pending-161.log sha256=be0900f47f66885104c70c31b2a666cce53764d27ba43ea1ce687d692ddc165a
  - logs/cost-runs/cost-await-pending-162.log sha256=892bcaf2d46f10052061b7f662ea1bffff48d18e06cfaca7e66c4fdd0deeb0a7
  - logs/cost-runs/cost-await-pending-163.log sha256=6072d432511e4b2c95d5f38b10fb6a667d30f8373dc527c65e27f7294abadb83
  - logs/cost-runs/cost-await-pending-164.log sha256=f765f02faba9bddf0f90c8ebfca54c8c2e10f94f38981bfb9ae8b702b3c14eca
  - logs/cost-runs/cost-await-pending-165.log sha256=fe889b590248339da374b94c5e85d6640d1d4dcf4b0af04cb081a32493e23058
  - logs/cost-runs/cost-await-pending-166.log sha256=d481864c60bcbd30e705aba036273cc95ba053fef8db3afddd1976153626f610
  - logs/cost-runs/cost-await-pending-167.log sha256=ed3e144b7dfb5dddb67c025e19a2474923836c4915dd0e0a525f332878bbf8b0
  - logs/cost-runs/cost-await-pending-168.log sha256=ab6e5980e3c613cfc9c07fe8a955c06f0f606debbee9228bf40876070318a1ea
  - logs/cost-runs/cost-await-pending-169.log sha256=6eccbb8a8c8af8dcbb5600fad4772cfae5b9111cc7b1494b7756b0a683c69f3e
  - logs/cost-runs/cost-await-pending-170.log sha256=6477264c67fd0bebc3d371722eb7b2c8f8277dd63e1de5f29514c9eca217cad7
  - logs/cost-runs/cost-await-pending-171.log sha256=614b43e86c1d690addf75f21b7b960875e12ce3f7491603b94f5f404e3af4d48
  - logs/cost-runs/cost-await-pending-172.log sha256=813113d04a1c58e2205cdfe5d08fac52725b19a402c13cbb19600db2b7e3d68e
  - logs/cost-runs/cost-await-pending-173.log sha256=d1600ddcf23eba469e778c7ad9f26c8ce7c7842e4753c1cdc8dae8371dc5be8a
  - logs/cost-runs/cost-await-pending-174.log sha256=bb04f394d9894b18aa3ea3377201864118311da7e60c031d05e42b5358034560
  - logs/cost-runs/cost-await-pending-175.log sha256=0eaa22d5321b0307689181e6735ef55ec937c3ddd8a112e9f877b40bad20546a
  - logs/cost-runs/cost-await-pending-176.log sha256=7254bef4dea5d0a974043893600b671186e99466a66b77c2cfdb79d8492a8a40
  - logs/cost-runs/cost-await-pending-177.log sha256=2f0bfbc91d7f8ade6ef8deab166ae9c83688beb0f1111d63ce22597fae35a9ec
  - logs/cost-runs/cost-await-pending-178.log sha256=ab63a5f111eb748c6d8a9a104a5cd77289269e3570778871a9ed5818b6f769c7
  - logs/cost-runs/cost-await-pending-179.log sha256=dea1a08cd6ffb4440fec6dbc150d5815b563251ad90d637e13e368a6f09b0ead
  - logs/cost-runs/cost-await-pending-180.log sha256=c3564c15ce36332fdf4ae8b34bfe3e2fed3759559ba3db7deb023f81b598cc64
  - logs/cost-runs/cost-await-pending-181.log sha256=1b642e1287469d122d092fbb64a3ac5be931c995590c54a1d08196885b520015
  - logs/cost-runs/cost-await-pending-182.log sha256=7e5ebbec5bd7ae48b129663b87f33594cc783f4175c0ee719fa28d7932d6081c
  - logs/cost-runs/cost-await-pending-183.log sha256=f8fef5e88ae9b920f01aa4553f644b023c0d8538c7e3ea54b6559c04ef66a9fe
  - logs/cost-runs/cost-await-pending-184.log sha256=112810483cbcf8b535415ffeef6792c6ee05a6a7d6d6f80d00574a6d55e4b8b6
  - logs/cost-runs/cost-await-pending-185.log sha256=1a0da95cb63ae29da9d44cdcd8d782cd1961b7464ffe868a9c8e42409c8324d3
  - logs/cost-runs/cost-await-pending-186.log sha256=85c55a9fcf090ec9e6d377bcc3145f5f7301cb5ae9d9c4a2709ae748f81f66a7
  - logs/cost-runs/cost-await-pending-187.log sha256=6f568bb4fd2635e913594dfa82abcd57360a1618173877070e0459c937b8c69d
  - logs/cost-runs/cost-await-pending-188.log sha256=58d70ed6e68a52a0a4c56f7c6174c63a5cf5755fadb74e24ee881371ab0cd4cc
  - logs/cost-runs/cost-await-pending-189.log sha256=0fe5a6bf1298b274383115e87fe5a6352a18b4799f2c6166c59ff0d82e3813c5
  - logs/cost-runs/cost-await-pending-190.log sha256=f5dd458f86b8b83eefd301aeabdf8707c8a71d469e1f1ee1694f220cb04996ad
  - logs/cost-runs/cost-await-pending-191.log sha256=ac0c1ef39d36969eb6ff2c8c0a528743c1f7c6d1e22bb7f585f94047244255e2
  - logs/cost-runs/cost-await-pending-192.log sha256=87e04fb8f640427868f9702d11a9503cecc346037220aa81f636b8b357cc86ed
  - logs/cost-runs/cost-await-pending-193.log sha256=db5f278e7851f901910ea46e2c496d9d5d1c96b605c8ad7f3b59970556104102
  - logs/cost-runs/cost-await-pending-194.log sha256=3ba5570df9abd39bfcfa41ee667d8745f6c8f310a72bc4151a348c1c96569584
  - logs/cost-runs/cost-await-pending-195.log sha256=4eacbf4f614100e733a5d30c8c59490e1d90ddd65113adffc37e2930522cf1e8
  - logs/cost-runs/cost-await-pending-196.log sha256=ff90ebd3a8ae59fd9340c5ce73b1c1b2e21d747561310a5f2d55e512e0b310cc
  - logs/cost-runs/cost-await-pending-197.log sha256=79015b2d8403bf148504ccc01138f6c6e6d2debb4e09c8d8ec244a388baff8eb
  - logs/cost-runs/cost-await-pending-198.log sha256=486f6e033db6571476fc9ebb569f041b159bc16cad732f9e61b06940e9666547
  - logs/cost-runs/cost-await-pending-199.log sha256=7620d1d550c0996368e147c78786f79bab1ab435928ab1ba3fcae5ddf8f19c81
  - logs/cost-runs/cost-obtain-completed-000.log sha256=e9c09d648b3b3b51157e1367dd5cce89454af6c791459dcf7d4687b96cdcee80
  - logs/cost-runs/cost-obtain-completed-001.log sha256=1f0ee387b7730f57a3cee2bed3f726ceb58e7b2c4cbbbceb5c2219f3d5912e4f
  - logs/cost-runs/cost-obtain-completed-002.log sha256=f5e5e979c79fc4b1427b33b751f86187579d3974bfb5bd4397245c4f2342e894
  - logs/cost-runs/cost-obtain-completed-003.log sha256=5567fa7ea60369a8f0cde2bd29e6111352c94c9638db30f1a6b2726eac368cca
  - logs/cost-runs/cost-obtain-completed-004.log sha256=160d3e42d88e77f2177331918631c9c4a6ec6f34577e46dd2401439f0541c35d
  - logs/cost-runs/cost-obtain-completed-005.log sha256=f6536284a588a9b99454636d591823f3f5370bda7fc05e1e4f79a7fed1e58950
  - logs/cost-runs/cost-obtain-completed-006.log sha256=3d5f48d5696a72593422ee51d9210fffafe398d8e0578f2dc1ae6d288fc7397d
  - logs/cost-runs/cost-obtain-completed-007.log sha256=6ebcd4191854639a781e74bfca63a8342542b41dd51f2b73c610eafd10763634
  - logs/cost-runs/cost-obtain-completed-008.log sha256=b754218e4cca8c6b2079657a855264029c1b3f37042a188a6497c4082ba63118
  - logs/cost-runs/cost-obtain-completed-009.log sha256=d069d0d1e416aff3e59b2f5995982cb6947c155a6146a167630117b9ee2b80dd
  - logs/cost-runs/cost-obtain-completed-010.log sha256=1bd6ba1fd1aa83bc8e664d0a5e2845385eb1f675cfcaf56719b2a429d2e96832
  - logs/cost-runs/cost-obtain-completed-011.log sha256=9fb14986d397633a1e5a5e09ec938016e6faf312cf8243aedf17ab16cd88b017
  - logs/cost-runs/cost-obtain-completed-012.log sha256=8cbfc721443beec43284e387114b5bd1b24367d03ada22d1b47eb2e334fda7c0
  - logs/cost-runs/cost-obtain-completed-013.log sha256=63307680c31613dac78826c86cd959fbf3c5f44966410383de0f1bb9d65fde60
  - logs/cost-runs/cost-obtain-completed-014.log sha256=e2ca6f5354577b4ef117caeaf722e9b57c9759a318590c079b218e9887d40eef
  - logs/cost-runs/cost-obtain-completed-015.log sha256=7b48b5d5d6fb5e38983b9c214c4b76d9d97cdfaab5ca0cc72fd70aecf5e23c20
  - logs/cost-runs/cost-obtain-completed-016.log sha256=de8cb6405759f999fb8a3649450c6cb71b2d4171a910e3502b03853c4123bcd5
  - logs/cost-runs/cost-obtain-completed-017.log sha256=06b083e51a83487cb0eb543ef4227db0bbf7561ec3d808cbad6a4b2af6aaedaf
  - logs/cost-runs/cost-obtain-completed-018.log sha256=ab83040b1d17fd95930ee401b7289d125a86ae1cb4468e336e676ed167b7ab88
  - logs/cost-runs/cost-obtain-completed-019.log sha256=470cd0bcc89e1cf05ec7964dfa0d60b4f226616001d1ed29c4a88fa936592c7f
  - logs/cost-runs/cost-obtain-completed-020.log sha256=296a8d1b89153602ee8767f6a0d6485374cf22cf83185c0559040b008aaa8bda
  - logs/cost-runs/cost-obtain-completed-021.log sha256=7fb3f65c5872eebb7612b14309c7726cfec8482b9c96a5a77bf1c068d35021a8
  - logs/cost-runs/cost-obtain-completed-022.log sha256=b3b2ef4535fa6560770cb7241104f32508c50e3b3a7dfb023c35631b6156e37b
  - logs/cost-runs/cost-obtain-completed-023.log sha256=0ac0b9bb61405021c69c8861cd8cfbcad675fa7ec4b6beae45bdd54716116f4a
  - logs/cost-runs/cost-obtain-completed-024.log sha256=fb6919c7b7556f777a3c21684505f1c96770163de78e0b23e186961bc16bde3a
  - logs/cost-runs/cost-obtain-completed-025.log sha256=2965730822b4c7abb98a64cb0fd6edb81dcc095e49ebb5016d37d8e4b1fddf55
  - logs/cost-runs/cost-obtain-completed-026.log sha256=755867ad1aef6fd3fe7b0bea456aea1e559fcab8be1f434d9b86aa8ce6be328c
  - logs/cost-runs/cost-obtain-completed-027.log sha256=16954c8b707ec1f0ab4007bee45af4870b03bae32a4697a6a6ddcc5bea3b26b2
  - logs/cost-runs/cost-obtain-completed-028.log sha256=8b6d9c7b17298e006afeca452940442ccd3d3cc59c38565b9a1a97f86bc2c86f
  - logs/cost-runs/cost-obtain-completed-029.log sha256=239267638ac0da1fd13ca4de6167754c0b34573b94ea443ae1017576a7276cb3
  - logs/cost-runs/cost-obtain-completed-030.log sha256=c4826c1444b6a339cd7b3489699c5a9b36a810c4b9073bf6c0c74557e5c3ef40
  - logs/cost-runs/cost-obtain-completed-031.log sha256=cf5b50d3ddbf6cee22e6b9070dc7793ba137d49f4c3b3a8b6e267c71ed6a1c63
  - logs/cost-runs/cost-obtain-completed-032.log sha256=ca536d400b20a8db0757a513bc93ceea18831cf2dfbc8b89da1e605f0f73970d
  - logs/cost-runs/cost-obtain-completed-033.log sha256=e2813616705983205030a158a31862a63a906cbf41a0d9f6cc2580f695911d38
  - logs/cost-runs/cost-obtain-completed-034.log sha256=c4ff309a38af9808211e32a92d41db85b6419a67816064c17eb8ad4d2a548c14
  - logs/cost-runs/cost-obtain-completed-035.log sha256=c41fc3631fbb6592879907cbbaa1cc4e99ca06d28d01690bd30b33a93fb46500
  - logs/cost-runs/cost-obtain-completed-036.log sha256=a122e30e09e772f6082b85e2fe8eccc27f6ddd8bd87ad678ca4b6e9d9da6e559
  - logs/cost-runs/cost-obtain-completed-037.log sha256=02f5e5ef3960322a978e0c3d555b1707cccfb3bd2de6afff34fab1bcdf9e6646
  - logs/cost-runs/cost-obtain-completed-038.log sha256=6835f36ca62ff05278ae7d2d377da9160f6e9b7e09c8c6a3602fdf22c37555b7
  - logs/cost-runs/cost-obtain-completed-039.log sha256=9aa2e6666da83a430f7d410197da1a029396b1b8646d7bc0ecd14919b288f76b
  - logs/cost-runs/cost-obtain-completed-040.log sha256=a595bfd40cf76ede912c135d9b323953bf5fa80eb682493fc631a9e8aac7d4fa
  - logs/cost-runs/cost-obtain-completed-041.log sha256=b82b6789852d48a3e3b930a0d6243183e7b276f1bfaae04c7369b3e1d0d38700
  - logs/cost-runs/cost-obtain-completed-042.log sha256=6437e60570d2330c8069aa986235bd96ceda9045a6d189aec3e1c5ebfb5c288d
  - logs/cost-runs/cost-obtain-completed-043.log sha256=daaec741ceca14bc63ca34ed3aec4f95708165e71fff48f810c273a0064ea66f
  - logs/cost-runs/cost-obtain-completed-044.log sha256=9f8af2f7a9609a9d4c58158fc7d3f52d989313f9cd3a2280e37345cabf2e31e6
  - logs/cost-runs/cost-obtain-completed-045.log sha256=263e9890725f4552f43abbf2aa5417506c228ad7f1952ad00abe35b199ffb055
  - logs/cost-runs/cost-obtain-completed-046.log sha256=bc5b727cbb1436227144e8a2d6438721062472b1b337cf7117a04a9901d1c1c7
  - logs/cost-runs/cost-obtain-completed-047.log sha256=6ea87a382d547ec52a87517f0dc301d50de98b613f980457712d4b3f36907bc4
  - logs/cost-runs/cost-obtain-completed-048.log sha256=082b6ecfea50a447379d4b31caf224e495400340ea40c355fa7f680dd606e352
  - logs/cost-runs/cost-obtain-completed-049.log sha256=d3a097b9e88521451c52d4815c665a0a6d41a2376259e3080966fcd6732761c0
  - logs/cost-runs/cost-obtain-completed-050.log sha256=50d192c53c0f441c5bbe072d698e71211da0fe2fc36f3cafe1b169af5f67df2d
  - logs/cost-runs/cost-obtain-completed-051.log sha256=e26b1cf8d05d1c57fa26499cd0045476c8cbeb3c6408588514d62589f9c5e005
  - logs/cost-runs/cost-obtain-completed-052.log sha256=5165273b204959ae792f2f99ab91ff0663147710d2ec90f6243068cad7cb6620
  - logs/cost-runs/cost-obtain-completed-053.log sha256=e564fd760eb55398978ac4cab3d9d5d09abf4c111a6df926956c587f9040fc51
  - logs/cost-runs/cost-obtain-completed-054.log sha256=27bc15515cc9a1a4e8aa7243f8c89803a38cc48224ec73175f55309bc4ba68b9
  - logs/cost-runs/cost-obtain-completed-055.log sha256=650aafcd5cf1a4f4f009d00492213e1846dae630cc360fc9ebc871f8f913ceb1
  - logs/cost-runs/cost-obtain-completed-056.log sha256=e08e690726552aa1248ab5cc291554de9195afbc504cd3a7c21aab868fe3d64a
  - logs/cost-runs/cost-obtain-completed-057.log sha256=cb4bb7aafe02153dea69b0ac0ab19ad8a003cb6a73c55bf47f12ef6ffe7a2113
  - logs/cost-runs/cost-obtain-completed-058.log sha256=49cd803da6db94164c1304e74b66b6b8dba51b207cc5ecdbc74fcde4cf730c82
  - logs/cost-runs/cost-obtain-completed-059.log sha256=7e8e8e63ef235854c6a3a8729a00d79a3de87247bc3a83292168c042bf7d73d6
  - logs/cost-runs/cost-obtain-completed-060.log sha256=b07dc7ad3506a40cd654d64c4f302e6aea822f40eaec06215674571849249949
  - logs/cost-runs/cost-obtain-completed-061.log sha256=d8c45566e3950b31eb62dfe805b26c5a4a44d376294e000160846ea3fb8ae2c4
  - logs/cost-runs/cost-obtain-completed-062.log sha256=ae80ddfde440ac2417d5867c172d0e69ae7ec41271790f01aa83d5f7ff0052c6
  - logs/cost-runs/cost-obtain-completed-063.log sha256=1b859311bc10649bc123c5f53b102bc26699e439950e2128dadfc5674dff43c6
  - logs/cost-runs/cost-obtain-completed-064.log sha256=ecec30f7851915d2c4141810d970026e83b12e9e12988f9c49fadc4f03bc91d4
  - logs/cost-runs/cost-obtain-completed-065.log sha256=c8a7722f38b5124b8af661b4c078cabed6fd6fcf4486abc2d9d5c23111232044
  - logs/cost-runs/cost-obtain-completed-066.log sha256=f4cf0797daeda075777fdd29b5e7452974f41fd4ff29d99bb322ecce12bc195b
  - logs/cost-runs/cost-obtain-completed-067.log sha256=ad48d811e2f6ef975ff96f1e2b8eeb5442b2b84c2b8fba2a99d287e056049575
  - logs/cost-runs/cost-obtain-completed-068.log sha256=afad8e1a3338a49e9edee81b91d3e5fa08bdf06e054733ce78025fc9d7ff368a
  - logs/cost-runs/cost-obtain-completed-069.log sha256=d4ded3b4a7dbf7a4d61b333471c8bd262250f7c3d6a2e6aa7d78e1cd5699de40
  - logs/cost-runs/cost-obtain-completed-070.log sha256=6eda2d6a3888723c38a26747966d42138b6ae273ce5dfb4466b88225e174b426
  - logs/cost-runs/cost-obtain-completed-071.log sha256=4a573a41bbed64db4140966656fe497f4523b8ecb7ebcbe1fce964c12c75e508
  - logs/cost-runs/cost-obtain-completed-072.log sha256=ddb1e31098038b41864ba343d2ea050a9a1d661f9a7fde145ec3a2055425a838
  - logs/cost-runs/cost-obtain-completed-073.log sha256=cdd0fde22a71499d24d9c863983172fe560b41c3d5cb0bb0c104c2a619b6fdfa
  - logs/cost-runs/cost-obtain-completed-074.log sha256=3c93fcb2f6088cb10355a92a3315de970a49109d030a01fa50cf15522dcbde73
  - logs/cost-runs/cost-obtain-completed-075.log sha256=1803af2020417885644fbe55e1c8a943327d4cbfe61b3b46e52a07fbbbd3aac8
  - logs/cost-runs/cost-obtain-completed-076.log sha256=c9320370fa1042416efd3c27762d091a6d9e24cdb65ead0d9068af0f6b6ce0dc
  - logs/cost-runs/cost-obtain-completed-077.log sha256=32a53a068bba215638867617810991af1cee3a08b8d00b3c8d8653d0f72fe2b7
  - logs/cost-runs/cost-obtain-completed-078.log sha256=9077e271ecc747635e58f5c3a912ef6557308a7f95028b96101988f658bb0c50
  - logs/cost-runs/cost-obtain-completed-079.log sha256=2c0b78a7c4f3fe0f6afefbead30db7252db37c7497ec06bd5c0740211e2396a5
  - logs/cost-runs/cost-obtain-completed-080.log sha256=dac26e77161cb269d8a30d0859b289081d3b90395a2f17e0e36399efef8f20db
  - logs/cost-runs/cost-obtain-completed-081.log sha256=89b4f0196f55246133190ba2725b28cf3ec4a2febdc77b091f177d1e4e98b8e6
  - logs/cost-runs/cost-obtain-completed-082.log sha256=91035a4dc3d088b7f7cc955a1463eefccf9f004d512cc99548bf24ed53c125d7
  - logs/cost-runs/cost-obtain-completed-083.log sha256=34d0b3c8401b0b19f18e765d7c9a3d2fa52339dc954e2a9df8d6f8ad4cb00721
  - logs/cost-runs/cost-obtain-completed-084.log sha256=3e45a825f9d039098674097a018a8db274ed23452f768a83fe6474101f41b7c8
  - logs/cost-runs/cost-obtain-completed-085.log sha256=e81d3f333015ce655c1bee88dd766cc4c845bf97c8741da5284dd84c9379643c
  - logs/cost-runs/cost-obtain-completed-086.log sha256=a40092c2ec898f20a4caa42d36d40ed5e12c4849f5ed701dd0cc0e2dce5deb85
  - logs/cost-runs/cost-obtain-completed-087.log sha256=48537628e406a08436d6d15e6e986948a60ab54aa41e74bc722863930c210fa4
  - logs/cost-runs/cost-obtain-completed-088.log sha256=1c444429bba5aa9c9c90ee39d234e7e8b718ceb216c5b343035c524cddf93f78
  - logs/cost-runs/cost-obtain-completed-089.log sha256=b71f18dbed70eb5402c6152a1ecca6fb6449c6a0daf89d61c9ba1d0d5ef2a41e
  - logs/cost-runs/cost-obtain-completed-090.log sha256=dddc60c56d7bd49404e14a029768e324d23784d9b0a6851cd9b51f5bab26e2ea
  - logs/cost-runs/cost-obtain-completed-091.log sha256=c9b85d15a870f86193d0e66d79cdae0f56a7a590371e91baed97fa0aef472138
  - logs/cost-runs/cost-obtain-completed-092.log sha256=f25943ee9bc68e7237783e8e455407e2d236cfe2e2269b22834e83874fc8c9ec
  - logs/cost-runs/cost-obtain-completed-093.log sha256=8a87f9e22cfb48b54e7c92c21a5c487dd62a15535eb47f3247402337c30739fe
  - logs/cost-runs/cost-obtain-completed-094.log sha256=b0cadcee032c61df822a68fb80f94098cc6916e905c0be983f0ee44f33063dcd
  - logs/cost-runs/cost-obtain-completed-095.log sha256=f190cfed6fc57806817eb6173551663f60c7830add90f79231b5ebed16631ab7
  - logs/cost-runs/cost-obtain-completed-096.log sha256=1c77e82c6a574eced36c09fa417111d1dc497d66a6e030adf96bc1804916c927
  - logs/cost-runs/cost-obtain-completed-097.log sha256=a8dd32d53ea54c37c565d426d7645118c89e8f0b47cb32a40298433625fd457c
  - logs/cost-runs/cost-obtain-completed-098.log sha256=29b5588b1489facf23619eef8c8cfcae1c96d1fedea4783e930995a2846fa761
  - logs/cost-runs/cost-obtain-completed-099.log sha256=3f28c76e096e1b0246757df60bc3cef3c45b529484f1dabc2b6c9787b1f1b10c
  - logs/cost-runs/cost-obtain-completed-100.log sha256=f446983e1688c2f2e16937822ca14d8a5abb55bc7b206e1c4f9317179ef63b51
  - logs/cost-runs/cost-obtain-completed-101.log sha256=ca5b924337cf3cf2619dc399ee995c1a15ab82b4dba3484d1134926331de537d
  - logs/cost-runs/cost-obtain-completed-102.log sha256=f09cddb69c808b62cd7f9929cdd13de85e7123614954092b852fb6da9c38c4b4
  - logs/cost-runs/cost-obtain-completed-103.log sha256=3939da883c88cff1b77288b9b493969200eb26bd44265d9da52b85982e932b18
  - logs/cost-runs/cost-obtain-completed-104.log sha256=17248d1fc43b5e7e8630f11cec49bf62b76e85cd54f0a8e9b192fa82d324f0b3
  - logs/cost-runs/cost-obtain-completed-105.log sha256=0cf24bfbed9975a7fda343aabef480a3f7535c47f87f84c6cbe092d0c8ddb3c4
  - logs/cost-runs/cost-obtain-completed-106.log sha256=930d2b52529508da5944a362d772a6daa200f828cacf7176a332281430edad7c
  - logs/cost-runs/cost-obtain-completed-107.log sha256=881fb514310c8719ab7f40b15f228a0a4bc21cca70965e7f600f32e5e5389771
  - logs/cost-runs/cost-obtain-completed-108.log sha256=ba9b5642869a53a376056f109f58d300487c0625bf842442c100efba8abca287
  - logs/cost-runs/cost-obtain-completed-109.log sha256=d2d4f35866a0309d00e555cf3d3cea8d5e00834c0ec6f733ec8d28024df81262
  - logs/cost-runs/cost-obtain-completed-110.log sha256=fb86f0f43839719b01cfcadb286b8bbe06abe8cf72b344ae119e61da1e5790ad
  - logs/cost-runs/cost-obtain-completed-111.log sha256=2fd456910809e307ba0aacdcb14f384fedadf44bf833eeb6ae57837212102c0f
  - logs/cost-runs/cost-obtain-completed-112.log sha256=79fadb2d66f1fba66adbaa9792475d579970e4b6ed413579fb34092cac6cae25
  - logs/cost-runs/cost-obtain-completed-113.log sha256=0ea12031f05adf8554a6eb5f6dceefc7ca8acf482cb8aa218198f4a039e584da
  - logs/cost-runs/cost-obtain-completed-114.log sha256=2d04fae2bf0dadd481ec686126cd3f03b19415148a53178ce13cde2ee97f849f
  - logs/cost-runs/cost-obtain-completed-115.log sha256=ce6dd4b8832cfe729f51d59cd05f68d254a6922287952fa6508d8be92f018375
  - logs/cost-runs/cost-obtain-completed-116.log sha256=e752167cc42db797e6c72faf501c34e3f8254cea9a6b7801665bca1a420bc6eb
  - logs/cost-runs/cost-obtain-completed-117.log sha256=b4922289001dcd8a58c4a06bcb5c185d22bd945572697ae01777eb3e83c82447
  - logs/cost-runs/cost-obtain-completed-118.log sha256=ec4a7a944df82abf0c25d5945bec4ebf65be291e819f2c372120f8c6ffd97293
  - logs/cost-runs/cost-obtain-completed-119.log sha256=7ec6b9fb40018ef8255af447b3555258d03d3398855f190aa0e8084fa05dcc9a
  - logs/cost-runs/cost-obtain-completed-120.log sha256=c9b9ea196ccd2a8a2f4811cd3e5d0f83cc57195f49ee8d863b635a5297b5ebc9
  - logs/cost-runs/cost-obtain-completed-121.log sha256=66d653f1ae2b9f3e9174c52e99e7d35446082509049591994cccf32bac3cb418
  - logs/cost-runs/cost-obtain-completed-122.log sha256=ed639c3de05373410dc22ec17f8247febecdeddf97e2f49091077c7a963ddd3d
  - logs/cost-runs/cost-obtain-completed-123.log sha256=87d5d4401b3723a21c8536107eac1d1f17a501520690b7f3375fe7573c21a6ae
  - logs/cost-runs/cost-obtain-completed-124.log sha256=2f760baf758ce02db4df02f0d53f96868dbdb4aa8deee09dda6636a23739a580
  - logs/cost-runs/cost-obtain-completed-125.log sha256=046d7518acf462c6cec3daaad2e00600a6a4fd022dc963c4315bb306fc750103
  - logs/cost-runs/cost-obtain-completed-126.log sha256=5b853e7712dfbe0a24f305f1618047a45c38857a77efdc1a2b6eef7366b9439d
  - logs/cost-runs/cost-obtain-completed-127.log sha256=10ad2cd32f88142000283ba7681f59f02c09ae2eb5a1c6a42a991cdcbbe4912d
  - logs/cost-runs/cost-obtain-completed-128.log sha256=f241843d3d82e47c4781dd9bb30ec8d67942701d5beb0b38201ac32c77292e45
  - logs/cost-runs/cost-obtain-completed-129.log sha256=4b34672c0128be85c9725baaaf014738c806783345fcb432fd3db3d481861efd
  - logs/cost-runs/cost-obtain-completed-130.log sha256=5ffc98e2d96355f0d20a4be564e54567ef4295ddaadd9ee8ea36b98d882e5a72
  - logs/cost-runs/cost-obtain-completed-131.log sha256=e076073d392ed0d05cc33d54da4d563bad6a0a53eda25515a4de66c90d885265
  - logs/cost-runs/cost-obtain-completed-132.log sha256=729e209bb6d8bce44eaa30824fe83aeea56f3cd02b501187fc5ec00c9e2c9477
  - logs/cost-runs/cost-obtain-completed-133.log sha256=a84dd58a1d78458235894b3d04eaa7c5d2b7b953c49490c77700c4bb57e8bf2b
  - logs/cost-runs/cost-obtain-completed-134.log sha256=775f706c4ca25b83c996a3a4a90f4c2d971197548f89bfa338c481b02c699c7a
  - logs/cost-runs/cost-obtain-completed-135.log sha256=d25c776a442aaed312998a48e69c89eb1a5ed954949b76f1887f8123c1bf755b
  - logs/cost-runs/cost-obtain-completed-136.log sha256=5aca03e153cc07699266baef6a3838b502de9788e2666137c4fbd02ea8b2ee28
  - logs/cost-runs/cost-obtain-completed-137.log sha256=69e8bf7c62b7aeb3c14ec576e14138d0ccbdd82d11d5758384c97b601028f9e9
  - logs/cost-runs/cost-obtain-completed-138.log sha256=f17205f354cd8ead4be886676b48626523dd2b7be67cbe4ebca6863d587fb361
  - logs/cost-runs/cost-obtain-completed-139.log sha256=a8bd45eccb41acdc55ca7264b4759243aa7170cc43c604ed313969494737ce2d
  - logs/cost-runs/cost-obtain-completed-140.log sha256=8b26a612ad35406a8c48c395e2b7028abb6595c986c8d8a3d84400c0c70ca8fb
  - logs/cost-runs/cost-obtain-completed-141.log sha256=c2c554ccd22b2427975529d2c9ce35c311e0141819a64e468f08d8e63517f10c
  - logs/cost-runs/cost-obtain-completed-142.log sha256=8db6bd6041eef6c35718acf9c05db5116dcda88a235c7bc18ea8d18719169186
  - logs/cost-runs/cost-obtain-completed-143.log sha256=36f90b967abd1e4df29af92c84f60e905630d14e8231e0daba92d318dddbdc40
  - logs/cost-runs/cost-obtain-completed-144.log sha256=f1fe195fcb385407dc0ff10e87980df0219d62c4d0c6fec844d979d9965cd880
  - logs/cost-runs/cost-obtain-completed-145.log sha256=af60482d7819c7ed76b9ef5fd30c87cab6cf688858647114ff62f7e03863f425
  - logs/cost-runs/cost-obtain-completed-146.log sha256=82c2108bce0f0e4b1994df7f74a98a9462185d1b8ba3c3682cbf0d803a973f47
  - logs/cost-runs/cost-obtain-completed-147.log sha256=1c263ab575b7f81e2f35d5f69c5143cf7568a2bcf55ff97c8a3cba15906ed8c8
  - logs/cost-runs/cost-obtain-completed-148.log sha256=37b4a2996b99c13eef2285653d0d1aea5ad587c3b301bfa169ba8e13b92fc1e0
  - logs/cost-runs/cost-obtain-completed-149.log sha256=485e8f91b2875479726022fc5b8e6e856e3d377b779993f8606263f06f2e8f8c
  - logs/cost-runs/cost-obtain-completed-150.log sha256=a3a893fe2e7d142138b783243cb8e80dc279adaf33c602e7d1e509924ea3e100
  - logs/cost-runs/cost-obtain-completed-151.log sha256=acf76194ce2789d3323709ba6b4ff067d1fb8c10e0a8ca9476461e8071b64c8c
  - logs/cost-runs/cost-obtain-completed-152.log sha256=5d7fd178a29f16d74be8a98d783b1071e263dc53c571b3d9bbf3b27bf18869ee
  - logs/cost-runs/cost-obtain-completed-153.log sha256=33ef1591c7f8f2c063146e8b48e193c4d928271e74bd6ee48de1b4e95c78c7ca
  - logs/cost-runs/cost-obtain-completed-154.log sha256=47ed887e216c2afe536b72fca9ba12fd30e14d0dab95527d2a90e8bc43026122
  - logs/cost-runs/cost-obtain-completed-155.log sha256=475c5749c0b0af77200175e179d0aa0d2d7024154804ef57d01dd38c29de62c4
  - logs/cost-runs/cost-obtain-completed-156.log sha256=e515ac7b2a0f738b7cd332ed6c2bbc069524634776b31174a75c5efffb0bfd6e
  - logs/cost-runs/cost-obtain-completed-157.log sha256=29a49439736ed11b0ff7ea60da03b74ae6fc0a033ca5c3bdde4fbc744fa16a5b
  - logs/cost-runs/cost-obtain-completed-158.log sha256=1b4904e6dce701e46c661f3370da9770713f0f8b41833203337d9c3c682803e3
  - logs/cost-runs/cost-obtain-completed-159.log sha256=4921e45107b4a31b0c028d500fbd3b94e53b843dbba7b060a2fac24564f372c1
  - logs/cost-runs/cost-obtain-completed-160.log sha256=f843266aaea66f31c2202fcaa03b581e71a779520cf6449ed371efe51ff026c4
  - logs/cost-runs/cost-obtain-completed-161.log sha256=648c0a4cabe155ffa02a0e1e408addd9f83df2ec312a1c21362b017b2c3692fe
  - logs/cost-runs/cost-obtain-completed-162.log sha256=cdbb6a29ddcb02b41227ae6873903273314f456b0bc8e0c59933f95ad7defd3f
  - logs/cost-runs/cost-obtain-completed-163.log sha256=73c0642cc2778b938c3e8b81cc81e3b1811656415c726900025ea033ec64d7e5
  - logs/cost-runs/cost-obtain-completed-164.log sha256=16882c15f0d3f442a9fe8af7d03422aed92bdcd64f9d91de9a9fc7046000bf8b
  - logs/cost-runs/cost-obtain-completed-165.log sha256=3e1af83336623fe3a8375ab802b964144177ed2af01c60fa8feb634ddeb5daee
  - logs/cost-runs/cost-obtain-completed-166.log sha256=0da39a85f5ccd315fc158451ec5c2921ad3682d904bba71ae7965b59734d5877
  - logs/cost-runs/cost-obtain-completed-167.log sha256=b73a998852f5ac9f1e53b753276061214bd996ba352931b5cb689a6bba340570
  - logs/cost-runs/cost-obtain-completed-168.log sha256=28f1228860e55b824fd717559d0432177f2fca755252daebebc7ac518daf007c
  - logs/cost-runs/cost-obtain-completed-169.log sha256=e5d91e5bed59d3389976c52ea188371f3769f7317cd276e6806d4b693074dcb8
  - logs/cost-runs/cost-obtain-completed-170.log sha256=c3e2b427d863496577759bb554556be5d48ee136596a2c63647209a8219e0edb
  - logs/cost-runs/cost-obtain-completed-171.log sha256=fea7e70b83d971ed39dabb12d2bb72587385603bdd5e1e176687950889fed9a7
  - logs/cost-runs/cost-obtain-completed-172.log sha256=5e13eaf15f3c42cbe75595beec799fc1f7d67b52cdbea0a1273cef07249b9f4e
  - logs/cost-runs/cost-obtain-completed-173.log sha256=f7ed1f4e62e88ca7460263471ea4b135a52df14a0d90c08d714e36867907b44b
  - logs/cost-runs/cost-obtain-completed-174.log sha256=787f6dd797bb8eb15727fcd164fad002b6bac3e7f791ded10c29da3e82197088
  - logs/cost-runs/cost-obtain-completed-175.log sha256=9ce2cf642bdccfb696dded21ae50ffe10435307796795ef4d71010d8644b7a2b
  - logs/cost-runs/cost-obtain-completed-176.log sha256=99a412081df0faed093ca25861f85234ab2f2d89ad7f16076cca5072ad568eed
  - logs/cost-runs/cost-obtain-completed-177.log sha256=8be88972b79028e4598dcd5bdd53a975e20b805408c1d1523edfc7529b4ea3db
  - logs/cost-runs/cost-obtain-completed-178.log sha256=018973ca11c82e7c2aee54f8e7c7af825540afd2aa1b8c6091e6d68f5076c636
  - logs/cost-runs/cost-obtain-completed-179.log sha256=734b50d74dad12541381e9460449ed330a9b5288f6f4a2f1eda2723d43d87c57
  - logs/cost-runs/cost-obtain-completed-180.log sha256=29fa395fb3f4bd5ccd554977348292b498c2b23acb3858d407ada9c2fb67a0f1
  - logs/cost-runs/cost-obtain-completed-181.log sha256=b7cbb9290d48f4d31cccd33741aa2b8f24a6075d6193d8a3455addf81a00a872
  - logs/cost-runs/cost-obtain-completed-182.log sha256=43848f597b87d685036bdf5cfe33b5ba9d8d497465adb1b96d6569a5c5147fe9
  - logs/cost-runs/cost-obtain-completed-183.log sha256=51c0ee7897a31cb34eea100a071e72dee7f8e6e9a47b52ac41749a3682f6690a
  - logs/cost-runs/cost-obtain-completed-184.log sha256=23ab9a5b18336b8b28ac832be4478f85aca5348844b07ee38adf82da9b9b3bb1
  - logs/cost-runs/cost-obtain-completed-185.log sha256=fec1d4300310baa5caec55d34acd6813cc4e6bf899f122f27f008b67ee3ff0ca
  - logs/cost-runs/cost-obtain-completed-186.log sha256=b038a57bd50c1216c45838948c0bfd29abaf3f1ef304e2818b8b4349e85c9b75
  - logs/cost-runs/cost-obtain-completed-187.log sha256=b6126419bf071faeebd1f747c72555af795650c4c6b60f02c05f2bfa08c45710
  - logs/cost-runs/cost-obtain-completed-188.log sha256=7d3131292f09ad3c31b904ed31aec088d69b62f73b44ad5bb2cd829a0a5a39bb
  - logs/cost-runs/cost-obtain-completed-189.log sha256=9615418221a346dc55f0d3e6ec3ea31774c45283375f051619dedb51fe0cca22
  - logs/cost-runs/cost-obtain-completed-190.log sha256=38c79e95bdbb9c60237dc367bfa201a25a40a9a4aa4773e0c4e8b6ad734926fa
  - logs/cost-runs/cost-obtain-completed-191.log sha256=e8f2f778c8959a37b06a8534faeacd1efa9e59266133c0577a2ac893bb39c862
  - logs/cost-runs/cost-obtain-completed-192.log sha256=c74ad823dd794a59be36507b77c3f99da79c5199885dc1a531191c3d43072614
  - logs/cost-runs/cost-obtain-completed-193.log sha256=f05662bc833c50d9813bbf2f5f17282bff4ee333592dc9e6e1bc6fdb8bfd37e2
  - logs/cost-runs/cost-obtain-completed-194.log sha256=17aeeee98026026f567660c1a10a6f4a2ae412f8aa8c0428e7b9472466978fd6
  - logs/cost-runs/cost-obtain-completed-195.log sha256=82d30263d63d98cf50834d2b662c7fb5de8a72fa9b267b10879b0edf418c5f7d
  - logs/cost-runs/cost-obtain-completed-196.log sha256=bf718c3dd7c4273b2b8eb9394da77f616adf2bac12f074e5d548a6c6bb22b375
  - logs/cost-runs/cost-obtain-completed-197.log sha256=4771ad4eaabafed727ec976b1f26ef4c2361b517a9da08d448c2f82e0df3b5b5
  - logs/cost-runs/cost-obtain-completed-198.log sha256=2ca526942d66fd852ab3f2372116afefb49f2fd33e6fbb9ac36c2b60e82b4721
  - logs/cost-runs/cost-obtain-completed-199.log sha256=e5663a4efff35a91ebb07f79adae880e5611356585e2e8e08b5a27ecb56d9a52
  - logs/cost-runs/cost-obtain-pending-000.log sha256=f96158d3f090ebdbc138cb553c719d0b2ebc8d95fea20f266b769c37981cfd1e
  - logs/cost-runs/cost-obtain-pending-001.log sha256=6c44a42e82a7858a107ef1d8b4a6283fb433baea352f35bf9313dede051ec595
  - logs/cost-runs/cost-obtain-pending-002.log sha256=68dc39a7de7ff126974121b99c872badc95e10bd282287a37d390a26f34ecf01
  - logs/cost-runs/cost-obtain-pending-003.log sha256=632341c7f264439a81741c19afb189d8ccbd547802ef0a0e7fb5254f2f911fec
  - logs/cost-runs/cost-obtain-pending-004.log sha256=c0702c0f16ca9263df2e7848bf50318bbcdc5a4c99a710ba2fa016ab20006875
  - logs/cost-runs/cost-obtain-pending-005.log sha256=21632fd98dfe9f822bad240abb9bb963a59fa54549b299d92f8a194ba0e50ac1
  - logs/cost-runs/cost-obtain-pending-006.log sha256=341ebd367ca3a33c51542630e2123ba4699712104e56c8d7563dd6dfda96060c
  - logs/cost-runs/cost-obtain-pending-007.log sha256=e222855d9628cc92243ac37ed29aaea4ebbfd359642d732f4ae8e7f58f8ac22a
  - logs/cost-runs/cost-obtain-pending-008.log sha256=01ad9cc843e648a168f3b026fbc4bd8ae8988d4e5f7f4d67a170bdde11875c49
  - logs/cost-runs/cost-obtain-pending-009.log sha256=d882e9440152b75b769670a1efe99b51f11fd68ec78e73998ea9aaa44d51ee89
  - logs/cost-runs/cost-obtain-pending-010.log sha256=636fd6006333f70ad0cde61896baf8fd0ebe5b7dfec30068ce0d3ae83b86b1d0
  - logs/cost-runs/cost-obtain-pending-011.log sha256=b9d9f0278df517974bdd827787f5b785bf54b7aa2042e7cf8959b80485396ee6
  - logs/cost-runs/cost-obtain-pending-012.log sha256=999f5b7a815335077dedf53529f5e8f66265652d4327b0b33f3f7aecc1d00269
  - logs/cost-runs/cost-obtain-pending-013.log sha256=e35462314e6976b7d26450bc057bcc50f7f4d35a58e873c024d38ae3ddac134f
  - logs/cost-runs/cost-obtain-pending-014.log sha256=06ae0fee2a6bc2585f0608489b02cbff5e4335940c68ab21d01ed85c429fa475
  - logs/cost-runs/cost-obtain-pending-015.log sha256=dfca1186c1d276f3491d2a802ccae04a0c8ac0d58183cb4c399b7e089a9804ca
  - logs/cost-runs/cost-obtain-pending-016.log sha256=3f50f70197b10d5e613fdea16b97354ceec7c555f0e7faacb9cc345072d08fce
  - logs/cost-runs/cost-obtain-pending-017.log sha256=3708eee23c287e726cc71a7ca583d578916d7a031900829de34aa1af6ff53bc5
  - logs/cost-runs/cost-obtain-pending-018.log sha256=8d432a04984653de5194929f3232d2fa05a869a3553d500b10634f028366b12b
  - logs/cost-runs/cost-obtain-pending-019.log sha256=bd293cfe5088fd3bbb846a2fe9b75605b76505d2274a35e70e63568983c9df87
  - logs/cost-runs/cost-obtain-pending-020.log sha256=86d34af32f1fa959c3a2419b5261620f63d869824372ecccdbafc915cb7b63e9
  - logs/cost-runs/cost-obtain-pending-021.log sha256=7f2fe4c4947e633a4fb45a88e57ffc560a49e091171da9c3f1a3acdcd0a5ac72
  - logs/cost-runs/cost-obtain-pending-022.log sha256=9a77e2c986d638944b5ac6955cc1f5e614fdda58abc428d40f056361ffc754dc
  - logs/cost-runs/cost-obtain-pending-023.log sha256=7223186996542c640da52f731b09838453215ed45535aaec46780c25d02f7673
  - logs/cost-runs/cost-obtain-pending-024.log sha256=937c3fd89f5f33e589299a0cf5edfdd97f837098cc38cef68e6751ccf0a4dbb5
  - logs/cost-runs/cost-obtain-pending-025.log sha256=c21e70cd9476b4c41bab5c13f811b2235dc193de29462acabaa96748f2190a9e
  - logs/cost-runs/cost-obtain-pending-026.log sha256=86961ac7d138675e247c6982e24ece702c1e704cb62fb89d4920f2a852cf3a46
  - logs/cost-runs/cost-obtain-pending-027.log sha256=c47278b5dcc9e0d3d035c094d26bfe57ed8a03daf0f6692a28a5beee1134f8ad
  - logs/cost-runs/cost-obtain-pending-028.log sha256=c7668707c7b8f91443ae44c96f30c0220d84e6e5a2b7455f7942bcd4da23b759
  - logs/cost-runs/cost-obtain-pending-029.log sha256=c74de67921c79fb289f2bb414f5ff734d20fce6357f10d9bb833463087eb0d57
  - logs/cost-runs/cost-obtain-pending-030.log sha256=9a191171c601c0a936e0527bf8c015a1cdbad7926eacb1456ecec9d38717f4cb
  - logs/cost-runs/cost-obtain-pending-031.log sha256=37cac706e8e36ca9b7390b79c911273b19e7c439bb8f5fb71647333003c18fea
  - logs/cost-runs/cost-obtain-pending-032.log sha256=f1f8484ef2f97460f138deed8a9e5bca64930e7ad45d33237d6d7802bb68349a
  - logs/cost-runs/cost-obtain-pending-033.log sha256=6f54ba48937319f3cc868df3c0f1ca96fc70ec6f3f39935688233dcc329aa0e4
  - logs/cost-runs/cost-obtain-pending-034.log sha256=07ef28ecf9732684d98478b4f0a315c5a435aba416af15fee99627c3d986d0a7
  - logs/cost-runs/cost-obtain-pending-035.log sha256=721ef9939b939785b25d8ee775fe4029ee7122805382bc0e9094493ced25b9cd
  - logs/cost-runs/cost-obtain-pending-036.log sha256=ebf3b2e90cffd348bce31ddc059100f35834711bfb616799f82f54b14b923b99
  - logs/cost-runs/cost-obtain-pending-037.log sha256=4de4749f706d597e34ee2f5a8365b9859c915d6da4b92f7c995e2f2148b8e902
  - logs/cost-runs/cost-obtain-pending-038.log sha256=112d5eb1174d15e4b10d124988b7ae335415fe0222ff9e31a0b779ebd0cf8c35
  - logs/cost-runs/cost-obtain-pending-039.log sha256=3454376b93ddb3a0536cfef021cff19eb5390ffc442d663070ddf28abf9c1428
  - logs/cost-runs/cost-obtain-pending-040.log sha256=248dba885acda5587006b800c1aa5e362142701fc9d62eb270bffb8f2b174022
  - logs/cost-runs/cost-obtain-pending-041.log sha256=e34025de5342e3d1ff9aeb89da2438af767246977237d0bb48edf338e6a91a23
  - logs/cost-runs/cost-obtain-pending-042.log sha256=c24b2afc913a64e37e3bf70d214a53631941b0a1a30bfe7e6972933f8ea63ec2
  - logs/cost-runs/cost-obtain-pending-043.log sha256=eb03df737d5a0e1d3470c9e4af263abbcead0065757071af4a09d8521e6dc28d
  - logs/cost-runs/cost-obtain-pending-044.log sha256=b08bbddca2afa9e4180acbca69f83000b289abc42a2af333e3ceb0eea0f39a6f
  - logs/cost-runs/cost-obtain-pending-045.log sha256=bea32cb1a80526de29f99c1c5d57f4e120a41a52af71e86dd87e5e3fe26328c5
  - logs/cost-runs/cost-obtain-pending-046.log sha256=2b0fceb388f611566cd2bfdc640dd265199b8e405079183bae062303a0e7540b
  - logs/cost-runs/cost-obtain-pending-047.log sha256=533a296e00b03c4ea79ac16fa9405bc23a55445715393bebd431e40bc7c7e17a
  - logs/cost-runs/cost-obtain-pending-048.log sha256=b515ea36555354f26ee5f57c94d211480bc3579d0891a80101191d7fad6f5b9b
  - logs/cost-runs/cost-obtain-pending-049.log sha256=99bd40db005609382929d5212ebb8a37847f6259d77f72b301f0e078f94d1bc2
  - logs/cost-runs/cost-obtain-pending-050.log sha256=4ff115036f92165b68bac10dd3ba3adbcd08157473f77f96595055d67525c59f
  - logs/cost-runs/cost-obtain-pending-051.log sha256=707bba8c924b8b6e129da8bbf750093287de69f8b7f2856a8d16edf277489d18
  - logs/cost-runs/cost-obtain-pending-052.log sha256=cfc5f1cd06addd3cf08dace83b5f8d6381e05be4c7230eb2c498c45f25148d8c
  - logs/cost-runs/cost-obtain-pending-053.log sha256=938bdd692b37a39982f28ade534b4bb0d24d390c60153fbcc4d415d2ae0e9bf6
  - logs/cost-runs/cost-obtain-pending-054.log sha256=53d1676264f6c14fe088b099dbf6f9ae073dbeb73061557f3f8bc8bf258a44bd
  - logs/cost-runs/cost-obtain-pending-055.log sha256=38c0c72128cd1bed9cd56e129d35744ef142e0f22dfa126dcf6ac1c756421d08
  - logs/cost-runs/cost-obtain-pending-056.log sha256=2a32eed0556b9e4e03a18e4728c48802b1976223188718d90cf2d7660a35cf42
  - logs/cost-runs/cost-obtain-pending-057.log sha256=e7f5f45f05fc2ccf0ef669bcf25c24153ddb6c9c3c47cc6035c460df584f355f
  - logs/cost-runs/cost-obtain-pending-058.log sha256=ee7f1368176242ae2218906f0bd13298f2b2fe69c0b94d43793d68feed2c3339
  - logs/cost-runs/cost-obtain-pending-059.log sha256=601b8a26964b3caf5ab4e5c76cca9a359e560a3b9432926b1a9f9f61bc6362e8
  - logs/cost-runs/cost-obtain-pending-060.log sha256=3b3d8bd9281b41f3f8a20c83d3dffef79a7cd84cea4260b232c895c4ee2abfc7
  - logs/cost-runs/cost-obtain-pending-061.log sha256=8b0d50fdcee60d7ad1b54d5bbc03da16d915dc0deb44de44506dbd3a169f1a7b
  - logs/cost-runs/cost-obtain-pending-062.log sha256=d0509da75af947a347306dfea4d968d6a75bc063bea4ca5a4255745f79c00749
  - logs/cost-runs/cost-obtain-pending-063.log sha256=5131d8a1e4517be44a56d79616344752fe6d96719e77e9edf44ede49bd3ecbbc
  - logs/cost-runs/cost-obtain-pending-064.log sha256=30fa0db8b0cda2d5e31144f2680d0f69b50b509c89e9a9e5abb28268664c3b32
  - logs/cost-runs/cost-obtain-pending-065.log sha256=e18c90d911b35575938b2bc9c868cd445df116aeaa510afbd2c2d02cbb4d858d
  - logs/cost-runs/cost-obtain-pending-066.log sha256=448cd3c5e18d37b6fb86eee574bfe7582518b13f61ed07247bb90e074e4b3b0d
  - logs/cost-runs/cost-obtain-pending-067.log sha256=650182e5423de2afc501f3af5fd81b97357b5420f5cdc5f711a2fa9d52f6bf94
  - logs/cost-runs/cost-obtain-pending-068.log sha256=ff35e43950367a6545e800d310173dea1370c9dd2ceb037f72b019a4a3a97114
  - logs/cost-runs/cost-obtain-pending-069.log sha256=fa2bf054f834cac4b2e45f3927637d3bbd7f40eea657fda4ee3f37a4209404e5
  - logs/cost-runs/cost-obtain-pending-070.log sha256=ab9392f255c9adaebeca8432c067718efb3fa3a1fc62ef19f24ac8d6c1b70882
  - logs/cost-runs/cost-obtain-pending-071.log sha256=e90bb0d3a82860a2c78a3271b4d3bc5468230034885faeac1d7543978724f54c
  - logs/cost-runs/cost-obtain-pending-072.log sha256=ac659cdce2bbaccd65bb7ae2b12e866904206bcc81b35a51e9a95b45fdbbde21
  - logs/cost-runs/cost-obtain-pending-073.log sha256=98ed1d5d91e8e6f8ab06d1a59a88f457acb217dbf39c25bb60ffa9f0ddbb777b
  - logs/cost-runs/cost-obtain-pending-074.log sha256=c2a4b21021ef63b03759a649de661041681e6ac38a6b9f2e932c787460a2d006
  - logs/cost-runs/cost-obtain-pending-075.log sha256=e955505f5121248aabde239da24cc9bb434cb1a280353d7db601fdac2876a6a0
  - logs/cost-runs/cost-obtain-pending-076.log sha256=1b06350d4d5ec331ebfddb07ed2cc379555b5bef8b655640ddca7bc9cca218b9
  - logs/cost-runs/cost-obtain-pending-077.log sha256=58e35309e0c2358bd30420052a69014bc0c95aa76b1b43b2535774f9a74dfb75
  - logs/cost-runs/cost-obtain-pending-078.log sha256=2dc3a44bb067a9c14353ccc1489d5d98127b827ee4ac1e1b10d1a1641610a527
  - logs/cost-runs/cost-obtain-pending-079.log sha256=a504bbdb458a0dab2ad898567d68e724a221060c2cde54537b957046eeec5f32
  - logs/cost-runs/cost-obtain-pending-080.log sha256=5127ef93e9eaaf25b0b495201be049347fc82207c6cbe9c052bcc576d4e59de4
  - logs/cost-runs/cost-obtain-pending-081.log sha256=325d53437ee69f444ab43598886b4cabee6ebee653d08f7118a448b63cb0b8a7
  - logs/cost-runs/cost-obtain-pending-082.log sha256=3ddbe4015319230217cf49fd47477a4e00b6eef625e2b84eaf3880c09af50f68
  - logs/cost-runs/cost-obtain-pending-083.log sha256=0c577c5ef3ccecbdc9e20dffa6f2d9aa75822d562eeb4e76e6d5c873979707b8
  - logs/cost-runs/cost-obtain-pending-084.log sha256=66b428463af489d0557f435ce7ebb9def6ed89208f8ce4829331865d7cdd5d10
  - logs/cost-runs/cost-obtain-pending-085.log sha256=078677e27abda4014ebc3d7cd5246689bed35a7646b64ff3690ded8cbef96c26
  - logs/cost-runs/cost-obtain-pending-086.log sha256=84bb1f57733d564cf2111b813875f12d996fd30af08c1e601e7c370445c10954
  - logs/cost-runs/cost-obtain-pending-087.log sha256=175751263e5c5c3f1eb7f58eca52283aca761737fd55bf73fade198950f4a0f5
  - logs/cost-runs/cost-obtain-pending-088.log sha256=65afc496be6ae195b149b7b0afbfef8b42d994793d9d0e95ad51ef4946e6883a
  - logs/cost-runs/cost-obtain-pending-089.log sha256=65aec9fc730f277a6ffdcced9c368a39c2a18a987c004f7fe4994a929990ee64
  - logs/cost-runs/cost-obtain-pending-090.log sha256=b833bad955650189552d4b632145e02414f03054e621da01f5aaf47e3b557709
  - logs/cost-runs/cost-obtain-pending-091.log sha256=66380fc98ba878486ecfaf61ba1f9415212c73ea7fba17f68220aabfcd41e7ff
  - logs/cost-runs/cost-obtain-pending-092.log sha256=50e6f519d8b1d9f004d1ccaa660e43ce08f3cc0a9c32257f506d8de826bdebd7
  - logs/cost-runs/cost-obtain-pending-093.log sha256=cb4588326f2b90f32116bf4cb898ec767a434851d45bb71b477a11606ec9b615
  - logs/cost-runs/cost-obtain-pending-094.log sha256=39624fe38377c1cbc10914365ca74692514f1c72e4f49c0419693d25cdb42e3c
  - logs/cost-runs/cost-obtain-pending-095.log sha256=4ad400a8069ef042a1c1e40ab5b5b7b4363d50041461bd9f3218b6cb1221c6e7
  - logs/cost-runs/cost-obtain-pending-096.log sha256=18dfb2012b8855eee1800dff21977086392e05af85cc498cac50b0e654deba23
  - logs/cost-runs/cost-obtain-pending-097.log sha256=137f3b24e07941b6c9ce225348e669278e40f3ea675f7f9ec1f264c1f6d8f6e3
  - logs/cost-runs/cost-obtain-pending-098.log sha256=e0e271896f1f7dfb30d35d953982fdb4ba20ec973b4e1eb5106584e05d31854f
  - logs/cost-runs/cost-obtain-pending-099.log sha256=cd79bdec4b8c6f5283a672783d6f6795dadf91f92f6b3b4cda47978246eca489
  - logs/cost-runs/cost-obtain-pending-100.log sha256=715a608457744bdf4f673dc975089fa762043b7cbcb48c8f2eed01a23150e59a
  - logs/cost-runs/cost-obtain-pending-101.log sha256=a3fede031783ccfd252fc52c0df44e292390f7fb4a7c40d715ae24626d9fa51b
  - logs/cost-runs/cost-obtain-pending-102.log sha256=b2a4e5807691f10232cee9514d908629f7f1acaeb54d2b31b13d6e3d76062017
  - logs/cost-runs/cost-obtain-pending-103.log sha256=f8a4bfd87cc191bad6bc6ec7d6914f338ebf87058b7ae21a13c7f5059f527ed7
  - logs/cost-runs/cost-obtain-pending-104.log sha256=1cbd2fbf2d2fe3fe3f08133da8dc15ba6a89af0d8c270165e3be838caab3ca06
  - logs/cost-runs/cost-obtain-pending-105.log sha256=304d5c5de25edd71894d0fe01cb7daccf1922e1ad3e35244bdfb503703467f10
  - logs/cost-runs/cost-obtain-pending-106.log sha256=6be19e40be44abcebbd3ef9df958c647fc0b0ac269f55492fae76953079947d6
  - logs/cost-runs/cost-obtain-pending-107.log sha256=aef53fd6dfd42696db6c839facd938cd35365f8da03f6d1f2268c4f5f555fe25
  - logs/cost-runs/cost-obtain-pending-108.log sha256=baf454f819ac7001e8c4c288ec7aba2faae50b3ac66fa48d0ef42f4a31f0c344
  - logs/cost-runs/cost-obtain-pending-109.log sha256=3bfb08b65883aa60e0a53a0728dc84145036b122ae0b6ad04179bef44963a335
  - logs/cost-runs/cost-obtain-pending-110.log sha256=0b0965eb2de71537b7a4fb96de0d702bc0775f7ed3caf2bfcdb82552298b3cdc
  - logs/cost-runs/cost-obtain-pending-111.log sha256=ed219faac69a8eb33ff8f6bab8aca45bf096a1cc49f9b15f0ecdb88a0758fa41
  - logs/cost-runs/cost-obtain-pending-112.log sha256=f01a8589370735a24aaa24c44916eca1a78725b7cb252d6ae223ab9306863525
  - logs/cost-runs/cost-obtain-pending-113.log sha256=5ff8cac06eecffcd6d428bc901e336119925b269fd7c8821791a18e715f92bc2
  - logs/cost-runs/cost-obtain-pending-114.log sha256=c37edc1ecad1be85edc8dbe3a0ed0aa398748e28a8b40e762fdb310590c044fe
  - logs/cost-runs/cost-obtain-pending-115.log sha256=840093ca764da129fef49f9f6f7949d8754f27c4fb3afdf0915b84fb40f10b02
  - logs/cost-runs/cost-obtain-pending-116.log sha256=01902bc94218f45ce4ffcf504e08cc6897398dd547bfac88ab4080200284eca4
  - logs/cost-runs/cost-obtain-pending-117.log sha256=ebb56aaa9afc119ac6fb089d5dc92a16fdb61a268d97508fb1108f0dee119c37
  - logs/cost-runs/cost-obtain-pending-118.log sha256=4f0cc8eab363b4be90193fe4167fb2abee164fd133bcd8808b11c6f3fbcab2ff
  - logs/cost-runs/cost-obtain-pending-119.log sha256=7156e798ef42d058ce332aa24cc36e85a25974e6f6a8f4a74cd8c02855940dab
  - logs/cost-runs/cost-obtain-pending-120.log sha256=16dab09aa0a4a5e925b93766474249bac732c7dfdd8e3fd597b3d7030959f1a2
  - logs/cost-runs/cost-obtain-pending-121.log sha256=c5f55c9aa02ff430c5616ad0ffa1d653d095c6dcd636e0c6053be849570cbaf7
  - logs/cost-runs/cost-obtain-pending-122.log sha256=ce4c6a46d04fb456c2dd6a8cdc365d369df3b177202952a98f945c38cde7ed3b
  - logs/cost-runs/cost-obtain-pending-123.log sha256=9a7d3e79d7272ce3f83c3932020a44b069508281d0950920df7c00896d656ce6
  - logs/cost-runs/cost-obtain-pending-124.log sha256=6b455cdb05e73756c9a8267d821612a9c0a2d9acb6123dbf06fd48d5e227c006
  - logs/cost-runs/cost-obtain-pending-125.log sha256=42a217ac7605b5d8548a1a7eab6e2c0f2a6509fbcb744b5d46f43f1959732b49
  - logs/cost-runs/cost-obtain-pending-126.log sha256=19eee7766b9daa62a77d4648e721fb04ea710fc1e792a39d28ba4d61813d9057
  - logs/cost-runs/cost-obtain-pending-127.log sha256=5245dab7f1e60c3dccacf114f8606132754cbbdef26f26b1a64d8e81cc80f128
  - logs/cost-runs/cost-obtain-pending-128.log sha256=1a9f24034f683b368efa457051384c9179547ded2d96efea80cf8ad69a43b47f
  - logs/cost-runs/cost-obtain-pending-129.log sha256=584eb556352b5fc45913ee64b875d81ac167d6ab6ddd1660712e4075a9a986f7
  - logs/cost-runs/cost-obtain-pending-130.log sha256=11b4540dbe3afd256f113ebfbc80eb6a4c0d4c0f6f6ef9dc5511acb611bd2867
  - logs/cost-runs/cost-obtain-pending-131.log sha256=99edaaa76def555fe6370a1debceace58cda2ae0a42bc3764bc5e0b3202fa120
  - logs/cost-runs/cost-obtain-pending-132.log sha256=ae2ab111945d626c4b3be77d394fb1d3f4cc8a1fd64201cc193c296650bb2370
  - logs/cost-runs/cost-obtain-pending-133.log sha256=e72bac75a03ad7778ece44f04bb11c340aee9012c4a8461aad664fa4f699aa44
  - logs/cost-runs/cost-obtain-pending-134.log sha256=3dbbbb6cba910387897063b1fc3ec389190b06549d40d0b6c8a9a214f6e8fc9e
  - logs/cost-runs/cost-obtain-pending-135.log sha256=9bdf9898aaddab629cde69a946f5c9f993f5a3728c9edecd709bd493f78236f4
  - logs/cost-runs/cost-obtain-pending-136.log sha256=cf693251194c7b8b2f24ce30e74d5bbfdbe02e8a1cd196010e079aab3c170f00
  - logs/cost-runs/cost-obtain-pending-137.log sha256=86aaa4918cb64f11162cb212f858b2b2765a9b408f017a50eb7450a5eaaba29a
  - logs/cost-runs/cost-obtain-pending-138.log sha256=4649c287c605e7deef4a698dd971881dd4bb5a3c1a07c19dc2129dc89f4e6440
  - logs/cost-runs/cost-obtain-pending-139.log sha256=4891e0163cefb21c5856260163a79b95caaf09a3aacd71019cebe02a6f14c38f
  - logs/cost-runs/cost-obtain-pending-140.log sha256=761aadcb8a474143d62a75c410e3c11e80500d24ccd3b0a04c994d7636d352c7
  - logs/cost-runs/cost-obtain-pending-141.log sha256=7f09eba109e697f1da18d018dca1fbd2be2e64d7bf5aac79335ec703902e0011
  - logs/cost-runs/cost-obtain-pending-142.log sha256=aee113367d04fec057425ef9a91d233d9d442f16f4acf8ab0199a7618e12e08e
  - logs/cost-runs/cost-obtain-pending-143.log sha256=eaa0f1e5487b5a956c8854a4ddf9d7593101b8296cfd0c064d0eca453a80d758
  - logs/cost-runs/cost-obtain-pending-144.log sha256=d619a3dcdf2cdbab31e6204602e0288fb5eee5d188466f73210a53c855197f8a
  - logs/cost-runs/cost-obtain-pending-145.log sha256=ba2617c7983a7c914641c3991f0794197cab86b6d735463ab5625e2838bbb002
  - logs/cost-runs/cost-obtain-pending-146.log sha256=9cb8564c24e596e57e94bb19200d3fccba9e1eb85341b3520e9abb55b1b8bdf4
  - logs/cost-runs/cost-obtain-pending-147.log sha256=43a91611cbbdb1692e35ba30465ec4c7692c353891d9670288bce20becfa2e46
  - logs/cost-runs/cost-obtain-pending-148.log sha256=4c2ba1a0c091503b6a49923e6d2cd4a00ba5956bb63da16f61d552c65f5b3e4b
  - logs/cost-runs/cost-obtain-pending-149.log sha256=f9315414ba49b3a8c0e75e84d53d6025a734158fc51f8f41bff428be32aa0326
  - logs/cost-runs/cost-obtain-pending-150.log sha256=12f7b4157692decdffa3014734c5a2325f489d84142132c2ac7028c33929ff7d
  - logs/cost-runs/cost-obtain-pending-151.log sha256=4d963eb918b51fe8477fefedeeadd02c9fdae1bd45ed503229f57140db86dc1c
  - logs/cost-runs/cost-obtain-pending-152.log sha256=bdcee3ce3dfe92ee50ce2e7c7292ce23d394f994fc3b87a7425380da7832492f
  - logs/cost-runs/cost-obtain-pending-153.log sha256=11952150330bcc7015b72f8b460b4c00d5fec808711cb56d4869c43930b196d1
  - logs/cost-runs/cost-obtain-pending-154.log sha256=5068c534eb731062c66765c2f9ba3dae5f8b11f6eede298f53047eea73fe4d06
  - logs/cost-runs/cost-obtain-pending-155.log sha256=011bec413a9c5a02092ee4cecd3c4f6424a355c5bead6b177cc2b53272f557ba
  - logs/cost-runs/cost-obtain-pending-156.log sha256=b2f2455383705a3d056351b81ba34ff26c9a817f36381e363e657907ed37c91c
  - logs/cost-runs/cost-obtain-pending-157.log sha256=2942f292f6fbd970416acff8b8b27440f41d1ab74ba87ddc60302e221a34a656
  - logs/cost-runs/cost-obtain-pending-158.log sha256=a4f8616195c7aed564c88162714fcb44fafc245d8e6ff765b2fb27ca8820eeab
  - logs/cost-runs/cost-obtain-pending-159.log sha256=c5f91e38cef4ffaed33e6ff6b35bb23c6406bfe26c00822cc1f357c854b5bc69
  - logs/cost-runs/cost-obtain-pending-160.log sha256=82ed999e645ff63b9027282584a0634d2bd8394f40b7840872f551d552b2e799
  - logs/cost-runs/cost-obtain-pending-161.log sha256=fab220fa87268d4625923528bd9e310ff2d84204748ed77e3130bcb7205b9812
  - logs/cost-runs/cost-obtain-pending-162.log sha256=f8949a854bf38e3edd7f98ff638d5fd6c377a7916e696d4f51064ffee42f5c77
  - logs/cost-runs/cost-obtain-pending-163.log sha256=a51f10bb9ddfd0b34506161c37f2d3edc7a6592516ada33c35b1c91223043f1d
  - logs/cost-runs/cost-obtain-pending-164.log sha256=dba01d4be2ba7110f3f6880fb9ba883e488300fd054494936ac67142710f1128
  - logs/cost-runs/cost-obtain-pending-165.log sha256=732fbb4807ffde76fb896881c1d7648f611a3e1446ff2c4f271fd700c9ca9ff7
  - logs/cost-runs/cost-obtain-pending-166.log sha256=81dd3400e6f6d08025652e78b0508081c1172eb3bdafe8bea247cbaa550f48a2
  - logs/cost-runs/cost-obtain-pending-167.log sha256=f53472629fe0882002511d433437e25287d9c836922dca61d31141eb401b92d1
  - logs/cost-runs/cost-obtain-pending-168.log sha256=410dcee7812dcd44c389e170e552729f724bd87892c7d138e02eb0190b9ea69f
  - logs/cost-runs/cost-obtain-pending-169.log sha256=95cf1873ab717e997c3330f0f0db6867ccfa75ae6aba4da7e08f0cb2a6e0fbe5
  - logs/cost-runs/cost-obtain-pending-170.log sha256=2bcad0bf97e14bd5283e643e742c07de874a6b8dc4211e5eaaf6f29944b2caf6
  - logs/cost-runs/cost-obtain-pending-171.log sha256=fa1fc4ad5e29ceb941da3106bc6cfaaacf2b08419874d341d25d72faf12a8785
  - logs/cost-runs/cost-obtain-pending-172.log sha256=f36e2925602be9fb9623aa0ea1875df8bc35a1ee6fcc80ae35c721744e52c5f4
  - logs/cost-runs/cost-obtain-pending-173.log sha256=7cb473c101b919bdc96f9ffd0a5952d59bbb9a8fcff6fbeacd43c732bb3d0a07
  - logs/cost-runs/cost-obtain-pending-174.log sha256=49bd666d3a98d7d39fefea545650858740c43064607ba7ba3a156785d03b5e94
  - logs/cost-runs/cost-obtain-pending-175.log sha256=988a5f6271bda80c6c1aeaf38b991272b9344ae5ee8757767ceecb8feb3b4bfc
  - logs/cost-runs/cost-obtain-pending-176.log sha256=2645c8275dbfae05ea789414bd625db58ebd2e38fda4d2ea9d153490b843545f
  - logs/cost-runs/cost-obtain-pending-177.log sha256=e5835fc7e82c5ec29a4fcae8987b94aa6e77e4bfa317f466abb15746a30e3775
  - logs/cost-runs/cost-obtain-pending-178.log sha256=c1db376935bd068ce3a25fe84b3c0d8867f146d2d11432d25103501bb0001413
  - logs/cost-runs/cost-obtain-pending-179.log sha256=27f4f033cee80b81e5a32279346aebc9ae2dc3fa5b5f8aa660ce1da9966dd92f
  - logs/cost-runs/cost-obtain-pending-180.log sha256=1adc4469baada38c1e8aba9c348b80b6944589fb1602c53d97bd554da1b533ba
  - logs/cost-runs/cost-obtain-pending-181.log sha256=2c21d463a4cd7b42beb9a956c385ad0378f6399c23241455f5c57c71be4e81ad
  - logs/cost-runs/cost-obtain-pending-182.log sha256=f323ff3b10a02332699800eb4d897d715559223fe909193394e3be0397ce41ee
  - logs/cost-runs/cost-obtain-pending-183.log sha256=e24566a143a63c850eaa994aaf05ce19580368ce1d6340492e46987c66cec43d
  - logs/cost-runs/cost-obtain-pending-184.log sha256=d1ab7ffe1af76daf5c7000ff111ffb0cc308746715af488d1d0811418814c91a
  - logs/cost-runs/cost-obtain-pending-185.log sha256=5aeeaf0fd2f41b1bf368233d34a112310298e38a08f07e8d5d7c67820e81401a
  - logs/cost-runs/cost-obtain-pending-186.log sha256=f30096e7750fde2d98fa1412277d2e8dda973813a23603491e63362fd33ff24f
  - logs/cost-runs/cost-obtain-pending-187.log sha256=8db831c62c6b9e76d6b484cca2d67f42b85d09bd09ac0ed66d5fa250d64d4b8b
  - logs/cost-runs/cost-obtain-pending-188.log sha256=9351cac65321791dd0434f3597c6effb81f3ae6e42d83fa7cce26f4439f3ff80
  - logs/cost-runs/cost-obtain-pending-189.log sha256=9c92ac7fb49f3b8693e66ba8701717efd24931aaa8ccc3708e4dca42e0048767
  - logs/cost-runs/cost-obtain-pending-190.log sha256=8cf070186c2e0d649e864338be28f12b8162e5bbd4e0c1b39712c001ab6ea62c
  - logs/cost-runs/cost-obtain-pending-191.log sha256=c57c289d22ee90b0be14dbacaee61f68d5564ec8129c79189eb834bbac61d146
  - logs/cost-runs/cost-obtain-pending-192.log sha256=dd3793f16771ed9dc8f3b8ef67035b702bd3ff7f7a3323cf0545f6f281f8e097
  - logs/cost-runs/cost-obtain-pending-193.log sha256=49a0a5041131bfde5d22087d49673d9b91cc80b1e3ccbd4cad2ee5a8246c6393
  - logs/cost-runs/cost-obtain-pending-194.log sha256=afd9fab6a89648947c21c186b79e505f13d28c99aa87a746554a68dd1722b282
  - logs/cost-runs/cost-obtain-pending-195.log sha256=0439cac321342fa8080877a854176854cc7af5b889d93c0a7524cd32c5ce82b0
  - logs/cost-runs/cost-obtain-pending-196.log sha256=64c8b2d8f39ba56aad73732a829b7cf242b8697100729252864387a066ce5d39
  - logs/cost-runs/cost-obtain-pending-197.log sha256=e97c6aafb4a0484fa60f719cb7b776b1e95520c8ca080620eb109805412690a2
  - logs/cost-runs/cost-obtain-pending-198.log sha256=346d9f515060ece0c91c877928180d2ad8078628bc7438734aacbc09402cee5c
  - logs/cost-runs/cost-obtain-pending-199.log sha256=5e9528eee4f88365fe497db423826c1b173e516856520a0b8be9f9abaa12a50c
- Evidence pointers (full logs under evidence root):
  - observation-step38.md — cost report: identical generated path, canonical completed/pending traces, per-process measurement construction and its accepted-envelope reason, managed/native allocation tables, added-contribution decomposition, handles/tokens/ABI tables, thread coverage, variance/instrumentation/unobserved items, preserved dev failures and explicit non-claims (speedup threshold, ABA, GC overlap, migration, mixed prototype, early/inline completion).
  - logs/run-fastcompleted-001.log — canonical completed fast path (no suspension/registration/claim; bridges 1/1/1/1).
  - logs/run-after-seed7.log — canonical pending direct-resume path (ack before gate, one claim/resume, result 42, bridges read/isCompleted/result/release/register/isFaulted/isCanceled).
  - logs/run-obtain-001.log — canonical Task-only obtain (read only).
  - logs/cost-runs/cost-await-completed-000..199.log, cost-await-pending-000..199.log, cost-obtain-completed-000..199.log, cost-obtain-pending-000..199.log — 800 single-operation processes (SERIES/BATCH/RESULT per log with bridge deltas, gen/proto managed->native deltas, peak live roots, callback thread splits, idle snapshot delta).
  - logs/cost-summary.log — canonical rows + per-mode confirmed counts and gc distributions.
  - logs/first-failed-loop/cost-await-completed.log, logs/first-failed-loop/cost-await-pending.log — preserved first in-process loop failure (500/1000 token releases; OWNERSHIP_RESUME_UNKNOWN after registry cap).
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/costawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, objdump-lib-*.log, link-*.log — argv/exit per stage (frame sizes $40/$32 in objdump, token calloc $88 in lib objdump); logs/unsupported-summary.log — 2 binding probes exit 1 no output.
  - logs/first-failed/verify-step38-firstpass.log, verify-step38-secondpass.log — preserved verifier dev passes (verifier/report anchors only).
  - logs/verify-step38.log + logs/verify-step38-stdout.log — 83/83 PASS (current attempt n=3; historical n=1 71/71 and n=2 78/78 preserved separately in logs/first-failed/); logs/compat-step38.log, logs/task-start-compat-step38.log — backward-compatible PASS; logs/step37-pins.log — accepted Step 37 artifacts hash-checked; check-report-step38-r1.md + check-report-step38-r2.md — verbatim CHECK reports for both corrective rounds.
  - do-report-step38.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Final recheck scope and known limits (judge transparently)
- Final recheck scope is the second CHECK defect `step38-await-cost-2/pending-callback-zero-attribution` (check-report-step38-r2.md pinned verbatim in the packet; first occurrence at n=2, not a recurrence; the first key `step38-e3-feasibility-and-remaining-work` was closed by that recheck with 105-E3 met, check-report-step38-r1.md likewise pinned). The corrective candidate at n=3 changes ONLY the §3 attribution text in the final comparative report (plus do-report/verifier bindings): the withdrawn n=2 wording attributed zero allocations to pending resume callbacks from the completed series; the corrected text states from the preserved trace that pending `is_completed` runs before yield and the post-resume group is `is_canceled`/`is_faulted`/`result`/`release`, that the process-wide precise counter does not isolate that group's allocations, and that its unobserved contribution must not be recorded as zero nor inferred from the completed median 0. §9 feasibility conclusion (CHECK-accepted at n=2), all raw 800-process measurements/logs, canonical traces, source/IR/bridge/hosts/fixtures and candidate behavior are unchanged; no new product/measurement runs were made (verifier rerun only against saved artifacts, current result 83/83; historical n=1 71/71 and n=2 78/78 are labelled history only). Judge whether the §3 correction now satisfies 105-AWAIT-COST-2 without crediting anything beyond the preserved measurements.
- Limits preserved: the +248 B pending difference (medians 392 vs 144) remains a process-median difference over the obtain-pending baseline, NOT an isolated continuation or resume-callback measurement, and its internal sub-split remains unobserved (not zero); the completed median 0 does NOT prove zero allocations of individual callbacks on either path. Native figures remain requested malloc/calloc bytes (token 88 + frames 40 + 32 = 160/op in await modes, 0 in obtain); allocator rounding and runtime native allocations remain unobserved, not zero. No speedup/time claim, no ABA, GC-overlap, migration-as-property, mixed-prototype, early/inline-completion or concurrent-operation claim is introduced by the correction.
- Measurement/instrumentation limits unchanged: one measured operation per fresh process (200/series) after token-free warmup because the accepted bridge supports one token cycle per process (single `g_released_token` guard; 128-record registries; preserved first failure in logs/first-failed-loop/); the quiet host excludes the canonical printing host's per-callback Console allocations by construction (unobserved there, not zero); bridge printf+fflush is native instrumentation with unmeasured time cost; idle precise-snapshot deltas 0 in 778/800, 80..4200 in 22; the quiet host does not print the continuation OS TID (off-loop coverage rests on callback thread-class deltas 3 on loop-owner A + 4 on pool, 200/200, plus the canonical same-library after trace). DT_TEXTREL recorded as in accepted Steps 29–37; portability beyond this host is not established.
- Freeze-log pin disclosure (verified explicitly at packaging): the packet pin for `logs/external-checkpoint-copy-freeze-step38.log` is the n=2 freeze log as of packet-build time, sha256 `f16a65dfd2c35d98156601fa0fe5e9a8be9f2d6ce88bc9497e1395e14ebb9fa3`, preserved verbatim at `logs/first-failed/external-checkpoint-copy-freeze-step38-n2.log` (same hash); the file currently at that path is the n=3 corrective freeze log, sha256 `f3209fd2114ecdd839172ed6e878404b3a0e0c72cb46e26f7a438ebd01ac0c02`, whose body binds `source_sha256=0753132c…ff49c3e5` (the attested pair) and `RESULT=PASS` — it is not presented as the pinned version; both hashes and the snapshot path are stated here and were verified by packaging.

<!-- end CHECK handoff -->
