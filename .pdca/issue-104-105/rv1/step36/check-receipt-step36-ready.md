# CHECK receipt — Step 36 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=36/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-36 freeze checkpoint pair (N=36/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a059b0b193153b5e0470aeea092ee650ea63993a1f9bb99a2ec25cb79b439711 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1623619/1623619; mtimes 2026-12-28 01:49:45 +0500 / 01:49:48 +0500.
- Git: ahead 5 (steps 31–35 local commits, not pushed); only status file modified-uncommitted; no step-36 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a059b0b1…b439711, superseding 3aa671de… pair.

Proceed with independent CHECK of the frozen step-36 candidate (concurrent callback-vs-teardown ownership race after confirmed yield with overlapping attempts: callback-win ordering resumes the frame exactly once; teardown-win ordering safely rejects the continuation before the closed state; no simultaneous resume/destroy execution; executor checks 293/293 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 36 boundary (complete, verbatim)

# PLAN — открыть шаг 36: безопасный handoff при перекрытии callback и teardown

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 35 закрыт (`N=35/r=1/n=1/3`), чистый HEAD `1bfac8f95ab788ebdbb5db333193346bb4626e38`. Принят порядок `yield → forced GC при pending Task → completion → один resume → cleanup`. Шаг 34 проверил callback **после** завершённого teardown. Ни одна из этих приёмок не доказывает безопасность перекрытия callback и teardown; наличие claim в generated IR само по себе не защищает весь жизненный цикл frame и handle.

## Результат и приёмка шага 36

**Один воспроизводимый результат: безопасное разрешение конкуренции между настоящим CLR callback и запросом teardown одной приостановленной Kolt-корутины.** Проверяются два управляемых случая после подтверждённого yield: право на resume получает callback либо teardown закрывает операцию первым. Перекрываются **попытки**; одновременное исполнение resume и destroy недопустимо.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-TEARDOWN-RACE-1` — из `105-P4`, `105-M2`, `105-D2` | Для фактического Kolt `await` зарегистрированный CLR continuation и запрос teardown входят в протокол одной операции на разных OS-потоках с наблюдаемым перекрытием. Отдельно показаны оба порядка получения права на дальнейшее действие. | События, снятые при исполнении, связывают тот же Task, token и frame, подтверждённый yield, OS TIDs, границы обеих попыток и решение о владении. Callback, впервые пришедший после уже законченного teardown, остаётся сценарием шага 34, а не доказательством перекрытия. |
| `105-TEARDOWN-RACE-2` — из `105-M2`, `105-E2`, `105-D1..2` | Если callback первым получает право на resume, выполняется один прямой resume той же сгенерированной frame, а teardown не уничтожает её, пока продолжение ею пользуется. Если teardown первым закрывает право на resume, callback безопасно отклоняется до доступа к закрытому состоянию. В каждом случае один терминальный исход, без re-entry, повторного resume или потерянного результата для живой операции. | Трасса решения о владении, фактического исполнения продолжения и закрытия операции отличает безопасную сериализацию от двойного claim или уничтожения активной frame. Для разрешённого resume сохраняется путь CLR continuation → native C ABI trampoline с opaque token, без libuv wakeup или выделенного ожидающего потока. |
| `105-TEARDOWN-RACE-3` — из `105-P3..4`, `105-E2`, `105-D2` | Frame, Task handle и данные callback действительны до последнего использования. Приобретённые ресурсы освобождаются однократно; закрытая операция не используется через retired token. Loop-affine работа остаётся на владельце loop. | События доступа, relinquish и освобождения привязаны к участникам той же операции и наблюдаются до окончания обеих попыток. Трасса и границы владения различают корректное освобождение, преждевременный release и утечку, не полагаясь на выход процесса. |

DO выбирает синхронизацию и способ управлять порядком, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Шаг проверяет безопасный протокол в этих двух случаях, **не** воспроизведение обращения к освобождённой памяти. Не засчитываются общая потокобезопасность реестра, безопасность переиспользования token при ABA, это же перекрытие под forced GC, concurrent completions независимых операций, метрики или смешанный синхронный прототип. Разные TIDs участников не являются новой приёмкой миграции.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=35 → N=36` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 36 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 36 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 1bfac8f95ab788ebdbb5db333193346bb4626e38.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 36): .pdca/issue-104-105/rv1/step36/.
- Counters (from status): N=36, r=1, n=1/3; contract rv1. Step 35 closed N=35/r=1/n=1/3 @1bfac8f95ab788ebdbb5db333193346bb4626e38 preserved (accepted only yield -> forced GC at pending Task -> completion -> one resume -> cleanup; Step 34 verified callback after completed teardown; neither acceptance proves callback/teardown overlap safety and a claim in generated IR alone does not protect the whole frame/handle lifecycle; #105 whole NOT accepted, campaign not done); outgoing Step 35 writer ses_d46d1682affeptD1X9QSwIEGIr idle/manual, no live handles. Step 36 opened by fresh sole writer ses_d46c42e5affeWyKXm1lz4mKQpO against primary-attested boundary pair sha256 3aa671de1ee05a9963d1737bfacdfc90b2433c0aaf1d9c36bcfdc4ba477b7e15 (cmp exit 0, 1598491/1598491; superseding 262a53ed pair). Defect history for Step 36: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed/ (runner attempt 1 predicate-own receipts failed on wait-seq semantics and the shared HOST_LATE_OUTCOME_WAIT print, fixed instrumentation-only by fix_predicate36.py with runtime traces preserved in logs/first-failed/runner1/; runner attempt 2 taskId=-1 joined-print, traces in logs/first-failed/runner2/, fixed print source; verifier first pass 292/293 failed only its own preservation check, snapshot preserved; candidate protocol unchanged by instrumentation fixes except the two recorded print/predicate corrections, each followed by a full runner rerun); campaign history preserved (accepted gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged).
- Form/scope: pdca-incremental campaign, Step 36 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Safe resolution of competition between the real registered CLR continuation and a teardown request for one suspended generated Kolt coroutine after confirmed yield (105-TEARDOWN-RACE-1..3), both winning orders with genuinely overlapping attempts bound to the same Task/token/frame: callback-wins gives exactly one direct resume of the same frame with the correct result while teardown waits and does not destroy the in-use frame; teardown-wins closes the resume right first and the same actual CLR continuation is then safely refused before freed-state access with no resume, second outcome or repeat destroy; unified synchronized ownership/claim across callback and teardown in the tested paths, resources valid through last use, exactly-once cleanup, loop-affine work on the loop owner. Credited only for these two deterministic cases: no claim for general registry safety, ABA/token-pointer reuse, GC overlap, migration, concurrent completions of independent operations, error/timing measurements or a mixed synchronous prototype, and no claim of simultaneous internal CAS execution (decisions are serialized by the bridge mutex, which is the protocol). Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-TEARDOWN-RACE-1 from 105-P4/105-M2/105-D2; 105-TEARDOWN-RACE-2 from 105-M2/105-E2/105-D1..2; 105-TEARDOWN-RACE-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Unified ownership gate: bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 adds pointer-value control records (OPEN=0/RESUME_HELD=1/TEARDOWN_CLOSED=2/RESUME_DONE=3) under one recursive mutex plus condition variable; try_resume/refused_trace/state never dereference the token (verifier bodies contain no -> and decide from registries); close returns won=1/held=2/done=3/already-closed=0/unknown=-1; wait sleeps on cond while HELD; generated release on the claimed finish.exit path does HELD->DONE+broadcast and the refused stage-9 block does not release. Compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d: @kolt_resume_token FIRST calls @kolt_clr_token_ownership_try_resume before any getelementptr/load (verifier asserts this and that the is_retired call is absent from resume_token); teardown-closed block (stage 12) only traces and returns INT_MIN; unknown/retired block (stage 10) only traces and returns INT_MIN; single cmpxchg claim point and cancel/fault/success resume branches retained (one cmpxchg in pre-lowering and lowered IR). Host `host/Program.cs` sha256 1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7 (derived from pristine accepted Step 35 host): own-resume/own-teardown modes, teardown attempt thread, deterministic gates inside the attempts (inside-frame hold in OnIsCanceled for own-resume; before-trampoline hold in the actual continuation for own-teardown), loop-affine destroys only on owner A. The ack entry remains retired-first and runs before both attempts; ack-vs-teardown racing is not claimed. (2) Common binding both scenarios: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending; HOST_OWN_BEGIN binds same handle=1/taskId=1/token/child/parent/Task-object with WaitingForActivation, ownershipState=0, liveRoots=1, continuationEnter=0, bridge release/result 0; teardown attempt thread ENTERS (OWN_TEARDOWN_ATTEMPT_ENTER, distinct OS tid) before A completes the SAME Task; exactly one actual CLR_CONTINUATION_ENTER on a distinct pool tid (A alive) with antecedentStatus=RanToCompletion and CLR_CONTINUATION_IDENTITY antecedentTaskObjectId equal to the HOST_OWN_BEGIN snapshot (not a manual trampoline probe). Overlap is of attempt intervals with gate decisions serialized by the mutex: predicate/verifier require both ENTERs before the winner decision returns and the loser attempt to finish only afterwards (bridge seq + stdout indices), rejecting a sequential second attempt. (3) Callback-wins (own-resume seed7/seed0, exit 0, result 42/35): OWNERSHIP_RESUME_ACQUIRED seq=1 OPEN->HELD on the continuation tid; resume segment stage1/stage6, CORO_PROBE_AFTER seq=1 same childframe, TASK_CANCEL_QUERY then OWN_RESUME_INSIDE_ENTER ownershipState=1 (frame executing under HELD) held inside the attempt; teardown close then gets OWNERSHIP_TEARDOWN_HELD seq=2 ret=2 and OWNERSHIP_TEARDOWN_WAIT_ENTER seq=3 on the teardown tid while the resume is in flight; only after teardown-waiting is signalled does the resume segment proceed (TASK_RESULT_EXTRACT result=35, tokenResult=seed+35, generated handle release, stage2/stage3, OWNERSHIP_RESUME_RELEASED seq=4 HELD->DONE broadcast); teardown wait returns (WAIT_RETURNED waited=1, carries entry seq 3), attempt returns closeRet=2, A joins it (HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3) BEFORE any destroy; exactly one claimed resume (claim=1 resume_count=1 origin=1), then generic exactly-once cleanup on A (destroys=2, tokenRelease 1/0, retired probes INT_MIN claim unchanged 1, liveRoots=0 before exit). No teardown-won/stage12/destroy-by-teardown events occur. (4) Teardown-wins (own-teardown seed7/seed0, exit 0, result=none_closed): actual continuation enters and holds before the trampoline (OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True, continuationEnter=1); teardown close wins OWNERSHIP_TEARDOWN_WON seq=1 OPEN->CLOSED ret=1 on its tid; loop owner A observes won, destroys child/parent exactly once on A, tokenRelease first=1 (retired snapshot claim=0 separated in bridge registry, then free) and handleRelease first=1 (liveRoots=0), HOST_OWN_TEARDOWN_COMPLETE ownershipState=2, and only then releases the continuation; it calls the trampoline and is refused by the gate from separate pointer-value control records (OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 > won seq, stage=12 trace, INT_MIN) before any token-field access — no stage1/6/9/10, no probe_after, no result/fault/cancel extraction and no generated bridge release/result/fault/cancel calls, no second terminal outcome, no repeat destroy/release (second probes 0, destroys stay 2, retired claim 0/0, ownershipState persists 2 after free, observed before exit). (5) Controls earn no own credit: retained gc Step 35 (gen2 rise inside interval), late Step 34 (stage10 none_retired), sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same library with the ownership-first trampoline; fastcompleted claim=0; obtain Task-only. (6) Same-executable receipt: own_predicate36.py sha256 161580379a9b44883d91cfe9f50c6948b86fc16af95b916abedc31050f4e3986 accepts each own mode only under its own name with seq/index overlap, same-object identity, distinct attempt TIDs, winner-specific gate/refusal events and exactly-once cleanup, and sequential/race/late/gc traces only under their modes, rejecting all cross-mode own traces and the fastcompleted control (13 accept / 21 reject in logs/regression-own-summary.log sha256 ba16424897bed1692cba4b19fa9059f72e2a5da18ebdef38e28407380fd2f88e). (7) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; no new .NET API beyond those already used by the accepted host code was introduced (no separate Context7 query required), codegraph consulted first for production C# symbols (production untouched; .pdca prototype not in index, facts verified by reading/compiler). Steps 24-35 artifacts hash-checked unchanged. (10) Preserved DO dev failures before freeze: runner attempt 1 exit 1 only on own predicate receipts (wait-seq semantics; shared HOST_LATE_OUTCOME_WAIT print) with all runtime runs passing — snapshots logs/first-failed/runner1/, fix_predicate36.py instrumentation/print-only, full rerun; runner attempt 2 exit 0 with taskId=-1 in the joined print — traces logs/first-failed/runner2/, print fixed from snapshot, full rerun; verifier first pass 292/293 failed only its own preservation check — snapshot logs/first-failed/verify-step36-firstpass.log sha256 6ac0bca5244e9f7d7c7c5b3a1c9aee10f5afc25f316e5ef41025481b5ea4e894, candidate unchanged; final runner exit 0 failures=[], final verify 293/293 PASS (logs/verify-step36.log sha256 c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46c42e5affeWyKXm1lz4mKQpO. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step36.md sha256=3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73
  - do-report-step36.md sha256=8b3aa7320b1f4119f94cd61efa083b82c5cfb6ba33f7ffa615090c65461d8952
  - run_step36.py sha256=73d85b3c573ce31a5fbd082c889e61bf71e1b4fe7c9ddca6584754e7516ede0b
  - verify_step36.py sha256=bac7f161a8cbdb36ead587bfeac84238f7df218e2945f5b26d936bf7c18880f6
  - collect_compat36.py sha256=757fdeeddad6ce9dacdd87747a0c6308d9448896e4c83bcd2f45ce6ae3492690
  - own_predicate36.py sha256=161580379a9b44883d91cfe9f50c6948b86fc16af95b916abedc31050f4e3986
  - open_status36.py sha256=f38adfc7ef056f63d4c2cec37f8c1b739115e78a3072b631424d4216adc5abbb
  - scaffold36.py sha256=173b689c17e7ab1f0330bbcb6f6fc36fc82336850a52407b3e584aca148aee8f
  - adapt_runner36.py sha256=ea9f4d8680824f5b62cc0c494354c2e21dd3e9eb3f887a1746702e59b85e19b3
  - adapt_verify36.py sha256=797cceecf501ffce0cf796f187f8a818758dc73db82ab12f5206fd3460bc7263
  - adapt_compat36.py sha256=68c989702412d803954fd7fd80d0536cc4722eb2a01874f94fe296ac05187be9
  - fix_predicate36.py sha256=cd9e9fb1e70304533d3ff73f164f706a03bc63f1746030d0eb91bcacaa17d7c9
  - collect_hashes36.py sha256=a483a57d15244a7f499aa4c68143b35ecdc71e94896bf43f26b32217e67e0b05
  - adapt_packet36.py sha256=12d9ff7894fd5a8540ab043e73c66fc160f4e5a3784bb3ae64ab78d5374f4597
  - build_packet36.py sha256=3cbc5f70b76358e04c5c00efff11226f58c8b2805e9397d69262651317bc7644
  - compiler/kolt_own_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - bridge/bridge.c sha256=b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  - host/Program.cs sha256=1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7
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
  - inspector/Step36Inspector.csproj sha256=a6852cfbfa81ea6b2f13ae15fe2cd90a9297f86018b573397d9c61039164dcdc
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
  - build/int-v1-lowered.ll sha256=b5f7151f535ea3210026d4752fd10a8c678117babb63e583ebc5f75fd4e42da6
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=40d3d659a145d4371dad5c3baa3716f83a2ccfa4ea03e87796ed6f923a5c0497
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libownawait.so sha256=6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=a8e9c0d6e398d7ef3d24c55660d5c2f23a21d0807b1b677d0daf82b69fa0059f
  - build/migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - build/migrationawait.o sha256=a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9
  - build/ownawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=6c1e827d2b9cd525515c82aaf8d0a74d877b28b6625163c67d08779bd70cd097
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=3c07caa0657f20bb74b220181286df4f548fbcc9f93b2ca7b2d639a0e383bb2a
  - sensitivity/preserved/call/fast.o sha256=b978671e9fad7bccd7232c0a70f2a0029af45dfb68ccc8fe1aeb835347d406c9
  - sensitivity/preserved/call/libownawait.so sha256=65ec9e41c63d7ec9402a5c75490cb5a066531e2234c9b722d88c62f6c21a929e
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=bc5d429c507cc7a0d5a4c95fb6258e42c510946876c1688b465bb2c7c4c9ffd5
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libownawait.so sha256=592718cd4abc3d63214cc7dbed024cb107285cfdf314dd94ecc44b5436b94913
  - logs/adapt-runner36.log sha256=37e41544a2f8e1f53150b10f7f21880ecb1e95618155ee64b31547bd79a3d1f1
  - logs/adapt-verify36.log sha256=d95c49ce0d81358504026824c3b474a4561ec9f67c6c632b33a0b9c837e8eda4
  - logs/artifact-manifest.log sha256=109ff163e0d308896aec9291ea603763d10933e95f1ff09bf363fbf766427725
  - logs/build-fixture-cancel.log sha256=5f1b5dc0f3454c1f0102edc34ed6d464cf938499da7dace4c5a114929c689136
  - logs/build-fixture-completed.log sha256=61ce1f8de5167885f4a50e8017f9728ccae59f2d2d08d37970bf48c2aad35fda
  - logs/build-fixture-fault.log sha256=a807f062b4336b5e4085a689222f91506661503f676fae2e76b9cd07a134b05f
  - logs/build-fixture-pending.log sha256=9125b59b1e65407678c9812804f03e55d2d44d125c25ea5c32b957e8b7228c57
  - logs/build-fixture-race.log sha256=5098a282420d5036f74a85130d41dc0ee0ea9cb0102de7fe9c9c122f20394848
  - logs/build-host-cancel.log sha256=b7a58b30aef53e0fdd07e375355473c9ed331451ae6e7b5998a24a845a3e4e05
  - logs/build-host-completed.log sha256=e409d71791801faf7c371ed5f2a38e120f80a6fcea3a28b000611d017c69946d
  - logs/build-host-fault.log sha256=0a75163f459afe8addce2b8da50d2cbb6292c7570366df35ebcca2bf02437b2d
  - logs/build-host-race.log sha256=ba229152fbe47387ef762700e4ebf6608ff8c9413bb0f0f0c92555f251e31118
  - logs/build-inspector.log sha256=d579fe768c0d377662137ee208fd2fe463dbf07b022c1f3ef1b74373adfb69ac
  - logs/compat-step36.log sha256=c9078928410691f685943d7e0165f67646d397dc5522a23228873506307a0265
  - logs/compile-int-v1.log sha256=7df8738e1e6598430646e0a1c82c278f397796a2f9931e79f267b880bda87470
  - logs/compile-int-v2.log sha256=81a27ae13db225bab4ee7ea09ffc166810545f040a6a467e8cc625e1a62d7f1a
  - logs/compile-migrationawait.log sha256=48a3ca6fc86ba8f89e9024015a6ea32ea325884be5eb25baf8d220f89b81d665
  - logs/compile-no-metadata.log sha256=56dcf162001e3feaf474d2bf74612902170d3d875ea70de2c6501be36daa6ebc
  - logs/compile-sens-call.log sha256=89e81e997e13d55b2663c002254fbfa5a8b58072f6dada97aae2708e80291f98
  - logs/compile-sens-nocall.log sha256=399f93e9463a529cceb664576b9a0953bdba889fb8aaea9901cbc4f1ebab4acd
  - logs/compile-tampered-metadata.log sha256=efcfd0fcf9552d2028531f590ebfb9eb6660559e2dd1df2fed2d8381330b0164
  - logs/compile-u-await-in-return.log sha256=dbe3070fedec55b11db59e61bcc72689f0730bfa365d14db2c8f56a722a74982
  - logs/compile-u-await-non-task.log sha256=95bbb202249ba41cabe7f7196c459b9b6ecb28bfebab45b3daef8cef442005c7
  - logs/compile-u-other-member.log sha256=2341daf2ce5e6a7c3ba076c9c899ff31da160d66c36d50460e644ad456456474
  - logs/compile-u-suspend.log sha256=fa753f56aa0186e6332fc1de4a1abf596d63fd5a5f46b9f1d21c58c93d254690
  - logs/compile-u-suspending-call.log sha256=ce5bca64cd648879169bbcf4a34d311f18360b10ca81eefbbf7d3ef934a223df
  - logs/compile-u-task-as-int.log sha256=bd59aa089dbe12a35ea65488e3c08bfabef44a99d9a35dbd7a6b89722141fd08
  - logs/compile-u-two-awaits.log sha256=df803e3a2c1f2e808224f119c2f9a23d260b62d0e27a04f90aebee6e6ea81cfe
  - logs/compile-u-unknown-call.log sha256=149932db636aabe4ef640592f307fca4058996ac4f581b59bc955be773dad01b
  - logs/env-dotnet-version.log sha256=3c36e9bf7a56ee45a658c3b39920f1854dc02addd0591f0fec0c7c23dc467b1c
  - logs/env-gcc-version.log sha256=625e12165f0139bb8307893a95e22c6d80fef257a10e77a3f96af2e2c6078bcc
  - logs/env-git-branch.log sha256=983533367dc4d463ea565026962ce9fa1a0f7a980451b32b02e22963963c5a10
  - logs/env-git-head.log sha256=6f7343c537f1685abad127b0e15e307c234d13f70e25a05d099cc5002e202eca
  - logs/env-git-status.log sha256=34f6765e8a5d729eff7129b113e873d9db7ea87ac81bf4ed21d483c78925e1cf
  - logs/env-git-toplevel.log sha256=057220196da6346e55851ae81493ccce127150fd2f6492eb518a50785dc506da
  - logs/env-llc-version.log sha256=db6208b9e658a84ae1c138027a203f45815c330fd8747c6c498fce2c5090f79f
  - logs/env-llvm-config-version.log sha256=de648b6195f2b4b1920743779219eb4f2728ccdb03813c45c02b6d8f4a34c372
  - logs/env-opt-version.log sha256=cec4d31b5b1987712a7656529c181a0f596267c52c4fc4040ebbdc27ef728636
  - logs/env-python-version.log sha256=ba388454f7f79f25ab9f6093db288a99bf3bea14fb0b3566780fe99f9d86f53b
  - logs/env-tool-identity.log sha256=e5cdac8687b4f17a21ca026a9e527ec469546bfa7e1d43033b84c9a5aae85216
  - logs/hashes-step36.log sha256=cae9fe97dac1d6a9e14bb7d3c69cf6d43fc4532aa623d176c45e71a91615eab2
  - logs/int-summary.log sha256=bac7cbfac0623cbf912742d7d56f6f4d53b86639455f7a38b23ede0698c95df9
  - logs/link-int-v1.log sha256=8b9bb0f1639cb0a7e6922cdee0ef861c6fc6e10ccf0fa68411afc3cd37164022
  - logs/link-int-v2.log sha256=9fa7b1ddcad8fc54f28c642030fbef743fd5f9c837fbaec87f36c51a25264251
  - logs/link-migrationawait.log sha256=0940449d1a551a659d933cd6e6b51bc8c26134d77e928666aee943d66ee2cfa8
  - logs/link-sens-call.log sha256=79b6b220326c097233a5d1a97da45e7aaafc16a751a8da27a779c295fb9fa25c
  - logs/link-sens-nocall.log sha256=ac44f21788cbdadbf5eeb5170c6d77d1da36f2a7ffd79a1d93372995d6e528ee
  - logs/llc-int-v1.log sha256=16c0d17c2797d88010452bf35f33e73f19a92d7c830db4d32083db6fe26ce9de
  - logs/llc-int-v2.log sha256=5b8e86d1221e3458a0266a53d8f1f09d6e0ea0dac1591e95c5b176924d80e982
  - logs/llc-migrationawait.log sha256=9380dc746a7f072c21764db433dd433ec54ee83b0432668ff26fdb5ab83ecd23
  - logs/llc-sens-call.log sha256=b8714bb35546ada29a4d4089fde0eb7cf6431c921a22dee12ac35b99434fa284
  - logs/llc-sens-nocall.log sha256=87633426b63cd886c250ae632a92f2350b1e19f6bb3c47fafbca274f38c4a6e7
  - logs/metadata-blob-compare.log sha256=a15b1035fb6d999f57a13fa3cc364a2bae7a0bb541c98107659b5a19dd7e5d0d
  - logs/metadata-inspector-cancel.log sha256=bda02489b8e9ec52885cffcbd8675baa488c1d05e59a2b5fe14c2af8a453aabd
  - logs/metadata-inspector-completed.log sha256=2a254238162c37c7a20caed3888354705cdf24d16b705212faaeb7de26bb901c
  - logs/metadata-inspector-fault.log sha256=72e90c35efa1c41ff7e2224d3d7684173d052af1a790e22f98e5e6b3917f610d
  - logs/metadata-inspector-pending.log sha256=98ae190a0c513ac92ba4dd17a651cf3088aab0244cd542bfacc8760b78c7e0d7
  - logs/metadata-inspector-race.log sha256=9f5d9ca686673fc4356604be231d09fcae005bfec13f15f8a50dcb0ab5fe406e
  - logs/metadata-inspector-step24.log sha256=9d6d5442f264a66a9888ae0472c3e97ee327d7233572b6d01a0615045b6a8734
  - logs/nm-int-v1.log sha256=dd5734b5b0bc16efe79b0b73da9f84ccc7e8dc53176d3f86fef29bcf6f154a99
  - logs/nm-int-v2.log sha256=0eea099a5f08f1ee2d7237812015d742fb9d1cff7fd561c43365b9723f97c92e
  - logs/nm-lib-migrationawait.log sha256=8fc680dda446c8c5dd4e17bf06b3bcb2b80c5b27a945076d7a48eedc7c375c08
  - logs/nm-lib-sens-call.log sha256=2d0c47fa7b90ff851e54deeb54885efa019bb08a7b1e9c60b66fd7ecfed2a1a9
  - logs/nm-lib-sens-nocall.log sha256=9c9bf74041177854f1fda3260dc0a1633fc65b6d4180a78a8349477515a14a73
  - logs/nm-migrationawait.log sha256=4394aea89ba7530e9024360855849270328ee5f72135f5ef614508df580c206e
  - logs/nm-sens-call.log sha256=3fc0873047b037128975fcc3dbe7ec4fb560e2356cd08a90508be439de165891
  - logs/nm-sens-nocall.log sha256=794bb5d0c003147f66a19a2528fcf6e4f6a15dfe609698bcb19e04f418a10177
  - logs/objdump-migrationawait.log sha256=48e6a4ff6024ecf82287e600112f07b361cdbfc0f4e3c69ddc7b9c47ee5333ea
  - logs/objdump-sens-call.log sha256=6546ee04477b8a9fc20bc2694c24d346041f0a1d5ea0d1aba055c352205a2ca0
  - logs/objdump-sens-nocall.log sha256=b6946b6df1cad8445b57e52588098684d17e0411dc31bae5d776fe30f382ef9c
  - logs/opt-lower-int-v1.log sha256=6ece93793463755d70f275f968368fa1676eb6db3d6eb0804a6f46f73d85f841
  - logs/opt-lower-int-v2.log sha256=402fa2bac0d80a68e24389a117d49064a7764ba77a1dae276a2e2153f962c1cb
  - logs/opt-lower-migrationawait.log sha256=909d15b421a938ac71f8af693843b23698b5ee1dd885c05bcbc21bcd7e72b53c
  - logs/opt-lower-sens-call.log sha256=2bed93e2e70a212bd96bb21e1f2e7f920cc72c64e94d4b186b78db6c0076a9f4
  - logs/opt-lower-sens-nocall.log sha256=ee01a7c2f0a5f3c82cd07b34b7e01cd69784c5feafc92ab5bb49a68c85177927
  - logs/opt-verify-int-v1.log sha256=0c3e5e2cec7297e2fcce6fab41add37d89011260c56d92d746f1b1d37f6fb30c
  - logs/opt-verify-int-v2.log sha256=bb445c7177fbf50c3ab8bb0c854228f1e656b8415960e9b3cfac14f4bb652777
  - logs/opt-verify-migrationawait-lowered.log sha256=caa603538b591364bc5107d0571fe0da714926259d70ae269f37d3880b653b30
  - logs/opt-verify-migrationawait-pre.log sha256=4e254835669356fba3091855e6a871ae1ca93b6924119e9b4ab27ddeb3f4a8ee
  - logs/opt-verify-sens-call-lowered.log sha256=cd379ecfe6284bfcd0657b5dc175e04cb9335dccefac9ad40e14bc9849a3ff0f
  - logs/opt-verify-sens-call-pre.log sha256=215c969e4dc1d0ff3532d3465986291cc634466a4610c9b3f1d3cac17071f1d7
  - logs/opt-verify-sens-nocall-lowered.log sha256=f6739fc488f37a2e288edd07d773d46e2b77a001fe5c4c302826c2322d884329
  - logs/opt-verify-sens-nocall-pre.log sha256=66062c53fd8453728c748c558e24ea47962f81d304017187f5dcfc536fc2971b
  - logs/own-summary.log sha256=30d800d0370962d6a75543014761d85d81f06a5e80143cc5c55e15ab438ac3d9
  - logs/regression-after-on-gc.log sha256=425173113e6358d6a7002e028c5197c9de596003579142d94fbe218c28ecd026
  - logs/regression-after-on-late.log sha256=9642e03215eaf097843f811825c93d25929a69cf4265a585cdad094d2d551111
  - logs/regression-after-on-own-teardown.log sha256=57861e6a85d19c91f3412cacde4c8edc7b45f5bc79ec3e10878a45f26899fa6c
  - logs/regression-after-seed7.log sha256=39efcf31cedd873d5414da1056ed400cfe49adb663bdf60fd4be0f3e40b69f06
  - logs/regression-cancel-on-fastcompleted.log sha256=4314e20610f19ddd375f1b80fa570f0cb8e821463eeee99f4eb922fccccd385f
  - logs/regression-cancel-on-gc.log sha256=0cd17340f78f733cb9f1b03a84650f6b8ee2870d5b3f52aade3ebc68dd3ef515
  - logs/regression-cancel-on-late.log sha256=8c4bbfeee3d03520fc32f1cf787cdf28d0c2b8a209108cdf3186e93602941c50
  - logs/regression-cancel-seed7.log sha256=f2e51a38e9178567f1a4e8c5d278731e5cf4fd4d4a7f1eb2683ba94071ecb818
  - logs/regression-fault-on-gc.log sha256=40c9d9b9092b1dc552863ae6f032373081dd91aa8c068a0f65f7727be80cca68
  - logs/regression-fault-on-late.log sha256=52f39ed4614f5a7a9ef339d2e1e260a5752f0afe5bad3cf90d72de604de55320
  - logs/regression-faultreg-seed7.log sha256=ae9e647f9afadbbd58aa7db44efb4211273aad5b78c3afa4a26865f5329f0884
  - logs/regression-gc-on-after.log sha256=2b3880146640b7d0d8bce0f4cdc987777301fa9b6b52399391723ede6fa71ebb
  - logs/regression-gc-on-own-resume.log sha256=d7dc3b355b2c5f03c5efec7ee5f20c33d24aca7b2157c2cedf7e69902e8c77da
  - logs/regression-gc-seed0.log sha256=419f76d95a15469ccde17dd0f0b03389b084181b1f8405188e6a3a4521058319
  - logs/regression-gc-seed7.log sha256=8cad6082e9c41e5ced8e2f62f671d2e7eb4e7b107a5a1e6351222a1b3ef1c7ee
  - logs/regression-late-on-after.log sha256=3c33fd44ea8d6fcc3d5b80ec2664d250e41151a650e45de711167178b240a690
  - logs/regression-late-on-cancel.log sha256=69baec69a6552405a9d133fe38d54f4227d00aefee80f452774523755dd133e7
  - logs/regression-late-on-gc.log sha256=a7a6c514ef1ed70db08ebbc840b0014d44988df2412b56f9946533e766960435
  - logs/regression-late-on-own-teardown.log sha256=d7d46a76796f42b421c3bce3da40541d0fd7c7db8da987644a11edb6b9a4b39b
  - logs/regression-late-on-race-success.log sha256=a9d9cb922f6dbbd20ea5562f5dc4874b06913f3f34231186ca732693152da9db
  - logs/regression-late-seed0.log sha256=fcecbf60fdd524fdd1068c7683f8544b48d17f6282272585506ff4a5bb82652c
  - logs/regression-late-seed7.log sha256=e20812f231fc6a4eee392b06555120908424a2dae875e23ca21f740508110218
  - logs/regression-own-resume-on-gc.log sha256=475035810d76679a29b70ffd35edfeb399fffd8c9ffaf20a52626e977e22bbd9
  - logs/regression-own-resume-on-own-teardown.log sha256=d9981d6485f6adb477b870436bb8a6255df91358e863a01ea968e4874d558f90
  - logs/regression-own-resume-seed0.log sha256=6c0eb87f55c73e0461a4dd8e150a46096800144d59041937de5dce61c7dedaaf
  - logs/regression-own-resume-seed7.log sha256=df776c2fa9613aea565f8aa0b45f5e01fabeec8cdcd4b9edcafd8a9bd5834caf
  - logs/regression-own-summary.log sha256=ba16424897bed1692cba4b19fa9059f72e2a5da18ebdef38e28407380fd2f88e
  - logs/regression-own-teardown-on-after.log sha256=47118d478f1f44477750c687b322bb5b62bee483db1689569c8c813701ed6f41
  - logs/regression-own-teardown-on-late.log sha256=c8b4420a0ca8ed1ad45344602a988c2bcd8f6485687e8515f94d4cef1ced3755
  - logs/regression-own-teardown-on-own-resume.log sha256=af03cbfe09552c7ae14545a188b9039a0879713d09727a4bd306f176b488604d
  - logs/regression-own-teardown-seed0.log sha256=d9827c76925242dca2802e51f16027fcae24939032d551e76a6381a428534b65
  - logs/regression-own-teardown-seed7.log sha256=5bc09317eccd8c2d43fdec0d10736e9a735a9b10d094ed9621161686ff9486ca
  - logs/regression-race-cancel-seed7.log sha256=0ae98733e7dcb247b849db4c46a1107a8d88ea6f9e6690ead3e1b246c5ca279d
  - logs/regression-race-success-on-late.log sha256=11c3ac617ec5d02b237dfd43bcfb79389e628cbd1d4b42d4ddb3dcc37fc7027f
  - logs/regression-race-success-seed7.log sha256=848d2ee55efb9eabf0ca7816d405ed3e3154a2688520fe564c040e8466925611
  - logs/run-after-seed0.log sha256=c56b93c4a244adb09989dbb7d9a3029cfca86ff2add8e318d614a7520c5aa237
  - logs/run-after-seed7.log sha256=20ebd220900e54af4ca0cb8db5afa4db4892a606598154a89f7d22b90896068a
  - logs/run-cancel-seed0.log sha256=8be6678097d7aa113356a6595fec9e980a6818841a37a9c3032e20c76db8a8f6
  - logs/run-cancel-seed7.log sha256=cb782447332148017b148632c0a06a4d949a64b0d7acc6206973644d22a2a824
  - logs/run-fastcompleted-001.log sha256=9d99f819b780d4245408c46af4ed18ff91c8311316812866ebcdbd9ab09f0896
  - logs/run-faultreg-seed0.log sha256=8903a1ebd1d76f4ce5f2d4243cc6ee06b0fed9809b9578389fabfa732698461b
  - logs/run-faultreg-seed7.log sha256=b627cb1d79021dd40f76567c9343abaade0359ef830f63a42e68f3a9af044ec5
  - logs/run-gc-seed0.log sha256=7bbc311487226ea2bd024392e66b6a4a1286824930ad9371c783521fec590eb8
  - logs/run-gc-seed7.log sha256=340e80db91942cbc38fbaf1372cfe5dcb619412440977a44ea5e3e76875bb83d
  - logs/run-late-seed0.log sha256=fc36d1033a2954ce59717cfdd54ede03cb77e2fdf8fcea6b4842a46c0cda09d9
  - logs/run-late-seed7.log sha256=82dea632e768bbd8beb6b661180bbe518fa8c078a950cfdccd533e8202cfd13e
  - logs/run-native-int-v1-01.log sha256=b91e6a9f7abe5e1efaf7c75c86dd82c4d6d99b41a0e77c4b5c828d755bd8b5a1
  - logs/run-native-int-v1-02.log sha256=a944fbcc1253f26a537ead26ba68d2aa675aa54d30b5f89e659ea7b7baecf60d
  - logs/run-native-int-v2-01.log sha256=68267365b0fdd121257b0a7bfd5ced94d1cd148c869f3abf344da3b93b1aa763
  - logs/run-native-int-v2-02.log sha256=0b65850cc683ea06409cecbf0e6df20756d039edd82cd19bb18f7f794d2221a8
  - logs/run-obtain-001.log sha256=5e3d6324f35029b308974e4bb04364e86b56186b3d1971a46dda7194fa6e3055
  - logs/run-own-resume-seed0.log sha256=ac5f411b2a17bd2bf0aedd43a128c35362f3baf6164654fbb3d78144bad550a2
  - logs/run-own-resume-seed7.log sha256=229e0eeb2ad1c8e299d58c85f86984991b4badaf59318c2050da56606363e07e
  - logs/run-own-teardown-seed0.log sha256=305d2a98a09028c003dd6f3094e16654a798aef17a9178b783265f68df23859f
  - logs/run-own-teardown-seed7.log sha256=19f0acc6a8c65b01977046896e750376594554064491daf819896455aca396e1
  - logs/run-race-cancel-seed10.log sha256=284cc37cf4427fd4d03e5eae0605757c58ec180b2e7f53643eea981a3d660bb0
  - logs/run-race-cancel-seed7.log sha256=83fbd0154530900bf4288d0bf80697b8c8930e36006f73a8b622a3e7ad382883
  - logs/run-race-success-seed0.log sha256=4fc11529cdaff753aa9dd259d31e39ef6302949c48fa70e7b2dca092399c7726
  - logs/run-race-success-seed7.log sha256=95e6ceb474d7785d46c26f1b76573065d1c5f9e6351f7cd2bb4663093f4d1b2f
  - logs/run-sens-call.log sha256=e6d7a2f4d2009b7c1071dc8cc72e7bfe94028eed2d0ded140c4fd865002377ee
  - logs/run-sens-nocall.log sha256=2ea164a5b4ff40e19a640bb750b747fed4781514de44cde2a8eb7c77f59435d7
  - logs/runner36-stdout.log sha256=9ff5e7fad68f2fac0527c55a9e41cff631a9c402fa9c55788c1134d3530fea59
  - logs/sensitivity-summary.log sha256=5efeccc374ce01500e9972f3c3bcf75765adc4dc8a9e002754bb276a55da8334
  - logs/task-start-compat-step36.log sha256=34596506a80a312503fd701f8afa364875b91aac09b2bb1592d47e589d35f843
  - logs/unsupported-summary.log sha256=95d4787f2ccf3dbec96f9317a4d1b7c574aac3db098922c5dbf5bd4726a278a4
  - logs/verify-step36.log sha256=c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733
  - logs/verify36-stdout.log sha256=1b672461944d1eb8ede9c1509535a37137c0ea98d0a9716b461de4a8bc6c1a18
  - logs/first-failed/verify-step36-firstpass-stdout.log sha256=0ea76b0ed1f541acf75c30f2764cea12ddca91b2c719b09f84ed58a8a608db80
  - logs/first-failed/verify-step36-firstpass.log sha256=6ac0bca5244e9f7d7c7c5b3a1c9aee10f5afc25f316e5ef41025481b5ea4e894
  - logs/first-failed/runner1/own-summary.log sha256=ba5203fa7605b7c7b11ddb83fd9ab96b4e58f6849298734a75e059daf1fb6ec4
  - logs/first-failed/runner1/regression-own-resume-seed0.log sha256=76852ad395a560649f506d30f86b08a430133ee76fbe9ca6a2591c12a7421cdc
  - logs/first-failed/runner1/regression-own-resume-seed7.log sha256=70563d9b9784c0806a209eb75816dc8001ba79ab2ef28dc2f18212b6c5b348af
  - logs/first-failed/runner1/regression-own-summary.log sha256=8c8a6c17c9240eaa6b36ad661781674c1cb6ca21aca734bf15aa1ce0885c5da7
  - logs/first-failed/runner1/regression-own-teardown-seed0.log sha256=06a69d71fd44c8d8ed27e59a517883877b9be9d8f4cae37ee6e5efbfa6206955
  - logs/first-failed/runner1/regression-own-teardown-seed7.log sha256=2aebed48782425012f02d1e5d1dc4590718c0c88c214129f0d58c03816a96356
  - logs/first-failed/runner1/run-own-resume-seed0.log sha256=ae972aac4fe98e521224d37785042c648853e0881657010664d2c9d178664477
  - logs/first-failed/runner1/run-own-resume-seed7.log sha256=18e5098bd112101c95036b98f8a3d40b84addca4e18d5ee13a3aeca5c91d8d73
  - logs/first-failed/runner1/run-own-teardown-seed0.log sha256=7cbbd196c3838a0b7db5a044be55f49ca146671bdfabfc82d5de423e813396c5
  - logs/first-failed/runner1/run-own-teardown-seed7.log sha256=55b9af72e89e008a50c9f361b3f051aacc1524dd0fd615febe571fd8e0a05c86
  - logs/first-failed/runner1/runner36-stdout.log sha256=2dda571b6126d7ae12f4b8630c8a7d7e89c4846fcc9bf09aee88f3591b52ba56
  - logs/first-failed/runner2/run-own-resume-seed0.log sha256=3a6843dc9a58d87129966880cd5e108f003bc83bd8b704e431cf5a613d480ede
  - logs/first-failed/runner2/run-own-resume-seed7.log sha256=242c20fc551eb21da9b7526547b85feef38365e2f9a000f8286778748a998dfa
- Evidence pointers (full logs under evidence root):
  - observation-step36.md — ownership protocol (bridge gate + generated entry + host attempts), both winning orders with overlap/seq evidence, exactly-once lifetimes, controls/predicate, preserved dev failures (runner attempts 1-2, verifier first pass) and explicit non-claims (general registry safety, ABA, GC overlap, migration, concurrent independent completions, internal-CAS simultaneity, ack race, measurements/mixed).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log — credited callback-wins traces (HOST_ACK_RETURN -> HOST_OWN_BEGIN ownershipState=0 -> OWN_TEARDOWN_ATTEMPT_ENTER distinct tid -> gate -> CLR_CONTINUATION_ENTER same token/Task object -> OWNERSHIP_RESUME_ACQUIRED seq=1 -> stage6 claim once + CORO_PROBE_AFTER same frame -> OWN_RESUME_INSIDE_ENTER state=1 -> OWNERSHIP_TEARDOWN_HELD seq=2 ret=2 + WAIT_ENTER seq=3 same teardown tid -> INSIDE_RELEASED -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 -> OWNERSHIP_RESUME_RELEASED seq=4 -> WAIT_RETURNED -> HOST_OWN_TEARDOWN_JOINED closeRet=2 state=3 before HOST_DESTROY -> destroys x2 -> TOKEN_RELEASE 1/0 + retired stage10 -> RESULT mode=own-resume claim=1 ownTeardownRet=2).
  - logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — credited teardown-wins traces (OWN_TEARDOWN_ATTEMPT_ENTER -> gate -> CLR_CONTINUATION_ENTER/IDENTITY same Task object -> OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True -> OWNERSHIP_TEARDOWN_WON seq=1 CLOSED -> HOST_OWN_DESTROY_CHILD/PARENT x1 on A -> HOST_OWN_TOKEN_RELEASE/HANDLE_RELEASE first=1 -> HOST_OWN_TEARDOWN_COMPLETE state=2 -> OWN_CALLBACK_ATTEMPT_RELEASED -> OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 + stage12 -> RESULT mode=own-teardown result=none_closed claim=0 ownershipState=2; no probe_after/extracts/generated release).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 gc regression on the same library (no own credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression on the same library (stage10 ordered refusal; no own credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (no own credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no own credit).
  - logs/own-summary.log — all own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate36.py — same-executable predicate: own traces exit 0 only under their own modes requiring attempt-overlap seq/index evidence + same Task/token/frame/TID binding + exactly-one winner + exactly-once cleanup; sequential/race/late/gc traces only under their modes; all cross-mode own traces and fastcompleted exit 1 (13 accept / 21 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved runner attempt 1 (predicate receipts only), runner attempt 2 traces (joined taskId print), and verifier first pass (292/293 preservation check only); instrumentation/print-only fixes, candidate protocol unchanged as recorded in observation §6.
  - logs/verify-step36.log — 293/293 PASS; logs/compat-step36.log, logs/task-start-compat-step36.log — backward-compatible PASS.
  - do-report-step36.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose synchronization and how the order is controlled); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Only the two deterministic scenarios are exercised: own-resume (callback acquires ownership, holds inside the resumed frame while teardown close is told RESUME_HELD, waits on the bridge condition, resumes exactly once with seed+35, teardown joins deferred before any destroy) and own-teardown (actual continuation entered and held before the trampoline while teardown close wins OPEN->TEARDOWN_CLOSED; loop owner then destroys/releases exactly once and only then releases the continuation to a stage-12 refusal before freed-state access). Attempts overlap as intervals with deterministic gates inside the attempts (the accepted Step-33 pattern); the winner decision itself is serialized by the single bridge mutex, which is the protocol under test — simultaneous execution of internal CAS instructions is not claimed, and no resume/destroy simultaneity is claimed or needed for the verdict.
- General thread-safety of the bridge registries/counters beyond the tested callback/teardown paths is not claimed: the ownership mutex guards the live/retired/ownership registries used by the gate, while other bridge counters and token-field getters keep their inherited prototype behavior. ABA/token-pointer reuse is not claimed: token_create resets retired/control records for a reused pointer value, and the scenarios create no token after release; retired-token identity is therefore not proof under reuse.
- The ack entry (@kolt_token_ack_yield) keeps its inherited retired-first form and runs before both attempts in these scenarios; an ack-vs-teardown race is not exercised or claimed. GC overlap, migration (distinct attempt TIDs earn no migration credit), concurrent completions of independent operations, error/timing measurements and a mixed synchronous prototype are not claimed; gc/late traces are regressions only. The link step argv has no -pthread flag (pthread symbols resolved via the observed host libc, link exit 0) and recorded DT_TEXTREL as in Steps 29–35; portability beyond this host is not established.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main own traces plus pre-/post-lowering IR and the preserved verifier first pass recorded in the observation.

<!-- end CHECK handoff -->
