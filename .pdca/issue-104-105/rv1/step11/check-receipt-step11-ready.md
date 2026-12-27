# CHECK receipt — Step 11 READY (freeze checkpoint pair attested by primary)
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

## Overlay: pdca-coder sections selected for Step 11 (verbatim)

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

- Receipt kind: Step 11 candidate freeze READY for CHECK (primary-attested freeze pair).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32, attested freeze pair)
- Evidence root (Step 11): .pdca/issue-104-105/rv1/step11/
- Form/scope: pdca-incremental campaign issue-104-105, Step 11 only; overlay pdca-coder; ONE reproducible successful uv_fs_read executed through the generated coroutine from the accepted Step 10 object linked with a real libuv adapter/host: generated ramp submits, host regains control before the callback, exactly one resume of the same frame on the loop-owner thread, generated continuation validates the bytes against the pre-suspend saved local, exactly-once cleanup/destroy/close. No fake callback, no hand-written coroutine, no CLR/Kolt integration, no failure/cancel deliverables, no production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=11, Plan revision r=1, Attempt n=1/3, contract rv1. Step 10 closed N=10/r=1/n=1/3 (ACT completed, accepted, commit 58bca482b469d0e58052be8b274abf2d73dfb277); Steps 1–9 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 11 — none in the frozen candidate (the run-000 runner crash and the wrong-seed probe's first 7/8 run failed on runner/probe-script bugs only; both preserved as records, no candidate defect was frozen during them). Campaign history preserved in status.
- Criteria sources (exact refs): Step 11 boundary PLAN `.pdca/issue-104-105/rv1/plan-step11-boundary.md` sha256 2c77f32983c21b9ecc10e90b193a125e4fcb5027e2cf40c0ed154bd8122fbae2 (104-NATIVE-RUN-1..4; derived from 104-ST2/104-ST3/104-ST4/104-E1/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 10 @58bca482b469d0e58052be8b274abf2d73dfb277 (`step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step10/check-report-step10-accepted.md` sha256 27100b0b4c430b650884cb84a56a7283d320e3075cf97ac71805111a954f92f3).
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 eaf33cc01b7a9b3e9fd76bb329dacf55aff162d2c82027022403badd18605dc1 (cmp exit 0, 363754/363754; log `../logs/external-checkpoint-copy-boundary-step11.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf), exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; recorded constraint LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu (L=$HOME/.local/llvm-14/usr/lib/llvm-14) for extracted tools.
- Frozen candidate (Step 11, source-bound; host source + preserved per-run executables/fixtures and logs):
  - src/host.cpp sha256=fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59
  - build/run-001/host sha256=2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272
  - build/run-002/host sha256=2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272
  - build/run-003/host sha256=2682f319bdb6749057369bdc72a5503d9a551c691fd70e30c9781b82e62c0272
  - build/run-001/input.txt sha256=97f0dbc821cffe0e2ed58b77f208094bc0591a0d9d2a92e2388edae3b83c1a01
  - observation-step11.md sha256=31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f
  - do-report-step11.md sha256=e93210c7b9890c5d37bef08a13b72034b210fb81279f91ba37f1615c3427e405
  - check-packet-step11-pending-attestation.md sha256=4cd6168a52203f9273708f7083c08a353e2409c090f43e2f7cd783bd72402b6e
  - run_host.py sha256=4a101516640d1d9b3c5e4ddf6a6d56e1dfff50434e1574eed51427be37e8e99f
  - probe_wrong_seed.py sha256=70c5d000ec5205a8e626a3f1221bc0f5322d5d859ddeeafd4035ac0277aafb7b
  - probe_asan.py sha256=0aabdd3991ea1d526a95ec40a41cc88550bd23bb82bba675e8ef36a3f59965a1
  - verify_step11.py sha256=e3972fe7473e59f1b51caedbd3112c5445b7a6818ce3158b4062e82a23b5dce8
  - collect_compat.py sha256=a1dd7233fa51b99ccad5a1891e4ebde84d6086e4a86e0f177fd52f02d6a28c5b
  - collect_task_start_compat.py sha256=d2ed0cbb9593166fc08288b6c555db2d22454371445638b304a5ff8e367ca92b
  - open_status.py sha256=eb839f34b9a59fe99b98113df8bdb1cf0395716d50b9e0035bd0350ae3d34c1f
  - freeze_status.py sha256=e5c7c58dedebcc891766916aebaa7a675845bb63c1d800eb4199298ca209b92e
  - build_packet.py sha256=c0f0fa6824ce99e4fe7572241d4adefa388f97488b1b3c3aa78b38a617b8a119
  - build_ready_receipt.py sha256=18e46acb0c9f98ed9386c0ac6dbb5032c22d29a990c5da7f97f4e72d34d60777
  - copy_checkpoint.py sha256=ad8a4d951fe79c5337666d8081aa75aa0fad3ac79500c68fb8776cfde0235f31
  - logs/run-step11-run-000-runner-crash.log sha256=fd8e48c5da78cad50a467b440f97a05cc639dc1fc8ddce0843fc0cd6b6910be3
  - logs/run-step11-run-001.log sha256=754ebced29532f45ac7d431d831e775166fe247d10df8634e50175112be4505e
  - logs/run-step11-run-002.log sha256=4bc64d45801ef1cf6ba71befc1b2c8aa14bf184fa84a4a8cabb85bd4f3cc7ba7
  - logs/run-step11-run-003.log sha256=6e190382096ea74d5ef269c183ccb85504aacfa73639160afc2f7e242018e1c1
  - logs/probe-wrong-seed.log sha256=aa9b9d8bd8302fd52d543ce98a5d6baa3d893ab118bda85a17de6fa82a63f3ce
  - logs/probe-wrong-seed-first-failed.log sha256=67d189a52b16f3899996ce7769d7e8254bc568a4d2e0402bab7a2aa065a207e2
  - logs/probe-asan-step11.log sha256=044dfe825a397e37dd156c1463437197850a47229ed312cfe2b553a1e53cc549
  - logs/verify-step11.log sha256=11432e071ffd0e25b94c545a2c187bd3ee9865ebf9cf1b217f120c324d1b21f3
  - logs/compat-step11.log sha256=0b8b4eb385ad4e2550794e94334bc39c3673ae72b879604f618e2e459aabc46c
  - logs/task-start-compat-step11.log sha256=a06ecb093b724286bb19565ad9ac01d4400472902fa50ea94520dc08ea6c471a
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step11-run-001.log / -002.log / -003.log — three independent builds+executions (build argv `g++ -std=c++20 -O2 -Wall -Wextra -Werror src/host.cpp <accepted step10 .o> -o build/run-00X/host -luv`, host argv `host input.txt 67`): build exit 0, host exit 0, 34/34 checks each; executables byte-identical (30600B sha256 2682f319…e62c2); full sequenced host trace and pinned-kit llvm-nm inspections per run.
  - Trace (identical order/counts in all three runs; seq in logs): open_callback → open_cleanup → suspend_read_call_begin(seed=67) → adapter_submit_read_begin → adapter_submit_read_returned(rc=0, LIBUV, req_ptr) → suspend_read_returned(handle, done=0) → yield_confirmed → read_callback(same req_ptr, result=20, loop tid) → read_bytes_copied → read_cleanup → outcome_published(tag=1,count=20,first=108) → resume_begin(same handle) → outcome_tag/count/copied_first_byte getter calls (1/20/108, call_count=1 each) → adapter_store_result_valid=1 → resume_end(done=1) → buffer_reusable → destroy_begin/end(same handle) → close_submit/callback/cleanup → LOOP_CLOSE_RC=0; RESULT=OK.
  - logs/probe-wrong-seed.log — semantic probe outside the candidate (seed=68, expected-negative): same real read and single resume, but the generated continuation stores result_valid=false (RESULT=FAIL_GENERATED_VALIDATION, host exit 1); distinguishes the generated saved-local check (post-IR trunc(seed+41) comparison) from host-side byte checking. First probe run 7/8 (probe-script RESULT-suffix parser bug; host trace correct) preserved in logs/probe-wrong-seed-first-failed.log; logs/run-step11-run-000-runner-crash.log preserves the runner's initial log-directory crash (no evidence taken from that attempt; candidate unchanged).
  - logs/probe-asan-step11.log — ASan+UBSan build of the same host linked with the same accepted object: exit 0, RESULT=OK, no sanitizer diagnostics (5/5).
  - logs/verify-step11.log — 55/55 candidate-bound assertions PASS (exit 0): accepted input hashes, source anchors (single suspend_read call site, single resume/destroy transitions, single uv_fs_read inside adapter_submit_read, seven adapter_* definitions), independent re-parse of all three run traces (order chain, loop-owner tids, same handle/req identities, getters+store inside the single resume), exe/fixture hash re-computation, preserved-failure and compat bindings.
  - logs/compat-step11.log — backward-compatible vs HEAD 58bca482b…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 10 object and Step 9 product files) empty.
  - logs/task-start-compat-step11.log — cumulative from a35bd10c…: exit 0 PASS; 10 commits (Steps 1–10); 401 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step11 inputs 26 at recording.
  - Versions/target in run logs: g++ -std=c++20 -O2 build, GCC 11.4.0, libuv 1.43.0, uname -m x86_64; accepted object is the Step 10 `-O0`/pic x86_64-pc-linux-gnu emission (no re-emission in this step); selection per formal run = 1 fresh link + 1 host execution + 2 pinned-kit inspections (no stale executable, no zero-selection).
- DO method notes: the adapter implements the seven external operations of the accepted object for real over libuv; submission happens inside the generated ramp via adapter_submit_read, and the terminal callback (same request, loop thread) copies the bytes, cleans up exactly once, publishes the outcome, and claims the single transition through the generated adapter_resume_or_destroy(handle,false); destruction later goes through the same generated helper with true. Seed 67 is chosen by the runner so trunc(67+41)=108 equals the fixture's first byte; the comparison itself is generated code (post-IR resume lines), proven load-bearing by the wrong-seed probe. Context7 (/libuv/libuv) supplied uv_fs_read/cleanup/uv_run semantics before first use.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d489742c3ffe3sm0TCGgbPhO8W. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: single successful path on one fixture/target/toolchain (x86_64, libuv 1.43.0, accepted -O0 object); submit-rejected/async-error/cancel outcomes of the generated coroutine, both handoff orderings, cross-thread resume, elision/O0-O2 measurements, LLVM-dependent #104 remainder and all #105 remain open; no worker completion instant is inferred from the trace.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-11 freeze checkpoint pair (N=11/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step11.log`)
- cmp exit 0; sizes 381257/381257; mtimes 2026-12-27 17:14:44 +0500 / 17:14:50 +0500.
- Git: branch in sync with origin at step-10 commit 58bca482b (ls-remote verified earlier); only status file modified-uncommitted; no step-11 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 77a41878…5d3da3d0c13a1601e56225a4ebb9e44f596de8c32, superseding eaf33cc0… pair.

Proceed with independent CHECK of the frozen step-11 candidate (generated coroutine object linked with the libuv adapter and successfully executed 3×: control returned to host before callback, exactly one resume of the same frame, byte check inside the generated continuation against the pre-suspension value, exactly-once cleanup; wrong-seed control produced the expected check failure — as reported). Error paths, cancellation and reverse handoff order remain open (later steps). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
