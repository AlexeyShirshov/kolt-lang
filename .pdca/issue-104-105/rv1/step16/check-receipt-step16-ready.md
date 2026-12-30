# CHECK receipt — Step 16 READY (freeze checkpoint pair attested by primary)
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
mode: candidate

- Receipt kind: Step 16 candidate freeze (READY; freeze pair attested by primary, literal attestation below).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 16): .pdca/issue-104-105/rv1/step16/
- Form/scope: pdca-incremental campaign issue-104-105, Step 16 only; overlay pdca-coder; ONE comparable O0/O2 pair for a direct call of the already-working generated coroutine: identical real direct read/workload/target (fixture 20 bytes, seed 67, offset 0) and explicit real coroutine lowering in both variants (common accepted Step 9 post-lowering input, CoroEarly/Split/Elide/Cleanup already applied there), actual coroutine optimization at the stated level in both (treatment = opt IR pipeline level + llc level on the generated module; O0 object plus O2 host alone is NOT the comparison and is not claimed as one), successful result via the seed saved in the frame before suspension (generated validate inside the single resume). IR/machine-code/generated-code-size comparison over identically defined scopes, retained spills/inlining/elision only where proved. Runtime frame metric: actually executed frame allocations and requested frame bytes per successful read in repeated post-warmup runs (denominator/population/limits defined; startup/compiler/other categories excluded by construction). Persistent frame layout size/alignment reported separately from the runtime metric and from native stack (out of scope). No timing-isolated-from-I/O claim, no full-matrix claim; indirect call and native-stack measurement remain open. Accepted Step 9 generator/IR, Step 10 object and Step 15 host/provenance preserved unchanged; work only in isolated step16/. #105 not opened.
- Treatment definition (exact): common input step9 post-lowering IR sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df. O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`. O2 = `opt -passes=default<O2>` then same llc at `-O2`. Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; no provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror step16/src/host.cpp <variant.o> -o <exe> -luv -Wl,--wrap,malloc -Wl,--wrap,free` (host -O2 is a fixed background constant, not the treatment). Execution identical: `<exe> build/run-00X/input.txt 67 20 100` (warmup 20, measured 100). Supplementary cross llc objects (O0-IR at llc -O2, O2-IR at llc -O0) are recorded per run but NOT executed and make no execution claim.
- Frame metric definition: denominator = successful reads (every per-iteration condition incl. generated result_valid=true) with iteration >= warmup in the same process. A frame allocation is a wrapped (--wrap,malloc, statically linked objects only) malloc during the synchronous suspend_read window whose returned pointer equals that iteration's frame handle; requested bytes = its size argument. Snapshot at first measured iteration excludes startup/warmup; shared-library internals are unwrapped/excluded. matched=0 would be printed explicitly with the window candidate list and cross-checked against the object's malloc reference (in this candidate matched=1/40B on every iteration, so no zero case arose).
- Counters (from status; verify against it): Cycle N=16, Plan revision r=1, Attempt n=1/3, contract rv1. Step 15 closed N=15/r=1/n=1/3 (ACT completed, accepted, commit 978340b2195bb5cee1ff4d907aa5d6066cce2027); Steps 1–15 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 16 candidate — no candidate defect (formal runs 118/118 ×3). Evidence-tooling first failures preserved, candidate unchanged at each fix: (1) runner ELF parser e_shoff offset 116/118 ×3 (logs/run-step16-run-00X-first-failed.log); (2) verifier substring token false positive on "synchronous" 44/45 (logs/verify-step16-first-failed.log); (3) wrong-seed probe KV regex missing digits 18/20 (logs/probe-wrongseed-step16-first-failed.log). Campaign history preserved in status.
- Criteria sources (exact refs): Step 16 boundary PLAN `.pdca/issue-104-105/rv1/plan-step16-boundary.md` sha256 f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39 (104-DIRECT-OPT-1..3; derived from 104-O1/O2, 104-ST3, 104-E3 in scout-issue-104 refs above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 15 @978340b2195bb5cee1ff4d907aa5d6066cce2027 (`step15/src/host.cpp` sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step15/check-report-step15-accepted.md` sha256 4b5fb3064185b6461f88300b2c6342ab35357dc64e01a9c5523e759c2ad45328; retrospective `step15/retrospective-step15.md` sha256 dc7687f9f50553f5692720cf73f8a0c60b1e8b6522a00f6969c2915dae9e8974; Step 6 ownership-model acceptance not revised).
- Boundary checkpoint attested by primary: pair sha256 dcf4d2a8f5f1aec150ec19acca035f36039e76ec623c49907c0e9b39d73bae42 (cmp exit 0, 573868/573868; mtimes 2026-12-27 18:28:37 +0500 / 18:28:40 +0500; log `../logs/external-checkpoint-copy-boundary-step16.log`); supersedes 626835e2… pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools). No provisioning in this step.
- Freeze checkpoint attested by primary (literal attestation below, verbatim): pair sha256 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4 (cmp exit 0, 594844/594844; log `../logs/external-checkpoint-copy-freeze-step16.log` sha256 1aca32e6ca29ca469f10c08cae26205281fe66663746c2ff8959eb9b2d453fb0); this ready receipt is produced only after that attestation; supersedes dcf4d2a8… pair.

PRIMARY ATTESTATION — step-16 freeze checkpoint pair (N=16/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step16.log`)
- cmp exit 0; sizes 594844/594844; mtimes 2026-12-27 18:36:05 +0500 / 18:36:12 +0500.
- Git: ahead 1 (step-15 local commit 978340b21, not pushed); only status file modified-uncommitted; no step-16 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 7d06bb25…02a4ffe4, superseding dcf4d2a8… pair.

- Frozen candidate (Step 16, source-bound; run-001 files identical across runs 001–003 by sha256):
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
  - run_compare.py sha256=47a5836214674a2d8fc6b2ee2a2dc11676aa0b68cbdd688bf1828ab6abf1a94d
  - verify_step16.py sha256=c8eda00ab420ef44c07912edd14db1b474856459cd48bbae118a98b4d2b889e7
  - probe_wrongseed.py sha256=55acffb7b5d3d471c50c655667177b5da1e6e236a29577fb7c512b0969a170ed
  - collect_compat.py sha256=b7941adfb9f61bb8ffaf7e04b30dfd4df65a4d5fd8f1f45941a46102e193f49a
  - collect_task_start_compat.py sha256=1c60a32d898716ceb050be612f178d00418c18d996a7f4e5b5ef21e0e2a571fb
  - open_status.py sha256=f95cfa04a168b94b24d014c2e0fb0b265875c5980bb04b3e7a242061e90c8caa
  - logs/run-step16-run-001.log sha256=f186f1fd6078ead7d857d9f5f5ebe25c7a1f231515508570cbc5ee7294e6503f
  - logs/run-step16-run-002.log sha256=372bb67b2735d7446123a22317af9b6c0ed63284135c972d34eab27daafa3572
  - logs/run-step16-run-003.log sha256=dc5e372a82b12ee31e06d17f2b8ceea4851a79a8b5c7d2f3a782d683283fdbf6
  - logs/run-step16-run-001-first-failed.log sha256=8279d0641ade0192f77cf544e747a1bd011a94322329337fc3188a9d0bf43cf0
  - logs/run-step16-run-002-first-failed.log sha256=0a8b7a126beaca6b5b98c78f15262bcb57b3fd9f8f7265878cb92643f7d42579
  - logs/run-step16-run-003-first-failed.log sha256=7220c6951f4e0f27a13dcaa6f16cdc2ffa0f110b7fea35d8331246fc091ed555
  - logs/verify-step16.log sha256=25b5e6640fe1dd7f71a1383d1a78f5253221fe0699e6add4c5c7a615aeff5635
  - logs/verify-step16-first-failed.log sha256=a77c9d2b6c7995848f93a2b7676226608b5ffb0f5c8614dae6c9fab45f32222f
  - logs/probe-wrongseed-step16.log sha256=82e814c125f411c59feb525e9009dc2a6cf1d39750d0d24691ff33a4bdf3d760
  - logs/probe-wrongseed-step16-first-failed.log sha256=28e8970d22867d26c547912566697cef47f96cf4a1bd4801228fc313dbed41e9
  - logs/probe-opt-llc-step16.log sha256=d3b033c54a617791d838f0cb6c171d2136c9b59bce02010041731e27c22e27a3
  - logs/probe-smoke-step16.log sha256=983944132b13d8889ecae0d5328aa306ad66fef2f07f1264b8f67d91f40f9c68
  - logs/compat-step16.log sha256=1f3868197125c864ec4f13d1aaf088f80b0143a22334b8ab600786212888fc8b
  - logs/task-start-compat-step16.log sha256=4670b2fcb407fdd2886ee9e4e345600742795f7960a59595eca9f8d3b147cef5
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step16-run-001.log / -002.log / -003.log — per run: opt exits 0 + verify exits 0 for both IRs; llc exits 0 both objects (+ labelled supplementary cross objects, not executed); pinned-kit inspections (llvm-nm -g/-u/-S, llvm-readobj --sections, llvm-objdump -d, llvm-size) exit 0; identical host builds exit 0; identical executions (warmup 20 + measured 100) exit 0: checks 118/118 each. Key per-variant numbers (identical every run): IR 17924B (O0, sha256 95624b05…) vs 5784B (O2, b1e887f9…); object 3568B (ea72e7f6…) vs 2120B (b711a61c…); .text 1031B vs 293B; coroutine symbol sum (suspend_read/.resume/.destroy/.cleanup) 935B (199/227/262/247) vs 236B (132/99/5/absent); module function sum incl helpers 984B vs 250B; measured frame allocations 100/100 successful reads and 4000 requested bytes per variant per run (1.000000 and 40.000000 per read, all sizes 40, zero variance); frame-free matched 100 measured; caller offset inside suspend_read (O0 32<199, O2 26<132).
  - Per-iteration trace (every iteration, both variants): iteration_begin → suspend_read_call_begin → adapter_submit_read_begin/returned(rc=0, LIBUV, offset=0) → suspend_read_returned(done=0, direct_call=1) → frame_allocation_classified(matched=1, requested_size=40, candidate_count=1, overflow=0) → yield_confirmed → read_callback(result=20) → read_bytes_copied(20) → read_cleanup(1) → outcome_published(tag=1) → resume_begin → generated tag/count/first getters → adapter_store_result_valid(1) inside resume → resume_end(done=1) → buffer_reusable → destroy(1) → frame_free_classified(matched=1) → iteration_complete(ok=1). Snapshot event at iteration 20 binds measured delta to summary; runner recomputes numerator/denominator from events independently of host summary.
  - IR observations (in run logs, rechecked by verifier): frame type identical both variants `{void(Frame*)*, void(Frame*)*, i8*, i8*, i32, i1}`; malloc(40) resolved in both IRs (O0 via zext %size.ext, O2 literal tail call) and undefined malloc/free in both objects (no allocation elision); 3 spill stores in ramp and seed reload in resume in both (spills retained); O2 merges/eliminates the separate .cleanup body (destroy = single tail free), resumers table and devirt trigger absent at O2 (present/absent as recorded); adapter_coro_done/adapter_resume_or_destroy remain separate defines in both (no helper inlining claimed); no coro body calls / no presplit in either variant IR.
  - Frame layout (separate from runtime metric): offsets 0/8/16/24/32/36, size 40 bytes, alignment 8 (computed by verifier from the IR type + datalayout; corroborated by dereferenceable(40) and malloc argument 40 in both). Not native stack usage; allocator overhead not claimed.
  - logs/probe-wrongseed-step16.log — semantic probe on run-001 executables: seed 0 (expected byte 41 ≠ 'l') gives real 20-byte read but generated store=false, exit 1 expected-negative, 0 successful reads, frame allocation of the failed iteration still matched=1/40B, per-read q6 sentinel -1 DEN=0 (undefined, not zero); 20/20 PASS.
  - logs/verify-step16.log — 45/45 PASS (exit 0), no product rerun: cross-run IR/object identity, layout computation 40/8, ELF .text parse, cleanup/resumers presence pattern, run-log event recounts (240 frame events matched=1/40 per log, 240 iteration_complete ok), probe/compat bindings, host wrap/handle anchors, no clock API tokens in host.
  - logs/probe-opt-llc-step16.log (exploratory, not candidate) — pinned-kit opt/llc matrix on the accepted input incl. legacy-shorthand equivalence of -O2 output and cross llc sizes; logs/probe-smoke-step16.log — tiny-count smoke (2+3) both variants + wrong-seed smoke, exit 0 recorded.
  - logs/compat-step16.log — backward-compatible vs HEAD 978340b21…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 15 host, Step 10 object, Step 9 product files) empty.
  - logs/task-start-compat-step16.log — cumulative from a35bd10c…: exit 0 PASS; 15 commits (Steps 1–15); 584 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step16 inputs 61 at recording.
  - Versions/target in run logs: g++ 11.4.0, libuv 1.43.0, uname -m x86_64, kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1); selection per formal run = 2 opt + 2 verify + 2 primary llc + 2 supplementary llc + 12 inspections + 2 host builds + 2 executions of 120 direct reads (no stale executable, no zero-selection).
- DO method notes: the Step 16 host reuses the accepted Step 15 success-path discipline (single suspend_read call, single resume transition, generated validate from spilled seed, exactly-once cleanup/destroy) and adds (a) bounded repetition chaining the next direct read only after callback+cleanup+resume+destroy of the previous, and (b) --wrap accounting classified retroactively by handle-pointer equality inside the ramp window (caller offset cross-checked against the linked suspend_read symbol). Context7 (/llvm/llvm-project v14) supplied the opt default-pipeline and llc forms before first use; GNU ld --wrap form confirmed by local ld --help. No new libuv API beyond the accepted Step 15 surface.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d484ed11affeCbGBy5MbeHk0pF. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: one generated target, one 20-byte workload at offset 0, one seed, loop-thread serialization, one toolchain — indirect call comparison, native stack measurement, full #104 matrix (two ABI-compatible targets with different live state, sync baseline #62, ABI conclusions for an unknown target), timing isolated from I/O, and all of #105 remain open and are not claimed; ASan not run for this step (--wrap conflicts with sanitizer malloc interposition; object uninstrumented) with the substitute bindings above.
Proceed with independent CHECK of the frozen step-16 candidate (O0 vs O2 on a direct call of one generated coroutine, 3 series, identical real read in both variants; coroutine machine code 935→236 bytes; measured in BOTH variants: 1 frame allocation and 40 requested bytes per successful read, layout 40 bytes alignment 8; indirect call and stack NOT measured — out of step scope). No commit before acceptance; no push/PR without fresh approval.

<!-- end CHECK handoff -->
