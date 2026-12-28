# CHECK receipt — Step 59 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=59/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-59 freeze checkpoint pair (N=59/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2847617/2847617; mtimes 2026-12-28 08:36:01 +0500 / 08:36:04 +0500.
- Git: ahead 28 (steps 31–58 local commits, not pushed); only status file modified-uncommitted; no step-59 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to fa4db56d…a853063d34, superseding 56f570b6… pair.

Proceed with independent CHECK of the frozen step-59 candidate (actual forced Gen2 GC by the loop owner strictly INSIDE the callback/teardown overlap with the callback held inside the frame; exactly one resume of the same frame; teardown waited until use ended; cleanup exactly once; executor checks 323/323 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 59 boundary (complete, verbatim)

# PLAN — открыть шаг 59: forced GC при перекрытии callback и teardown

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 58 закрыт (`N=58/r=1/n=2/3`), чистый HEAD `3213a1e1f9ebca838cc5398a1ec4518bf9353486`. Его синхронный containment не распространяется на async. Шаг 35 подтвердил GC **до** completion, пока Task оставался pending; шаг 36 — перекрытие callback и teardown без forced GC. Их сочетание не проверено. Приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield; шаг 56 не расширяет её на `before` или `inline`.

## Результат и приёмка шага 59

**Один воспроизводимый сценарий: forced managed GC во время перекрытия реального CLR callback и запроса teardown одной приостановленной Kolt-корутины.** Проверяется только вариант, где callback получает право на resume, а teardown освобождает ресурсы после окончания их использования.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-GC-OVERLAP-1` — из `105-P4`, `105-E2`, `105-D2` | После подтверждённого yield настоящий CLR continuation и запрос teardown входят в протокол одной операции с наблюдаемым перекрытием. Принудительная managed GC фактически происходит в этом интервале, пока frame и ещё нужные callback ресурсы действительны. | Снятые при запуске события связывают Task, token и frame, границы обеих попыток и факт состоявшейся сборки. Они отличают этот случай от GC до начала callback, сборки после cleanup или двух последовательных попыток. |
| `105-GC-OVERLAP-2` — из `105-M2`, `105-E2`, `105-D1..2` | Callback получает единственное синхронизированное право на resume. Та же сгенерированная из Kolt корутина возобновляется ровно один раз, использует сохранённое значение и доставляет один правильный результат. Teardown не уничтожает активную frame и не публикует второй исход. | Трасса `CLR continuation → native C ABI trampoline → claim → resume → результат` и события teardown показывают, кто владел frame и когда уничтожение стало допустимым. Прямой путь сохраняется без libuv wakeup, polling или ожидания Task. |
| `105-GC-OVERLAP-3` — из `105-P3..4`, `105-E2`, `105-D2` | Rooted handles, token и frame сохраняются до последнего разрешённого использования. После окончания обеих попыток ресурсы операции освобождены однократно; нет доступа через retired token. | События последнего использования и освобождения относятся к той же операции и наблюдаются до выхода процесса. Это подтверждает cleanup в выбранном порядке, а не немедленную сборку самого объекта Task. |

DO выбирает способ организовать перекрытие и наблюдать GC, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Проверяется перекрытие **попыток**, а не одновременное исполнение resume и destroy. Не засчитывать второй порядок под forced GC, конкурентный ABA, другие межпоточные комбинации или новую миграцию. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=58 → N=59` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 59 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready59.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611.

## Cycle brief

mode: candidate

- Packet kind: Step 59 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3213a1e1f9ebca838cc5398a1ec4518bf9353486.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 59): .pdca/issue-104-105/rv1/step59/.
- Counters (from status): N=59, r=1, n=1/3; contract rv1. Step 58 closed N=58/r=1/n=2/3 @3213a1e1f9ebca838cc5398a1ec4518bf9353486 preserved (accepted unified containment in the synchronous boundary only; its synchronous containment does NOT extend to async; Step 35 confirmed GC before completion while Task pending and Step 36 confirmed callback/teardown overlap without forced GC — their combination is untested at Step 58; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 58 writer ses_d456052fcffedMWmVOgt0PNMeO idle/manual, no live handles. Step 59 opened by fresh sole writer ses_d454d272cffe5ZBglPmRfVZfKQ against primary-attested boundary pair sha256 56f570b60eeb723b09665753ebf639fea993b8f82dfd3aa9a4d02df7e1645830 (cmp exit 0, 2821200/2821200; mtimes 2026-12-28 08:29:45 +0500 / 08:29:45 +0500; superseding e7f9737f pair). Defect history for Step 59: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §5 and logs/first-failed/ (verifier first pass 319/323 failed on three verifier anchor fragilities plus its own preservation check; snapshot preserved, verifier-only fixes by fix_verify59_firstpass.py, candidate protocol unchanged); campaign history preserved (accepted synchronous containment Step 58, ownership Step 36, gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 36 pins).
- Form/scope: pdca-incremental campaign, Step 59 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible scenario: forced managed GC during the observable overlap of a real CLR callback and a teardown request for one suspended Kolt coroutine, checking only the variant where the callback obtains the resume right and teardown releases resources after their use ends (105-GC-OVERLAP-1..3): after confirmed yield the real CLR continuation and teardown request enter the protocol of one operation with observable overlap; forced managed GC actually occurs in this interval while frame and still-needed callback resources are valid; the callback obtains the single synchronized resume right, the same Kolt-generated coroutine resumes exactly once using the saved value and delivers one correct result, teardown does not destroy the active frame or publish a second outcome; trace CLR continuation -> native C ABI trampoline -> claim -> resume -> result plus teardown events show frame ownership and when destruction became permissible, direct path preserved without libuv wakeup/polling/waiting on the Task; rooted handles, token and frame remain valid through last permitted use; after both attempts end operation resources are released exactly once with no retired-token access. Overlap of attempts is checked, not simultaneous resume/destroy execution. Credited only for this scenario: no claim for the second ordering under forced GC, concurrent ABA, other interthread combinations, new migration, general GC stress, immediate Task-object collection, measurements/mixed prototype or simultaneous internal resume/destroy execution. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-OVERLAP-1 from 105-P4/105-E2/105-D2; 105-GC-OVERLAP-2 from 105-M2/105-E2/105-D1..2; 105-GC-OVERLAP-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 36: compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 are byte-identical to Step 36 (canonical pre-lowering IR build/migrationawait.ll sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b identical); generated @kolt_resume_token still FIRST calls the ownership gate before any token dereference, single cmpxchg claim point and cancel/fault/success branches retained. Host `host/Program.cs` sha256 fcbf4afb549dcb856f8c1604360711cb66c2d5432a3ebd75fd3dbe8a47f2cfe7 (derived from pristine accepted Step 36 host by adapt_host59.py) adds only: mode gc-own-resume (own-resume ordering plus GC), the callback inside-frame hold gated on _gcOverlapRelease in this mode, the _ownTeardownReturned flag set by the teardown thread after its bridge wait returns, and one forced-GC block by loop-owner A. No new .NET API: GC.Collect(2, GCCollectionMode.Forced, true, true)/WaitForPendingFinalizers/CollectionCount/GetTotalMemory/AllocateGcGarbage are reused verbatim from the accepted Step 35 host (semantics reconfirmed via Microsoft Learn before coding; codegraph consulted first for production C# symbols, .pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending; HOST_OWN_BEGIN binds same handle=1/taskId=1/token/child/parent/Task-object with WaitingForActivation, ownershipState=0, liveRoots=1, continuationEnter=0, bridge release/result 0; teardown attempt thread ENTERS (OWN_TEARDOWN_ATTEMPT_ENTER, distinct OS tid) before A completes the SAME Task; exactly one actual CLR_CONTINUATION_ENTER on a distinct pool tid (A alive) with antecedentStatus=RanToCompletion and antecedentTaskObjectId equal to the snapshot. (3) GC-overlap interval (seed7 exit 0 result 42; seed0 exit 0 result 35): continuation acquires OPEN->RESUME_HELD, stage1/stage6 claim=1 resume_count=1, CORO_PROBE_AFTER seq=1 same childframe, OWN_RESUME_INSIDE_ENTER ownershipState=1 held inside the attempt; teardown close gets ret=2 (OWNERSHIP_TEARDOWN_HELD), OWNERSHIP_TEARDOWN_WAIT_ENTER seq=3, waits on the bridge condvar; loop-owner A then observes HOST_GCOVERLAP_OBSERVED (callbackInsideSignaled=True teardownWaitingSignaled=True teardownReturned=0 teardownAlive=True ownershipState=1 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True releaseCount=0 claim=1 resumeCount=1 tokenDone=0 childDone=0 parentDone=0 tokenChildSame=True bridgeRelease=0 bridgeResult=0, same Task/token/child/parent), allocates 8388608 bytes unreachable garbage, reads CollectionCount before the collect, and runs exactly one forced blocking compacting gen2 GC.Collect + WaitForPendingFinalizers: HOST_GCOVERLAP_COLLECT_RETURNED shows gen2Delta=1 (0->1, matching RESULT gc fields, memory fell) with the same retention snapshot (ownershipState=1, teardownReturned=0, continuationAfter=0, frames not done, roots live, bridgeRelease/Result still 0); HOST_GCOVERLAP_CONFIRMED, and only then A releases the callback (OWN_RESUME_INSIDE_RELEASED observes gcOverlapCompleted=1 gcGen2Delta=1 on the callback thread) -> TASK_RESULT_EXTRACT result=35 -> tokenResult=seed+35 -> stage2/stage3 -> generated HELD->DONE release wakes teardown (waited=1, seq 3) -> A joins teardown (HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3, mode/gc fields bound) BEFORE any destroy -> generic exactly-once cleanup (destroys=2, tokenRelease 1/0, retired probes INT_MIN, HOST_RELEASE_PROBE liveRoots=0 releaseCount=1 before exit). No stage12/teardown-won/destroy-by-teardown events; no second outcome. This distinguishes the interval from GC before callback begins (continuationEnter=0 there), GC after cleanup (roots released there) and two sequential attempts (attempt intervals overlap, bridge seq acquire1<held2<wait_enter3<release4). (4) Controls earn no gc-overlap credit: retained own-resume/own-teardown Step 36, gc Step 35, late Step 34, sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same library; fastcompleted claim=0; obtain Task-only. (5) Same-executable receipt: own_predicate59.py sha256 bac6e307df3939565b937ba695f060e24fcbbdd07d8365b8a2eecd0c8a69ea17 accepts gc-own-resume traces only under mode=gc-own-resume with the full own-resume evidence PLUS exactly-once HOST_GCOVERLAP_OBSERVED/GARBAGE_ALLOCATED/FORCING/COLLECT_RETURNED/CONFIRMED, a gen2 CollectionCount rise between the two overlap snapshots with retention at both, and causal order COLLECT_RETURNED < INSIDE_RELEASED < TASK_RESULT_EXTRACT; own-resume/gc/after/own-teardown traces rejected under gc-own-resume and gc-own-resume traces rejected under own-resume/gc (15 accept / 27 reject in logs/regression-own-summary.log sha256 9cce40c8081a34a0e52743996d188203a46456f09d883555a56de71d9e3828cc). (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (7) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-36 artifacts hash-checked unchanged. (9) Preserved DO dev iteration before freeze: runner first and only pass exit 0 failures=[] (no runner failure); verifier first pass 319/323 — host-gc-source-order anchored its GC.Collect search globally and found the new Step 59 overlap Collect before HOST_GC_BEGIN, host-gcoverlap-mode expected exactly 2 host Collect calls (a pre-existing third call site exists in the obtain control, total 3), own-summary-runs counted run=gc- which also matches run=gc-own-resume-, plus the first-pass preservation check itself — snapshot logs/first-failed/verify-step59-firstpass.log sha256 c1ca7f267b6ef0ff2b3c08fb20f4558ebc8a4980d81aa400fcaf2569af500def, verifier-only fixes by fix_verify59_firstpass.py, candidate (host/compiler/bridge/IR/logs) unchanged; final verify 323/323 PASS (logs/verify-step59.log sha256 afbfaaed956ba6157776f46b6a6a126dffbd9411716097c0694316b6450a7507), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d454d272cffe5ZBglPmRfVZfKQ. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat59.py sha256=cd46370eefd6c205f4f58c1e8a16075bfe8fcd85239b082093a8dbb15e70888a
  - adapt_host59.py sha256=7bae887c0e9bc13b0357709fcd5250d3f9d028c85014b693ba160950c60e001b
  - adapt_predicate59.py sha256=a3c59090580f8b682aa3deb35f80bdaa8d41eb1ef352929934352bba97d2339a
  - adapt_runner59.py sha256=ef6b84e81c00155b36d60931a347e415511d4bf3dfebc140fc0ea4fb4e516565
  - adapt_verify59.py sha256=0b063a0f61509cb2618ffbe975e793b1e1b97f9646b1e67a32b876fa0cffa1a0
  - bridge/bridge.c sha256=b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=b62e0f6506f1470e04d66de8a6917a0832426d6f7e33df45d1c34a596f74db3d
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=470ed0491dccc77650bcdd88ea8391ef0d36ea0404b0f7174ef35acf5c79a4b9
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libownawait.so sha256=6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=f8d9de0964d061ba23b172094de1949e21e292091676dfed3ac376c7a1146a82
  - build/migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - build/migrationawait.o sha256=a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build/ownawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build_packet59.py sha256=9c9b23e5fcb394413e20f678a61ddd68f799cbcc3afd85cea85376f0334ab7eb
  - collect_compat59.py sha256=28b7304920e59ae1119f9ec72c34e09312c57d4612a959c5bb73f28437c30d62
  - compiler/kolt_own_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - do-report-step59.md sha256=f609c17c69547b5a8d5290ca332dbe0b309159dc39514dacde7d8b8378c52513
  - fix_verify59_firstpass.py sha256=2cff8cf38f320018b08bc2dc93839dbede633e3ef38ad897205eda0dd6c4765d
  - fixture-cancel/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-cancel/Reader.cs sha256=c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-fault/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-fault/Reader.cs sha256=102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-race/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-race/Reader.cs sha256=ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host-race/RaceHost.csproj sha256=9f8b4ca1e80a40bc13e28076570c7da800aaf122d86d45733f325bfc971a384e
  - host/Program.cs sha256=fcbf4afb549dcb856f8c1604360711cb66c2d5432a3ebd75fd3dbe8a47f2cfe7
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step59Inspector.csproj sha256=1e3ff5ab4248f5c73c58b3e2dc8a646ff3af136f7016e222a916406087073c4e
  - logs/artifact-manifest.log sha256=4bcc94dbe1ed2d9cc26fa37ee8440a65bfe33987bf93a9ae6d2e5aa7827f0b21
  - logs/build-fixture-cancel.log sha256=7a8d50cfea8df3b494538c20ad5351c9a5540db9125da85deb7ea8fedf636853
  - logs/build-fixture-completed.log sha256=957a2eb1f2cb879aa5b582e1ce19c3ca1af189f3bc95b31278e93db60184d017
  - logs/build-fixture-fault.log sha256=ec76de631e890411816c5d61234f332f9c7f2b1d757f51bfbc9d121c4b75b93e
  - logs/build-fixture-pending.log sha256=d8822a6206171f32057bb8a8b4272e21fed706616fe77ffa31b7de6299213c2f
  - logs/build-fixture-race.log sha256=cd68f681097e5567a1c8688270bf9613fabbca4fe5833f267ccf9175444817ca
  - logs/build-host-cancel.log sha256=e4773e237c193a253fffe5c6304e4e9eaf2ff5f2f5eec6972fad97021dcc2678
  - logs/build-host-completed.log sha256=36bbfc60e361a91fb044fb5346e2691e3c98ea55442086cd9569a5842223e40a
  - logs/build-host-fault.log sha256=b6ab5d93e6a0ad89b7a00eb3b2027e098e65d38ffa7b47e965c87d7ba46d7188
  - logs/build-host-race.log sha256=ca74695eb9b715c31b7da76b27e12440edb3d6339a7a7e4e9c4ca8ca53f817d0
  - logs/build-inspector.log sha256=fe9ce8199e3ec867755b53e69c9f5afaecab081425f8577ca9069a0db3476540
  - logs/compat-step59.log sha256=59ac49171fd51be8401807f07d3bf91ba10d945bf8baf604ac25046b2e277377
  - logs/compile-int-v1.log sha256=446f51d45de5396c7dc60385a9a06b157ef454ce9d2acccf7be17fc4891f6a77
  - logs/compile-int-v2.log sha256=dee309c894cae2a064022b10e449e067e8db0133ad566641628564ea2485f9c4
  - logs/compile-migrationawait.log sha256=37880b58da9eb429e13e1ecb293961ad249eb32950f408da48830f94884c2552
  - logs/compile-no-metadata.log sha256=8fa80ebd18deda7b747435f72866bd18eebcfe76c6f76af47e49fa2b89d817b2
  - logs/compile-sens-call.log sha256=c5e011103120041937ab3eb6e92a9dbdd15ecb677330d276b37cb84b43d66b99
  - logs/compile-sens-nocall.log sha256=dd3bf8d4f82651cdb534b45a96cd4b782d6c062a2df71b811f53f493fc7bf94e
  - logs/compile-tampered-metadata.log sha256=57394591982064d27781f6b820277d7ed2c44c549fd0721a01ba7de15e010bcd
  - logs/compile-u-await-in-return.log sha256=baea9e0ae18be6eb1cdfeb9ab017c019400c2df76133e3b5bf2df0401c8715e8
  - logs/compile-u-await-non-task.log sha256=2dd2dfe7564374f35ed49dc8def7ec37ccf2d7474e132ae9564f9400a4a49498
  - logs/compile-u-other-member.log sha256=fd38b2d1ea79d0aa53fcfcfeea6974a3b870aa9f936e6efe7dc3f1d968aa9dce
  - logs/compile-u-suspend.log sha256=e60f50dc86ab9a1002d39b3775954bd18917b285627dd51865617ecb350a2723
  - logs/compile-u-suspending-call.log sha256=a84db1bcaf6a7f64ee5e83152c3a651fa1f155b174091b8d48ad7dfd8895b2da
  - logs/compile-u-task-as-int.log sha256=5f6dfa8c606b9fc9111c9765772d82c6e86bdd18926b5972865654f25191e045
  - logs/compile-u-two-awaits.log sha256=d538d977bec57bce3b97416705d8e9ecfae23abae709897984317cc5a6c669d8
  - logs/compile-u-unknown-call.log sha256=d6c22e80eda2a58bd08ca4148a7c3dbf5ddfc63b536b6570bed9e3913575ea7c
  - logs/env-dotnet-version.log sha256=d33f6821a33cdecbeeaad8666a01d9f98c9d9929e0771f5db32688aded4b1d17
  - logs/env-gcc-version.log sha256=50c559ddab9cb98993d08018f5ea0c4396b926ec3fa88b0e542a235aea372f00
  - logs/env-git-branch.log sha256=c2e4379f2b848fb5f2130893740b6b1e294b4c0b6257fac410c64431ae8ab378
  - logs/env-git-head.log sha256=88e2ba25c19840002e93dde7fc69347fcdb6f95473072a9068d243f9d0bd1764
  - logs/env-git-status.log sha256=611e15c00e5ab8924b2e8970dd307aab0ce7f6ceefc0ecdf76075a4809378e92
  - logs/env-git-toplevel.log sha256=88d4e8e2475d4abb8e13d96ee57dc74cc4a4840127521758eef67d2b42738aa1
  - logs/env-llc-version.log sha256=009e6a6b9700d3da8f35d7b3dafa6044b198e55fcb65a13804788acb36f99c75
  - logs/env-llvm-config-version.log sha256=9b68e18ef20324666627ad98d6441a6e3fefe285d4d1560438a5e45072326bcb
  - logs/env-opt-version.log sha256=d28218dfdc2266b0e703ef52132fcc7b5d266f0a75a0bff549a443c4e7da69b6
  - logs/env-python-version.log sha256=181c610757c0912062a66837a883d28a6cf6454186157bcbe9dc0673bceee6d2
  - logs/env-tool-identity.log sha256=77de06298a5c23695eb0a0be09f1cf773be3b3c248d47ae5be18255daea07b76
  - logs/first-failed/verify-step59-firstpass.log sha256=c1ca7f267b6ef0ff2b3c08fb20f4558ebc8a4980d81aa400fcaf2569af500def
  - logs/first-failed/verify59-firstpass-stdout.log sha256=648c327ae086423e44b992179977f0e440a9f8a0a2d1ada8a76ea5878efc976e
  - logs/int-summary.log sha256=adfde59814b06695c78e92ecf60dc23e92576b56f403827262bd77472740aa93
  - logs/link-int-v1.log sha256=8c76f0060a5d47ab723213045eb96b1ea141c2e4ed1603cc788756a0a46709d1
  - logs/link-int-v2.log sha256=aa540751f0240981f13944a7c79348a22cf39bead7a82848a50f1339ca0d1162
  - logs/link-migrationawait.log sha256=d94616039d84669fb55c293d308196bfcd20bd6432d7ae3e9201f9cada471800
  - logs/link-sens-call.log sha256=2ab2485ea55838467450ef553d515aed7b3a6ce40ca832c29b9c5e28cc07e5de
  - logs/link-sens-nocall.log sha256=120e860d1b4da0e14c145da37f5c1c649303c50262394b0500a65463fd637afa
  - logs/llc-int-v1.log sha256=d8415c27f8ce1968736a1e1809b66638dee63c54ba69c408c0dd459ca90bab26
  - logs/llc-int-v2.log sha256=57c44012748b2605f52c2a36afffc25e41b777706e550dda40d758c535669c0a
  - logs/llc-migrationawait.log sha256=d17f3d8f6c3982b6958aefdea2346e98b1f527a0d939e0832fc7bcdcd2080ffe
  - logs/llc-sens-call.log sha256=a832302fe3833848ef904b254e5eeb5a3fb200f59e4f9cdba54c55efd96641d1
  - logs/llc-sens-nocall.log sha256=85dc807704bc9bb9d4a58322ea6e1f6a1e0b1bb005aca618640d2311b54754f2
  - logs/metadata-blob-compare.log sha256=b804bcb680d42acff42d486a5d6320aa4f3205fadd0a53b34f8fa46acd17b1ee
  - logs/metadata-inspector-cancel.log sha256=58480d2f4958bef3e7be7251f7ba7c1396f69642fa84eb2bdecdaa18f6ad0bc2
  - logs/metadata-inspector-completed.log sha256=306c6caecda40a8838a3bd791995c329c1f50ed4d7329f458a7cb63d1a7ed2de
  - logs/metadata-inspector-fault.log sha256=4d41450ce4e6d2fb1fdd46096cfa67419fd36eb82ddb6e9392d7cf2d5d85a9b6
  - logs/metadata-inspector-pending.log sha256=5ec77e926678b761f2e91e51b007241504eb84724af985643cf4bffd84fb2b43
  - logs/metadata-inspector-race.log sha256=fa9043817a3ce5b38013609b69ca7c04bf91ec89ecab98b31009b6f408dbed3a
  - logs/metadata-inspector-step24.log sha256=b2fc830c74e9d496b985bd74b13fd628dda37d419325e54fcebb5ddd1158dfb4
  - logs/nm-int-v1.log sha256=0d4585eeb6c5ca1c96a1beee13b726013a485c3704a3ce79c65f80d1803ec7ff
  - logs/nm-int-v2.log sha256=2f12f8254c9ce395a489eb31bb6e902deb6ce0d9d8bfd85d6b4f25c52f409040
  - logs/nm-lib-migrationawait.log sha256=4b963580fcc24739c8a076872c91bcce60919bd27eaf2e6e3ba059b7076cc974
  - logs/nm-lib-sens-call.log sha256=f639c2b3f480ff27203ea98c08cf98ec44c8254ced0d73a166b11ea08aef083f
  - logs/nm-lib-sens-nocall.log sha256=f6ac7a9b43e2ccc779460aaced9ee74db4a460ea4b0ce0328508365fdf57b21e
  - logs/nm-migrationawait.log sha256=4e56c7968f98b3148aacc4acff7ffc8184b605a2d10162f37fc2eb19d34db185
  - logs/nm-sens-call.log sha256=171e30e635bd611801ac025b37995575ba362d702836b674ceee4aa8789116d2
  - logs/nm-sens-nocall.log sha256=19803ddb1705c40d848332662d8e3d1a1d8d948373db7c4a737efea25e46af94
  - logs/objdump-migrationawait.log sha256=73fb3b08c7a1bdc2af3b6f7f58029a02946ee33d5ae722924fc737254f4bcf3a
  - logs/objdump-sens-call.log sha256=9829a421c72c28d18c1fb8d3400010635639b30eeb4d75af2bded0e50d22be64
  - logs/objdump-sens-nocall.log sha256=a4174197a25d71156ff2aa10687b97a6f1785d9830592032f24f310bf0cf5268
  - logs/opt-lower-int-v1.log sha256=633bacf0cdca3c61cae12b9cd8f2addf6a3073e4b96c14037b00e153039f568b
  - logs/opt-lower-int-v2.log sha256=cf0f5d64198c3881114797d011880fe9fdf878b6e3af7cec8f5ca15ca9c56606
  - logs/opt-lower-migrationawait.log sha256=15abf459c2d224fd495331b0b93bf00b28d1bcf5c1a4e77b2b94abd915d124b7
  - logs/opt-lower-sens-call.log sha256=6a836d79a504fd88ee6150423b7c0bca60a7135a90cbab4c0fc218a02bb1dbc6
  - logs/opt-lower-sens-nocall.log sha256=a25f644e3572fd558a6073936539292c2e630e0b22aade75bae45ec0c06e22cb
  - logs/opt-verify-int-v1.log sha256=348f3030820109e99f88ff6d777e40149c190a693e3dd28656abe47027a95b94
  - logs/opt-verify-int-v2.log sha256=d7abc03904dc452938cc0e6aaee999be4e2b30ddd92c307d8123e350f8b3a9f8
  - logs/opt-verify-migrationawait-lowered.log sha256=51e4410e54203198cc8e76091d1dc1e3950a4afae3a9af189c55c0b220f91292
  - logs/opt-verify-migrationawait-pre.log sha256=ffff793144328dceb28463f747461f29f907633568316bfdd179ab1d45301a1d
  - logs/opt-verify-sens-call-lowered.log sha256=9f51d2bf1dea3d1a8e230bde38573cf8c789ba682ffa0cc3a9c212717b7718d4
  - logs/opt-verify-sens-call-pre.log sha256=76f589b0edff41091612f7767c99306c9d9b5efaaa4fa7510a5dad65c2934700
  - logs/opt-verify-sens-nocall-lowered.log sha256=7e8b0f2a2756e48eed37d6a3cba0ff0a320b8d3c7e7019e5a6100c28d18f708c
  - logs/opt-verify-sens-nocall-pre.log sha256=47310ffd4b28ea9dbe4390a282169155d8577ac4a4fd105129a545b9a83e93e7
  - logs/own-summary.log sha256=6c541b1438b3b84385fd50ca949c70ce731c3416b2fe2b242efff33d1f787ea3
  - logs/regression-after-on-gc.log sha256=84eee8ac97c33d30390d367d8b7efb63de1dbf299ff6990d04215fefd2f13494
  - logs/regression-after-on-late.log sha256=c5bf0b8d44e586121ce1b79dbf27fbec7b59c94564c1f77003f076d8b5ca8a1d
  - logs/regression-after-on-own-teardown.log sha256=b04b6ae377002d2fe86eb0c48bdc01eae023321e70e15bbbc4e548b0ecbae6e6
  - logs/regression-after-seed7.log sha256=5b804d25cc7f7e7637414dd1e4ec7430b636ab7c7f1a3a2a0cbe4d9ae7b6a9b5
  - logs/regression-cancel-on-fastcompleted.log sha256=43a63564d03059402b0ae491b8358ddac289134c6d54a0c8670d2700e95f0bb4
  - logs/regression-cancel-on-gc.log sha256=45cac71d8085f06453c11c12830592784c017f9e1c110bc651df9d9116ee1d2b
  - logs/regression-cancel-on-late.log sha256=45530e5c6f710a12a73d72acabe9fc24c1ac6e5448643cb5832a5f077ed03c9a
  - logs/regression-cancel-seed7.log sha256=4022a9d38646a65d2ddb58c67b557eb1d1fa100bd072c058a0a7a114f18c34f0
  - logs/regression-fault-on-gc.log sha256=1d52777507230d991c0bfec28fc813a94f166ac75cf942560395977cf9c88a55
  - logs/regression-fault-on-late.log sha256=ba262d1f9706c8f3322b59b9afce1e81c14c6a2041398aac8aa33df7cd6b9d33
  - logs/regression-faultreg-seed7.log sha256=71e9a5cfd9b3948d9e5a54ac81a5f49dc40a270fd3b4b89252711fba4a5a52cd
  - logs/regression-gc-on-after.log sha256=471106cec13c6a9a1bd72faefdf5ced4fab97ebd6aa91ac2701e5af4659b90f2
  - logs/regression-gc-on-gc-own-resume.log sha256=4e969234df29b2ed37eec27a4385711684a5586be3c615c68cdb94b260c390ab
  - logs/regression-gc-on-own-resume.log sha256=1f766eaeee5958f105512df7364596ace376e9482a25c4589916158eebe7e4a0
  - logs/regression-gc-own-resume-on-after.log sha256=3a288b59523cb1b213e06f553f83672a41cd0b9d3cc4d70c6a2c0824920b62f6
  - logs/regression-gc-own-resume-on-gc.log sha256=44c6b7d98e4770aea289d73e644939369c4f1a94ddc0bb9436e93fcd16e0c078
  - logs/regression-gc-own-resume-on-own-resume.log sha256=709db29a28c25692b6fc9cda2d08e10d4b087214315dd5b6116e88da2ec0d29b
  - logs/regression-gc-own-resume-on-own-teardown.log sha256=0846b3bb05833dc83565e58e9edadbd4443619b3ad997ca03aee88b7f86f2259
  - logs/regression-gc-own-resume-seed0.log sha256=d5177925da296ca7cf87efce83cf2f0a146fa2ce57da9710ba262460e3110c6a
  - logs/regression-gc-own-resume-seed7.log sha256=fb836c1e8f5281513fbb0e26e9cd2abe9e8823220fbe9e906460c5d12bf6811c
  - logs/regression-gc-seed0.log sha256=452fc41efec5bed65da6d75189bbf924d7829699b1afa65ecdb79c8b5637bc87
  - logs/regression-gc-seed7.log sha256=0949b6ded0ff27254731c4f8739dffb1f88c0d497d49af2a58026289c8ac5451
  - logs/regression-late-on-after.log sha256=a67cf22a69c6f53e3cd09be23e415da4263d9abdb0a77866c0e5a809c3af6cc6
  - logs/regression-late-on-cancel.log sha256=c396097aee44b75e05b53c1546b7da7b30fd5ed75f813e4ff2ecafd043a067e6
  - logs/regression-late-on-gc.log sha256=a720e58f087f7933334ce42a5fa37ba70bbaa080767d9dab9f281eb78a369dfa
  - logs/regression-late-on-own-teardown.log sha256=00c3fa7f01a9636bd027029f07373d7fb647383720f58b2c87e5cfd8f5f39fb4
  - logs/regression-late-on-race-success.log sha256=3756766e212856992f9d49de9b80aaaaac9ec9d3aa603cf06c5f0936700eb54e
  - logs/regression-late-seed0.log sha256=91aedc22c82a81c8486292fc842ff2627b1a26a5476ceca9b56633fce9570f0b
  - logs/regression-late-seed7.log sha256=cf2a7196380a0555e82d09c083d71c97ae1e4afafe8a0ccaa4e322a54a3bc936
  - logs/regression-own-resume-on-gc-own-resume.log sha256=d250c4ec1a31d04ea3029ea4bce59e101563043da7e7e55ff5ff607eca023b95
  - logs/regression-own-resume-on-gc.log sha256=2aebea911ea2465389a121c47551e216838dfe73e03388f79903504e682c2b34
  - logs/regression-own-resume-on-own-teardown.log sha256=4aacba14c057abec66291bacaf196940d37902eef888cdcf909d1e53b51b46d1
  - logs/regression-own-resume-seed0.log sha256=20910dbc981c75bbf0be1ff839ded40d9d3f6fd2f96d102a2e816bd11f87ad8e
  - logs/regression-own-resume-seed7.log sha256=33dfac28ff82b0a82c8ef43ef075e101b79061a7ff66489a97d93f35581bdf54
  - logs/regression-own-summary.log sha256=9cce40c8081a34a0e52743996d188203a46456f09d883555a56de71d9e3828cc
  - logs/regression-own-teardown-on-after.log sha256=f788513f7bab7aa62e77a4c36d29bf6976a61691c027894f42b0c0405e7a9325
  - logs/regression-own-teardown-on-late.log sha256=b4e50e35bf87e9ceb820a6db6fbeee644cf27df1ed0ffe5d3a99d70444855dc1
  - logs/regression-own-teardown-on-own-resume.log sha256=3985daf1452798230a3457e53e469b6d0633ef0a15f2b4c487b9accc9f075a50
  - logs/regression-own-teardown-seed0.log sha256=33af5f4a3a3ad09aca000254c5374404034f2f14fdbf9ae6fa3e0069e1e1a192
  - logs/regression-own-teardown-seed7.log sha256=21437b848240bcc206f532ec5b595767901a84a86734380e6e4fd2ae9b4cd22e
  - logs/regression-race-cancel-seed7.log sha256=437f517efc6628c448d2520c705d1d844d0161055d1d989539f0ced94da7a589
  - logs/regression-race-success-on-late.log sha256=74c625baf7b10bd2155b85de3bac1d77a430f4f4a756404f96610cccd48ba254
  - logs/regression-race-success-seed7.log sha256=966ab08678cf080f49a9996238967208374c7c1a0e4aadedf31f46145ea3df70
  - logs/run-after-seed0.log sha256=09f1e01b7a8ae2507e487c9bdff1f9a9a791e78380d170441687d826095df45c
  - logs/run-after-seed7.log sha256=af948cc5de7247c4c51a89712d98fa838c65d5ded908c694ca9bcac64678e526
  - logs/run-cancel-seed0.log sha256=eeed2f7ae40da4086dd138fef90d5887dfeb9aee2625f9b372b9adc5a0c79dfd
  - logs/run-cancel-seed7.log sha256=7d948c244e63e95f772a10a251313f43fb8356b684c06ef6b19b9679a0e70624
  - logs/run-fastcompleted-001.log sha256=a9ba556308442d6b06b220cf8b7357bf61cfdec07272b6097dd3dc5877a03e62
  - logs/run-faultreg-seed0.log sha256=8c09296398379c791b6d2dcbb59a108bac8fe7594814f882b0e52b91274568cc
  - logs/run-faultreg-seed7.log sha256=ab4b13c704470ecbc8a3a8e1fbafe8fcc9a4f40e5330e90cac6c7000ed4ca2c5
  - logs/run-gc-own-resume-seed0.log sha256=721852b8831077f8a5f93f0ca0ee779281a5325b77eb7947d5f4ff75b2d04b68
  - logs/run-gc-own-resume-seed7.log sha256=c2ecc00e9b7e76fee1b5ff39d3ad57d74ae4c317b0e96e67b690c24cb47b0a44
  - logs/run-gc-seed0.log sha256=8c543bbf8a5cc3de90286644df94905dd552f162b44cea9fecf225711d2d4800
  - logs/run-gc-seed7.log sha256=aec272b261bdf4b3c5f8a96506c47d3080e87b7c3082a542bf2d7036981bb00e
  - logs/run-late-seed0.log sha256=30ff5259a1c3428b0f794fb392f7c7a144d4ea7fd2f77790045fe67a5f1c91cc
  - logs/run-late-seed7.log sha256=50a9402676af1bbe877dc79d234269b5e6cc0479d19f4741e8f27d3b2b6f3d93
  - logs/run-native-int-v1-01.log sha256=688b1fe4f3ec9939f86533b25d7d1e763bdbe835f937ac24dfa75c73e9b4e6ec
  - logs/run-native-int-v1-02.log sha256=7cf6885acc7e2430bd26927c597e73593c9c8893de9d74242995603b8e629685
  - logs/run-native-int-v2-01.log sha256=97d0f815d90b320855dc94c5a37ff1d4853b687c3422efe6884e1f5903d95db2
  - logs/run-native-int-v2-02.log sha256=05c4e96da47264c1d744513ad2da36184fe1c40bb190cfefba94852a127af7db
  - logs/run-obtain-001.log sha256=032c90cf4aaf4ade64457a6208f7317ec2c1fa646fa811f7a8db8c44e75f98b7
  - logs/run-own-resume-seed0.log sha256=90b7ed3bd2b485a84773a2b3473bd82f217df9eaead6b728f5312f11e292ac90
  - logs/run-own-resume-seed7.log sha256=8ade6c62e3369357fd2268325aec102993b665f30abab94e24b3349ae7f7339e
  - logs/run-own-teardown-seed0.log sha256=260551ca44916deb0a33a8ca7c853068b245970d2ebe99ec02ca94d00a902000
  - logs/run-own-teardown-seed7.log sha256=007bebd7c5359f76f94300642a9ca5959f7d1355b4c1f4bca283d49336df746d
  - logs/run-race-cancel-seed10.log sha256=5f2323041b10051cfef5667cef7e45ad7f62ce537420ead28c43dad13ec426e8
  - logs/run-race-cancel-seed7.log sha256=beb51228eb909bf9e1ae1c03b6adfe29342b5d29e064e2f376c64a9e1e2fc4d2
  - logs/run-race-success-seed0.log sha256=3361907f27f02562d9787f66bb141b9401e4f26a203afa11a12c7bf36e5d9bb2
  - logs/run-race-success-seed7.log sha256=b560f8bb1b363cad32dd5ff53ffef70ac9ffda11966d4f132496c72e92c1843d
  - logs/run-sens-call.log sha256=17071ac3826c5d7e4767f999d79a7725ceb3f92cad2e8da07990d7df128e0004
  - logs/run-sens-nocall.log sha256=b1c1e00c703ffac977660b1d006b15caab1bb08495c966d830a21a28c518cd15
  - logs/runner59-stdout.log sha256=365f13fd08544a349e1c3e47e764b9dca81195c36f23e94abdbde1eaa4561989
  - logs/sensitivity-summary.log sha256=71c02d3375e63714c99b10a0c7a5c3eee19be8f927668b19683669044f0bccbc
  - logs/task-start-compat-step59.log sha256=3385a69ef2ee9231ff48b1c79036df01ed5572f1ba7e1efcb412fde03a911378
  - logs/unsupported-summary.log sha256=73bc1a3fd0a983454f59f1e448cea64e017b87687956595cd66d7663d1f10b97
  - logs/verify-step59.log sha256=afbfaaed956ba6157776f46b6a6a126dffbd9411716097c0694316b6450a7507
  - logs/verify59-stdout.log sha256=4d1730c3480dd214878e68b90d61108bd6046893f24ee551bb7a43554fb03cc2
  - observation-step59.md sha256=ca5f437ec489975e0e1418ba2e3696dcb93587b83112b70310a22973e04c19ae
  - open_status59.py sha256=401b8c6fa54a261f6825b891232d9940d2a8ed43bfbc148ce17e22ff16700d4f
  - own_predicate59.py sha256=bac6e307df3939565b937ba695f060e24fcbbdd07d8365b8a2eecd0c8a69ea17
  - run_step59.py sha256=5138a6aaac462d564e62f408e720a93a6e21a2223ddf2045bd6ad772caed5fa9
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
  - scaffold59.py sha256=6bce2fac4f719b10e6873bb1ca2b733cacad1824da612c6fce46caee64726544
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=5b1b0e3367180b7ebf16b3674b0596217acd14929f5935523b276002ec5d7109
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=3c07caa0657f20bb74b220181286df4f548fbcc9f93b2ca7b2d639a0e383bb2a
  - sensitivity/preserved/call/fast.o sha256=b978671e9fad7bccd7232c0a70f2a0029af45dfb68ccc8fe1aeb835347d406c9
  - sensitivity/preserved/call/libownawait.so sha256=65ec9e41c63d7ec9402a5c75490cb5a066531e2234c9b722d88c62f6c21a929e
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=495daf85f91b3132837c8da54d871593cf74cd19f51a729e9cd0ad11cdce991b
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libownawait.so sha256=592718cd4abc3d63214cc7dbed024cb107285cfdf314dd94ecc44b5436b94913
  - verify_step59.py sha256=32509a72684e20b54ffc0fcdd7eaf7c01ff1dc8177b78b60e546d79af02ab8b9
- Evidence pointers (full logs under evidence root):
  - observation-step59.md — unchanged Step 36 protocol, host delta, the GC-inside-overlap scenario with both snapshots and causal distinctions, controls/predicate, preserved verifier first pass and explicit non-claims (second ordering under GC, ABA, other interthread combinations, simultaneous resume/destroy, migration, GC stress, immediate Task collection, measurements/mixed).
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — credited traces (HOST_ACK_RETURN -> HOST_OWN_BEGIN ownershipState=0 intendedWinner=callback -> OWN_TEARDOWN_ATTEMPT_ENTER distinct tid -> gate completes SAME Task -> CLR_CONTINUATION_ENTER same token/Task object -> OWNERSHIP_RESUME_ACQUIRED -> stage6 claim once + CORO_PROBE_AFTER same frame -> OWN_RESUME_INSIDE_ENTER state=1 held on _gcOverlapRelease -> OWN_TEARDOWN_HELD ret=2 + WAIT_ENTER seq=3 -> HOST_GCOVERLAP_OBSERVED retention snapshot -> GARBAGE_ALLOCATED/FORCING -> HOST_GCOVERLAP_COLLECT_RETURNED gen2Delta=1 retention snapshot -> CONFIRMED -> OWN_RESUME_INSIDE_RELEASED gcOverlapCompleted=1 -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 -> stage3 -> HELD->DONE -> WAIT_RETURNED waited=1 -> HOST_OWN_TEARDOWN_JOINED closeRet=2 state=3 before destroys -> destroys x2 -> TOKEN_RELEASE 1/0 + retired stage10 -> HOST_RELEASE_PROBE liveRoots=0 -> RESULT mode=gc-own-resume claim=1 gcCompleted=1).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 ownership regressions on the same library (no gc-overlap credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 pre-completion GC regression (no gc-overlap credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression (stage10 ordered refusal; no credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression (no credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression (result -987654321, faultKind=2).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression (result 42/35, exactly one extraction).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions (no credit).
  - logs/own-summary.log — all gc-own-resume/own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate59.py — same-executable predicate: gc-own-resume traces exit 0 only under mode=gc-own-resume requiring own-resume overlap evidence plus the exactly-once GC-overlap interval with an observed gen2 rise between retention snapshots and causal order; all cross-mode traces and fastcompleted exit 1 (15 accept / 27 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 319/323 (three verifier anchor fragilities plus its own preservation check); verifier-only fixes, candidate unchanged as recorded in observation §5.
  - logs/verify-step59.log — 323/323 PASS; logs/compat-step59.log, logs/task-start-compat-step59.log — backward-compatible PASS.
  - do-report-step59.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 59 candidate at N=59/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible scenario — forced managed GC during the observable overlap of a real CLR callback and a teardown request for one suspended Kolt coroutine, checking only the variant where the callback obtains the resume right and teardown releases resources after their use ends. Compiler `compiler/kolt_own_native.py` (sha256 `72128018…626c1d`) and bridge `bridge/bridge.c` (sha256 `b855b9cd…57490`) are byte-identical to the accepted Step 36 artifacts (ownership-first trampoline, single cmpxchg claim; canonical IR identical to Step 36); the only product delta is the host (`host/Program.cs`, sha256 `fcbf4afb…2cfe7`) with mode `gc-own-resume` derived from the pristine accepted Step 36 host.
- GC-OVERLAP-1 evidence (judge from saved traces, no reruns needed): after the proven yield (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 Pending loop dispatches) the teardown attempt entered before the gate, the SAME Task completed, and the actual registered CLR continuation acquired bridge ownership OPEN->RESUME_HELD and holds inside the resumed frame (`OWN_RESUME_INSIDE_ENTER ownershipState=1`, gated on `_gcOverlapRelease`) while the teardown close was told RESUME_HELD (ret=2) and entered the bridge wait (`OWNERSHIP_TEARDOWN_WAIT_ENTER` seq=3). Loop-owner A then snapshots `HOST_GCOVERLAP_OBSERVED` (callbackInsideSignaled=True, teardownWaitingSignaled=True, teardownReturned=0, teardownAlive=True, ownershipState=1, continuationEnter=1, continuationAfter=0, sameTaskObject=True, liveRoots=1, rootAllocated=True, claim=1, resumeCount=1, tokenDone=0, frames not done, tokenChildSame=True, bridgeRelease=0, bridgeResult=0, same handle/taskId/token/child/parent/TaskObjectId), allocates 8388608 bytes of unreachable garbage and runs exactly one `GC.Collect(2, GCCollectionMode.Forced, true, true)` + `WaitForPendingFinalizers`: `HOST_GCOVERLAP_COLLECT_RETURNED` shows gen2Delta=1 (0->1 in both seeds, gen0/gen1 deltas recorded, total memory fell) with the identical retention snapshot (ownershipState=1, teardownReturned=0, continuationAfter=0) — the collection ACTUALLY completed inside the interval, strictly between `OWN_RESUME_INSIDE_ENTER`/`OWN_TEARDOWN_CLOSE_RETURNED` and `OWN_RESUME_INSIDE_RELEASED` < `TASK_RESULT_EXTRACT`. This distinguishes it from GC before the callback begins (continuationEnter=0, no inside snapshot), GC after cleanup (roots released, liveRoots=0), and two sequential attempts (attempt intervals overlap; bridge seq acquire1 < held2 < wait_enter3 < release4, wait_returned carries seq 3 with waited=1).
- GC-OVERLAP-2 evidence: only after `HOST_GCOVERLAP_CONFIRMED` does A release the held callback (`OWN_RESUME_INSIDE_RELEASED` observes `gcOverlapCompleted=1 gcGen2Delta=1` on the callback thread); exactly one claimed resume of the same Kolt-generated frame follows (single CLR_CONTINUATION_ENTER/acquire/stage6/CORO_PROBE_AFTER with the same childframe and the identical antecedent Task object, claim=1 resume_count=1 origin=1, `TASK_RESULT_EXTRACT result=35`, tokenResult=seed+35 = 42/35), through the direct path CLR continuation -> native C ABI trampoline -> claim -> resume -> result with no libuv wakeup, polling manual trampoline probes, or waiting on the Task. Teardown destroys nothing and publishes no second outcome (no stage12/teardown-won events); the generated claim release HELD->DONE wakes its bridge wait, and A joins the teardown thread (`HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3`, mode/gc fields bound to the observed delta) BEFORE any destroy — destruction became permissible only after the resume/release completed and teardown returned.
- GC-OVERLAP-3 evidence: rooted handle, token and frame remain valid through last permitted use (both GC snapshots: liveRoots=1, rootAllocated=True, releaseCount=0, tokenChildSame=True, done flags 0, bridgeRelease/Result=0; the same Task object is RanToCompletion in identity snapshots), and after BOTH attempts end the operation resources are released exactly once on loop owner A (destroys=2, tokenRelease=1/0, retired resume/ack probes refused with -2147483648 and no retired-token access, `HOST_RELEASE_PROBE liveRoots=0 releaseCount=1` observed before process exit). This is cleanup in the checked order, not immediate collection of the Task object itself.
- NOT proven and not to be credited: the second ordering (teardown wins) under forced GC; concurrent ABA/token-pointer reuse; other interthread combinations; simultaneous resume/destroy execution (only overlapping attempt intervals serialized by the bridge mutex are checked); general GC stress/load or immediate collection of the Task object; migration credited from distinct TIDs; concurrent completions of independent operations; general bridge-registry thread safety beyond the tested paths; timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (single thread-of-loop-owner + one pool continuation + one teardown thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify59.py 323/323 PASS exit 0 over saved artifacts (runner first and only pass clean failures=[]; verifier first pass 319/323 was three verifier anchor fragilities plus its own preservation check, preserved under `logs/first-failed/`, verifier-only fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step59.log` and the bookkeeping scripts `freeze_status59.py`/`copy_checkpoint_freeze59.py` were authored/written after the pending packet was built in the same DO dispatch, so they are not among the packet pins; their current sha256 values are `10b350e232fc767fa7b00c3ca43520fc2cb97a00e875f93f34ff31e9794fc5c4` (freeze copy log, binds `source_sha256=fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34` with cp/cmp exit 0), `a2a4e27c6f46744735a371d0fbb4203738a8e384100cc3761e1b1056b52e7da1` (`freeze_status59.py`) and `a0b3747937d318ac6fe0fd8990d1ec4cdcb86f8929d851cc44ca5160c57601eb` (`copy_checkpoint_freeze59.py`), re-verified live at packaging by this script. This receipt's own builder `make_ready59.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
