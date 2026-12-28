# CHECK receipt — Step 59 corrective (n=2) READY recheck (freeze pair attested by primary)
READY for independent recheck CHECK: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/prior-CHECK/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=59/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests. n=1 results appear only as labelled history/baseline.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-59 corrective-attempt checkpoint pair (N=59/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 1b515fc0e2afbe5cc5af910c0e0df2c87fe247f301e959478752493209106272 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2856997/2856997; mtimes 2026-12-28 08:42:40 +0500 / 08:42:42 +0500.
- Git: ahead 28 (steps 31–58 local commits, not pushed); only status file modified-uncommitted; no step-59 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 1b515fc0…3493209106272, superseding fa4db56d… pair.

Proceed with recheck of step 59 (attempt n=2/3): rooted handle now released exactly once only after trampoline return and teardown join; forced-GC overlap and single resume preserved; executor checks 327/327 as reported. No commit before acceptance; no push/PR without fresh approval.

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

Originals bound unchanged at packaging (exact hashes re-verified by make_ready59_n2.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611; prior CHECK r1 (n=1/3, not accepted) check-report-step59-r1.md sha256 030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1.

## Cycle brief

mode: candidate

- Packet kind: Step 59 corrective candidate freeze (n=2), READY recheck receipt (corrective freeze pair attested by primary; dispatch independent recheck CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3213a1e1f9ebca838cc5398a1ec4518bf9353486.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 59): .pdca/issue-104-105/rv1/step59/.
- Counters (from status): N=59, r=1, n=2/3; contract rv1. CHECK r1 at n=1/3 not accepted (105-GC-OVERLAP-1/2 met, 105-GC-OVERLAP-3 unmet on confirmed defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end, first occurrence at n=1/3, no prior fix; pinned verbatim check-report-step59-r1.md sha256 030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1) -> corrective DO fix 1 at n=2/3; n=1 candidate/evidence preserved in n1-snapshots/ (manifest sha256 95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d). Step 58 closed N=58/r=1/n=2/3 @3213a1e1f9ebca838cc5398a1ec4518bf9353486 preserved (accepted unified containment in the synchronous boundary only; its synchronous containment does NOT extend to async; Step 35 confirmed GC before completion while Task pending and Step 36 confirmed callback/teardown overlap without forced GC; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 58 writer ses_d456052fcffedMWmVOgt0PNMeO idle/manual, no live handles. Step 59 opened by fresh sole writer ses_d454d272cffe5ZBglPmRfVZfKQ against primary-attested boundary pair sha256 56f570b60eeb723b09665753ebf639fea993b8f82dfd3aa9a4d02df7e1645830 (cmp exit 0, 2821200/2821200; superseding e7f9737f pair); corrective n=2 opened by sole writer ses_d454d272cffe5ZBglPmRfVZfKQ against attested n=1 freeze pair sha256 fa4db56dccb4c8034be056114eca17984ea5afc4c070404ad3562ba853063d34. Defect history for Step 59: 105-GC-OVERLAP-3/root-release-before-both-attempts-end observed at n=1 (r1), fix count 1 applied at n=2 pending recheck, no recurrence claimed; preserved dev iterations: n=1 verifier first pass 319/323 (logs/first-failed/verify-step59-firstpass.log, verifier-anchored fixes only); n=2 runner attempt 1 predicate-only failure on the deferred=true token (logs/first-failed/runner-n2-attempt1/, predicate-only fix, full rerun) and n=2 verifier first pass 325/327 (logs/first-failed/verify-step59-n2-firstpass.log, verifier-only fix, candidate unchanged); campaign history preserved (accepted steps 26-58 artifacts unchanged, hash-checked incl. Step 36 pins).
- Form/scope: pdca-incremental campaign, Step 59 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible scenario: forced managed GC during the observable overlap of a real CLR callback and a teardown request for one suspended Kolt coroutine, checking only the variant where the callback obtains the resume right and teardown releases resources after their use ends (105-GC-OVERLAP-1..3): after confirmed yield the real CLR continuation and teardown request enter the protocol of one operation with observable overlap; forced managed GC actually occurs in this interval while frame and still-needed callback resources are valid; the callback obtains the single synchronized resume right, the same Kolt-generated coroutine resumes exactly once using the saved value and delivers one correct result, teardown does not destroy the active frame or publish a second outcome; trace CLR continuation -> native C ABI trampoline -> claim -> resume -> result plus teardown events show frame ownership and when destruction became permissible, direct path preserved without libuv wakeup/polling/waiting on the Task; rooted handles, token and frame remain valid through last permitted use; after both attempts end operation resources are released exactly once with no retired-token access. Overlap of attempts is checked, not simultaneous resume/destroy execution. Credited only for this scenario: no claim for the second ordering under forced GC, concurrent ABA, other interthread combinations, new migration, general GC stress, immediate Task-object collection, measurements/mixed prototype or simultaneous internal resume/destroy execution. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-OVERLAP-1 from 105-P4/105-E2/105-D2; 105-GC-OVERLAP-2 from 105-M2/105-E2/105-D1..2; 105-GC-OVERLAP-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Unchanged protocol: compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 are byte-identical to accepted Step 36 and to the n=1 candidate (canonical IR sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b, lib sha256 6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32); ownership-first trampoline and single cmpxchg claim retained. (2) Corrective fix 1 (host `host/Program.cs` sha256 4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226, only gc-own-resume mode): the generated resume segment's release callback records the request as TASK_RELEASE_CALLBACK_DEFERRED (ret=1 deferred=true, liveRoots=1, releaseCount=0) and returns 1 without freeing the rooted handle; loop-owner A performs the single actual ReleaseHandle only after HOST_OWN_TEARDOWN_JOINED and prints HOST_GCOVERLAP_HANDLE_RELEASE (first=1 deferredCallbackSeen=1 joined=True continuationAfter=1 liveRoots=0 releaseCount=1), before frame/token cleanup. No new .NET APIs (host logic only on already-used APIs). (3) Preserved GC-overlap/callback-wins evidence (both corrected traces): HOST_ACK_RETURN acked=1 + 3 Pending loop dispatches -> HOST_OWN_BEGIN ownershipState=0 bound to same handle/taskId/token/child/parent/Task-object -> teardown attempt ENTERS on a distinct tid before the gate -> SAME Task completes -> actual CLR continuation acquires OPEN->RESUME_HELD, stage6/CORO_PROBE_AFTER same frame, OWN_RESUME_INSIDE_ENTER held inside the frame -> teardown close ret=2 + WAIT_ENTER seq=3 -> HOST_GCOVERLAP_OBSERVED and HOST_GCOVERLAP_COLLECT_RETURNED retention snapshots (ownershipState=1, continuationAfter=0, teardownReturned=0, liveRoots=1, claim=1, frames not done) with forced gen2 CollectionCount rise 0->1 strictly inside the overlap before OWN_RESUME_INSIDE_RELEASED -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 (42 seed7 / 35 seed0) -> DEFERRED release callback (root still live) -> stage2/stage3 -> OWNERSHIP_RESUME_RELEASED seq=4 -> CLR_CONTINUATION_AFTER_TRAMPOLINE -> WAIT_RETURNED waited=1 -> HOST_OWN_TEARDOWN_JOINED -> HOST_GCOVERLAP_HANDLE_RELEASE (the only actual rooted-handle release) -> destroys=2/tokenRelease 1/0/retired probes INT_MIN/HOST_RELEASE_PROBE liveRoots=0 before exit. No immediate TASK_RELEASE_CALLBACK, no stage12, no second outcome. (4) Controls earn no gc-overlap credit and are behaviorally unchanged: own-resume/own-teardown (Step 36), gc (Step 35), late (Step 34), sequential cancel (Step 32), fault (Step 31), after success, race (Step 33) — immediate release callback retained outside gc-own-resume; fastcompleted claim=0; obtain Task-only. (5) Same-executable receipt: own_predicate59.py sha256 4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26 accepts gc-own-resume traces only under mode=gc-own-resume with the full own-resume evidence PLUS exactly-once deferred-callback/handle-release markers, gen2 rise between retention snapshots, and causal order DEFERRED < OWNERSHIP_RESUME_RELEASED < WAIT_RETURNED < JOINED < HANDLE_RELEASE < DESTROY_CHILD; all cross-mode traces rejected (15 accept / 27 reject). (6) Body sensitivity call-vs-nocall, integer slice 19/-7 and 51/11, 10 unsupported/binding probes exit 1 — unchanged. (7) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; Microsoft Learn consulted for the reused GC APIs at n=1 (no new APIs in fix 1), codegraph first for production C#; Steps 24-36 artifacts hash-checked unchanged; n=1 candidate preserved in n1-snapshots/. (8) Preserved dev iterations: n=1 verifier first pass 319/323 (verifier anchors only); n=2 runner attempt 1 exit 1 only on predicate receipts (deferred=True expectation vs printed deferred=true; snapshots logs/first-failed/runner-n2-attempt1/, predicate-only fix, full rerun exit 0 failures=[]); n=2 verifier first pass 325/327 (same token in the new check; logs/first-failed/verify-step59-n2-firstpass.log, verifier-only fix); final verify 327/327 PASS (logs/verify-step59.log sha256 506e15881bcbb68ccf02de958f5d5c22fdaf37742954786b715dd782c12579ad), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d454d272cffe5ZBglPmRfVZfKQ. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat59.py sha256=cd46370eefd6c205f4f58c1e8a16075bfe8fcd85239b082093a8dbb15e70888a
  - adapt_host59.py sha256=7bae887c0e9bc13b0357709fcd5250d3f9d028c85014b693ba160950c60e001b
  - adapt_host59_n2.py sha256=16d80c19758f0af072deaebdb666e78ea800ff849cabf3c8f74226b4a78a0fe1
  - adapt_predicate59.py sha256=a3c59090580f8b682aa3deb35f80bdaa8d41eb1ef352929934352bba97d2339a
  - adapt_predicate59_n2.py sha256=4df47aed4fefba76f325d228586e6f8a71ec77adf1122d4933b59b10748f7ae7
  - adapt_runner59.py sha256=ef6b84e81c00155b36d60931a347e415511d4bf3dfebc140fc0ea4fb4e516565
  - adapt_runner59_n2.py sha256=7aebfe81bbd4cfaf6294a7f94be0d8236d9c990a76eb8c569ad91bfadc981922
  - adapt_verify59.py sha256=0b063a0f61509cb2618ffbe975e793b1e1b97f9646b1e67a32b876fa0cffa1a0
  - adapt_verify59_n2.py sha256=15fe33b6db4ac1a837ff6930649fe9736b650024eb79292e02021c76f99d9e61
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
  - build_packet59_n2.py sha256=137b7b117edd99dfaf0b05e783f8e06be6b9737bea4a5f67389cb20eb6ef9fd5
  - check-packet-step59-pending-attestation.md sha256=cdf306b54d77465ff1a5a333de7b0ded3f70b895553ad8c273cb777c5435bc8a
  - check-receipt-step59-ready.md sha256=b8654604cb369db1b4027e032263bb4b24671bcb37782125aff1a74cb4a7e55f
  - check-report-step59-r1.md sha256=030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1
  - collect_compat59.py sha256=28b7304920e59ae1119f9ec72c34e09312c57d4612a959c5bb73f28437c30d62
  - compiler/kolt_own_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - copy_checkpoint_freeze59.py sha256=a0b3747937d318ac6fe0fd8990d1ec4cdcb86f8929d851cc44ca5160c57601eb
  - diag_verify59_n2.py sha256=f8b1d79d4223707ee18aee55dc74b7d476bef95af7f17a77117d1107016ed552
  - do-report-step59-n2.md sha256=edd099e2e279dfe1f0906232096040d9d7138bc0d44a622879643a710929af1b
  - do-report-step59.md sha256=f609c17c69547b5a8d5290ca332dbe0b309159dc39514dacde7d8b8378c52513
  - fix_predicate59_n2.py sha256=303b83b576648ab9970b9852920c9aba8a43a8c3e903a5de1868fe3ea9b4af99
  - fix_verify59_firstpass.py sha256=2cff8cf38f320018b08bc2dc93839dbede633e3ef38ad897205eda0dd6c4765d
  - fix_verify59_n2_firstpass.py sha256=02cb554add7de588777169aa015310acf9581ada7b1684ac75e10a3283a9a049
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
  - freeze_status59.py sha256=a2a4e27c6f46744735a371d0fbb4203738a8e384100cc3761e1b1056b52e7da1
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host-race/RaceHost.csproj sha256=9f8b4ca1e80a40bc13e28076570c7da800aaf122d86d45733f325bfc971a384e
  - host/Program.cs sha256=4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step59Inspector.csproj sha256=1e3ff5ab4248f5c73c58b3e2dc8a646ff3af136f7016e222a916406087073c4e
  - logs/artifact-manifest.log sha256=093eca162a6f569fcdea2efcea8b74c87c7ed9059911505b242675e47ad8cad6
  - logs/build-fixture-cancel.log sha256=3dc1fe03f6e889c3e1799af48f2cca4d69c8f37a247639062ba3822a21ee2e26
  - logs/build-fixture-completed.log sha256=f21db6f014683f17a8ada6c21bc9d58ad937361175aa2a9cfdd39a357c14f893
  - logs/build-fixture-fault.log sha256=1557618bdba130155281f57d4621bb3a6169640bc05bb2e9d20ba07f1833abbc
  - logs/build-fixture-pending.log sha256=8d60399537ea8644610ec003343e989a45a5e0048f02dbd98effed830be3761d
  - logs/build-fixture-race.log sha256=0a863c921c951cfdb48a471a800d2c2b51a29eb71e383a3dd44808a0a328ff9a
  - logs/build-host-cancel.log sha256=bfba6f5ba0e7e2ecddf39a876561c3b1f505c4fd9e9c9c7513978f3accff2e9b
  - logs/build-host-completed.log sha256=2a2dc3bd970d6e8f1a42f67a85cc666d63a87e1fa00a252366ad989be5a54b69
  - logs/build-host-fault.log sha256=49e71fabf0f785c00558a7f9dcf45badd0cd280cfc5964a268a0e43265db4bc0
  - logs/build-host-race.log sha256=8b0f9b2bdccdd238e856952a5a1f8d856f4a8f9db2723463567fbc38b4156d9e
  - logs/build-inspector.log sha256=90435d3e168299511b6714d6dac4dad3a53a1201b21b6d8d9db86044ffcbbdc8
  - logs/compat-step59.log sha256=9dfe820d6f9b0b334b088b932813563588c0c3cc93fd37e6866c7d3eb8a6a5cb
  - logs/compile-int-v1.log sha256=5cdee0f19343fafe3052e9d416d42e3063e81cd39afc345022047ded82371a42
  - logs/compile-int-v2.log sha256=8f2fe737f9d0d376e6377a5dcb03fbf2504142d64135c770b05cf39c2aa0ff27
  - logs/compile-migrationawait.log sha256=6bb72b41b33ba3f5f8ad0f261572e8bb13855eeeef4682733a09bd59e3a9d9e8
  - logs/compile-no-metadata.log sha256=44afc6e9167f732a0765b8307eaa36019a06dd85c2c1e9b822c8806c4c07508e
  - logs/compile-sens-call.log sha256=90c1304bcebfa88f1a62ebe065486103359d9a45f50256ec8bb1622f6b7f8c7f
  - logs/compile-sens-nocall.log sha256=2ec83a448c0b01cbc5fcbe98c1a763b01b486c24503627163e51b3a1c59496e6
  - logs/compile-tampered-metadata.log sha256=5ef94cc80304c3312cc1b8fd95fae62ce0bec3ce4fc9363cedd982b22249c396
  - logs/compile-u-await-in-return.log sha256=0453b06cdfcaf2409fada55ae572bf37dc8633d3214241266f47a9e619f5e109
  - logs/compile-u-await-non-task.log sha256=80a31e0ae9d863ace0761caee402002fead6fe004e201fd36e6aac38115bf8b1
  - logs/compile-u-other-member.log sha256=183cbd7dfdb12a2a0a551165ddc27b4c6718280db2b8f09f9837f1423f9aa353
  - logs/compile-u-suspend.log sha256=058ac8b55d73e7ca470f31a065c3197c651d1e4f4d0301604804cded4c0299c0
  - logs/compile-u-suspending-call.log sha256=4d1666fe93fab884eb3b027174c4e22d956e63d36d6da436d83e56df58efc10e
  - logs/compile-u-task-as-int.log sha256=5a917b67facc9c1b0269a5d8faf8267dc4b14abb689237366544a583cde4588e
  - logs/compile-u-two-awaits.log sha256=2be1fc1d3f399a4bd13c3c90217e6a2cd2478687dcd1afd9c5044b12b29955e3
  - logs/compile-u-unknown-call.log sha256=bcb09b6b1543866c59d6230e3af76f0c1a18797704e0cac4cb7bfa6e3a191ec3
  - logs/env-dotnet-version.log sha256=b2683ad08a43f1d5e520effbcd4644162eb62cac54be3043a87d59ad4a0634be
  - logs/env-gcc-version.log sha256=15e0fd9e9e5a2e149a43e1029a5ccb59fb761a1b9ac076ebaf2e73e10996aa4e
  - logs/env-git-branch.log sha256=acc2b855d14277bc35af56ed19323f101e098a2fb94841c64850dfd74901d632
  - logs/env-git-head.log sha256=67a30a68d8bf10ed19ae4ec6967ea1fe6ce5be2cd9b5b3129fef615e7decf7e3
  - logs/env-git-status.log sha256=be0fd2cbabbefb6b1cb26470391d4bcdc0a2589447dca292c793717e26201be6
  - logs/env-git-toplevel.log sha256=2f392a9bb2810b0d02c574910fc1eadd9ad5a6c1b26b2db96310bab641eb4757
  - logs/env-llc-version.log sha256=3f4b9ed54d247c27ce539e99903976b92482b47340411a5dd0f47fa5d4c40051
  - logs/env-llvm-config-version.log sha256=9696caee175f78a00395d78d83eefc94fee88e77197814c325b2cdad69fddf0f
  - logs/env-opt-version.log sha256=e21cc4b6b0d8d44ed87b388c1cad49762f00a663c18798e62d18c688da3df89d
  - logs/env-python-version.log sha256=b2c41fb5d4f727f31a982921307de2803614f6a0fe562f728e65b6cd9497c025
  - logs/env-tool-identity.log sha256=af3d8c8f8215e727f0f965bc50e9b1c517b2a5253af9bfd3d36d398a03f9f25a
  - logs/external-checkpoint-copy-freeze-step59.log sha256=10b350e232fc767fa7b00c3ca43520fc2cb97a00e875f93f34ff31e9794fc5c4
  - logs/first-failed/runner-n2-attempt1/own-summary.log sha256=a2ebc3fe57512a3c38f92f652acd28f1ac91a7eb612025344ad3e8adaa360b35
  - logs/first-failed/runner-n2-attempt1/regression-gc-own-resume-seed0.log sha256=d381e41ed4a2c8521487668a90498ce51f17abdf2f23fdf03fa46770703b4fd2
  - logs/first-failed/runner-n2-attempt1/regression-gc-own-resume-seed7.log sha256=55ec67cd6e56b52cc672ae762038209d9ef74db972a18edb88d2a983e5b91f2f
  - logs/first-failed/runner-n2-attempt1/regression-own-summary.log sha256=f8cf8439537de428ed702dbd1fd5ce9bfb759a95e8d4d5f910acf28f13c1c319
  - logs/first-failed/runner-n2-attempt1/run-gc-own-resume-seed0.log sha256=75f3ee0d33ba78c4f784f9e685912f18023e82108067a2b8ade8ae0ac40aa157
  - logs/first-failed/runner-n2-attempt1/run-gc-own-resume-seed7.log sha256=0acd7cea87308bc6fc36d0667c2c0d5afe162c312c872330e34418ce03bc975e
  - logs/first-failed/runner-n2-attempt1/runner59-n2-stdout.log sha256=2af969f8adf6340f45bea46da2c3a0c9f198fbb06c1bbbcb02a8fb3a6bc4fe17
  - logs/first-failed/verify-step59-firstpass.log sha256=c1ca7f267b6ef0ff2b3c08fb20f4558ebc8a4980d81aa400fcaf2569af500def
  - logs/first-failed/verify-step59-n2-firstpass.log sha256=058f22c4ec782f2005e02016015e815a66e4084f52619802a1d5d3a3a442f82d
  - logs/first-failed/verify59-firstpass-stdout.log sha256=648c327ae086423e44b992179977f0e440a9f8a0a2d1ada8a76ea5878efc976e
  - logs/first-failed/verify59-n2-firstpass-stdout.log sha256=b6dbfef134f0f872b5393e82c4228dbc4101a24dafc925068e34bc1a9d687fdd
  - logs/int-summary.log sha256=919093fb0ec92016e5a092a0713a7fed555b9d15993280b3bd1a817ef0b55f28
  - logs/link-int-v1.log sha256=d7691e3828a27dcda171580bf020f4b42081612a21507ec48d05af32202eead5
  - logs/link-int-v2.log sha256=9e42a1bf328ff1bfb91966f8703f9c5b23ad0e4161130d83dca72a7be0735973
  - logs/link-migrationawait.log sha256=e9d607267ba2b4204448829e52f5cc3b3369779a24d59094d77ac3fbbcea7d6b
  - logs/link-sens-call.log sha256=626aa1a8fe02f3c2e6b60b93a862adabc9b4b8283eddb0011af998b4b8619a10
  - logs/link-sens-nocall.log sha256=7348462a684808e48c6e8dce9e8414356fe5ca958fd49e875844b8b5f0a73984
  - logs/llc-int-v1.log sha256=6cde3ccdd24bb203ab9e04a5a30eeae9475ae9d7bc8248bc218afa3082fec793
  - logs/llc-int-v2.log sha256=118020f30dd6b91a26dc986cac2ac30e8c6519ce3082722fe6b288716547f02e
  - logs/llc-migrationawait.log sha256=e9652a4d55e766869b8ce313eebfc98c9adcd7ac55cd5f672bcf031bb8d6ff59
  - logs/llc-sens-call.log sha256=017a5a44a62f37eed0a80da5be5c9335f835fd28ccd0375a1faad49e2178d8bd
  - logs/llc-sens-nocall.log sha256=ec13ed2a5e9e6c4cba3c7c1cafca0ff1ba367b9c57fee67a0c4e44d98dd57508
  - logs/metadata-blob-compare.log sha256=175ef0ab0d092df3560e759b20a83c6e2d294c5d0333fe5e369a447d4e3db7b0
  - logs/metadata-inspector-cancel.log sha256=b63f01efb3c17ffac4f4c1ed95fe93bc940fb6a1e72fb13ded0a09dce4684d97
  - logs/metadata-inspector-completed.log sha256=e2789c0779df9070e3bae782eddd79d5f3e0cb76f3f90143a8472d00a3114ced
  - logs/metadata-inspector-fault.log sha256=9a43a845051e5809bc54c795158cefde137addedb76207609b250f12e2fcbe51
  - logs/metadata-inspector-pending.log sha256=a3d279fedb551aa6abc368dd21999e44012bdc3409ff5826bccc23a9bdb60e1b
  - logs/metadata-inspector-race.log sha256=bde5e7c6f65337e4298630c7d6e8d06ff530a76259f62d3f999749567f9f2da5
  - logs/metadata-inspector-step24.log sha256=5335ec8e504e01d3f384a382b1c8ee56e2afaf809ed3505429deb58ebb685f51
  - logs/nm-int-v1.log sha256=b4ebfc8e143e5925ecd52cba3af2f90c6024f0f3605339238fdf50c894514a79
  - logs/nm-int-v2.log sha256=af5359d606afac25546929a8a05620e907078ad85daf959879d43942c23d5bc0
  - logs/nm-lib-migrationawait.log sha256=243245fd42eeb0a299a3354dba629f8229690f4eeb287400cb6f5e4b73c9da99
  - logs/nm-lib-sens-call.log sha256=938bf52697a8cece753fc75a21d9e200e6be76bc044bcb91fda9d418cfa4d10a
  - logs/nm-lib-sens-nocall.log sha256=46ee62101d0b9baf68d248c88ca63677785b5fde264fa34726e472846946a765
  - logs/nm-migrationawait.log sha256=998b178fc7319f2cef05c7e95a94fb132b14d489186bc611a95fcda05fa2674e
  - logs/nm-sens-call.log sha256=1f556ab260886b65c6add51a366e75277af343438d540dfd9c2352276583aab0
  - logs/nm-sens-nocall.log sha256=d3a7dc9f43e55d51dfeee797542461ebc0517f737593783c91c9eda60e980d29
  - logs/objdump-migrationawait.log sha256=03560915594f54c3d4276a5ca3c4ca22b9393df4e9f010465bf1f1014d62fbb6
  - logs/objdump-sens-call.log sha256=31c3d1cd4a36687e8c3227d80bab74780f62c262838273d255fb56822968d5da
  - logs/objdump-sens-nocall.log sha256=ac523533b591b5bdd807f906d37973e69cbbad6bff68d318349162e6f5209bae
  - logs/opt-lower-int-v1.log sha256=9e607f758806bf4a2088517e68ca217fab2082e00a708fd9c8ddf52f4f8c44ae
  - logs/opt-lower-int-v2.log sha256=dcec0c29f83d506b12b1cc461e4b5c97513f5028df45b1c9781653b650d58745
  - logs/opt-lower-migrationawait.log sha256=b7f18ae13698930940cf4c9e7eb6d2714f99b00aeb3a1528c857575273811736
  - logs/opt-lower-sens-call.log sha256=f5853972dbc94802711bec65d9738dc712c7942d0e86a3d553407733a7c34db1
  - logs/opt-lower-sens-nocall.log sha256=9ada9542b2753617ddf62ef57801701860116f9cf8fe9a594afa522690b7bbcc
  - logs/opt-verify-int-v1.log sha256=7ccbfc5f0b29f60ee086251090037997b89debc13f1146d0b1385236844a8282
  - logs/opt-verify-int-v2.log sha256=f18ff86d9520e4fc303ab865c37bbf3e13188fe9ec7caaade381ca1826573c73
  - logs/opt-verify-migrationawait-lowered.log sha256=bd82ca42ddf06025b70258dc3c7a95a9234e666697649aaea8a9986e0a25229a
  - logs/opt-verify-migrationawait-pre.log sha256=6c045680de2e3505a9f5ff884809bd05b32051790b65bf6300faae83d8b67bab
  - logs/opt-verify-sens-call-lowered.log sha256=2ef4bbdb88c2cb3ba21fd378caed1862a508cbba8f88ded39583e2e92d7c036c
  - logs/opt-verify-sens-call-pre.log sha256=1b19bc4db54144d55cfca6d1247b2bf70ca20e64c9e1223430fa3a730b721788
  - logs/opt-verify-sens-nocall-lowered.log sha256=b00b4e15201c1c6fea29f5908908a6efb3c08c85ba2d716080c94630d15facfd
  - logs/opt-verify-sens-nocall-pre.log sha256=80a254022d906420d61c364ff0bbeef165d93dbb501a755dcac032ebbdf1dada
  - logs/own-summary.log sha256=9cb1032015043c37250e08f9d5c6e065d6d2fc14a414f70defea43adda846fe6
  - logs/regression-after-on-gc.log sha256=3c0bd9c74c65e20268ce479947a9f4afe76749b92d8d664270e595672dd753c8
  - logs/regression-after-on-late.log sha256=1e73c25f8e6161fc53cbcc2d522b95bb201d57be9436c86b1efddc9f2e090abe
  - logs/regression-after-on-own-teardown.log sha256=b9560474da4ab8928046017e7a8104dfc77c04e8b0052a1585a9feab3a1ce122
  - logs/regression-after-seed7.log sha256=fce5ba152cb30a102dce4e40a6ad165312e19b5d3e4e556c183d6c5dbb7fe76f
  - logs/regression-cancel-on-fastcompleted.log sha256=67415a008c22b42fbb0b75acac896031fc6e3e34aa28cd6d2b36d868d991e377
  - logs/regression-cancel-on-gc.log sha256=dc3a2885f8f57a426585c6956e96109cad8513969974d9ef31b5be83b9ac895b
  - logs/regression-cancel-on-late.log sha256=0cf3e4b4b841f3e4f9cf7366650d06225e3dd66249eca706ca61192881aee13e
  - logs/regression-cancel-seed7.log sha256=4f170eaf6cfbffb39335f0eb975c49ac29b70147c80d8860fe7612afdbda189a
  - logs/regression-fault-on-gc.log sha256=1e4f4ad7f9fa89f0f543914c49e24e6a296a82f9c621c2eb4b29483c029c1fe6
  - logs/regression-fault-on-late.log sha256=01ca7767b00a274040762c869a7e48ac5c95741ae31f11176e285ae1ff614e5d
  - logs/regression-faultreg-seed7.log sha256=47d1898c7eba5b6a55034a40ae6217a2722f2b6b5bd3ab9c101cc2eefe47229f
  - logs/regression-gc-on-after.log sha256=7534e4e3854d2de55b5acc7db5bd9f75746ed47c0a0fb833b5569353b6dddd70
  - logs/regression-gc-on-gc-own-resume.log sha256=c17ff11da87bbfb47156cb7d5015bf69f4235281c40fa71b0197de3b96fc1cd8
  - logs/regression-gc-on-own-resume.log sha256=bdb1196d999eecaed4b2d391746535f54c8dba60a1a8dd98bbf355a29ba46bcc
  - logs/regression-gc-own-resume-on-after.log sha256=db45122bdde79a8f3b96664a7882b650b3d9c271cd36b27981ecc00ad4838424
  - logs/regression-gc-own-resume-on-gc.log sha256=16f19b258078d4aa96dc1f3a404af057ffc7ad79b6a30c935cab8739a9b792fa
  - logs/regression-gc-own-resume-on-own-resume.log sha256=5efa818959cb4b04ca18715454319124a6e0abb860f1f1d8536305411323945a
  - logs/regression-gc-own-resume-on-own-teardown.log sha256=31f04f8f86d6a0aad94774a7a218aac9d7203200c28e4a4e5ec9c8442c834724
  - logs/regression-gc-own-resume-seed0.log sha256=44cfe4a4c81e09a2bde57c03dda07f3f762eb95762c81c989acd3ccc02fe1a5a
  - logs/regression-gc-own-resume-seed7.log sha256=381495bb9849a258a7fa5a761eccfe14cfd23e5e8bc52451fac2ecfaa908552a
  - logs/regression-gc-seed0.log sha256=ce3a8876547c971061e7b7c7b7ad628eb29760e9b5e381bd384f32e62494704c
  - logs/regression-gc-seed7.log sha256=c095dd40c142395f65250b0e83c5d9abe9d17d4efa801d327ae075cce5259a1e
  - logs/regression-late-on-after.log sha256=2dfb704ba06d7e6ab79e2fbcfdd727c284bb4e0cd0768a27687548511257178d
  - logs/regression-late-on-cancel.log sha256=5f7b5c8153d1f9c19329cacebbf7ac312dc30d95730179c94948f87546d73135
  - logs/regression-late-on-gc.log sha256=b3456c78132fbbb8e34c3cec46ca8397fb0a314afe2a022555647ac005846113
  - logs/regression-late-on-own-teardown.log sha256=e0b8cf042bdfdf1e82018a8a973b3f80cdd9683d37febcbc910119e77da7afce
  - logs/regression-late-on-race-success.log sha256=e8405fd80438a018a9c38cc5796300328e47c8cff185aca34e5e823cf84a5462
  - logs/regression-late-seed0.log sha256=3c5f5576948079c771aaae3821d94b645e0e8afbf64ed06a5eb784dff59e9d54
  - logs/regression-late-seed7.log sha256=9aadc65250f052bfc409d1672bf3cf72bada2ded234c28f717ada4245ccacc6e
  - logs/regression-own-resume-on-gc-own-resume.log sha256=4e101d5f88a493b4b26b07806bed0969794ada98f21e60c8cd752f036ea50375
  - logs/regression-own-resume-on-gc.log sha256=910748b8ddc7823ec45c7c3c7012b89647c53deffa95cc31adb52fc4aa1ff314
  - logs/regression-own-resume-on-own-teardown.log sha256=a57294d3e8ae498891b66521e317f91d7737528f04210d1d9f0f1cdd23b6f275
  - logs/regression-own-resume-seed0.log sha256=a512a3fb35da9d46a21a5112aa33f57b66d223e847773ac0a7ffa972b7fdd801
  - logs/regression-own-resume-seed7.log sha256=13692557efe1f82a97f21d2ffbb608765e6604ff12de84709a03fd1c99330681
  - logs/regression-own-summary.log sha256=8f96940d4e501a583d33aea8e7e7e4456bd2f444eebbe0b462053949f63cbc4b
  - logs/regression-own-teardown-on-after.log sha256=5f660c3ad4dae3c950a6e3caef2c0b79941b5505438337b05ac1c1c14285a54c
  - logs/regression-own-teardown-on-late.log sha256=5c23a4bd873254e2551af992a9156066633e0b5c9c9fe481aaca1083a95b58ea
  - logs/regression-own-teardown-on-own-resume.log sha256=cdec7cdec5a81f1b11f7bc50d2c14ce93ba2d9c0d1df5bc0759d223bd188edde
  - logs/regression-own-teardown-seed0.log sha256=f61b3056f574a6f88d789e9185fbe7a30fc183234e06d4be6c102fe33937bbe5
  - logs/regression-own-teardown-seed7.log sha256=d685267d3dac91f27d63636470ce4384d5151a4dca0fe753219980bb0ab1412b
  - logs/regression-race-cancel-seed7.log sha256=f2a5f38f39026e02c4209f1fa9fad41d45b5daf3e0466cfc1173cb1d87e0290d
  - logs/regression-race-success-on-late.log sha256=c0a5f4eb188e1c544f86f5475125544c6aedc135037c6eddec504879a6458921
  - logs/regression-race-success-seed7.log sha256=06a7a057eb356de717524e566e1926cff33bb84d5a9b838ff1af93b1c284bd5d
  - logs/run-after-seed0.log sha256=ec2a4080ba1f5246adaab61dd501eee78e21ec2bafce448c41ccad3dcb7e1d57
  - logs/run-after-seed7.log sha256=d9ca8b65fc42e01130b37edd9fbe8aa62aaaafa8a94afba429fb5dead856f6d9
  - logs/run-cancel-seed0.log sha256=890f5b821fe1dfcfc733b483b670d28de92ca0058c7d7f5564b1155da40e7b09
  - logs/run-cancel-seed7.log sha256=e9a76812a621f2e65c79c70c3eb55a60580ed6e73ecf04ce287c1e7dedebbe7f
  - logs/run-fastcompleted-001.log sha256=00134bf0a5664d873615fbbd7bf1ead24eb2351b22de1cde4fe338f8f91cf566
  - logs/run-faultreg-seed0.log sha256=0b54a6ddf9891e65d63f520d824f8d3fe621806971a882c6d4d251e955119ca6
  - logs/run-faultreg-seed7.log sha256=ad4cb67968867fe279697262c4cf552f896c399f02036cb5cd93287ac52239b0
  - logs/run-gc-own-resume-seed0.log sha256=d670707b15ffd7882be8f110cfea298c251fc765748a3ab6f2ba377f06923bf2
  - logs/run-gc-own-resume-seed7.log sha256=63755aee568118f72e43d66855ffdc5087f9aae13c4b5e4fce1f7b519a51bbe1
  - logs/run-gc-seed0.log sha256=c6d8ab7c392a7f169a6c32266c0ddf85e80e0a3f39ebac36c56a9a296c09e605
  - logs/run-gc-seed7.log sha256=103b30f31f3745bbbd43c1975db325e06862f9be58f77eb262d91a62a0f154ac
  - logs/run-late-seed0.log sha256=41cb3f452b2a48c40adc177f915535dffa04942d8ad380f9e5fbdddb6d4499dc
  - logs/run-late-seed7.log sha256=c6ffd29e84ec1bfa732d320e09b812671a98fcf6eb3b50650e90a48554918842
  - logs/run-native-int-v1-01.log sha256=e995d7b777c99f545900a98c731faabb7c5eada5e2750ec9525e3565df3f7ba2
  - logs/run-native-int-v1-02.log sha256=7daa662f83c0a1480011a439d1c8bd44c3707106629e5e654b6ffe0bda939386
  - logs/run-native-int-v2-01.log sha256=1c211756985a6f8f94da5a4a2484f16d651bdeca633db0e0802726e77cca4d7d
  - logs/run-native-int-v2-02.log sha256=53a03b1378aa6e0d2084ab7adb9ca8468e32887b945340cacbcaf8372b60ee39
  - logs/run-obtain-001.log sha256=9bf2f133acfdab214f31385d62d373a5ea6931c8f6deffd68268089fcbf47c43
  - logs/run-own-resume-seed0.log sha256=994a200ab106d9bee0fe04e1484f3402f8cf27832fd6ab8007912cb01795cce7
  - logs/run-own-resume-seed7.log sha256=cc65779b9a1d792fe1f9104a44efbb08c7b485184557cdf975e69cc4e39a7e16
  - logs/run-own-teardown-seed0.log sha256=844653cc8d46db216df8f7feb4776797d2565eaf679728828dff4e3f63cd5a84
  - logs/run-own-teardown-seed7.log sha256=4f60504a74e4a2e46270682f26b37545c0531c000cb7718efa7af4345e575f32
  - logs/run-race-cancel-seed10.log sha256=19eda668ec2ead3902bed6cd54d0fbe165938e00f48eab99742a1eb04450e1f9
  - logs/run-race-cancel-seed7.log sha256=b446b37943ce32db26177fe91eea6479849644f88e85fd7da6a5b4da2e73a9ac
  - logs/run-race-success-seed0.log sha256=29d0d07f9524c313e3c6aec1583783388896cfbf134312b963708c1a48e5037f
  - logs/run-race-success-seed7.log sha256=674e744b310ffbdef4fce3e89a4dd26cff3e3243b9386cefd93d5181801ada1a
  - logs/run-sens-call.log sha256=4e207a8de150e240066118f94de79e79af78d33d808e9b9eecafbc6758d5e532
  - logs/run-sens-nocall.log sha256=7267e1877e92c95f6b57d0939f951ad96f88f1759f33ad5d345d2a2d90f47909
  - logs/runner59-n2-stdout.log sha256=365f13fd08544a349e1c3e47e764b9dca81195c36f23e94abdbde1eaa4561989
  - logs/runner59-stdout.log sha256=365f13fd08544a349e1c3e47e764b9dca81195c36f23e94abdbde1eaa4561989
  - logs/sensitivity-summary.log sha256=3abb9d05fba69508e2820307c4d5e5203a32bb5b15284ba158ad099426c773e9
  - logs/task-start-compat-step59.log sha256=ec629d5087da0df1711bb00cbb271c5fe866f3d3d152bf7c0d90f5b192fd829c
  - logs/unsupported-summary.log sha256=e7f95a15cf990f61205b7be806f515acbce596d5f09b1aa50187a7ab9268bb36
  - logs/verify-step59.log sha256=506e15881bcbb68ccf02de958f5d5c22fdaf37742954786b715dd782c12579ad
  - logs/verify59-n2-stdout.log sha256=50036f74ecef836615c14ec69d389837568dc4d20fceefd12b2538d0a4240650
  - logs/verify59-stdout.log sha256=4d1730c3480dd214878e68b90d61108bd6046893f24ee551bb7a43554fb03cc2
  - make_ready59.py sha256=2abd07b8766b85684119e64903d2bc88ce3a7102cf2825a70212d63249aff24a
  - n1-snapshots/bridge/bridge.c sha256=b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  - n1-snapshots/build_packet59.py sha256=9c9b23e5fcb394413e20f678a61ddd68f799cbcc3afd85cea85376f0334ab7eb
  - n1-snapshots/check-packet-step59-pending-attestation.md sha256=cdf306b54d77465ff1a5a333de7b0ded3f70b895553ad8c273cb777c5435bc8a
  - n1-snapshots/check-receipt-step59-ready.md sha256=b8654604cb369db1b4027e032263bb4b24671bcb37782125aff1a74cb4a7e55f
  - n1-snapshots/check-report-step59-r1.md sha256=030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1
  - n1-snapshots/collect_compat59.py sha256=28b7304920e59ae1119f9ec72c34e09312c57d4612a959c5bb73f28437c30d62
  - n1-snapshots/compiler/kolt_own_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - n1-snapshots/copy_checkpoint_freeze59.py sha256=a0b3747937d318ac6fe0fd8990d1ec4cdcb86f8929d851cc44ca5160c57601eb
  - n1-snapshots/do-report-step59.md sha256=f609c17c69547b5a8d5290ca332dbe0b309159dc39514dacde7d8b8378c52513
  - n1-snapshots/freeze_status59.py sha256=a2a4e27c6f46744735a371d0fbb4203738a8e384100cc3761e1b1056b52e7da1
  - n1-snapshots/host/Program.cs sha256=fcbf4afb549dcb856f8c1604360711cb66c2d5432a3ebd75fd3dbe8a47f2cfe7
  - n1-snapshots/logs/compat-step59.log sha256=59ac49171fd51be8401807f07d3bf91ba10d945bf8baf604ac25046b2e277377
  - n1-snapshots/logs/external-checkpoint-copy-freeze-step59.log sha256=10b350e232fc767fa7b00c3ca43520fc2cb97a00e875f93f34ff31e9794fc5c4
  - n1-snapshots/logs/first-failed/verify-step59-firstpass.log sha256=c1ca7f267b6ef0ff2b3c08fb20f4558ebc8a4980d81aa400fcaf2569af500def
  - n1-snapshots/logs/own-summary.log sha256=6c541b1438b3b84385fd50ca949c70ce731c3416b2fe2b242efff33d1f787ea3
  - n1-snapshots/logs/regression-own-summary.log sha256=9cce40c8081a34a0e52743996d188203a46456f09d883555a56de71d9e3828cc
  - n1-snapshots/logs/run-gc-own-resume-seed0.log sha256=721852b8831077f8a5f93f0ca0ee779281a5325b77eb7947d5f4ff75b2d04b68
  - n1-snapshots/logs/run-gc-own-resume-seed7.log sha256=c2ecc00e9b7e76fee1b5ff39d3ad57d74ae4c317b0e96e67b690c24cb47b0a44
  - n1-snapshots/logs/run-own-resume-seed7.log sha256=8ade6c62e3369357fd2268325aec102993b665f30abab94e24b3349ae7f7339e
  - n1-snapshots/logs/task-start-compat-step59.log sha256=3385a69ef2ee9231ff48b1c79036df01ed5572f1ba7e1efcb412fde03a911378
  - n1-snapshots/logs/verify-step59.log sha256=afbfaaed956ba6157776f46b6a6a126dffbd9411716097c0694316b6450a7507
  - n1-snapshots/make_ready59.py sha256=2abd07b8766b85684119e64903d2bc88ce3a7102cf2825a70212d63249aff24a
  - n1-snapshots/manifest.log sha256=95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d
  - n1-snapshots/observation-step59.md sha256=ca5f437ec489975e0e1418ba2e3696dcb93587b83112b70310a22973e04c19ae
  - n1-snapshots/own_predicate59.py sha256=bac6e307df3939565b937ba695f060e24fcbbdd07d8365b8a2eecd0c8a69ea17
  - n1-snapshots/run_step59.py sha256=5138a6aaac462d564e62f408e720a93a6e21a2223ddf2045bd6ad772caed5fa9
  - n1-snapshots/verify_step59.py sha256=32509a72684e20b54ffc0fcdd7eaf7c01ff1dc8177b78b60e546d79af02ab8b9
  - observation-step59-n2.md sha256=6ba665b5dd837e1f1a8c52f4005080dbea4a23f8bcbe8dffc82fadbc18d41b30
  - observation-step59.md sha256=ca5f437ec489975e0e1418ba2e3696dcb93587b83112b70310a22973e04c19ae
  - open_corrective59.py sha256=cb72403086e098fde9b6119793b3c7042f3485141423a9fce27fdffd20e0acab
  - open_status59.py sha256=401b8c6fa54a261f6825b891232d9940d2a8ed43bfbc148ce17e22ff16700d4f
  - own_predicate59.py sha256=4d5a2085ed5df73616a6ccaab1a29efdcc74a32347db1dfe451d65e9c3ec5e26
  - run_step59.py sha256=a15ebe97f9e21e9f784c492ac76f7af7e8950bbbd7b76346847316d9a82258fb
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
  - snapshot_n1_59.py sha256=c86dee52a7dda03a4f3eefcfec609cba004a5d769b2123efaaf0fe21fe596075
  - verify_step59.py sha256=bdbe9faed8bbe57122d41ad1be079d29cf5347834ee017f3705cb596fba15e7d
- Evidence pointers (full logs under evidence root):
  - observation-step59-n2.md — corrective evidence: n=1 defect trace, host deferral fix, corrected release ordering after both attempt boundaries with unchanged GC/resume values, controls/predicate, preserved n=2 runner/verifier first-pass failures and explicit non-claims. observation-step59.md (n=1) preserved unchanged for the unchanged protocol/GC spans.
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — credited corrected traces (… -> HOST_GCOVERLAP_COLLECT_RETURNED gen2Delta=1 retention -> CONFIRMED -> TASK_RESULT_EXTRACT 35 -> TASK_RELEASE_CALLBACK_DEFERRED liveRoots=1 releaseCount=0 -> stage2/stage3 -> OWNERSHIP_RESUME_RELEASED -> CLR_CONTINUATION_AFTER_TRAMPOLINE -> WAIT_RETURNED -> HOST_OWN_TEARDOWN_JOINED -> HOST_GCOVERLAP_HANDLE_RELEASE first=1 liveRoots=0 releaseCount=1 -> destroys x2 -> tokenRelease 1/0 -> retired stage10 -> HOST_RELEASE_PROBE -> RESULT mode=gc-own-resume result=seed+35 gcCompleted=1 releaseCount=1).
  - n1-snapshots/logs/run-gc-own-resume-seed7.log, n1-snapshots/logs/run-gc-own-resume-seed0.log — preserved n=1 defective traces (immediate TASK_RELEASE_CALLBACK liveRoots=0 before OWNERSHIP_RESUME_RELEASED) as the regression baseline; n1-snapshots/manifest.log binds the whole n=1 preservation.
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 ownership regressions (no gc-overlap credit; immediate release retained outside gc-own-resume).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 pre-completion GC regression (no credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression (no credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression (no credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression (no credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression (no credit).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions (no credit).
  - logs/own-summary.log — all corrected/retained run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no credit).
  - logs/run-obtain-001.log — Task-only control in same module (no credit).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate59.py — same-executable predicate: corrected gc-own traces exit 0 only under gc-own-resume requiring deferred+handle-release ordering after both attempts; all cross-mode traces exit 1 (15 accept / 27 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control.
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — resolved CLR declaration + capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved n=1 verifier first pass (319/323), n=2 runner attempt 1 (predicate token only) and n=2 verifier first pass (325/327); instrumentation-only fixes as recorded in observation-step59-n2.md §5.
  - check-report-step59-r1.md — literal CHECK r1 verdict (not accepted, OVERLAP-3 defect) bound by hash; logs/verify-step59.log — 327/327 PASS; logs/compat-step59.log, logs/task-start-compat-step59.log — backward-compatible PASS.
  - do-report-step59-n2.md — DO corrective summary of runs and non-claims (do-report-step59.md preserved as n=1 original).
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready recheck scope, prior CHECK history and known limits (judge transparently)
- Ready scope is the frozen CORRECTIVE Step 59 candidate at N=59/r=1/n=2/3. Prior CHECK r1 (ses_d4546c03bffeGv8B8bQcI2nn0R, pinned verbatim `check-report-step59-r1.md` sha256 `030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1`) judged the n=1 candidate at N=59/r=1/n=1/3: 105-GC-OVERLAP-1 met, 105-GC-OVERLAP-2 met, 105-GC-OVERLAP-3 unmet on the confirmed defect `105-GC-OVERLAP-3/root-release-before-both-attempts-end` (first occurrence at n=1/3, no prior fix; route CHECK -> DO corrective, not an evidence re-gather on the unchanged candidate). Fix history for that key: fix 1 applied at n=2/3 (host-only deferred rooted-handle release in gc-own-resume mode; compiler/bridge/IR/lib byte-identical to n=1), pending this recheck; no recurrence or additional fix is claimed by DO. n=1 results and traces in this receipt are labelled history/baseline only — the candidate to judge is the corrected n=2 build.
- N=1 NEGATIVE BASELINE (preserved, labelled history; do not credit): in both n=1 gc-own traces (`n1-snapshots/logs/run-gc-own-resume-seed{7,0}.log`, manifest sha256 `95eb7bdc6cd01aca9798064c1a32951a2520efce52716b9113e546455bcc675d`) the generated resume segment's release callback freed the rooted handle BEFORE both attempts ended: `TASK_RELEASE_CALLBACK liveRoots=0 releaseCount=1` preceded `OWNERSHIP_RESUME_RELEASED`, the trampoline return, and the teardown wait return; the later `HOST_RELEASE_PROBE` proved only the final count. The n=1 verifier 323/323 PASS did not refute that event order (CHECK r1). Frame/token cleanup after join and retired-token refusals were already correct at n=1 and are retained.
- CORRECTED ORDER (judge from saved n=2 traces, no reruns needed): after the proven yield, teardown attempt entry, same-Task completion, and the actual CLR continuation acquiring OPEN->RESUME_HELD and holding inside the resumed frame, teardown close is told RESUME_HELD (ret=2) and waits (WAIT_ENTER seq=3); loop-owner A snapshots both live attempts, allocates unreachable garbage, and the single forced blocking compacting gen2 `GC.Collect` ACTUALLY completes inside the overlap (CollectionCount(2) 0->1 in both seeds, retention snapshots identical: ownershipState=1, continuationAfter=0, teardownReturned=0, liveRoots=1, claim=1, frames not done) BEFORE `OWN_RESUME_INSIDE_RELEASED`. The single direct resume then extracts 35 and delivers seed+35 (42/35); the generated release callback is recorded as `TASK_RELEASE_CALLBACK_DEFERRED ... liveRoots=1 releaseCount=0` (rooted handle stays alive, zero immediate `TASK_RELEASE_CALLBACK` in gc-own traces); stage2/stage3 resume completion, `OWNERSHIP_RESUME_RELEASED` HELD->DONE, the trampoline return (`CLR_CONTINUATION_AFTER_TRAMPOLINE`), and the teardown wait return/join all precede the single actual release `HOST_GCOVERLAP_HANDLE_RELEASE first=1 ... continuationAfter=1 joined=True liveRoots=0 releaseCount=1`, which in turn precedes frame destroys and the token release exactly once (retired probes refused, `HOST_RELEASE_PROBE second_ret=0` before exit). Teardown publishes no second outcome; the direct CLR continuation -> native C ABI trampoline -> claim -> resume -> result path is preserved with no libuv wakeup, polling manual probes, or waiting on the Task.
- CONTROLS earn no gc-overlap credit: retained own-resume/own-teardown (Step 36), gc (Step 35), late (Step 34), sequential cancel (Step 32), fault (Step 31), after success, race (Step 33) regressions on the same library — immediate release-callback behaviour outside gc-own-resume is retained from n=1 and is outside this step's criterion; fastcompleted claim=0; obtain Task-only. Predicate: corrected gc-own traces accepted only under `gc-own-resume` with deferred/handle-release checks and causal order DEFERRED < OWNERSHIP_RELEASED < WAIT_RETURNED < JOINED < HANDLE_RELEASE < DESTROY; cross-mode traces rejected (15 accept / 27 reject). Executor verification is verify59.py 327/327 PASS exit 0 over saved artifacts (n=2 runner attempt 1 failed only predicate receipts on the `deferred=true` literal expectation, preserved under `logs/first-failed/runner-n2-attempt1/`, predicate-only fix then full rerun exit 0; n=2 verifier first pass 325/327 on the same literal in the new check, preserved under `logs/first-failed/`, verifier-only fix; candidate host unchanged by those two fixes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- NOT proven and not to be credited: the second ordering (teardown wins) under forced GC; concurrent ABA/token-pointer reuse; other interthread combinations; simultaneous resume/destroy execution (only overlapping attempt intervals serialized by the bridge mutex are checked); general GC stress/load or immediate collection of the Task object; migration credited from distinct TIDs; concurrent completions of independent operations; general bridge-registry thread safety beyond the tested paths; release ordering in non-gc modes; timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (loop owner + one pool continuation + one teardown thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step59-n2.log` and the bookkeeping scripts `freeze_status59_n2.py`/`copy_checkpoint_freeze59_n2.py` were authored/written after the n=2 pending packet was built in the same corrective DO dispatch, so they are not among the packet pins; their current sha256 values are `b92a2cc2cfac95fadb309de5ba2a6724d3ed22e132d73700d03f23b494bad653` (freeze copy log, binds `source_sha256=1b515fc0e2afbe5cc5af910c0e0df2c87fe247f301e959478752493209106272` with cp/cmp exit 0), `5d03e435648a4a29937fab2ed3f989e2d44e7c9c33a15992e83f527197e82e26` (`freeze_status59_n2.py`) and `7742457957042a4b3d91432508c8a748250345a49e84493eb4fef64229f72378` (`copy_checkpoint_freeze59_n2.py`), re-verified live at packaging by this script. This receipt's own builder `make_ready59_n2.py` is post-packet packaging. The n=1 freeze pair (fa4db56d…) and n=1 packet/receipt are history bound in n1-snapshots/ and superseded for recheck reliance by the attested corrective pair above. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) and prior CHECK r1 were verified unchanged at packaging.

<!-- end CHECK handoff -->
