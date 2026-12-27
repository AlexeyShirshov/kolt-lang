# CHECK receipt — Step 30 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=30/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-30 freeze checkpoint pair (N=30/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4b1851ef56c62ec3af6435882b971e3686b86b88fea80ceedfd7514b7853b90c (identical on both copies, primary-computed)
- cmp exit 0; sizes 1275409/1275409; mtimes 2026-12-28 00:14:44 +0500 / 00:14:53 +0500.
- Git: ahead 2 (steps 28–29 local commits, not pushed); only status file modified-uncommitted; no step-30 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4b1851ef…53b90c, superseding 47d51734… pair.

Proceed with independent CHECK of the frozen step-30 candidate (CLR handoff orderings — outcome published after yield, before yield, and inline completion during continuation registration — in each ordering the frame resumed exactly once after yield confirmation via the single synchronized claim point; executor checks 241/241 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 30 boundary (complete, verbatim)

# PLAN — открыть шаг 30: CLR handoff вокруг регистрации и yield

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и все исходные критерии #105 сохраняются.

**Принятая опора.** Шаг 29 закрыт (`N=29/r=1/n=1/3`), чистый HEAD `23821e10b73408c46caf888862addb9f81aade60`. Принята миграция той же корутины A→B только для completion **после** подтверждённого yield. Одиночный claim в том сценарии не доказывает синхронизацию между регистрацией, completion и acknowledgement. Native hook #104 не заменяет CLR-доказательство. Принятые шаги не переоткрывать.

## Результат и приёмка шага 30

**Один воспроизводимый CLR handoff для фактического Kolt `await`:** реальный Task continuation проходит через native C ABI trampoline с opaque operation token. Проверяются публикация исхода до и после подтверждения yield, включая inline completion во время регистрации.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-CLR-HANDOFF-1` — из `105-D1..2`, `105-P2..3` | В отдельных управляемых запусках исход публикуется **до** фактического yield acknowledgement и **после** него. В обоих запусках с реально приостановленной корутиной тот же frame возобновляется ровно один раз после подтверждённого yield и выдаёт правильный результат. Прямой путь не использует libuv wakeup, выделенный ожидающий поток, Kolt scheduler, синхронное ожидание или polling; loop-affine работа остаётся на владельце loop. | Записанные при запуске порядок публикации и acknowledgement, идентичность Task/token/frame, вход в сгенерированное продолжение и терминальный результат отличают два порядка, преждевременный resume, потерю пробуждения и пересылку resume обратно на loop. |
| `105-CLR-HANDOFF-2` — из `105-D2`, с сохранением `105-P2`, `105-D3` | Отдельно подтверждён случай: Task наблюдался pending при выборе пути `await`, но его continuation публикует исход **inline в ещё не вернувшемся вызове регистрации**. Исход не теряется и не вызывает re-entry. Если результат потребляется без suspension, такой запуск подтверждает inline-случай, но **не заменяет** запуск с наблюдаемым `publication → yield acknowledgement`. Прежний fast path для Task, готового до регистрации, сохраняется отдельно. | Состояние того же Task при выборе ветки, границы регистрации и фактический inline-вызов отличают этот случай от обычного fast path и от callback другого потока, случайно попавшего между двумя метками регистрации. |
| `105-CLR-HANDOFF-3` — из `105-D2`, `105-P4` | Перед каждым resume право на него получает ровно одна сторона через **единую синхронизированную claim-точку**. Нет повторного входа в активный frame, повторного терминального исхода или доступа к состоянию операции через retired token. Владение и однократное освобождение определены для проверенных порядков. | Трассы claim, resume, завершения и retirement вместе с артефактами действующего протокола показывают, где синхронизированы пути completion и acknowledgement и почему retired token не даёт доступа к frame. Один наблюдавшийся claim без подтверждённой синхронизации недостаточен. |

DO выбирает реализацию и способ получить управляемые порядки, CHECK — доказательство. Рецепт фиксирует команды, exit codes, версии и target. Сохранить Task-only, completed fast path и принятый маршрут A→B. **Шаг не переносит доказательство миграции на ранний или inline-путь** и не закрывает гонки completion/cancellation/release/destroy, ошибки, отмену, GC-стресс, измерения или смешанный синхронный прототип.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений принятых артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=29 → N=30` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 30 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 30 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 23821e10b73408c46caf888862addb9f81aade60.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 30): .pdca/issue-104-105/rv1/step30/.
- Counters (from status): N=30, r=1, n=1/3; contract rv1. Step 29 closed N=29/r=1/n=1/3 @23821e10b preserved (accepted mandatory A->B migration slice for completion after confirmed yield only, in-coroutine OS TIDs with A alive, 7+35=42 on B, DT_TEXTREL non-blocking; migration proof NOT transferred to early/inline paths; #105 whole NOT accepted, campaign not done); outgoing Step 29 writer ses_d472816d7ffepQvHIakTtVHwiV idle/manual, no live handles. Step 30 opened by fresh sole writer ses_d471a5c14ffeq4xmDoQL5NzSd5 against primary-attested boundary pair sha256 47d5173418c48481e99eef14ebae057f60181f82d9fbd63e6727bae0827b2d06 (cmp exit 0, 1247407/1247407). Defect history for Step 30: none (no prior CHECK/fix/recurrence); campaign history preserved (incl. step28-pending-loop-dispatch-absent fixed at Step 28 n=2, not reproduced; Step 15 accepted hook boundary, Step 26/27 controls and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 30 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). CLR handoff orderings from actual Kolt source (105-CLR-HANDOFF-1..3): real Task continuation through the native C ABI trampoline with an opaque operation token; outcome published before and after the actual yield acknowledgement in separate controlled runs, in both the same genuinely suspended frame resumes exactly once after the confirmed yield with the correct result, direct path uses no libuv wakeup/dedicated waiting thread/Kolt scheduler/synchronous wait/polling and loop-affine work stays on the loop owner; separately the inline case (Task observed pending when the await branch was selected, continuation publishes the outcome inline inside the still-unreturned registration call, outcome not lost, no re-entry, distinguished from a completed-before-registration fast path and from an another-thread callback between labels); before each resume exactly one side obtains the right through a single synchronized claim point, no re-entry into an active frame, no repeated terminal outcome, no access through a retired token, ownership and exactly-once cleanup defined for the checked orders. Migration proof remains Step 29 only and is NOT transferred to early/inline paths; general atomicity beyond the tested path, completion/cancellation/release/destroy races, failure, cancellation, GC stress, timings and the mixed synchronous prototype are not in scope and not claimed. Completed fast path and Task-only controls kept separate with no handoff credit. Full #105 remains open. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CLR-HANDOFF-1..3, from 105-D1..2, 105-P2..3, 105-D2/105-P4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_handoff_native.py` (successor of accepted Step 29 compiler, preserved) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/inline/Step24 assemblies). (2) Generated claim protocol: one internal @kolt_token_try_claim_resume with the module's only cmpxchg instruction on token+24 (also exactly one in lowered IR); completion entry @kolt_resume_token and ack entry @kolt_token_ack_yield each store their own seq_cst flag (+32 outcome / +36 acked), fence seq_cst, and call the claim function, which loads both flags seq_cst and either defers (stage 4/5, DEFERRED sentinel -2147483647, frame untouched) or claims once (stage 6, origin 1/2, resume_count 1, child+parent resume, result). Both entries check the bridge retired registry by pointer value before any dereference (stage 10, -2147483648). Step-29 in-coroutine probes retained: probe_before last before coro.suspend in the pending branch, probe_after first in the resume segment; absent from obtainTask and from the completed branch. (3) Host orderings on dedicated loop-owner thread A: after — ack first (deferred stage 5, ack_result DEFERRED), 3 loop dispatches while Pending, gate completes, threadpool continuation claims (origin 1), probe_after on distinct B with A alive; before — gate completes before ack, continuation publishes and defers (stage 4 outcome=1 acked=0 claim=0), host observes deferred event, then ack claims and resumes the same suspended frame (origin 2); inline — plain-TCS fixture, host completes the gate inside the still-unreturned registration callback on A (query observed completed=False), ExecuteSynchronously continuation enters inline strictly between bridge register enter/exit on the registration TID, defers (stage 4) before coro.suspend, genuine suspension follows, ack then claims (origin 2). Runs: after seed7 x3/seed0/seed10, before seed7 x2/seed0, inline seed7 x2/seed10 — all exit 0, result seed+35, exactly one claim/resume/probe pair/extract, live reprobe refused stage 9, destroys/token-release/handle-release exactly once, retired probes of both entries refused with unchanged retired claim snapshot. (4) Controls earn no handoff credit: fastcompleted same module result 42 with claim=0/outcome=0/acked=0, no registration/claim/probes (only retired stage 10 after release); obtain Task-only bridges 1/0/0/0/0, pending after return+GC. (5) Same-executable receipt: handoff_predicate30.py accepts after/before/inline traces under their modes (exit 0) and rejects fastcompleted/obtain controls (exit 1) although fastcompleted prints 42 (logs/regression-*.log + regression-handoff-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (after mode) invocations=1/result=42 vs nocall invocations=0/result=42 no BRIDGE_ENTER (host MODE differs after/nocall because entry ABI differs; recorded caveat as in Steps 27-29). (7) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (/dotnet/docs RunContinuationsAsynchronously + ContinueWith TaskScheduler.Default; ExecuteSynchronously inline behavior observed empirically in traces), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-29 artifacts hash-checked unchanged. (9) First runner pass exit 1 (completed-host CompletePending compile guard, runner stage=1/stage=11 marker prefix, predicate bridge-enter line lacking osTid; preserved in logs/first-failed/; host changed only by #if COMPLETED_FIXTURE guards) and first verifier pass 239/240 (verifier internal-section search only; preserved); final runner exit 0 failures=[] and verify 241/241 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs and no polling/synchronous wait for resume delivery (single is_completed query, single Result extraction after completed check; host event waits only observe outcomes after gate/ack).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d471a5c14ffeq4xmDoQL5NzSd5. Independence is driver's to verify.
- Frozen candidate pins (sha256):
  - observation-step30.md sha256=5745cdafd8e270ced0f056e872bbeb353c4aee7fe497f71d692051002f39f24e
  - do-report-step30.md sha256=3d861463ffc5307efeec07895ac82bdac5729c011a228c160f8a8ec92e3fa050
  - run_step30.py sha256=a812271138d9f2c5769b9d770de47f098ee4375ebf5c5f1588b9f9a034389979
  - verify_step30.py sha256=799b2847ba22efce4207787ad4208a62e9783eef52ce1a9d407db9ce39d216e5
  - collect_compat30.py sha256=a6bb1a61b782522ae986e66e7ec0d1efbb4ba2a9941858500ffa4fe05cc44305
  - handoff_predicate30.py sha256=e774cb0f581a35926e5c2d98bdd2bbbc80f0430c77d84c4e6eccf377e74b54bb
  - open_status30.py sha256=0ef1676d1792457314792a1ff4a0ab3df3a4090d7ef6318780118d27a931881b
  - compiler/kolt_handoff_native.py sha256=333996acd993391860449edae7c8d0665f88ce262b0bea19400478ab060f786b
  - bridge/bridge.c sha256=8a802f9a3c70ad13f0a5cbc760ec04260e7faa7273d3ba0fa80e1a686e2d55d8
  - host/Program.cs sha256=8ca39b8373641ee65e0d6d0a7696a05712c0d78146d25f15927994bab02d0de5
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-pending/MigrationPendingHost.csproj sha256=e0162cc86e7f4ef0eba0cdd5d1b4dfcbaee72887c7bdbe3f0db11c08355a878c
  - host-inline/HandoffInlineHost.csproj sha256=5a1ac2bda918bb86075eeb2956c4c75bd2d7d9038ceec886d77f0ed701dd0f06
  - fixture-completed/Reader.cs sha256=7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
  - fixture-completed/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-pending/Reader.cs sha256=534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
  - fixture-pending/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - fixture-inline/Reader.cs sha256=f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27
  - fixture-inline/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step30Inspector.csproj sha256=d1666cc6085ef09c75ab165cb2da71b5a85dd5e754ab68ce967055b89b01d032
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
  - build/handoffawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - build/int-v1-lowered.ll sha256=c78c72a15d1151649288c9e704e61a2a833b5f379c5354b685d3ccd173ac5749
  - build/int-v1.ll sha256=75cb7324d1475ad7c327065ebc5c161d61a58f82c703a599df35b6bbd626ba1b
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=7a7133f8903efc86911576a5790952753e552eef6e0919c642bc199acaeeab38
  - build/int-v2.ll sha256=a14189aa77bbf69c39c6a0189013b2c9b65abcc1b48513841dda2057318da68d
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libhandoffawait.so sha256=293b3c84b6f0758800dad3e83c7daa275429398bb7cd35688240273a7b3d1592
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=487bef6f57a464b99665692f5299243d1a2263df2c682ea6ff9f23a4d73dc96f
  - build/migrationawait.ll sha256=0fe7e5ecc4654e6f7b227c0d7c9c3f670aea8254f7c9927baa32d60f06626b5a
  - build/migrationawait.o sha256=c548b2ff7d036b54dffaef452c9dd2d898f3696f0974fce22e21fdbc119155fb
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=b3a071d691a17f3a82d87f1f4f203e9b35f54eae4b2b57a117114b136d3216ca
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=d31a75ef7f7e08f0555cae6d064b4ee97737b9593bbfc4a48ed1d2cb60b17826
  - sensitivity/preserved/call/fast.o sha256=546cb2b7f8ed8ea03553ef60be5c5029db2bc9099f4477e58ea4b630dd01b1b4
  - sensitivity/preserved/call/libhandoffawait.so sha256=87073a3e30e04ed4f1c9dc909ececc7be34d5b4cd4dae3d889362b001e78b990
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=40839f095af4e8b71d0c36aec7f5fcb6e67a4784bfab75cc9a745e45209dca86
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=dbe14fb3d4fd1548a25aeedb184c6a48069c91535ed284625afb431729ee4389
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libhandoffawait.so sha256=05ebae1baefc31249277b7746992543a0362fdccac20d647b5eb95ae216e8ad5
  - logs/artifact-manifest.log sha256=30be95785952c8b813b1ccbfeac0bebf0e0309bafd65498bbe5686febbf01d12
  - logs/build-fixture-completed.log sha256=5ec0833331f3fdfe7ab5a18a478cd097868446eedd460eff1cf55c5a67e8ce52
  - logs/build-fixture-inline.log sha256=8093ffe55266bdea6cd1b18310286ef255fd554b5f2f5dc89b6dee72ae4fc1f4
  - logs/build-fixture-pending.log sha256=68a288cf7a6ed84c5372abe12ea1914883e3b397afa04b611370d5e1581a6bcb
  - logs/build-host-completed.log sha256=297b145ce7b0efe8663cc097aa3fea703ee22c57e7c29740e978e4bb40e4d842
  - logs/build-host-inline.log sha256=d6a782b95349f267c586100a278d9da740aee03eb7fa63ed721a2f12b9b4efbc
  - logs/build-host-pending.log sha256=cdfba3017effaa377b59e88efdff0fa6ab1c8ed7440f2cb5a3b45eff30fccd5d
  - logs/build-inspector.log sha256=bca8d770add97087d851774b2855d3f784758f3b26891f39b4d3ddc8d3335040
  - logs/compat-step30.log sha256=f68ab542d2e332794d875b3a5f07d48e855ba138d754de1f988291b91d78ceff
  - logs/compile-int-v1.log sha256=2514ffd6b4832c0d476cbd3920f3828971b1796f3b0f7d26ae90caa5ec691cbc
  - logs/compile-int-v2.log sha256=a554ba6014311dd024d7a71b34f612bfe967d478125cf5bfe00a083969b7ac64
  - logs/compile-migrationawait.log sha256=e78d9988b9c59404e24c2c83095a8258b8905f83090b6523534503b8eab28513
  - logs/compile-no-metadata.log sha256=bc40f79d7d53c706067e27215878ec9c01f7753c35aae292264d562e1a1751a4
  - logs/compile-sens-call.log sha256=03898addbbf6789a15101483b602272ebcf815a34c5b08c4a81c6a4ab73f16ce
  - logs/compile-sens-nocall.log sha256=aa0eb3397c92de92958401612855d1c8cb778f52836010a72e66b6e938b36b84
  - logs/compile-tampered-metadata.log sha256=69bcef6c05d66e20b35ca18d083b2ef6b9bb48e59554de97f539e2b94d23f823
  - logs/compile-u-await-in-return.log sha256=1b28cf05b4454e02cf3dfa587b5a48417d1306afb3c776fe636c1a6429242950
  - logs/compile-u-await-non-task.log sha256=059ca9b40bdb6706ca7ea1713e991cd24bedeb61b91a36c335ed859ea79d82d1
  - logs/compile-u-other-member.log sha256=5620105403bd2450feee34826a7d3d390635f5531714c4ed922f317f7b7e827e
  - logs/compile-u-suspend.log sha256=018be9555c02f66ab5d58f7d2f6451efdd8e97a97f5e26621f7a688162c26311
  - logs/compile-u-suspending-call.log sha256=85afcea7ca09add07307ddbe989e194ae94585c78cc6a54aa0ef8763c7d42427
  - logs/compile-u-task-as-int.log sha256=a9cc3a8caa29c66ffa346abd74da0ef9c82f7a8e6a7dc29ad001d8d89650b086
  - logs/compile-u-two-awaits.log sha256=7aec7e20304afca97c8e579baa0a7b9bda61dc85766cb9b5869d82ef7a8ec198
  - logs/compile-u-unknown-call.log sha256=c12b506bd4ff8790a899f44ed958a017c416bf8a766c33abce84e8351dad51e6
  - logs/env-dotnet-version.log sha256=13fb1728e58557c0077e198a1f2393fa46305214c7369e9febad383638f71ee8
  - logs/env-gcc-version.log sha256=7739aaa1a82c51fcce1a4d4754fd59e34f863a6c4e1b2494f58a8e2d97a13f1e
  - logs/env-git-branch.log sha256=c49d12d3b3b68ff7de5f689f44fcba41ddbd1b1e00cbf0640900787ec20f491c
  - logs/env-git-head.log sha256=3f33aab8d0aff41f5e2787cf7762b19e38457ca9aa796aa3b2901dbdd376e049
  - logs/env-git-status.log sha256=c1c97f6712135a16bbb69eb6056946c670f4cf3afecbdb3faab41bd845e32a88
  - logs/env-git-toplevel.log sha256=732b023f0c8b432d1223935e1f15a044c2b50fcec3493e32fcb427b477e6870c
  - logs/env-llc-version.log sha256=00b3997fed9d9ad139af85cd3c4f4f59db97ae41074650dac586a117bf819340
  - logs/env-llvm-config-version.log sha256=2b40cba5b3218b32b525e8a09ff4f04b4f30932478cdf3392e1141cd26152216
  - logs/env-opt-version.log sha256=fffee65f68fd2a49a769c4b5e6d369dcab990deb95efda94c248025664bc4906
  - logs/env-python-version.log sha256=f5a1780d3e9e62b1fd9f762127951b4f6ad1d34244cb2c674290e46daa5f6bb3
  - logs/env-tool-identity.log sha256=1e0543b492bb8753abae73a016fbf761d1686f779650bba0c3aa899d20b02e25
  - logs/handoff-summary.log sha256=38d34c5a26d98810574d6fe793f638fb8332fa599b2992f578bad2f9d2c0eac0
  - logs/int-summary.log sha256=8527f966fdc371fece994bbc39ed9165df9484f4eb80284072feacbba9add04a
  - logs/link-int-v1.log sha256=6528e29e00d92b551cd9bee6f8260fd442bdea8f4596788dd2a0f15aef8fc25c
  - logs/link-int-v2.log sha256=97d6dda2e8e4eb47b632d5a715523f1ddcd0e4a45eac81aae5b813b26e04cab6
  - logs/link-migrationawait.log sha256=7f0e4641a0fc2bf941845e84cf39bfac300b2dcf715cc91c6a29f8ddea38c0b2
  - logs/link-sens-call.log sha256=d14866bd0482652a93c2dfa09200f8f7e60e23816bdcaaab9b082c6bae72c938
  - logs/link-sens-nocall.log sha256=7a7d0df91c968763ce09dfc070209ef7df731b15ecde2427f75b2f28cac50d8d
  - logs/llc-int-v1.log sha256=ee3096d7dc80134d526992b8256938197465d399b8cf1ba19dfaba4577fd7749
  - logs/llc-int-v2.log sha256=a946044f50fb177cb5f81fd2b86f59295671ace4b8d9e16578a8ad46958a2d1d
  - logs/llc-migrationawait.log sha256=d545a5c4202b308e4b20f2af188982186f1f833f30d2979fdc7651b734c4e957
  - logs/llc-sens-call.log sha256=5d3a3a10b29bf7244c9d444a238fafcc32596274a3705c4dcb661a78c83d403b
  - logs/llc-sens-nocall.log sha256=00b6c308986cbb3894a18b6c3194c569a7e87afc07c568086ed92dbadf20ca2e
  - logs/metadata-blob-compare.log sha256=1afcd2345be24e95c67207e18f1b7998dd0096e8673c03021e5e2227f933eaa3
  - logs/metadata-inspector-completed.log sha256=3a9e367bd39fd2c940beabc3a9f4041bd9dca57e28982d7bc30636219639ed87
  - logs/metadata-inspector-inline.log sha256=5b2c26b2f5a64cd5c8c48ee961dc585c8e5fb176ff88b32dd68d03789e4f5c49
  - logs/metadata-inspector-pending.log sha256=0336f6cd46d5f97e70618858fbac40974ca769f2bb1bd2c4311b25a8a1da9efc
  - logs/metadata-inspector-step24.log sha256=757583311f79dd0c06ce8b39117227e09b0a16a2ac84880bdc0dea7d80ba5840
  - logs/nm-int-v1.log sha256=a7cb1a4c659cbb5bd53f24a5ae20bdb4000f12c8290e0e5626e776e756882603
  - logs/nm-int-v2.log sha256=22e9bce22b7280783086d2a2e80357102455d6865ab69bdc54790835d1f03181
  - logs/nm-lib-migrationawait.log sha256=d3bc7eecc95250a297a89450b566dbbb0575066d8fdc0f4d1abf81a4a834d583
  - logs/nm-lib-sens-call.log sha256=c94892e5131a4c9e7d1a58f37cc5ada3b7047374c59b831d4474a6e6acbfe505
  - logs/nm-lib-sens-nocall.log sha256=8f77c51b45acc6e93744bacb8ac5d83114f7e925744a10766e7a229a4744c6cf
  - logs/nm-migrationawait.log sha256=27b665ac8b2c7abda27f7008103e561fc85a57a19a232b15ca60aa2aee9b33e6
  - logs/nm-sens-call.log sha256=f4b753990dff2b67d14cb67abe7b39876052078194ca589fac49a50a23b0b168
  - logs/nm-sens-nocall.log sha256=28ebd24beb50a13846fd66dd38fe91381f8cdfcc0dd74f1f283773232180857a
  - logs/objdump-migrationawait.log sha256=e8532912403ee7bf53e2604c47903d40a676d4989a76860564d9e94d925b604c
  - logs/objdump-sens-call.log sha256=f6be631c559300abbc470f281a81ac45c031ec5133b1435a73348e9c79901146
  - logs/objdump-sens-nocall.log sha256=77037bb4bb7c835b127f813b90af78ac074087999f852f44c45f77be18315dbb
  - logs/opt-lower-int-v1.log sha256=52c94a04a124ac123e85f4402567278ee1e6131445e15b77aac9651d4f1804f4
  - logs/opt-lower-int-v2.log sha256=519c812df43f69ebad0d7b5168912a65c5324226dd6716aa6fa3f94fd0809803
  - logs/opt-lower-migrationawait.log sha256=1537c6cdef7106347806c2ea8a7b36058211cf9db21a37c8f888a80ed8f05d3c
  - logs/opt-lower-sens-call.log sha256=ea5e4b751ef1396600b99cf445ddd2e498c31d1acaff7d4e81cec138f3fb9c27
  - logs/opt-lower-sens-nocall.log sha256=cd7522fe0cf3a9dce6330da69a355b0eab312f916148de3b821d8b4686b4f73c
  - logs/opt-verify-int-v1.log sha256=9c627f6486aa3c93200d68f9c8e807ab67b7648640b7ce8297f9d307e6a1b410
  - logs/opt-verify-int-v2.log sha256=0c5e749481ef478da66e7bc2e7ff99e375979773eaa1aeaa74dcea112d8618ac
  - logs/opt-verify-migrationawait-lowered.log sha256=bc2a9d42c6ea0cd379bc6cbe9275334e35be2b10542a3e8967cf02bf5bf218c5
  - logs/opt-verify-migrationawait-pre.log sha256=64bd1aa3df3d441a807ba7b6e68b09f07090e4fa1a5a7ce502d8c2cf657885b5
  - logs/opt-verify-sens-call-lowered.log sha256=e2462699bb79dc7122153e4547576090c8fc4075d4585d19df2b4c9590cd7152
  - logs/opt-verify-sens-call-pre.log sha256=bf323ec63cfe017bd81951ca008531182102531948a686a75ace27e0f8974042
  - logs/opt-verify-sens-nocall-lowered.log sha256=cbb3fdcebbf50511e7a1358cd18ff9068614dd3c9ad42854481a4ce19693b732
  - logs/opt-verify-sens-nocall-pre.log sha256=f756a5a3fe40c4d0e6f48cc7eb2cf488f5398e0efa29b762b7e0b64c7f05a077
  - logs/regression-after-001.log sha256=d14f4fded764eeddd9cca4740c3af3173a9b5a5477fe14af9545b894bc0c817b
  - logs/regression-after-seed0.log sha256=331d3c6135dceb9d8bad5312b1028864b161a0d0d4f878d257c6468f2ce200be
  - logs/regression-before-001.log sha256=046b25809bbc9602d1a54438b3d7a658e7ca9b52bbc6be422dc4632aef702f80
  - logs/regression-before-seed0.log sha256=88dbb6f8176ec3edc23491a62e2d1f91daa6187f38f7d4437639864acdbc47c7
  - logs/regression-fastcompleted-001.log sha256=af8280949665367a900c6003b65df00bf94a252005f9cdcfbe073138c16945c4
  - logs/regression-handoff-summary.log sha256=3cfccaebe7f24076ed777414a8ba8772b8b743c915c8c69abdb0e76a682502d8
  - logs/regression-inline-001.log sha256=0efe5848da508f2fc2ec93e628bbbe4258f4d15c3082af967fb6323c362a98c7
  - logs/regression-inline-seed10.log sha256=a061e5929c7a42b53b3558d7fb11938c1976c463a7c9bff471d2bd40b6a95332
  - logs/regression-obtain-001.log sha256=f73abf4af110ccefdc8881ad75f71aab149ab5022d0856bfffbf56f29fc58404
  - logs/run-after-001.log sha256=cb484cb87aec7392e061ac7d893788459b60757b7c56475df0fb6b064863f522
  - logs/run-after-002.log sha256=b8de09cc3b533cb6cf5f16df01aacb0a1961ef2cd76d6e7c4bb43db28f011b25
  - logs/run-after-003.log sha256=86e61b21fcb3c1a485857419fc0bb80f3dda6237cc9ec204748d3f807d2b8331
  - logs/run-after-seed0.log sha256=ddf2e74a39ebad71529eea726ec0f7015d99450f5a90b49986d9a393797ea6c2
  - logs/run-after-seed10.log sha256=7dd2348c503d47c181513cae849fa2a73ff693eb6c091f336413a6731a015411
  - logs/run-before-001.log sha256=b5ca44f57854cc12c709f034fd19c4185f990d9c4b89d091b15dfb1ddde635f1
  - logs/run-before-002.log sha256=a7fc413393d5808a3979e2f0c32d96d57d3142bc791fc18c580c66d9a87d6afc
  - logs/run-before-seed0.log sha256=5622bc039f3b68f58cd66305aaf3211ec692328e707fd7e36c5ef2b096abe5c4
  - logs/run-fastcompleted-001.log sha256=47fcb54da3d0153e47dbade3caf405a4633a632a6519884186b235c27a01c17e
  - logs/run-inline-001.log sha256=bae24531981845fa24f16f0d5926690723463e2a4344037520a9a2f51a021a5b
  - logs/run-inline-002.log sha256=32c7cc3e4eea7e17f8b8ef9d8972be5e5603d256349d0854eae85dfc4f763662
  - logs/run-inline-seed10.log sha256=c0ddd7490fd7d577807b38e6ef5efe13b8fbc5d38d624c9fa9f525ae744c3ed9
  - logs/run-native-int-v1-01.log sha256=dad8c0d3d217e6d19b6d9b8b82a48c6797259c2be39f09dabbbe26e4c834a462
  - logs/run-native-int-v1-02.log sha256=d079b7c084e0eed1c5b428af531044cffccae1612bea06193c2bf7c3949a3659
  - logs/run-native-int-v2-01.log sha256=8f02288cd79e00a54241dcfd337218547a1c4617927333cd1c445a28bd7c2076
  - logs/run-native-int-v2-02.log sha256=9d7ff91df78be93c44dca6e57a28737fc224a14f412648478aa4dc5698a8f9d3
  - logs/run-obtain-001.log sha256=1af986cc43926fd7b92a3e176e55c664f50783039b2667929f74a4e90809a19f
  - logs/run-sens-call.log sha256=0ed1acb5ef11f03768e49ec2ff313c872fa722ada356608bb2dd947e7c2c0c34
  - logs/run-sens-nocall.log sha256=bbb63dd3ede5550dddccfd31cb4298ef8c2077ec59a51466d95f8d3a90ff6a97
  - logs/sensitivity-summary.log sha256=3995a995cfec8288843078884b34e6776bdb28f1c5e1fdf2a689715f2d2bc5b8
  - logs/task-start-compat-step30.log sha256=f05e9fb63eb5d4d4c053be2d4460fea94d5da5e41bf77647906f407d891d79e0
  - logs/unsupported-summary.log sha256=cb17be50fdf259f4f5d92248860291721da7ba96630fb60ff7326691a1479291
  - logs/verify-step30.log sha256=0152bb2dac245eeae2fd1b2aebe8d9fe7da9940b00908b53feb264f18d8d5aef
  - logs/first-failed/build-host-completed.log sha256=bb7c420d0f9d1e6331c0b955cdb8731d8b69f4989ca2bebefbd1b271c15fe76e
  - logs/first-failed/handoff-summary.log sha256=ca0e05c172aa9ac042dc537a774cbacbe720df2d2aa86718ac26a184d2967922
  - logs/first-failed/regression-inline-001.log sha256=f119f4f14a549bbf73a04a3be9588f072dfd9908d3dfe258845f1676cfbd0b4a
  - logs/first-failed/run-after-001.log sha256=71c4396784272b04fd04db6a04eacbd5e3cee4260fceeb05c740b3416ba447ed
  - logs/first-failed/run-inline-001.log sha256=8aef06201cae062f0d71d406da914afcf7b858b36421550eccafb118bbeaa0a5
  - logs/first-failed/verify-step30-firstpass.log sha256=b08b81af0fed29452654b8837b3164361aa6c2dbba2c058e1483b98a523ec659
- Evidence pointers (full logs under evidence root):
  - observation-step30.md — claim protocol (single cmpxchg, seq_cst flags, deferred/claimed/refused/retired stages), three controlled orderings with inline distinction argument, lifetime/retired ownership, controls, predicate receipt, preserved first failures, limits/non-claims.
  - logs/run-after-001..003.log, logs/run-after-seed0.log, logs/run-after-seed10.log — after-ack traces (ack deferred stage5, loop while pending, completion claim origin=1).
  - logs/run-before-001.log, logs/run-before-002.log, logs/run-before-seed0.log — before-ack traces (completion deferred stage4 outcome=1/acked=0, ack claim origin=2).
  - logs/run-inline-001.log, logs/run-inline-002.log, logs/run-inline-seed10.log — inline traces (continuation between bridge register enter/exit on registration TID, deferred before suspend, ack claim origin=2).
  - logs/handoff-summary.log — all pending/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/register/token/claim).
  - logs/regression-*.log + logs/regression-handoff-summary.log + handoff_predicate30.py — same-executable predicate: pending traces exit 0 by mode, control traces exit 1.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-inline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/handoffawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first runner/verifier failures.
  - logs/verify-step30.log — 241/241 PASS; logs/compat-step30.log, logs/task-start-compat-step30.log — backward-compatible PASS.
  - do-report-step30.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose the route and the handoff boundary); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim.
- Exactly three controlled publication orderings are exercised (after ack, before ack with a deferred claim attempt observed before the ack, and inline inside the still-unreturned registration call with the gate completed by the host from within that registration callback on the registering thread). General completion/cancellation/release/destroy races outside these orders, failure and cancellation paths, GC stress/concurrency, arbitrary CLR scheduler behaviour, and measurements are NOT asserted; the claim synchronization argument (seq_cst store/fence/load plus a single seq_cst cmpxchg) is made only for this controlled path.
- Migration is NOT claimed for the early/inline paths (in before/inline runs the ack-path claim resumes on the acknowledging thread; a TID comparison there is not migration evidence). Migration proof remains the accepted Step 29 slice, which this step does not reopen or transfer.
- Retired-token refusal is by bridge pointer-value registry: a retired pointer value is refused without dereference, and a newly created live token removes a reused address from the retired registry. The general ABA case (stale pointer aliasing a later live token) outside the controlled path (no token is allocated between release and the probes) is NOT proven.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `after` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main pending traces plus pre-/post-lowering IR.
- One token/handle cycle per process in this prototype; the live reprobe after done is a diagnostic claim-guard probe, not a delivery mechanism; host event waits only observe outcomes after gate/ack and do not deliver resume. The link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine code, as in Step 29.

<!-- end CHECK handoff -->
