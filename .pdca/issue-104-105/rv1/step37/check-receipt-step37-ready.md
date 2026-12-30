# CHECK receipt — Step 37 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=37/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-37 freeze checkpoint pair (N=37/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 8c204f5928363c32ea9dbb80311818f2662e976e60a17b3543e17e3b1c9d6020 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1690697/1690697; mtimes 2026-12-28 02:09:02 +0500 / 02:09:05 +0500.
- Git: ahead 6 (steps 31–36 local commits, not pushed); only status file modified-uncommitted; no step-37 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 8c204f59…1c9d6020, superseding 85db056f… pair.

Proceed with independent CHECK of the frozen step-37 candidate (two simultaneously live operations: each received only its own result with overlapping deliveries — seed=7 operation 118/1122, seed=0 operation 111/1115 — exactly one claim/resume and exactly-once cleanup per operation; executor checks 316/316 as reported). No commit before acceptance; no push/PR without fresh approval.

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


## PLAN Step 37 boundary (complete, verbatim)

# PLAN — открыть шаг 37: конкурентное завершение двух независимых CLR Task

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и все исходные критерии #105 сохраняются.

**Принятая опора.** Шаг 36 закрыт (`N=36/r=1/n=1/3`), чистый HEAD `5a43431cae97dc75780af9811b8f491644aee68b`. Приняты два управляемых порядка конкуренции callback и teardown **одной** операции. Дополнительное свидетельство закрыло вопрос времени жизни ownership record без изменения кандидата. Это не проверка нескольких одновременно живых операций и не общая гарантия безопасности реестра.

## Результат и приёмка шага 37

**Один воспроизводимый сценарий concurrent completions:** в одном процессе две сгенерированные из Kolt корутины ожидают два разных pending `Task<int>`. После подтверждения обоих yield попытки доставки успешных завершений перекрываются, и каждая корутина получает только свой результат. Это не повтор гонки success/cancel за один Task из шага 33.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-MULTI-COMPLETE-1` — из `105-P1..2`, `105-E2` | Обе операции одновременно находятся в pending после подтверждённого yield и используют общий экземпляр CLR/native адаптера. Попытки доставки двух реальных завершений входят в протокол на разных OS-потоках с наблюдаемым перекрытием. Сериализация внутри защищённого участка допустима. | Исходники, generated IR и события запуска связывают два Task, две операции и границы обеих доставок. Два последовательных callback или два независимых процесса не засчитываются; одновременное выполнение внутренних атомарных инструкций не требуется. |
| `105-MULTI-COMPLETE-2` — из `105-T`, `105-P3`, `105-E2`, `105-D1..2` | Каждый managed continuation через native C ABI trampoline и свой opaque token получает единственный синхронизированный claim для **своей** frame. Каждая корутина возобновляется ровно один раз и выдаёт один правильный нативный результат. Входы и результаты различимы так, чтобы перестановка сохранённых значений или результатов Task была заметна. | Зафиксированная при исполнении связь Task → token → frame → claim → resume → результат отличает правильную доставку от перепутанных операций, повторного resume или потерянного исхода. Порядок завершения двух операций не фиксируется. |
| `105-MULTI-COMPLETE-3` — из `105-P3..4`, `105-E2` | Каждая операция сохраняет собственные rooted handles и frame до последнего использования. Завершение и cleanup одной операции не повреждают другую; ресурсы каждой освобождаются однократно, без concurrent resume/destroy или использования retired token. | События владения, последнего доступа и освобождения различимы по операциям и наблюдаются до выхода процесса. Рецепт содержит фактические команды, версии, target и exit codes. |

DO выбирает способ получить перекрытие, CHECK — доказательство. Сохраняются прямой resume без libuv wakeup, polling, синхронного ожидания, выделенного ожидающего потока или Kolt scheduler и принадлежность loop-affine работы владельцу loop.

Вывод ограничен двумя проверенными успешными завершениями. Шаг не доказывает общую потокобезопасность реестра, ABA-безопасность или forced GC при конкурентном cleanup. Разные TIDs продолжений не являются новой приёмкой миграции. Измерения и смешанный синхронный прототип остаются открытыми; **#105 не завершён**.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций и публикации. Outgoing ACT фиксирует **`N=36 → N=37` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 37 с `pdca-dotnet`.**

## Cycle brief

mode: candidate

- Packet kind: Step 37 candidate freeze, READY receipt (freeze pair attested by primary; dispatch CHECK from this receipt).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 5a43431cae97dc75780af9811b8f491644aee68b.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 37): .pdca/issue-104-105/rv1/step37/.
- Counters (from status): N=37, r=1, n=1/3; contract rv1. Step 36 closed N=36/r=1/n=1/3 @5a43431cae97dc75780af9811b8f491644aee68b preserved (accepted only two managed callback-vs-teardown orders for one operation after confirmed yield with overlapping attempts, plus ownership-record lifetime evidence without candidate change; neither proves multiple simultaneous operations or general registry safety; 105-TEARDOWN-RACE-1..3 met, #105 whole NOT accepted, campaign not done); outgoing Step 36 writer ses_d46c42e5affeWyKXm1lz4mKQpO idle/manual, no live handles. Step 37 opened by fresh sole writer ses_d46b0cd5cffePXPyCwh60lsI1q against primary-attested boundary pair sha256 85db056f873947f8e7bdc3a417c3de7838e10eaa38c09e21d251b3e1f4662a10 (cmp exit 0, 1666142/1666142; superseding f3f51c35 pair). Defect history for Step 37: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §5 and logs/first-failed/ (shell redirect miss before logs/ existed, candidate not run, rerun after mkdir; pre-run predicate-smoke anchor fixes, instrumentation only; verifier first pass 314/316 failed its preservation check and the host-gc-source-order anchor, snapshot preserved in logs/first-failed/verify-step37-firstpass.log, verifier anchor fixed, candidate unchanged); campaign history preserved (accepted teardown-race Step 36, gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged).
- Form/scope: pdca-incremental campaign, Step 37 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Two genuinely generated Kolt coroutines simultaneously pending on two distinct real CLR Task<int>s after acknowledged yields in one shared-adapter process, with overlapping delivery attempts for both successful completions across distinct OS threads (serialization inside a protected section acceptable), each Task -> opaque token -> frame -> single synchronized claim -> exactly one resume -> native result delivered exclusively to its own operation with distinguishable seeds/results so a swap is detectable; each operation retains its rooted handle/frame through last use, cleanup once with no interference, no repeated resume/destroy or use of a retired token, no lost wakeup; loop-affine work only on the loop owner; direct CLR continuation -> C ABI trampoline with no libuv wakeup/polling/synchronous wait/dedicated waiting thread/Kolt scheduler for delivery. Credited only for the two verified successful completions: no claim for simultaneous internal CAS execution for Task sources (ownership decisions are serialized by the bridge mutex, which is the protocol; overlapping attempt intervals, including both continuations simultaneously inside the protected section, are the credited overlap), migration proof from participant TIDs, general registry safety beyond the tested paths, ABA/token-pointer reuse, GC overlap, measurements or a mixed synchronous prototype. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-MULTI-COMPLETE-1 from 105-P1..2/105-E2; 105-MULTI-COMPLETE-2 from 105-T/105-P3/105-E2/105-D1..2; 105-MULTI-COMPLETE-3 from 105-P3..4/105-E2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Candidate identity: compiler `compiler/kolt_multi_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d byte-identical to accepted Step 36 (ownership-first @kolt_resume_token, single cmpxchg claim point, cancel/fault/success branches retained; one cmpxchg in pre-lowering sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b and lowered sha256 617ea8c7d214e7840c7956b3ab4f2260672fc5909151dc2cf2aa078f4718f544 IR); bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 byte-identical to accepted Step 36 (pointer-value ownership control records under one recursive mutex+cond; refusal paths never dereference the token); host `host/Program.cs` sha256 00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0 derived from the pristine accepted Step 36 host with the multi branch added; new fixture `fixture-multi/Reader.cs` sha256 1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841 (same ReadAsync declaration, distinct pending Task per invocation slot, CompleteSlot control surface, no .Result). (2) Both-live binding: two caller() calls on loop owner A yield two distinct handles/tokens/child+parent frames bound by tokenParent/tokenChild per operation; single is_completed completed=False per operation, registration once per operation (registrations=2), probe_before per token on A (tid=A, seq=1), genuine suspension of both (WaitingForActivation, claim/result/outcome/acked=0), liveRoots=2; both yields acknowledged (HOST_MULTI_ACK1/2 acked=1 outcome=0 claim=0) before 3 loop dispatches observed Pending for BOTH operations (claim=0/0, continuationEnter=0); HOST_MULTI_BEGIN_COMPLETIONS binds both acknowledged live operations (liveRoots=2) before any gate; only then A completes slot0=111 and slot1=222 (each ret=1). Task objects are distinct real CLR Task<int> objects in invocation order (TaskAt(0/1) same-object, taskIds 1/2). (3) Overlap: each actual CLR continuation enters MULTI_ATTEMPT_ENTER (beforeTrampoline=True) on a distinct pool OS tid (neither is A), acquires ONLY its own token ownership (OWNERSHIP_RESUME_ACQUIRED seq=1 and seq=2 in some order, state OPEN->RESUME_HELD), and holds inside its own resumed frame (MULTI_RESUME_INSIDE_ENTER ownershipState=1): the first arrival observes bothInsideSignaled=True only after the second has entered, the second is held until the first trampoline returns (firstDoneSignaled=True). Predicate/runner/verifier require the second acquire AND the second inside-enter strictly before the first TASK_RESULT_EXTRACT and the first MULTI_ATTEMPT_RETURN, and the second acquire strictly before the first ownership release — a sequential second delivery fails. Decisions are serialized by the bridge mutex; simultaneous internal CAS is NOT claimed. (4) Per-operation delivery (105-MULTI-COMPLETE-2): op1 extracts only its own Task value 111 and returns seed1+111; op2 extracts only 222 and returns seed2+222 (seed7: 118/1122; seed0: 111/1115), each with claim=1 resume_count=1 origin=1 exactly once, CORO_PROBE_AFTER seq=1 on its continuation tid with the same childframe as its probe_before, antecedentSameObject=True against its own Task snapshot, ownershipState DONE=3 after its generated release; live reprobe of each token returns only its own result with claim guard refusing a second resume (stage9 x2). Swapped results (1122/118) would fail predicate and verifier. Completion order is not fixed (seed7: op2 acquired seq=1, op1 was inside-first and finished first). (5) Lifetime/cleanup (105-MULTI-COMPLETE-3): each generated segment releases only its own rooted handle exactly once (allocRoots=2, releaseCount=2, second releases 0/0, liveRoots=0 before exit); loop owner A destroys child+parent of each operation exactly once (destroys=4, all on A), op1 cleanup first with op2 result/claim/frame snapshot unchanged afterwards, then op2 cleanup; tokenRelease exactly 1/0 per token (bridgeTokenRelease=2); retired probes of both tokens refused INT_MIN (resume+ack, stage10 x4) with retired claim snapshots 1/1 unchanged; no concurrent resume/destroy and no use of a retired token. (6) Controls earn no multi credit: retained own-resume/own-teardown Step 36, gc Step 35, late Step 34, sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same libmultiawait.so; fastcompleted claim=0; obtain Task-only. (7) Same-executable receipt: multi_predicate37.py sha256 0c59d52bb93ebeebd7f4a3d0bd0ff792b586695793518dcf70d51a46a2cb2b6f accepts multi traces only under mode=multi with seq/index overlap, per-operation Task/token/frame/TID binding, own extract/return values, exactly-once cleanup and no-interference snapshot, and sequential/race/late/gc/own traces only under their modes, rejecting all cross-mode multi traces and the fastcompleted control (15 accept / 28 reject in logs/regression-multi-summary.log sha256 d1d18a91375393f181c9e30564f19226cfddaeab7adee208d89fbfc33ffe94a7). (8) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (9) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (10) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no new .NET API beyond those already used by the accepted host code was introduced (no separate Context7 query required), codegraph consulted first for production C# symbols (production untouched; .pdca prototype not in index, facts verified by reading/compiler). Steps 24-36 artifacts hash-checked unchanged (runner pins + verifier §1, including Step 36 compiler/bridge/host/fixture pins). (11) Preserved DO dev failures before freeze: shell redirect miss (logs/ absent, candidate not run; rerun exit 0); pre-run predicate-smoke anchor fixes (HOST_MULTI_BEGIN prefix match, destroys REFUSED filter; instrumentation only, before the formal runner); verifier first pass 314/316 failed only preservation + host-gc-source-order anchor (multi LOOP_DISPATCH_EXECUTED found before the single-op ack in a global find; verifier search anchored after ackResult, candidate unchanged) — snapshot logs/first-failed/verify-step37-firstpass.log sha256 5a109ce37420700141a85a81b34ab52ccd4112ebcb4b019756c4f49fc1d4cb73; final runner exit 0 failures=[], final verify 316/316 PASS (logs/verify-step37.log sha256 85f86e3b176e47616823720f1df8dfaaf4604dd06a4c4089ff57c1efd35e6b88), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d46b0cd5cffePXPyCwh60lsI1q. Independence is driver to verify.
- Frozen candidate pins (sha256):
  - observation-step37.md sha256=eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40
  - do-report-step37.md sha256=94c906b8a7df5c13c5a2822780d766a3750d9be72ede2d7001e19fe5247b8b67
  - run_step37.py sha256=ba1d64db05b344ffe1c2c66b552abf497d19acd33a9670eff4e730ae265dba61
  - verify_step37.py sha256=e9295c754c014f91a796dac337aa17e78eb4c40aff47fcd9da748e3e58d5868e
  - collect_compat37.py sha256=40d73e0718d7420e98b3b7e5314b5f14ec03721ed9efc65b9dfc1687d48d80b1
  - multi_predicate37.py sha256=0c59d52bb93ebeebd7f4a3d0bd0ff792b586695793518dcf70d51a46a2cb2b6f
  - open_status37.py sha256=df2201f96c20aebece1883518d0297c922525053ef01a647f8cbfe26fc089f5c
  - scaffold37.py sha256=035f15beedb3946ed929ed60995089e502bd065d2bb00cabe3d59908c2ee8874
  - adapt_packet37.py sha256=e2d1300ea4e06eb83c36e7d7eca4ea45fb3c72632f3b8bd0542cd1e11f7ab4e8
  - build_packet37.py sha256=7e44c9a7ad6fcbe61087bb9680777ac45ea78a177840f59e7993d9552541ef0f
  - compiler/kolt_multi_native.py sha256=7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d
  - bridge/bridge.c sha256=b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  - host/Program.cs sha256=00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0
  - host-completed/MigrationCompletedHost.csproj sha256=c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
  - host-fault/FaultHost.csproj sha256=25b197d736ed22fa76a912f3648ab91041a2ac0b5018afb4851f2ea094b26abc
  - host-cancel/CancelHost.csproj sha256=37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
  - host-race/RaceHost.csproj sha256=9f8b4ca1e80a40bc13e28076570c7da800aaf122d86d45733f325bfc971a384e
  - host-multi/MultiHost.csproj sha256=80810774ce009e229a253f3d5ce78ed55909f5b3bac7056bbe1ba51135729d8a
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
  - fixture-multi/Reader.cs sha256=1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841
  - fixture-multi/InteropProbe.csproj sha256=652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
  - inspector/Program.cs sha256=8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
  - inspector/Step37Inspector.csproj sha256=bae9e091577981d613eaf0346bf377bd4fb1e92197a7d1ca957b23e098ed49ea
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
  - build/int-v1-lowered.ll sha256=44c82dd9525519d5e1482f6c831415ab5af9a71c71530c5ac3f53d022d940836
  - build/int-v1.ll sha256=6dbda058c30dd010e39e2f83bb29db9be91e38efdbda8bbf8abb14c60ff2e0c4
  - build/int-v1.o sha256=fa2e868fcce61b941cde39864d7a4607fddc586500d6b5709d9699e6e484453d
  - build/int-v2-lowered.ll sha256=d7db4780e89e877d476d1b4ce78672d390523c0d47401725ad58e035fc971865
  - build/int-v2.ll sha256=551d01341ddbb7a8ec6811b172984bbb35fac9cac9cfc0b0faad0f9e53ced4ab
  - build/int-v2.o sha256=1358c36bf47f412fd38adac630741c9ed579f1b1ac5a7cf6aea93020944c2beb
  - build/libmultiawait.so sha256=6397c896c9e8affa777a0c81493de5437014b1b837b54c77fee83d77a64ebb32
  - build/metadata-descriptor-TAMPERED.json sha256=5f45df06af8c72029eb0c27ba21cb0680365ba9d931ebc92130906e2b80d467d
  - build/metadata-descriptor.json sha256=222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308
  - build/migrationawait-lowered.ll sha256=617ea8c7d214e7840c7956b3ab4f2260672fc5909151dc2cf2aa078f4718f544
  - build/migrationawait.ll sha256=541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b
  - build/migrationawait.o sha256=a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9
  - build/multiawait-capability.json sha256=e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
  - sensitivity/preserved/call/fast-capability.json sha256=f29ef651aa66711f98eac969c795a736316e3742b3b1ba01d928761dbb2d61c4
  - sensitivity/preserved/call/fast-lowered.ll sha256=43490962c1aebdd86e62406fc10f78920ed624def5d9a3230895a8686dcaf94f
  - sensitivity/preserved/call/fast.kolt sha256=40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
  - sensitivity/preserved/call/fast.ll sha256=3c07caa0657f20bb74b220181286df4f548fbcc9f93b2ca7b2d639a0e383bb2a
  - sensitivity/preserved/call/fast.o sha256=b978671e9fad7bccd7232c0a70f2a0029af45dfb68ccc8fe1aeb835347d406c9
  - sensitivity/preserved/call/libmultiawait.so sha256=65ec9e41c63d7ec9402a5c75490cb5a066531e2234c9b722d88c62f6c21a929e
  - sensitivity/preserved/nocall/fast-capability.json sha256=05a8ba557176978c94f5d4681e97805953ee37bfeb803b010c4b7947a5b46f2c
  - sensitivity/preserved/nocall/fast-lowered.ll sha256=bf0bc50ec97bdf7b45fcf94883479a71968e7be3b5a6349cf7ac66b239e8ff9e
  - sensitivity/preserved/nocall/fast.kolt sha256=7e726be4f728df094e6ccb3ca80acb71b84e3ca0ec0cc692c947c4883253281a
  - sensitivity/preserved/nocall/fast.ll sha256=82b6081df3d3fe5cad4bb7e94fa95585cd29cb1d84fd032c550920b507f76a52
  - sensitivity/preserved/nocall/fast.o sha256=27ddea46c569e31755365d1c37c60d88383eb7d1c660418239a5935fa451dec8
  - sensitivity/preserved/nocall/libmultiawait.so sha256=592718cd4abc3d63214cc7dbed024cb107285cfdf314dd94ecc44b5436b94913
  - logs/artifact-manifest.log sha256=7bd45da37b0774ab74311ac7c7c1a3e1aecba34d516409b0bb623055eea97165
  - logs/build-fixture-cancel.log sha256=56f6c975224718d6dbc586a8e7e46173601c020181f607c9a32b0316c527fd83
  - logs/build-fixture-completed.log sha256=a4b25dc96a027f37a919d5ce58920e0693c3ee1f1ade041c074c64c3206ee355
  - logs/build-fixture-fault.log sha256=fa19230a4f5a90c00793bf93bd0fe94dfd367ff87731240db51a613beb94b910
  - logs/build-fixture-multi.log sha256=55940f6e4437c8ad5ab1b9d66677271b22cee787ce7c72a4b78719fde1d279f4
  - logs/build-fixture-pending.log sha256=f8aeb31bbc2c2fa057477ee442d2486050bcadd1929fc3811d755dc6c058c8c3
  - logs/build-fixture-race.log sha256=aeafd27409d782a418fd0425564002dcb792898731ff66853b6079ada6a2fd81
  - logs/build-host-cancel.log sha256=1dc3b7b5b15db37341410f5d7bb6d97755ea5fb3ca2c89fa48db13fc74d72465
  - logs/build-host-completed.log sha256=17e9ea8bc6decedf0bc23fc39378006c932c1f644cd2ad393191ec78ba2d0f8f
  - logs/build-host-fault.log sha256=52735d452bb50209ca15d52ee29547a67b26ec696b232b8635b6f4193471b11e
  - logs/build-host-multi.log sha256=37aca20af6f495bc9c8e70ef84ffd27fb767b212ad273425d9c9bc4a40266c14
  - logs/build-host-race.log sha256=109d5ba79f201cd4da544ff49598f9d3ed35b9efdc79d1bdd082c984747a6f17
  - logs/build-inspector.log sha256=6388696663fbec608f069b6b205263e3036da613b2e703d24c520be499d44624
  - logs/compat-step37.log sha256=e56d98936ce03d7489a6725733df5460e457d24dda7e507efe6357c21fade08c
  - logs/compile-int-v1.log sha256=d138606b80a32f65d4fb74cb5944856ca3716e2c92b4b454ea0ae6eaf80367cf
  - logs/compile-int-v2.log sha256=8d2f9b22e6bc4f483b2c7bd8c34ea300bbfa60da3258f37c57fd169d2c9f108a
  - logs/compile-migrationawait.log sha256=93fcee714c93f8d258595eebff774e394ec5e83bd383e242e683eb8e676d6bb2
  - logs/compile-no-metadata.log sha256=fa93a767f26c03c3668939b5c19b3f0ccb34d3d46c2c4e35bce6c41c0fbc7153
  - logs/compile-sens-call.log sha256=8f8cbfd59a5bb78dcd77b50d8f9b83a9fc39f4156edf5aa67091147e754c0a84
  - logs/compile-sens-nocall.log sha256=1641273f483e14f944301df6d9ae9acfe74a673cc452ec26f452a7e41d8ad031
  - logs/compile-tampered-metadata.log sha256=d1f17d1daf7674c6c671ce61864b7a0b5b56c69dc067a4f2bb68f1100e8d9828
  - logs/compile-u-await-in-return.log sha256=e41702b9b7b7a92cbd05d70a240ffecaca80d8052eeca8306597d2b868f57dc0
  - logs/compile-u-await-non-task.log sha256=e7dd2a72a5b1fe49999dd4ecbf410714cad2fcba5c3eaf6631b3546ed6bcd795
  - logs/compile-u-other-member.log sha256=2d87872065fc910a69afb51335f86be673d2b72e4df0c288d853c8ca2e3cb9ff
  - logs/compile-u-suspend.log sha256=61a9c82f606d3e5e51fc43ca4c040a0690a9eb786a4d70647ad78444c7d93977
  - logs/compile-u-suspending-call.log sha256=4a958e640105c007aab76ed69b1f0034d3d5c31021132a3216e96f3a80cc99f8
  - logs/compile-u-task-as-int.log sha256=baa072128fc1ca210559c174ee9b9b6a975fbddd52b89f3d92f598d90a4c1bf9
  - logs/compile-u-two-awaits.log sha256=f093fc9aaaf18d80acd71b1933c7992d83af0f063ad5d5520ef6989fb01c844f
  - logs/compile-u-unknown-call.log sha256=4768181237d3694a387a714307d24241d7e647140118b2fd84e1a90142cc4c88
  - logs/env-dotnet-version.log sha256=bd9be819836c2fbed41e6e7797d31e9dc0a61081877571e3f24e0c42f7c9b39d
  - logs/env-gcc-version.log sha256=d1a6fed22ec5b7e6ca88306bcfb402ee30ee53603f2bafc76708cd8d6c967fc0
  - logs/env-git-branch.log sha256=51e3bed2d7b8680750a7b7a7c5e7e9a76cf3714a4cb99e096ef1cd2ef8650278
  - logs/env-git-head.log sha256=79d345be9ec7b75fad667d89517d7f423e3a5425d52747fee4291e42182b1209
  - logs/env-git-status.log sha256=b90bae69406776f7ffc9cb9a96332ec969d96cc377690f85af2579f19be7de7f
  - logs/env-git-toplevel.log sha256=81130425bfee4c4d94620923324d164e5723fc5fb0e9854abc5cface7d7cfaa5
  - logs/env-llc-version.log sha256=6cede730a60e882892cb58858e96ecdf01a23ad10b61eb3a9306bf7381c0dbba
  - logs/env-llvm-config-version.log sha256=e634b76fe85ce052689ada94c705db28331ac344cffafb996ad1c3cfa0d2dcfa
  - logs/env-opt-version.log sha256=6b711ea195aabf218c735339e33eeab193ff5a0acd1c0b9e95db22f0bbf83488
  - logs/env-python-version.log sha256=c0302c0382b10337c3d9e0e2ea55fbf5a7592cd89ee7d2f8a87b9eced2474a3d
  - logs/env-tool-identity.log sha256=99cb137974a1d35be792a97b5c552119178e4f9e9a770972ad01100825cf0d9f
  - logs/int-summary.log sha256=3d34712eb6aeb66c40639b11c7334d83c50f96e60cd18bb9b59df52111a59147
  - logs/link-int-v1.log sha256=4cecd535b4aa727f0f329d8f8241d3d5c07d169c00789306a7ea3b76059beae6
  - logs/link-int-v2.log sha256=a1f45edb531a53fa1f0d06d1e2af10e92e164f01683d544cb521f72221c32e65
  - logs/link-migrationawait.log sha256=59aea13637138309db100b4698d97b83d260bd3f3868a94bc3cd16e49e4eea3c
  - logs/link-sens-call.log sha256=28a439e1e3ea6691a81d8b34087111e881016d5ed2944259de216701e9f07ca4
  - logs/link-sens-nocall.log sha256=0e051bca6acfc6c987c97aba1706823df41fb4c14405608d0a1323f29ecee690
  - logs/llc-int-v1.log sha256=7c71d35117822a701dbba3424ee7a3af056f234abd7b7a634395942a90f02183
  - logs/llc-int-v2.log sha256=0b09c112e55f6a19ae0f8b9472a23cdb2465dd51ac468318e70d2a69476cfe58
  - logs/llc-migrationawait.log sha256=d29f3fa879d6756bd3331d9f857de7c943190cc22ab5321ad9b3140f9fd10232
  - logs/llc-sens-call.log sha256=ef9f9a0754431b4a2df8a27d556acaa91db49074499a8beaddd801c00b06809e
  - logs/llc-sens-nocall.log sha256=109690566b89f0e96831975cc7f45dd9d4182b0f129f8273f33bbba8d9db821a
  - logs/metadata-blob-compare.log sha256=160f220232b4cc843afa43e5678b182dca6b5cb3be7d0a7ffa00ce2e2422422f
  - logs/metadata-inspector-cancel.log sha256=14d60d565e2ae81e3d71e25959f06b961de497a0db4169a7ebe5aaa93234b862
  - logs/metadata-inspector-completed.log sha256=132fe03a269864036d4c578bdfd9d93c896e6f6892157089f0a9451d8dbcdfa2
  - logs/metadata-inspector-fault.log sha256=04dbd93a8c28030d216b8107d55dd73fbc1d87c942aef6596bf4ecec92358dd5
  - logs/metadata-inspector-multi.log sha256=701d029a62ec98ac7f3d4bdbd90df23ab03ac488f2313e1b20edf4f9f25d88b2
  - logs/metadata-inspector-pending.log sha256=a073c7a7eae926a42bc94414023f95abef74de747e23689748d7d0bf019e0020
  - logs/metadata-inspector-race.log sha256=fdb15f1d4a44311ed72c099863202845517d2142ad7c8a8f59a5c92ff48f4862
  - logs/metadata-inspector-step24.log sha256=cfc0471699707252be8fa0b7ed800c591407c9ab4149ab7f9521155e011d0f0c
  - logs/multi-summary.log sha256=c71e75c7311b7bc01b7c226d123cd91db0ce5023bd3c2785d91490ecad7281eb
  - logs/nm-int-v1.log sha256=c6d14049b7e8764fa38ccc0ebc31126f2bc3776a33bb6345edc70a788d6282f8
  - logs/nm-int-v2.log sha256=1c2103f53ef818b4c91224486ace553f53055f37365bd6cb5c1fed038ca24cf0
  - logs/nm-lib-migrationawait.log sha256=ff2f4246143d66fcd1ac96ba43f3634981c978e5bc2fb0658745cf89b8333b19
  - logs/nm-lib-sens-call.log sha256=73ad883066c62592c1ddd877407ae89bbbc9a9f185306ca11eb5e47e8d64cf71
  - logs/nm-lib-sens-nocall.log sha256=0b1fb1c290894551007938b78c0e3f655181c2a0f467d6a1b91adba573b6be3d
  - logs/nm-migrationawait.log sha256=e877df2c97a5fcd5c59413195afa21556a46a339bb96b2be80aa6ecfdff36b17
  - logs/nm-sens-call.log sha256=eaa851b14608dc52ee0920a9b1da685eac5f8166f779819701c2bf07d9f69374
  - logs/nm-sens-nocall.log sha256=354b889e643dc7cf8c7238d10c5a294942a51c3e718623cd81115bc9f37ae12d
  - logs/objdump-migrationawait.log sha256=a3009d61497b8fcf3463592829ad802ad307e2e4593f71b9bc46c99e5f1b2161
  - logs/objdump-sens-call.log sha256=9ab8841b1e0eeb5ac053fa17502ba7ddfda7d74a2b8b2021d1138bc898793437
  - logs/objdump-sens-nocall.log sha256=8a63fd7207bd15276224adeddf075a11ec5fd10b207fbecedf08ef11d3c8f3b9
  - logs/opt-lower-int-v1.log sha256=695deebf4f79f1a21c4261353cc465dae918341c1280a3c69a892cd9bcffebed
  - logs/opt-lower-int-v2.log sha256=ec38e64be1dff8709315b5707d3443d91ac63f4a215040a62a3e985a92f0fd81
  - logs/opt-lower-migrationawait.log sha256=29bbcbedd89a33cd84a8334c8424123129ebcc83ef00c84c92edd7ac5d559cd6
  - logs/opt-lower-sens-call.log sha256=09c5b8caf3b408f9be94db8a9ac42f53cbc38e83252b464ca89db0b1c4338e20
  - logs/opt-lower-sens-nocall.log sha256=8f7af3e115baf374703dd75d72df398b6bd35ef8d8b00515e4b80400f557650e
  - logs/opt-verify-int-v1.log sha256=582006f501bd80e693e8afc45c5c90c1e68a50a6d98ef92769337c4e4926aba2
  - logs/opt-verify-int-v2.log sha256=e02b16d5aa1662f62a1f206de35a1e54f0f6dc774694de5bffb44d9c467c5101
  - logs/opt-verify-migrationawait-lowered.log sha256=83ecffbf65671790ecf358d1a3b7f2c26b3efdeaf2555a45782f3c4945780394
  - logs/opt-verify-migrationawait-pre.log sha256=84469b35bcf0c5b7e9cacb67279909bb66c0028413afcb02f8795cc07ca000ac
  - logs/opt-verify-sens-call-lowered.log sha256=eb9f36f17ed92a77f41a4e16debf162dcbc98f0b4af6ef44856a9b1ff0ba8513
  - logs/opt-verify-sens-call-pre.log sha256=7b58e74ab5b6c438896558e9250b65ade26a3ddad26f490abcdcce92668fbc2d
  - logs/opt-verify-sens-nocall-lowered.log sha256=20018b65e5c35c62392da1f414f62aa70ffbb95b2e5a0ae8bb44a7c0ee148a2a
  - logs/opt-verify-sens-nocall-pre.log sha256=aab9ce7ece66601d940948a0280efbb78ca72deccf40cd2e0863703c5f0f90a2
  - logs/regression-after-on-gc.log sha256=faa61ffe7fc6cef5cf18badea96cd44051c1628ec08e9c1c0fa93593075c64a2
  - logs/regression-after-on-late.log sha256=ce96518442c2188d367022e0dc042ba1d21be88a9de7c47a453e5eceee04b14b
  - logs/regression-after-on-multi.log sha256=ed7c45ce145b5533d2d3d13e1d1b21c986552f4f862195dd144c052334501c3f
  - logs/regression-after-on-own-teardown.log sha256=b7d931e7dd7163355cf9211b1d788893375b8900a04686ca34d79d2ad874dbe0
  - logs/regression-after-seed7.log sha256=9b14630a98480d8f39643a011f04ca1f2be3f27a665a60c5ee61f44964d75aa3
  - logs/regression-cancel-on-fastcompleted.log sha256=4c65d3e1acae55f5304fa9cc91d4b33bb2de955260fe671db2ac633affbf6ac9
  - logs/regression-cancel-on-gc.log sha256=dc65ea1b5f54bf1192c95f4c0f098a565a67924865dbe7fad11cfe2c981348bf
  - logs/regression-cancel-on-late.log sha256=261d9d74ca6b2c4031bbd3347887600b7c6ba1036804d03b9ef2dfeec5237e9f
  - logs/regression-cancel-seed7.log sha256=466b79f484b67ab3fdb67fc2f6b8e70fb40bce2043be2aad96da345fe4be23c6
  - logs/regression-fault-on-gc.log sha256=ff2ebbf0e1222b5395921e142dd74ddfc5c3287a20d3b389dab7df04676bda24
  - logs/regression-fault-on-late.log sha256=c80ac0bf670c6a20b25c9913cd1f232e643990d8d8853aa4a1d522cfc354d06f
  - logs/regression-faultreg-seed7.log sha256=14b7d6fd7f6818e902c26d22a8a2ba107fad364ee5911f17e2d30acefc80c5b9
  - logs/regression-gc-on-after.log sha256=7e85020f3f4736f76aa1c0b52dab380149264cb56c21c9a4d093da4f5937b924
  - logs/regression-gc-on-multi.log sha256=e421fda730a412b05c94ee6c26f20e00ed094e7da24ab47433a18539633bd735
  - logs/regression-gc-on-own-resume.log sha256=3f750d1a862abc7f410dd56bc602bb1b929d9065954ddc958ef920b968d778c9
  - logs/regression-gc-seed0.log sha256=529834cb2cca9b9c670b6e4b92214a3d4b15d099f73cff859812df5426494e23
  - logs/regression-gc-seed7.log sha256=3045d7588bdaf5cef75354e6d61141b2c9836798c87bc1e8afaf589e9bb7983b
  - logs/regression-late-on-after.log sha256=55f64029541858a3bf7469b37f7fc0850d19323abde158d70dda8f7161430335
  - logs/regression-late-on-cancel.log sha256=365a9224e9bd8416a7c7bd0cc7f57030aae2e29d87fa378ef4d706e6292e6067
  - logs/regression-late-on-gc.log sha256=97cdbf9b85ab978d1d79d654d375b0879106cc68acec2c01cd4a26044f317c98
  - logs/regression-late-on-multi.log sha256=e8ea3b02f0ce3d29d65087be16d64401b790509e9e54d7b7c89a40aebe26aa30
  - logs/regression-late-on-own-teardown.log sha256=786e4c91b270ffc4844da8042ff246f89c2742deaa90492ea0623b6361292f81
  - logs/regression-late-on-race-success.log sha256=903d7100dd13b2baac4e86e4a5211c836125ce6d9e2e5dffe8ca15cab3ffedd7
  - logs/regression-late-seed0.log sha256=b66fdc0bbc3f2266c0bb86f951a7c37a5e4dfb601ccac74006061f748db19fcf
  - logs/regression-late-seed7.log sha256=6728d1e2fbe6244ef4b3348c4485ef92d420df04cc686a327e6a98580adb18be
  - logs/regression-multi-on-after.log sha256=4e94a7f1f7cca911d9565b54bf8dc93c6bd432cccbeaa8c40c86dc1b0ffaed5d
  - logs/regression-multi-on-cancel.log sha256=2e9fd792bd29ffef9b8854915ba12073157c96e51163729b38a65f8b3954023c
  - logs/regression-multi-on-own-resume.log sha256=956913ac504a21c7114ec51d6bea0ebccb55a854f42b7c2835dc82a8af33e5d5
  - logs/regression-multi-seed0.log sha256=db7ee767df22136332ea29652f9448bbda364fef56732dba637f904e2746da23
  - logs/regression-multi-seed7.log sha256=6ee19e371ad6f87284bac571b118de2ef89de150b4ab793de56934fdc62d452f
  - logs/regression-multi-summary.log sha256=d1d18a91375393f181c9e30564f19226cfddaeab7adee208d89fbfc33ffe94a7
  - logs/regression-own-resume-on-gc.log sha256=1bfa5c19238ca8eb4b8288c2216f1aa99921bb8ff7626639745b9f185ed8cd5a
  - logs/regression-own-resume-on-multi.log sha256=acced9b754580beff7fac4c89e3734aa9a0ebcc531560f83008b37c59cf6f2b2
  - logs/regression-own-resume-on-own-teardown.log sha256=2e6cebaede83d7da392118fdcaeeef0502cb6375bc7c3fa66337f74e6666c56d
  - logs/regression-own-resume-seed0.log sha256=96e75a3b131100f1c2d175ffb0906fa789113c249275456e88f9435117b54dba
  - logs/regression-own-resume-seed7.log sha256=aad346a3cf20a760e905fd459b3b6e9f8f978a562e569f342ae393fdf70491d0
  - logs/regression-own-teardown-on-after.log sha256=d5291d981f48359b077d921625ad50871c9e9415cea8e1c153eee54601ec1836
  - logs/regression-own-teardown-on-late.log sha256=ab7d2ec8f6e871a3d3f785f73ea6ec7591318cde30212df082c1d2d6da40e554
  - logs/regression-own-teardown-on-own-resume.log sha256=12fb9b8330f2abd23d58beeba924661bde875bba392a5f7e757dbbb1fb796d0c
  - logs/regression-own-teardown-seed0.log sha256=c8269346616c9351934ae9ce030ea9b82727fa863125783770eac70948a91790
  - logs/regression-own-teardown-seed7.log sha256=76b8d5f8474206e607334fef44357bde698ae8d22d5c5399879f48e0a4b15b7d
  - logs/regression-race-cancel-seed7.log sha256=13f5a9093ac2c8623160e9ecd244b8c93b0410f70bfe84619bb3735ddbe3d146
  - logs/regression-race-success-on-late.log sha256=6f13ec7c6e76548393eb490a601a6cc0748fbe4fc665d6c30dad9736ed9c7861
  - logs/regression-race-success-seed7.log sha256=30d66405e0f2928ced4a5e898eb11e0891a8505c35928d4b58e64763724ae6fb
  - logs/run-after-seed0.log sha256=22041db2a17b00fec481e8765e002b3654baa602e4381f9f1cfb9337d6262913
  - logs/run-after-seed7.log sha256=4482dd5aa4ed42882e18b020573cfc89dcc6cd3d5f905a38dd3bbe45d1cb95ec
  - logs/run-cancel-seed0.log sha256=94c8da9f17a3c27ecf535e1e79296a223e430f9258ef0c8ea34e7c70c0fb32ef
  - logs/run-cancel-seed7.log sha256=7f1b904c64d68c1e80de3852ee92c0b1143eebf2dae1b88ff7d8dc91ceffb70f
  - logs/run-fastcompleted-001.log sha256=65a768ea0d3e5c78a90c52a67444460ee11b780787acb4875bf4e19561c42379
  - logs/run-faultreg-seed0.log sha256=da03770248482e25334ce9ce6af82c5d0290c94a060f94a117073a606bf4ec0c
  - logs/run-faultreg-seed7.log sha256=730946dd4a8bf1bd03f2bf5d38faeb1e81332349a8b9de9150bbfe57db69c4d6
  - logs/run-gc-seed0.log sha256=afe3b9a7110fb5cb3cb572ba828492acf2a8bfa68c33cfaf6c4a5593e1110bff
  - logs/run-gc-seed7.log sha256=7bfefb95ef99a71bdb09b283233bff5f4a5738332870567bd154b1bed5fc7854
  - logs/run-late-seed0.log sha256=b7ed415ede87ad04f63c0c48a6c22396a4fd8bc8f1babb1c1a29428a54fbb6a3
  - logs/run-late-seed7.log sha256=41e1e8ed488286a34e7bf9e4189334413f519fde773b475ffccbd9cf5129fdf6
  - logs/run-multi-seed0.log sha256=ce6f5f63038733f437bd7eaf4df9a492c949659afe7301e4563ac0e32a4c6a0f
  - logs/run-multi-seed7.log sha256=2b3614ca72e21dfb298692d6ccc5f62b9323673dd2d01d1c6388f6650ede8bd2
  - logs/run-native-int-v1-01.log sha256=2c9fc5c513e345720bb6111cfc0e63df6d35442daa8bfd47ae841d1426a6417e
  - logs/run-native-int-v1-02.log sha256=7ceb99fcf9f7948e3c592d76efd0d24390d6f62a954060520b59ce15515376f8
  - logs/run-native-int-v2-01.log sha256=239615bc77f4483c7b45929256be83a8e972d6fcd1b8695029798870b61e58ae
  - logs/run-native-int-v2-02.log sha256=fb4bcc1b63609d38785de078e173324bf420e2d58d60ca33b9cbe25c1432e55f
  - logs/run-obtain-001.log sha256=214027fd31b1bb936400d1b2ef42c54e18d4018684762d642bdff5d9ff12d728
  - logs/run-own-resume-seed0.log sha256=ae660e8e4b50166a80b1bcb04299fa7e4c46838d457bf139162799bba63919d3
  - logs/run-own-resume-seed7.log sha256=fd70c8ec9566c4f40da4a25c5c8381dc51288553cac37319f2581dd270e7d637
  - logs/run-own-teardown-seed0.log sha256=a28efa5bdd5798bc5cd13c6eba6ed75501a2d9b326c198e50a3c41deb98f3d34
  - logs/run-own-teardown-seed7.log sha256=411df4e427f3794e9487231297d9eceeb2afa9a5a57f20baf648bffc6889befe
  - logs/run-race-cancel-seed10.log sha256=df91311eb49a7d0052d906fd481ec809be9365abd87f30a692da50bd6d89584f
  - logs/run-race-cancel-seed7.log sha256=319132cf4e3a99a236da0e109e6155b504ad0d0e3da5344d1624ace522a29a13
  - logs/run-race-success-seed0.log sha256=cd170865c5027388c1e1e269d8999344272d9d3cadb126c9e61daef81812ee51
  - logs/run-race-success-seed7.log sha256=d5221aabd58ccf835042f58d2a6bacf594d985eca4184399286b403fb16b9471
  - logs/run-sens-call.log sha256=2a6fc97a52ccc311a87f86f6292c2b884e7a306568adf4cfca1bb94438a2ef3e
  - logs/run-sens-nocall.log sha256=ce14e56ad623f8a8f4c1f95dbaf031207f58c4d0dbcaa484868166aec134ffec
  - logs/sensitivity-summary.log sha256=20d37e653c9187559857158cfee55b15effbd8e334358a0f82d0cc774609b29a
  - logs/task-start-compat-step37.log sha256=109141a3ba91158939d74e6a4ec765155f36dcf9091ac0d2baeaf208ed6ece51
  - logs/unsupported-summary.log sha256=b73dab6b858efcf7ceec9c49967ead76f926ae0e8cb9c785bfe67600decb0b09
  - logs/verify-step37.log sha256=85f86e3b176e47616823720f1df8dfaaf4604dd06a4c4089ff57c1efd35e6b88
  - logs/first-failed/verify-step37-firstpass.log sha256=5a109ce37420700141a85a81b34ab52ccd4112ebcb4b019756c4f49fc1d4cb73
- Evidence pointers (full logs under evidence root):
  - observation-step37.md — multi-operation protocol (both yields/acks, in-frame overlap hold, per-op binding, exactly-once cleanup, controls/predicate, preserved dev failures and explicit non-claims: simultaneous internal CAS, general registry safety, ABA, GC overlap, TID-migration, measurements/mixed).
  - logs/run-multi-seed7.log, logs/run-multi-seed0.log — credited multi traces (HOST_MULTI_YIELD1/2 distinct tokens/frames -> HOST_MULTI_ACK1/2 acked=1 -> 3x LOOP_PROGRESS both Pending claim=0 -> HOST_MULTI_BEGIN_COMPLETIONS liveRoots=2 -> HOST_MULTI_GATE1 slot0=111 + GATE2 slot1=222 ret=1 -> MULTI_ATTEMPT_ENTERx2 distinct pool tids -> OWNERSHIP_RESUME_ACQUIRED seq=1,2 own tokens -> MULTI_RESUME_INSIDE_ENTERx2 ownershipState=1 both before first extract/return -> first extract own value (111 or 222) -> MULTI_ATTEMPT_RETURN own result -> second extract/return own result -> HOST_MULTI_OP1/2_OBSERVED tokenResult own claim=1 resume_count=1 antecedentSameObject=True -> reprobe stage9 own results -> cleanup op1 (op2 snapshot unchanged) -> cleanup op2 -> retired INT_MIN probes -> RESULT mode=multi result1/result2 claim=1/1 destroys=4).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 regressions on the same library (no multi credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 gc regression on the same library (no multi credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression on the same library (stage10 ordered refusal; no multi credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (no multi credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no multi credit).
  - logs/multi-summary.log — all multi/own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-multi-summary.log + multi_predicate37.py — same-executable predicate: multi traces exit 0 only under mode=multi requiring attempt-overlap seq/index evidence + per-op Task/token/frame/TID binding + own results + exactly-once cleanup/no-interference; sequential/race/late/gc/own traces only under their modes; all cross-mode multi traces and fastcompleted exit 1 (15 accept / 28 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-multi.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/multiawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass (314/316: preservation check + host-gc-source-order verifier anchor; anchor fixed in verifier only, candidate unchanged).
  - logs/verify-step37.log — 316/316 PASS; logs/compat-step37.log, logs/task-start-compat-step37.log — backward-compatible PASS.
  - do-report-step37.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

## Known limits (judge transparently)
- Isolated prototype route only, not the production parser/binder or stage-0 `koltc` (the plan expressly allows DO to choose how the overlap is obtained); the documented subset admits one await per function and one propagated tail-call parent, and the token layout / `task.await()` whole-initializer form are prototype syntax, not a language claim. Compiler and bridge are byte-identical to the accepted Step 36 candidate; only the host multi branch and the two-slot fixture are new.
- Only the two verified successful completions are exercised, simultaneously live in one process on one shared adapter instance: both coroutines yielded and acked before either gate, both actual CLR continuations then overlapped inside their own resumed frames on distinct OS threads (second ownership acquire and second inside-enter strictly before the first extract/return), each delivering only its own token/frame/claim/result (seed=7: 118/1122; seed=0: 111/1115). Resume segments are serialized by the deterministic in-frame hold, and ownership decisions by the single bridge mutex — that serialization is the accepted protocol; simultaneous execution of internal CAS instructions for the Task sources is NOT claimed and not needed for the verdict. Completion order is not fixed and earns no credit.
- General thread-safety of the bridge registries/counters beyond the tested overlapping-delivery paths is not claimed: the ownership mutex guards the live/retired/ownership registries used by the gate, while other bridge counters and token-field getters keep their inherited prototype behavior. ABA/token-pointer reuse is not claimed: token_create resets retired/control records for a reused pointer value, and the multi scenarios create no token after any release; retired-token identity is therefore not proof under reuse.
- Distinct continuation TIDs earn no migration credit; GC overlap, forced-GC-during-overlap, error/timing measurements and a mixed synchronous prototype are not claimed; own/gc/late/race traces are regressions only. The link step argv has no -pthread flag (pthread symbols resolved via the observed host libc, link exit 0) and recorded DT_TEXTREL as in Steps 29–36; portability beyond this host is not established.
- Same-path sensitivity caveat: the nocall control uses host mode `nocall` rather than `cancel` because the caller ABI differs (no coroutine entry in that library); identical argv paths/host binary are used, but it is not a single-variable runtime control — execution conclusions rest on the main multi traces plus pre-/post-lowering IR and the preserved verifier first pass recorded in the observation.

<!-- end CHECK handoff -->
