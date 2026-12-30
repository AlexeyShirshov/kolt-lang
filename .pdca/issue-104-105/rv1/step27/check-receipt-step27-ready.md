# CHECK receipt — Step 27 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Counters N=27/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-27 freeze checkpoint pair (N=27/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: f49320cd2569020eb8d79d54988600bdbf8bee599ce9373a92c1e9365d91b142 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1085565/1085565; mtimes 2026-12-27 23:06:17 +0500 / 23:06:21 +0500.
- Git: ahead 1 (step-26 local commit f61ca1d8c, not pushed); only status file modified-uncommitted; no step-27 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to f49320cd…5d91b142, superseding 3cd19bb0… pair.

Proceed with independent CHECK of the frozen step-27 candidate (native await fast path for an already-completed CLR Task: returned 42 from seed=7 and the same Task's result 35 without suspension/continuation registration; the suspension-capability conclusion for readValue and the direct caller is reported separately from fast-path behavior, Task-only form remaining non-suspending; incomplete-Task control finished without waiting or extracting a value; executor checks 90/90 as reported; pending lowering and migration NOT accepted by this step). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 27 boundary (complete, verbatim)

# PLAN — открыть шаг 27: native `await` уже завершённого CLR Task

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 26 закрыт (`N=26/r=1/n=1/3`), чистый локальный HEAD `f61ca1d8cb7c9216861c04741368175669532bd6`. Принят обычный возврат opaque handle к pending `Task<int>` из сгенерированного native-кода. Значение `35` затем прочитал managed-наблюдатель, не native `await`. Шаг 26 не переоткрывать.

## Результат и приёмка шага 27

**Один воспроизводимый успешный fast path:** фактический Kolt-образец `readValue` и его прямой Kolt-вызывающий компилируются в native-код. `Reader.ReadAsync()` возвращает уже завершённый `Task<int>`; сгенерированный код извлекает результат без приостановки и использует его вместе со значением, вычисленным до `await`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-FAST-AWAIT-1` — из `105-T`, `105-P1`, `105-D4` | Возможность suspension выводится из `await` у `readValue` и распространяется на прямого Kolt-вызывающего без ручной разметки. Task-only форма остаётся несуспендирующей. Исполняемый путь сгенерирован из этих Kolt-исходников. | Исходники и сгенерированный IR или эквивалентное свидетельство показывают различие между возвратом Task, `await` и вызовом ожидающей функции. Статическая возможность suspension не выдаётся за фактическую приостановку в fast-path запуске. |
| `105-FAST-AWAIT-2` — из `105-P2`, `105-D3` | Тот же реальный `Task<int>` от CLR fixture успешно завершён до входа в `await`. Его результат извлекается непосредственно: без регистрации continuation, suspension/resume, синхронного ожидания, polling или принудительного переключения потока. | Зафиксированные при запуске идентичность и состояние Task, выбор пути извлечения и обычный возврат отличают fast path от ожидания pending Task или результата, прочитанного за сгенерированный код managed-наблюдателем. |
| `105-FAST-AWAIT-3` — из `105-T`, `105-P3..4`, `105-E1`, `105-D3` | Сгенерированный native-код получает результат `35` и использует вычисленное до `await` значение из `seed=7`, возвращая `42` через прямого вызывающего. Task удерживается через opaque rooted handle до последнего использования; освобождение однократно. | Поток данных в артефакте и события запуска связывают runtime seed, результат **того же Task**, нативное вычисление и освобождение handle. Один напечатанный `42` без этой связи недостаточен. Команды, версии, target и exit codes позволяют воспроизвести сценарий. |

DO выбирает реализацию в изолированном прототипе, CHECK — доказательство. Недостающее lowering для pending указывается явно, без блокирующей подмены. **Этот шаг не доказывает сохранение frame при реальной приостановке или миграцию.** Обязательны прежние pending-путь, direct CLR continuation → native trampoline, оба порядка публикации/подтверждения yield, resume той же корутины на другом живом OS-потоке с проверкой `7 + 35 = 42`, ошибки, отмена, гонки, GC, измерения и смешанный синхронный прототип.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений принятых артефактов #104, production compiler/frontend/backend/stdlib, штатной сборки и существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET-инструментарий и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=26 → N=27` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 27 с `pdca-dotnet`.**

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

- Receipt kind: Step 27 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step27-pending-attestation.md` sha256 f8452651a7c82284ace3b4ea23182e88dd35dca0ee812fe591bd1db98dfb6ee7 preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every pin below was parsed from that packet and re-verified against disk at packaging time).
- Criteria sources: boundary PLAN inline above (105-FAST-AWAIT-1..3 for this step, from 105-T / 105-P1..4 / 105-D3 / 105-E1). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (pending await lowering and continuation registration, both handoff orders, same-coroutine cross-thread resume 7+35=42, direct CLR completion to native trampoline, failure/cancellation, races, mixed synchronous prototype) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD f61ca1d8cb7c9216861c04741368175669532bd6.
- Status path: .pdca/status/issue-104-105.md (sha256 f49320cd2569020eb8d79d54988600bdbf8bee599ce9373a92c1e9365d91b142, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 27): .pdca/issue-104-105/rv1/step27/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 27 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible successful fast path: actual Kolt `readValue` and its direct Kolt `caller` compile to native code; `Reader.ReadAsync()` returns an already-completed `Task<int>`; generated code extracts its result without suspension and uses it together with the pre-await `seed=7` value, returning 42 through the direct caller. The STATIC suspension-capability conclusion and the RUNTIME fast-path behavior are separate claims to judge separately (see below). Pending remains explicitly unsupported in this scope, with no blocking fallback and no migration proof. No pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- DO claims to judge — STATIC capability (source/IR-derived, NOT an execution claim): (1) Compiler `compiler/kolt_fastawait_native.py` sha256 b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1 is a general parser/emitter for the documented multi-function subset; capability is inferred by fixpoint over the call graph — `directAwait[f]` if f contains `val v = t.await()`, `canSuspend[f]` = directAwait or canSuspend of any callee. In `samples/fastawait.kolt` there is NO `suspend` marker anywhere (and a `suspend fun` probe is rejected exit 1 unsupported), yet: `readValue` directAwait=true/canSuspend=true; `caller` directAwait=false/canSuspend=true (propagated from callee `readValue`); Task-only `obtainTask` canSuspend=false. Evidence: `build/fastawait-capability.json`, capability comment lines in `build/fastawait.ll`, and the same-path nocall variant where the identical caller shape over a no-await `readValue` body yields canSuspend=false everywhere (sensitivity/preserved/nocall/fast-capability.json) — capability follows the source body, not a per-fixture marking. IR shows the structural difference: obtainTask only reads+returns the task; readValue contains the await lowering; caller is a plain `call i32 @readValue(i32 %seed)`.
- DO claims to judge — metadata binding: (2) A Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration. Inspector (System.Reflection.Metadata, metadata-only) over completed, pending and preserved Step 24 assemblies: resolved identity equal in all three — public static, 0 generic params, return TypeRef `Task`1` in `System.Threading.Tasks`, 1 generic arg `System.Int32`; completed raw blob `00001512390108` byte-identical to Step 24, pending blob differs only in the assembly-local coded TypeRef row byte (row 15 `0x3d` vs 14 `0x39`). Descriptor `build/metadata-descriptor.json` built from the completed assembly.
- DO claims to judge — RUNTIME fast path (actual execution, judged separately from the static conclusion above): (3) Generated IR `build/fastawait.ll` sha256 0555f97927f2e48c4afc88ea5b535c1270b693cdca1614f06d25674f032af34e: `readValue` = read_async -> is_completed query -> branch (completed: result_i32 extraction then task_release, then `add i32 %seed, %v3`, ordinary ret; pending: pending_unsupported trap + unreachable), `caller` plain call, `obtainTask` read+ret only; NO llvm.coro intrinsics anywhere; `opt -passes=verify` exit 0, `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0, `llvm-nm` T readValue/caller/obtainTask + U bridge ops, gcc-linked `libfastawait.so` sha256 79618df418466e03e198eff2419146b60f5d675562f79bf5491221a2661dd244 exports all; bridge `bridge/bridge.c` only forwards registered callbacks (no Kolt body logic, no CLR call). (4) Five completed-fixture runs (seed 7 x3, seed 0, seed 10; logs/run-fastawait-001..003.log + seed0/seed10, each exit 0, order machine-verified): the task is created INSIDE the generated call (invocations 0 before and after callback registration, 1 inside) already `completed=True status=RanToCompletion sameAsLast=True` — i.e. successfully completed BEFORE entering the await lowering; exactly ONE completed query and ONE extraction on the same handle/taskId; adapter re-checks `completed_before_extract=True` immediately before the single `.Result` read; bridge counts read/isCompleted/result/release = 1/1/1/1, pending-trap = 0; managed thread id identical at calling/callbacks/return (no forced switch); results 42/35/45 = runtime seed + 35 from the SAME task, added in native IR. No continuation registration, suspension/resume, synchronous wait (.Wait/GetResult/Task.Delay absent from host+bridge), polling (single query) or forced thread switch is claimed or observed on this path — judge the static canSuspend=true separately: it did NOT manifest as an actual suspension in these runs (ordinary ret, no coro intrinsics). (5) Handle lifetime: strong `GCHandle` Normal roots the same task (liveRoots=1 through query+extract; in obtain mode also through forced GC); last use of the handle is the extraction, after which GENERATED code releases it exactly once (ret=1, releaseCount stays 1); host probe second release ret=0, query after release Missing, release(0) no-op. (6) Obtain control in the same module (logs/run-obtain-001.log): generated obtainTask performs bridges 1/0/0/0/0 (no query/extract/generated release), task Completed after return and after forced GC on the same handle — runtime counterpart of the Task-only non-suspending conclusion. (7) Pending control on the SAME generated library (logs/run-pending-control.log): task `completed=False status=WaitingForActivation`, single query false, generated code takes the pending branch to `PENDING_UNSUPPORTED_BRIDGE … exit_code=87`, process exits promptly with 87, NO extraction line and NO generated return — pending lowering is explicitly unsupported; no blocking fallback, no polling loop, no continuation registration, and no migration is proven or credited by this step. (8) Same-path sensitivity (identical argv/input/output paths, signatures, bridge and host binary; only bodies differ): call body invocations=1/bridgeRead=1/result=42 vs const body invocations=0/bridgeRead=0/result=42 with no BRIDGE_ENTER and all-false capability — the printed 42 is not fabricated by host/bridge. (9) Preserved integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26 compilers, observations, fixtures and samples hash-checked unchanged. (10) Refusals/binding: eight probes exit 1 `unsupported` with no output (suspend modifier, task-as-Int, await on non-task, unknown call, await in return expression, Reader.OtherAsync, missing metadata descriptor, tampered descriptor). (11) Verify 90/90 PASS (logs/verify-step27.log sha256 2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab; first pass 85/90 preserved — verifier-only defect, candidate unchanged; first runner failures preserved in logs/first-runner-failed/); compat + task-start PASS, backward-compatible (delta confined to .pdca/).
- Counters: Cycle N=27, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step27/). Step 26 closed N=26/r=1/n=1/3 @f61ca1d8cb7c9216861c04741368175669532bd6 preserved (Task-only slice only accepted, #105 whole NOT accepted, ordinary return of opaque handle to pending Task, value 35 read afterwards by managed observer not native await, campaign not done); outgoing Step 26 writer ses_d476c309cffehcgp4mmVAYy3T3 idle/manual, no live handles. Step 27 opened by fresh sole writer ses_d47576f4cffeF5IoT97Waa0QDs against the primary-attested boundary pair sha256 3cd19bb0661fc244b0f0cfb9ed95c564c42c04484ef602888d70554ce507f7f7.
- Defect history: none for Step 27 (no prior CHECK/fix/recurrence in this step). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47576f4cffeF5IoT97Waa0QDs. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 27 fast-path slice; pins parsed from the pending packet and re-verified at packaging, plus post-packet bookkeeping scripts):
  - observation-step27.md sha256=eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058
  - do-report-step27.md sha256=0a9d75980f87d67f4bde84460e000f85360159efedeff30e7104b8d973564bf8
  - run_step27.py sha256=5ea14f17c1fb595cac197cd701d71f338c8f7d303ff9a8fab43bae91d7af1b53
  - verify_step27.py sha256=ab4e09ca840b6a87f98368b458de5667f71a962031b579b12faf7f68719100ac
  - collect_compat27.py sha256=d2ab7f8a9c7edcdaa17ec3f7705ddcfa18208d71af1292b9ee9b4f67027097b0
  - open_status27.py sha256=cfe14e817ddadbb8ddac4963b7fcbe9ec7e31631ce8b7f05a0346d1acfece6a7
  - compiler/kolt_fastawait_native.py sha256=b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1
  - bridge/bridge.c sha256=33fabb91fc9c9c903a5a9117c6ca3439ead63c8cce735043a02e020811a0e920
  - host/Program.cs sha256=cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3
  - host-completed/FastAwaitCompletedHost.csproj sha256=f6b61d0815950228fa3fbab25a7aacdc17ed87f607aaf6421778ae4b40e8b781
  - host-pending/FastAwaitPendingHost.csproj sha256=28a7e08be34ff7d3ef0c8b73138b9bf22ecf3bcb555ea2990e59fc63c19c4620
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step27Inspector.csproj sha256=4e949cfa9eecbff97873aeaa7a0c042f21e656073b62c96eac45944f565953a6
  - samples/fastawait.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - samples/int-v1.kolt sha256=c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626
  - samples/int-v2.kolt sha256=5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95
  - samples/u-await-in-return.kolt sha256=80f9b410f1c4aec15a70e071ee98b52247448eefda038c5da0b6e18309aa7944
  - samples/u-await-non-task.kolt sha256=2c2646b36caab9879b719957557bccaf23470a5f19bf783e52bc366b00424141
  - samples/u-other-member.kolt sha256=0a2237857d0c267fa78e0549a1b4ed2805bda37d1fd4e740d835dd41770476b2
  - samples/u-suspend.kolt sha256=ce2c8aa6a559d854d679c2356f15a059d392501bd18b186c9b3bc26854e1956e
  - samples/u-task-as-int.kolt sha256=b82c7985c7881d963d2e3cdf55ec59fd390ae1bb688472592786b60ef698af37
  - samples/u-unknown-call.kolt sha256=d069f67b79e70331d05a535f132436519095ca142d5787a836a7f4ef5cc3330a
  - build/fastawait-capability.json sha256=6c171a400364a2bab893b812050531ff7eeee7723be5c3df598a8d648d201ea1
  - build/fastawait.ll sha256=0555f97927f2e48c4afc88ea5b535c1270b693cdca1614f06d25674f032af34e
  - build/fastawait.o sha256=dbe77378a0f684491f63ae17517aee191c2fac919e59962e31c06a67a79db918
  - build/int-v1.ll sha256=0513884cd944e9e53740c109f5ea566cf6f5be3ba46913f95d13bd252cea7a26
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2.ll sha256=961ad26d4c7b4f8f243dddedb8e85317372f87d156412f90b9078e211180a342
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libfastawait.so sha256=79618df418466e03e198eff2419146b60f5d675562f79bf5491221a2661dd244
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=e2e324a512ce19dc0c87ebb66b4cfbed198241776107cb0e3addea9f05302dd6
  - sensitivity/preserved/call/fast.o sha256=f41cee64dd224f1233c695aca71c395f304f4a685b98a56caa32fc7502ffb4a1
  - sensitivity/preserved/call/libfastawait.so sha256=d5a82cf170f16d7a44c7da38042d1170e7f103881e49932ffe0f1555de7682f8
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=b902250ebd18db0de0a11ddc5235b8531d131f56ce897dcd71fffbe635ea0f88
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libfastawait.so sha256=00ef27c143b7a5aa4c944188b4802461be2a0c29687552e3f88a408f24421797
  - logs/artifact-manifest.log sha256=594eab849b6dec42221369e902afd3aa5e7d1801245872dd77a66535313543e7
  - logs/build-fixture-completed.log sha256=412849cab640bb324202de9f9030431c95bc4c752b001a9992994a0eea3b59d0
  - logs/build-fixture-pending.log sha256=cc0b1207ae64352b59934a7abf08ab4cd2fb5c48ce07e018b1c05556ff484260
  - logs/build-host-completed.log sha256=0e28149da56fdb9e8ddb576f3c28976f3d806c9b8ae2134292fe2a065150f4e6
  - logs/build-host-pending.log sha256=4cb3a8126c394fd2c3131797ef324e65c10198e33428e77552a7772ff1904ae7
  - logs/build-inspector.log sha256=f784ed8051765f93f31cfd77f418a7b87e88236e9573ffc3b7a59e38aa00fb71
  - logs/compat-step27.log sha256=dcb4500467bf589ac39c5d361d9ab4a8f2940706b7db1e7293ef1a60a441597c
  - logs/compile-fastawait.log sha256=a753e52f31f70c5f9303bd78cf396396632f064cbe29eda888d2d30f2380fbf5
  - logs/compile-int-v1.log sha256=eb8b437cf64cee213ee9f1777af7fc7153cd5e6123a88138bbaab8e9b8c3cde8
  - logs/compile-int-v2.log sha256=5a574a7deda71d0108aa3fb9ac531a398ab9f7c91f65c6e8f8a349d4102d08f3
  - logs/compile-no-metadata.log sha256=345cf2273f28630431d3d8431a4d4a774d2c31f3ed5e1b00e44514cef164b91d
  - logs/compile-sens-call.log sha256=ac96e1bb70341f122053465dd04b080f8f7a0242ceaed7e96f257e4d1d0415ca
  - logs/compile-sens-nocall.log sha256=7a4cb8414c5f88d3a49cb8d1c76c995716d6cd1e42df2d6d5416a07f46c34e4e
  - logs/compile-tampered-metadata.log sha256=f149cb801d6907ccbcbb85bda6d83193c75c69150449c6a0c99765221211979a
  - logs/compile-u-await-in-return.log sha256=97989760fd36fb7ac58f518bf7a0204cb4074c7794228812b6d9af15e60afa66
  - logs/compile-u-await-non-task.log sha256=71160f5e73050bcac2652fe4ab4ab70b6862bc096407b8fd1d4ae20c7779320e
  - logs/compile-u-other-member.log sha256=6ba32649e8cbb043154cde9de1d8c0d00a9c5da42cf849f200d2ca8783c681b7
  - logs/compile-u-suspend.log sha256=b83d116293238f63f216405fa8592693dd324bf6ed7d2263bcf23c61c084626d
  - logs/compile-u-task-as-int.log sha256=390ea81a84ae773c906721707bd8b1a95096dde1887f9519cfcde30ded47d946
  - logs/compile-u-unknown-call.log sha256=f47679a140c3e698dff67fe0ad0fe126fd58854fa33031bbdd2a59db1a9dde2f
  - logs/env-dotnet-version.log sha256=b37980208607e52ba2bdf18fba2b066985da7740b9af42609fbada0d5d27dd7b
  - logs/env-gcc-version.log sha256=b85ad7f17d139b0d14d853805231799a081a8279b943f6c6996811644c82bfa1
  - logs/env-git-branch.log sha256=790e9ed43ea90f30629b9a1e2d4f26d67610a0acf76655904ad296ce7fa7ecbf
  - logs/env-git-head.log sha256=b11221d1fa6293a8a2cbadcabb32b82596433d97997089d675449f4cf9279d16
  - logs/env-git-status.log sha256=e6967b33bcbca5a756c313994c2c0b6eaf4e5a653a6c9deace9978889a996d56
  - logs/env-git-toplevel.log sha256=3a9fb7c7d218af6e710b6ce30694f88d335c7490be5829f6170b7fbecf7aea80
  - logs/env-llc-version.log sha256=33732fbb26cdfc096fd90dcc579f5507857ee79aef6132a31c627c2ba928c23a
  - logs/env-llvm-config-version.log sha256=04f817555f2e15a3a920493ca830ad9c2802f7b63bcb27da641359beae663f3a
  - logs/env-opt-version.log sha256=c4b79b3cddf1661d0bf3c323423c25cbb1726b287a34b251e7694d4c05ebd027
  - logs/env-python-version.log sha256=fa2a503df2b2d0b5c0a2d697edfe539c8bee37c17047ca6af4e5766057dcf969
  - logs/env-tool-identity.log sha256=63764edadd50d495824648c2c2482da605b84c5ab448b502f5e0b66ae31b8061
  - logs/fastawait-summary.log sha256=b4d37a7d6a1f91795923f63cb61e2cb48ca13d8cf49d501cc6788b0a1439a003
  - logs/int-summary.log sha256=e413bf2b751acb968e9a116e2f5a06adcd81f267e3719dc72fc57e12bb77dff4
  - logs/link-fastawait.log sha256=a68fb8f834a399fca17fc148fd92c2fca5606c198337e28bd7aec27d4678c303
  - logs/link-int-v1.log sha256=0f8a15212d232be7740c3a0f358dd09bd84434a4109e685ef764fa1b8988fe6e
  - logs/link-int-v2.log sha256=510643a2a79dba961c14f9c17e1af67600cf31a214947e0b7dcb375bb281e1b3
  - logs/link-sens-call.log sha256=a2e97a8ad04ed8d399bc9ced8d4783b22e34f1e729dbd8fd5b1e33d3ac8f46b9
  - logs/link-sens-nocall.log sha256=0c889d3ea9720cd62c63b9dce6042878500f938bdd34affa77ae5302b6b2ce66
  - logs/llc-fastawait.log sha256=93136129790645314c9dcc0b2f674dc268e3317a5e0f07b78446a565ed372e0e
  - logs/llc-int-v1.log sha256=57465bcde2e1d54cd5863604cf8cd588edf43a95056a22994a8ef68a3ee79a20
  - logs/llc-int-v2.log sha256=f16596ea14c2b4a409345e4f1970cd7f3cdc679fa490a208f8c8fa646393a563
  - logs/llc-sens-call.log sha256=2a30bdc2ca2f509573db7c1b84b9965dd4d28a9e2af1a6a63b5adb7d7b97ef83
  - logs/llc-sens-nocall.log sha256=c949572992379c3e3cb13373f73a03a208d394da8689b15893f00ab84630a4c3
  - logs/metadata-blob-compare.log sha256=3517c3246db6f2a26cf833f7426fa85550f53bbf48996eea878fe9fc9d10f9df
  - logs/metadata-inspector-completed.log sha256=ba1f0e371b16b0194dccf2099a6c8859811dc88ac45501cb5500929e077c6d82
  - logs/metadata-inspector-pending.log sha256=ec09117daefa70b042122aac029764e2800f4f5c5177c24a363576db7ee33b10
  - logs/metadata-inspector-step24.log sha256=21547cc926c6513e9bcd446029b72e763ef171c613670403d5563ee4ac0c512f
  - logs/nm-fastawait.log sha256=c63d09b040ffc4edcc1667d17492b899ee6edb25d419be452615b779d067c76f
  - logs/nm-int-v1.log sha256=83545a638c25371ed96e0bc7819a72b016111879927ee79ce21e87c1fd9de5bc
  - logs/nm-int-v2.log sha256=542b1b37cd1231af5885bd93e3eac0ecf293cd039470366d6950f91c6538ab69
  - logs/nm-lib-fastawait.log sha256=46be509c86cc9342787680d0c3da17523dab9c464847c51ac46796e36056cb27
  - logs/nm-lib-sens-call.log sha256=c8ec0c82b9ac69e06b402ee27892f9267adb111bff7e7aae20545f3743a478c6
  - logs/nm-lib-sens-nocall.log sha256=b2e6cb8f458317dfd85bf239ebab74a198cd5c2c616002351d869a25b1167a81
  - logs/nm-sens-call.log sha256=fdb5248c9d7bb79f419f1d50fbf692eee099f3d3646743bba55399cfb5ba41a9
  - logs/nm-sens-nocall.log sha256=7663f4b7d870deafe183e1fa38ff2bfa81961db5d119ac8e72b620b29084f0ed
  - logs/objdump-fastawait.log sha256=4986ccffde8cb9b6250320ad76b98e167531145670a7bb118c1db90ed695b0e8
  - logs/objdump-sens-call.log sha256=f477bb50d63a297204dbb01844a8709ccf6a626c9e99866f83a555d72c1fa71f
  - logs/objdump-sens-nocall.log sha256=3ef8d1f68fd302fdac22a7bdfb1947f210b411c415d1916d3d77a4c9e9247c22
  - logs/opt-verify-fastawait.log sha256=3b7faf03a2d314aac8df9c9be697af7aa0b61d3b892585cafe99b187dd7dbc5e
  - logs/opt-verify-int-v1.log sha256=5db017ea1fdfb41cac98cf4d58dcc1f8d27ea91360dddaa79048d804f1c37d80
  - logs/opt-verify-int-v2.log sha256=0ad1b16300694d6d265d1cbf4bfb873101f06584183c296bef0b068334468632
  - logs/opt-verify-sens-call.log sha256=6f728a98e77b551930c414ab60e1e9ca28be43480a411a9e02b31f877a98df75
  - logs/opt-verify-sens-nocall.log sha256=aa2ef39d2cf779ccb14ad1da45feecf96d35f4a8fcbd436b9eac8cabc1314ace
  - logs/pending-control-summary.log sha256=fc825d03a2bd3fe655ef4bf661bf468ba8f636c30048638cb48c3cc8fe78c916
  - logs/probe-status27.log sha256=ff81e4cdcf37b3ec4074c131a0cfdebad98539ca1dbbac4e2c2403a1ad4ed756
  - logs/run-fastawait-001.log sha256=178b8851fad1f0b146465f636faf8ba6414299f5034004e7b26a8d01ba51f3bb
  - logs/run-fastawait-002.log sha256=46a7816f90839081a468642e38bd5b87841251ae8a7b128d07b4f0090ab80ec0
  - logs/run-fastawait-003.log sha256=f0e25a89c33cdcb9aa4d24e5493b37b3b7958c98107f349da85f3d4c1fadc84d
  - logs/run-fastawait-seed0.log sha256=502f170b6ee878308cb2f0d119785d06bf9fe84f4f32e039991d94c21574fb92
  - logs/run-fastawait-seed10.log sha256=6f6fac3bd32707c36699f811f89a41eefe08ed8918ad51bba621bf2da34673a3
  - logs/run-native-int-v1-01.log sha256=077c2c62408264d043998890024e1dd60cb6e7d4fac08a0ff790fd33a21c80ad
  - logs/run-native-int-v1-02.log sha256=348115344041f3074ac5166cd332963862b69cdfc448e08bb256f93577e95c7d
  - logs/run-native-int-v2-01.log sha256=7c1ff52928fc785e4283ee670613f9541caca856954aa8def1e4a0dd21f54ff3
  - logs/run-native-int-v2-02.log sha256=1965f11e62f3d9f1282a27a2a3f85471b62f0b2ee57c8ff72525baf1e9e988c1
  - logs/run-obtain-001.log sha256=d874ad9840d422c82ed674e2ca7808cadac07810a5756ec3130f78f3234eaf85
  - logs/run-pending-control.log sha256=0e397714518667d97961bafad078c752ffb982afa6fb5aac590654bf94262d39
  - logs/run-sens-call.log sha256=17dd62f4523b076b014793cb89c82c610c2e9cd90e31db537647ef8d3867e88a
  - logs/run-sens-nocall.log sha256=2783b79ec51cfc468052180f804f6dcbac8e4e46e445fd4374f90eebc8f15e8b
  - logs/sensitivity-summary.log sha256=bbe6e16900cebbdefee6c634442c87c070f45d29b145ae3315df045e029d4f65
  - logs/task-start-compat-step27.log sha256=fc4e5064ff03ee861c66b956eff2f8e914acec4a1fb1078ea01effaa89eb24fe
  - logs/unsupported-summary.log sha256=6a05db88cb1abad68091e2cd65bece7cd7102e417c524ed8aa95e4a3964fa543
  - logs/verify-step27-first-failed.log sha256=b58c6c19cafbb163b502e785921f232cfcf795adff52a256bcdd06409bfc55c2
  - logs/verify-step27.log sha256=2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab
  - build_packet27.py sha256=7bd64a5e647a86b3a5e49666cd6338dbb08d276f0a8420e62f44f10879f474a0
  - freeze_status27.py sha256=3e15407a380e0744ce70959d1534d7f08b12a828f2c3e3ddd9b0f4a4f855b64b
  - copy_checkpoint_freeze27.py sha256=b47ac4e1e38ea1e658bb80d4058d0dd780d369db475f4edc630edab9c9a0fbd3
  - build_ready_receipt27.py sha256=11598ffb39d7e83cb7c53a9a3daeb7e944ead7c51fc04465420542763a1f7819
- Evidence pointers (full logs under evidence root, not summaries):
  - observation-step27.md — route, fixture/metadata binding, capability inference with nocall contrast, generated IR, ordered fast-path traces, handle lifetime, obtain/pending controls, same-path sensitivity, integer slice, refusals, pinned toolchain/recipe, limits/non-claims (static capability kept separate from runtime behavior throughout).
  - logs/fastawait-summary.log + logs/run-fastawait-001..003.log, logs/run-fastawait-seed0.log, logs/run-fastawait-seed10.log — canonical ordered traces (completed before query/extract, single query/extract/release, thread unchanged, seed data flow); logs/run-obtain-001.log — Task-only control; logs/run-pending-control.log + logs/pending-control-summary.log — pending trap exit 87 with no extraction/return.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/{call,nocall}/ — same-path body control with preserved artifacts incl. capability JSONs.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/fastawait-capability.json — exact resolved CLR declaration on three assemblies + inferred capability.
  - logs/compile-*.log, logs/opt-verify-*.log, logs/llc-*.log, logs/nm-*.log, logs/nm-lib-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per stage; logs/unsupported-summary.log — 8 rejections.
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes (LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH, dotnet SDK 10.0.401, gcc 11.4.0), Step 24/25/26 preservation pins, artifact provenance.
  - logs/first-runner-failed/, logs/verify-step27-first-failed.log — preserved first failures.
  - logs/verify-step27.log — 90/90 PASS independent recomputation from logs/artifacts; logs/compat-step27.log and logs/task-start-compat-step27.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step27.log — cp/cmp exits 0, both sha256 f49320cd…5d91b142, sizes 1085565/1085565, HEAD/branch recorded; pair attested above (literal).
  - do-report-step27.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route and the interop boundary); experimental subset forms (`task.await()` as whole val initializer, `OpaqueTask`, capability JSON) are documented prototype syntax, not a language claim, and the capability inference is that of the prototype compiler over its subset — static canSuspend must not be read as an actual suspension in the fast-path runs; extraction goes through the managed adapter at generated-code request after a native completed-gate (not a direct native CLR-object read and not a general await mechanism); the completed fixture is the tracked successor of the Step 24 fixture with identical resolved declaration metadata (Step 24 artifact itself unchanged and hash-checked) and the pending fixture is the Step 26 controllable-completion successor; handle rooting/release observed for exactly one obtain/use/release cycle per process (no churn/concurrency stress); pending-await lowering, continuation registration on pending tasks, cross-thread migration of the same coroutine, both handoff orderings, failure/cancellation paths and races are NOT asserted by this slice.

<!-- end CHECK handoff -->
