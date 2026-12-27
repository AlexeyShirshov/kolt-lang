# CHECK receipt — Step 40 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=40/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-40 freeze checkpoint pair (N=40/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1898061/1898061; mtimes 2026-12-28 03:26:14 +0500 / 03:26:16 +0500.
- Git: ahead 9 (steps 31–39 local commits, not pushed); only status file modified-uncommitted; no step-40 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 10e278df…a2e643, superseding 1c60c0e6… pair.

Proceed with independent CHECK of the frozen step-40 candidate (mixed synchronous chain in ONE call through actual Kolt: managed→native→managed→native→managed, generated IL/IR/stubs checked; passed on both seeds — for seed=7 the native→managed callback entered with 7, intermediary value 22, then native continuation and final 49 at the original managed caller; executor checks 113/113 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 40 boundary (complete, verbatim)

# PLAN — открыть шаг 40: исполнить смешанную синхронную цепочку #105

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и все исходные критерии #105 сохраняются.

**Принятая опора.** Шаг 39 закрыт (`N=39/r=1/n=3/3`), чистый HEAD `df7a33ec421ab4e999a5d5b9a81466f342266e24`. Приняты 340 последовательных pending-циклов и отказ устаревшего handle при естественном переиспользовании в проверенном сценарии. Это не доказывает конкурентный ABA или безопасность перекрытия с forced GC. Синхронный baseline #104 даёт native-only опору, но не доказывает CLR-вызов.

## Результат и приёмка шага 40

**Один исполняемый образец из фактического Kolt-исходника, демонстрирующий `managed → native → managed → native → managed` с правильным результатом.** Это функциональный срез `105-S1`: managed caller вызывает сгенерированное LLVM-ядро, оно вызывает managed код через reverse P/Invoke, продолжает нативное вычисление после callback и возвращает результат managed caller.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-MIXED-SYNC-1` — из `105-S1`, `105-S4` | Изолированный прототип компилирует фактический Kolt-образец. Показаны generated IL для managed caller, LLVM IR для синхронного native kernel и сгенерированные transition stubs для данного сценария. Рукописная fixture или host может предоставлять среду исполнения, но не заменяет Kolt-ядро или сгенерированную связку. | Исходник, generated IL/IR/stubs и загруженные артефакты связывают обе стороны границы с Kolt-программой и отличают её от рукописной демонстрации тех же вызовов. |
| `105-MIXED-SYNC-2` — из `105-S1`, с сохранением `105-S2` | В одном синхронном вызове фактически наблюдаются все пять звеньев цепочки. Вход managed→native использует ordinary P/Invoke без `SuppressGCTransition`; вызов из native в managed проходит через reverse P/Invoke. После callback нативное продолжение использует его результат, и итоговое значение наблюдается у исходного managed caller. | События, записанные во время исполнения, связывают переходы и значения с одним вызовом. Они отличают вложенный callback и последующий возврат от отдельных, несвязанных запусков или результата, вычисленного только в хосте. |
| `105-MIXED-SYNC-3` — из `105-S1`, часть `105-S4` | Для образца явно описана граница допустимого native-региона и то, какие managed операции доступны только через явный adapter. Рецепт воспроизводит генерацию и запуск с фактическими командами, версиями, target и exit codes. | Описание и артефакты показывают, что исполнил сгенерированный регион, а что сделал adapter. Это подтверждает выбранную границу образца, не общий автоматический partitioner. |

DO выбирает реализацию, CHECK — доказательство. **Шаг не засчитывает** временные сравнения по #62 с forced blocking GC и без него, `lend` / `lend mutable`, полную проверку eligibility или containment исключений на отказных путях. Принятые async-результаты сохраняют свои границы; успех синхронной цепочки не доказывает безопасность конкурентного ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=39 → N=40` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 40 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 40 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD df7a33ec421ab4e999a5d5b9a81466f342266e24.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 40): .pdca/issue-104-105/rv1/step40/.
- Counters (from status): N=40, r=1, n=1/3 (first attempt; no corrective rounds); contract rv1. Step 39 closed N=39/r=1/n=3/3 @df7a33ec421ab4e999a5d5b9a81466f342266e24 preserved (accepted only repeated pending cycles in one process — 340 sequential cycles with per-cycle cleanup to zero live/active and former-token rejection after natural slot reuse without disclosing the current generation or changing state, defect 105-repeat3-stale-token-alias-on-natural-reuse closed in the sequential scenario after fix 1 (n=2 state-changing) and fix 2 (n=3 read/query); neither proves concurrent ABA safety or forced-GC overlap safety; 105-REPEAT-1..3 met on final recheck, #105 whole NOT accepted, campaign not done); outgoing Step 39 writer ses_d468acdbdffeJOTrvQ3m9pcJ2C idle/manual, no live handles. Step 40 opened by fresh sole writer ses_d4668071bffe5HTi7tn0p9NnBP against primary-attested boundary pair sha256 1c60c0e6196da734ae78899338b3e2cf8cc7b2a45b320473c4ef0f92d0da48d3 (cmp exit 0, 1873216/1873216; superseding 0a9bf1a2 pair). Defect history: none for Step 40 (no CHECK finding yet); preserved DO dev iterations at n=1 before freeze are recorded in observation §5 and logs/first-failed* (first runner: DllImport SuppressGCTransition property error + inspector MetadataTokens/ImplMap API errors; second: Adjust signature blob is 4 bytes 00010808 and IL-null P/Invoke methods skipped attribute printing; third: green copies preserved before expanding nested CallConvs attribute printing; fourth: first verifier 110/113 — a 63-char pin transcription for the Step 39 bridge, a wrapped boundary phrase, and an over-strict bridge-comment check); campaign history preserved (accepted Steps 1-39 artifacts unchanged, hash-checked).
- Form/scope: pdca-incremental campaign, Step 40 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One executable sample from actual Kolt source demonstrating, in a single synchronous call, managed → native → managed → native → managed with the correct final result. The isolated prototype compiles the actual Kolt sample and shows generated IL for the managed caller, LLVM IR for the synchronous native kernel, and generated transition stubs for this scenario; a handwritten fixture/host provides only the execution environment and does not replace the Kolt kernel or generated linkage. Runtime events link all five links and the passed/returned values to the same call. Managed→native entry uses ordinary P/Invoke without SuppressGCTransition; native→managed uses reverse P/Invoke; after the callback the native continuation demonstrably uses its result before returning to the original managed caller. The admissible native-region boundary and adapter-only managed operations are described explicitly; this proves the sample boundary, not a general automatic partitioner. No claim for #62 timing comparisons with/without forced blocking GC, lend/lend mutable, full eligibility checking, exception containment on failure paths, concurrent ABA, or cleanup safety under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104 and Steps 26-39 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-MIXED-SYNC-1 from 105-S1/105-S4; 105-MIXED-SYNC-2 from 105-S1 with 105-S2 preserved; 105-MIXED-SYNC-3 from 105-S1 part 105-S4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Actual .kolt sample `samples/mixedsync.kolt` sha256 2928a6c093a2c87a084d3fdfb816d169cdfedb5987326184bc267b1f195a6374 (`kernel` = Adjust then mid*2+5; `caller` tail-calls kernel) compiled by the NEW isolated compiler `compiler/kolt_mixed_native.py` sha256 82f54207abb5e00f09806e9088c2eff1ddb13e709c72b613842a3f8c1aaa6868, bound by metadata descriptor to InteropProbe.SyncProbe.Adjust(int):int (blob 00010808, paramCount 1) produced by the inspector from the actual fixture DLL; tampered/missing descriptor and out-of-region sources (await, unknown member, missing import) refused exit 1 with no output (5/5 probes). Accepted Step 26-39 compilers unchanged (pins). (2) Generated LLVM IR `build/mixedsync.ll` sha256 5001f963304feafd3181c5d035ed7d744b2e84c577f8876a58988d3499ff3950 (opt verify exit 0, x86_64-pc-linux-gnu) defines @kernel/@caller, the generated transition stub @kolt_mixed_adjust_transition (loads and calls the registered callback pointer), and the generated setter @kolt_mixed_set_adjust_callback; kernel order is transition call -> stage-2 continuation trace with the returned mid -> mul mid,2 -> add 5 -> ret. Library `build/libmixedsync.so` sha256 ab9b351373d2d2f001cb6d857fe329c9691cabf1ada509e55137c1f3acbd10ee exports caller/kernel/transition/setter, linked with the logging-only bridge/bridge.c sha256 4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea (no kernel arithmetic, no stub definition). (3) Generated IL for the managed caller: host metadata shows NativeCaller as PinvokeImpl EntryPoint=caller Cdecl; IL attribute dump shows DllImportAttribute EntryPoint=caller and UnmanagedCallConv CallConvs=[CallConvCdecl] with no CallConvSuppressGCTransition in IL or source; Main IL calls Program.NativeCaller once and Marshal.GetFunctionPointerForDelegate + the generated setter; OnAdjustCallback IL calls InteropProbe.SyncProbe.Adjust. Host/fixture are environment only: fixture computes Adjust(x)=3x+1 (host expected value is a post-return test oracle), final 2*mid+5 is generated native code. (4) Runtime, one synchronous call per fresh process, one OS thread, same callId/pid/osTid: seed 7 log run-mixed-seed7 (LINK1 seed=7 ordinary P/Invoke -> native caller-enter/kernel-enter/transition-enter 7 -> LINK3 reverse-P/Invoke callback arg=7 -> fixture result 22 -> transition-return 22 -> native continuation stage2 value=22 -> kernel result 49 -> caller result 49 -> LINK5 managed return 49) and seed 1000 (1000 -> 3001 -> 6007); callbackInvocations=1, fixtureInvocations=1, traceCalls=7, stderr empty, RESULT=OK both. Runner order/value/single-thread parse and the independent verifier re-parse both confirm. (5) Boundary: native-region-boundary.md sha256 fcf73f72f5c17722dfe11815e18dbea5092be533ff6b48ab56725f23794ad9e3 states the admissible region (Int arithmetic, same-program calls, explicit SyncProbe.Adjust via the generated stub) and that await/Task/managed objects/allocation/strings/exceptions/control-flow/lend/other managed members are outside and available only through an explicit metadata-bound adapter; it proves the sample boundary, not a general automatic partitioner. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; Context7 consulted before the P/Invoke/callconv and GetFunctionPointerForDelegate changes (rooted static delegate); code-graph-mcp CLI absent from PATH (recorded) and no production C# touched — prototype C# symbol facts established semantically by the Step40Inspector (System.Reflection.Metadata + reflection IL token resolution), not text search alone. Steps 38-39 artifacts and #104/#105 originals hash-checked unchanged. (7) Preserved DO dev failures (see counters); final runner exit 0 failures=[], verify 113/113 PASS (logs/verify-step40.log), compat + task-start-compat PASS backward-compatible confined to .pdca/ (baseline a35bd10c make verify-frontend 32 passed recorded in PLAN, not rerun this step).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d4668071bffe5HTi7tn0p9NnBP. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step40.md sha256=64aaeab3287065df6d4c8366c7211c2ec0da7d2d28e884504905a3c1de56b040
  - do-report-step40.md sha256=ae15c2ec5a030c705b58754654bdcb7fa8af91fb15034dc49e0c5763c330bcd3
  - native-region-boundary.md sha256=fcf73f72f5c17722dfe11815e18dbea5092be533ff6b48ab56725f23794ad9e3
  - open_status40.py sha256=43e87700a4795c933bc12700f1662185d635246e629350152c88a2ff94b6b9ac
  - fix_first_attempt40.py sha256=da8a0c45ac7899efe8e999533df8d34f93036051baf40770f95f6e754d033e35
  - fix_second_attempt40.py sha256=90581f2e6a4d83bcc57900d01ad07b1697bbf525241e2c385baae505eee01251
  - fix_ilattr40.py sha256=add8db34d3553a6e78006efc50267ed13e9a53b167690c7c36abe8febb3384d0
  - fix_verify40.py sha256=b8887428745da56438f256b8f4f1e33b75e2d2394ab80d5f14004726a60441f4
  - fix_pin40.py sha256=db6c7093c07b038bf7e0f92dcfa69ceca5eec534e2246695f8cc94cb94b04793
  - run_step40.py sha256=5654aad55f40fb2c9b0acb7bd7b37b577009954f03affd89ff570eeb8791ea2d
  - verify_step40.py sha256=6cd92fd6e52273beca0f6b853ce960d35ccd674ec32a5a4e8be24b35605bfaa7
  - collect_compat40.py sha256=74fa940d23a93882cf57eb0a2dc6e71cc75e9834b99675a0bb0e24a526ed6047
  - compiler/kolt_mixed_native.py sha256=82f54207abb5e00f09806e9088c2eff1ddb13e709c72b613842a3f8c1aaa6868
  - bridge/bridge.c sha256=4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea
  - fixture/SyncProbe.cs sha256=8ab9ff16b2a6b3e49680bcc5e1d3be9cd1568743c8248e3c9da846eb720a76d5
  - fixture/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - host/Program.cs sha256=81d9571312cc01411d24a883324f29f58b960a072b94bd38e70ea794c1ab5996
  - host/MixedHost.csproj sha256=97c8afa00a5b80748449c2936f4bbae1b5d02d8f8523d7d3d5049b9b7f04a4e4
  - inspector-il/Program.cs sha256=f2e6e580ec1f1ed952400bb71bacba9568f0939c79ef218a151ef421e08960c9
  - inspector-il/Step40Inspector.csproj sha256=77ba3d131bf7d9c46525470826093c59a6dc49cfbace1dfec0ea84deeefa6cbd
  - samples/mixedsync.kolt sha256=2928a6c093a2c87a084d3fdfb816d169cdfedb5987326184bc267b1f195a6374
  - samples/u-await.kolt sha256=9302ea6282c3b597cdd2f28a7adf10dd69512511c9aa1de24d57395928e513f3
  - samples/u-no-import.kolt sha256=530bc7c92158b2ca9726181e5e0c55fabe8c1989f2acd77c8ec170db661120f3
  - samples/u-unknown-managed.kolt sha256=170407f41c43806863d28f5c2eee91bd2af6cb7f3fcbafaaf220257a37427a19
  - build/libmixedsync.so sha256=ab9b351373d2d2f001cb6d857fe329c9691cabf1ada509e55137c1f3acbd10ee
  - build/metadata-descriptor-TAMPERED.json sha256=437705f2a447e1369fa632fa3ffd24fb5cba24c5d9b33ad2a1f397d9224038b2
  - build/metadata-descriptor.json sha256=9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
  - build/mixedsync-capability.json sha256=2b8e16b691f3ea019d796ea17b021984e0a14279a511f529ed97b22db25b0ab1
  - build/mixedsync.ll sha256=5001f963304feafd3181c5d035ed7d744b2e84c577f8876a58988d3499ff3950
  - build/mixedsync.o sha256=bc458b803ea4d118015e18ab65e38592605b6ad35dbc6ec5827d8a00fd2d6665
  - logs/artifact-manifest.log sha256=92ea99a9abe4e6fb11d39ea0d10a24c0f442922c496f21cbb6dba8ce75dd20bc
  - logs/build-fixture.log sha256=6fb786656c887069c6934253637e81f2d37c971641d09f4e2a98cbf70606868f
  - logs/build-host.log sha256=bb86b75717de4cbe72d17a7bb4007dcb0839d497d47cdcf81e8cc5908475e0a2
  - logs/build-inspector.log sha256=be605974449eeb32edfbd6bd6c281d21209445dd7b726741c755d9864e35a960
  - logs/compat-step40.log sha256=3789395ea9631e7b1cfe6695cd6a8cc6eca17dde30a08334f7b377f76756d079
  - logs/compile-mixedsync.log sha256=8c83ee6337c45c1ba5651ab567e11768399edf26975b97ce12db64b8ec6a5e95
  - logs/compile-probe-no-descriptor.log sha256=1abc19605d364a3971933505e5530c587a7035d6372dc4b9307575cc6892ba74
  - logs/compile-probe-tampered-descriptor.log sha256=ce4b4f52703d43c7a894695817a923092474ec7a9f3e1b6b12a8804f74e46796
  - logs/compile-probe-u-await.log sha256=d7f28884ee0fff3f38b85c597035596c7448176669ed3c22445bdc363df5872d
  - logs/compile-probe-u-no-import.log sha256=72e17c77ca24e08ed4fbb678b0f7d97daca5738bd22a38d4c1a390c236877ac7
  - logs/compile-probe-u-unknown-managed.log sha256=d64f6322282d0f2ab84732fe5ec59905315065e7fb0a595a47a7593c23558449
  - logs/env-dotnet-version.log sha256=d007d95635ef07c22a935e6f107769b1b84f102bdef62d96d491cf084543d724
  - logs/env-gcc-version.log sha256=5a59e168b354561b4aa1b403fe9720a48933f8c69607eedb2c8b6a18e7dc1913
  - logs/env-git-branch.log sha256=57f93f935c3327aa131fe0cf9e602ad60c572634aa08df131df6885ba1eea1b9
  - logs/env-git-head.log sha256=7f7a8b63bbe5629dbbfe303a84dbc9b0aa8e02154ec868d96ca2645d5250f06d
  - logs/env-git-status.log sha256=5a045a1a908d938c78d83649ffa748895276a8b4a9da9ab36372aa23b0ba3527
  - logs/env-git-toplevel.log sha256=cf95266dce708c616fa2d9397ace079262e0305751d8d224415b14332431ecb3
  - logs/env-llc-version.log sha256=e70ef8025c25f3496cf964f5657003eb3e834be6573e4d27b8de73cd32169cf3
  - logs/env-llvm-config-version.log sha256=17dbc21eeb1d3f9276d3790ac54a86b5411af6a6f41533d62668ed02bbcf34bc
  - logs/env-opt-version.log sha256=2ea0fdd6ae662063d2fc0c23f8ce4bcee207b46d4ba25a00285e5823ae8eb21d
  - logs/env-python-version.log sha256=4cc0ae30352338e74ae41f4b9962b9fcc40620e18b2dac60008f6490ae27f952
  - logs/env-tool-identity.log sha256=4aa196f270e0228b05fac1fd72620ff8586606c9282a6866e4afef453b031dfc
  - logs/gcc-link-mixedsync.log sha256=f03f5f2521ffef1b1c8d854808121b5e829537d14c73ce13ef13a69a4ef6c27c
  - logs/il-inspector-host.log sha256=8234be901dc258531240d76adaf380016fad6161d654e3f574166f34fab11168
  - logs/llc-mixedsync.log sha256=ed4fc716af06349a1262e1338e523a61a33429e6e05951e486bf46ff1182a37b
  - logs/metadata-inspector-fixture.log sha256=80277403f1cb6d8d08f47966d3ee702c7b83672f57d21028b06fa54bd8d81206
  - logs/metadata-inspector-host.log sha256=a7a4b93bfc3a429be52c3c791bab0e0af4ea708609917118e4b5dbf7ae5137e6
  - logs/mixed-summary.log sha256=002c61a962ebc3f0e8d670cf2385b108c9fbf06492bfa11c44f717b297d787b7
  - logs/nm-lib-mixedsync.log sha256=31ac76b8f31c7586fe8a80d4fc807adc11b6765e510ac154070bedf5056dae5b
  - logs/nm-mixedsync.log sha256=162948565aee31529ae970f3cd0fee328c2ea631fa24fc9a4f532acb2642ef79
  - logs/objdump-lib-mixedsync.log sha256=618f78c463ececacf95d62f657a220e9da20b24ff6aae94ba7a5cd97581c62c3
  - logs/objdump-mixedsync.log sha256=d51108eaba88579c87380eab63adf4551c1cc73ae079644ada03a126affb3047
  - logs/opt-verify-mixedsync.log sha256=876771f9d44b49791f25bb346fe8a5f9f79ea2deaf5c1a7786e1a94dc3724ff6
  - logs/run-mixed-seed1000.log sha256=da22f49f926c4968ca0057ca2ef2d64d6f887b70365dc534b06291ad9582ada1
  - logs/run-mixed-seed7.log sha256=421b9f03047d04e890d2cfc14d009391e40c46ab76ccc187974f1cc131c2d7c8
  - logs/run-usage-badseed.log sha256=f3181d6ce8113659f0700c9646150c10c9e14df64d11bc07d55a3a287f6ff934
  - logs/run-usage-noargs.log sha256=6472662533c74214de29a778579cf7449bdb5c3a9452e93c63a70e517fb4ed83
  - logs/step39-pins.log sha256=bb8aacad1724d66e6773429970eeb9caad60510ed1b6d320b754f04057d2ea66
  - logs/task-start-compat-step40.log sha256=6991797e7b1d6d11e3b9ab563af35d1fa8c940558c35ddf4b1a0a9962bc482fc
  - logs/unsupported-summary.log sha256=9969350a7d171c7a24ee003a0da96bd16fe6ce566c798d96936b09d9b57fc465
  - logs/verify-step40.log sha256=f2b6831a0d8011a918b8d86f845cb5ff2d4957306370d3b4e6a3806c5b8e84d0
  - logs/first-failed/build-host.log sha256=3ee40c0af839a734c9a1aad3f7ba531ac675f3973b52aecc62ef6d68a48d8666
  - logs/first-failed/build-inspector.log sha256=aa4b1a713d8b389dd0fbf1350e4e0799b48f7422b0c6f2793d7fa024cdcbf76c
  - logs/first-failed/compile-mixedsync.log sha256=c02ff67ec34ec733cdbd0788b622d445db152c8cee5877a912aaa26f6744df2a
  - logs/first-failed2/build-host.log sha256=d816b0ad3214d0e946b089c4eb24b6cca28b1c0e6ae203c9eac39905243ae508
  - logs/first-failed2/build-inspector.log sha256=07a7a7993580f4431fef3890ff96c366d5f4991fcb76442d0609eb8de88dfd14
  - logs/first-failed2/compile-mixedsync.log sha256=bbe66b2e74c3cce78922c4227ee555005753c16244ced01720901e9a1ec8c4a2
  - logs/first-failed2/il-inspector-host.log sha256=65b57d7f2369411203a0bf2157765f847e0162c48381b56efca3c7f42311aa57
  - logs/first-failed2/metadata-inspector-fixture.log sha256=a053ae0a98efa681630452d719153aadf8d59c500bdced6d513ff3d69460d76e
  - logs/first-failed3/pre-expand-il-inspector-host.log sha256=7ebb160fb22485113adf233200546141a37ff794417bb18f9b9debbac858cfed
  - logs/first-failed3/pre-expand-mixed-summary.log sha256=0bef00b2a2577f78d51cec0354295649b98d0648b509ab34e48a7c43f722a13b
  - logs/first-failed3/pre-expand-run-mixed-seed7.log sha256=d3778b5f9d865f0e599690ab4214bfc6e2dfe603bd662b525d3243ccc957947d
  - logs/first-failed4/verify-step40-first.log sha256=6cd9b91e39fbd643c7d8e1b6779f1c76f23db5a8398d6b3c8abdf873c41fdfd5
- Evidence pointers (full logs under evidence root):
  - observation-step40.md — sample/compiler/binding, generated IL/IR/stubs, both five-link runtime chains with values, region boundary, preserved failures, environment/compatibility, limits/non-claims.
  - native-region-boundary.md — admissible native region vs explicit-adapter-only operations; sample boundary, not a general partitioner.
  - logs/run-mixed-seed7.log, logs/run-mixed-seed1000.log — the two single synchronous calls (LINK1..LINK5 with callId/pid/osTid and seed->arg->mid->final values interleaved with native traces).
  - logs/mixed-summary.log — both RESULT lines + usage negatives + lib/bridge/compiler/sample/host/IR hashes.
  - logs/metadata-inspector-fixture.log, logs/metadata-inspector-host.log, logs/il-inspector-host.log, build/metadata-descriptor.json, build/mixedsync-capability.json — exact Adjust binding, PinvokeImpl metadata, DllImport/Cdecl-no-suppress attributes, Main/callback IL call tokens.
  - logs/compile-mixedsync.log, opt-verify-mixedsync.log, llc-mixedsync.log, nm-mixedsync.log, objdump-mixedsync.log, gcc-link-mixedsync.log, nm-lib-mixedsync.log, objdump-lib-mixedsync.log — argv/exit per stage; logs/unsupported-summary.log — 5 probes exit 1 no output.
  - logs/first-failed/, logs/first-failed2/ — preserved DO dev failures; logs/first-failed3/ — pre-expansion green copies; logs/first-failed4/ — first verifier 110/113.
  - logs/verify-step40.log — 113/113 PASS; logs/compat-step40.log, logs/task-start-compat-step40.log — backward-compatible PASS; logs/step39-pins.log — accepted artifacts hash-checked.
  - do-report-step40.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 40 candidate at N=40/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-MIXED-SYNC-1..3 over the actual Kolt sample `samples/mixedsync.kolt` compiled by the new isolated synchronous compiler, showing generated IL for the managed caller (ordinary P/Invoke EntryPoint=caller, CallConvCdecl, no CallConvSuppressGCTransition in IL or source), generated LLVM IR for the synchronous native kernel/caller, and the generated transition stub/setter carrying the reverse-P/Invoke callback. Runtime chains to judge: seed 7 (callback arg 7, mid 22, native continuation, final 49 at the original managed caller) and seed 1000 (1000, 3001, 6007), each one synchronous call in one fresh process on one OS thread with caller/fixture counts 1 and traceCalls 7. Judge whether the handwritten host/fixture/bridge are environment only (fixture computes only Adjust(x)=3x+1; bridge is logging/correlation only, no kernel arithmetic, no stub definition) and whether the native continuation demonstrably consumes the callback result (IR order transition-return -> stage-2 trace(mid) -> mul -> add).
- Limits preserved: the admissible native region is the sample boundary described in native-region-boundary.md (Int arithmetic, same-program calls, explicit SyncProbe.Adjust via the generated stub); all other managed operations are adapter-only in this sample. This proves the sample boundary, not a general automatic partitioner. No #62 timing comparison with/without forced blocking GC, no lend/lend mutable, no full eligibility checking, no exception-containment claim on failure paths (the stub missing-callback INT_MIN branch exists in IR but was not exercised), no concurrent ABA claim, and no cleanup-safety-under-forced-GC claim is made or should be credited. The host expected value is a post-return test oracle for the documented sample contract, not the execution path.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step40.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `0dcbad09bfc78f1cabc13551ea23e17602db7e1fc1a1a3ef4d154f58713c8ebd` and its body binds `source_sha256=10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643` with `RESULT=PASS` (verified by this packaging script). The freeze/copy scripts `freeze_status40.py` and `copy_checkpoint_freeze40.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready40.py` is likewise post-packet packaging. Portability beyond this host is not established.

<!-- end CHECK handoff -->
