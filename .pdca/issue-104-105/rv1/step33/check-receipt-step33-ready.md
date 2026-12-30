# CHECK receipt — Step 33 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=33/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-33 freeze checkpoint pair (N=33/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: b80d96a1e829d3fe9f2c4960450f1b99b651cb84c16f93b4d03683a00f04ea4e (identical on both copies, primary-computed)
- cmp exit 0; sizes 1443915/1443915; mtimes 2026-12-28 01:01:10 +0500 / 01:01:23 +0500.
- Git: ahead 2 (steps 31–32 local commits, not pushed); only status file modified-uncommitted; no step-33 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to b80d96a1…00f04ea4e, superseding d7084fb4… pair.

Proceed with independent CHECK of the frozen step-33 candidate (success/cancellation race after confirmed yield in separate runs with genuinely overlapping attempts on different OS threads: in one run success wins, in another cancellation wins; each run exactly one claim/resume and one terminal outcome; executor checks 167/167 as reported; a simultaneous CAS inside TaskCompletionSource is explicitly NOT claimed). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 33 boundary (complete, verbatim)

# PLAN — открыть шаг 33: гонка успешного завершения и отмены одного CLR Task

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 32 закрыт (`N=32/r=1/n=1/3`), чистый HEAD `fd42fd405389a8f172eee8d33a83ee6b0423d242`. Принят последовательный порядок `подтверждённый yield → отмена → один native canceled`. Он не доказывает конкурентную безопасность. Наличие claim-точки и реестров в исходниках не заменяет проверку гонки.

## Результат и приёмка шага 33

**Один воспроизводимый сценарий конкуренции success и cancellation за исход одного pending `Task<int>`, ожидаемого сгенерированной Kolt-корутиной.** После подтверждения yield проверить два управляемых запуска с перекрывающимися попытками на разных OS-потоках: в одном выигрывает success, в другом — cancellation.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-CANCEL-RACE-1` — из `105-M2`, `105-D2`, `105-E2` | В обоих запусках попытки завершить и отменить один и тот же Task входят в окно конкуренции, пока исход ещё не зафиксирован. Одна попытка выигрывает, вторая не меняет терминальное состояние. Два последовательных вызова, второй из которых начинается после завершения Task, не засчитываются. | События, снятые во время исполнения, связывают ID операции и Task, подтверждённый yield, OS TIDs участников, границы обеих попыток и фактическое терминальное состояние. Они отличают гонку от двух независимых операций или последовательного контроля. |
| `105-CANCEL-RACE-2` — из `105-P2..3`, `105-E2`, `105-D1..2` | Победивший исход проходит через реальный managed Task continuation → native C ABI trampoline с opaque token. После единственного синхронизированного claim та же сгенерированная frame возобновляется ровно один раз. Нативный вызывающий получает один соответствующий результат: проверенное значение при success либо `canceled`, не `fault`, при победе отмены. Нет потерянного пробуждения, повторного resume или re-entry. | Трасса связывает фактический исход Task, публикацию, claim и выполнение сгенерированного продолжения с одним терминальным исходом. Проигравшая попытка не порождает второй результат. |
| `105-CANCEL-RACE-3` — из `105-P3..4`, `105-E2`, `105-D2` | Task, token и frame остаются действительными до последнего использования в проверенных запусках. Cleanup однократен; нет concurrent resume/destroy или доступа к состоянию операции через retired token. | События владения, последнего доступа и освобождения относятся к той же операции. Они подтверждают границы этих запусков, а не общую безопасность реестра или переиспользования адресов. Команды, версии, target и exit codes позволяют воспроизвести результат. |

DO выбирает способ управлять конкуренцией, CHECK — доказательство. Сохраняются прямой resume без libuv wakeup, синхронного ожидания, polling, выделенного ожидающего потока или Kolt scheduler, а также принадлежность loop-affine работы владельцу loop.

**Не засчитывать этим шагом:** гонки callback с release/destroy, поздние callback при teardown, безопасность при переиспользовании token, forced GC, другие сценарии concurrent completion, метрики или смешанный синхронный прототип. Разные TIDs участников гонки не доказывают миграцию корутины. Все исходные требования #105 остаются в силе.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Удалённые операции и публикация запрещены. Outgoing ACT фиксирует **`N=32 → N=33` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 33 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 33 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD fd42fd405389a8f172eee8d33a83ee6b0423d242.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 33): .pdca/issue-104-105/rv1/step33/.
- Counters (from status): N=33, r=1, n=1/3; contract rv1. Step 32 closed N=32/r=1/n=1/3 @fd42fd405389a8f172eee8d33a83ee6b0423d242 preserved (accepted only the sequential ack->cancel ordering: same Task Pending->Canceled after proven yield acknowledgement with the cancellation request alone not credited, one terminal native canceled code 32031, no managed exception through C ABI, DT_TEXTREL confirmed non-blocking; the sequential ordering does not prove concurrent safety and presence of claim point/registries in sources does not substitute a race check; #105 whole NOT accepted, campaign not done); outgoing Step 32 writer ses_d46fd8b54ffeaTfnY80z6zRxF6 idle/manual, no live handles. Step 33 opened by fresh sole writer ses_d46ee7ff7ffe4r0hJJZfKEW3m2 against primary-attested boundary pair sha256 d7084fb4aef90e65968128c12c3b8a02ae23a4bc4a96f0b8267faafc23625bc6 (cmp exit 0, 1415100/1415100). Defect history for Step 33: none (no prior CHECK/fix/recurrence); campaign history preserved (accepted sequential Step 32 cancel, Step 31 fault, Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 33 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Controlled success/cancellation race for exactly one same pending CLR Task after confirmed yield (105-CANCEL-RACE-1..3): two controlled runs in which success and cancellation genuinely overlap in time after confirmed yield on distinct OS threads, one success-win and one cancel-win; a sequential second call beginning after termination does not count; Task/token/frame/TIDs and confirmed yield correlated to the single synchronized claim and exactly one resume of the same generated frame; native terminal outcome is the success value (seed + same Task result) or pure canceled distinct from fault, with no second outcome/re-entry/lost wakeup; resources valid to last use with exactly-once cleanup and no concurrent destroy/retired access within the tested scenarios; accepted sequential Step 32 cancel and earlier task/fault/migration/success paths preserved; no claim of general registry race safety, ABA, late teardown/GC stress, timings/mixed prototype; direct trampoline without libuv wakeup, dedicated waiting thread for the await, Kolt scheduler, synchronous wait or polling, loop-affine work stays on the loop owner. Full #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CANCEL-RACE-1..3, from 105-M2/105-D2/105-E2/105-P2..4/105-D1..2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_race_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 is byte-identical to the accepted Step 32 compiler (hash-checked unchanged); bridge unchanged; the generated resume segment still branches canceled -> faulted -> success with exactly one cmpxchg claim point in pre-lowering and lowered IR. Step 33 delta is fixture/host race orchestration only. (2) Race protocol: fixture-race Reader (same ReadAsync(): Task<int> declaration) adds ArmRace gates and an Interlocked race sequence; RaceCompletePending(35) (TrySetResult) and RaceCancelPending() (CTS.Cancel -> synchronous TrySetCanceled callback) each print RACE_ATTEMPT_ENTER with seq/taskId/managed/OS tid on their own dedicated thread. In race-success the cancel callback prints RACE_CANCEL_CALLBACK_ENTER and blocks inside Cancel() before TrySetCanceled until the success thread (which waited for that flag) has won with TrySetResult; in race-cancel the success thread blocks inside RaceCompletePending before TrySetResult until the cancel thread (which waited for success ENTER) has won with TrySetCanceled. Attempt intervals therefore overlap deterministically: both ENTER seqs precede the winner TRY_RETURN seq and the loser TRY_RETURN follows it — a sequential second call beginning after termination fails this seq predicate. DO does NOT claim simultaneous execution of both CAS instructions inside the TCS (no hook exists there); TrySet* first-wins semantics (Context7) make exactly one attempt win. (3) Host ordering on loop-owner A: pending observation (single is_completed completed=False), continuation registration, probe_before on A, genuine suspension; yield ack proven FIRST (stage11/stage5 -> HOST_ACK_RETURN acked=1 outcome=0 claim=0), 3 loop dispatches while Pending with bridgeRelease=0, HOST_RACE_REQUESTING taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0 intendedWinner=success|cancel; two dedicated threads race-success-thread/race-cancel-thread enter attempts (distinct OS tids, distinct from A and from each other, matching RESULT raceSuccessOsTid/raceCancelOsTid), HOST_RACE_JOINED/HOST_RACE_GATE_DONE with exactly one ret=1 one ret=0 and terminal task status of the winner; continuation antecedentStatus equals the winner on the same handle/taskId/token, single claim origin=1, probe_after same frame/token, winner extraction (TASK_RESULT_EXTRACT result=35 exactly once with seed+35 in race-success; TASK_CANCEL_EXTRACT status=Canceled cancelCode=32031 exactly once with no result/fault extraction in race-cancel), first and only handle release strictly after the winner extract, trampoline returns the native outcome normally, live reprobe refused stage 9, destroys/token-release/handle-release exactly once, retired probes refused INT_MIN. Runs: race-success seed7/seed0 (result 42/35) and race-cancel seed7/seed10 (result -987654322) all exit 0 with stderr empty. (4) Controls earn no race credit: sequential Step 32 cancel regression on the same library via CancelHost mode=cancel (no race events); fault regression via FaultHost (-987654321 kind2/31031, cancel query negative); after-mode success regression on the same cancel executable (42/35 outcomeKind=0); fastcompleted result 42 claim=0 zero fault/cancel queries; obtain Task-only bridges 1/0/0/0/0/0. (5) Same-executable receipt: race_predicate33.py accepts race traces only under their race modes and sequential traces only under their sequential modes, rejecting cross-mode traces and the fastcompleted control (5 accept / 8 reject in logs/regression-race-summary.log), with race acceptance additionally requiring both ENTER seqs before the winner TRY_RETURN seq on distinct OS tids. (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (7) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (TrySetResult/TrySetCanceled return false on an already-final task so first completion wins; Cancel does not return until callbacks complete and callbacks run synchronously on the calling thread), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-32 artifacts hash-checked unchanged. (9) First runner pass exit 0 failures=[] (no preserved runner failure); first verifier pass 166/167 failed only its own first-pass-preservation check (snapshot not yet copied; candidate unchanged), preserved in logs/first-failed/; final verify 167/167 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Race attempts release nothing themselves; cleanup after the outcome is the same exactly-once host sequence on loop owner A as in Steps 30-32, with no concurrent destroy/retired access in the tested scenarios.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46ee7ff7ffe4r0hJJZfKEW3m2. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step33.md sha256=ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83
  - do-report-step33.md sha256=197bc4026c5e2b2aca6071fda907bd326b06954f04e7fff8d5454ad073ee29a3
  - run_step33.py sha256=e2426f06593be9859967918f0a6dcd8a5014b3c0855c51c08a12156b1afbc58b
  - verify_step33.py sha256=ebcda0e4728cc81f59c51066e1296acdc8566c23a60950837cadbfd234218f5a
  - collect_compat33.py sha256=8ace14415d29b774b3196d353ab15ae80217efacbb85932469bbf125f1703b80
  - race_predicate33.py sha256=3dc010fb689b43a78296aa31286cccec29fbdb3a403a45410814371c62a1e565
  - open_status33.py sha256=3f08305d05b93ab0c5a1ac58f3cbf05c2d8cf6a0c3a8947c8a492ea01e3acc49
  - scaffold33.py sha256=87d0ff84c2a103a16bbe2c302f300a77a5f5859263a195896f8d580002bd1419
  - adapt_runner33.py sha256=761d5e64393cff625b6f4c4b4bdf3124345f47bb137f72fae06c50be64dae70d
  - adapt_verify33.py sha256=89c7d5adc54ac622db1d92f2bf4bf04528f7db67feb246118e612c4dc3a00d45
  - make_packet33.py sha256=98bbd78e961d3013000f94a10c0e27e5649364de79a72de8b4f825940c72d868
  - compiler/kolt_race_native.py sha256=0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232
  - bridge/bridge.c sha256=0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101
  - host/Program.cs sha256=750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873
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
  - inspector/Step33Inspector.csproj sha256=ad37fb4676853c724555b7244672b06b486a8dd965cbc9a2efbc9f10781d2efe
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
  - build/int-v1-lowered.ll sha256=c40bae6eed8ff6be3d5e5a052cb511d5fced72d0df6467ac10d4e8a8d2de4bfa
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=41c9bc09c819edc9b4deee906ca0f81097ef3a73e7d7ffe99128625f8dafa958
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libraceawait.so sha256=75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=dfa5f2d34a23f0fb66b379bcb087ef79c468863cb4a3231233100c3f48ec2aa9
  - build/migrationawait.ll sha256=555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b
  - build/migrationawait.o sha256=9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc
  - build/raceawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=91a43ccd4af040599d6b3795c44d75cffb759b0e545cd65829e3930f5cab5018
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=87e1e94b6bef37c392663d9f9b49d06bf6d8b510b11f4ed1ac2447d594c37c00
  - sensitivity/preserved/call/fast.o sha256=253b86b9358988cbf4f1f150fbe1bd0cdbd42096d426aeaba1ea0b40aae89a82
  - sensitivity/preserved/call/libraceawait.so sha256=d4606764ce6bf9f07fd6975bbfc414d18d5776365c6cfb8173d844d9be726054
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=d663d3f5292141249e275a5b382c42275a9b83f722e1926cac39c85fb629f754
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libraceawait.so sha256=d42dff4ea69c00c3cd8bc41c9214f44542384a071c2e9c873306d8e94964457c
  - logs/artifact-manifest.log sha256=d1e3e4f474f7aeee1bbf2f4a9fc43b9c9678dfc04281d647ce108d12ece8d20f
  - logs/build-fixture-cancel.log sha256=dab639a33638b98a9f07447b5811ff4ae265e1ef0b21941c10160ff32471c1eb
  - logs/build-fixture-completed.log sha256=5f806db168935fe6725c9993977d620ec5d51627ece2cfc81d96290f2e48d2be
  - logs/build-fixture-fault.log sha256=2fe91c5c338ee5fdb7fb8274e713f0cfd072d5f1b8b68db6f6b333ea9b8760f5
  - logs/build-fixture-pending.log sha256=0998769b7105a4606249b7c1933aa79deac5685478df98cf5e8b55f8fd3049ca
  - logs/build-fixture-race.log sha256=05fba8e1d7ec7747762c2c357a5aa38b3c8cbca9d5e96dfc25ad5816fd003ed5
  - logs/build-host-cancel.log sha256=d3e2eeaa8b8cfc9719a7be024416c018819d90b16a3bc0de33f0a054a93eb38b
  - logs/build-host-completed.log sha256=7053840b6c4ff013fb76b4304c987714a2ddf572dace0ecab6db48ec576b7d5d
  - logs/build-host-fault.log sha256=1ac0bd90d9aed1c99a2220d1a268c59b25aa39253aeb062407afb2d064b73100
  - logs/build-host-race.log sha256=50a9b3f8dd5265c53640830b82eae4513c9b52505f1e2a3144b1caf4dad53c8f
  - logs/build-inspector.log sha256=711cb529371f8cfe1ff3c8592f236fb437f54bc652d83f27ab2278d09d5bbd2a
  - logs/compat-step33.log sha256=0c69aecfcec928a0b32abebb8bf4bb6b0a7f860391df89b2cc803961c5d4a311
  - logs/compile-int-v1.log sha256=6a5827b1f207eb5bdd882ba3064f2653b1a36e71a9a3206e8365d0a00d3b7bfb
  - logs/compile-int-v2.log sha256=b1702c703d73f9b5174b82f2a3a02a7eda648c28422139d8e47bb19c8e8b4afe
  - logs/compile-migrationawait.log sha256=466870b980bc34bcba35628aac358d3650a225c0183b4c479f85d8af1170e1c5
  - logs/compile-no-metadata.log sha256=ec9590fd535cf43f7c657af549b5ea00880c9b5d48e5757ca580e073331b2048
  - logs/compile-sens-call.log sha256=17475863323aae2e91ec4b87f6bad5f16429431872632b110490c89f325c42d5
  - logs/compile-sens-nocall.log sha256=c2ea5ac0e23c53dd29a6fce97915935bd8411fce3cdb75a79b6ecec61e62897d
  - logs/compile-tampered-metadata.log sha256=d981d6ea1845d0457a96547ce865a3a3a9d6cf2c4be3b272dddfaccb780b0fe5
  - logs/compile-u-await-in-return.log sha256=5c6705c409b7ce1560e2c119633d69823e15d39f267e7ca787d45aba5cecc88e
  - logs/compile-u-await-non-task.log sha256=344ff4d4b51639a1784cdbc92332df6902937ec5e8d66b604f112530fcbaabf4
  - logs/compile-u-other-member.log sha256=3d5ba225e4beb0966d5e88a916b1ad30067ca01070de5a2d7d4224b1363b156b
  - logs/compile-u-suspend.log sha256=e2d6f9fc7294fc53c779cfe075442999f356bf216270c5e3068b78b37f466a24
  - logs/compile-u-suspending-call.log sha256=4b0dcc022e1f5860b353bc42dbc983ac91b4156ca2d4b80d65819b28a7e68c95
  - logs/compile-u-task-as-int.log sha256=0518466a44137f5ebbb0afcd69b0001cba548274f1bbddf282423482eddd8cb0
  - logs/compile-u-two-awaits.log sha256=c78c4b12c7f00126dbededd3ac11753f3326e7d7950a3bb86fcc7b12e220b45a
  - logs/compile-u-unknown-call.log sha256=6bf6639ddf46d72f94533c779bd344e59b6cfe5055feec18a787cd4137fc6d52
  - logs/env-dotnet-version.log sha256=3ee91206bab207c1088ed3158892adf9e4840343c0ebcfa7b7fce7ce4b9bd82f
  - logs/env-gcc-version.log sha256=114d1031a6815134321ab65a7395cd363b827311485e1454e505a0cee4bd5bae
  - logs/env-git-branch.log sha256=ae461c6b660a1beccf7a590c57cad0c36dfb4f952b28bd004295ba2986bb87ab
  - logs/env-git-head.log sha256=575e318759f74cf8d932e3854f8c732134e93337a81761c4f23bc25d51a1bb22
  - logs/env-git-status.log sha256=791fab215b9305d5e93264abe5a106fc734f43580cac9400bbd3d5fdbcc8ebe3
  - logs/env-git-toplevel.log sha256=5e0643c86e4cefd8379416beb2b550ce30c431f979677a8c512e0818e33f34f8
  - logs/env-llc-version.log sha256=a7d3534341a9253a25a84e8c3d64acfd1fa10d649848c9a60b7d2906c5ab6546
  - logs/env-llvm-config-version.log sha256=699da166feaf5e43c4eaf2a974f5ef37c62ed11c590376693c139d1e1c954029
  - logs/env-opt-version.log sha256=070d37083c528456fbcfdd0556dc4226d98a6b708eb56b69f46adbfe8ac26cf3
  - logs/env-python-version.log sha256=735e4c942808eef87ea7622efd4ff1dc8eff3552209f92a679fd0642480db067
  - logs/env-tool-identity.log sha256=744a4cc9058b0626fd3dad3c1188ad0fae9563fbfeb07037971188d7efd1543b
  - logs/int-summary.log sha256=8bf1f74ee2e681fbc40244ca2f9033918d7bdfe618dd37f858ac00553edd7e7b
  - logs/link-int-v1.log sha256=9ee25562e0dea76f37a7d90262ee594f9d281361b35b28baaefdbe238cb11bb6
  - logs/link-int-v2.log sha256=a7a10bc2392a961d3d5d8a183c495350c70ed5c8ecd58f4b8d055260854c70f6
  - logs/link-migrationawait.log sha256=570663bc1f97b51b149e5f260a61e0d4cc3d1c4a3cfb51c53df9834d77f2552e
  - logs/link-sens-call.log sha256=064d922cc04803dc936c859948acbe9000574f48c591fecd89e3a02260c7129c
  - logs/link-sens-nocall.log sha256=7a357c3acfdec7d4bf05032ab98d163e02da675d2d2c64a02e0b43432b8bff6f
  - logs/llc-int-v1.log sha256=10c83a0611fa4f2fb53ba3986caa15729a56d9726c7ee8d7e179547dbe1e096f
  - logs/llc-int-v2.log sha256=e50f629d0c9d67e7c80e6a4fb2270867b16ab6c7996114936381a0e4196979c7
  - logs/llc-migrationawait.log sha256=5bfe2c8254b5843e3e7c8073a4700262926ff58d93a98624f3ef36a4091c4899
  - logs/llc-sens-call.log sha256=2c4c54ab49af0ecaccb517bc5f30565e08c81b387f8a2330a5e79455aa6d38a3
  - logs/llc-sens-nocall.log sha256=9fce41feb3b69e58c5124c25101a487c73907b2509e64c7589a99e421a8ff034
  - logs/metadata-blob-compare.log sha256=ecaa251c5b5bed4079cd3a637bdf0d4479526e4ad4b22e0618b61f00e10c8380
  - logs/metadata-inspector-cancel.log sha256=aa47e6bd810f029a5238a38e3c03d00dbf53d9d0110ab4fff2214a990d0a6dc4
  - logs/metadata-inspector-completed.log sha256=3e37bf9d52d0c2067466bccf29a7d439ea7735d5a68f408c137511d5a7a78f30
  - logs/metadata-inspector-fault.log sha256=c5177d67975d8d580679a2dae2e7078460a4fff8da3a738f25c67c1474802656
  - logs/metadata-inspector-pending.log sha256=b19e4e9e2b7c9ef3e11aeff4579f5f7d16c0117b5393781b9d68a13fff73f6e9
  - logs/metadata-inspector-race.log sha256=3a8c7ed5946c5d677923130de35e22602ce3fe9b320abcda5066f7062e8f8058
  - logs/metadata-inspector-step24.log sha256=d6ee902383d8b48ec7236e54f570ef9cab674f57bed09f8679c7abfa284fea37
  - logs/nm-int-v1.log sha256=f9a432282df4ec8a8de2cd6520f3e07707ef31e3f7bcfc0bbdc34333dea045e8
  - logs/nm-int-v2.log sha256=f57f9bb3b816cfaa2175089af98fab17c3bf571278a0c51e097678628f06d905
  - logs/nm-lib-migrationawait.log sha256=e014aedc2a81d4ec9d2f95fb1de4a46683e1d618bb7649e0dd56969ec6faaf21
  - logs/nm-lib-sens-call.log sha256=9e3e687381f38f0caead9f3dff425c5aa568177ba6844fb5488a1a4d34d5515a
  - logs/nm-lib-sens-nocall.log sha256=ef74511b81111d3433639ade2213546404782f11238345f2d561ac2c6d385266
  - logs/nm-migrationawait.log sha256=09d98e78262cf29d0515a4bca48b360b2f4921c846bac4a2910ff9433ecbeb82
  - logs/nm-sens-call.log sha256=91c4f37ef93f09335b8985bccaf5e94f0ea0d86e82ca4414ef61634656342549
  - logs/nm-sens-nocall.log sha256=b85a49bc480b29ceb130138976e503b54081f76e8a63ac974e3bdd7038000db5
  - logs/objdump-migrationawait.log sha256=c69b52af99f7ca2de5bac3817666d28958981d9ad6fd0cbb09645842d1667634
  - logs/objdump-sens-call.log sha256=39abe43462f4f28a06534386774072b607be8a8d6640dc8ea230a9a3f2386ea1
  - logs/objdump-sens-nocall.log sha256=92134bb8d34973a9b8696e669ab02cf47aea8bb07470461d84989b9355438c70
  - logs/opt-lower-int-v1.log sha256=4ad03d747016e7dcf31e5bedaa57bfc99b43745e14d3e57a5fb3f8885f591f4d
  - logs/opt-lower-int-v2.log sha256=790b6fd7e14936c83738fb5b47e16ef1ec2ed73cdc4a72e6aaa1d372acd03f0c
  - logs/opt-lower-migrationawait.log sha256=ac86663cf60e24eeb1d39f1bcedeb5bf67848f0cab5fd85c852e782628f1c775
  - logs/opt-lower-sens-call.log sha256=b5d162936a5342ee99cd820d720d2fc75d8b691b3d9edef1fdb5dbde8d6042ec
  - logs/opt-lower-sens-nocall.log sha256=129dfba626a2253daa4dd64f091c0795f356edd83fc2f29386ed89e584ba38a2
  - logs/opt-verify-int-v1.log sha256=e741a820cf33e0481c00bb9954dce5d659f630579903f522fb7a0e3756b9996b
  - logs/opt-verify-int-v2.log sha256=d143f8651dcff8a271c551f611fdba506c6322832b38bd833d3f8110f555a0c9
  - logs/opt-verify-migrationawait-lowered.log sha256=f795f3dbda023eec73c3acea33bb2b1aae300a42c31df18e8086511e3ab1b67f
  - logs/opt-verify-migrationawait-pre.log sha256=47d8a2e41151a17f6c556e2752fd92aa4de9ff095144425290316f869ae3820e
  - logs/opt-verify-sens-call-lowered.log sha256=bfcdab74704d1e66156c502330922186b7677483221ec07e62767aebc11e3cba
  - logs/opt-verify-sens-call-pre.log sha256=3c536b861c5dbf63cc7367d37c56e9566d6dbfa53a19da9cf55664f7b46da23e
  - logs/opt-verify-sens-nocall-lowered.log sha256=f239b8081b1e8e18b87fe232aae2cffe5df732e07b1b9b47fff79109c1325ffa
  - logs/opt-verify-sens-nocall-pre.log sha256=d6a2c0d9ce233751c98dbb3c03a6eb70df8e98dbcf3bd374ec9722b9ddc0decb
  - logs/race-summary.log sha256=45e114f824caed38ddd078783c7153c71e80ef17035165a17029b2be33d71001
  - logs/regression-after-on-race-success.log sha256=9f1cf04c6f29194250aff9fc3336125fbde64270b24884e55fd2db22fde61240
  - logs/regression-after-seed7.log sha256=87a03275063f115aa009a448fd677801a7c1c81c658e277a6f7f535b7784e4f2
  - logs/regression-cancel-on-fastcompleted.log sha256=a6edc8a8066ecd25a41ad03b7366ca3908078faf852a9bc1dc7895b9ca4a0d2c
  - logs/regression-cancel-on-race-cancel.log sha256=269ba04f17839be44d421db0e6f1d788b193b0fe36b22f0573c3d48310c41513
  - logs/regression-cancel-seed7.log sha256=8be0b4473951b9a69ec1b2be87e25bbd187cce4ada236a353eead1a144a010ce
  - logs/regression-fault-on-race-cancel.log sha256=ed98db99610b88f8e95d4d3f959ea0868aad000fae235e1d8ca74346f902a5e3
  - logs/regression-faultreg-seed7.log sha256=70c3ee70dec332e176137ff44d25e4fc3abc688e2c54f18519cf1e175bde49e6
  - logs/regression-race-cancel-on-after.log sha256=b4ae49ace09e89249d74c72296608e6eb683a99d95a9dbba70df710c660e865d
  - logs/regression-race-cancel-on-race-success.log sha256=6215e9302694348add59c99ee047e3dba6d880c1af6f6d2ac91f9d1f50855bdc
  - logs/regression-race-cancel-seed7.log sha256=87e439fe878eeab8a78f2855dbdd5d979e8551c653cf20ff62ea46c2ae5f08b7
  - logs/regression-race-success-on-cancel.log sha256=7829945f9ce74d522932508990cbae651575118ada55c47d3185dcb51a6c04a1
  - logs/regression-race-success-on-race-cancel.log sha256=3e6278c4230f7190acde6d6dfd031e3d2d61b7362362ac8744aae6d1739e6aa3
  - logs/regression-race-success-seed7.log sha256=fcac97783b0a3c3d94cc3f4a15966cfb32362bf0b8869906a5b922d1474151b0
  - logs/regression-race-summary.log sha256=cc435b0f1f1e6c4a5d2ef7587820fb83e4ec4eb77cf3e03804ac5c8a3a4b5cb0
  - logs/run-after-seed0.log sha256=7c6d60e9604705330b80ce26514240332693fed350be96040b8a31a94347a587
  - logs/run-after-seed7.log sha256=b1ab7421eb1d301dab4fcd1f05b4f50c0f11f203b15b9d65d5be7ba79b34fb9f
  - logs/run-cancel-seed0.log sha256=53e51459455e9d4585b93c880c0cc73cb934daf38252e08312113ea1022a4e8f
  - logs/run-cancel-seed7.log sha256=17bedf37736f257baf6d37532b396d304683232d78add386d20c14b8e582a80f
  - logs/run-fastcompleted-001.log sha256=97f40ea83f056862c009fdc143b315f339fc429adb4627ab0f723e895149b715
  - logs/run-faultreg-seed0.log sha256=4b8fde8cf9601f2caedfce0ecaf084dbac47c82127beef597ae27cfdfc87af36
  - logs/run-faultreg-seed7.log sha256=d4745d075a810a96fea78e1cc031b42c2fcba3d465cdd2add3413480f528e513
  - logs/run-native-int-v1-01.log sha256=df6fef594cd47431fe1f798c25740c87059b33dc028a0d0ec86146c9086a5a62
  - logs/run-native-int-v1-02.log sha256=37e109520f3270d1e6bce149c55700a4852b02f3ed013a2e1fca9332d42baf29
  - logs/run-native-int-v2-01.log sha256=61383e685793c5e4d9dee2dcef2140e868a103dedfe1036adbd02611e5a394a1
  - logs/run-native-int-v2-02.log sha256=d0e019db22238c673706d866a067ebce74caba9076e9557ba52f68a0f1773db5
  - logs/run-obtain-001.log sha256=c5ff190f46bb176bb6ad315337a8adfb317c675602f0c115183b1778b98335cf
  - logs/run-race-cancel-seed10.log sha256=743731f346df9c934e9af53d3a76933c4ea3032ee641dd7d2559f8b596168358
  - logs/run-race-cancel-seed7.log sha256=ea330a11c271fd0a5bcb90687fca23a5845ca30ab294396b7fcb7fd761662578
  - logs/run-race-success-seed0.log sha256=6b5bb0c9658d2ea497034b3c06205b67e07d86603d779883f6d7df2b1dcb3221
  - logs/run-race-success-seed7.log sha256=aca3a10a3551955d7da083b595e03954c56607249a819b2899c19f702b5a74b3
  - logs/run-sens-call.log sha256=5cd2152a6ebf1b8f02f1dd0a4a747eb346e1d61c394525765420a198afee767c
  - logs/run-sens-nocall.log sha256=36190e4b00c049458dac2a925795c223ce30a06aaada0a7b9f11fc5f6b32c576
  - logs/sensitivity-summary.log sha256=781257050d4c0907d74475b369f9138010dae8fa1831c7c0d67746174c0b043b
  - logs/task-start-compat-step33.log sha256=a9f548836283b35b46bf1270daad7436bb579187e84222d8bce018e4d2abe04e
  - logs/unsupported-summary.log sha256=07912f307f2dd755274edb357662305ddf191da07f32c3c7d8e8b921730a024a
  - logs/verify-step33.log sha256=d446efbad5e8a2618ad2af22099a5df02b98580e76d4b3c3bea22df5b8b33ff6
  - logs/first-failed/verify-step33-firstpass.log sha256=1813569e4b4e8eaa5cb26ccb687fb072a87325e2b81d81ef7552c1aca804dfeb
- Evidence pointers (full logs under evidence root):
  - observation-step33.md — race protocol (fixture gates inside the losing attempt, attempt-interval overlap by Interlocked seq/TIDs, explicit non-claim of simultaneous TCS CAS), ack-before-race ordering, winner/loser TrySet returns, single-claim exactly-one-resume outcome binding, retention-before-release lifetime, controls, predicate receipt, preserved first verifier pass, limits/non-claims.
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log — success-win race traces (HOST_RACE_REQUESTING intendedWinner=success, both RACE_ATTEMPT_ENTER seqs < winner TRY_RETURN seq=7, cancel callback blocked then tryOk=False, continuation antecedentStatus=RanToCompletion, TASK_RESULT_EXTRACT result=35, result=seed+35, outcomeKind=0).
  - logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — cancel-win race traces (intendedWinner=cancel, both ENTER seqs < winner TRY_RETURN seq=5, success attempt blocked then tryOk=False, antecedentStatus=Canceled, TASK_CANCEL_EXTRACT -> 32031, result=-987654322 outcomeKind=3 cancelFlag=1, no result/fault extraction).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (no race events; no race credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction).
  - logs/race-summary.log — all race/sequential/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-race-summary.log + race_predicate33.py — same-executable predicate: race traces exit 0 only under their race modes, sequential traces only under their sequential modes, cross-mode traces and the fastcompleted control exit 1; race acceptance additionally requires the ENTER-before-winner-TRY_RETURN seq overlap on distinct OS tids.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/raceawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first verifier pass (166/167, preservation-check only; candidate unchanged; first runner pass exit 0).
  - logs/verify-step33.log — 167/167 PASS; logs/compat-step33.log, logs/task-start-compat-step33.log — backward-compatible PASS.
  - do-report-step33.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose how the competition is managed and the ABI outcome representation); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Controlled overlap is exercised in exactly two race regimes (success-intended and cancel-intended, two seeds each) after the proven yield acknowledgement. Overlap is established for the attempts' intervals: the losing attempt had ENTERED on its own OS thread and was active (blocked at a fixture gate inside `Cancel()`'s callback in race-success, or inside `RaceCompletePending` in race-cancel) while the winner's terminal TrySet transition returned, proven by Interlocked seq numbers (both ENTER seqs < winner TRY_RETURN seq < loser TRY_RETURN seq). Simultaneous execution of both CAS instructions inside TaskCompletionSource is explicitly NOT claimed (no hook exists there); TrySet* first-wins semantics give exactly one winner. A sequential second call beginning after termination is excluded by that seq predicate, not merely asserted.
- The terminal representations are the DO-chosen ABI mappings retained from Step 32 (success seed+35 kind=0/code=0/flag=0 with exactly one result extraction; canceled result=-987654322 kind=3 (+72), code=32031 (+76), cancel_flag=1 (+80) only for Status=Canceled with IsCanceled observed on the same task; fault result=-987654321 kind=2 code=31031). They are distinguished by tested runs on the same canonical library/binary (race wins in both directions, sequential cancel regression, fault regression, after success regression).
- Cleanup exactly-once and no concurrent destroy/retired access are asserted only within the tested scenarios: both race threads join before the host's cleanup sequence on loop owner A, the single handle release occurs in the generated winner segment strictly after the winner extract, and retired probes run only after token release. General registry race safety under concurrent release/destroy/teardown is NOT asserted.
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token or racing a later allocation) outside the controlled path is NOT proven.
- Distinct participant TIDs do not prove coroutine migration (continuation-thread execution is an observed consequence of the accepted Step 30 claim protocol; migration proof remains the accepted Step 29 success-completion slice). Cancel at other orderings (before ack, inline), races of callback with release/destroy, late teardown callbacks, GC stress, arbitrary CLR scheduler behaviour, timings and mixed sync prototype are NOT asserted.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main race traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after the terminal outcome is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after ack/gate and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Steps 29-32.

<!-- end CHECK handoff -->
