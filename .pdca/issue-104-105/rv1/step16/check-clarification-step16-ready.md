# CHECK clarification handoff — Step 16 READY (same checker; packaging only, no new runs)
Status of this handoff: clarification requested BEFORE any correction. The frozen candidate, the comparative report (`observation-step16.md`/`do-report-step16.md`), status, snapshot and attempts are preserved unchanged by this packaging; the original CHECK report is pinned verbatim and is NOT edited here. No tests/runs were executed for this packaging (hash/readback verification only). No external refresh, no commit, no publication.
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

## Overlay: pdca-coder sections selected for Step 16 (verbatim)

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
## Cycle brief
mode: clarification (same checker session that issued the pinned CHECK report; no recheck evidence round is executed by this dispatch)

- Handoff kind: Step 16 clarification packet (READY for the same checker; candidate unchanged).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks (exact refs, not retyped): TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198); pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4; external copy identical, cmp exit 0, 594844/594844; freeze log `../logs/external-checkpoint-copy-freeze-step16.log`; boundary pair dcf4d2a8… superseded — see ready receipt `.pdca/issue-104-105/rv1/step16/check-receipt-step16-ready.md` sha256 79c12e62689b9b23503f124bf1ad4627801e3ca20a1711c3d0d88651f6dce247 for the literal primary attestation, incorporated by exact reference).
- Evidence root (Step 16): .pdca/issue-104-105/rv1/step16/
- Counters (unchanged by this packaging; from status): Cycle N=16, Plan revision r=1, Attempt n=1/3, contract rv1. Step 15 closed N=15/r=1/n=1/3 (accepted @978340b2195bb5cee1ff4d907aa5d6066cce2027).
- Frozen ORIGINAL PLAN (exact ref, unchanged): `.pdca/issue-104-105/rv1/plan-step16-boundary.md` sha256 f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39 — criteria 104-DIRECT-OPT-1..3 at lines 9–19 (read the pinned file; not retyped or reinterpreted here). Global criteria unchanged in PLAN r1 (ref in status).
- Frozen candidate (unchanged; identical hashes re-verified by this packaging before assembly — HOLD on drift):
  - src/host.cpp sha256=f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f
  - build/run-001/o0.ll sha256=95624b05664a7ef95c92db004e8b2c03b4168cfbbfc3ca3369e24b9e062b3827
  - build/run-001/o2.ll sha256=b1e887f9c0777a9ea166d703d4861881ef13b620a72b9471fdee1a74e23fa125
  - build/run-001/o0.o sha256=ea72e7f681bb77f4d827dabde4b16a14270cffc4a1c96f82f990c64af258fd05
  - build/run-001/o2.o sha256=b711a61c655b1b2fe92036e0d38356441a85caa699fed7072cc642de793aa401
  - build/run-001/host-o0 sha256=043697d0c0abf1e77fb7bb626392338da152459febf0f997a758a5aa46081b38
  - build/run-001/host-o2 sha256=b82e7a517018c8cd0287b7c17d0d7ac065eb8a7853a3e0408442fc3e5b812e10
  - build/run-001/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - observation-step16.md sha256=0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf
  - do-report-step16.md sha256=e4bd292bed2672dd942c282595cbd94659502c25e280c6139c4f870bbba451b1
  - check-packet-step16-pending-attestation.md sha256=9d80e87e72d26c234ae5203244cecdc48be10f75344a98a92fd4e37ddf0d3a75
  - check-receipt-step16-ready.md sha256=79c12e62689b9b23503f124bf1ad4627801e3ca20a1711c3d0d88651f6dce247
  - check-report-step16-r1.md sha256=48f7333f6f7942420b67573c4782b7eba3ab125884d144274f4c4315b6d7bd41
  - run_compare.py sha256=47a5836214674a2d8fc6b2ee2a2dc11676aa0b68cbdd688bf1828ab6abf1a94d
  - verify_step16.py sha256=c8eda00ab420ef44c07912edd14db1b474856459cd48bbae118a98b4d2b889e7
  - probe_wrongseed.py sha256=55acffb7b5d3d471c50c655667177b5da1e6e236a29577fb7c512b0969a170ed
  - logs/run-step16-run-001.log sha256=f186f1fd6078ead7d857d9f5f5ebe25c7a1f231515508570cbc5ee7294e6503f
  - logs/run-step16-run-002.log sha256=372bb67b2735d7446123a22317af9b6c0ed63284135c972d34eab27daafa3572
  - logs/run-step16-run-003.log sha256=dc5e372a82b12ee31e06d17f2b8ceea4851a79a8b5c7d2f3a782d683283fdbf6
  - logs/verify-step16.log sha256=25b5e6640fe1dd7f71a1383d1a78f5253221fe0699e6add4c5c7a615aeff5635
  - logs/probe-wrongseed-step16.log sha256=82e814c125f411c59feb525e9009dc2a6cf1d39750d0d24691ff33a4bdf3d760
  - logs/compat-step16.log sha256=1f3868197125c864ec4f13d1aaf088f80b0143a22334b8ab600786212888fc8b
  - logs/task-start-compat-step16.log sha256=4670b2fcb407fdd2886ee9e4e345600742795f7960a59595eca9f8d3b147cef5
- Pinned CHECK report (exact source ses_d48479016ffendUnZECTlefGF6; pinned verbatim to `check-report-step16-r1.md` sha256 48f7333f6f7942420b67573c4782b7eba3ab125884d144274f4c4315b6d7bd41; reproduced inline below byte-for-byte from that pinned file):

## Вердикт: `not accepted` — шаг 16, `N=16 / r=1 / n=1/3`

Оба варианта работают, размеры кода и затраты на кадр подтверждены. Но сравнительный отчёт неверно указывает, где O0 освобождает кадр на измеренном пути. Это расхождение в отчёте, а не сбой корутины.

Критерии `plan-step16-boundary.md:9–19` покрывают заявленный прямой baseline, проверяемы и не противоречат исходному #104. Порога ускорения нет. Приёмка шага не заменяет приёмку полной матрицы.

| Критерий | Статус | Основание |
|---|---|---|
| `104-DIRECT-OPT-1` | `met` | Принятый post-lowering IR шага 9 подан в `opt -passes=default<O0/O2>` и `llc -O0/-O2`; верификация, линковка с одинаково собранным хостом и все шесть запусков завершились с `exit 0`. Трассы показывают реальное чтение 20 байт, возврат до callback, один resume с проверкой сохранённого seed, один cleanup запроса и один destroy. С seed=0 те же бинарники прочитали 20 байт, но сгенерированная проверка вернула `false` (`exit 1`, ожидаемо). `step16/logs/run-step16-run-00{1,2,3}.log`, `probe-wrongseed-step16.log`. |
| `104-DIRECT-OPT-2` | `unmet` | Сопоставимые размеры подтверждены: IR **17 924 → 5 784 Б**, `.text` **1 031 → 293 Б**, сумма корутинных символов **935 → 236 Б**. Spills сохранены; в O2 отдельное тело `.cleanup` отсутствует, но выделение кадра не устранено. При этом утверждение о переносе фактического освобождения из O0 resume в O2 destroy не согласуется с дизассемблированием и трассой. |
| `104-DIRECT-OPT-3` | `met` | В каждом из трёх прогонов на вариант после 20 прогревочных чтений: **100 аллокаций и 4 000 запрошенных байт на 100 успешных чтений**, то есть **1 аллокация и 40 Б на чтение**, без наблюдаемого разброса. Совпадение указателя `malloc` с handle и адрес вызова внутри `suspend_read` подтверждают происхождение аллокации. Layout отдельно: **40 Б, выравнивание 8 Б**. `run-step16-run-00{1,2,3}.log`, `verify-step16.log` (45/45). |
| Изоляция, совместимость, Git и checkpoint (`plan-r1.md:82–87`) | `met` | Сравнение с `a35bd10c…` не выявило изменений штатной сборки, production-кода или исходных тестов. До CHECK коммита шага 16 нет. Внешний checkpoint подтверждён аттестацией primary и freeze-логом (`cmp` exit 0). |

**Находка `104-DIRECT-OPT-2/free-path-attribution` — `confirmed`, блокирует приёмку сравнительного отчёта.** В `step16/observation-step16.md:220–222` сказано, что O0 освобождает кадр в `resume`. В `run-step16-run-001.log:595–615` измеренный путь `.resume` обходит вызов освобождения; далее `.destroy` для завершённого кадра идёт по пути освобождения (`:670–695`). Трасса того же handle показывает `resume_end(done=1)`, затем `destroy` и `frame_free_classified(matched=1)` (`:1155–1160`). Вывод не затрагивает подтверждённые размеры или счётчики. Прежние сбои парсеров — дефекты проверочной оснастки, не продукта.

**Маршрут: CHECK → DO, только сверка и перепривязка отчёта на неизменном кандидате.** Нужна согласованная с сохранёнными доказательствами атрибуция освобождения кадра; новые запуски не нужны. Счётчики не меняются, автокоммит ждёт повторного CHECK. Уверенность высокая для измеренного прямого сценария; косвенный вызов, native stack, время suspend/resume отдельно от I/O, остальная матрица #104 и #105 не проверены.

## Clarification requested — ambiguity in the pinned CHECK exit (answer required BEFORE any correction)

The pinned CHECK report contains an internal tension that DO must not resolve unilaterally:

1. Criterion `104-DIRECT-OPT-2` is recorded as `unmet`, and the stable finding `104-DIRECT-OPT-2/free-path-attribution` is recorded as `confirmed` and described as a defect **in the comparative report that PLAN requires** (`observation-step16.md:220–222` attributions of where O0 frees the frame on the measured path, against `run-step16-run-001.log:595–615`, `:670–695`, `:1155–1160`).
2. The same report's exit route specifies **no counter change** and prescribes only «только сверка и перепривязка отчёта на неизменном кандидате» (verify and re-bind the report on the unchanged candidate), with no new runs.

Under the base contract these two readings lead to different remedies and counter effects, and the report does not say which governs. The checker is therefore asked to disambiguate explicitly, on the preserved evidence only:

- **Q1 (classification).** Is the remedy strictly an **evidence-only explanatory addendum/clarification leaving the accepted-candidate report unchanged** (i.e. the comparative report in the frozen candidate stands as-is, and a separate addendum re-binds the free-path attribution to the preserved traces/disassembly without altering any candidate file), so that — per the base evidence-only rules — counters/revision/attempt stay unchanged and no corrective DO attempt is consumed?
- **Q2 (substantive correction).** Or is it a **substantive correction of a required result/report** — because the comparative report itself is a required result under `104-DIRECT-OPT-2` (PLAN requires the IR/machine-code/frame-cost comparison with retained-spill/elision notes where proved), so correcting its free-path attribution changes a required report and, per the base rules ("corrective DO changes required reports too"), consumes the normal corrective-DO route with its counter/revision/attempt effects, after which a fresh CHECK judges the corrected candidate?
- **Q3 (explicit next route).** State the single explicit next route that follows from your Q1/Q2 answer (e.g. evidence-only addendum + recheck on unchanged candidate with counters unchanged, vs corrective DO amending the named report lines + recheck with the base counter effects stated), naming: (a) the exact report lines/statements to be corrected or covered by addendum (`observation-step16.md:220–222` and any dependent statement in `do-report-step16.md`), (b) whether any candidate file may change, (c) the counter/revision/attempt consequence, and (d) confirmation that **no new proof runs are required** — the preserved run logs (118/118 ×3), disassembly inspections and verifier evidence already contain the distinguishing observations, and this clarification introduces no new execution.
- **Q4 (scope guard).** Confirm that the disambiguation does not alter the met findings (`104-DIRECT-OPT-1`, `104-DIRECT-OPT-3`, isolation/compatibility/Git/checkpoint), the confirmed sizes (IR 17924→5784 B, `.text` 1031→293 B, coroutine symbols 935→236 B), or the measured frame metric (1 allocation / 40 requested bytes per successful measured read in both variants; layout 40 B / alignment 8), and that indirect call and native-stack measurement remain out of scope and unmeasured either way.

DO will not edit the comparative report, add an addendum, rerun anything, or change counters until the checker answers Q1–Q4 explicitly. This handoff itself changes nothing: candidate, pinned CHECK report, status, snapshot and attempts are preserved; no external refresh, commit or publication accompanies it.

<!-- end CHECK handoff -->
