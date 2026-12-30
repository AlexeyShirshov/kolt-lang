# CHECK receipt — Step 60 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=60/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-60 freeze checkpoint pair (N=60/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 6ebfcfb8b3f0fee5cc30e93550ff1619fa4438b8ca5447dcdacf88c8adcc3c9b (identical on both copies, primary-computed)
- cmp exit 0; sizes 2915870/2915870; mtimes 2026-12-28 09:00:01 +0500 / 09:00:05 +0500.
- Git: ahead 29 (steps 31–59 local commits, not pushed); only status file modified-uncommitted; no step-60 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 6ebfcfb8…adcc3c9b, superseding 19521acf… pair.

Proceed with independent CHECK of the frozen step-60 candidate (teardown-wins ordering under forced GC: teardown closed the resume right first, forced GC completed inside the overlap, and the delivered callback was rejected without resume and without a second outcome; executor checks 352/352 as reported). No commit before acceptance; no push/PR without fresh approval.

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

## PLAN Step 60 boundary (complete, verbatim)

# PLAN — открыть шаг 60: teardown выигрывает при перекрытии callback и forced GC

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 59 закрыт (`N=59/r=1/n=2/3`), чистый HEAD `4d27e92b15f1a932bd9c0fc2305a406193eaf0d5`. Принят только порядок, где выигрывает callback; в нём release handle подтверждён после возврата trampoline и окончания teardown. Шаг 36 проверил обратный исход без forced GC, а шаг 35 — GC до completion. Ни один из них не подтверждает обратный исход **при перекрытии с forced GC**. Ограничение поиска разведчика не отменяет принятый CHECK.

## Результат и приёмка шага 60

**Один воспроизводимый сценарий после подтверждённого yield:** реальный CLR continuation и teardown одной Kolt-операции перекрываются, внутри этого интервала фактически проходит forced managed GC, а teardown первым закрывает право на resume. Callback безопасно отклоняется; закрытая корутина не возобновляется.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-GC-TEARDOWN-WINS-1` — из `105-P4`, `105-E2`, `105-D2` | Для фактического Kolt `await` зарегистрированный CLR continuation и teardown одной операции входят в протокол с наблюдаемым перекрытием попыток на разных OS-потоках. Принудительная managed GC фактически завершается внутри этого перекрытия. | Записанные при исполнении yield, идентичность Task, token и frame, границы обеих попыток и факт завершения GC отличают этот случай от `GC → callback` или `teardown завершён → callback`. Одновременное исполнение внутренних инструкций не требуется. |
| `105-GC-TEARDOWN-WINS-2` — из `105-M2`, `105-P4`, `105-D2`, `105-E2` | Teardown закрывает право на resume раньше callback. Callback отклоняется до доступа к закрытому состоянию: нет resume, повторного destroy или второго терминального исхода. У операции один документированный исход закрытия. | Связанные события решения о владении, фактической доставки callback, отказа и закрытия отличают безопасный отказ от отсутствия callback, таймаута или обращения к retired state. |
| `105-GC-TEARDOWN-WINS-3` — из `105-P3..4`, `105-E2`, `105-D2` | Frame, rooted handles и данные, нужные для безопасной обработки callback, действительны до последнего использования соответствующим участником. Приобретённые ресурсы освобождаются ровно один раз; окончание обеих попыток и cleanup наблюдаются до выхода процесса. Время жизни данных для отклонения callback отделено от времени жизни уничтоженной frame. | Фиксация последнего доступа, выхода участников и освобождения позволяет проверить порядок для каждого ресурса. Нельзя выводить его из одного сигнала teardown или автоматически переносить порядок release из callback-wins. |

DO выбирает безопасный протокол и управление порядком, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Шаг проверяет защищённый путь, не воспроизведение обращения к освобождённой памяти. Для живых операций сохраняются прямой CLR → native resume и loop affinity.

**Не засчитывать** конкурентный ABA, общую потокобезопасность реестра, произвольные GC-порядки или новую миграцию. Приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield. Все исходные требования #105 сохраняются; **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=59 → N=60` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 60 с `pdca-dotnet`.**

Originals bound unchanged at packaging (exact hashes re-verified by make_ready60.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb.

## Cycle brief

mode: candidate

- Packet kind: Step 60 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 4d27e92b15f1a932bd9c0fc2305a406193eaf0d5.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 60): .pdca/issue-104-105/rv1/step60/.
- Counters (from status): N=60, r=1, n=1/3; contract rv1. Step 59 closed N=59/r=1/n=2/3 @4d27e92b15f1a932bd9c0fc2305a406193eaf0d5 preserved (accepted GC-overlap in the callback-wins variant only — forced Gen2 GC inside overlap, single resume 42/35, rooted handle released exactly once only after trampoline return AND teardown join via deferred release, defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end refuted for n=2 and closed; Step 36 confirmed the reverse outcome without forced GC and Step 35 GC before completion — neither confirms the reverse outcome under forced GC; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 59 writer ses_d454d272cffe5ZBglPmRfVZfKQ idle/manual, no live handles. Step 60 opened by fresh sole writer ses_d45372638ffeua5EXxavpFSQyJ against primary-attested boundary pair sha256 19521acf9aadb45aa35f4be5cdda2fdc1c5ed0883c80c184b4e59da5e49fa45e (cmp exit 0, 2888018/2888018; mtimes 2026-12-28 08:53:41 +0500 / 08:53:44 +0500; superseding 7b64a60d pair). Defect history for Step 60: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §5 and logs/first-failed/ (verifier first pass 351/352, sole failure its own first-pass preservation check; snapshot preserved, no verifier fixes needed, candidate unchanged); campaign history preserved (accepted GC-overlap callback-wins Step 59, ownership Step 36, gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 36 pins).
- Form/scope: pdca-incremental campaign, Step 60 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible scenario after confirmed yield: the real CLR continuation and teardown of one Kolt operation overlap, a forced managed GC actually completes inside this interval, and teardown first closes the resume right; the callback is safely rejected and the closed coroutine does not resume (105-GC-TEARDOWN-WINS-1..3): for actual Kolt await the registered CLR continuation and teardown enter one operation protocol with observable overlap of attempts on different OS threads; forced managed GC actually completes inside this overlap; runtime events link yield, Task/token/frame identity, both attempt boundaries and completed GC, distinguishing this from GC-then-callback or teardown-completed-then-callback, without requiring simultaneous internal execution; teardown closes the resume right before the callback, the callback is rejected before access to closed state with no resume, repeated destroy or second terminal outcome and one documented closure outcome; linked ownership-decision, actual callback-delivery, refusal and closure events distinguish safe refusal from absent callback, timeout or retired-state access; frame, rooted handles and data needed for safe callback handling remain valid through each participant last use, acquired resources are released exactly once, ending of both attempts and cleanup are observed before process exit, the lifetime of data needed to reject the callback is kept separate from the destroyed frame lifetime and no resource order is inferred from one teardown signal or transferred automatically from the callback-wins order; the protected path is checked, not freed-memory access; direct CLR-to-native resume and loop affinity are preserved for live operations. Credited only for this scenario: no claim for concurrent ABA, general registry thread safety, arbitrary GC orderings, simultaneous resume/destroy execution, GC-before-close placement, new migration, general GC stress, immediate Task-object collection, measurements/mixed prototype; A-to-B acceptance remains with the Step 29 after-yield scenario. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-TEARDOWN-WINS-1 from 105-P4/105-E2/105-D2; 105-GC-TEARDOWN-WINS-2 from 105-M2/105-P4/105-D2/105-E2; 105-GC-TEARDOWN-WINS-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 36/59: compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b identical); generated @kolt_resume_token still FIRST calls the ownership gate before any token dereference, single cmpxchg claim point and cancel/fault/success branches retained. Host `host/Program.cs` sha256 b3d64666569a18d27d992dc4110ea8c10d8c4335b020c746d085875a48884831 (derived from the accepted Step 59 n=2 host by adapt_host60.py) adds only: mode gc-own-teardown, one forced-GC block by loop-owner A after the teardown close win and before destroys, the _ownTeardownReturned flag in the teardown-wins branch, the OWN_CALLBACK_GC_OBSERVED delivery line, and RESULT gc fields. No new .NET API: GC.Collect(2, GCCollectionMode.Forced, true, true)/WaitForPendingFinalizers/CollectionCount/GetTotalMemory/AllocateGcGarbage are reused verbatim from the accepted Step 35/59 hosts (semantics reconfirmed via Context7 before coding; codegraph consulted first for production C# symbols, .pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending; HOST_OWN_BEGIN binds same handle=1/taskId=1/token/child/parent/Task-object with WaitingForActivation, ownershipState=0, liveRoots=1, continuationEnter=0, bridge release/result 0, intendedWinner=teardown; teardown attempt thread ENTERS (OWN_TEARDOWN_ATTEMPT_ENTER, distinct OS tid) before A completes the SAME Task; exactly one actual CLR_CONTINUATION_ENTER on a distinct pool tid (A alive) with antecedentStatus=RanToCompletion and antecedentTaskObjectId equal to the snapshot; OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True on the continuation tid. (3) GC-teardown interval (seed7 exit 0 result=none_closed; seed0 exit 0 result=none_closed): teardown close wins OPEN->TEARDOWN_CLOSED (OWNERSHIP_TEARDOWN_WON seq=1 ret=1 on the teardown tid, OWN_TEARDOWN_CLOSE_RETURNED callbackEnteredSignaled=True ownershipState=2); loop-owner A then observes HOST_GCTEARDOWN_OBSERVED (teardownWonSignaled=True closeRet=1 teardownReturned=0 teardownAlive=True ownershipState=2 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True releaseCount=0 claim=0 resumeCount=0 tokenDone=0 childDone=0 parentDone=0 tokenChildSame=True bridgeRelease=0 bridgeResult=0, same Task/token/child/parent, pairwise distinct OS tids), allocates 8388608 bytes unreachable garbage, reads CollectionCount before the collect, and runs exactly one forced blocking compacting gen2 GC.Collect + WaitForPendingFinalizers: HOST_GCTEARDOWN_COLLECT_RETURNED shows gen2Delta=1 (0->1, matching RESULT gc fields, memory fell) with the same retention snapshot (ownershipState=2, teardownReturned=0, continuationAfter=0, claim=0, frames not done, roots live, bridgeRelease/Result still 0); HOST_GCTEARDOWN_CONFIRMED; only then A destroys/releases exactly once (HOST_OWN_DESTROY_CHILD/PARENT, HOST_OWN_TOKEN_RELEASE first=1 retiredClaimAtTeardown=0, HOST_OWN_HANDLE_RELEASE first=1 liveRoots=0, HOST_OWN_TEARDOWN_COMPLETE ownershipState=2) and releases the callback: OWN_CALLBACK_ATTEMPT_RELEASED teardownCompleteSignaled=True -> OWN_CALLBACK_GC_OBSERVED gcCompleted=1 gcGen2Delta bound on the callback thread before the trampoline -> OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 -> RESUME_TRACE stage=12 -> trampoline_result=-2147483648; teardown attempt returns and joins (HOST_GCTEARDOWN_OUTCOME binds gc fields, teardownJoined=True, closeRet=1, ownershipState=2, destroys=2) BEFORE exit. No acquire/stage1/stage6/probe-after/extraction events; no second outcome (single documented closure outcome result=none_closed). This distinguishes the interval from GC-then-callback (collection after callback-enter and close-win seq=1, strictly before callback delivery/refusal seq=2), teardown-completed-then-callback (teardownReturned=0/alive during both snapshots; attempt return and join only after destroys), GC before the callback entered (continuationEnter=1 and callbackEnteredSignaled=True at close), and two sequential attempts (attempt intervals overlap, bridge seq won1<refused2). (4) Per-resource lifetimes (105-GC-TEARDOWN-WINS-3): frame last dereference is the GC retention snapshots (tokenChildSame/childDone/parentDone) before exactly-once destroys on A; token allocation last dereferenced in the GC snapshots and the retire-snapshot inside tokenRelease, after which only pointer-value bridge queries (ownershipState/retiredClaim) are used; the TEARDOWN_CLOSED control record and retired registry persist by pointer value separately from the freed token/frames (state=2 observed after token release, at teardown complete, after refusal, and in RESULT); the rooted handle is released exactly once by A after its last table uses in the GC snapshots and the refusal path needs no handle callbacks (bridge release/result/cancel counts 0), while the managed Task object remains separately rooted by host statics for identity checks — no order is inferred from the single teardown-complete signal and the callback-wins deferred release order is not transferred (predicate requires TASK_RELEASE_CALLBACK_DEFERRED/HOST_GCOVERLAP_HANDLE_RELEASE absent in gc-teardown traces). (5) Controls earn no gc-teardown-wins credit: retained own-teardown/own-resume Step 36, gc-own-resume Step 59, gc Step 35, late Step 34, sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same library; fastcompleted claim=0; obtain Task-only. (6) Same-executable receipt: own_predicate60.py sha256 2a256fb9539e14c0b2ea30386248abd1e6209bfd782b86700c3d5d933196d480 accepts gc-own-teardown traces only under mode=gc-own-teardown with the full own-teardown refusal evidence PLUS exactly-once HOST_GCTEARDOWN_OBSERVED/GARBAGE_ALLOCATED/FORCING/COLLECT_RETURNED/CONFIRMED/OUTCOME and OWN_CALLBACK_GC_OBSERVED, a gen2 CollectionCount rise between the two teardown-wins snapshots with retention at both (ownershipState=2, claim=0), and causal order WON < COLLECT_RETURNED < DESTROY < CALLBACK_RELEASED < GC_OBSERVED < REFUSED; own-teardown/gc-own-resume/gc/after traces rejected under gc-own-teardown and gc-own-teardown traces rejected under own-teardown/gc-own-resume (17 accept / 33 reject in logs/regression-own-summary.log sha256 5c135ef0cbf2e9426c561924f32e958d79187942f55464a71a51cc58420132df). (7) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-36/59 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first and only pass exit 0 failures=[] (runner60-stdout.log sha256 6be10dee9008b38c7c1799e5c5d903bdb785a8b061bcb9be50c006f80bbcd768; runner sha256 bfbf78c65f41e6238f04f18f4866c17c9c78c841df5b61f90f2dd5e9a52fcdfa); verifier first pass 351/352 — sole failure first-verifier-pass-preserved (snapshot did not exist before that pass), snapshot logs/first-failed/verify-step60-firstpass.log sha256 adbfe3b72a397ae1bae1fbaf338c157969f73da8c90842417be32648f2873efd, no verifier fixes needed and candidate (host/compiler/bridge/IR/logs) unchanged; final verify 352/352 PASS (logs/verify-step60.log sha256 1fbe2932ec10b29fe7c37ed5b54de3a37cb23d92f8d82400d7bc422aa5ac4168; verifier sha256 dd73863f464f3209813ac9f94a35d373d286d2fd51f425bea630f9e4fa5c8fa4), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d45372638ffeua5EXxavpFSQyJ. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - adapt_compat60.py sha256=96c20d981891a78e00482ed581693eac00e16362a2cb91b916a30d3e7bca0359
  - adapt_host60.py sha256=d0f8f32302fce988495ffc25c97dbd4c15f7bf432fae0c70ae3e1f908bb2fafc
  - adapt_predicate60.py sha256=10fb35eb20bdd18b19e2f7161cf552e3da6a2e731de693ece3382ee5542f5701
  - adapt_runner60.py sha256=628340dff8d5b18ad76aa0fbd93547c969f3ebc397fb8acaf32c6b03587ed67d
  - adapt_verify60.py sha256=e38ae209e9122d0aa9c90970e20ee3a0dc3f0fe114169dbb21300e3e0c0b4349
  - bridge/bridge.c sha256=b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  - build/host-int-v1.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/host-int-v2.c sha256=f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce
  - build/int-v1-lowered.ll sha256=cb0d123ccce67fa90f865dd6089fcbe74fd8b810f9af2d606da5151141706ede
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=fd6994a414d2c868a04034d03e1f854ab9fc33068d6360023d154ba834568cb2
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libownawait.so sha256=6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=bf9edeab6ad187a7140157ee6f4ef8eb3c8e28d890ec4ddefcc37133491b483e
  - build/migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - build/migrationawait.o sha256=a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9
  - build/native-int-v1 sha256=83e828f3d33cb71d105fcf5b41b955727f2fbb3931b0dde326b3896043522631
  - build/native-int-v2 sha256=a7442432bb12b65fcd8c4e954fb0b23ec0370f9a7f7e1ba19bc4ff324b05d7b3
  - build/ownawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build_packet60.py sha256=be5e0e3c1eb97a1e4f4263bfc3b3859786840a34a6a818ff68d7bee54e707360
  - collect_compat60.py sha256=8ff7ea93d96a8fd790d10fe16d4dd65af81f0f072f03204cbaa1dbd6be005df8
  - compiler/kolt_own_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - copy_checkpoint_freeze60.py sha256=d75724df61ebcd337e09ccdc0997df46a6e0c727a3b3119196c1ccc48519344b
  - do-report-step60.md sha256=fc140f197981fc8103319853b831cce43b17f6058117d7f6ef5ce990d8d3a284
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
  - freeze_status60.py sha256=2e0ade189bd3909fcf88e0cf505239def8c7adf09426b28a0606b53e7b46ec2f
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host-race/RaceHost.csproj sha256=9f8b4ca1e80a40bc13e28076570c7da800aaf122d86d45733f325bfc971a384e
  - host/Program.cs sha256=b3d64666569a18d27d992dc4110ea8c10d8c4335b020c746d085875a48884831
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step60Inspector.csproj sha256=36c1022ebd224f2d9cba66773ba4965cc485e23cba8f7ac01b563fb2b74c0751
  - logs/artifact-manifest.log sha256=ff3cd61f22c4f431e01c843dbcf762493bc17d3a37a9f19396c14203578d8d60
  - logs/build-fixture-cancel.log sha256=0a294feb625197d615efb71298fcd03eb33adac357996fc1d2d66e9a9879f49e
  - logs/build-fixture-completed.log sha256=8d1bf3ec75232aa8308fb3f6bf52f77f9d28d09fe532d74f31cc2afb781bb63f
  - logs/build-fixture-fault.log sha256=e72ef5aff01d3aba1b4a237d845a39d27742d5608101dc44d7fd2fb8aae21e9b
  - logs/build-fixture-pending.log sha256=2c7b351aa14acfd2c5f82dc29a3a48424c770b6fb30b43e7a058b2d57a0608b7
  - logs/build-fixture-race.log sha256=2a7b40c484862a8c53e1a8e82f76b9af0019fe0439f383569d95fda4174591ff
  - logs/build-host-cancel.log sha256=ce72f6f73e6099521cb71f92335bb73f0f7722983ad0a71e65bbf4fc36f5cdb8
  - logs/build-host-completed.log sha256=1788c55774eb7e2ca11a919d7f1f06a1251ea42b187d21ced6e97588e1ff4b20
  - logs/build-host-fault.log sha256=25f46747da9ec49f659ccfc07cb4886a3bdab2a159f930e14d3e72db93b9d04f
  - logs/build-host-race.log sha256=5335a2d7471ef960b2465ac7d47bcba1400d148b81150c01976a3cfdae5149ac
  - logs/build-inspector.log sha256=d6954b9a1a89fdec12a9ae4508a912468df9b8b72e38ea26e678cebfdac02e90
  - logs/compat-step60.log sha256=f26f3576ffa7b5b46391181d834c9312fe90832267e803d483d031397698e320
  - logs/compile-int-v1.log sha256=e0b97b9772402cb31821983d239235684085e6f8340455af0a1c1ed58d0266ab
  - logs/compile-int-v2.log sha256=a068edae5a8ac0fddff35804af60a86747409dc3e89cde38fff5de8ea97b48d0
  - logs/compile-migrationawait.log sha256=e4f5fe50229367a3e36ee25eaec67835001465469b27e74f34746ca88923a6c0
  - logs/compile-no-metadata.log sha256=c2765274fd80be08adf174d838a0c07dc389dc41494b54b2cc5950e64932581f
  - logs/compile-sens-call.log sha256=2f2f4296d5a2706c0be539c9eefac42fcaef13f89e183fc179f9f5b40604f9e3
  - logs/compile-sens-nocall.log sha256=b13aa130e2f1695a1cba22894f27b3e6cf45641968071c38380118198725d6a0
  - logs/compile-tampered-metadata.log sha256=8a08faf645dc9beedc73cb0f68bbba8923c300892af4bd246bff31abe99dfe55
  - logs/compile-u-await-in-return.log sha256=71e325c67c01ed66646e316c1ded29043ee57729730c3e0d58f032b2304d0713
  - logs/compile-u-await-non-task.log sha256=1eec57649c0b364537c0e1c3b16f9e4e6203d32b7086f3f8240ec2887437a9dc
  - logs/compile-u-other-member.log sha256=0eb0c984a2a4d88c204366ee811e9f7fa0c5f89c1d46abd7aab734d5010ec17b
  - logs/compile-u-suspend.log sha256=80c2c9129b5f02c3b5b5966bb11abbad41daa36ebdccb52cbae0e97f18a95763
  - logs/compile-u-suspending-call.log sha256=550e536717e93896fb3153d2893d16a1c4850bfd4c5424c8f491121d568fee62
  - logs/compile-u-task-as-int.log sha256=3cee954c188ac2553409a22d84cdb68d3569ef793cdd36a02006aff37e24f852
  - logs/compile-u-two-awaits.log sha256=67d7f5911b36217930d475419b16e2fc68a2a81eaafe12c26f43b6dfe2f223ef
  - logs/compile-u-unknown-call.log sha256=51d07e32a62550142516b7280e65e510ada60c92e8c61c6e660b48afd14aa95b
  - logs/env-dotnet-version.log sha256=73dc53f8ee7874cc761eda332542145777092f4f9d4e8bbf9e6c1c385984442e
  - logs/env-gcc-version.log sha256=7a1058af1b2923a94ad373214a7ff815528a4219a0409f82e87b90a9ff2af6d7
  - logs/env-git-branch.log sha256=070a38a83d224e7d37aeba4412468f568e138e7d5a18fe787f87a1fcc610c3fe
  - logs/env-git-head.log sha256=470f61c60fe39a909ad49a24ec6e4f03b0ee05a0478bdbc57ef507899a456544
  - logs/env-git-status.log sha256=7413d83f7883b71123d1e3530fa0270cc82e46a3d2e856ae25a71ae85addb356
  - logs/env-git-toplevel.log sha256=0ff6915b882ebd92d292eda9d6641b434b3d0bf9d4c139d78fd98cd789d12b95
  - logs/env-llc-version.log sha256=015606750b4ea8ad9c6dc034a66fd74edba8a7d243c2bce362ef331a274fd713
  - logs/env-llvm-config-version.log sha256=795c89e3540093949af1479161a36a22d27b97b29a6366c86476264d54fb8970
  - logs/env-opt-version.log sha256=7c5540f31ffc9dc67f309d2de7b884c2de6260d47855748fac349f59e52668d1
  - logs/env-python-version.log sha256=1d8758aba8c69be359d3b1808398a9dae4276d9854f01d2e79548f31edddd455
  - logs/env-tool-identity.log sha256=f0a4a67e9067443d9489a4b17446b6135edbb1dacb7f15633cbffa2ecd7c84ed
  - logs/first-failed/verify-step60-firstpass.log sha256=adbfe3b72a397ae1bae1fbaf338c157969f73da8c90842417be32648f2873efd
  - logs/int-summary.log sha256=18d19aa70a993cb11448cb98282f50c28b101f1d9f25197dad779cb343472e1d
  - logs/link-int-v1.log sha256=7271fb54f7de167c6a7da4f308d075d54562acc26649e6d16908365f41e6cd61
  - logs/link-int-v2.log sha256=45348014f08e915a303fc0b4a45a0795b092b36de2b25fc66013a442a428015e
  - logs/link-migrationawait.log sha256=5e4d7fb5d546372f961bbca58834ab1d5956b3adb2a9a3a16d567dcb5243d8bf
  - logs/link-sens-call.log sha256=a5da9d86fa517b0a744cc6d3c51ae75477f55aeafcac27a2227d4e394b2780db
  - logs/link-sens-nocall.log sha256=60f22a9ce2bbff4a92dad5410a043918e86d2b6f0071fe221a529227c8a090b1
  - logs/llc-int-v1.log sha256=bf020a44b4b63d115dcff638f2983e0ae31cc9547ce155d88de2c07af64f9292
  - logs/llc-int-v2.log sha256=60f68232b4a83df9c91413c44ad5a0452163e1132bf95ce5b05da89ed2a10b34
  - logs/llc-migrationawait.log sha256=19264d9167cfc3e8c56da866ad534398e288bc622227602dc048e30a36603617
  - logs/llc-sens-call.log sha256=14414c235e4e35fb451b3820a2028be16ca12439c4f29410e954e82c9dd0fe09
  - logs/llc-sens-nocall.log sha256=88b8db47a1411c9608bd843ec2423f42dcbc1bedee2ce582934bf66b9e805652
  - logs/metadata-blob-compare.log sha256=360889c5243c85fd2da73d0f0eb6bafc2f95763f48fc470deeaa06f85f958ee7
  - logs/metadata-inspector-cancel.log sha256=b10948d56620b9d9d66583d8f1260869ab68200ae193743833fc191794a64ab1
  - logs/metadata-inspector-completed.log sha256=7453465e99932ba6b7a05393d331c5a819b8310ec129b30734f39c719d5e781d
  - logs/metadata-inspector-fault.log sha256=db407a82171b7c8af05fa2e06057c6598d2ab282587c3267e9eba0007a948ee8
  - logs/metadata-inspector-pending.log sha256=b218781e54539cbf381e292298bbc1126f764748afc0619b16e22e5e9dc2bc33
  - logs/metadata-inspector-race.log sha256=4981cb89e3c1b8b1c07d73e73a7a903b29af230ebc6e20ba852566a476842cc4
  - logs/metadata-inspector-step24.log sha256=6d972e720284abd0f28f4238973aee22f8f33915e46f736230ffc6ddea0fdfe8
  - logs/nm-int-v1.log sha256=783558ae5d6276ff514ccbffb63aa75bf224a015488c7d6ebab3cfb579967e37
  - logs/nm-int-v2.log sha256=7c85bc97e44dd991b571d839174a0c71042e4abb67e51ab0cc402d339a099655
  - logs/nm-lib-migrationawait.log sha256=5a5b1cb281a2edf203e173c3474bf40c2927f7b762f33819bf36ee353a3a6a93
  - logs/nm-lib-sens-call.log sha256=96fbea87abb0bb447cb9e659f2aca27c66c5093742d571cdd4880aff576cd339
  - logs/nm-lib-sens-nocall.log sha256=6a0c20061b906f17ab17fca35db1cc64a399573483d4703889c33fcbb1280e3d
  - logs/nm-migrationawait.log sha256=e0f8d30f64b2ef23801d09e6b75889681c83fa3d53d5e66d02a6d75dda0898db
  - logs/nm-sens-call.log sha256=139c44d3c81e1fcb1f72de704164d57aace91a7a35320857e6136cdf3158a571
  - logs/nm-sens-nocall.log sha256=4ea5e46214d1628a8f3ca56f42c800352601f792e76d867ec8a027b365526e04
  - logs/objdump-migrationawait.log sha256=ef0ef674a324109d250acc30614988227c9098c0ac25242587ccb42be71870a7
  - logs/objdump-sens-call.log sha256=b9cef329b2598e55f077b46f5b9d9ed58ddfd82c0d0bdd2d54acdc580bc84141
  - logs/objdump-sens-nocall.log sha256=fa9ce03d2a65bf2761b728f26e7a192502ce0bbb1d28f19d5ee25f1b46d41b9c
  - logs/opt-lower-int-v1.log sha256=945ea91d19ff79fde4a5e5389732bd7aaf924d7f4c867b0fef745ef785622cd5
  - logs/opt-lower-int-v2.log sha256=d07e6f248b8b9491efc6fcd235696b830eb7745a7272d19e29a1dbb175e8bf29
  - logs/opt-lower-migrationawait.log sha256=4e3ff14b72eeae73f5ff4539ab4fe823db8739b8f4cd9da01859f76a759b1977
  - logs/opt-lower-sens-call.log sha256=d5e619f72364917dbccd8863969c9a9c045350cc9aeebc766420825755c598f5
  - logs/opt-lower-sens-nocall.log sha256=a28d5fd8388378c256e968dfac48652038ac1c54c55545a297fcc0f82eaa0c7f
  - logs/opt-verify-int-v1.log sha256=ce3a231394442bf3b38da6daf39ce40fa8eab08dc781cae792a7890cd1f6e039
  - logs/opt-verify-int-v2.log sha256=715c43eff8571f25661be673039cde347ac1fe9a6cbf0dbfbad8059cb79d7d62
  - logs/opt-verify-migrationawait-lowered.log sha256=232221221c78a0f161945a3026b773799f7ad59069fab291c216170fba88a2c8
  - logs/opt-verify-migrationawait-pre.log sha256=5435ba97440aec38a2366ae682f9cf534906008d150ad1dc74dede1cc8ab954b
  - logs/opt-verify-sens-call-lowered.log sha256=736c527a6b01434c39f402fdf325cd7b5b4db1d0a1c75a4567f9cbf74d578c16
  - logs/opt-verify-sens-call-pre.log sha256=2afba3ed1dd3ae987542327cef508e240f94cbdc9dba80242cb219e76855cbac
  - logs/opt-verify-sens-nocall-lowered.log sha256=124da40ffc7b335e017d0c339199ffd998ebddabb2d4406c6d0ece7480f1906f
  - logs/opt-verify-sens-nocall-pre.log sha256=d27b3ff901b1dbbf43c2e551e8e2214f6f1b2e0fb96885f4135f1ff18164cfd9
  - logs/own-summary.log sha256=54b513fa97b96e5cd9688d9779fc746c194c2fcd2f801da11cd66f7b04ccdd3b
  - logs/regression-after-on-gc.log sha256=b46cec808d1058c5cbaba7d2ec1e90220a1d6d164b1f397eca8761d64786e7cf
  - logs/regression-after-on-late.log sha256=eb582de981ec154d87b1ee9222e9d24461f8dd007ef9281b1eee3b7cee6207d7
  - logs/regression-after-on-own-teardown.log sha256=5fc0821ea84d976010dacae993a0f255d7c4b91f30d0ec7ee33a6831077f846e
  - logs/regression-after-seed7.log sha256=ccd1caa2b34d835c557596661a2f392fc177ff0ecc447a0b1f3941fe3e626f61
  - logs/regression-cancel-on-fastcompleted.log sha256=5ba7072149253dee592544223f50bdd2c055a76b1cfe220ae7c95857573934d9
  - logs/regression-cancel-on-gc.log sha256=56411b8f98b167a87fcb5ab2e3423ded162117c8593466e28f1c5d4ac71d1195
  - logs/regression-cancel-on-late.log sha256=626d0cc20a205f0dd17fa068511f752ff8679992a62f9e358becc0c5f97a0137
  - logs/regression-cancel-seed7.log sha256=5ee370f69ee5d4ed087ada8265e64c7b9cd4926ea5930caf4d88ccc84f93cea6
  - logs/regression-fault-on-gc.log sha256=5619760afb4c1466808bea3c05654a945b80213bf4d7d9335cf0bbf9b5ba93a7
  - logs/regression-fault-on-late.log sha256=be20b1a7ce4e7666e7b42bceb34f6061def89ecdbf2f92716ecf8426723828d0
  - logs/regression-faultreg-seed7.log sha256=ab8c5d9acc2d00d06f40d6932336c979a38446d98a7fd25f8ec0f7bf3b1023eb
  - logs/regression-gc-on-after.log sha256=bda4a784aff352d441578072543ced8c4cc337bed129de1af806b1d7db18abef
  - logs/regression-gc-on-gc-own-resume.log sha256=66f4d84071a8af1ea62dff2f7a98709a91f29d66b66c024b43563a079d94e992
  - logs/regression-gc-on-own-resume.log sha256=0550d70774b4fba3dbc2e4efc348ec43a7eef25c42025456174251b1c8f05a23
  - logs/regression-gc-own-resume-on-after.log sha256=afb7af13124195aa8e7b07434f2bfa213359171503d9a74f1cbb81207e044424
  - logs/regression-gc-own-resume-on-gc-own-teardown.log sha256=73116cc9673780b47913c44526cdc9f40afbad44fac32cbf482d4d343c83804e
  - logs/regression-gc-own-resume-on-gc.log sha256=949bcbe5e085cba5a39fdd25432e08d42eaf6158152b8de82722b62e476058f7
  - logs/regression-gc-own-resume-on-own-resume.log sha256=dcccdc3455bc7156f584ae5ea6358bc683002fc16acbfdbb9dc62ed0e7d2caf1
  - logs/regression-gc-own-resume-on-own-teardown.log sha256=b87c6b91a8c6f87e7b67fe0d4a2deb1300fb010d977c37c44950864d21f22787
  - logs/regression-gc-own-resume-seed0.log sha256=158ff2d1cfb93140b1f7abe21436d57d562489cc2c1bfc2919c531e4d5ad742b
  - logs/regression-gc-own-resume-seed7.log sha256=6865b547367960c19251f010911ef736c11e1d2ffe48375bf40a3916906169e5
  - logs/regression-gc-own-teardown-on-after.log sha256=161a0716749577d7f7074e845f1bff20d3e2119450ad864876fbfd3a4d9d4e4a
  - logs/regression-gc-own-teardown-on-gc-own-resume.log sha256=adf4e1308d319090b14b1521254fdc4654ba4ad12a14dfeb87b738ffb0a96f88
  - logs/regression-gc-own-teardown-on-gc.log sha256=6beda0c3260660a6ed534996a44bd80cb831c6f01077ae7bce74adee80a33fdd
  - logs/regression-gc-own-teardown-on-own-teardown.log sha256=9b0d57d7eccfc9302d65da2979fac93789d26599c00180939fed08146213453f
  - logs/regression-gc-own-teardown-seed0.log sha256=fc7efa42edd404ba81bda648be4c205bce535c5781bdbecf4c4c2400e8fc375e
  - logs/regression-gc-own-teardown-seed7.log sha256=3d272b5d8748415d1924b60ea36fbe2c732e4f39f5f7ce1241306039a0712c89
  - logs/regression-gc-seed0.log sha256=32d1846745848269171019f1ac45449e9ddfc9a780a9d05cde0a6efceb44d397
  - logs/regression-gc-seed7.log sha256=411216b6d5464d8bb87c47b71abd10b838740230a99b0673884f7b3f7a5a40f6
  - logs/regression-late-on-after.log sha256=8aecd1e94146733b825b6d97df039999ea4e0cdc1430ebf0787818528475c6c7
  - logs/regression-late-on-cancel.log sha256=5065cead84c7d9b0b16c492bae8e292893b3a59b9e989635f97eb618f42dadc1
  - logs/regression-late-on-gc.log sha256=47f201d2b6b472e70711bfb06804ef1eb38f465c90ec9adb56a8d4732265d10d
  - logs/regression-late-on-own-teardown.log sha256=a39cc802539ad2c0991d83fe3aed161ea979663a5d678d6d6f05d92dae921500
  - logs/regression-late-on-race-success.log sha256=8286d6ae3f99b086234bdac0ff5eeca857077ae2663dce261b2f4972be8a24b4
  - logs/regression-late-seed0.log sha256=18fb6d39e2c7c5a9eeebf275bd7cdd330564b7962301e996d6ee846c184c910c
  - logs/regression-late-seed7.log sha256=da59f45541c24234912f1e0bb6fc7c7dafe66838c25cfd597a2c3fd7fb918908
  - logs/regression-own-resume-on-gc-own-resume.log sha256=50c3fc5c5ca5dab6fe6e84df91e2037d8e351536a06ddd472ea0c6d8623e8576
  - logs/regression-own-resume-on-gc.log sha256=0f6ada9ffdf36328d2360b63b943cafccf45b63dc9983b46d445bf044862a625
  - logs/regression-own-resume-on-own-teardown.log sha256=3b06981ba7b1883307bb532a9e60af21b4d5c84a3c1e20d6f1e80e9bcbf0f657
  - logs/regression-own-resume-seed0.log sha256=90a09e1af26a59dd5c2c2dc7296208a3c6efbf0261193306c652c362d4a43cdc
  - logs/regression-own-resume-seed7.log sha256=a1ae31d6b4af4f74656eca648c6b0995b669756e6f4f4b9fe5c65298bc63d32c
  - logs/regression-own-summary.log sha256=5c135ef0cbf2e9426c561924f32e958d79187942f55464a71a51cc58420132df
  - logs/regression-own-teardown-on-after.log sha256=11c50271441f0b7580d56f50ef1e29da00fd015d06802eb446a422551eefddc9
  - logs/regression-own-teardown-on-gc-own-teardown.log sha256=cd20ec9249572720ec602e249267b43610e8bc4ddb08c6bd543592653e733833
  - logs/regression-own-teardown-on-late.log sha256=594ca751818bab0883a1b9effea2d077d749f4d5b52601922b8a78855d2e6cba
  - logs/regression-own-teardown-on-own-resume.log sha256=71fc5cbb9bf7be1dd938092d6ae7cd9a81389c9ffb61bf49e203766ad1f868ed
  - logs/regression-own-teardown-seed0.log sha256=728c97073ab6201648b48977967a89da5e3620a24ade6b2aad10c60b85827689
  - logs/regression-own-teardown-seed7.log sha256=2704d22bd995d604cc16ba00e2ba5d450e294e3290cd50372c0780e4922a87e3
  - logs/regression-race-cancel-seed7.log sha256=394126e1284b47c9efce92c1fb861a4fad8a626e533d74d907ff61416d112766
  - logs/regression-race-success-on-late.log sha256=28312e390da9debe42211918e78393b5b353385e4078fcbd4c3738157f1c3ed9
  - logs/regression-race-success-seed7.log sha256=7fef561f470f0bf0f1cf9233fbfbdc2df56aa51acd8c4a7de565efabaaf159ba
  - logs/run-after-seed0.log sha256=7c2b52c6bc556712ac99dab05ef0e7a46a8420beeb51b9cd68af7ebd18b896e7
  - logs/run-after-seed7.log sha256=abf350b8e95ddbd16ad5dcf2ba0bee3c5eac40d51c6da22f35eda7d5c893cb7d
  - logs/run-cancel-seed0.log sha256=d47f0f3b34e31aa1e554aaa53ea020e44b1197181c48632dd989822f25492b19
  - logs/run-cancel-seed7.log sha256=2365b7401a15b61d7d64f013e32e22e5ae6a4b5461f1500ed3232fda046284aa
  - logs/run-fastcompleted-001.log sha256=dd4849fe66d096dca7b9f585105ec22823278a1ceea1e4906bcaf49551f53238
  - logs/run-faultreg-seed0.log sha256=77aad1e373aa10d18e40c3b05723e3c274316e7decf2d7bddb6cb2414a011814
  - logs/run-faultreg-seed7.log sha256=a0a204117241d27d83931a93779600126caabbdb1199c8e7930a2e05d4737eff
  - logs/run-gc-own-resume-seed0.log sha256=afe4c74715ce333eddc0d0c53e03f953c3258d44eda93eb528f51c6c8c647913
  - logs/run-gc-own-resume-seed7.log sha256=bacfc27e950c8717966f58ff4775550fdb8d2c19bde2df820f2883ca88651d45
  - logs/run-gc-own-teardown-seed0.log sha256=791e540fd4cccaba7b48922e03000bc0245de930fb12b85ec5dad122b15ac729
  - logs/run-gc-own-teardown-seed7.log sha256=5f5142a7affebec5c4fc0e416fdfba7ef49e3a16e1bc358883d4bfce9760c364
  - logs/run-gc-seed0.log sha256=926fadf58916067371dd787dd6505f805ce7c7c04565694a98f8185bda4cfbe6
  - logs/run-gc-seed7.log sha256=e2c09916047702d9176e4cc853f26372794df9e729c878d4143a01a915f337df
  - logs/run-late-seed0.log sha256=321428c0810f373c956637d0b56efc93026ca043723f9bb84adad460e3eac45c
  - logs/run-late-seed7.log sha256=2e4401498a4f5a41308f31a880869f36bcf2c2288a774a2a95b3a9b28507fb5d
  - logs/run-native-int-v1-01.log sha256=59285cb5b819c7a9c629cad1d3d5a9a1d3f4851b63e40335bd4cb6ae50cb34c3
  - logs/run-native-int-v1-02.log sha256=f80124831ef7d8399a9f411e9860688ca90495d14d1fbb2ee6585a07620e90bc
  - logs/run-native-int-v2-01.log sha256=4d88c109dd219f332d485e9c07e5ce15dcd7a0582120d5048a5eaf59d9e4355d
  - logs/run-native-int-v2-02.log sha256=a796c18141024a8c2e05d65becee536bda7b504f2505df203d24812a137b43ad
  - logs/run-obtain-001.log sha256=a3f7075b599ea406f15a5bcd7c46119a90959ae7cc408a111db7e6603211e560
  - logs/run-own-resume-seed0.log sha256=c30cf0585bb8a4e6eef965a6f0f52b917e5cb87d985a8b9f3bd94a9db6410c65
  - logs/run-own-resume-seed7.log sha256=50358058439c277b089840c6407711ea8fd205a9e2d64065b4b170b218a4493d
  - logs/run-own-teardown-seed0.log sha256=28401bcd1aeb303492d1d9e58695325729b3ffcf8df5603c28cdd1cafe13684a
  - logs/run-own-teardown-seed7.log sha256=fded29bebcec978c7ffab4bf1968d1bf3305774f161158df89b62a435b20d3bd
  - logs/run-race-cancel-seed10.log sha256=270cfe684aad5a6b7ef0edafb60c881616d88073db106e9e8a725bf5435d605a
  - logs/run-race-cancel-seed7.log sha256=26b29eae2662da8850f89fa43b8c42d1cd2b4ed00528d981dd4f72496efa301f
  - logs/run-race-success-seed0.log sha256=d76f8fd73fc309006cca2de59cee56ec0d1a03dcf4c3090808047290beb03647
  - logs/run-race-success-seed7.log sha256=0aa31995b204851d285b33af70ef096f2e58fee0eb9b844f9701a50cb9e2109a
  - logs/run-sens-call.log sha256=46ac89c095f80aeeffe967b03540df0d53bd4f38dcdb03829638cd267b4bb776
  - logs/run-sens-nocall.log sha256=a7dbc1720c440b2d1c2087fe74c396c5b0bb3fcf596562d1283dfe64aee4e355
  - logs/runner60-stdout.log sha256=6be10dee9008b38c7c1799e5c5d903bdb785a8b061bcb9be50c006f80bbcd768
  - logs/sensitivity-summary.log sha256=78fddc03e3826b982b88d96542760c0171383689e50f2b578a5c385885602869
  - logs/task-start-compat-step60.log sha256=672bd97372d77434123384cc286f6e360a2ff73f1b05da396c61833dcf92ef25
  - logs/unsupported-summary.log sha256=73f4967f297726386e8d21def2e1a867ac9b711bbf11456888c048dc79dbeec7
  - logs/verify-step60.log sha256=1fbe2932ec10b29fe7c37ed5b54de3a37cb23d92f8d82400d7bc422aa5ac4168
  - observation-step60.md sha256=ed495f32295b099659949322a7c4721da1623be663ddaeb0cd1aad5449db3681
  - open_status60.py sha256=9d0ff9c5e6cb98f101fb93323a3b9f4a8c9a670f29d5e350f613f05537dcce28
  - own_predicate60.py sha256=2a256fb9539e14c0b2ea30386248abd1e6209bfd782b86700c3d5d933196d480
  - run_runner60.py sha256=d9043cc1a867f3c8f02c2b6b734f3c5ddd80f1972597f95b3140e2bbf204222f
  - run_step60.py sha256=bfbf78c65f41e6238f04f18f4866c17c9c78c841df5b61f90f2dd5e9a52fcdfa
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
  - scaffold60.py sha256=7a03471dc32a150dec945d0b655d0dfca89c11144a77db879e508fe6663c5b7f
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=746bad26fd998b64d8bc9632afbab44b5f0f4d77525a4758b66e241fa63b3cf1
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=3c07caa0657f20bb74b220181286df4f548fbcc9f93b2ca7b2d639a0e383bb2a
  - sensitivity/preserved/call/fast.o sha256=b978671e9fad7bccd7232c0a70f2a0029af45dfb68ccc8fe1aeb835347d406c9
  - sensitivity/preserved/call/libownawait.so sha256=65ec9e41c63d7ec9402a5c75490cb5a066531e2234c9b722d88c62f6c21a929e
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=e06761d3a8a04cf9c691d784a143ee6ed1c073b18af82b106543e0aafaf88493
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libownawait.so sha256=592718cd4abc3d63214cc7dbed024cb107285cfdf314dd94ecc44b5436b94913
  - verify_step60.py sha256=dd73863f464f3209813ac9f94a35d373d286d2fd51f425bea630f9e4fa5c8fa4
- Evidence pointers (full logs under evidence root):
  - observation-step60.md — unchanged Step 36/59 protocol, host delta, the GC-inside-teardown-wins-overlap scenario with both snapshots and causal distinctions, per-resource last-use/lifetime evidence, controls/predicate, preserved verifier first pass and explicit non-claims (ABA, general registry thread safety, arbitrary GC orderings, simultaneous resume/destroy, GC-before-close placement, migration, GC stress, immediate Task collection, measurements/mixed).
  - logs/run-gc-own-teardown-seed7.log, logs/run-gc-own-teardown-seed0.log — credited traces (HOST_ACK_RETURN -> HOST_OWN_BEGIN ownershipState=0 intendedWinner=teardown -> OWN_TEARDOWN_ATTEMPT_ENTER distinct tid -> gate completes SAME Task -> CLR_CONTINUATION_ENTER + OWN_CALLBACK_ATTEMPT_ENTER same token/Task object, held before trampoline -> OWNERSHIP_TEARDOWN_WON seq=1 -> HOST_GCTEARDOWN_OBSERVED retention snapshot state=2 claim=0 -> GARBAGE_ALLOCATED/FORCING -> HOST_GCTEARDOWN_COLLECT_RETURNED gen2Delta=1 retention snapshot -> CONFIRMED -> HOST_OWN_DESTROY_CHILD/PARENT -> HOST_OWN_TOKEN_RELEASE/HANDLE_RELEASE -> HOST_OWN_TEARDOWN_COMPLETE -> OWN_CALLBACK_ATTEMPT_RELEASED + OWN_CALLBACK_GC_OBSERVED gcCompleted=1 -> OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 + stage12 -> trampoline INT_MIN -> teardown ATTEMPT_RETURN/joined -> HOST_GCTEARDOWN_OUTCOME -> RESULT mode=gc-own-teardown result=none_closed claim=0 gcCompleted=1).
  - logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log, logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log — retained Step 36 ownership regressions on the same library (no gc-teardown credit).
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — retained Step 59 callback-wins GC-overlap regression (no gc-teardown credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 pre-completion GC regression (no credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression (stage10 ordered refusal; no credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression (no credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression (result -987654321, faultKind=2).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression (result 42/35, exactly one extraction).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions (no credit).
  - logs/own-summary.log — all gc-own-teardown/gc-own-resume/own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate60.py — same-executable predicate: gc-own-teardown traces exit 0 only under mode=gc-own-teardown requiring own-teardown refusal evidence plus the exactly-once GC-teardown interval with an observed gen2 rise between retention snapshots and causal order; all cross-mode traces and fastcompleted exit 1 (17 accept / 33 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 351/352 (sole failure its own preservation check); no verifier fixes, candidate unchanged as recorded in observation §5.
  - logs/verify-step60.log — 352/352 PASS; logs/compat-step60.log, logs/task-start-compat-step60.log — backward-compatible PASS.
  - do-report-step60.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 60 candidate at N=60/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): ONE reproducible scenario after confirmed yield — the real CLR continuation and teardown of one Kolt operation overlap, a forced managed GC actually completes inside this interval, and teardown first closes the resume right; the callback is safely rejected and the closed coroutine does not resume. Compiler `compiler/kolt_own_native.py` (sha256 `72128018…626c1d`) and bridge `bridge/bridge.c` (sha256 `b855b9cd…57490`) are byte-identical to the accepted Step 36/59 artifacts (ownership-first trampoline, single cmpxchg claim; canonical IR identical); the only product delta is the host (`host/Program.cs`, sha256 `b3d64666…4831`) with mode `gc-own-teardown` derived from the accepted Step 59 (n=2) host.
- GC-TEARDOWN-WINS-1 evidence (judge from saved traces, no reruns needed): after the proven yield (`HOST_ACK_RETURN acked=1 outcome=0 claim=0`, 3 Pending loop dispatches) the teardown attempt entered before the gate, the SAME Task completed, and the actual registered CLR continuation entered and holds BEFORE the trampoline (`OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True`); the teardown close then WINS the bridge gate (`OWNERSHIP_TEARDOWN_WON` seq=1 OPEN->TEARDOWN_CLOSED ret=1, `OWN_TEARDOWN_CLOSE_RETURNED callbackEnteredSignaled=True ownershipState=2`). Loop-owner A then snapshots `HOST_GCTEARDOWN_OBSERVED` (teardownWonSignaled=True, closeRet=1, teardownReturned=0, teardownAlive=True, ownershipState=2, continuationEnter=1, continuationAfter=0, sameTaskObject=True, liveRoots=1, rootAllocated=True, claim=0, resumeCount=0, tokenDone=0, frames not done, tokenChildSame=True, bridgeRelease=0, bridgeResult=0, same handle/taskId/token/child/parent/TaskObjectId, pairwise distinct OS tids), allocates 8388608 bytes of unreachable garbage and runs exactly one `GC.Collect(2, GCCollectionMode.Forced, true, true)` + `WaitForPendingFinalizers`: `HOST_GCTEARDOWN_COLLECT_RETURNED` shows gen2Delta=1 (0->1 in both seeds, gen0/gen1 deltas recorded, total memory fell) with the identical retention snapshot (ownershipState=2, teardownReturned=0, continuationAfter=0, claim=0) — the collection ACTUALLY completed inside the interval, strictly after the close win (seq=1) and before destroys and before the callback delivery/refusal (seq=2). This distinguishes it from GC-then-callback (collection after callback-enter and close-win, strictly before callback delivery), teardown-completed-then-callback (teardownReturned=0 and the teardown thread alive/waiting during both snapshots; its ATTEMPT_RETURN and join occur only after destroys), GC before the callback entered (continuationEnter=0, no close win yet), and two sequential attempts (attempt intervals overlap; bridge seq won1 < refused2).
- GC-TEARDOWN-WINS-2 evidence: only after `HOST_GCTEARDOWN_CONFIRMED` and the exactly-once destroys/releases below does A release the held callback; the delivery is observed on the callback thread (`OWN_CALLBACK_ATTEMPT_RELEASED teardownCompleteSignaled=True` -> `OWN_CALLBACK_GC_OBSERVED gcCompleted=1 gcGen2Delta=<bound delta> beforeTrampoline=True`) and then refused by the ownership gate before any access to the closed state (`OWNERSHIP_RESUME_REFUSED_CLOSED` seq=2 > won seq=1, `RESUME_TRACE stage=12 ownership=teardown_closed`, trampoline result -2147483648) — actual delivery is distinguished from an absent callback, a timeout (all waits signaled True), and retired-state access. The generated resume segment never ran: no stage1/6/9 traces, no `CORO_PROBE_AFTER`, no result/fault/cancel extraction, bridge result/release/fault/cancel counts 0, claim/resume_count never granted, retiredClaim=0 before and after refusal. Exactly one documented closure outcome is published (`RESULT=OK mode=gc-own-teardown result=none_closed ownershipState=2`); the refused callback repeats no destroy and publishes no second outcome (`tokenReleaseSecond=0 handleReleaseSecond=0`).
- GC-TEARDOWN-WINS-3 evidence: per-resource last uses are recorded separately, not inferred from the single teardown-complete signal. Frame child/parent: last dereferences are the GC retention snapshots (tokenChildSame=True, childDone=parentDone=0) before exactly-once destroys on loop owner A after `HOST_GCTEARDOWN_CONFIRMED`. Token allocation: last dereferences are the GC snapshots (claim=0, resumeCount=0, tokenDone=0) and the retire-snapshot inside tokenRelease; after `HOST_OWN_TOKEN_RELEASE` only pointer-value bridge queries (ownershipState/retiredClaim) remain. The data needed to reject the callback — the bridge TEARDOWN_CLOSED control record and retired registry (static bridge arrays with process lifetime) — persists separately from the freed token allocation and destroyed frames (state=2 observed after token release at teardown-complete, after refusal, and in RESULT). Rooted handle: last table uses are the GC snapshots (liveRoots=1, rootAllocated=True); released exactly once by A after the GC and before callback release, a point at which the refusal path needs no handle callbacks (generated resume segment never ran; release/result/cancel callback counts 0), while the managed Task object remains separately rooted by host statics for identity checks. The release order here is the teardown winner's own (destroys -> token -> handle on A after the GC, before callback release), NOT transferred from the Step 59 callback-wins deferred order (the predicate requires deferred/immediate generated-release markers absent in gc-teardown traces). Both attempt endings and cleanup are observed before exit (teardown ATTEMPT_RETURN + joined=True, continuationAfter=1, `HOST_GCTEARDOWN_OUTCOME` binding both endings and the GC delta, RESULT, liveRoots=0).
- NOT proven and not to be credited: concurrent ABA/token-pointer reuse; general bridge-registry thread safety beyond the tested paths; arbitrary GC orderings (only the checked order close-win -> forced GC -> destroys -> callback refusal is credited); GC-before-close-win placement in this slice; simultaneous resume/destroy execution (only overlapping attempt intervals serialized by the bridge mutex are checked); general GC stress/load or immediate collection of the Task object; migration credited from distinct TIDs; concurrent completions of independent operations; timings/measurements or a mixed synchronous prototype; A-to-B acceptance (remains with the Step 29 after-yield scenario). Results are limited to the exercised scenario and environment (single loop-owner thread + one pool continuation + one teardown thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify60.py 352/352 PASS exit 0 over saved artifacts (runner first and only pass clean failures=[]; verifier first pass 351/352 was solely its own first-pass preservation check, preserved under `logs/first-failed/`, no verifier fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): the pending packet was rebuilt after `freeze_status60.py`/`copy_checkpoint_freeze60.py` were authored, so both scripts ARE among the packet pins (sha256 `2e0ade189bd3909fcf88e0cf505239def8c7adf09426b28a0606b53e7b46ec2f` and `d75724df61ebcd337e09ccdc0997df46a6e0c727a3b3119196c1ccc48519344b`, re-verified live at packaging); the freeze copy log itself was necessarily written after the packet (`logs/external-checkpoint-copy-freeze-step60.log` sha256 `884d4c9c6830342e0c6969691586539bdea0f07619e8c5fb72dd14ed6cc04176`, binds `source_sha256=6ebfcfb8b3f0fee5cc30e93550ff1619fa4438b8ca5447dcdacf88c8adcc3c9b` with cp/cmp exit 0). This receipt's own builder `make_ready60.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
