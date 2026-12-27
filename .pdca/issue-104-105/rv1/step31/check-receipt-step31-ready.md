# CHECK receipt — Step 31 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=31/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-31 freeze checkpoint pair (N=31/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: eabedd85fd82d8f2e0d1d29cdbcd37b272504fd28bdaebe28c6d3b402a1f4e00 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1330866/1330866; mtimes 2026-12-28 00:28:31 +0500 / 00:28:37 +0500.
- Git: HEAD 2b7842d99 (step 30; server branch verified at same SHA via ls-remote earlier); only status file modified-uncommitted; no step-31 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to eabedd85…a1f4e00, superseding 9e4b27e7… pair.

Proceed with independent CHECK of the frozen step-31 candidate (a real Faulted CLR Task transitions Pending→Faulted after yield confirmation and produces exactly one terminal native fault without a managed exception crossing the C ABI boundary; executor checks 91/91 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 31 boundary (complete, verbatim)

# PLAN — открыть шаг 31: передать ошибку CLR Task через native ABI

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 30 закрыт (`N=30/r=1/n=1/3`), чистый HEAD `2b7842d99d3b11150af07331fc7fc73db97de8f4`. Приняты три управляемых порядка CLR handoff. Прогоны с `Faulted` Task не подтверждены принятыми материалами; наличие fixture или кода адаптера их не заменяет. Приёмка миграции шага 29 остаётся ограничена успешным completion после yield и не переносится на `before` или `inline`.

## Результат и приёмка шага 31

**Один воспроизводимый путь ошибки:** реальный `Task<int>`, ожидаемый сгенерированной из Kolt корутиной, переходит из pending в `Faulted` после подтверждённого yield. Нативный вызывающий получает один исход ошибки; managed-исключение не пересекает C ABI через unwinding.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-FAULT-1` — из `105-P1..3`, `105-E1..2`, `105-D1` | Фактический Kolt `await` приостанавливается на pending Task и возвращает управление loop без ожидания или polling. После подтверждения yield fixture завершает **тот же Task** исключением. Его CLR continuation напрямую вызывает native C ABI trampoline с opaque operation token, и та же сгенерированная frame возобновляется ровно один раз. | Исходник, generated IR и события запуска связывают Task, yield, `Faulted`, token и фактический resume. Это отличает путь от инъекции статуса в native host, ошибки регистрации и managed-only обработки. |
| `105-FAULT-2` — из `105-P3`, `105-E2` | Сгенерированное продолжение получает исход ошибки через ABI; нативный вызывающий наблюдает ровно один терминальный fault, отличимый от success и cancellation. Исход связан с контролируемым исключением fixture. Нет необработанного managed-исключения через C ABI, падения процесса или ложного целочисленного результата. | Наблюдения при запуске связывают исключение Task, его представление на межъязыковой границе и исход для native caller. Один ненулевой exit code не доказывает перенос ошибки. |
| `105-FAULT-3` — из `105-P4`, `105-E2`, `105-D2` | В этом сценарии Task удерживается корнем, а данные ошибки, token и frame действительны до последнего использования. Освобождение приобретённых ресурсов однократно, без повторного resume, concurrent destroy или использования retired token. | События владения и освобождения связаны с тем же Task, token и frame. Фактические команды, версии, target и exit codes позволяют воспроизвести сценарий; вывод ограничен этим порядком. |

DO выбирает исключение fixture и его представление на ABI, CHECK — доказательство. Сохранить принятые Task-only, fast path, pending success и handoff-пути. Для managed await сохраняются прямой trampoline без libuv wakeup, выделенного ожидающего потока или Kolt scheduler и принадлежность loop-affine операций владельцу loop.

**Не засчитывать** отмену, fault при других порядках, миграцию на пути ошибки, гонки completion/cancellation/release/destroy, защиту от ABA, GC-стресс, метрики или смешанный синхронный прототип. Отказ обращения к retired token в проверенном сценарии не доказывает безопасность при его конкурентном переиспользовании. Все исходные требования #105 остаются обязательными.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений принятых артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=30 → N=31` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 31 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 31 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 2b7842d99d3b11150af07331fc7fc73db97de8f4.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 31): .pdca/issue-104-105/rv1/step31/.
- Counters (from status): N=31, r=1, n=1/3; contract rv1. Step 30 closed N=30/r=1/n=1/3 @2b7842d99d3b11150af07331fc7fc73db97de8f4 preserved (accepted three controlled CLR handoff orderings after/before/inline via single synchronized cmpxchg claim, seed+35, DT_TEXTREL confirmed non-blocking; Faulted-Task runs NOT established by accepted materials; step-29 migration acceptance remains limited to successful completion after yield and is NOT transferred to before/inline or fault path; #105 whole NOT accepted, campaign not done); outgoing Step 30 writer ses_d471a5c14ffeq4xmDoQL5NzSd5 idle/manual, no live handles. Step 31 opened by fresh sole writer ses_d470c04f8ffepuYeOQem3eu1zX against primary-attested boundary pair sha256 9e4b27e730ba9b206720d2134fe854d94be33e85de181031ee0329903d0dbfb9 (cmp exit 0, 1303914/1303914). Defect history for Step 31: none (no prior CHECK/fix/recurrence); campaign history preserved (accepted Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 31 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Passing a genuinely Faulted CLR Task across the ABI without a managed exception crossing the C ABI boundary (105-FAULT-1..3): real Task<int> awaited by the generated Kolt coroutine goes pending -> Faulted only after the proven yield acknowledgement; direct CLR continuation -> native C ABI trampoline via opaque token wakes the same frame exactly once after ack with one terminal native fault outcome tied to the controlled fixture exception, no result 42 and no success/cancel confusion; handle/token/frame retained to last use, exactly-once claim/release/destroy, previously scoped retired-token protection; no credit for cancellation, fault at other orderings, migration on the error path, completion/cancellation/release/destroy races, ABA, GC stress, metrics or mixed sync prototype. Retained Task-only, fast path, pending success and handoff paths preserved; on managed await direct trampoline without libuv wakeup, dedicated waiting thread or Kolt scheduler, loop-affine work stays on the loop owner. Full #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-FAULT-1..3, from 105-P1..4/105-E1..2/105-D1..2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_fault_native.py` (successor of accepted Step 30 compiler, preserved) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/fault/Step24 assemblies). (2) Generated protocol: Step-30 single synchronized claim point retained (internal @kolt_token_try_claim_resume, the module only cmpxchg on token+24, also exactly one in lowered IR; both entries retired-check by pointer value before any dereference, seq_cst flag store, fence, claim; deferred stage 4/5, claimed stage 6, refused stage 9, retired stage 10). Step-31 addition is exactly one expressive step in the resume segment: probe_after first, then kolt_clr_task_is_faulted branch BEFORE any result extraction. Success branch extracts/releases/computes seed+value and stores fault_kind=0/fault_code=0 (+72/+76). Fault branch calls kolt_clr_task_fault_code, releases the handle exactly once, stores fault_kind=2, fault_code, result=-987654321 (+16) and never calls kolt_clr_task_result_i32 and never computes seed+value (verified by block inspection of pre-lowering and lowered IR). (3) Host fault ordering on dedicated loop-owner thread A: generated coroutine observes the task pending (single is_completed query completed=False), registers the continuation on the opaque token, probe_before on A, genuinely suspends and returns; host then proves the yield acknowledgement FIRST (kolt_token_ack_yield -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0), pumps 3 loop-dispatched items while Pending, and only then faults the SAME task via fixture FaultPending() (TrySetException InvalidOperationException kolt-step31-fixture-fault; HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1). The CLR continuation enters on a threadpool worker with antecedentStatus=Faulted for the same handle/taskId/token, calls the native trampoline directly, claims the single resume (origin=1), probe_after in the same frame/token on the continuation thread with A alive; the fault segment maps the stored exception (TASK_FAULT_EXTRACT status=Faulted innerType=System.InvalidOperationException innerMessage=kolt-step31-fixture-fault faultCode=31031) without accessing Task.Result, releases the handle, and the trampoline returns -987654321 normally to the managed continuation (printed after the call). Runs: fault seed7 x2/seed0/seed10 all exit 0 with result=-987654321 faultKind=2 faultCode=31031, resultExtracts=0 bridgeResult=0, exactly one claim/resume/probe pair/fault extract, live reprobe refused stage 9 with the same fault result, destroys/token-release/handle-release exactly once, retired probes of both entries refused INT_MIN with unchanged retired claim snapshot; process exits 0 with empty stderr and no unhandled-exception text (the terminal fault is carried by token/ABI values, not by process termination). (4) Controls earn no fault credit: after-mode success regression on the same executable/library (CompletePending; result seed+35, faultKind=0 faultCode=0, faultExtracts=0, bridgeFaultCode=0, exactly one result extraction); fastcompleted same module result 42 claim=0 with zero fault queries and no probes/registration; obtain Task-only bridges 1/0/0/0/0, pending after return+GC. (5) Same-executable receipt: fault_predicate31.py accepts fault traces under fault (exit 0) and the after trace under after (exit 0), and rejects cross-mode traces plus fastcompleted/obtain controls (exit 1) although the after trace prints result=42 and the fault trace prints faultKind=2 (logs/regression-*.log + regression-fault-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (fault mode) invocations=1/result=-987654321 faultKind=2 faultCode=31031 vs nocall invocations=0 no BRIDGE_ENTER (host MODE differs fault/nocall because entry ABI differs; recorded caveat as in Steps 27-30). (7) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet TrySetException transitions to Faulted, Result on a faulted task throws AggregateException; fault extraction therefore reads Status/Exception only and managed fault callbacks never throw), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-30 artifacts hash-checked unchanged. (9) First runner pass exit 0 failures=[] (no preserved runner failure); first verifier pass 89/91 and second 90/91 were verifier region-extraction defects only (delegate declarations matched instead of method definitions; fault-extract region cut before its method), preserved in logs/first-failed/, candidate unchanged; final verify 91/91 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs and no polling/synchronous wait for resume delivery (single is_completed query; fault path performs no result extraction at all).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d470c04f8ffepuYeOQem3eu1zX. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step31.md sha256=d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8
  - do-report-step31.md sha256=c507abc1e916c840071a8cc8e264ccca9e4901b02b80cde7dfd346331e5cea89
  - run_step31.py sha256=8c66272a50794d62ac12fb7b79d5977a4b2e48959fe1be36f412eb5215dec6b1
  - verify_step31.py sha256=9ecefb2e809f81943e3174a1902c64dd0dea6b4ddacaab3bcb57ba4ae909fcbd
  - collect_compat31.py sha256=dbf6b3200728e94daae9604d74e9d509a2c35ddf243206428b0fbe2386cd7380
  - fault_predicate31.py sha256=98ff5de9f3130a4ccff52b90e0574abb9fdc4484483967d826c5fa96595659ee
  - open_status31.py sha256=5a9bf1ca4300e1d8f6bb1f006c116d300d020ac413a731c2716e0e9b618f6d23
  - scaffold31.py sha256=a1fea2ee6e616b0317ee24cbbb067228ef602f784790a0adb78a3f284a06119f
  - adapt_host31.py sha256=7b069abed8a893324094509485769990221be336641ab4df9b94ed9e2988fabf
  - make_packet31.py sha256=67ae4095f8339043df4c811654d919bd2413dae22e05f7d12b16a6fd178ca637
  - compiler/kolt_fault_native.py sha256=0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0
  - bridge/bridge.c sha256=e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5
  - host/Program.cs sha256=042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step31Inspector.csproj sha256=8a147b7c1f2d34a77131689f64355d54da09c6dc58f94e883b13f85b6cae1161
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
  - build/faultawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/int-v1-lowered.ll sha256=9b75ced0e3c223e262f294c9c8e32045d9e6005cd670e896fa9f7eac96d9189c
  - build/int-v1.ll sha256=8299938ae73d7faadf5e48551e2f675d0d8fbf39cfc6b459bc2f2bcc7ff9d8bc
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=df5244a2bb479ec57e7bf162682ec4c61b4c9c7109f30cef2922c4607cb5b55b
  - build/int-v2.ll sha256=e94599610bfade8223620550b5e4e000e64c26f40bfa3757b35eeb3e13e343c2
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libfaultawait.so sha256=e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=a666527ba5e0377091e24697561611aa649bc8ad07d9ef951bd7f2e57f3a7bb4
  - build/migrationawait.ll sha256=5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad
  - build/migrationawait.o sha256=da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=bd9b38e6ca6c74cc68170a9cf094c33e0d66c1c6b02961df5ccb6724536a2577
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=c0af6d61c387bbbb806995421fabbcc9feaa66388267752fc113185c7d1e7521
  - sensitivity/preserved/call/fast.o sha256=5bce8b0cb59501742ef7470aec0ebe8459e9eab474644de646eab172258d5fdc
  - sensitivity/preserved/call/libfaultawait.so sha256=af89d198b13cb0f154a38347eaf15c2c4bf3cfd452ca8dee79c4e35d8e7231b3
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=922554f76539e439d3a8901638bd5ed4f60f481711bb0bd9439c800dc3c2138b
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=d2911d9b6da4c94e1e2ab9de7531e6490584499d38dc540dca4f2a6d34cdf475
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libfaultawait.so sha256=6053eef8ea14f1da735bd17d6636726eb14fa60b4938a7adbd39368519296d82
  - logs/artifact-manifest.log sha256=6818631c106c6232c610347e60a6f2323df72d2b03a22a7c4c8d748415343f78
  - logs/build-fixture-completed.log sha256=4833ce287c3c1b9659d2bba285adf0685fb8f376eb7b2a26c05ee063cd038e2d
  - logs/build-fixture-fault.log sha256=141c6e1b9bddc065df206b6bdee5aa12e65cd195f0bf28aac24d3f66ef75f223
  - logs/build-fixture-pending.log sha256=28e09c5232f010e64941774147ff0e6b86782764af44404f53bd58d11865a21f
  - logs/build-host-completed.log sha256=bbe49483648358da51438e04cf61cd1ee8557d7707fb24767332605c7c105333
  - logs/build-host-fault.log sha256=55f0537fee2a71d2b23cc5c24f1e2900e9cf5a3b8a8c0a1b178bdd77df3245f2
  - logs/build-inspector.log sha256=8f70788944eafb0b1220036145a425b3909d5a674c5966690abafd1b84341910
  - logs/compat-step31.log sha256=cc745b8b630976c6a8d0cff04cd1531790b4db7405122b8515ff32f68f107d8a
  - logs/compile-int-v1.log sha256=65a2c4ca16324b4119d5e3bc1a586683ce2bace617a96a417c8f88ba1dab63ae
  - logs/compile-int-v2.log sha256=03eb6205655174f6f6fe69b8bbd0073f4f04a81211e1adaf71b491e691823a0a
  - logs/compile-migrationawait.log sha256=903a898bc9054d750696888db5295f6a5a2dcaf031cda00990776e3f14b39892
  - logs/compile-no-metadata.log sha256=405943595d1278ee33a1c22332f30a9fb923d667afa7321e07a900e3519bac23
  - logs/compile-sens-call.log sha256=e67de82b1fc06782f7809629ebe54eda3cf7bf2afa06d3428872321ccecc2e8c
  - logs/compile-sens-nocall.log sha256=49f24daea9747db32c24df1dd836abf185ce384d79d0647ed3ea7ee2e01d1ce1
  - logs/compile-tampered-metadata.log sha256=3da2da000471ef9ed3632145815a7155ba3454021ed93f995b53979dd2e234b5
  - logs/compile-u-await-in-return.log sha256=2e05681252084b503978e88c817f1d5e84969fead726b05ede9ff28163239cbf
  - logs/compile-u-await-non-task.log sha256=92ee10d347b0e181fbdb6a2bc797e163be528a252975b08ce2bdd1c7cbd1c798
  - logs/compile-u-other-member.log sha256=70d730aca4ab40f536ba8c7589a51e700e7f26f68b5a570be130a97c9d4aad19
  - logs/compile-u-suspend.log sha256=60aee1ed21bf006aa003e008505628707d1e9fa82da079300604a21f45723f3e
  - logs/compile-u-suspending-call.log sha256=6205db2c13ca2c0eebf3ce32a07757076b680184a11d87ec9c10210f96fb6ffa
  - logs/compile-u-task-as-int.log sha256=89a6a7b57c1a017efd892a8ee9b7862f8dc894dee28d2f96fe0bdcae0783688c
  - logs/compile-u-two-awaits.log sha256=6bdd5c6cfb9e480624910316a154018398b8569c9daa9581a832390e8d32a100
  - logs/compile-u-unknown-call.log sha256=929f3a6600029685ee0f2fd9b5dc32460227ec49b2b8440e190ef8b09635542b
  - logs/env-dotnet-version.log sha256=75b0dc32acd6d7b4fd6474df857b5a326683dc7e917bdc338813cb19b8e9820e
  - logs/env-gcc-version.log sha256=0a459189550f47d12d9855486e9b380eecd6f92ba9a64c1282ed525c7d5ba68e
  - logs/env-git-branch.log sha256=4556748e11beb4459c0d7f0b5d216f70d9d70f3d7cfefe7924da1b5ffbd3a424
  - logs/env-git-head.log sha256=9ac382703dc2eaea940c96d7d20e32716607703ecf8908f363c99c71be6773d3
  - logs/env-git-status.log sha256=6ee7b227185b071bbc641150e6568fdd3b69ce74fac4910fb0e9a74833e37897
  - logs/env-git-toplevel.log sha256=98cd83c94c74b834722a9195dc8430dfa9e794d72c6c4c8ce44add380d27275f
  - logs/env-llc-version.log sha256=11bf5538aa445adccc7f5b09197819d64244b5d956ef50a019bfc6cdfda7c1d9
  - logs/env-llvm-config-version.log sha256=ea23351a6362a016ebcdf9f4863db1e41d420236fdf713913f40ef921d46753e
  - logs/env-opt-version.log sha256=1686b78e4ea57360712f213d125fb958b4bd00d5fcd12a48f0354444eb29a460
  - logs/env-python-version.log sha256=115379baee9373287ec97debcfbebf416e3d477cb6ac25de3c2f83c88dbed43d
  - logs/env-tool-identity.log sha256=0c2931a9f28caa09b8cf40dfd430004e3e032009e0b522476bbf990bda509e59
  - logs/fault-summary.log sha256=61bd1f39776194117cf21993d5d87acacf6f9b286c5db9dc7ae9c3a0c1385658
  - logs/int-summary.log sha256=4af4e1f2022a4321e7ba9e7ebaf1e7f786ea5fd750b4f36f688418edf3ed3109
  - logs/link-int-v1.log sha256=686e5324da90b62162fa255696659c248e376f39f79ec0c3f4d8503fbff7cee2
  - logs/link-int-v2.log sha256=722af9c7d2bef8ba385b0b093ee8e1966c4c26654ef7b68d155a602be41eecbf
  - logs/link-migrationawait.log sha256=85b01d6aaa97bdc720b2e4719e5e3eecc3354c0fac0d692c0006216163a70ba2
  - logs/link-sens-call.log sha256=95ad777219d599411b6c96e65d880650c187193fb5411051fd1200efa5afc2ad
  - logs/link-sens-nocall.log sha256=682c00b6955adc69da481eaa868811851bdf16b5b90008c0131accacb4820bba
  - logs/llc-int-v1.log sha256=f82b8e760736bf648ed650b6e16482208f70932e89eb8ff21a9630003b800e0b
  - logs/llc-int-v2.log sha256=c7b4fee49a965eb11351028254b390f1c87e21627ecf482e28a84d7f2555565c
  - logs/llc-migrationawait.log sha256=da0228ce5d8a0ed5e9800a667895c05293944f942847eef83c1838b630d19188
  - logs/llc-sens-call.log sha256=0c947b98f390143527d0c6a33e342455a23042672c273a9b7b3eae800b51e5db
  - logs/llc-sens-nocall.log sha256=7abec3c3ede3a1ab91a461b0fdad397f345e247f38ae21ef40e0d3d4d02b8ae6
  - logs/metadata-blob-compare.log sha256=f329b2943ba5650fdc7a61a66af3a4faf212123f44059ced949fb85f4dc7cbce
  - logs/metadata-inspector-completed.log sha256=9c1755729d8faba9fb20733972e2623b954178d17090c147ead48727a1bc79fc
  - logs/metadata-inspector-fault.log sha256=4d7b9d564ef9935ff4c23f4391006458f6a640162ecabff56ae6d51e57071b26
  - logs/metadata-inspector-pending.log sha256=b19ce7e7c79af222e4693988a8d1c0fef37254d93b90c8b0af7f458a9a1dcc9e
  - logs/metadata-inspector-step24.log sha256=030ea22c6a21c7930202b974605adbaa20f3f080e413e643defc13592eaeada8
  - logs/nm-int-v1.log sha256=9c251c8194d481109b73c5ed4965f87db3bbd845abed81083ef4bd32ff4abd9b
  - logs/nm-int-v2.log sha256=b948f36999393cb42e5e4d3903cc203f7d16216ab7d5d95a353c524deb686a99
  - logs/nm-lib-migrationawait.log sha256=c885204d67c5192ae993c1c1d735656f1e52dca106dca1dda6ec48420afd012a
  - logs/nm-lib-sens-call.log sha256=baf6d6c12167e160c7158c06889b83995e72428e014f805fda9f2bde60aa86ff
  - logs/nm-lib-sens-nocall.log sha256=f62919e6c6a29692e4932ffc6030b0185f9b6e9bf8c265910301053d2be6dfe5
  - logs/nm-migrationawait.log sha256=6d920e1b118547a5d7946c19d9e654543d087375c6b4969a5fa45e49c18aa762
  - logs/nm-sens-call.log sha256=5ea40aa7657514b2b1a0aee24bb473c2d6b0ea6e84852bfd87a5264aaec15cfa
  - logs/nm-sens-nocall.log sha256=5576bee2c6e6cf4edeb7c501e44d615f0dacee321b0111bcde5c85f43a6a3fe0
  - logs/objdump-migrationawait.log sha256=5b4a6d720bbbf88b33594f7503fb3160c58ffe493c58f33abbdd946559d24ebf
  - logs/objdump-sens-call.log sha256=76f06985a41a9597853d7e277a201bd21140130d07fe56085e2bfa2a93e6af11
  - logs/objdump-sens-nocall.log sha256=47c8d8cd4b78196db40649696d6de721fb5f7bb55c73c663309e2eb075b143ce
  - logs/opt-lower-int-v1.log sha256=99876131115637198464afba3ef21463890b349701e3fe6c20905dfaf2fc9264
  - logs/opt-lower-int-v2.log sha256=a0ee001316c7cc050b2de3ea77022702337a27e29da48daa75a458b314a02eec
  - logs/opt-lower-migrationawait.log sha256=b3c99c85c346f46b3651e44f529e65af0899df8dade1d7f84c2c222b661516ee
  - logs/opt-lower-sens-call.log sha256=743895aa84028f69e6b5200f8b4f8db29928dd278de4db2f90672091fcb35451
  - logs/opt-lower-sens-nocall.log sha256=1eda4e1fc4fd8105ab1f43e2125563b851e5ade4fb5e8b31c91ce8ebbf1234f4
  - logs/opt-verify-int-v1.log sha256=4d6fb8b8486bfd3dd153f03d162ad86651f9744a4606fbb6011367c5bf628826
  - logs/opt-verify-int-v2.log sha256=095d078296b9ec7b7bd44404edb5da0fa85b4f55b4475e6ac057214dfd5f182a
  - logs/opt-verify-migrationawait-lowered.log sha256=a51830bff7326e38d4d0c15452b3f18fa80c8e19a97495c3ababc4670e271a21
  - logs/opt-verify-migrationawait-pre.log sha256=0b27f129688ad4c9489a982dfd6dd9761d3ebe4b70ade91ddee183e1bb7efa71
  - logs/opt-verify-sens-call-lowered.log sha256=6cc57f1be86b247691bcb3ff33055ddedb5600cb5db4b0ce600da2c687b2e55b
  - logs/opt-verify-sens-call-pre.log sha256=bfcd861eb51e99ddbdbe3b10981a251a74950b2c1f073be3c748a9dfbd432095
  - logs/opt-verify-sens-nocall-lowered.log sha256=4cc90f7dbb08d33662b4e50f308e0adcc8ff82e8cc366633b45779835b1b6368
  - logs/opt-verify-sens-nocall-pre.log sha256=31bacfa9bf0949f66c6a1ba752bc9cbbef4f16dcd96ba87f531b1c1498f33360
  - logs/regression-after-on-fault.log sha256=c3e185e3e982d7aaadf1b9dd0aec6e29593aec1acaa72b55a033e96d51d08651
  - logs/regression-after-seed7.log sha256=6d6210c243e11f1e4691ae80f37a8700cc724f49129ee05074cf9f5923fb5277
  - logs/regression-fault-001.log sha256=1a77b4b65fa50de359425fe1b42a8e36fda9bceb95e107d91949eae4ea45a273
  - logs/regression-fault-on-after.log sha256=68767f6f5e4f4895349e7cd4a8a878496d294962c796bee05d7d62b5c133df17
  - logs/regression-fault-on-fastcompleted.log sha256=8fbb99c8624c55871b3d5b5c114f1477cea237abb4765c8e64c18f169a72fbb8
  - logs/regression-fault-on-obtain.log sha256=222da14986b45e7ea7dccad29f949bf53300050c5da70412eeda5c31bcc97359
  - logs/regression-fault-seed0.log sha256=69646ffc6f61a7b19e9a16333110dd3a191a5ca45949a56971d03f335480647c
  - logs/regression-fault-summary.log sha256=e9495238828bd8a47c9326aab95a6556d830926cfd8fa00e2fa60362b227e187
  - logs/run-after-seed0.log sha256=292df479c5d37b60c0b599d27fc28791b41a65a6f4e9cc20edb0071fed8ab432
  - logs/run-after-seed7.log sha256=6a37b3db3b5be00ba95ae888481a77febe368ff72b71525d2589b081d908565b
  - logs/run-fastcompleted-001.log sha256=894a580396ae1cdd0e63481418aa670620a3edf07b33d07001b5050e70b2c512
  - logs/run-fault-001.log sha256=ec43faf43d67d4077a118fd488bca94eb954f6fda57207e288f0164e29c90a26
  - logs/run-fault-002.log sha256=1573042831bf27b5e0207bce892ab6c038ee4926395591b0119c55f58a203f8b
  - logs/run-fault-seed0.log sha256=a3a94f83937678be3a92bb290d3f151c4d350658ac0dc0c0c4054e09da82feea
  - logs/run-fault-seed10.log sha256=218796c02540472a10e42f270a86a67a1f83db077dbe6972ad32871ee6770a7e
  - logs/run-native-int-v1-01.log sha256=347ed21eb9103ccbb39dda055bbba99eef37cf4e4b99266caff5aa7102efa9f4
  - logs/run-native-int-v1-02.log sha256=22fc376ce2f73a28ed33660665db1be3c53a0b712c92b92dc541465329009225
  - logs/run-native-int-v2-01.log sha256=9c796dcba2724c9856f62b1e80468085d89313c8cc278de3f5a189d84d4fd957
  - logs/run-native-int-v2-02.log sha256=e2c5b8f97a046570f2cb6f02a5abd357fb6877e9ecc55d23aec0879d3e8d9e87
  - logs/run-obtain-001.log sha256=d5e028b9755521b4c4048c5536e0a5b778c1bfa5823a0ca94861bf916642566a
  - logs/run-sens-call.log sha256=88f41b5af7c570ceb4aa2c8642b2b2d814366c8b7b2d9ea70a1e29b5a639633f
  - logs/run-sens-nocall.log sha256=2f7be3e5b9a4694b9578030dca8ae49f5938e3760324cd664c352f4eddfe185f
  - logs/sensitivity-summary.log sha256=d3ad2c1520c7ecafeb5e754be77081439e874a0dfda4f0edcc1a2a188a4bf87c
  - logs/task-start-compat-step31.log sha256=38b8723527d510ffc0e771a8864b7f1238188f3bede4d7f2e0011bb045be4765
  - logs/unsupported-summary.log sha256=885557457995669a2e2f5a388ff02a634fc59f06555193dc9e96cdbaecc7878d
  - logs/verify-step31.log sha256=d3a207820a3a18d18d72e9c206cc80870f54efbeb26e0d1c7b57640ea2c7ea75
  - logs/first-failed/verify-step31-firstpass.log sha256=f8b48c1dd01ef70443f99c532c5c2c61f97b6067df3d29bb5d15c93b14de36c7
  - logs/first-failed/verify-step31-secondpass.log sha256=9ba2b83c0070a484a45655ae7d33dac9618fe9b575394a39652edeb18bf39efa
- Evidence pointers (full logs under evidence root):
  - observation-step31.md — fault protocol (is_faulted branch before any extraction, fault_kind/code token fields, sentinel outcome), ack-before-fault ordering with same-task binding, lifetime/retired ownership, controls, predicate receipt, preserved verifier first passes, limits/non-claims.
  - logs/run-fault-001.log, logs/run-fault-002.log, logs/run-fault-seed0.log, logs/run-fault-seed10.log — fault traces (ack stage11/5 first, fault gate on the same task, continuation antecedentStatus=Faulted, claim origin=1, probe_after, TASK_FAULT_EXTRACT fixture exception -> 31031, trampoline_result=-987654321, reprobe/retired tail).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regression on the same executable/library (result 42/35, faultKind=0, exactly one extraction).
  - logs/fault-summary.log — all fault/after/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/regression-*.log + logs/regression-fault-summary.log + fault_predicate31.py — same-executable predicate: fault traces exit 0 under fault, after trace exit 0 under after, cross-mode and control traces exit 1.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first/second verifier passes (verifier-only region defects; candidate unchanged; first runner pass exit 0).
  - logs/verify-step31.log — 91/91 PASS; logs/compat-step31.log, logs/task-start-compat-step31.log — backward-compatible PASS.
  - do-report-step31.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the route, the fixture exception and its ABI representation); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly one controlled ordering is exercised for the fault path (yield acknowledgement proven first, then the fixture faults the same task). Fault before the ack, inline fault, cancellation, general completion/cancellation/release/destroy races, GC stress/concurrency, arbitrary CLR scheduler behaviour, and measurements are NOT asserted; no migration credit is claimed on the error path (the continuation thread is an observed consequence of the accepted Step 30 claim protocol, and migration proof remains the accepted Step 29 success-completion slice).
- The terminal fault representation is the DO-chosen ABI mapping (result=-987654321, fault_kind=2 (+72), fault_code=31031 (+76) for exactly System.InvalidOperationException with message containing kolt-step31-fixture-fault; other faulted exceptions map to 31030). Cancellation has no representation in this slice and is not distinguished by a tested run; success/cancellation confusion is excluded only by the distinct success branch values and the absence of any cancellation scenario.
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token) outside the controlled path (no token is allocated between release and the probes) is NOT proven, and refusal in the checked scenario does not prove safety under concurrent reuse.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `fault` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main fault traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after the fault outcome is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after ack/gate and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-30.

<!-- end CHECK handoff -->
