# CHECK receipt — Step 63 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging; the two disclosed stale bookkeeping-script pins are explained in Ready scope). Counters N=63/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-63 freeze checkpoint pair (N=63/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: ee7019193324e51ed74630a116caf9e99525b2542acadae89143838e8dde9154 (identical on both copies, primary-computed)
- cmp exit 0; sizes 3072168/3072168; mtimes 2026-12-28 09:41:31 +0500 / 09:41:34 +0500.
- Git: ahead 32 (steps 31–62 local commits, not pushed); only status file modified-uncommitted; no step-63 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to ee701919…43838e8dde9154, superseding 31f4e743… pair.

Proceed with independent CHECK of the frozen step-63 candidate (inline fault ordering: an initially pending Task became Faulted INSIDE the active registration call; the inline continuation deferred delivery until ack; afterwards the same frame resumed exactly once with the terminal fault; executor checks 183/183 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 63 boundary (complete, verbatim)

# PLAN — открыть шаг 63: доставить async fault при inline completion

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 62 закрыт (`N=62/r=1/n=1/3`), чистый HEAD `eada4cf71e53660bdf91300a3c59b50fdcb9e823`. Принят `before`-fault: публикация после возврата ramp, но до подтверждения yield; бросающий `Message` прочитан под защитой. Шаг 56 подтвердил inline-тайминг **для success**, а не для fault. Эти результаты не заменяют проверку их сочетания.

## Результат и приёмка шага 63

**Один воспроизводимый inline-fault сценарий из фактического Kolt `await`:** первоначально pending `Task<int>` завершается исключением, и настоящий CLR continuation публикует fault внутри ещё не вернувшегося вызова регистрации. Протокол откладывает доставку до подтверждённого yield, затем та же корутина возобновляется ровно один раз и передаёт исходный fault нативному вызывающему.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-INLINE-FAULT-1` — из `105-P1..3`, `105-D1..2` | При выборе пути `await` тот же реальный Task ещё pending. Внутри активного вызова регистрации он становится `Faulted`, а его continuation **inline**, на потоке регистрации, вызывает native C ABI trampoline с opaque token. Исход сохраняется без claim или resume активной frame. | Записанные при исполнении состояние Task, границы регистрации, вложенный вызов continuation и OS TID отличают inline-fault от completed fast path, `before` после возврата ramp и callback другого потока между двумя метками регистрации. |
| `105-INLINE-FAULT-2` — из `105-P3`, `105-E2`, `105-D2` | После фактического yield и его подтверждения происходит один синхронизированный claim и один resume той же сгенерированной frame. Native caller получает ровно один `fault` исходного Task, не success, cancellation или вторичный diagnostic fault. Используется fixture с бросающим `Message`; если getter читается, вторичное исключение удерживается на managed-стороне. | Generated IR и трасса связывают inline-публикацию, defer, acknowledgement, claim, resume и terminal fault. Отчёт различает защищённое исполненное чтение `Message` и намеренный отказ читать его; неисполненный accessor не засчитывается. |
| `105-INLINE-FAULT-3` — из `105-P4`, `105-E2`, `105-D2` | Task handle, token и frame действительны до последнего использования, включая активный вызов регистрации. Cleanup однократен, без повторного resume, concurrent destroy или использования retired token в проверенном порядке. | События владения и освобождения привязаны к одной операции и наблюдаются до выхода процесса. Рецепт фиксирует команды, версии, target и exit codes. |

DO выбирает способ получить реальный inline-fault, CHECK — доказательство. Наличие успешной inline-fixture не означает, что отказный контроль уже работает без изменений. Сохраняются прямой CLR → native путь без libuv wakeup, синхронного ожидания, polling, выделенного ожидающего потока или Kolt scheduler.

**Шаг не засчитывает** миграцию на fault-пути, отмену, другие диагностические аксессоры, concurrent ABA или cleanup под forced GC. Приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield; inline-порядок не расширяет её. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=62 → N=63` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 63 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready63.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955.

## Cycle brief

mode: candidate

- Packet kind: Step 63 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD eada4cf71e53660bdf91300a3c59b50fdcb9e823.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 63): .pdca/issue-104-105/rv1/step63/.
- Counters (from status): N=63, r=1, n=1/3; contract rv1. Step 62 closed N=62/r=1/n=1/3 @eada4cf71e53660bdf91300a3c59b50fdcb9e823 preserved (accepted before-fault scope only — fault published after ramp return but before yield acknowledgement, throwing Message read under protection, native received exactly one fault after one claim/resume, cleanup exactly once, verify 137/137; Step 62 confirmed before-ordering fault with throwing Message and Step 56 confirmed inline timing for successful outcomes, not for fault; A->B acceptance remains with the Step 29 scenario after confirmed yield, inline ordering does not extend it; #105 whole NOT accepted, campaign not done); outgoing Step 62 writer ses_d451d414bffen2eUFxxDSZlJkU idle/manual, no live handles. Step 63 opened by fresh sole writer ses_d4510a62affeLNiIN1fpKCd5qn against primary-attested boundary pair sha256 31f4e743d37a454469d098da743e9af1e032da44403fb1854d7ba504fa23cdc7 (cmp exit 0, 3041064/3041064; mtimes 2026-12-28 09:35:47 +0500 / 09:35:54 +0500; superseding fa0b9066 pair). Defect history for Step 63: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed/ (runner first pass exit 0 failures=[]; adapt-script anchor asserts stopped before any candidate write, anchors fixed in the adapt scripts only; verifier first pass 181/183 — predicate-receipts count expectation 18 vs actual 19 plus its own first-pass preservation check, snapshot logs/first-failed/verify-step63-firstpass.log kept verbatim, verifier-only fix fix_verify63.py count 18->19, candidate traces/host/fixture/IR unchanged between verifier passes); campaign history preserved (accepted before-fault Step 62, async-diagnostic Step 61, early-payload Step 56, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31/61/62 pins).
- Form/scope: pdca-incremental campaign, Step 63 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible inline-fault scenario from the actual Kolt await: an initially pending Task<int> completes with an exception and the real CLR continuation publishes fault inside the still-unreturned registration call; the protocol defers delivery until confirmed yield, then the same coroutine resumes exactly once and passes the original fault to the native caller; at await path selection the same real Task is still pending, inside the active registration call it becomes Faulted, and its continuation inline, on the registration thread, calls the native C ABI trampoline with an opaque token; the outcome is preserved with no claim or resume of the active frame; runtime-recorded Task state, registration boundaries, nested continuation call and OS TID distinguish inline-fault from completed fast path, before after ramp return, and another thread's callback arriving between registration marks; after actual yield and its acknowledgement, exactly one synchronized claim and one resume of the same generated frame occur; the native caller receives exactly one fault belonging to the original Task, not success, cancellation or a secondary diagnostic fault; fixture with throwing Message — if the getter is read, the secondary exception is held on the managed side, evidence distinguishes a protected executed Message read from an intentional decision not to read it, an unexecuted accessor does not count; Task handle, token and frame remain valid through last use, including the active registration call; cleanup exactly once, with no repeated resume, concurrent destroy, or retired-token use in the checked ordering; qualifications preserved: direct CLR → native path without libuv wakeup, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler. Credited only for this scenario: no claim for fault-path migration, cancellation discrimination, other diagnostic accessors, concurrent ABA, or cleanup under forced GC; A→B acceptance remains Step 29's after-yield scenario and inline does not extend it. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-INLINE-FAULT-1 from 105-P1..3/105-D1..2; 105-INLINE-FAULT-2 from 105-P3/105-E2/105-D2; 105-INLINE-FAULT-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 31/61/62: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Steps 31/61/62; library build/libfaultawait.so sha256 e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1 identical to Steps 61/62); generated entries, single cmpxchg claim point with outcome/ack flags, fault/success branches and stage4/stage5 deferred traces retained. New fixture `fixture-faultinline/Reader.cs` sha256 bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd derived from the accepted faultdiag fixture by scaffold63.py with only: TCS without RunContinuationsAsynchronously, step63 secondary Message text, comments (same ReadAsync declaration + BadMessageException); faultdiag fixture sha256 92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a byte-identical to accepted Step 61/62 for regressions. Host `host/Program.cs` sha256 50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac (derived from the accepted Step 62 host by adapt_host63.py) adds only: mode faultinline (REGISTER_INLINE_GATE_BEFORE/DONE inside the still-unreturned registration callback before ContinueWith, HOST_DEFERRED_OBSERVED_INLINE, ack-claim expectations origin=2, inline RESULT fields) built by host-inline/FaultInlineHost against fixture-faultinline, plus COMPLETED_FIXTURE guard on the inline gate call; protected Message read, faultbefore/faultdiag/plain-fault/after paths unchanged. Context7 consulted before coding (/dotnet/runtime: ContinueWithCore with ExecuteSynchronously may invoke the continuation before ContinueWith returns when the antecedent is already completed (canInlineContinuationTask); TCS without RunContinuationsAsynchronously can inline continuations while with RCA RunContinuations never runs them inline on the completing thread); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 (recorded after inline publication, same token/child frame), genuine suspension (parentDone=0 at yield), HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0. (3) Inline interval (3 faultinline runs exit 0): the SAME Task is still pending at REGISTER_INLINE_GATE_BEFORE (taskCompletedBeforeGate=False, WaitingForActivation), FaultPendingBadMessage() inside the active registration call makes it Faulted (REGISTER_INLINE_GATE_DONE gateRet=1, taskStatusAfterGate=Faulted, same handle/taskId/token, osTid=A), CLR_CONTINUATION_ENTER antecedentStatus=Faulted on thread A strictly between gate-done and CONTINUATION_REGISTERED (continuationEnterSoFar=1, antecedentCompleted=True, host CHECK_PASS same-thread; verifier binds cont.osTid and stage4.osTid to THREAD_A_ENTER/gate osTid — this distinguishes inline from the completed fast path and from another thread's callback between registration marks), stage1→stage4 outcome=1 acked=0 claim=0 resume_count=0 osTid=A (deferred without resume/re-entry), trampoline_result=DEFERRED, HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True faultExtracts=0 resultExtracts=0 bridgeFaultCode=0 bridgeIsFaulted=0, then HOST_YIELD_ACK→stage11→stage6 claim origin=2→CORO_PROBE_AFTER same frame on A (afterTid=beforeTid=A=continuation osTid)→TASK_FAULT_QUERY Faulted→DIAG_MESSAGE_GETTER_ATTEMPT exactly once on thread A (getter actually read after ack, not presumed; verifier binds its thread to THREAD_A_ENTER and orders it after HOST_YIELD_ACK/CORO_PROBE_AFTER and before TASK_FAULT_EXTRACT; unexecuted accessor would not count)→TASK_FAULT_EXTRACT caught-threw code 31061 (step63 secondary held on the managed side)→handle release once→stage2/3→HOST_ACK_RETURN ack_result=-987654321→reprobe stage9 refused (same fault, claim/resume_count stay 1)→destroys once→token release 1/0→retired stage10 x2 INT_MIN→RESULT=OK mode=faultinline result=-987654321 faultKind=2 faultCode=31061 origin=2 inlineFault=1 inlineAlready=1 loopDispatched=0, stderr empty. This distinguishes inline (gate markers inside registration, continuation on A before CONTINUATION_REGISTERED, yield observed already Completed/outcome=1) from before (HOST_FAULTING_GATE_BEFORE_ACK after ramp return, pool continuation, yield observed Pending/outcome=0) and from after (stage5/origin1), and a caught Message-read failure from not reading it (in-getter marker present exactly once, after ack). (4) Lifetimes (105-INLINE-FAULT-3): Task rooted through the active registration call and until the single generated release after fault extraction (second host probe ret=0/Missing); diagnostic data extracted before release; token valid through inline publication inside registration until release after destroys on loop owner A; destroy child/parent exactly once (repeats guarded); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); all cleanup observed before process exit; no repeated resume/concurrent destroy in the checked ordering. (5) Controls earn no inline credit: faultbefore regression on the same library (Step 62 before-ordering, origin=2, 31061, pool thread), faultdiag after regression (origin=1, 31061), plain fault (31031, messageDiag=ok), after success 42/35 (faultKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: inlinefault_predicate63.py sha256 9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5 accepts faultinline traces only under mode=faultinline, faultbefore only under faultbefore, faultdiag only under faultdiag, plain fault only under fault, after only under after; all cross-mode (incl. inline↔before/faultdiag) and control traces rejected (6 accept / 19 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/inline host binary, call body (faultinline) invocations=1 result=-987654321 faultKind=2 faultCode=31061 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/56/61/62 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 0 failures=[]; adapt-script anchor asserts stopped before any candidate write (anchors fixed in adapt scripts only); verifier first pass 181/183 — failures predicate-receipts (expected reject count in the verifier 18 vs actual 19 in the runner list/summary) and first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step63-firstpass.log), fixed verifier-only by fix_verify63.py (count 18->19 + snapshot copy), candidate traces/host/fixture/IR unchanged between verifier passes; final verify 183/183 PASS (logs/verify-step63.log; verifier sha256 0e099034fd1aba262edace9d0f61202c11be74f16482f703f2fa419b4dad52c4), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d4510a62affeLNiIN1fpKCd5qn. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat63.py sha256=7a83314fb04c781ebfd1b52dc00b8d6246cec2fc52f51ada19828b31ba00c54c
  - adapt_host63.py sha256=57b40dd46c273d339c6075993f32576559aa99c5443b8c3185d6a6eb560bc087
  - adapt_predicate63.py sha256=154105f43ef10ce1a320a4c2bb7ba9b7622acea043af0a9299c51a43d4e9fbf1
  - adapt_runner63.py sha256=1e97fb2f4543d6baa808ba1690cedbf4ea6993e517979cc11ea4787134dcd5b0
  - adapt_verify63.py sha256=0c1297e2470feee5aef1ef42bd922a508737acae28ab3bf5926e2bb787dc50af
  - bridge/bridge.c sha256=e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5
  - build/faultawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=d7b0d7103a099c2c3d6906c0c3e88d7e53b54c0fce766927a053a04ec6f13343
  - build/int-v1.ll sha256=8299938ae73d7faadf5e48551e2f675d0d8fbf39cfc6b459bc2f2bcc7ff9d8bc
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=d3ea8af9d59e5ea63a1d1430981127cdc0b070bb4b4ba60179b08a84a88f4927
  - build/int-v2.ll sha256=e94599610bfade8223620550b5e4e000e64c26f40bfa3757b35eeb3e13e343c2
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libfaultawait.so sha256=e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=97ed190aeeb69659f81944bef6569400bc54b64dec7700e46b1d7e2e54aa01ba
  - build/migrationawait.ll sha256=5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad
  - build/migrationawait.o sha256=da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build_packet63.py sha256=9855d77731bf9a6f2ab7dd96b0a671c47608e89f86cd0b20c6736cea722218a5
  - collect_compat63.py sha256=236b1eeb6578b23d155a146fccd05c73ca9ef1624eec952cd7142b6194151ae1
  - compiler/kolt_fault_native.py sha256=0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0
  - copy_checkpoint_freeze63.py sha256=3a830cb3a66bbca526dd06727002a50805f156c467d0fb8982b20a7ef31c4957
  - do-report-step63.md sha256=2337eabd601e491bfadab7d5d97e1fa5b656ef4a63c9c73ecaaba2b670287ee4
  - fix_verify63.py sha256=f7b669c276ff25c3f61528f633e252e922c7f0c197e04c062269c3a67ae78b5c
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-faultdiag/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-faultdiag/Reader.cs sha256=92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a
  - fixture-faultinline/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-faultinline/Reader.cs sha256=bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - freeze_status63.py sha256=122fb2994c4eaae3e80df21501cdeba8bbd0dc2fb89a5ffcfa659ccc9c70f07b
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=3ef93dd368372a26ed456d8863a61f679bf3ad62787e4456613ba6275bfa9b71
  - host-inline/FaultInlineHost.csproj sha256=0b1ecd2a58de0ca4f25eacb7310224d72308358c801860fedf8b23a3a85c16e0
  - host/Program.cs sha256=50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac
  - inlinefault_predicate63.py sha256=9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step63Inspector.csproj sha256=75459d13ac5dd1de7c3763fd858b86ebd357fd6beb20cc12cecfbba12bbef3b5
  - logs/artifact-manifest.log sha256=8fbf8076a33170d33e9286de8e8964fb7f4166be04a057ac9cd86754ecf250d1
  - logs/build-fixture-completed.log sha256=8363193bdec84bf7423223bba26f479c748ed511f21298dd829b64ff84e8614d
  - logs/build-fixture-faultdiag.log sha256=8081b65580098639fa7deb786ce22a75d5bd5d5be5bf5cd6ca89c9a608537120
  - logs/build-fixture-faultinline.log sha256=15626ae76b7499a1c8891aa6042e8ce516affab7dd3d4c20b4fba99eab81a6ad
  - logs/build-fixture-pending.log sha256=6d9282d9d6eb45241de5b0cb72390fe9bc9d030b768aa26ef6c332f89e5b0cc0
  - logs/build-host-completed.log sha256=a2ff91c9295755211b9f00348d611c70f228347ce946168dee624afd94a36a69
  - logs/build-host-fault.log sha256=49231c0384819c85fc1f9ff5435b49d5a5f139344a28d1c11efecfa7e518dcc4
  - logs/build-host-inline.log sha256=95fa7c5ec860f331ac19f71a3e0c85a5beda1986918aa33ecd0199d957cc9623
  - logs/build-inspector.log sha256=4f66daeded62bc973499e5fbd8fbffece78f7812dddb381fb53bed77b857301f
  - logs/compat-step63.log sha256=0055cf837d237736705ba5025d18819c7239416ec51ab90b75c1d9fed8e4f410
  - logs/compile-int-v1.log sha256=a5710f367167369a99a6fcd719c5ce6fd1178ec20ec4354169f93da462e42b79
  - logs/compile-int-v2.log sha256=64975415081f5cd23afc466f82f5b114f08e322109c0c44e6d19603c186b4803
  - logs/compile-migrationawait.log sha256=9ce169e2730d715ffbb6d5efbe0302eee71f7cfd82a38dd38b7f285d045129fe
  - logs/compile-no-metadata.log sha256=aa425f8cc4e743929441a16e80181bb5faa9a08c3d53ec75b10cf2dcd5914447
  - logs/compile-sens-call.log sha256=a618cc91900e4d093f4fdd8c44ae4831a65f831e60bbca77c60fe32d74924e8d
  - logs/compile-sens-nocall.log sha256=eefe0d055cd9a12b43d0bed0930bc78e8db3cafe1c1f954d86a35b0dd6a3520a
  - logs/compile-tampered-metadata.log sha256=367e70a591fdf92c21dc6a4ab33032c05c022e065f3ce58b409e4e893007486a
  - logs/compile-u-await-in-return.log sha256=0433bda1f6bd28d5b5d130ef5bfd2c6202f7c6338cfad459ed78728f418b0f7f
  - logs/compile-u-await-non-task.log sha256=1df5be90cd753490d55d91cae024ea035fc4bd466e5aad5a12b027234dd2c8d2
  - logs/compile-u-other-member.log sha256=efe4beada3cd6cebd7065f1e7fbb182743131ce92162dfed5e45629fb6073df3
  - logs/compile-u-suspend.log sha256=056fcf26b08db828a74c6a93d9ecd04915fc8d5ccc953f2841af4953d8ba13cd
  - logs/compile-u-suspending-call.log sha256=b2f6ccc9eb3b81712086637a3fb5268153ba721f5fa0c65d94591f4d01d29b67
  - logs/compile-u-task-as-int.log sha256=71ea4322b578b544b282f486d059f21dce5d3f2832aa10a958b5a0bebc7515af
  - logs/compile-u-two-awaits.log sha256=3ad190625f0dc1e259596af544f6e7947f16b8f51c78f3af9da92ac45e7d3970
  - logs/compile-u-unknown-call.log sha256=d6a55b28c2ab3dca8527d4522e158488a1fffeb0402f8523b83f389b46c834f3
  - logs/env-dotnet-version.log sha256=f5c279c00995e8f3b90930ee36451cb1fa94b5fdfcc273ef417160da76bb47ce
  - logs/env-gcc-version.log sha256=4f8b7dbcee40a8d6a683c576bb9f836ba27f96e1c16c2c86b728dc6e5748f100
  - logs/env-git-branch.log sha256=1b8b6fcccd863529a4acc20e655261a7654761a1beb59a77c8c8081d45d9c8c3
  - logs/env-git-head.log sha256=648bf023c71658cce05c420c94853090e61196d47b92a67b34c0ee2702e448cb
  - logs/env-git-status.log sha256=9e7e8fa2ca29726750fc8c760eb08e7cd9d5c83cf105bf109364663c52eda8cc
  - logs/env-git-toplevel.log sha256=18fa7e5cd1b6c6757e60b39a5280169c9befb1a50b680e034034dabfc9bf2faf
  - logs/env-llc-version.log sha256=85da5ae623d39b22bf2cdea6b0d788d8cccbc004286a2c488620c9824401e38f
  - logs/env-llvm-config-version.log sha256=077ef4d7516a94f877ac3ffec789ec7e446057a47a9b9405e525fcc1aa248343
  - logs/env-opt-version.log sha256=86e4218db060648b0daf89ba4aed1caf0fec1edbeeb980a63bf26d476ab00a83
  - logs/env-python-version.log sha256=a7494f1a37c093231e20b3e2c3e8286601565a410fe1392bd33b5024ae05c21b
  - logs/env-tool-identity.log sha256=4cc6a0a330e8a594cb05026518455eade41ef07f4b2f1aedee9db46afec727c2
  - logs/fault-summary.log sha256=e9feac88e01a22f0c43248d7fb408725a59e760647c19103bd945dbafe3c5eab
  - logs/first-failed/verify-step63-firstpass.log sha256=b7b77596e2032be132a42cd7cba57fa0582796b967882a9347b8a759bf514041
  - logs/int-summary.log sha256=b02842b1be4929e1848869f667761d614199ba5aab74c53e7a09c77a600fd89a
  - logs/link-int-v1.log sha256=043d11c09c5e83b6e4702c0de0b00ba69d75c38ce2d578b0636743f9d8ca3649
  - logs/link-int-v2.log sha256=93ccc7b3c1e1a284d1327e58ee284f31bb97eacfc0f5c666b26742965f1390f6
  - logs/link-migrationawait.log sha256=6a183f7609df9d175e0eb979ba847d369b651a46dec79beac28ba233b0c69582
  - logs/link-sens-call.log sha256=01d832d9e3a4399aea3452fcd2cca1fa68f5775010c315b84689c72c73378a0b
  - logs/link-sens-nocall.log sha256=8816ff70f7d2803c035f37126600cf08653834c9fb349ff3c55eb57907c6395d
  - logs/llc-int-v1.log sha256=2482fc3d0cf264b2ae5056088d60294beec59dea5c9d8f6af01c8c8c5720d756
  - logs/llc-int-v2.log sha256=c147da90585a4b9693c065b2505003e135e821edc39d2b1f98e28abac4cd4c58
  - logs/llc-migrationawait.log sha256=cbb0ec87db3ddd2df54621b170f0549377271b3756e0c90268d4d4de8048153f
  - logs/llc-sens-call.log sha256=af395f568016cdd8933d7e3331fe84c680e34fd35796431a062ea18ba1177796
  - logs/llc-sens-nocall.log sha256=728c0d58c3e7f8a7086bb988392944f24baa2d7c0083c1e7d21803e9470c701b
  - logs/metadata-blob-compare.log sha256=a2cd721abe64c371c181311609658c07ee96b0adf46064e96a6cad9979748eab
  - logs/metadata-inspector-completed.log sha256=ae44e8275e5fd6ef6cdac2784d748f5f11a86440bbb425a9140115a54a49f5c8
  - logs/metadata-inspector-faultdiag.log sha256=228936956406e425b877ee654be62e48eca0bf371a900f5638b24c4e6d023c37
  - logs/metadata-inspector-faultinline.log sha256=91e1f68d1a4ac67fcb7660cec52eb115c46f9ec21a5a23aaa979f6672aaab8cd
  - logs/metadata-inspector-pending.log sha256=ef00f13e008652c97fe79cbef0104d6a9f67e44be5ef71df13fb0083a812546b
  - logs/metadata-inspector-step24.log sha256=f9ef684264ef4c7ed63a493c43da89f054134cdc04eb39271e2bc1b1e399935a
  - logs/nm-int-v1.log sha256=f2b4a9bc284c900cb7edb7ae4ff4aabb3af14c6752251ff04df43d7c6888ebcf
  - logs/nm-int-v2.log sha256=f1120334152a9b38b2c9e039a047f90c65eca31d4662aac803dba1db55f45dc1
  - logs/nm-lib-migrationawait.log sha256=9fa9211d49722b3a94ef8f6b8ac553a2659c1a53445c4698d9a8feade59499b0
  - logs/nm-lib-sens-call.log sha256=2ac4f8682fd061e8e37f1508b7d0305ab37418371e032a27aeb8e954038d07db
  - logs/nm-lib-sens-nocall.log sha256=658838174d6b9a68767a6e3396decc0ef1297828eb152db0bf5f239d06d6e2d9
  - logs/nm-migrationawait.log sha256=959fb3a74fed6f3e133d23b91496996035acc23f7509fe5cfa7d89676ca658e0
  - logs/nm-sens-call.log sha256=1bf18f697c93e1d3a36ca7db7f57c0ecce512b354df8a98890dc6bad6335fd5d
  - logs/nm-sens-nocall.log sha256=32d57dbd02034bdc8df67421844ec47fb7c1a5340739e29722a23a5dc8ffe858
  - logs/objdump-migrationawait.log sha256=852ee66ca944951d01cc23ea50d8551a6d0a3f07b49a1bdb0a2cf1ce0353036d
  - logs/objdump-sens-call.log sha256=2a41b50b977b542a4f62c33ec918b3881b0bee67b26b8a58672d9e621641c303
  - logs/objdump-sens-nocall.log sha256=a90f8d2da5b5481dd88d0fe379640409a2adf98d0c2b7fd644f1fefd52f41c1a
  - logs/opt-lower-int-v1.log sha256=99426d4f74e8bf84a4f36f5fd06a85080ca8765d02982b69e0639c20f4451f5d
  - logs/opt-lower-int-v2.log sha256=041caa77e603de85f03df329dce326ab2b096f6397df4a2b15e83013d635a4b9
  - logs/opt-lower-migrationawait.log sha256=665a024a3ae7e9dd599c84ea9c3c05d641f97261d2a889c7b8239f453aa65dad
  - logs/opt-lower-sens-call.log sha256=82f6afb562f5ee04ef434a5545fe2bfc180253c8c3581a8a2cf4cc811d8945eb
  - logs/opt-lower-sens-nocall.log sha256=eb5dbf8d869888dfd1ba273e34aa9cc6e922079183c11a954fe705ab5ffd9d2c
  - logs/opt-verify-int-v1.log sha256=40ff8eae3ab273d580f3408c2dd8ddc067590abe3f40f9bff1c875bcbaeab573
  - logs/opt-verify-int-v2.log sha256=793aac6c32bfe62a0e4d8313bee6298fb183866dd8f2fff0cf3c2d9fa31dc75e
  - logs/opt-verify-migrationawait-lowered.log sha256=a8a52a0fbf03a486e821bd3bd2ae60d318849116fbc96a13c41ce4561a7aa1d3
  - logs/opt-verify-migrationawait-pre.log sha256=24f9ab68be0490ade945b0f027c95a8bd971833102ba09356f502f87ff09cfc3
  - logs/opt-verify-sens-call-lowered.log sha256=21f23ce98093b2cf3621bdcd743f4fc78f43266230e21bec843b5a879bc6615b
  - logs/opt-verify-sens-call-pre.log sha256=03baeaa9199b1b58304881eff235576854f646a6c8dca94150cbaab430959975
  - logs/opt-verify-sens-nocall-lowered.log sha256=2d668e3dd8353eea57c9d6c001be1cfd803feeded3537b66f955bde82c04e38c
  - logs/opt-verify-sens-nocall-pre.log sha256=d134062692441c4ae9ae0e0da851b3817ec5be6111996e7a30a3ebd614ec08cd
  - logs/regression-after-on-faultdiag.log sha256=52958c570048f0afb42286f164080a05cbd06ada0421d893242a664e1f4d0e7d
  - logs/regression-after-on-faultinline.log sha256=4e92d640b218d0d0004e7b9b3469b3d1422adef7ece477c48dee8d2bc1649d75
  - logs/regression-after-seed7.log sha256=7e51d37d3ba8827891e339ac247c3a6e138ebeea2ab30fb4ba87913ebb08fba1
  - logs/regression-fault-on-faultdiag.log sha256=e49e48496d1590f230e82549ea6b5912c162873b78d0867f72bba82f6efae0c1
  - logs/regression-fault-on-faultinline.log sha256=9ef3c2b7bf28cb7d3e21f8c4ab87feeee3c1108203a3aa514e0ccccf724807df
  - logs/regression-fault-summary.log sha256=b8f2a9ee4da87ed8803e0b9aa690e2f1d99060ccabb1c1cd051460533acbdc8e
  - logs/regression-faultbefore-001.log sha256=970717b0d17f6569920b28e6b7c53b6421c5b00cf3a1778be9f7073d20507c26
  - logs/regression-faultbefore-on-after.log sha256=9242664dffdd81514d5ded5b4c99b434dc86ebb56df8debd9cd0bda4002e51ca
  - logs/regression-faultbefore-on-faultdiag.log sha256=8de62e47a540bbd912b9b9b7e7fb6dd68f54c537af016bff130446a3545e4181
  - logs/regression-faultbefore-on-faultinline.log sha256=6fa44ebf3c9d41d889e3c8710c0c0d352744e62ae295f78ab80cfddce986e277
  - logs/regression-faultdiag-001.log sha256=7f3275e4eac1d042e87f36212df1bfe0cce49256d18a1730b28e23ce8431c6e5
  - logs/regression-faultdiag-on-after.log sha256=dd7793b0e2d8a4ef2f557afedecf0ef602ac2da54af04114b5b590884e9bb737
  - logs/regression-faultdiag-on-fastcompleted.log sha256=40a73ce1fbc10e6efbe89ddb3e77fa3aa982453fea9e4c98eec32d245a73ca3f
  - logs/regression-faultdiag-on-fault.log sha256=0eb99142b6b834b44744242eab3098e7c7df8dd6ac0e4b7f1799d7b99a3f2137
  - logs/regression-faultdiag-on-faultbefore.log sha256=d93ab7191ef8292dddb39c280b6bb338c4eafb52462c48d4e907cea1f4e0b6f4
  - logs/regression-faultdiag-on-faultinline.log sha256=fe6cf0963e80dbff77b54f71e5be4da2b90ec94a3169348092a05433d687d0de
  - logs/regression-faultdiag-on-obtain.log sha256=eeb0de5f5430b54aaeb2d390bc8cf575d52327a9534c29f3f8c95ae2137e8274
  - logs/regression-faultinline-001.log sha256=c76b2639db277ac5daff95720ec1667f44885abc8537dcee9c53d07f779d8548
  - logs/regression-faultinline-on-after.log sha256=978ed23829bb0320414a3d34d35947f64ef017f5009697cd2f8a35f984af3e33
  - logs/regression-faultinline-on-fastcompleted.log sha256=9ccbf09d18cef5eb165982339ab7764c385dbe28c698e010fce9afdc93605905
  - logs/regression-faultinline-on-faultbefore.log sha256=e2acf846d357ffd228a37ccb1f76cb89da5e1d2ad23d313203e749fc4c83791f
  - logs/regression-faultinline-on-faultdiag.log sha256=c9847ebb9ff9ab515a94480a15705a7267738d93d1dd38692404e4c50b6a5aa9
  - logs/regression-faultinline-on-faultreg.log sha256=e2e9c1354f765f1d5a4c0ca8bbbb11ee83cc42bf82e540bc6ae3c0d82b7e2fa1
  - logs/regression-faultinline-on-obtain.log sha256=bb63e98fa3dc06de2cd8ffd7c716fca5b237d0b363b2260e6ab595ef8ee23f80
  - logs/regression-faultinline-seed0.log sha256=73ec4618423abddd284a17bf3320b277a6955d6592daf7dfdb16061a375636b5
  - logs/regression-faultreg-seed7.log sha256=668d29a5fdf305c01df499b069c745094644553d05500a40b9f9de84f10005ec
  - logs/run-after-seed0.log sha256=57415fd9acdf64deef78002fa9d9168b7d1674e62db2f8455a663f78ef0bd0f9
  - logs/run-after-seed7.log sha256=9b3e463c407b511a3a32c072353910a60ab093ad91a69cd0f43cfe21ad56cbcd
  - logs/run-fastcompleted-001.log sha256=58335e396e6a7bb3343b0fe0ac9ebd63ad3beb843650ff998ea97195fc4b88f4
  - logs/run-faultbefore-001.log sha256=1ae35588889154e3a436ba01ac30f74651c7e743f33a838dab18c3f97bb33f31
  - logs/run-faultbefore-002.log sha256=507f87853e999b71dbe6581f8390a2a6f4b418e42d50516fed8feb7dcdc843eb
  - logs/run-faultbefore-seed0.log sha256=f981775722952fc3a7b9e695e95943e5e6cf74735f259e42a44674fbb617c888
  - logs/run-faultdiag-001.log sha256=289ddced966100bc1a9d729338e60f0dc576421b11331fc208bef27019068a72
  - logs/run-faultdiag-002.log sha256=a8982801b9b2cdb6585dc9526a0a385896364d100ca744c64376efa89a90d71a
  - logs/run-faultdiag-seed0.log sha256=2cdc4cd8c07f6a5922a82c8b4f4e20c8db838dbc6b297664ab7ae8d83c0abcc2
  - logs/run-faultinline-001.log sha256=0ef30cd5445a3790707b3964543c066600b34863ba88dbc6d1ac24818e05b653
  - logs/run-faultinline-002.log sha256=39dad8e40300b11b6f334eb4e81ec98315341e74d02cd212c1b96fd650701e8b
  - logs/run-faultinline-seed0.log sha256=ae0e47a7bd1e9b2f1f2687a0c2259bbc0dd8406d8bc45316c6cb26e4dc50ddd8
  - logs/run-faultreg-seed0.log sha256=a569adb1600c4ada76573cd58bbda712e72097e4b2381c9a881af74e46566390
  - logs/run-faultreg-seed7.log sha256=a58a7c4fee9420be54df80dd892d7952289eb7b93506acacaf4336ca0cb33b23
  - logs/run-native-int-v1-01.log sha256=c1fcbc216f600b589a35ba4a263dbaaf61eade8afe890633e1ccbb6c00cd1b54
  - logs/run-native-int-v1-02.log sha256=1c77958bd7f497c2615dabd11d37939177fadf24a8c1f44aae6d0da1dd79b6c0
  - logs/run-native-int-v2-01.log sha256=6d72c4d659d36467dc045704a583bce99e427b997b5efec702d84756d8398db1
  - logs/run-native-int-v2-02.log sha256=b941981d29813b560aca2a9135a33ea832213cafb8c4f4d3235f928712beac64
  - logs/run-obtain-001.log sha256=72ba367add36b5cf96969fd904d72ea3baf0469a3b5485b0fffea809694657be
  - logs/run-sens-call.log sha256=31363ff8f36c592ecbb668bba857a56fa6c19ea0ccc0243cc632e2164f189680
  - logs/run-sens-nocall.log sha256=ada13915aa25a34b053242d3b558d19dd4b205c9af9c4de5614739fd9f9e10d5
  - logs/sensitivity-summary.log sha256=2b667761a1ea302e312cb91cc54b2995d6c75235a03c6651f3f8004ea33625e2
  - logs/task-start-compat-step63.log sha256=ab6dcc744600cf0a88cb43dbad214044a8e02a690e83b3801ec74f99adee2e4d
  - logs/unsupported-summary.log sha256=aa249c16982952c576310c6959f732331146abbf8c16d57169cc59cca27c73b5
  - logs/verify-step63.log sha256=743616b22e95c1a9d0a41d869b5306490aa1deceef375bea4ce40b970553f05f
  - observation-step63.md sha256=0822798237714d04a24166fa6e23fb595615d33589c7356caa60541fedd39186
  - open_status63.py sha256=5a0458c419d02496677c5af964997aa66af8e9377d25b06cfca13c9996adfe5a
  - run_step63.py sha256=2a3c0bf5e54c311aede08486e82130ded87023938426b1effbdf980e82fe2f6c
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
  - scaffold63.py sha256=8d4d52a8e5f6e0a86529d0de8e7d327b04b345bbf2f1c6177837d7111c16f093
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=3939563ab251639560bd5fec96dddba0e4bfe11696590e90debc33d55d18784a
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=c0af6d61c387bbbb806995421fabbcc9feaa66388267752fc113185c7d1e7521
  - sensitivity/preserved/call/fast.o sha256=5bce8b0cb59501742ef7470aec0ebe8459e9eab474644de646eab172258d5fdc
  - sensitivity/preserved/call/libfaultawait.so sha256=af89d198b13cb0f154a38347eaf15c2c4bf3cfd452ca8dee79c4e35d8e7231b3
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=5b2249fea4206a509c132fc5f07b8183084d3d4cd71f74faa5fd028438a3c107
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=d2911d9b6da4c94e1e2ab9de7531e6490584499d38dc540dca4f2a6d34cdf475
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libfaultawait.so sha256=6053eef8ea14f1da735bd17d6636726eb14fa60b4938a7adbd39368519296d82
  - verify_step63.py sha256=0e099034fd1aba262edace9d0f61202c11be74f16482f703f2fa419b4dad52c4
- Evidence pointers (full logs under evidence root):
  - observation-step63.md — unchanged Step 31/61/62 protocol, host faultinline delta + faultinline fixture derivation, the pending→Faulted-inside-registration→inline-stage4→deferred→ack-claim→getter-after-ack causal chain, per-resource exactly-once cleanup, controls/predicate, preserved dev iterations and explicit non-claims (fault-path migration/A→B extension, cancellation, arbitrary accessors, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-faultinline-001.log, logs/run-faultinline-002.log, logs/run-faultinline-seed0.log — credited traces (TASK_QUERY completed=False -> REGISTER_INLINE_GATE (same Task Faulted inside registration) -> CLR_CONTINUATION_ENTER osTid=A/stage4 deferred before CONTINUATION_REGISTERED -> suspend return HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> HOST_DEFERRED_OBSERVED_INLINE no extraction -> ack stage6 origin=2/probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> HOST_ACK_RETURN fault -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultinline origin=2 inlineAlready=1).
  - logs/run-faultbefore-*.log — accepted Step 62 before-ordering regressions on the same library (pool continuation after ramp return, no inline credit).
  - logs/run-faultdiag-*.log — accepted Step 61 after-ordering regressions on the same library (origin=1, no inline credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions (31031, messageDiag=ok, no getter attempt; no inline credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultinline/faultbefore/faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + inlinefault_predicate63.py — same-executable predicate receipts (6 accept / 19 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-faultinline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 181/183 (predicate-count expectation + its own preservation check); runner first pass exit 0 (no first-failed-runner snapshot needed); candidate changes between verifier passes recorded in observation §6.
  - logs/verify-step63.log — 183/183 PASS; logs/compat-step63.log, logs/task-start-compat-step63.log — backward-compatible PASS.
  - do-report-step63.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 63 candidate at N=63/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible inline-fault scenario from the actual Kolt await — an initially pending Task<int> completes with an exception and the real CLR continuation publishes fault inside the still-unreturned registration call; the protocol defers delivery until confirmed yield, then the same coroutine resumes exactly once and passes the original fault to the native caller. Compiler `compiler/kolt_fault_native.py` (sha256 `0f5554bc…1b31a0`) and bridge `bridge/bridge.c` (sha256 `e1834584…ca4f5`) are byte-identical to the accepted Step 31/61/62 artifacts (fault branch before result extraction, single cmpxchg claim with outcome/ack flags and stage4/stage5 deferred traces; pre-lowering IR and library byte-identical to Steps 61/62). New fixture `fixture-faultinline/Reader.cs` (sha256 `bc3f937d…a1342fd`) is derived from the accepted faultdiag fixture only by TCS without RunContinuationsAsynchronously + step63 secondary text + comments; `fixture-faultdiag/Reader.cs` (sha256 `92dd4a60…ac28a`) stays byte-identical for regressions. The product delta is only the host (`host/Program.cs`, sha256 `50d33338…c41fac`) mode `faultinline` on the separate inline host (plus a COMPLETED_FIXTURE guard on the inline gate call).
- INLINE-FAULT-1 evidence (judge from saved traces, no reruns needed): the single is_completed query observes the SAME real Task pending (`TASK_QUERY_COMPLETED completed=False status=WaitingForActivation`, the pending branch — not the completed fast path, where the fastcompleted control shows query completed with bridgeRegister=0/claim=0 and no continuation). Inside the still-active registration call (`BRIDGE_ENTER op=register_continuation`) the gate faults that same Task before ContinueWith (`REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False taskStatusBeforeGate=WaitingForActivation` -> `REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True taskStatusAfterGate=Faulted`, same handle/taskId/token on thread A), and the ExecuteSynchronously CLR continuation then runs inline on the registration thread strictly between gate-done and the `CONTINUATION_REGISTERED` mark (`continuationEnterSoFar=1`, `antecedentCompleted=True`, `CLR_CONTINUATION_ENTER antecedentStatus=Faulted` with osTid equal to thread A's osTid — asserted by the host (`CHECK_PASS inline continuation osTid=… expected same thread A=…`) and bound by the verifier against `THREAD_A_ENTER`/gate/stage4 osTids), calling the native C ABI trampoline with the opaque token and publishing stage1->stage4 (`outcome=1 acked=0 claim=0 resume_count=0 osTid=A`) before `CONTINUATION_REGISTERED` returns and before the genuine suspension returns (`HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0`, probe_before seq=1 on the same frame). That window plus osTid=A distinguishes inline from the completed fast path, from `before` (gate after ramp return on a pool thread: `HOST_FAULTING_GATE_BEFORE_ACK` markers, yield observed Pending/outcome=0 — both absent/excluded on the inline traces), and from another thread's callback arriving between registration marks (other-thread osTid would differ from A).
- INLINE-FAULT-2 evidence: the outcome is preserved with no claim or resume of the active frame until confirmed yield (`HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True outcome=1 acked=0 claim=0 resume_count=0`, faultExtracts=0/resultExtracts=0/bridgeFaultCode=0/bridgeIsFaulted=0 — no diagnostic extraction before ack, no frame re-entry, probe_after absent before ack). After the actual yield and its acknowledgement (`HOST_YIELD_ACK`->stage11->stage6 single synchronized claim origin=2) the same generated frame resumes exactly once on thread A (`CORO_PROBE_AFTER` same frame/token, afterTid=beforeTid=A=continuation osTid) and the native caller receives exactly one fault belonging to the original Task (`HOST_ACK_RETURN ack_result=-987654321 acked=1 outcome=1 claim=1`, `RESULT=OK mode=faultinline result=-987654321 faultKind=2 faultCode=31061 origin=2 inlineFault=1 inlineAlready=1 continuationResult=-2147483647`, faultExtracts=1, resultExtracts=0/bridgeResult=0 — not success (seed+35), not cancellation, not a secondary diagnostic fault, and no managed unwinding through the ABI). Diagnostic independence is shown, not assumed: the Message getter of the fixture with throwing Message is ACTUALLY read after ack on the resume thread A (exactly one `DIAG_MESSAGE_GETTER_ATTEMPT` printed from inside the getter, managed thread equal to `THREAD_A_ENTER`, ordered after `HOST_YIELD_ACK`/`CORO_PROBE_AFTER` and before `TASK_FAULT_EXTRACT`) and its throw is caught protected on the managed side (`messageDiag=caught-threw`, fallback `<message-getter-threw>`, second exception `System.InvalidOperationException`/`second-exception-from-Message-getter-step63-diag` recorded; code 31061 bound to the original `InteropProbe.BadMessageException` type). This distinguishes a protected executed Message read from an intentional decision not to read it — had the getter not been read, the attempt marker would be absent, no caught-threw claim could be made, and an unexecuted accessor is not credited. The faultbefore (Step 62 before-ordering, pool continuation), faultdiag (after, origin=1, stage5) and plain fault (31031, `messageDiag=ok`, no getter attempt) regressions on the same library show the orderings/branches are distinguishable.
- INLINE-FAULT-3 evidence: Task handle, token and frame remain valid through last use, including the active registration call (same handle/taskId/token carried by the pending query, the inline gate, the inline continuation/trampoline and the resume-segment extraction; the rooted GCHandle is released exactly once by the generated fault segment only after fault extraction — second host probe ret=0/Missing, releaseCount=1 — and diagnostic data is extracted before that release; the frame is not destroyed before the resume completes). The token remains valid through the inline publication inside registration until its release after the exactly-once child/parent destroys on loop owner A (tokenRelease=1/0); a live reprobe is refused (stage9, claim/resume_count stay 1, no second outcome) and retired-token entries are refused without dereference (stage10 x2, INT_MIN, retiredClaim=1 unchanged) — no repeated resume, concurrent destroy or retired-token use in the checked ordering. Full argv/cwd/exit/UTC, dotnet 10.0.401, gcc 11.4.0, pinned user-local LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH and target x86_64-pc-linux-gnu are preserved per run in `logs/`.
- NOT proven and not to be credited: migration on the fault path (the inline publication and ack-path resume on thread A are consequences of the ordering/claim protocol, not migration evidence; A-to-B acceptance remains with the Step 29 after-yield scenario and inline does not extend it); cancellation discrimination on this path; arbitrary diagnostic accessors (`StackTrace`/`ToString`/inner-exception reads — only the `Message` read is protected here); concurrent ABA/token-pointer reuse; new cleanup guarantees under forced GC; races of completion/cancellation/release/destroy; timings/measurements or a mixed synchronous prototype. Results are limited to the exercised scenario and environment (single loop-owner thread A performing registration+gate+continuation+ack, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14, gcc 11.4.0). Executor verification is verify63.py 183/183 PASS exit 0 over saved artifacts (runner first pass exit 0 failures=[]; adapt-script anchor asserts stopped before any candidate write; verifier first pass 181/183 was its own predicate-reject count expectation (18 vs actual 19) plus its own first-pass preservation check, preserved under `logs/first-failed/` and fixed verifier-only by fix_verify63.py count 18->19, candidate traces unchanged between verifier passes); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log and stale-pin disclosure (verified explicitly at packaging): the pending packet was built before `freeze_status63.py`/`copy_checkpoint_freeze63.py` were finalized, so their packet pins are stale (packet sha256 `122fb299…c70f07b` and `3a830cb3…4957`); their live hashes (sha256 `44d51520a8e2ff4c050200882fd84283a3571e9d4109b1f7672b96460d17c043` and `f08626f3e730ca945ca72c7b8a1478cd803e53e8d8545a9ce0319cf040ac00e0`) were re-verified at packaging by `make_ready63.py` from the live files, and their executed outputs are the attested freeze pair and the freeze log below — these bookkeeping scripts do not affect candidate behavior. The freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step63.log` sha256 `f158c3009898a576457321f9bd7f2546387fe5daeb85fb339d776fb6d2b990b9`, binds `source_sha256=ee7019193324e51ed74630a116caf9e99525b2542acadae89143838e8dde9154` with cp/cmp exit 0) and is therefore not a packet pin. All other 201 packet pins were verified live at packaging. This receipt's own builder `make_ready63.py` and its pin-check helper `check_pins63.py` are post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
