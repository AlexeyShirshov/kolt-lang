# CHECK receipt — Step 61 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=61/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-61 freeze checkpoint pair (N=61/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 144912bcfa95efa37aa7e18d632c04c0fa8fcacb6a960bcf015a3e7c60ee7f2d (identical on both copies, primary-computed)
- cmp exit 0; sizes 2965301/2965301; mtimes 2026-12-28 09:13:03 +0500 / 09:13:06 +0500.
- Git: ahead 30 (steps 31–60 local commits, not pushed); only status file modified-uncommitted; no step-61 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 144912bc…60ee7f2d, superseding 75ab051b… pair.

Proceed with independent CHECK of the frozen step-61 candidate (after confirmed yield the same Task transitioned to Faulted with a throwing Message; the protected diagnostic read did not substitute the outcome — native received exactly one fault after one claim/resume, cleanup exactly once; executor checks 99/99 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 61 boundary (complete, verbatim)

# PLAN — открыть шаг 61: сохранить async fault при сбое чтения диагностики

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 60 закрыт (`N=60/r=1/n=1/3`), чистый HEAD `0581d61c0bc48ada74bfc9733b536a8ae54c5013`. Принят teardown-wins при перекрытии с forced GC, не произвольные GC-порядки. Шаг 31 уже подтвердил один async-путь `yield → Faulted → native fault`, а шаг 58 защитил чтение `Message` **на синхронной** границе. Это разные свидетельства. Приёмка A→B остаётся за порядком шага 29 после подтверждённого yield и не переносится на `before` или `inline`.

## Результат и приёмка шага 61

**Один воспроизводимый async fault после подтверждённого yield:** реальный `Task<int>`, ожидаемый сгенерированной Kolt-корутиной, завершается исключением, у которого чтение `Message` выбрасывает вторичное исключение. Сбой диагностики не должен подменить исход исходного Task или сорвать его доставку через native ABI.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-ASYNC-DIAG-1` — из `105-P1..3`, `105-E2` | Фактический Kolt `await` приостанавливается на pending Task. После подтверждённого yield **тот же Task** переходит в `Faulted` с контролируемым исключением, чей accessor `Message` выбрасывает. | Исходник, generated IR, fixture и события запуска связывают Task, frame, yield и фактический `Faulted`. Наличие fixture без такого запуска или инъекция native-статуса не засчитываются. |
| `105-ASYNC-DIAG-2` — из `105-P3`, `105-E2`, `105-D1..2` | Реальный managed continuation напрямую вызывает native C ABI trampoline с opaque token. После единственного синхронизированного claim та же сгенерированная frame возобновляется один раз. Native caller получает один `fault`, относящийся к исходному Task, без ложного success, cancellation или managed unwinding через ABI. Извлечение диагностики либо защищено, либо не зависит от проблемного accessor. | Трасса связывает исходный fault, публикацию исхода, claim, resume и результат вызывающего. Свидетельство различает перехваченный сбой чтения `Message` и намеренный отказ читать его; во втором случае нельзя заявлять, что getter выбросил в async-пути. |
| `105-ASYNC-DIAG-3` — из `105-P4`, `105-E2`, `105-D2` | Task handle, token, frame и любые удерживаемые данные ошибки действительны до последнего использования. Приобретённые ресурсы освобождаются однократно, без повторного resume или обращения через retired token в этом порядке. | События последнего доступа и cleanup привязаны к той же операции и наблюдаются до выхода процесса. Рецепт содержит фактические команды, версии, target и exit codes. |

DO выбирает представление fault и способ исключить зависимость доставки от диагностики; CHECK — доказательство. Сохраняются прямой путь без libuv wakeup, выделенного ожидающего потока или Kolt scheduler, а также отсутствие синхронного ожидания и polling.

Шаг не засчитывает другие async-порядки, миграцию на fault-пути, произвольные диагностические accessor, конкурентный ABA или общую безопасность cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=60 → N=61` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 61 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready61.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214.

## Cycle brief

mode: candidate

- Packet kind: Step 61 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 0581d61c0bc48ada74bfc9733b536a8ae54c5013.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 61): .pdca/issue-104-105/rv1/step61/.
- Counters (from status): N=61, r=1, n=1/3; contract rv1. Step 60 closed N=60/r=1/n=1/3 @0581d61c0bc48ada74bfc9733b536a8ae54c5013 preserved (accepted teardown-wins-under-GC scope only — teardown closed the resume right first, forced GC completed inside the overlap, delivered callback rejected without resume and without a second outcome, cleanup exactly once, verify 352/352; Step 31 confirmed one async yield->Faulted->native fault path and Step 58 protected Message reads on the synchronous boundary only — different evidence, neither confirms async diagnostic-failure delivery; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 60 writer ses_d45372638ffeua5EXxavpFSQyJ idle/manual, no live handles. Step 61 opened by fresh sole writer ses_d452a2c93ffe9Dbs9MXWTw0Nt2 against primary-attested boundary pair sha256 75ab051b25b797e505d23377971f810fb7a838ce8475902d0245ca9542b9dea9 (cmp exit 0, 2938935/2938935; mtimes 2026-12-28 09:07:48 +0500 / 09:07:52 +0500; superseding 6ebfcfb8 pair). Defect history for Step 61: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed/ (verifier first pass 98/99, sole failure its own first-pass preservation check; snapshot preserved, no verifier fixes needed, candidate unchanged); campaign history preserved (accepted teardown-wins Step 60, GC-overlap Step 59, sync containment Step 58, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31 pins).
- Form/scope: pdca-incremental campaign, Step 61 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible async fault after a confirmed yield: the actual Kolt await suspends on the pending real Task<int>; after the proven yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; the real managed continuation directly calls the native C ABI trampoline with the opaque token, after the single synchronized claim the same generated frame resumes exactly once, and the native caller receives exactly one fault belonging to the original Task with no false success, cancellation or managed unwinding through the ABI; diagnostic extraction is protected and independent of the problematic Message accessor, and the evidence distinguishes a caught Message-read failure on the async path from an intentional decision not to read it; Task handle, token, frame and retained error data remain valid through last use, acquired resources are released exactly once with no repeated resume or retired-token access in this ordering; qualifications preserved: direct path without libuv wakeup, dedicated waiting thread or Kolt scheduler, no synchronous waiting or polling. Credited only for this scenario: no claim for other async orderings, migration on the fault path, arbitrary diagnostic accessors, concurrent ABA, or general cleanup safety under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-ASYNC-DIAG-1 from 105-P1..3/105-E2; 105-ASYNC-DIAG-2 from 105-P3/105-E2/105-D1..2; 105-ASYNC-DIAG-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 31: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Step 31); generated @kolt_resume_token, single cmpxchg claim point and fault/success branches retained. Fixture `fixture-faultdiag/Reader.cs` sha256 92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a adds only InteropProbe.BadMessageException (overridden Message getter prints DIAG_MESSAGE_GETTER_ATTEMPT and throws System.InvalidOperationException "second-exception-from-Message-getter-step61-diag") and FaultPendingBadMessage() on the same TCS Task; ReadAsync declaration/metadata, FaultPending and CompletePending unchanged. Host `host/Program.cs` sha256 76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d (derived from the accepted Step 31 host by adapt_host61.py) adds only: mode faultdiag (gate calls FaultPendingBadMessage), protected Message read in OnFaultCodeCallback (local try/catch: caught-threw -> <message-getter-threw> + second exception identity, code 31061 bound to the original exception type; plain path 31031/messageDiag=ok unchanged), faultdiag expectations and RESULT diag fields. Context7 consulted before coding (TrySetException transitions the underlying Task to Faulted and binds the exception; Exception.Message is virtual and overridden in derived classes); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending, HOST_FAULTING_GATE taskStatusBefore=WaitingForActivation acked=1, HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted for the SAME handle, CLR_CONTINUATION_ENTER antecedentStatus=Faulted same handle/taskId/token, stage1/stage6 claim origin=1, CORO_PROBE_AFTER same frame/token (A alive, distinct continuation tid). (3) Diagnostic-failure interval (3 faultdiag runs exit 0): TASK_FAULT_QUERY status=Faulted -> DIAG_MESSAGE_GETTER_ATTEMPT exactly once on the continuation thread (getter actually read on the async path, not presumed; verifier binds its thread to CLR_CONTINUATION_ENTER and orders it after CORO_PROBE_AFTER and before TASK_FAULT_EXTRACT) -> TASK_FAULT_EXTRACT status=Faulted innerType=InteropProbe.BadMessageException innerMessage=<message-getter-threw> messageDiag=caught-threw secondType=System.InvalidOperationException secondMessage=second-exception-from-Message-getter-step61-diag faultCode=31061 -> handle release once -> stage2/3 -> trampoline_result=-987654321 (no result extraction, bridgeResult=0, no managed unwinding through the ABI) -> HOST_RESUME_OBSERVED -> reprobe stage9 refused (same fault, claim/resume_count stay 1) -> destroys once -> token release 1/0 -> retired stage10 x2 INT_MIN -> RESULT=OK mode=faultdiag result=-987654321 faultKind=2 faultCode=31061 faultExtracts=1 resultExtracts=0 faultMessageDiag=caught-threw, stderr empty. This distinguishes a caught Message-read failure from an intentional decision not to read it (the in-getter marker is present exactly once) and from substituting the outcome (one fault for the original Task, code bound by type+caught-threw). (4) Lifetimes (105-ASYNC-DIAG-3): Task rooted until the single generated release after fault extraction (second host probe ret=0/Missing); diagnostic data extracted before release; token valid until release after destroys on loop owner A; destroy child/parent exactly once (repeats guarded); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); all cleanup observed before process exit. (5) Controls earn no diag credit: plain fault regression on the same library (31031, messageDiag=ok, no getter attempt), after success 42/35 (faultKind=0), fastcompleted claim=0, obtain Task-only. (6) Same-executable receipt: diag_predicate61.py sha256 c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec accepts faultdiag traces only under mode=faultdiag with the getter-attempt/caught-threw evidence, fault traces only under fault, after only under after; all cross-mode and control traces rejected (4 accept / 6 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/host binary, call body (faultdiag) invocations=1 result=-987654321 faultKind=2 faultCode=31061 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/59-60 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first and only pass exit 0 failures=[] (runner sha256 406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3); verifier first pass 98/99 — sole failure first-verifier-pass-preserved (snapshot did not exist before that pass), snapshot logs/first-failed/verify-step61-firstpass.log, no verifier fixes needed and candidate (host/fixture/IR/logs) unchanged; final verify 99/99 PASS (logs/verify-step61.log; verifier sha256 7a3af1cd04dda2a16d79a4cdcbed147ae1e2f72650993ccad06b2f172c317e61), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d452a2c93ffe9Dbs9MXWTw0Nt2. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat61.py sha256=2a57f8ade7d5cc57749cecd832d74138959b13948046dfada1746b94e3642991
  - adapt_fixture61.py sha256=1bbaab18a5256ffc89e184383e1f407dbebd1d68b3698d30674a1990e2df8bd4
  - adapt_host61.py sha256=0eea09655a71e1e2cab12c785110f9d592a7dc0c061f5757c402abeb8d913b23
  - adapt_predicate61.py sha256=0e7d1a12d7c2bb0d2b74cd18a2d31e6541c099aa2707297ad6207b32517854fd
  - adapt_runner61.py sha256=9c9be2469e0a6782ea51b5add88e4d5404d8d850a5fc58051e6c4559775a27c3
  - adapt_verify61.py sha256=6e1656950e0b502c5415d155bda99209c6b9cb0c6cbb5e7f952faa16709ea69c
  - bridge/bridge.c sha256=e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5
  - build/faultawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=a7bc2911c8c4929e07e0f7a0ee20844bd63610d313737a5284338bbd006ce8ac
  - build/int-v1.ll sha256=8299938ae73d7faadf5e48551e2f675d0d8fbf39cfc6b459bc2f2bcc7ff9d8bc
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=a6bffddab5c9fc37f711191994cfa62482f3364a0b75e0ea6d9b47b4a2d68197
  - build/int-v2.ll sha256=e94599610bfade8223620550b5e4e000e64c26f40bfa3757b35eeb3e13e343c2
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libfaultawait.so sha256=e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=5ac5423704755de9cacf58b8bb6e3459d1a049b0eeb47fb4595fcb0130d1ae0c
  - build/migrationawait.ll sha256=5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad
  - build/migrationawait.o sha256=da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet61.py sha256=4e50ef0f556c45f295fb77751f08290a6f8b84014f786520256800012f9dad3c
  - collect_compat61.py sha256=d08ab3f45d3475bb19f09faf28e01923ff960a08322fd21016e38b3a6b64de20
  - compiler/kolt_fault_native.py sha256=0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0
  - copy_checkpoint_freeze61.py sha256=937929f05347831cb7a3f46eeff436b700e8a01960293bd46598ea3e35f11435
  - diag_predicate61.py sha256=c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec
  - do-report-step61.md sha256=e7cd81fffd470ea7b349388fb906e1b9addcbb173df6c95c29e9f47d30e3529f
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-faultdiag/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-faultdiag/Reader.cs sha256=92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status61.py sha256=e19b2125353e8e7eb412dfe6a8d6815ddbdf4eae262640622f8a4ea9932d36bc
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=3ef93dd368372a26ed456d8863a61f679bf3ad62787e4456613ba6275bfa9b71
  - host/Program.cs sha256=76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step61Inspector.csproj sha256=d5ccd9dbbe0b7a659c27a530b7ff0238b69e67ac3478d213fe1c65334fc4e42e
  - logs/artifact-manifest.log sha256=97c986b91aed88de4fdd64cfafed77fb2a28fb64d9cb9621034133e915558647
  - logs/build-fixture-completed.log sha256=3546b3076dddbebfc4b424d9b85b7e778bd1c01cd4ac03ae80cc24395e80a5e9
  - logs/build-fixture-faultdiag.log sha256=4b56698ae51775656dbc15000a64182b044545edfb65b6cc8b0bd629c1f76b5d
  - logs/build-fixture-pending.log sha256=a67814ac9f288b2d417152cefb46fdc9d03648976707eb36a6f5308a4017001f
  - logs/build-host-completed.log sha256=6ebe5edbcaacea454b8c7c67736a9644993cce39d0ca4f571f890e8700d33239
  - logs/build-host-fault.log sha256=eea183236065fe9c59120e499f5b25edb3ecaa172741954489474c4b258c8936
  - logs/build-inspector.log sha256=9f87efbdd1932b16e7c6c7f5bd53395d8683c49eeb3e8eb36f378a547f3ed9ae
  - logs/compat-step61.log sha256=67176ad644979d1b0c2d08f39d63c82e242c0eaee08e9cf4c4eaab4aaa662522
  - logs/compile-int-v1.log sha256=44c6ec556ecd865b20eff22fd0997b35aa3eb8cf55ab536173ff189bb3db9038
  - logs/compile-int-v2.log sha256=e6e51b533406a7876a627c91ec632dbb87517a36ff21515a0101b9595bc30074
  - logs/compile-migrationawait.log sha256=656679847b22bffa619f1b4772416d9d9bde4c743e8921e8c9d59cf83fbaf3a1
  - logs/compile-no-metadata.log sha256=e964ac55e41de9f90d7c850b20286e14d2de9955c0beb15d8c7808f4e773011a
  - logs/compile-sens-call.log sha256=fd27f550a214e071520dfaf97145ff0df9a7f44cc9d2ab8bd3f92016cd8742b2
  - logs/compile-sens-nocall.log sha256=5ce693b1d0f397a67fb8aef1e3a056efd6c1a3fe694b40a21b2150be1cb78ca8
  - logs/compile-tampered-metadata.log sha256=e54ab4d74c4a355eaecc12a777b5819faef19c7a4ddf8d88bcf71c6790ec4868
  - logs/compile-u-await-in-return.log sha256=32fc3ac6d3e6e84bec27d24d57df6cff99bf8cd57128028a565b90a10cd88bbf
  - logs/compile-u-await-non-task.log sha256=b0bc17df3521e84994e267ae5839e946f83e5271e0d5103c796fab7664090d58
  - logs/compile-u-other-member.log sha256=2b6a939568b21b9128330f25dd1c1d684fe901dcad6d2adf02ba2489021f02fc
  - logs/compile-u-suspend.log sha256=25a96169ec6d1aca8f8bc79c5adeb373a71c7554abe4186fd0acab9e89b597a1
  - logs/compile-u-suspending-call.log sha256=82e8baabf409ec9aa585267f55cfc34dd52d7f03365b5f6f301f868f48206c84
  - logs/compile-u-task-as-int.log sha256=2661485993f5ff6789cc6e003015ea4c71bdae405883c5ef7a3a510fc231cf97
  - logs/compile-u-two-awaits.log sha256=c50f3779973755a47acacf2c3c2a899d9f58414e63d28b58a5d46ae6a0a93521
  - logs/compile-u-unknown-call.log sha256=196d49cf48f106202bc17d2ab3de4721f368767bdf307e47fade199d086a4750
  - logs/env-dotnet-version.log sha256=826e09b760de2c5cb0c8dcddaad1abbccabc0f42bfa3623b51fbc231ae571c13
  - logs/env-gcc-version.log sha256=9b152333858accc9bbff7ce29db202f22294e43b6938085a76bb837b66abf97a
  - logs/env-git-branch.log sha256=8da4ee04c1cb675ad10c3e1e24906e0abecb1e07485d7f7d0a39c7474aa2aaab
  - logs/env-git-head.log sha256=655d6316bb00a4e6f97b932554e829bd182cf177c6872c0bccd6a1c8bdd339d9
  - logs/env-git-status.log sha256=e386ced9635d8a7a44b64caac1cf3c5125267f8dcbeaf2ae0312501fe113474d
  - logs/env-git-toplevel.log sha256=2619a49eca693510dea2454ee30f74144f9189bdc776e89bfb3abec3cd797733
  - logs/env-llc-version.log sha256=fb0508e623181c59f496bd8c10ceb94798728657d0594068ab84fd0839e1af56
  - logs/env-llvm-config-version.log sha256=4bb84fc990a379e699730e2e7691e49aaeabfcd3066d2f7882ffd5d8e87206ed
  - logs/env-opt-version.log sha256=ff1c590ad5d4bbdcaf47b731dcf92997f21cfdddbab0c1eefc76756efe086d3b
  - logs/env-python-version.log sha256=81addf7e882891624580a5d1fd730c75d01258dc4f1f59ce44c7649e4c321158
  - logs/env-tool-identity.log sha256=cef9c847f3c0e35e39f684d0958a070fcd6daabaf1480b789fc6a83607ae51ec
  - logs/fault-summary.log sha256=d00055cc2ea6a6c248cf57ec4f1b893efa326938f3434ea3c9ebdddc2e39ab3c
  - logs/first-failed/verify-step61-firstpass.log sha256=e2079ecd5b2826cbb16e8e51095283d0b255e368954082386f4903b40d3e3806
  - logs/int-summary.log sha256=ed72b6799a1de9e4f581099c39e491941dd6f4a177eaa8d80bf7a1f68d86c331
  - logs/link-int-v1.log sha256=13dc8b93069eb8406da27cec3d18c6bbc8f5af439919e9ef3b6f22375204eec7
  - logs/link-int-v2.log sha256=de07874b9d7f95f653c825d8d7d6623d679597c9aa3ab778071bf5340e85bdb2
  - logs/link-migrationawait.log sha256=a2a25a893a5b933ace31860ab1db8ac5519d0f45fddd7c738525965f419bbbc3
  - logs/link-sens-call.log sha256=fa5224897d9bc4957c19dfdbf87b8cf1b30dce20c0a97078624f2527bca1f101
  - logs/link-sens-nocall.log sha256=fedf8161782f510433e22bdd40a86a973399ddd46e82abd4c88c110c4e57d2b6
  - logs/llc-int-v1.log sha256=2d4288c4a4e0f423fd65585cfd2a889b707b10c254afc21789504c69f421941c
  - logs/llc-int-v2.log sha256=4d1de48162a408efca72756b8b6d048eb32f68e07dbf45c5f2f1519dd15fec0f
  - logs/llc-migrationawait.log sha256=4cc2372ae32f5fa639a43657a842800131bbb8b6b9b79ede5cdd37c29f722305
  - logs/llc-sens-call.log sha256=7562bb8b475c7ac7e16c4d34f531a6b4e67f155a01cdae68aea70ca0650737de
  - logs/llc-sens-nocall.log sha256=03834554c81ccf2187b8c991e12bf2d78eb22b7867050ae76a7e798169ee0b12
  - logs/metadata-blob-compare.log sha256=0b359475ea88188c67580ad3346809b3c7a0bec0521f1a79d67cefbfdc3d36a5
  - logs/metadata-inspector-completed.log sha256=591fbd7e1078eb8b7e33befaa6e5855d50cf40b988fbaa526d7fe719928bca7e
  - logs/metadata-inspector-faultdiag.log sha256=1c1014ed4b8861653cc2cd83ee4dd4a61d7fdde7c74de070efc1a53f1e86dde4
  - logs/metadata-inspector-pending.log sha256=304f8151e8ea0aa2ba21e8e53108aef46ccf955d4b62c83f27477f7efa8cf39a
  - logs/metadata-inspector-step24.log sha256=f4966593c16c88406d9c9a87977b1e4d80897182d7137dd3544a7f3247e091a7
  - logs/nm-int-v1.log sha256=a396b7be4a46464520e73bc7ed7b9aaeb3fcbe0efeba6d5557570254d1102693
  - logs/nm-int-v2.log sha256=e8456163b11a42ce4d63923dd97ac4dd552a2d954361ed14de30c4006d946ae4
  - logs/nm-lib-migrationawait.log sha256=997641138fad8e54ec64c482c1b1c255cb0d929e0e6f1db39aed25d6ccfb8ab3
  - logs/nm-lib-sens-call.log sha256=9cbc64583b91c1609bd4890b3e870cf0cf69c7317bcc43984a724927b3a55f02
  - logs/nm-lib-sens-nocall.log sha256=9574702131eac30fe93d1016ce3db7b19f3d0362207a82c6de54aabe3cfcae6f
  - logs/nm-migrationawait.log sha256=406a989b047eb33e81b140c6fe52141f6f73fe42ad35e5d491a3a76066fc2bd5
  - logs/nm-sens-call.log sha256=c51d42c86284db7780def9794b7ad2fbdf2d432ad75353aa49996cb4f0b1f495
  - logs/nm-sens-nocall.log sha256=e579fb90310a8d38142f22fdccdcb7efb7fde846051324474658fb5df8c987f0
  - logs/objdump-migrationawait.log sha256=766449a0b322804bdaf69143a367f52ca716f8f536e55e8424dc6d919cb3111f
  - logs/objdump-sens-call.log sha256=b0ccf6397779a7f7c3d266e3914340a1f7cc5a4933695946924919ae097a438b
  - logs/objdump-sens-nocall.log sha256=557faec38fcd31c6d74c21933712bdd14716487503687f247f80630bb5a82de6
  - logs/opt-lower-int-v1.log sha256=e9fb4f5bac424cebc8a943335a8351c32a3b21521e0decd2adf6dabf8444cd14
  - logs/opt-lower-int-v2.log sha256=adc88a518a8b9fc2c77938934bb7afb3535b466ce3542c5d5a0068cf0f7fa9db
  - logs/opt-lower-migrationawait.log sha256=43494224e3d44b42d74f1ee31c513bf79bddcfc59765c9c6202516c817afcb92
  - logs/opt-lower-sens-call.log sha256=c4b34e15d1dbccfad4fd0a213cf68b1b683ca6a43a065ff975dd4221377ed41b
  - logs/opt-lower-sens-nocall.log sha256=e9cdad35ac31590df72d6dd40c0c1b2fc7a2a5d932658708fac1cd90961fb8c6
  - logs/opt-verify-int-v1.log sha256=b29624e3c72faa0b135f492a115e5cfb0d27b659991199e1382d35e7a1905e3d
  - logs/opt-verify-int-v2.log sha256=96fefc814ba3490877e7f91b22cdd53c1245d3191b12afb3bcca98e5cf95d73f
  - logs/opt-verify-migrationawait-lowered.log sha256=a3bcffd76ed0880985a99fe3f7b4d7129ed1c5005e52bdc89a16e3430e234a68
  - logs/opt-verify-migrationawait-pre.log sha256=b3f07afc78b7712a8b3fa11eb3b0a916dad8dc26271c91e631c9c7e49ced3e30
  - logs/opt-verify-sens-call-lowered.log sha256=c1a70220df90bb7373685a9fa22ade7a4ecf678294709b5ef2b89f5b1844cc46
  - logs/opt-verify-sens-call-pre.log sha256=35c5948214b1dc4353420adaae547b139578ee5e4af7b6e00b5a234fda174c69
  - logs/opt-verify-sens-nocall-lowered.log sha256=070b0301fb0065002e33d59095fdde0a7386ad64969103517ebc555fa4a60bf1
  - logs/opt-verify-sens-nocall-pre.log sha256=1dee88c0ee31bd2108a7b4c1d547987fbcc5862e0d041b32f84eca1261761264
  - logs/regression-after-on-faultdiag.log sha256=a74394dee858c44de88094f96a3fa7621aaf233934eeed766c6c2ea3485428b9
  - logs/regression-after-seed7.log sha256=d8b658e891272f4ad147633a8f0cb60d11a00162bb2fa074538f4984704b6d1e
  - logs/regression-fault-on-faultdiag.log sha256=cf66bad07c894240f66016fb3279968434835dd7dd416809aa1668f51d5ec20e
  - logs/regression-fault-summary.log sha256=0fe35b30f5e2ac2d20834de1d32fedb5056a1f7a4dbec7a74062c5df2bd94316
  - logs/regression-faultdiag-001.log sha256=640290bc87db24fcd803de46a4d4af220b43edac03a6930872eadaf8d1eaf03b
  - logs/regression-faultdiag-on-after.log sha256=28c7abede9edfb699c14f9e4db0cbea4fd6eadb655897e79a0bdaca6026a9907
  - logs/regression-faultdiag-on-fastcompleted.log sha256=e4d9c1e752753d90c69cd1bbec482d59d5489dc58222515befb25449da2fb811
  - logs/regression-faultdiag-on-fault.log sha256=c7e13dbeb4553fd8dad592897bd850eadc795f70d9d0842d644693e67c6befe2
  - logs/regression-faultdiag-on-obtain.log sha256=2e860d309bbb5593969deb5f950abc993087e6658ba46dd972c9c73f4a81816e
  - logs/regression-faultdiag-seed0.log sha256=cba203bf773e98e6990065b4b402d7393df4198960d8084615d676d584ed378e
  - logs/regression-faultreg-seed7.log sha256=1ab6684d64f1be1e32334b102912909bf3e194d033029eea0aebe9e81b003714
  - logs/run-after-seed0.log sha256=377dfb6044f4408d69244f6d5e91284025803903d26d8611a54162d395ff30fb
  - logs/run-after-seed7.log sha256=aef86b7a07aab7acdd0ad4ebb2e4bbac9de0fd12970abec7188633e38df37500
  - logs/run-fastcompleted-001.log sha256=3c80412c7b62c044300f0f11b6a121d6d18442a19eee44244bf8cc229f7eed66
  - logs/run-faultdiag-001.log sha256=1a0b73423433841a01979a05254d27bb7f413606fac5efea954d2fee0543b328
  - logs/run-faultdiag-002.log sha256=53f7c3a1308fc5db3f384cabc21729fb8bd11f80a15785ba8d5161c156929d46
  - logs/run-faultdiag-seed0.log sha256=e557e0d7ec81c3b81c7bef40145dbd5f89207e0fae60b931363dfb0d088ec48c
  - logs/run-faultreg-seed0.log sha256=c9a131982193ff9943eddae59b736dad6eb286f2445a22e35f099d55d57339e7
  - logs/run-faultreg-seed7.log sha256=9a37020a00820ac38f1784c7c840a68ce600442b8165e2c4aef44180730f7ddd
  - logs/run-native-int-v1-01.log sha256=a11f0c310ff92f66f8ced40a382d56c36426b1b2dfe3b2bde25b1bed388eb088
  - logs/run-native-int-v1-02.log sha256=04e607b054765a3d541495c76879aa5182b78c9db666882c1e68c8d19d2f934d
  - logs/run-native-int-v2-01.log sha256=66aaa64108882895eddc1c3fefa61d1204802292812c95e44cd2def9658a0d07
  - logs/run-native-int-v2-02.log sha256=9baa260d884a5775f3e130574266dfa41eee8f2d032eb8a08ea5bcf00a0941c1
  - logs/run-obtain-001.log sha256=a040652ad274a1fac016478720c152e7954528427a8a8b9bf673b1cbf688b7d1
  - logs/run-sens-call.log sha256=a7aa980ad27fc94f6966c4a2f43243d2b27be763d95a2357d7e0a3fb6abd7149
  - logs/run-sens-nocall.log sha256=7c7b261861459a1cf1a9ea2f460e8162fe6b6c13586b96e4283872288541a316
  - logs/sensitivity-summary.log sha256=f815eff8783eba9b6f73e71f223828a5b4f3f84b3f99340ccc31661f0552bd4a
  - logs/task-start-compat-step61.log sha256=c594222532678b823f1960c00297051d99ad67d236d85089532c894d72ba0d53
  - logs/unsupported-summary.log sha256=d02c9e52d6a913f73f4c57e5d6e636b94c656cdd5cf326011b906a083f13b554
  - logs/verify-step61.log sha256=08506f1c254020124862a6a50f491bd147d30a08701e24426977d3a944dac1f8
  - observation-step61.md sha256=e57213bb52ad3ecf1e4347c2a9ea593666d0edfd14deb3af17872638f7da5379
  - open_status61.py sha256=a915f4c2e5bd475fcaffc4aca404de5d27b586729f9178f63d64ea9a0227e594
  - run_step61.py sha256=406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3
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
  - scaffold61.py sha256=5c859e95e415dcfc2745f80cfc674c67c638aeb65488de9bf7d1c3b7f103deda
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=398c32b75c688406a06e0ead60fd78ec22cc5ba6159362447ded2210b10d17de
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=c0af6d61c387bbbb806995421fabbcc9feaa66388267752fc113185c7d1e7521
  - sensitivity/preserved/call/fast.o sha256=5bce8b0cb59501742ef7470aec0ebe8459e9eab474644de646eab172258d5fdc
  - sensitivity/preserved/call/libfaultawait.so sha256=af89d198b13cb0f154a38347eaf15c2c4bf3cfd452ca8dee79c4e35d8e7231b3
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=d4899346822ecdd5781ea8dd9c72a0d167e18c6e28cd51ebe18314bc1872a3f0
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=d2911d9b6da4c94e1e2ab9de7531e6490584499d38dc540dca4f2a6d34cdf475
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libfaultawait.so sha256=6053eef8ea14f1da735bd17d6636726eb14fa60b4938a7adbd39368519296d82
  - verify_step61.py sha256=7a3af1cd04dda2a16d79a4cdcbed147ae1e2f72650993ccad06b2f172c317e61
- Evidence pointers (full logs under evidence root):
  - observation-step61.md — unchanged Step 31 protocol, fixture/host delta, the ack→Faulted→getter-attempt→caught-threw causal chain, per-resource exactly-once cleanup, controls/predicate, preserved verifier first pass and explicit non-claims (other orderings, migration, arbitrary accessors, ABA, forced-GC cleanup safety, measurements/mixed).
  - logs/run-faultdiag-001.log, logs/run-faultdiag-002.log, logs/run-faultdiag-seed0.log — credited traces (HOST_ACK_RETURN -> HOST_FAULTING_GATE/GATE_DONE same Task Faulted -> CLR_CONTINUATION_ENTER -> claim/probe_after -> TASK_FAULT_QUERY -> DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultdiag faultKind=2 faultCode=31061).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions on the same library (31031, messageDiag=ok, no getter attempt; no diag credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + diag_predicate61.py — same-executable predicate receipts (4 accept / 6 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 98/99 (sole failure its own preservation check); no verifier fixes, candidate unchanged as recorded in observation §6.
  - logs/verify-step61.log — 99/99 PASS; logs/compat-step61.log, logs/task-start-compat-step61.log — backward-compatible PASS.
  - do-report-step61.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 61 candidate at N=61/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible async fault after a confirmed yield — the actual Kolt await suspends on the pending real Task<int>; after the proven yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; diagnostic extraction is protected and does not depend on the problematic accessor, so the diagnostic failure neither substitutes the original Task outcome nor disrupts its delivery through the native ABI. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31 artifacts (fault branch before result extraction, single cmpxchg claim; pre-lowering IR identical); the product delta is the fixture (`fixture-faultdiag/Reader.cs`, sha256 `92dd4a60…ac28a`) and the host (`host/Program.cs`, sha256 `76fe3328…3fed93d`) with mode `faultdiag` and a protected Message read.
- ASYNC-DIAG-1 evidence (judge from saved traces, no reruns needed): after the proven yield (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 Pending loop dispatches, `HOST_FAULTING_GATE taskStatusBefore=WaitingForActivation acked=1`) the gate faults the SAME Task (`HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1`); the actual registered CLR continuation enters with `antecedentStatus=Faulted` on the same handle/taskId/token — the Faulted state is the antecedent Task's own, not a native-status injection (the generated fault branch is selected by `TASK_FAULT_QUERY status=Faulted`). Fixture presence alone is not credited: the traces bind source, generated IR (fault branch, no result access), fixture and runtime events to the same Task/frame/yield.
- ASYNC-DIAG-2 evidence: the real managed continuation directly calls the native C ABI trampoline with the opaque token; after the single synchronized claim (origin=1, exactly one stage6) the same generated frame resumes exactly once, and the native caller receives exactly one fault belonging to the original Task (`RESULT=OK mode=faultdiag result=-987654321 faultKind=2 faultCode=31061`, faultExtracts=1, resultExtracts=0/bridgeResult=0, no false success/cancellation and no managed unwinding through the ABI — `CLR_CONTINUATION_AFTER_TRAMPOLINE` returns normally). Diagnostic independence is shown, not assumed: the Message getter is ACTUALLY read on the async path (exactly one `DIAG_MESSAGE_GETTER_ATTEMPT` printed from inside the getter, on the continuation thread, ordered after `CORO_PROBE_AFTER` and before `TASK_FAULT_EXTRACT`) and its throw is caught protected (`messageDiag=caught-threw`, fallback `<message-getter-threw>`, second exception `System.InvalidOperationException`/`second-exception-from-Message-getter-step61-diag` recorded; code 31061 bound to the original `InteropProbe.BadMessageException` type). This distinguishes a caught Message-read failure from an intentional decision not to read it — had the getter not been read, the attempt marker would be absent and no caught-threw claim could be made. The plain fault regression on the same library (31031, `messageDiag=ok`, no getter attempt) shows the diagnostic branch is distinguishable on one binary.
- ASYNC-DIAG-3 evidence: the rooted Task handle is released exactly once by the generated fault segment only after fault extraction (second host probe ret=0/Missing, releaseCount=1); diagnostic data is extracted before that release; the token remains valid until its release after the exactly-once child/parent destroys on loop owner A (tokenRelease=1/0); a live reprobe is refused (stage9, claim/resume_count stay 1, no second outcome) and retired-token entries are refused without dereference (stage10 x2, INT_MIN, retiredClaim=1 unchanged) — no repeated resume or retired-token access in this ordering. Full argv/cwd/exit/UTC, dotnet 10.0.401, gcc 11.4.0, pinned user-local LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH and target x86_64-pc-linux-gnu are preserved per run in `logs/`.
- NOT proven and not to be credited: other async orderings (`before`/`inline` fault delivery); migration on the fault path (the continuation thread difference is a consequence of the Step 31 claim protocol, not migration evidence); arbitrary diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads — only the `Message` read is protected here); cancellation on this path; concurrent ABA/token-pointer reuse; general cleanup safety under forced GC; races of completion/cancellation/release/destroy; timings/measurements or a mixed synchronous prototype; A-to-B acceptance (remains with the Step 29 after-yield scenario). Results are limited to the exercised scenario and environment (single loop-owner thread + one pool continuation, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14, gcc 11.4.0). Executor verification is verify61.py 99/99 PASS exit 0 over saved artifacts (runner first and only pass clean failures=[]; verifier first pass 98/99 was solely its own first-pass preservation check, preserved under `logs/first-failed/`, no verifier fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the pending packet was built after `freeze_status61.py`/`copy_checkpoint_freeze61.py` were authored, so both scripts ARE among the packet pins (sha256 `e19b2125353e8e7eb412dfe6a8d6815ddbdf4eae262640622f8a4ea9932d36bc` and `937929f05347831cb7a3f46eeff436b700e8a01960293bd46598ea3e35f11435`, re-verified live at packaging); the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step61.log` sha256 `b8b15739e2420788da988df4c3c9a0cf121970e4fb3d3611ee68ace8590b3c14`, binds `source_sha256=144912bcfa95efa37aa7e18d632c04c0fa8fcacb6a960bcf015a3e7c60ee7f2d` with cp/cmp exit 0). This receipt's own builder `make_ready61.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
