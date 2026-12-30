# CHECK receipt — Step 9 READY (freeze checkpoint pair attested by primary)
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

## Overlay: pdca-coder sections selected for Step 9 (verbatim)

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

- Receipt kind: Step 9 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 a1d9bf9006a01f21db521bb5058ae192433b8e2b8d6da9dc982d054b07f9e28b, attested freeze pair)
- Evidence root (Step 9): .pdca/issue-104-105/rv1/step9/
- Form/scope: pdca-incremental campaign issue-104-105, Step 9 only; overlay pdca-coder; ONE standalone C++20 IRBuilder generator for minimal suspend-read #104 emitting a verifier-accepted module with actual IR before/after coroutine lowering (switched-resume ABI; value computed before suspension used after resumption). No C++ co_await, no Clang IR input, no hand-written state machine; no native object, libuv linkage or coroutine execution yet; no production/normal-build changes, no new provisioning. #105 not opened.
- Counters (from status; verify against it): Cycle N=9, Plan revision r=1, Attempt n=1/3, contract rv1. Step 8 closed N=8/r=1/n=1/3 (ACT completed, accepted, commit 23aae832347dfe257dc92bf3c0d0e12037a05f44); Steps 1–7 closed history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 9 — none (pre-freeze build/run failures 001–004 are preserved run records, not confirmed candidate defects). Campaign history preserved in status.
- Criteria sources (exact refs): Step 9 boundary PLAN `.pdca/issue-104-105/rv1/plan-step9-boundary.md` sha256 fc1994ad1c7b232b2bfd3de95ac7f102e64347c3a8beddc1a3bf95ef7199be96 (104-LLVM-IR-1..3; derived from 104-ST1..3/104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499) and Step 7 IR sketch @a00a39152ec8acb780f174b810626bc964515fc7 (`step7/ir-text-sketch-104.md` sha256 62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3); host evidence Steps 2–5/8 untouched.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 d9993e80b0595cd701f4a2207cf28e14fa24465f0a0cea8c65c7ef8843170207 (cmp exit 0, 292565/292565; log `../logs/external-checkpoint-copy-boundary-step9.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; recorded LD_LIBRARY_PATH constraint for extracted tools and baked rpath for the built generator are in run logs.
- Frozen candidate (Step 9, source-bound; generator binaries under step9 are reproducible runner output, IR snapshots/runs are the bound evidence):
  - src/gen.cpp sha256=8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3
  - ir/pre-lowering.ll sha256=9981efbd43798b5a5d0e2ff35f37c20dde65b3de3b289cc117e6356c803ea18e
  - ir/post-lowering.ll sha256=7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df
  - observation-step9.md sha256=a61890f2816ff43f8e4329e7092b088ae2f4db553e8106bb8db26b27a3579ed9
  - do-report-step9.md sha256=558d85d18ea5154ebbd04d4ce358c46bea5c7491aa73e7d52aca8ce9990712a4
  - check-packet-step9-pending-attestation.md sha256=7080e1df61eb15a415cd4db364c65a89941d3542b69c279f5d99ed441bb558d8
  - run_gen.py sha256=bbf4ec5437628c98b0b3aad605bb9b48e44004ac7e4790f96779da0f3d771af6
  - verify_step9.py sha256=e754017d23940c6984710b9895d0d7f04228dc1ba61c37dc333352a962ca33e9
  - collect_compat.py sha256=a59140f9817cf5da87708acd1020298c269cc39f529f2adfd7eee4f78cfef5b2
  - collect_task_start_compat.py sha256=af3afe4a2291795523667882677e943920b020a903914a80797264d370f14f2d
  - probe_opt.py sha256=e7375667e50999118faa436b480e69e096e5e6f7610cfb26307196e7c4515944
  - open_status.py sha256=0a72d03d2a12218db2a5a95f0cbc7c70bbc08bde28e6318f336a36c686454f64
  - freeze_status.py sha256=e74781337a8e9b8877f70eb50c01f3289c90f322a53c100f54c48f92118a5f89
  - build_packet.py sha256=595fb3688c3c47478f9e3458f39a2da155989badc4e08e8db4e63389e67562e5
  - build_ready_receipt.py sha256=59a7739cbdbd123ac226a1b2e6c2209933270be48e48d4932848b61a493e56c9
  - copy_checkpoint.py sha256=a1dd5e01d30ee06fb856c054cbc66e755b8d61b7f4aea677b5817010f9b8ff8d
  - logs/run-step9-run-001.log sha256=844b782b8a4274c254a84fb436df83aedba4588fec3778becbb94f195d633a87
  - logs/run-step9-run-002.log sha256=c531c55727901381c609f54092903d4b4a2ee55f97848b7926c0d5d63c0c14c2
  - logs/run-step9-run-003.log sha256=eda5a90f85ad045fd88bd91ac1852530d165187fb066bcf2482a1661bfab540c
  - logs/run-step9-run-004.log sha256=7745cc9bfdc6af74856faaf8dd9ced2174392dcf54672f788f8f98403e55f745
  - logs/run-step9-run-005.log sha256=26d8b4f378c97d155aa10078764e83220463ddb197ae2e60eaa09a0c5e48e99b
  - logs/run-step9-run-006.log sha256=f9f074eb81832adcb0692a12d3a9cfc1aca77b22c59ab2026b22fe1f15908ec6
  - logs/probe-v1plain.log sha256=74675891d883e58b10f42e18756d2d69a20f9b3c4e7a257fe0a96937ec8e9c8d
  - logs/probe-v2.log sha256=6b82c93ad13279f58caa07a3b9d6ed4b876efb7b7a2aac5438e75893865d47e6
  - logs/probe-opt1.log sha256=2dc99dc29b4ef84b54771964bc4c7b3077d747ece934eb82a63e440137ce3a84
  - logs/probe-textbook-opt.log sha256=6c0cdaf93e2b12c24c989a25330f5069c32f8035e7ed0e7da85ade15549d146c
  - logs/probe-textbook2-opt.log sha256=0f20580e4ef06671f9f039ebbfc97c79820cfd8a5354975cda42ad9f67ee8107
  - logs/probe-textbook3-opt.log sha256=8cb45720d75eaa4e69a6275c16517787e2a4a04fa9fe1305676f69810d8e0fd8
  - logs/probe-optverify-pre.log sha256=7602501c07500759dcef42e9303fef5d0cc21bd79480a4d9b2caf09fe8b83749
  - logs/probe-optverify-post.log sha256=bcbb31bbd8f7694d4ec724b3ddbdf53cb20def5c95abc6dc643d61889803febd
  - logs/verify-step9.log sha256=65f7cc3af8fcc9fab43e50ccf7e6e4d7001ec0a14917ecd1f8afbd6a4dea7623
  - logs/verify-step9-first-failed.log sha256=0dd70e81094ae79a9680a55e4d31b4d2e8d4adf835f5e5d4e7f03d8bcada7bea
  - logs/compat-step9.log sha256=d3274ddbfd95031f59afbd6fe2308d7baaaa91338574bfd32d4735f12666e84e
  - logs/task-start-compat-step9.log sha256=521e81d231bbbe3b0ad9ee84f7d12720389b003ed59bea7ae7117509387777a1
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step9-run-005.log / -006.log — fresh builds with the pinned kit (absolute llvm-config, -std=c++20 after filtering -std=c++14, baked rpath, generator run with LD_LIBRARY_PATH unset): build exit 0, generator exit 0, VERIFY_PRE_OK + VERIFY_POST_OK, RESULT=PASS; pre IR sha256 9981efbd…18e (5046 bytes), post sha256 7f7fbbc1…50df (17868 bytes); runs 005/006 IR byte-identical (cmp exits recorded in observation-step9.md).
  - ir/pre-lowering.ll — generator-built switched-resume form: coro.id/alloc/size/begin (lines 55-67), %expected=seed+41 at line 68 before coro.save (69), adapter_submit_read (70) and coro.suspend (81); resume validation truncates %expected at line 99; submit-rejected branch (74-78); final suspend (107); coro.free+conditional free (117-123); helpers coro.done/resume/destroy (130-147). No co_await/hand state machine in src/gen.cpp (verify log checks).
  - ir/post-lowering.ll — actually lowered form: %suspend_read.Frame type, resumers constant, ramp malloc(40) with spill stores for seed/op/buf, outlined .resume/.destroy/.cleanup (no presplit attr on ramp), resume reload of seed slot + rematerialized %expected5 (add 41, trunc, compare copied byte), final-suspend ResumeFn=null, helper done as load-null check and resume/destroy as indirect fastcc calls via frame slots. observation-step9.md separates generator allocation (malloc in ramp; conditional free form) and adapter declarations (submit/outcome/cleanup/store, unlinked, unexecuted) from lowering-owned frame state and outlined functions.
  - logs/probe-optverify-pre.log / -post.log — external kit opt `-passes=verify` exit 0 on both candidate snapshots (in addition to in-process verifyModule).
  - logs/verify-step9.log — 49/49 candidate-bound source/IR/log assertions PASS (exit 0); first failed run of the checker script itself preserved as logs/verify-step9-first-failed.log (47/49, checker-side anchor/count errors only).
  - logs/run-step9-run-001.log … -004.log — preserved failures/negative control: compile errors (LLVM 14 API), segfault from wrong overload/end signature, and run-004 suffixed-name form that verifies but does not split (probes/run-004/post-lowering.ll still presplit, no .resume outline). Textbook/opt probes (logs/probe-textbook*.log, probe-v2*.log, probe-opt1.log) isolate the plain-name cause; probe-v1plain.log PASS with post IR identical to candidate.
  - logs/compat-step9.log — backward-compatible vs HEAD 23aae832…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs empty.
  - logs/task-start-compat-step9.log — cumulative from a35bd10c…: exit 0 PASS; 8 commits (Steps 1–8); 291 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step9 inputs 61.
  - Versions/target in run logs: llvm-config 14.0.0 (pinned 1:14.0.0-1ubuntu1.1 per primary log), g++ 11.4.0, target x86_64-pc-linux-gnu; selection per formal run = 1 build + 1 generator invocation producing both snapshots (no stale binary, no zero-selection).
- DO method notes: switched-resume ABI chosen by DO; lowering run in-process via legacy PassManager (CoroEarly→CoroSplit→CoroElide→CoroCleanup) after Context7 consultation (version caveat noted) and LLVM 14 header verification. The plain-name rename for coro.begin/free is a DO implementation decision bound to preserved probe evidence (suffixed names verify but are not outlined by this kit's CoroSplit). Adapter calls are declarations only — no libuv linkage, no coroutine execution in this step (explicit remainder).
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48b52031ffel4brs5MifKk3sa. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single generator/module/target (x86_64-pc-linux-gnu, LLVM 14.0.0); generated coroutine not executed, no native object/libuv linking, no runtime resume/handoff-order evidence, no elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-9 freeze checkpoint pair (N=9/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a1d9bf9006a01f21db521bb5058ae192433b8e2b8d6da9dc982d054b07f9e28b (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step9.log`)
- cmp exit 0; sizes 308568/308568; mtimes 2026-12-27 16:44:37 +0500 / 16:44:43 +0500.
- Git: HEAD 23aae8323 (step 8), branch in sync with origin; only status file modified-uncommitted; no step-9 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a1d9bf90…054b07f9e28b, superseding d9993e80… pair.

Proceed with independent CHECK of the frozen step-9 candidate (C++20 LLVM14 IRBuilder generator at ~/.local/llvm-14, verifyModule before+after coroutine lowering, opt -passes=verify on both snapshots, .resume/.destroy/.cleanup after lowering, IR snapshots identical across two final runs, artifact checks 49/49 as reported; coroutine NOT executed and NOT linked with libuv — out of step scope). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
