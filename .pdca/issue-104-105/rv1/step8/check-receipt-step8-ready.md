# CHECK receipt — Step 8 READY (freeze checkpoint pair attested by primary)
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

## Overlay: pdca-coder sections selected for Step 8 (verbatim)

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

- Receipt kind: Step 8 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9, attested freeze pair)
- Evidence root (Step 8): .pdca/issue-104-105/rv1/step8/
- Form/scope: pdca-incremental campaign issue-104-105, Step 8 only; overlay pdca-coder; ONE real late cancellation attempt on an already accepted uv_fs_read in the isolated successor host (real libuv refusal UV_EBUSY before the read callback for the same request, exactly one original-read success callback after the refusal, request/buffer retained through callback/cleanup, buffer reuse only after completion+cleanup), preserved success + immediate-reject + async-error + accepted-cancel paths; no LLVM provisioning, no production/normal-build changes. #105 not opened; no worker-completion-instant, generated-coroutine or #105 inferences.
- Counters (from status; verify against it): Cycle N=8, Plan revision r=1, Attempt n=1/3, contract rv1. Step 7 closed N=7/r=1/n=1/3 (ACT completed, accepted, commit a00a39152ec8acb780f174b810626bc964515fc7); Steps 1–6 closed history preserved.
- Defect history: Step 8 — none. Campaign Steps 1–7 history preserved in status.
- Criteria sources (exact refs): Step 8 boundary PLAN `.pdca/issue-104-105/rv1/plan-step8-boundary.md` sha256 54a8eb34beb49d325540d29d1fbb57112ac07206c4c6a185e1121e3215e32bb5 (104-HOST-LATE-CANCEL-1..3; derived from 104-ST4/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 7 sketch @a00a39152ec8acb780f174b810626bc964515fc7 (`step7/ir-text-sketch-104.md` sha256 62f3a71c…7cd3); preserved host path basis is the accepted Step 5 host (`step5/src/host.cpp` sha256 d354f915…3169); Step 2–7 files untouched by Step 8.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 8f90529c02f9a93a88957a0aa32cec8b941a92e6c1d693f308c1fc7fb728f386 (cmp exit 0, 242038/242038; log `../logs/external-checkpoint-copy-boundary-step8.log`).
- Frozen candidate (Step 8, source-bound; compiled binaries are reproducible runner output and were removed after runs):
  - src/host.cpp sha256=1e134196f877d4f2d2d5a35d4920c0e03ce1ddbec38c5bbf014abcc8e74c6b24
  - run_host.py sha256=2687c039aeb0573085cf6bee5fbbd64eb3f923c0a08bb4886be2a9bdcc1cc753
  - probe_asan.py sha256=ebd2b0578958d6f140246e250ec0c692b3f9800a722bafe0785b7e663fb127a4
  - collect_compat.py sha256=a2656306caf3a57480388b80b2018ce828f5d79db7ad3cbf2fc93cbc99da198a
  - collect_task_start_compat.py sha256=902eaae234b7a7d599bc60781a73c59635aa5ff6ea9021fa39231a972c966d93
  - copy_checkpoint.py sha256=96abb536548563525171e2b05cbf7b723b13f05b1c19de7ef228244de19bd0de
  - build_packet.py sha256=63010342504a186ae70bb7fc4271119c02a59e06f2a0dd0c4b4ec83395de6cde
  - build_ready_receipt.py sha256=fa0018bc7fc826ed89e1ebb66172ee5a0b7c3b22f4a47ff9574d769d2b4b8c75
  - adapt_scripts.py sha256=2721eaa222f2cbc1a1fd7682837c3dfdfc503c555d2f4086e0e373bd31fb33c5
  - freeze_status.py sha256=90334c67a6e25e5c7df66391bfe2eeafa9552112f608561739226241a936963a
  - probe_blocking.py sha256=13cd760d8ad1ec5cd7c4105487b114600f1a0da4522d867ac78b91d816a67a77
  - probe_late_repeat.py sha256=796c229ea836598ed1d392f3b6276a3d342f0c5185907be836e952fc34f98f17
  - README.md sha256=ffd36617cb17e8dc31118c5e98f87112f888bdb7cf7f4161401477dcd6b27ef0
  - do-report-step8.md sha256=b1ab7f1d7a1943e6000093bbcf73cd422e66af5214b3b5e4b5d033ac7f265d53
  - check-packet-step8-pending-attestation.md sha256=7a1f8117b5012d896176d6e2faa99e7097af2eee65a4b21a2752fcd6a8bc109c
  - logs/run-run-001-success.log sha256=948f47466303d22fcc0a017ba57d8c9d38dde4f0510d32a05c1e9afe5edb555d
  - logs/run-run-001-reject.log sha256=ab49e745820a6f127cff9e195b3649ee4435af2b7d5b0f5747ac8b965bdf7c78
  - logs/run-run-001-async.log sha256=578d0df592ac3edc569fd917117e9d7fa3ce85e8186711a7af3465ab39cf8515
  - logs/run-run-001-cancel.log sha256=2de799ed92b585ce41d51e0e3857817f3d422836dd24a5d4844f5bc7cbd54a1c
  - logs/run-run-001-late.log sha256=7c2ce4f7be47d9519a335baedd7980bc6e813b1bbec0bd7672a5b993aba0b262
  - logs/run-run-002-success.log sha256=fffb78f2eeef78dd5a78ba4e568645bb653705ba5f045278056a428f63b56979
  - logs/run-run-002-reject.log sha256=4fa39741f5082d5a2234b59a11f3aaff8f46496d62262ac6262fb0f5863f69ff
  - logs/run-run-002-async.log sha256=af3da5bcfeb84124ae9566f922b223c473872047be2360f993b3bdb35b40fa8c
  - logs/run-run-002-cancel.log sha256=bb046d23dd922ee31449f05c9dba4935f0b0c7687ac6fd09bdc5ebdf53424cc6
  - logs/run-run-002-late.log sha256=5a974bd7848df514397893d8660a23e06c7f6762c58a048c85b9af4e15d8b19e
  - logs/run-run-003-success.log sha256=e470ff455a2563af348810879c4e200514dae9741a4bc7c98beefe2d55dec022
  - logs/run-run-003-reject.log sha256=c0909ac4c6258a539c5406acd22115eca051cf4376d8c7c8cbf03ea000c07b1c
  - logs/run-run-003-async.log sha256=ed4d205c2cb6c01d4100b9950f4ccf6f2a498ef9b543ce47fd988bb94f7cbb6c
  - logs/run-run-003-cancel.log sha256=efcea924c3829aca63371bd3bbd44ee6908a99cd634776c71fe5cb4d4d3de5a1
  - logs/run-run-003-late.log sha256=1cce046e5e5e9d22f38cc9895c02275cf010a48968d7f92c643f11fdba868f2c
  - logs/probe-asan-step8.log sha256=02585db6da6b62042e8db5316ee840afbd94cf4901feb06596bb80fad6e1195a
  - logs/compat-step8.log sha256=ef99640414548fa1cfb286e38ef3b90084981cb8433f2b0b9fa6ab5648338c35
  - logs/task-start-compat-step8.log sha256=5bd09439b50c34f25e45b49f3876538010a2defea34d2123021529c15d4e82c3
  - logs/probe-blocking-step8.log sha256=60d2353d0a2d8fba45a61d903e62548337f5d86f2609d8ca3ab1770a3cf9b79f
  - logs/probe-late-repeat.log sha256=f9b36a4c0cad4a903e14b1cb67d7965b98ce6d7a9afcb9eea3e7fc046cb7d31a
  - logs/probe-late-run.log sha256=a25dc1f5b2878f44f58c9f990b06e76ea937e666f52b97a320ef56f4f0cb58dd
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-run-002-late.log — build exit 0; host exit 0 (original read's success identity, RESULT=OK); checks 24/24; READ_SUBMIT_SOURCE=LIBUV, LIBUV_RC=0 (submission ACCEPTED), INJECTED_RC=NOT_INJECTED, LATE_CANCEL_READ_SUBMIT real_libuv_call=1 marker, no FAULT_INJECTION; trace: read_submit_returned(4, rc=0) → late_cancel_delay_begin(5) → late_cancel_delay_end(6) → cancel_requested(7) → cancel_returned(8, rc=-16 = UV_EBUSY checked vs -errno.EBUSY, CANCEL_ACCEPTED=0, same req_ptr as submit/cancel/callback/cleanup) → read_callback(9, loop-owner tid, result=20, bytes==fixture sha256 97f0dbc8…) → read_cleanup(10) → buffer_reusable_after_completion(11) → close_callback(12); READ_CALLBACK_COUNT=1, READ_CALLBACK_ERROR=0, exactly one RESULT= line (RESULT=OK), no FAIL_*; cleanups open/read/close = 1/1/1 with exactly one read_cleanup and one read_callback event; LOOP_ALIVE_AFTER_RUN=0, LOOP_CLOSE_RC=0, timeout=False; LATE_CANCEL_DELAY_US=100000 recorded. SOURCE_OBS section binds ownership/delay/cancel/reuse/bounds anchors to host.cpp lines at the logged source sha256.
  - logs/run-run-001-late.log / run-run-003-late.log — independent repetitions, 24/24 each, same order/counts/host sha256.
  - logs/run-run-002-success.log / run-run-003-success.log — preserved successful path on the same candidate: 23/23 each, READ_LEN=20 == fixture (sha256 97f0dbc8…), submit < callback < cleanup < close, LIBUV_RC=0, cleanup 1/1/1.
  - logs/run-run-002-reject.log / run-run-003-reject.log — preserved Step 3 immediate-reject path: 24/24 each, INJECTED_RC=-22, LIBUV_RC=NOT_CALLED, no read callback, host exit 1 expected-negative FAIL_SUBMIT_REJECTED.
  - logs/run-run-002-async.log / run-run-003-async.log — preserved Step 4 async-error path: 26/26 each, LIBUV_RC=0 accepted, callback result=-21 UV_EISDIR same req_ptr, host exit 1 expected-negative FAIL_ASYNC_READ_ERROR.
  - logs/run-run-002-cancel.log / run-run-003-cancel.log — preserved Step 5 accepted-cancellation path on the same candidate: 27/27 each, uv_cancel rc=0 accepted (contrast with the late refusal), callback UV_ECANCELED=-125, host exit 1 expected-negative FAIL_READ_CANCELLED, reuse only after completion+cleanup.
  - logs/probe-asan-step8.log — auxiliary ASan/UBSan probe on the same source sha256: 40/40, no sanitizer finding on success/reject/async/cancel/late; late case checks EBUSY refusal, single success callback, reuse-after-cleanup ordering (stdout positions); argv boundary cases (unknown flag, 4097-char path, no args) exit 2 with usage.
  - logs/compat-step8.log — backward-compatible comparison vs HEAD a00a3915…: exit 0, COMPAT_RESULT=PASS; tracked touches confined to the status file; git diffs over step2/, step3/, step4/, step5/ empty; no existing test/src/production file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step8.log — cumulative comparison from the full task-start SHA a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet, not deferred): exit 0 PASS; cumulative commits 7 (Steps 1–7); committed delta task-start..HEAD 243 paths and worktree-vs-task-start 243 paths, all confined to .pdca/status + .pdca/issue-104-105/, no sensitive paths; uncommitted tracked = status only; untracked non-ignored 0; ignored step8 candidate inputs 34 paths (check-ignore exit 0).
  - logs/probe-blocking-step8.log — exploratory scenario-selection probe: pread on FIFO/PTY-slave gives ESPIPE immediately (no blocking successful read source), regular file control returns; logs/probe-late-repeat.log — 5/5 exploratory repetitions of late mode (exit 0, CANCEL_RC=-16, callback 20, RESULT=OK); logs/probe-late-run.log — one manual exploratory late run. These are probes, not formal scenario runs; formal runs are run-001/002/003 above.
  - Versions/target in run logs (read at run time): g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2; selection per invocation = 5 host runs (success+reject+async+cancel+late) + 5 fresh builds, recorded per scenario log.
- DO method notes: Context7 consulted before new libuv use (resolve-library-id → /libuv/libuv; query-docs for uv_cancel/UV_EBUSY/uv_fs_req_cleanup): uv_cancel cancels a pending request and fails if executing or finished executing; uv_fs_t supported; callback invoked in the future for cancelled requests and freeing before the callback is unsafe; uv_fs_req_cleanup after the request finished. Controlled-late method chosen by DO: submit the real read, then wait a fixed managed 100 ms delay still inside the open callback on the loop-owner thread (so no read callback can be delivered before the attempt), then uv_cancel the same request; libuv's real refusal (UV_EBUSY) is recorded, nothing is cleaned or touched until the single real callback, and buffer reuse (memset) happens only inside that callback after exactly-once cleanup. The delay asserts no worker completion instant (per PLAN: the exact I/O completion moment on the worker is not derivable from these events). Preserved paths share submit_read(): inject mode still returns UV_EINVAL without calling libuv. No loop stop is used anywhere; termination is natural drain. Host callback is not a generated-coroutine resume.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48d1eebfffeMMTKOprwFCc9qr. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: one managed trigger/environment (100 ms loop-thread delay on Linux x86_64, libuv 1.43.0); the already-executing/finished-but-undelivered refusal is shown only through loop-thread observable order — no worker completion instant, no cancel-vs-completion race statistics, no generated-coroutine/native-handoff/CLR claims, no static ownership guarantee; LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-8 freeze checkpoint pair (N=8/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step8.log`)
- cmp exit 0; sizes 259146/259146; mtimes 2026-12-27 16:11:14 +0500 / 16:11:17 +0500.
- Git: only status file modified-uncommitted; no step-8 commit yet; no new publication.

Attested: same current record accessible externally, byte-identical. Binds to 701b010e…9159c0173a9, superseding 8f90529c… pair.

Proceed with independent CHECK of frozen step-8 candidate (uv_cancel→UV_EBUSY before same-request callback ×3 runs, single original-read success outcome, 20 bytes verified, buffer reused only after callback+cleanup, prior scenarios intact, ASan 40/40 as reported). No commit before acceptance; no push without fresh approval.

<!-- end CHECK handoff -->
