# CHECK receipt — Step 10 READY (freeze checkpoint pair attested by primary)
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

## Overlay: pdca-coder sections selected for Step 10 (verbatim)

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

- Receipt kind: Step 10 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86, attested freeze pair)
- Evidence root (Step 10): .pdca/issue-104-105/rv1/step10/
- Form/scope: pdca-incremental campaign issue-104-105, Step 10 only; overlay pdca-coder; ONE reproducible native relocatable object for x86_64-pc-linux-gnu emitted by the pinned LLVM 14 kit from the accepted Step 9 post-lowering module, with defined entry points and external dependencies distinguishable in the object itself. No libuv linkage, no coroutine execution, no new provisioning, no edits to the original generator/production/normal build. #105 not opened.
- Counters (from status; verify against it): Cycle N=10, Plan revision r=1, Attempt n=1/3, contract rv1. Step 9 closed N=9/r=1/n=1/3 (ACT completed, accepted, commit bea13d7e87eb610e4cdf2949517d09c17ffd1ab4); Steps 1–8 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 10 — none (the pre-lowering probe segfault is an exploratory probe outside the candidate, and the verifier's first 51/56 run failed on verifier-side bugs only; both preserved as records, no candidate defect was frozen during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 10 boundary PLAN `.pdca/issue-104-105/rv1/plan-step10-boundary.md` sha256 ae32c163a67ebca4fa0ba856a8fa7cfe175b3f2daf8fa3823d73a253e593ae9c (104-NATIVE-OBJ-1..3; derived from 104-ST2/104-H1/104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 9 @bea13d7e87eb610e4cdf2949517d09c17ffd1ab4 (`step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; accepted verdict `step9/check-report-step9-accepted.md` sha256 0da912d917178ec5fae99041488e4fa0d0e176b82b31b83d20e56f295f456fb2).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 c394f790f26129e0223e3ef0506f98e1dc686de49048abef8a2a7b50467083d7 (cmp exit 0, 327759/327759; log `../logs/external-checkpoint-copy-boundary-step10.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools.
- Frozen candidate (Step 10, source-bound; the object is the small preserved artifact, per-run objects are reproducible runner output):
  - obj/suspend_read_104.o sha256=c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9
  - obj/run-001/suspend_read_104.o sha256=c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9
  - obj/run-002/suspend_read_104.o sha256=c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9
  - observation-step10.md sha256=4cc3217151e279d5c1692a5fc73a711341f474d2cee28a8cc1cc35c841aa294b
  - do-report-step10.md sha256=942a12c8f24db8667388f8b93d2040e9151102065ac8ad39922e6a6134731934
  - check-packet-step10-pending-attestation.md sha256=33ee15b0cb9879391a4505b7ed9fcbc14534531c03cedfc95540597d0f150b8f
  - emit_object.py sha256=61ee358587fbffec8293e2071fd60405375c75bb597ec52ba656a33ef1040945
  - verify_step10.py sha256=2d2d6d73e9f79a68475d1a26cf68f559d2ce9b65255465d093f6204708122f1d
  - probe_pre_object.py sha256=f0776d4e870fc9f077d9c9c87f8a1c019ba3bc4f8fc22d7972d41f9c71ab413a
  - collect_compat.py sha256=345caabb993cc423b6fe2e3ec13719a7e78520d27c474ce219298b28bdf5c886
  - collect_task_start_compat.py sha256=22ddcc07afacd4c782ed13f0c48cf4090f95c62d11a90bb5eba7ba58a099ebb8
  - open_status.py sha256=fd5f7f6d50bb3e4fd234aea7b5fb6522e22c070feb7dcf62911eeab37035342e
  - freeze_status.py sha256=bf2c42bdfd40d99d7f36e7aaf3107e735ab1e9c989cf76abed274e29ce7105e5
  - build_packet.py sha256=7f3d43f14339f7cf3c2834fd05860e869f79a40856ab437155e3408e63ce86db
  - build_ready_receipt.py sha256=e188b4f518d2705c7404d2d6f6de6c2ef5612713db119cf31055dd88757af7e4
  - copy_checkpoint.py sha256=50e6be375cbb9cd29834b9b78e159d8e313cae1eafad846731e42574101f711e
  - logs/run-step10-run-001.log sha256=c945a72f02530c902b5ef9566ab0311025dbc0c4f281541d7371a229ef3fc90c
  - logs/run-step10-run-002.log sha256=cf36e23694c46d42b6f2a3a3f0566e27d677c0f406bcdc046502c09ac94872ce
  - logs/run-step10-run-003.log sha256=fe9a9fe84d3a6cd0bc81d1d1cf5258f2779100c9bb78260b596118a2bb2810fc
  - logs/probe-pre-lowering-object.log sha256=5b8e70791d0e5382e530be0419af87f82464695607833cf4d72ac9e7b0428c8a
  - logs/verify-step10.log sha256=b713cfa39059acc1bf29405c2b95ca53bb0b6b1f93df4564c06c8338e07e0861
  - logs/verify-step10-first-failed.log sha256=7b8c95321b57cbbdeaf4f400c553a4b02edef3e07a1ab042e481c1ceb7dadca0
  - logs/compat-step10.log sha256=39347d678d18cf3e95e4d06ff58f29039266fb7871b6ad13f1d02ecfd578a0c9
  - logs/task-start-compat-step10.log sha256=19fe28f3146b0f648c6c6e1eb5997fa7bc9bfc8fec23b05521e10391ba7f7b8c
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step10-run-001.log / -002.log / -003.log — three independent emissions with the pinned kit (absolute llc path, `-mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`, recorded LD_LIBRARY_PATH): llc exit 0, RESULT=PASS each; candidate object sha256 c1f72e3d…a39d9 (3624 bytes) identical in all three (cmp exits 0/0 recorded in observation); full llvm-nm/readobj/objdump outputs per run.
  - obj/suspend_read_104.o — ELF64 LE relocatable, EM_X86_64, no program headers; `.text` 1047 bytes; `.data.rel.ro` 24 bytes holding the 3-pointer resumers table with R_X86_64_64 relocations to the outlined bodies.
  - Defined symbols (llvm-nm): global T `suspend_read` (0x0/199), `adapter_coro_done` (0xd0/10), `adapter_resume_or_destroy` (0xe0/39) — exactly the non-internal defines of the accepted post IR; local t `suspend_read.resume` (0x120/227), `.destroy` (0x210/262), `.cleanup` (0x320/247) — exactly its internal defines.
  - Undefined symbols (llvm-nm -u) — exactly 9: `malloc`, `free`, `adapter_submit_read`, `adapter_cleanup_request_once`, `adapter_publish_submit_rejected`, `adapter_outcome_tag`, `adapter_outcome_count`, `adapter_copied_first_byte`, `adapter_store_result_valid`; all 23 .rela.text entries are R_X86_64_PLT32 with exactly these targets. No `uv_*` symbol is present; the seven adapter_* externals have no bodies in the object and are not presented as implemented operations.
  - Disassembly anchors (llvm-objdump -d in run logs): ramp `movl $40` before the malloc PLT32 call and frame-slot stores at offsets 0/8/24/16/32/36; `adapter_coro_done` lowered to load+test+set null-check; `adapter_resume_or_destroy` via `callq *(%rax)` / `callq *8(%rax)`; resume reloads seed from slot 32(%rax) and `addl $41` before outcome validation calls. observation-step10.md maps each anchor to post-IR lines.
  - logs/probe-pre-lowering-object.log — same llc recipe on the accepted PRE-lowering IR: exit -11 (SIGSEGV in X86 DAG->DAG on @suspend_read), no object produced (probe_object_exists=False); distinguishes the post-lowering input from pre/renamed/smoke inputs. Exploratory probe outside the candidate.
  - logs/verify-step10.log — 56/56 candidate-bound assertions PASS (exit 0): input/gen hashes, independent ELF header/section parse of the object bytes, IR↔object defined/undefined symbol-set equality, relocation targets and resumers addresses vs nm, disassembly anchors, run/probe bindings. First failed verifier run (51/56, verifier-side bugs) preserved in logs/verify-step10-first-failed.log.
  - logs/compat-step10.log — backward-compatible vs HEAD bea13d7e8…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 9 product files) empty.
  - logs/task-start-compat-step10.log — cumulative from a35bd10c…: exit 0 PASS; 9 commits (Steps 1–9); 367 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step10 inputs 14 at recording.
  - Versions/target in run logs: llvm-config 14.0.0, llc "Ubuntu LLVM version 14.0.0" (pinned package 1:14.0.0-1ubuntu1.1 per primary log), uname -m x86_64, emission target x86_64-pc-linux-gnu; selection per formal run = 1 llc emission + 9 kit inspections of the actual object (no stale object, no zero-selection).
- DO method notes: emission by the extracted kit `llc` directly on the accepted post-lowering IR file (no generator rerun, no IR edit); `-O0` and `-relocation-model=pic` are the recorded recipe choices of this step (identical argv in all three runs). Context7 (/llvm/llvm-project, version 14) supplied llc/llvm-nm/llvm-readobj usage before first use; all flags confirmed by pinned-kit exit 0. Unresolved externals are expected in a relocatable object and are the explicit link-time remainder, not a defect.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48a54ddbffeinH6B1QvhWbLX9. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single module/target/toolchain (x86_64-pc-linux-gnu, LLVM 14.0.0, -O0/pic recipe); generated coroutine not executed, no linking with any adapter/libuv, no runtime resume/handoff-order evidence, no elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-10 freeze checkpoint pair (N=10/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step10.log`)
- cmp exit 0; sizes 343761/343761; mtimes 2026-12-27 16:58:50 +0500 / 16:58:54 +0500.
- Git: ahead 1 (step-9 local commit bea13d7e8, not pushed); only status file modified-uncommitted; no step-10 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 0a5f8bcd…89e6fa86, superseding c394f790… pair.

Proceed with independent CHECK of the frozen step-10 candidate (LLVM 14 relocatable x86-64 object from accepted lowered IR, 3624 bytes, byte-identical across 3 runs, coroutine machine code present, 9 external dependencies recorded, artifact checks 56/56 as reported; linking and execution NOT performed — out of step scope). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
