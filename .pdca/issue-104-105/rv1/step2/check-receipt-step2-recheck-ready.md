# CHECK receipt (ready, recheck) — Step 2 libuv host candidate, evidence round 1 (N=2/r=1/n=1/3)
Status of this receipt: READY for independent recheck routing. Packaging only, derived from `check-receipt-step2-ready.md` after fresh primary attestation (verbatim below). Candidate, status and run logs are unchanged; no rerun, attempt, commit or publication. Counters (N/r/n) are read by CHECK from status, not restated here.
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

## Overlay: pdca-coder sections selected by Step 2 PLAN (verbatim)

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

- Receipt kind: recheck after evidence-only round 1 (prior CHECK not accepted: 104-HOST-3 and §Security boundaries unverified; two proving actions gathered; candidate/counters unchanged).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 2): .pdca/issue-104-105/rv1/step2/
- Form/scope: pdca-incremental campaign issue-104-105, Step 2 only; overlay pdca-coder; isolated libuv host, no LLVM/coroutine/production/normal-build changes. #105 not opened.
- Counters (from status; verify against it): Cycle N=2, Plan revision r=1, Attempt n=1/3, contract rv1 (recovery-bound: missed ACT-boundary N advance appended by sole writer before first CHECK; see recovery addendum below). Step 1 closed N=1/r=1/n=3/3 (ACT completed, accepted, commit f9232616a2cf2a795f57e41c740aa4852e8f171a).
- Defect history: Step 2 — none. Campaign/Step 1 history preserved in status (B3-managed-await-boundary, B3-native-gap-evidence, B3-llvm-free-scope, B4-checkpoint-current-attempt; all confirmed fixed / no recurrence at Step 1 acceptance).
- Criteria sources (exact refs): Step 2 boundary PLAN `.pdca/issue-104-105/rv1/plan-step2-boundary.md` sha256 3087f845f5f05cb178b69ad0397809b4aa3ca44207b987ca66c95c10844f41a1 (§Результат и приёмка шага 2, 104-HOST-1..3; derived from original 104-ST3/104-ST4/104-E1/104-E2 in TASK/scout-104). Global criteria unchanged in PLAN r1 (`.pdca/issue-104-105/rv1/plan-r1.md` ref in status).
- Frozen candidate (Step 2, source-bound; binary is reproducible output of run_host.py and was removed after runs — runner rebuilds and deletes stale binary each run):
  - src/host.cpp sha256=7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db
  - run_host.py sha256=efa6c63932a7cf9a8e2330e73d2f3581c8d9b426920da9d795cbd209b85be57f
  - collect_compat.py sha256=2996e8070d4f3d68c3c6d52b231d3f4cef3dcc460488944c9e64100f270efb0d
  - README.md sha256=374fd4de80556af3b8dcff02a3912695f6c35ceddc7bfdcb1b6fee654d294606
  - logs/run-step2-run-002.log sha256=83d0398c7b023cc14c97392d4f97e2e7eb61ea817b1c975d9fb0004d00ac0044
  - logs/run-step2-run-003.log sha256=0fb2cdaf46125258b37e40990bf17917adbf37bb19e4f4fad0429f28291298ca
  - logs/run-step2-run-001.log sha256=ed5c3e9ebee18389e8b395228eadf1bb1ab05a143f01ad6f2225af0d7fb1f5ea
  - logs/compat-step2.log sha256=c80a12b96407d593f75ab63547a31bd91ae57a2442725c594c1b07f04d42a18f
  - do-report-step2.md sha256=a0642a1c142671c9e6f2047f6c262ce4fd167c803c578c18f5eed4bc618bff13
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step2-run-002.log — build argv exit 0; host argv exit 0; checks 18/18 passed, 0 failed; READ_LEN=20, READ_HEX decodes to fixture bytes sha256 97f0dbc8...; events open_submit_returned=1 < before_uv_run=2 < open_callback=3 < read_submit_returned=4 < read_callback=5 < read_cleanup=6 < close_callback=7; THREAD_MATCH=1 (callback tid == loop-owner tid); READ/OPEN/CLOSE cleanup counts all 1; LOOP_ALIVE_AFTER_RUN=0; LOOP_CLOSE_RC=0. Versions/target in log: g++ 11.4.0, libuv 1.43.0, Linux x86_64 WSL2.
  - logs/run-step2-run-003.log — independent repetition, same source hash, exit 0, 18/18.
  - logs/run-step2-run-001.log — preserved FAILED first build (exit 1: uv_fs_t has no `status` member; fixed to result<0 checks, runs 002/003 rerun on corrected source). Retained evidence, not hidden.
  - logs/compat-step2.log — backward-compatible comparison vs HEAD f9232616a...: exit 0, touched tracked paths confined to .pdca/status/issue-104-105.md (step2/ is git-ignored evidence; no existing test/src/production file touched). Existing-test baseline unchanged; no existing tests run (none changed; JDK/full gate not claimed).
- DO method notes: Context7 consulted before libuv code (resolve-library-id returned /libuv/libuv; query-docs returned uv_fs_read/uv_fs_open/uv_fs_close/uv_fs_req_cleanup signatures). Host drives uv_run on the main thread; uv_fs work runs on libuv workers, callbacks are delivered on the loop thread (104-HOST-2 wording honoured: no claim worker had/had-not finished physical I/O at submit return). Success path only: error/cancellation/race paths are remainder, not claimed.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge; never main. Autocommit applies only to an accepted step after CHECK (per CAMPAIGN RULES + boundary PLAN).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: success path only; observed lifetime behaviour, not a static ownership guarantee; LLVM-dependent #104 remainder and all #105 remain open; packet pending primary attestation (see header) — do not dispatch as ready until attested.


## Recovery addendum (transport only — no product/test/attempt change)

- Preserved original packet: check-packet-step2-pending-attestation.md sha256=e705be4feadf5b18b9ee3136b2388ad08ea414e95826d6276cc939d354f71e9a (unmodified; its Cycle-brief N=1 binding is superseded by this file and by status, which CHECK reads counters from).
- Outgoing numbering (preserved): Step 1 closed cycle N=1/r=1/n=3/3 (ACT completed/accepted; commit f9232616a2cf2a795f57e41c740aa4852e8f171a). `Step` is an identity, not `N` (pdca-incremental §Step and counters: "`N` changes only in ACT; a further PLAN opens the next authorized cycle, not the closed one"); base contract: "Advance in ACT only for a further authorized cycle" / "a further cycle starts `<N>+1`". The Step 1 ACT closure (status Progress log 2026-12-27T09:07:05Z) plus the outgoing-writer boundary bookkeeping (09:11:55Z, Step 2 authorized-not-opened) carried no explicit N-advance event, and the Step 2 opening reused N=1. The sole writer now appends that missed boundary event as dated recovery rows in status (history and dated observations are not rewritten); Step 2's active cycle identity is N=2/r=1/n=1/3.
- Product frozen, unchanged by recovery (live hashes):
  - src/host.cpp sha256=7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db
  - run_host.py sha256=efa6c63932a7cf9a8e2330e73d2f3581c8d9b426920da9d795cbd209b85be57f
  - logs/run-step2-run-001.log sha256=ed5c3e9ebee18389e8b395228eadf1bb1ab05a143f01ad6f2225af0d7fb1f5ea
  - logs/run-step2-run-002.log sha256=83d0398c7b023cc14c97392d4f97e2e7eb61ea817b1c975d9fb0004d00ac0044
  - logs/run-step2-run-003.log sha256=0fb2cdaf46125258b37e40990bf17917adbf37bb19e4f4fad0429f28291298ca
  - logs/compat-step2.log sha256=c80a12b96407d593f75ab63547a31bd91ae57a2442725c594c1b07f04d42a18f
- Run-receipt mapping (original observed IDs preserved; observed under the erroneous N=1 label, now bound to corrected cycle N=2/r=1/n=1/3; exits/counts unchanged, logs unmodified):
  - step2-run-001 (build, exit 1, failed compile preserved) -> N=2/r=1/n=1
  - step2-run-002 (build+host, exit 0, 18/18) -> N=2/r=1/n=1
  - step2-run-003 (build+host, exit 0, 18/18) -> N=2/r=1/n=1
  - compat-step2 (exit 0, PASS) -> N=2/r=1/n=1
- Baseline record reconciled in status to the ACCEPTED Step 1 (baseline-b1-b4-corrected-n3.md + check-report-step1-accepted.md @f9232616a...); the stale "not accepted" live text now survives only in its dated Progress-log context. Transport detail: recovery-transport-step2.md.
- HOLD CHECK remains until fresh primary attestation of the recovery checkpoint pair. No ready receipt is emitted by this packet.


## Frozen PLAN — step 2 boundary (complete verbatim; sha256 3087f845f5f05cb178b69ad0397809b4aa3ca44207b987ca66c95c10844f41a1)

# PLAN — открыть шаг 2: самостоятельный libuv host для #104

**Форма:** `pdca / incremental`, без пересмотра `plan-r1`. **Overlay шага 2:** `pdca-coder`. Это изолированный native-компонент, не .NET-работа.

**Принятая опора.** Шаг 1 закрыт через ACT: `N=1/r=1/n=3/3`, B1–B4 приняты. Исправления по границе LLVM-free работ и актуальности checkpoint подтверждены; повторной проверки шага 1 не требуется. Стартовый тестовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed, 0 failed, 0 skipped. Это не результат full gate. GCC/G++ 11.4.0 и libuv dev 1.43.0 подтверждены; LLVM C++ dev-комплект не найден в проверенных местах, нестандартные установки не исключены.

## Результат и приёмка шага 2

Исходный запрос — «pdca 104 105 автономно автокомит от релизной ветки 2». Точные критерии кампании остаются в исходном диспетче и дословных снимках #104/#105; закреплённые ссылки — `f9232616a2cf2a795f57e41c740aa4852e8f171a`, `.pdca/issue-104-105/rv1/`.

**Поставляемый прирост:** воспроизводимый standalone host, который без LLVM выполняет **один успешный путь реального асинхронного `uv_fs_read`**. Он подтверждает границу submit → возврат хосту → callback и завершает работу без оставшихся ресурсов чтения. Это не реализация корутины и не замена сгенерированного continuation.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-HOST-1` — производный из `104-ST3`, `104-E1` | Изолированный host собирается и читает известные данные через libuv C API; полученный результат совпадает с ожидаемым. | Исходники и рецепт с версиями, target, фактическими командами и exit codes связывают сборку с наблюдаемым результатом. Наличие компилятора и libuv dev подтверждено инвентаризацией. |
| `104-HOST-2` — производный из `104-ST3` | После асинхронной постановки управление возвращается хосту до доставки результата. Хост ведёт `uv_run`; для этого чтения один callback выполняется на потоке-владельце loop. | Зафиксированные при запуске идентичность операции, порядок событий и принадлежность потоку отличают асинхронный возврат от синхронного чтения. Не требуется утверждать, что worker ещё не закончил физическое I/O в момент возврата. |
| `104-HOST-3` — производный из `104-ST4`, `104-E2` | На успешном пути request и buffer действительны до завершения их использования; cleanup однократен, loop закрывается чисто. | Описание владельцев и наблюдаемые переходы жизни ресурсов при запуске отличают корректный cleanup от преждевременного освобождения, повтора или утечки. Это свидетельство только для успешного пути, не статическая гарантия. |

DO выбирает реализацию, CHECK — способ проверки. Ошибки, отмена и гонки не засчитываются по успешному пути. Все исходные LLVM-зависимые требования сохраняются, включая IRBuilder-генератор, верификацию и lowering, исполнение сгенерированной корутины, native handoff, сравнения O0/O2 и direct/indirect, измерения и синхронный baseline #62. Другие достижимые без LLVM работы не исключены. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Executor:** до любой записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. После границы сверить фактический HEAD и внешний checkpoint с закрытым ACT и новым шагом. Аттестация `f28b0761…` относится только к замороженному pre-ACT снимку; она не подтверждает текущую копию и не повод переоткрывать B4. Обновлять `.pdca/status/issue-104-105.md`; свидетельства — под `.pdca/issue-104-105/`.
- **`backward-compatible`:** только изолированные эксперимент и свидетельства; без изменений штатной сборки, production compiler/backend/stdlib, существующих тестовых ожиданий или публичного поведения. Отсутствие JDK для `gradle koltc` и полного гейта не блокирует этот host.
- **Commit:** по исходному автокоммиту и runbook L41–49 — только после независимого CHECK и применимых focused checks, локально на `experiment/104-105-native-async`. **Push, PR, записи в issues и merge запрещены.** Будущая публикация требует отдельного явного одобрения точного содержимого и назначения; запрет на `main` сохраняется.
- **LLVM:** этот шаг не разрешает provisioning. Не предполагать `sudo`; разрешённый user-local маршрут не установлен. Если после достижимой работы LLVM-зависимый результат остаётся заблокирован, указать конкретную отсутствующую возможность и минимальное разблокирование: путь к пригодному версионированному LLVM C++ dev-комплекту либо явное разрешение на конкретный локальный способ его получения. Не объявлять кампанию завершённой без независимого CHECK всей цели.

**Передать executor шаг 2 с `pdca-coder`.** Счётчики, запись границы и актуальный checkpoint ведёт executor.

## Original governing requirements (verbatim extract: TASK / CAMPAIGN RULES / REPORT BACK)

Source pinned verbatim in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout snapshots of #104/#105 bodies pinned at `.pdca/issue-104-105/rv1/scout-issue-104.md` and `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; §0 of that receipt proves byte identity to API bodies).

## TASK (verbatim, as supplied by the driver; governing, not a revision)

Fetch full texts yourself: `gh issue view 104`, `gh issue view 105`.
- #104 (standalone, FIRST): C++20 generator via LLVM C++ API (IRBuilder) emitting a minimal Kolt-suspend-call function directly in LLVM IR — NO C++ co_await, NO Clang-generated coroutine IR as input, NO hand-written state machine, NO Kolt compiler integration, NO normal-build changes. LLVM coroutine intrinsics, verify module, lowering, native object + libuv adapter/host, IR before/after lowering, uv_fs_read with return-to-caller-while-pending, uv_run in host, callback→continuation, pre-suspension local validated after resume. Tracked ownership model (frame/request/buffer owners per step, cancellation lifetime, buffer-reuse point, checker invariants). Acceptance: build/run commands+versions+target+IR snapshots+trace (submit→return→callback→exactly one resume→verified result); immediate-submit failure (no callback), async failure, cancellation, deterministic fault injection, exactly-once cleanup, no late access/double resume, clean loop shutdown; allocations/bytes per read over repeated runs post-warmup separating frame/request/buffer/adapter from libuv internals, gaps stated, compiler/startup excluded; handwritten LOC split IR-gen vs runtime glue; libuv worker-pool caveat; GO/NO-GO recommendation + remaining work/effort. Plus: O0 vs O2 comparison, direct vs runtime-selected function-pointer indirect call (two ABI-compatible targets, different live state; confirm indirect stays indirect in emitted code), IR/machine-code/frame alloc+bytes, spills/inlining/elision, suspend/resume cost isolated from file latency, native stack usage entry/resume/destroy vs frame size/alignment (method stated, static vs observed peaks distinguished, unknown bounds flagged, unknown-target storage sizing explained), calling-convention implications. Plus handoff baseline (§Native handoff baseline: resume/destroy entry points, frame ownership, yield-acknowledgement point, loop-thread ownership; early-completion race test both orderings via native hook, no re-entry/lost wakeup/exactly-one resume; independent of CLR/Kolt) and synchronous baseline (§after #62: synchronous integer kernel via IRBuilder over preallocated unmanaged storage, same workload/checksum as #62 where practical, C ABI P/Invoke entry, transition-free baseline recorded for #105). Related: #85, #92. ADR 0004 + guide async.md + PR #106 are the docs baseline.
- #105 (DEPENDENT, after #104 findings; do not touch #104): native coroutine from ACTUAL Kolt source awaits CLR Task<int> (proposed syntax in issue; C# fixture Reader.ReadAsync with controllable completion; getting task alone must not suspend; pre-await local survives; integer first). Minimum isolated Kolt-source→native path, generated IR evidence; hand-written C++ coroutine or CLR-only method cannot satisfy end-to-end (components only). Managed adapter observes completion: completed→extract directly; pending→register continuation, suspend, return to loop, no sync waits/polling. Opaque rooted handles; cross-thread resumption via existing CLR worker facility; loop-affine libuv ops stay on loop thread; uv_async_send coalescing drained; registration/suspension handshake vs premature/duplicate resume; success/exception/cancellation across ABI; ownership/release points; late callbacks after cancellation/teardown. MANDATORY: pending await forced on thread A, confirmed suspension, resume SAME coroutine on distinct thread B while A alive, assert different OS tids inside coroutine before/after await correlated by coroutine ID (callback-on-B/resume-on-A FAILS); seed 7 + result 35 = 42 check from issue amendment; already-completed fast path separately without forced switch; synchronized frame ownership transfer, no concurrent resume/destroy; thread-affine resources/pointers-to-A-stack excluded/protected; completion/cancellation races across threads. Direct CLR completion via managed Task continuation → native C ABI trampoline + opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler; both orderings of outcome-publication vs suspension-ack incl. inline completion during registration; single synchronized claim before resume; no re-entry/no retired-token use. Mixed synchronous follow-up (#34/#62): actual Kolt sample managed→native→managed→native→managed (LLVM sync kernel + reverse P/Invoke, boundary glue generated in prototype, not handwritten C++ replacing kernel), #62 methodology (ordinary P/Invoke no SuppressGCTransition, alloc-free kernels, forced blocking GC, timestamped progress, transition/native-progress/callback-delay/batch-crossover measured separately, inconclusive cases reported), scoped lend/lend-mutable experimental contracts over stable unmanaged buffers (runtime checks vs static guarantees distinguished, opaque rooted handles, pinning, exceptions contained across ABI; #34 GC optional/not assumed safe), minimal eligible-region selection rule + generated IL/LLVM IR/stubs, unsupported ops rejected/routed via adapters. No production scheduler/Task library/production LLVM backend/ownership checker/custom GC in 0.2.0. Preserve all original #105 criteria.

## CAMPAIGN RULES (verbatim, as supplied by the driver; governing, not a revision)

- Follow AGENTS.md (new worktree) + docs/project/internal/agent-workflow.md. PDCA pattern per completed #34 campaign: .pdca/status/issue-104-105.md (tracked), evidence .pdca/issue-104-105/…, preparation first (it decides form/overlay per step — expected incremental, overlays per step PLAN), Step 1 = baseline/preparation + environment inventory + decomposition, then smallest independently CHECK-accepted increments. #104 steps before #105 steps.
- Environment facts (primary-verified at dispatch; executor re-verifies with evidence, do not trust blindly): Ubuntu 22.04 linux-x64, g++/gcc present, /usr/include/uv.h + libuv.so present, .NET SDK 10.0.401; NO clang/clang++/llvm-config in PATH, /usr/lib/llvm-14/lib only (no LLVM dev headers found). If LLVM C++ toolchain genuinely unavailable: record exact evidence (commands searched, paths), complete every feasible step (inventory, decomposition, libuv host skeleton, IR text/analysis, ownership model), stop at the precise blocked step with smallest unblocking action — never fabricate lowering/run results. No sudo assumption; user-local LLVM only if permitted and version-recorded.
- AUTOCOMMIT: local commits on experiment/104-105-native-async after CHECK-accepted steps, #34 style. NO push, NO PR, NO issue writes/comments, NO merges (release or main) — online publication requires user review of exact content+destination and explicit approval (global rule). Never push to main. No production compiler/backend/stdlib changes; #104 forbids Kolt integration/normal-build changes — experiments in isolated paths per plan (experiments/ or evidence) only.
- Reproducible evidence: exact commands, exit codes, versions, logs in evidence root. Distinguish observed lifetime behaviour from static guarantees needing a checker.

## REPORT BACK (verbatim, as supplied by the driver; governing, not a revision)

Compact: status file path, worktree/branch/base/head SHAs, preflight consumed (note any gap you still see), steps accepted/blocked with evidence refs, what was really built/run (commands+exit codes), environment blockers exact, commits created, and the exact next action + what user must approve before any push/PR. No publication claims.

## Primary attestation (verbatim, as supplied by the driver in this dispatch)

PRIMARY ATTESTATION — step-2 freeze checkpoint pair (N=2/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External copy: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256sum of BOTH: 393c63df76d038cff18b3aff74f01fa28dae4279a830dcbd780e463a6804016d (identical, matches executor report + log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-recovery-step2.log`)
- `cmp` exit 0; sizes both 44890 bytes; mtimes 2026-12-27 14:17:50 +0500 (source) / 14:17:56 +0500 (copy).
- Git at verification: HEAD still f9232616a (step 1), only `.pdca/status/issue-104-105.md` modified in porcelain output — no step-2 commit yet, as reported.

Attested: same current record accessible externally, byte-identical. Binds to 393c63df…4016d, superseding 8638d30c… pair.

## Accepted baseline (evidence-only refs, as applicable)

- Step 1 ACCEPTED baseline (basis of Step 2): `.pdca/issue-104-105/rv1/baseline-b1-b4-corrected-n3.md` (sha256 f1a70236…85b3) + verdict `.pdca/issue-104-105/rv1/check-report-step1-accepted.md` + `.pdca/issue-104-105/rv1/check-independence-actual-runs.md`; commit f9232616a2cf2a795f57e41c740aa4852e8f171a. Status `## Baseline record` reconciled to this accepted state.
- Step 2 evidence-only run refs (unchanged logs; original IDs mapped to N=2/r=1/n=1 in the recovery addendum above and in `recovery-transport-step2.md`): logs/run-step2-run-001.log (failed build exit 1, preserved), logs/run-step2-run-002.log (exit 0, 18/18), logs/run-step2-run-003.log (exit 0, 18/18), logs/compat-step2.log (exit 0, backward-compatible PASS).
- Transport mappings: `recovery-transport-step2.md` (missed ACT-boundary N advance, Baseline reconciliation, run-ID→N=2 mapping, product hashes unchanged); preserved prior packet `check-packet-step2-pending-attestation.md` sha256=e705be4feadf5b18b9ee3136b2388ad08ea414e95826d6276cc939d354f71e9a.
- Git policy: no commit before independent CHECK acceptance; no push/PR/publication. HEAD at packaging: f9232616a2cf2a795f57e41c740aa4852e8f171a; only `.pdca/status/issue-104-105.md` modified (attested pair sha256 393c63df76d038cff18b3aff74f01fa28dae4279a830dcbd780e463a6804016d).


## Prior CHECK — round 1 (complete verbatim; sha256 579d253e8a2eb60eb0ef405c3bc447171956ec5a7b2d3ceb3097edfecf6c32c9)

## Вердикт: `not accepted` — шаг 2, N=2/r=1/n=1/3

Сборка, чтение и доставка callback подтверждены. Не подтверждены время жизни буфера и границы обработки входа. Это пробелы в доказательствах, а не установленные дефекты кандидата.

Критерии `104-HOST-1..3` из `plan-step2-boundary.md` покрывают согласованный прирост — один успешный путь standalone libuv host. Они проверяемы и не противоречат исходной задаче. Приёмка этого шага не закрывает #104 и не открывает #105.

| Критерий | Статус | Основание |
|---|---|---|
| `104-HOST-1` | `met` | В `step2/logs/run-step2-run-{002,003}.log` сборка `g++ -std=c++20 -O2 -Wall -Wextra -Werror … -luv` и запуск `build/host build/input.txt` завершились с кодами `0/0` в обоих прогонах. Прочитанные 20 байт совпали с фикстурой. Среда: g++ 11.4.0, libuv 1.43.0, Linux x86_64. |
| `104-HOST-2` | `met` | В обоих логах возврат из submit (`seq=4`, `rc=0`) предшествует единственному callback (`seq=5`) с тем же адресом request. OS TID callback совпадает с TID владельца loop. Трасса показывает порядок доставки результата, а не момент окончания физического I/O у worker. |
| `104-HOST-3` | `unverified` | Логи подтверждают проверку байтов в callback до cleanup того же request, по одному cleanup для open/read/close и чистое закрытие loop (`LOOP_ALIVE_AFTER_RUN=0`, `LOOP_CLOSE_RC=0`). Но в свидетельствах нет подтверждённых владельцев и точек окончания жизни request и буфера. Совпадение байтов само по себе не исключает обращение к преждевременно освобождённому буферу. `do-report-step2.md:13,36` ссылается на описание, но не даёт самого наблюдения. |
| Ограничения PLAN: изоляция, совместимость, Git и checkpoint | `met` | `step2/logs/compat-step2.log` показывает, что относительно принятого шага 1 из отслеживаемых файлов изменён только status; вмешательства в существующие тесты, штатную сборку или публичный контракт не показано. Свежая primary-аттестация подтверждает совпадение текущего status с внешней копией (`cmp` exit `0`). HEAD — `f9232616a…`, коммита шага 2 нет. |
| Overlay `pdca-coder` §Security boundaries | `unverified` | Запуск с известной 20-байтовой фикстурой подтверждён; краткого свидетельства о том, как переданный путь и содержимое файла ограничены по доступу и объёму ресурсов, нет. Это не утверждение об уязвимости. |

Сбой сборки `run-001` подтверждён только для более раннего хеша исходника: `uv_fs_t.status`, exit `1`, host не запускался. На замороженном кандидате этот сбой не воспроизводится в двух успешных сборках. Новых подтверждённых дефектов нет.

**CHECK → DO — только сбор свидетельств, раунд 1 по каждому действию:**
- `step2-success-resource-lifetime` (`104-HOST-3`): дать привязанное к кандидату наблюдение о владельцах request и буфера и свидетельство, отличающее их удержание до последнего использования от преждевременного освобождения. Использовать имеющиеся трассы там, где они достаточны; при необходимости — ограниченная инструментированная проба успешного пути.
- `step2-host-input-boundary` (`§Security boundaries`): дать краткое наблюдение на месте о том, кто контролирует путь в проверенном сценарии, как путь передаётся при запуске и чем ограничены чтение и вывод. Если от наблюдения нельзя установить существенное свойство, подтвердить его ограниченной пробой.

Кандидат, счётчики и история дефектов не меняются. Автокоммит — только после принятия. Ошибки, отмена, гонки, LLVM lowering, полный гейт и #105 этой проверкой не покрыты.

## Observations — round 1, both proving actions (complete verbatim; sha256 084bfb176124ec7944d1a0fbf3930aeaaf363586fcc12a2375d332f06e002331)

## Answer

- **Candidate identity:** `.pdca/issue-104-105/rv1/step2/src/host.cpp`, SHA-256 `7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db`, recorded by both run logs (run-002 and run-003). The observations below are bounded to that candidate and those two successful runs.
- **`step2-success-resource-lifetime`:** `Op` owns the three `uv_fs_t` request objects and the 64-byte `buffer`; `buf` is a view into that buffer (host.cpp:36–50). The heap-allocated `Op` remains allocated through `uv_run`, loop close, and is deleted at main’s end (192–197, 216–218, 250–261). In the read callback, positive bytes are copied from `op->buffer` before read-request cleanup; then `uv_fs_req_cleanup(&op->read_req)` runs before close is submitted (109–139). Thus the source’s explicit last read of the buffer is the `read_bytes.assign(...)` at line 126 on this successful positive-read path; the request is used through cleanup at line 137. The enclosing `Op` storage ends at `delete op` (line 260), after loop close. Both traces record event order `read_submit_returned` → `read_callback` → `read_cleanup` → `close_callback`, with read result 20 and one cleanup each (run-002: lines 71–77, 79–90; run-003: same lines). This distinguishes source-level ownership/scope and the observed callback/cleanup order; it does **not** independently prove libuv’s internal ownership behavior or establish behavior outside these successful runs.
- **`step2-host-input-boundary`:** In the tested scenario, the runner controls the path: it writes the known 20-byte fixture and invokes the child with argv `[binary, fixture]` (run_host.py:18, 44–47, 80–87). The host requires exactly one argument, nonempty, with `strlen(path) <= 4096`, then passes `argv[1]` to `uv_fs_open(..., O_RDONLY, ...)` (host.cpp:179–184, 203). On successful open it requests one read buffer of 64 bytes at offset 0 (host.cpp:48–50, 159–162); the traces show 20 bytes read and matching recorded fixture hash (run-002/003: lines 4–5, 71–80). The runner captures combined child stdout/stderr without a configured output-size cap (run_host.py:25–29); no explicit host output bound is visible in the candidate. On the observed success path, open/read/close request cleanup counts are each 1, the loop is not alive after `uv_run`, and loop close returns 0 (run-002/003: lines 21–27, 78–90). Environmental evidence recorded by the runner: Linux x86_64 WSL2, g++ 11.4.0, libuv 1.43.0 (logs: lines 6–8). These facts do not establish path safety or bounds under other callers, files, platforms, or failure paths.

## Pointers

- Candidate source: `.pdca/issue-104-105/rv1/step2/src/host.cpp:36–50, 109–139, 179–217, 250–261`
- Runner: `.pdca/issue-104-105/rv1/step2/run_host.py:18, 25–29, 37–48, 80–88`
- Traces: `.pdca/issue-104-105/rv1/step2/logs/run-step2-run-002.log:4–8, 17–27, 57–90`; `.pdca/issue-104-105/rv1/step2/logs/run-step2-run-003.log:4–8, 17–27, 57–90`

## Unconfirmed

- No claim is made about failed submissions, failed callbacks, other inputs, other environments, or actual libuv internals beyond what these source lines and traces show.
- No status counters were changed.

## Primary attestations — round 1 (verbatim, as supplied by the driver in this dispatch)

PRIMARY ATTESTATIONS — step 2 evidence round 1 (N=2/r=1/n=1/3), independent live reads this session:

== Checkpoint pair ==
- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: eaa75b03473b97e0df0e405bf995f499dbae339ece77ff9c3c027daa61d5a2da; cmp exit 0; sizes 49493/49493; mtimes 2026-12-27 14:22:36 +0500 / 14:22:42 +0500. Matches executor log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step2.log`.
- Git: HEAD f9232616a; only status file modified (uncommitted) — no step-2 commit yet.

== Actual run models (host DB `~/.local/share/opencode/opencode.db`, session_v2+session_message type=assistant, read-only) ==
As of this attestation:
- Executor step2 ses_d4939255bffeY07WjzVanuIA4W ("Implement isolated libuv host"): 92 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK step2 ses_d49344c6affejAKnJrbm9D4UJ9 ("Verify isolated libuv candidate"): 7 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- Scout ses_d493307deffek9iOewSAGo1i7K ("Observe host ownership and input bounds"): 13 assistant records, ALL agent=pdca-scout providerID=openai modelID=gpt-6-luna variant=default; 0 errors.
DO vs CHECK: different models on actuals, no failover/alternate variants in records so far.

CAVEAT/binding: these sessions may add records during the recheck. Before ACT/acceptance reliance, if either producer session's record set grows, refresh this attestation (I will re-read and confirm the enlarged set is still single-model per role) — do not treat today's counts as covering later rounds.

<!-- end CHECK handoff -->
