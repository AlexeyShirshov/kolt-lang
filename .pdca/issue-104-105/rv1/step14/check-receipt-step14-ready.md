# CHECK receipt — Step 14 READY (freeze checkpoint pair attested by primary)
Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).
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

## Overlay: pdca-coder sections selected for Step 14 (verbatim)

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
mode: candidate

- Receipt kind: Step 14 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4, attested freeze pair)
- Evidence root (Step 14): .pdca/issue-104-105/rv1/step14/
- Form/scope: pdca-incremental campaign issue-104-105, Step 14 only; overlay pdca-coder; ONE reproducible real cancellation of an ACCEPTED, not-yet-started uv_fs_read through the GENERATED coroutine from the accepted Step 10 object linked with a successor libuv adapter/host based on the accepted Step 13 host (accepted standalone Step 5 cancel trigger reused at the adapter_submit_read boundary): uv_fs_read really accepts the request inside the generated ramp (rc=0, LIBUV) while queued behind a blocker occupying the sole threadpool thread (UV_THREADPOOL_SIZE=1), the generated coroutine returns/yields to the host BEFORE the callback, THEN libuv accepts cancellation of the SAME request on the loop-owner thread (uv_cancel rc=0; acceptance NOT completion — no cleanup, buffer reuse or close at that point), one callback of the SAME request on the loop-owner thread delivers UV_ECANCELED (-125) and causes exactly one resume of the SAME generated frame; the generated continuation reads the published non-success outcome (tag=2, error_rc=-125) inside resume and its validate.failure branch stores false — an observed generated non-success action after resume, seq-bound to the ECANCELED callback, distinguishing this path from the initial value, the immediate submit-reject branch, and a seed-validation failure; frame/request/buffer retained until actual completion, safe-reuse point only after callback+cleanup+resume, cleanup/destroy exactly once, clean loop close; same-binary successful read, injected immediate submit-reject and real async error preserved as controls; no new ABI error format (existing adapter_outcome_* tag channel reused, tag=2 non-success; generated code unchanged, tests only tag==1). No late-refusal/race/handoff deliverables, no hand-written coroutine, no CLR/Kolt integration, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=14, Plan revision r=1, Attempt n=1/3, contract rv1. Step 13 closed N=13/r=1/n=1/3 (ACT completed, accepted, commit 7c7e49ae8640cb577481efbc0d816bb303047769); Steps 1–12 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 14 — none in the frozen candidate (all three formal runs passed 54/54 first time; first verify attempt 102/103 failed on one verifier source anchor (missing space in the uv_cancel template), preserved as logs/verify-step14-first-failed.log, candidate unchanged at the fix). Campaign history preserved in status.
- Criteria sources (exact refs): Step 14 boundary PLAN `.pdca/issue-104-105/rv1/plan-step14-boundary.md` sha256 10c4dd5c1ba7a7ecea0bb704139625493e45c6b6139f721714b6adb787afc506 (104-NATIVE-CANCEL-1..3; derived from 104-ST3/ST4, 104-E1/E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 13 @7c7e49ae8640cb577481efbc0d816bb303047769 (`step13/src/host.cpp` sha256 7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step13/check-report-step13-accepted.md` sha256 680112da0ad89e604bb039f4bc39457cedc021a02df3ec40f703ee6925fbd84f; retrospective `step13/retrospective-step13.md` sha256 3cc26545a686b56bca415d2b46dbe211434697fdefbe15788ed996b195f65f72; accepted standalone Step 5 host (`step5/src/host.cpp` sha256 d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169) for the blocker/queued-cancel trigger; Step 6 ownership-model acceptance not revised).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 71c1b90665edebd8a0401f7009dce69423640dab88315cf7bf7b3394526d4dea (cmp exit 0, 486072/486072; log `../logs/external-checkpoint-copy-boundary-step14.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools). No LLVM/emission needed in this step (accepted Step 10 object linked directly); no provisioning performed.
- Frozen candidate (Step 14, source-bound; host source + preserved per-run executables/fixtures/inputdirs and logs):
  - src/host.cpp sha256=93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b
  - build/run-001/host sha256=b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8
  - build/run-002/host sha256=b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8
  - build/run-003/host sha256=b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8
  - build/run-001/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - build/run-002/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - build/run-003/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - observation-step14.md sha256=0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64
  - do-report-step14.md sha256=83165f68ba1c87a9cd8b89a95b1e65909287e462a2e38c6c07127062925a2cd2
  - check-packet-step14-pending-attestation.md sha256=62f024426d39a237d1c16373ccce9df574576570534f94aa60313e9f7e8c9f0b
  - run_host.py sha256=75a169b13c22cd41d367693391b09d2d9fce7d59df02c7d1be04d871da2097b5
  - probe_asan.py sha256=a7bb9e67c6e01724ec0b459e07c75547c8efc9dc22cf6f999cb18166fdda48c0
  - verify_step14.py sha256=93d92da5da20001ee95939a36320a571a9e33d77b6352b38943a3747aab187fe
  - collect_compat.py sha256=83351dfd71b376d6dc980d2277789326602618a121fe64135d50f73b1683ab0e
  - collect_task_start_compat.py sha256=bf118f08fa0dc844aca5567634220c5bd94643baa7709991309b30726c6362af
  - open_status.py sha256=8cfb525dddc52a7172b111c54b8b6b2c23987b1b68eee70b20d15b66196b868f
  - freeze_status.py sha256=a54f78ab5c8843a437edf73492a92498468c64afaa6ba622e67641dfb2a66112
  - build_packet.py sha256=b610f97c0627d726493484f5b74e11cba799a98bd8a45ec98901a58a383152af
  - build_ready_receipt.py sha256=ea1dc42c04c13d04873d44f721fd4dac465a8376c2203caba9c41b38c86cdd17
  - readback_ready.py sha256=ec4d319066019789d7ffdafc714b1c7252b15082a3126974e10af56814f68847
  - copy_checkpoint.py sha256=674c76be7ed4e13a2c38527571c48864d5f8232f59259753e8b22d92b822622c
  - logs/run-step14-run-001.log sha256=0a7f0161603b2dc4147825ac7bf7967eb35f4099b91bffdfdeb1c33005b4a093
  - logs/run-step14-run-002.log sha256=e114d62fbd3f3749cc1b0a21bd1870f3bb20d8c51d60f80fc059ae790c354620
  - logs/run-step14-run-003.log sha256=14d454ff0c881d952befebb9e8f610d87c449563744c2938cfa03405d3f7f474
  - logs/probe-asan-step14.log sha256=64b82b60a49b72036503f96630cd7492b1fa4b27328af5de89d4f8f2096c235b
  - logs/verify-step14.log sha256=5898c151c52f011f552c2f9250e526b75eb2bb4799cfe33f66ae48aec257864f
  - logs/verify-step14-first-failed.log sha256=3e21891ddf521850246b1c0de5ce46f9d270ab87967c41322bb91e8729f81911
  - logs/compat-step14.log sha256=0391aa245a22cc837da8d742d940cff33f770fa1ecedf6116ac2021fca848a43
  - logs/task-start-compat-step14.log sha256=ce03814478ed3d0bdd722bf7c57a3e82fe5b699f70833063f62ccf711ddc776c
- Per-run async-control trigger directories: `build/run-00X/inputdir/` (directories inside each run build dir; presence asserted by builder HOLD check above and by runner/verifier checks in the logs; not hashed files).
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step14-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run FOUR host calls: cancel `host input.txt 67 --cancel-accepted-read` with env UV_THREADPOOL_SIZE=1 exit 1 expected-negative, success control `host input.txt 67` exit 0, reject control `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative, async control `host inputdir 67 --async-read-error` exit 1 expected-negative): checks 54/54 each; executables byte-identical (47912B sha256 b81d273b…dfda8); full sequenced traces for all four modes and pinned-kit llvm-nm inspections per run.
  - Cancel trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → blocker_submit_returned(rc=0) → blocker_started_observed → adapter_submit_read_returned(rc=0, source=LIBUV, libuv_called=1) → suspend_read_returned(handle, done=0) → yield_confirmed → cancel_requested → cancel_returned(rc=0) → blocker_released → read_callback(same req_ptr, result=-125) → read_cleanup(count=1) → outcome_published(tag=2, error_rc=-125) → resume_begin(same handle) → adapter_outcome_tag_call(value=2) → adapter_store_result_valid=0 → resume_end(done=1) → buffer_reusable → destroy_begin/end(same handle) → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; blocker_after(status=0) exactly once after cancel_returned (position vs read_callback is a libuv scheduling detail, not asserted); exactly one RESULT line: FAIL_READ_CANCELLED_FROM_GENERATED. No cleanup/buffer-reuse event between cancel_returned and read_callback (acceptance ≠ completion). Generated validate.failure sits strictly between resume_begin and resume_end (post IR resume.after_suspend; tag test). No read_bytes_copied event; count/first getters 0/0; OUTCOME_TAG=2, COPIED_COUNT=0, READ_N=-1, READ_HEX empty, GENERATED_CLEANUP_CALLS=0, PUBLISH_REJECTED_CALLS=0.
  - Real-vs-injected-vs-cancel precision: cancel mode SUBMIT_SOURCE=LIBUV, SUBMIT_RC=0, LIBUV_RC=0, INJECTED_RC=NOT_INJECTED, CANCEL_RC=0/CANCEL_ACCEPTED=1 separate from submit rc, READ_CALLBACK_RESULT=-125 bound to UV_ECANCELED (ASYNC_ERROR_NAME/CANCEL_ERROR_NAME=ECANCELED); reject control reports SUBMIT_SOURCE=INJECTED, LIBUV_RC=NOT_CALLED, CANCEL_RC=NOT_ATTEMPTED, no callback/resume; async control reports callback -21 UV_EISDIR with CANCEL_RC=NOT_ATTEMPTED; success control reports tag=1, all getters 1/1/1, CANCEL_RC=NOT_ATTEMPTED, RESULT_VALID_STORED=1, RESULT=OK.
  - logs/probe-asan-step14.log — ASan+UBSan build of the same host linked with the same accepted object, ALL FOUR modes: cancel exit 1 (callback -125, cancel rc=0, resume 1, tag getter 1, blocker_after 1/0, destroy 1, cleanup 1), success exit 0 RESULT=OK, reject exit 1 (no resume/callback), async exit 1 (callback -21); 13/13, no sanitizer diagnostics (covers frame destroy after the cancel resume + validate.failure; probe does not instrument the whole accepted object and gives no static ownership guarantee).
  - logs/verify-step14.log — 103/103 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 13 host and standalone Step 5 host), source anchors (single suspend_read call site; single injection point before the single uv_fs_read; single uv_cancel after yield_confirmed with blocker release only after it; single tag=2 publication carrying the actual req->result after cleanup; resume(false)×1 / destroy(true)×3 documented sites; no fabricated callback), post-IR anchors for BOTH the submit.rejected branch and the resume validate.failure branch, independent re-parse of all four modes in all three run logs (blocker before accepted submit, return-before-callback, cancel accepted after yield, ECANCELED callback same request, no cleanup/reuse before callback, generated validate.failure after resume distinct from reject/seed paths, same handle, loop-owner tids), exe/fixture/inputdir hash-and-presence checks, ASan/compat bindings. First verifier attempt 102/103 preserved in logs/verify-step14-first-failed.log (verifier anchor typo only; candidate unchanged).
  - logs/compat-step14.log — backward-compatible vs HEAD 7c7e49ae…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 13 host, Step 12 host, Step 11 host, Step 10 object, Step 9 product files, Step 5 host) empty.
  - logs/task-start-compat-step14.log — cumulative from a35bd10c…: exit 0 PASS; 13 commits (Steps 1–13); 512 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step14 inputs 20 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 emission (no re-emission, no LLVM use in this step); selection per formal run = 1 fresh link + 4 host executions (cancel + success + reject + async controls) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 13 host logic for success, injected-reject and async-error paths, and adds the cancel path around the SAME single resume transition: inside adapter_submit_read (called from the generated ramp) the blocker occupies the sole pool thread before the real uv_fs_read is submitted, so the accepted request is queued-not-started; after the ramp yields, the host issues uv_cancel on that request and only then releases the blocker; the terminal ECANCELED callback cleans up exactly once, publishes the existing outcome channel's non-success tag=2 with outcome_error_rc=UV_ECANCELED, and resumes the same frame — so the unchanged GENERATED continuation (post-IR validate.failure) is the code that produces the terminal store=false after resume. No generated-code change and no new ABI error format: the generated branch already tests tag==1. Context7 (/libuv/libuv) supplied the uv_cancel contract before first use (cancel pending uv_fs_t → future callback with UV_ECANCELED; do not free the request before the callback); the blocker trigger is the accepted Step 5 mechanism, now exercised after the generated coroutine yields instead of in a standalone host.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d486da10fffei97z2Ae5V4T5d1. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single controlled cancellation scenario (queued-not-started read via sole-thread blocker, regular file) on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted object); late cancel refusal through the generated coroutine, races/both handoff orderings, cross-thread resume, other libuv error codes, elision/O0-O2 measurements, static ownership guarantees, LLVM-dependent #104 remainder and all #105 remain open and are not claimed.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-14 freeze checkpoint pair (N=14/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step14.log`)
- cmp exit 0; sizes 508291/508291; mtimes 2026-12-27 18:00:43 +0500 / 18:00:43 +0500.
- Git: branch in sync with origin at step-13 commit 7c7e49ae8 (ls-remote verified earlier); only status file modified-uncommitted; no step-14 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a700e5c4…40bdd0a6d5f4, superseding 71c1b906… pair.

Proceed with independent CHECK of the frozen step-14 candidate (real cancellation of an accepted, not-yet-started read through the generated coroutine in 3 runs: UV_ECANCELED delivered, same coroutine resumed exactly once, buffer reused only after callback + request cleanup + resume; all three prior scenarios pass in the same binary, 54/54 per series, ASan/UBSan 13/13 as reported). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
