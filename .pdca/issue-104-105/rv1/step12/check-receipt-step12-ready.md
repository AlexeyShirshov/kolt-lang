# CHECK receipt — Step 12 READY (freeze checkpoint pair attested by primary)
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

## Overlay: pdca-coder sections selected for Step 12 (verbatim)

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

- Receipt kind: Step 12 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455, attested freeze pair)
- Evidence root (Step 12): .pdca/issue-104-105/rv1/step12/
- Form/scope: pdca-incremental campaign issue-104-105, Step 12 only; overlay pdca-coder; ONE reproducible immediate uv_fs_read submission rejection handled INSIDE the generated coroutine from the accepted Step 10 object linked with a successor libuv adapter/host based on the accepted Step 11 host: deterministic NEGATIVE status at the adapter_submit_read boundary (injection WITHOUT a libuv call; the injected status is never presented as a libuv-returned error) enters the generated ramp before any pending acceptance; the generated submit.rejected branch cleans up exactly once, publishes the rejection and stores false, then reaches final_suspend (done=true at ramp return, distinguished from a pending yield); the host receives exactly one terminal failure with NO read callback and NO resume, destroys the frame exactly once, and closes file/loop cleanly; the same-binary successful path is preserved as control. No async-error/cancel/handoff deliverables through the generated coroutine, no real libuv submit-rejection claim, no hand-written coroutine, no CLR/Kolt integration, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=12, Plan revision r=1, Attempt n=1/3, contract rv1. Step 11 closed N=11/r=1/n=1/3 (ACT completed, accepted, commit f6abf62f592da1db4dcd8d1cca9b652aaf845290); Steps 1–10 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 12 — none in the frozen candidate (the three first formal runner runs failed 37/38 on a runner-side RESULT-substring parser bug and the verifier's first run failed 75/76 on a verifier-side substring anchor; host traces were correct in both cases, all four failed logs preserved separately, candidate unchanged during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 12 boundary PLAN `.pdca/issue-104-105/rv1/plan-step12-boundary.md` sha256 508cf808765dd60edc9110057d0de3c5c9c544466c2db60acc32518bd8c53a3d (104-NATIVE-REJECT-1..3; derived from 104-ST2/104-ST3/104-ST4/104-E1/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 11 @f6abf62f592da1db4dcd8d1cca9b652aaf845290 (`step11/src/host.cpp` sha256 fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step11/check-report-step11-accepted.md` sha256 2be7d2bf0f31e6d4c478e00a0c87721fa58094b4f96a661a0ba1896c62f06f92; retrospective `step11/retrospective-step11.md` sha256 4ed60018ce2e9b5b63c36b71df2ef99ba9126fdcd1444156cb30f3308a09cfc9).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 b31a1192eec33ab9baa88a34c0135f8f8f3d2d194bc2704354224010ee56688e (cmp exit 0, 402216/402216; log `../logs/external-checkpoint-copy-boundary-step12.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools. No LLVM/emission needed in this step (accepted Step 10 object linked directly); no provisioning performed.
- Frozen candidate (Step 12, source-bound; host source + preserved per-run executables/fixtures and logs):
  - src/host.cpp sha256=2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c
  - build/run-001/host sha256=45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9
  - build/run-002/host sha256=45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9
  - build/run-003/host sha256=45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9
  - build/run-001/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - observation-step12.md sha256=657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7
  - do-report-step12.md sha256=09425472176f73bac8e35e1b41b2fc5e69079bdf231a895206bba3ce1271f6f3
  - check-packet-step12-pending-attestation.md sha256=64faedf0e6b8029679bf188dde8536b03957e4ec92f1cf2e87a3c5fe2708b913
  - run_host.py sha256=ace09a1d7b7c515e60db763bac4172434549c7e5652681556340a98b5f1d783f
  - probe_asan.py sha256=ab99840a4572465392037ecd1dfbe60782439b95174d6abf8c5f7d99d468a9c9
  - verify_step12.py sha256=8b922722b7c91cf79992143fb7e6f7341758eb86a617d792bbc899b4ddace501
  - collect_compat.py sha256=c88c55ff710cbe126a2064c97641e23ba7b5b308691c1042b81f2dcd156ff9dc
  - collect_task_start_compat.py sha256=49719943e8542f51b7dfe6a5dd357bc0a44ae66f0b297047a73cc50ac2e85a51
  - open_status.py sha256=c45a3b9a07d0db885a55ebf7914ff29bb00bb54a4c87e182c126bd190e1ca375
  - freeze_status.py sha256=10a3a764c0e88af7572e4d61b7a461a427acd42758cff42c4751c482e4a0faf1
  - build_packet.py sha256=9b9127653e0463270eeece93840edde7379c6486fcf5da4fd1ad781abd30ecd1
  - build_ready_receipt.py sha256=b0008e9c502a7d2b7a657492bc576aa702b908655d72c5dbe8336d15dce49a1f
  - copy_checkpoint.py sha256=2b74610fdbd259006400b12c1d76d01fb6a6ace6d52d12500c46b190337ecd59
  - logs/run-step12-run-001.log sha256=39659b5a1a37fa55e98f9dbcb323f49d5cae89809dddcdc1c0ab3bd457068b07
  - logs/run-step12-run-002.log sha256=ef864b6bdaf95795d11aefe3ed4ed2dd6d42f344a5bd148b7678c62bb4092ea5
  - logs/run-step12-run-003.log sha256=3b065f3bd221bec1f5269adb43071a3b1a8ec41c4fb3a34e4d6b8b5f0977be57
  - logs/run-step12-run-001-first-failed.log sha256=fad834f77307e29a56c8b959b218b5da9cf749ac54ffd76312e9411855f804ee
  - logs/run-step12-run-002-first-failed.log sha256=e9c59c80e7492272172cd2bee2d29dfff99b920bcb2a1b6e3f3a4551f082a154
  - logs/run-step12-run-003-first-failed.log sha256=416853c56da77596073375a3b4e71debea7815afd29834e2dd2a39bd40c30664
  - logs/probe-asan-step12.log sha256=bd7cf4212ec704c8085147a6757b0f9c159fe6b52bf43ee6db1b3ad56d46e525
  - logs/verify-step12.log sha256=f147a7b921c68e2eb8f2c7e9e74956613dbb9781271ca2f91d13fea75e970c04
  - logs/verify-step12-first-failed.log sha256=8a46bc66647046c59bceb79f093a0e8c960ba215df5bb59079997a704b39b23d
  - logs/compat-step12.log sha256=b0f95beb55ebbb06ac97ccddccdcb7eeaaeaeeb1bdc5d040437f740c37a9f033
  - logs/task-start-compat-step12.log sha256=afc465f0a3be91566f3371b0f612790ad3a19b7336f18e97cb441925180e774a
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step12-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`; per run TWO host calls: reject `host input.txt 67 --inject-read-submit-failure` exit 1 expected-negative, and success control `host input.txt 67` exit 0): checks 38/38 each; executables byte-identical (34800B sha256 45e1b544…e77d9); full sequenced traces for both modes and pinned-kit llvm-nm inspections per run.
  - Reject trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → adapter_submit_read_returned(rc=-22, source=INJECTED, libuv_called=0) → adapter_cleanup_request_once_from_generated(call_count=1) → read_cleanup(count=1) → adapter_publish_submit_rejected_from_generated(rc=-22, call_count=1) → adapter_store_result_valid=0 → suspend_read_returned(handle, done=1) → terminal_submit_rejected_detected(done=1, yield=0, resume_count=0, read_callback_count=0) → destroy_begin/end(same handle) → buffer_reusable → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; exactly one RESULT line: FAIL_SUBMIT_REJECTED_FROM_GENERATED. Generated-branch events sit strictly between submit return and ramp return (inside suspend_read, post-IR submit.rejected:80–95). No read_callback/resume/outcome-getter events; READ_CALLBACK_COUNT=0, RESUME_COUNT=0, getters 0/0/0, OUTCOME_TAG=0, COPIED_COUNT=0, READ_N=-1.
  - Injected-vs-libuv precision: SUBMIT_SOURCE=INJECTED, SUBMIT_RC=-22, INJECTED_RC=-22, LIBUV_RC=NOT_CALLED in reject mode; success control in the same binary reports SUBMIT_SOURCE=LIBUV, LIBUV_RC=0, INJECTED_RC=NOT_INJECTED, RESULT=OK with the full Step 11 success trace (yield done=0 → callback result=20 → single resume → generated store_valid=1 → destroy once → close clean).
  - logs/run-step12-run-00X-first-failed.log (×3) — first formal runner executions preserved (37/38; sole FAIL was the runner's RESULT-substring parser counting READ_CALLBACK_RESULT=; host traces already correct on the reject path); logs/verify-step12-first-failed.log — first verifier run preserved (75/76; sole FAIL was a verifier substring anchor). Candidate unchanged during both.
  - logs/probe-asan-step12.log — ASan+UBSan build of the same host linked with the same accepted object, BOTH modes: reject exit 1 (no resume/callback, destroy 1, cleanup 1) and success exit 0 RESULT=OK, 7/7, no sanitizer diagnostics (covers frame destroy + never-submitted-request cleanup on the reject path).
  - logs/verify-step12.log — 77/77 candidate-bound assertions PASS (exit 0): accepted input hashes (incl. unchanged Step 11 host), source anchors (single suspend_read call site; single injection point before the single uv_fs_read; resume(false)×1 / destroy(true)×3 documented sites; no fabricated callback), post-IR reject-branch anchors, independent re-parse of both modes in all three run logs (reject chain + inside-ramp order, final-suspend vs pending, zero callback/resume/getters, same handle, loop-owner tids), exe/fixture hash re-computation, preserved-failure and compat bindings.
  - logs/compat-step12.log — backward-compatible vs HEAD f6abf62f…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 11 host, Step 10 object, Step 9 product files) empty.
  - logs/task-start-compat-step12.log — cumulative from a35bd10c…: exit 0 PASS; 11 commits (Steps 1–11); 438 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step12 inputs 23 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 `-O0`/pic x86_64-pc-linux-gnu emission (no re-emission, no LLVM use in this step); selection per formal run = 1 fresh link + 2 host executions (reject + success control) + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the successor adapter keeps the accepted Step 11 host byte-logic for the success path and adds exactly one injection branch inside adapter_submit_read (return UV_EINVAL without calling uv_fs_read, source recorded INJECTED). The negative status therefore re-enters the GENERATED ramp, whose rc<0 branch (post-IR submit.rejected) performs cleanup/publish/store itself; the host only classifies the ramp return (adapter_coro_done) as terminal final_suspend vs pending yield, records the single terminal outcome, destroys the final-suspended frame once, and closes the file. Context7 (/libuv/libuv) supplied the submit-rejection contract (negative return ⇒ callback never called; cleanup after finish) before first use, matching the accepted Step 3 injection shape.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d488a04f1ffezWpcbB9vfUwBCN. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single injected-rejection scenario on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted -O0 object); a REAL libuv-returned submit rejection, async-error/cancel outcomes of the generated coroutine, both handoff orderings, cross-thread resume, elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open and are not claimed.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-12 freeze checkpoint pair (N=12/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step12.log`)
- cmp exit 0; sizes 421627/421627; mtimes 2026-12-27 17:29:41 +0500 / 17:29:45 +0500.
- Git: ahead 1 (step-11 local commit f6abf62f5, not pushed); only status file modified-uncommitted; no step-12 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 05b6ed49…8d3d978455, superseding b31a1192… pair.

Proceed with independent CHECK of the frozen step-12 candidate (generated coroutine handles injected UV_EINVAL in 3 runs: exactly one terminal failure, no read callback, no resume, libuv NOT called in this branch — injection must not be presented as a libuv error; success path passes in the same binary; artifact checks 77/77, ASan 7/7 as reported). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
