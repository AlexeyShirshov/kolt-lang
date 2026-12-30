# CHECK receipt — Step 53 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=53/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-53 freeze checkpoint pair (N=53/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5e4319e027de5b4ea2c5628f5d7301905a70d2252bfe7f53a0812269898b8508 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2519073/2519073; mtimes 2026-12-28 06:59:56 +0500 / 06:59:59 +0500.
- Git: ahead 22 (steps 31–52 local commits, not pushed); only status file modified-uncommitted; no step-53 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5e4319e0…9898b8508, superseding 18639d19… pair.

Proceed with independent CHECK of the frozen step-53 candidate (separate outcome channel for lend: success vs acquire-denied distinguished independently of payload — computed -21 delivered as success by BOTH ordinary callers, refusals occur before the kernel under incompatible borrows; executor checks 116/116 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 53 READY (freeze pair attested by primary)

Packet kind: Step 53 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 53: ses_d45a30963ffe5pGMKIcoctLA6R,
N=53/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step53-boundary.md sha256 237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698.
Boundary pair opened against: 18639d19320d3dc8191af7e2194592f8431f56536a06845b67f90a396ea9b233.

## Candidate identity (exact files CHECK must judge)

- observation-step53.md 495d4356c5c3ce8567b7f9d581be2a64019865f647346d225267ca28e35da5b5
- do-report-step53.md 9d16a3052bd710d7c1ac975bda1daafae3f0545b3c1d205e5367fb7910ec2dc1
- samples/lendoutcome.kolt b75ebe16930037a4efc7abb2dc4cc5448896f38edd6fe5baeaf66df8ec1fee4c
- samples/u-await.kolt 3f13fb1e69aaf99c0b7cd1fb913fc4c16d7734e131956f561314dc047f36bbbd
- samples/u-unannotated.kolt 7556697a9422e003129474afb6c2c8d8c5850463ba2aa84e6aac55142cc4a60e
- samples/u-managed-local.kolt bf50afcbd606ac683dc1890cb2d1ba2141473bcb1325124355408155a7453dc7
- samples/u-arg-mismatch.kolt 9a897ac4627a02b4e32e6cc45e3dc026307cba9453fa50163364ba58639b9b29
- compiler/kolt_lend_outcome.py 35fbfaf444a3613b0967d5b038d86478ac3866ced43a6174ae4a2757fd93f5e2
- guard/lendguard.c 4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806
- guard/kernel_trace.c 13be0fcad4c4b0eb887ca970837f11d161ba5b50a3983b61b8094bd5da66791c
- host/Program.cs 5e92064b0f7870a281a9b34d4741ecf734b8b6fd48e013f3a1c067c86070d14f
- host/LendOutcomeHost.csproj d7dae9082dece2d1c55cda7db66a336c1c8ae485c92d354aabc347a09ca942ea
- inspector/Program.cs a183771fefee1fdc43afba7960acc9130936991e8ca9629dce2a169cfec672be
- inspector/inspector.csproj 6e1f4086621fda91f84afa991f52a8b41692c56b25f91253d695aadf628ff417
- build/generated/LendGenerated.cs e71cf739c722015fa14c31fa344b908441b71c049cd8901f19fa83b05b01b334
- build/generated/LendGenerated.csproj 7076667e5c3599104828447a2769e83886c5bc611505b418c41aac1d6d938660
- build/lendbuf.ll 9963725a4e228ca77b4b8260e34ec4c16e5bb77ef903ea3dd6783fa48eb0d7ba
- build/lendbuf-capability.json 10750069531a5c376433d06992a75732022989d3329786031e5551b3a2056e9e
- build/kernel.o 0522eab27d198f519fc4273403d31b61d324fe6703c655f0b855206cdd2ca94c
- build/liblendbuf.so d70be8dead6044b259601b7b58e123c61a7f4c9cc28db54e21bcd952be220fb2
- run_step53.py 96bbcaecedea6755a5112b2ef4a9948aab4571205855dae0914843eb9680b719
- verify53.py 2fa84a67376ed27445b66a4632a591c50aa1709e2f181eca18da02edcf9e9d20
- collect_compat53.py c0c21261e4a65282a3a116d973706c32d5f336287db93f40dc5467b5d2b8809f
- open_status53.py 77401f0aa1c371fa637a3bfd1990ad5f2c359873685d44bd5c73756371f05e9c
- transform53.py e31c699f928607fbb1a8e543a5b1db1824c820ff0fbef330b10c7362d298a5fc
- diag_traj53.py 9ef304b9f9d4da64c5920a1a0a41cfa761f4ef183e149cdb3553b2f2c781227b
- build_packet53.py d88b9a5eff61af43cd5b2eb3ccbf2d0e37ff7b5b0dfee3132bce1d51190fdad1
- runs/run1.log 755679fd6b2022e19c42601a57a87f1477eed396be62613762ac68be7efde8bd
- runs/run2.log ef6cf855ad4771ecb0db22d3d57b329ef78204e336d7e5c0b347784fb51e0ff8
- runs/run-usage.log dbdba2c5b2099f76ce880d5ad2f3846cec0a401499f3e557f9dafdf8db130fe3
- logs/verify-step53.log 201ce0b7fc1dcbcfd4d30ba2dc51535a0b137c57bc85c3316458fd059089bab6
- logs/first-failed/verify1.log 2e9a5a6e68ce0fddbedcc6ba01b7ddcae5bf82ac49210e95e409820eac1d0027
- logs/compat-step53.log 2c69704c2e72e34e6b912263fd97b4e7c6841f31696cfff7c0e8cbaa2854e218
- logs/task-start-compat-step53.log bb4635d8947014f8f34eb90b124561c43cca341336ee9ebb97df5d95f0e085f6
- logs/inspector-generated.log 48ce62ec88c0bbe71124fbb9564649909063e7db017e1be41ad7ef8dbd6462af
- logs/inspector-host.log 2e2de1ae3f6574a3bd1293411757a3d049941e90d3058170423da80394de17d9
- logs/il-inspect-generated.log ee22e04dc0a86984678f47698bd877fb85dcd56be7321bf442f847a14155d1cf
- logs/il-inspect-host.log fcd64cfaaaf53e6e9e2e9d459e686274e3eec59f01ce25dff0956751ad42eade
- logs/nm-kernel-undefined.log 83ac6f1957099f16ab4b53b4ac76aab92dea5e0d6bbc136908f02dbfd680d417

## Evidence index

- runs/run{1,2}.log (one buffer addr across all events; held mutable token1 -> LINK_ENTER sharedCaller -> LEND_DENY_ACQUIRE mode=shared mutable-active -> LINK_ACQUIRE token=0 -> outcome=1 LINK_REFUSAL payload=0 kernelLaunched=false -> RESULT outcome=1 payload=0 -> snapshot A -> KERNEL_ENTER mutableAdd token=1 delta=0 liveness RESULT=10 -> release token1 -> sharedCaller outcome=0 payload=360 -> refill B -> sharedCaller outcome=0 payload=-21 (LINK_KERNEL_RETURN result=-21 outcome=0) snapshot B -> held shared token4 -> mutableCaller delta=100 LEND_DENY_ACQUIRE mode=mutable borrow-active -> outcome=1 refusal, no mutable kernel/issue, snapshot B -> probeRead -21 -> release token4 -> mutableCaller delta=-31 outcome=0 payload=-21 snapshot A-31 same addr -> mutableCaller delta=5 outcome=0 payload=15 snapshot A+5 -> OWNER_FREED; host CHECK 27/27 exit 0; opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6; exactly two guard denies; no LINK_RELEASE token=0)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (ordinary callers with `out int outcome`: outcome=1 + refusal trace + dummy return 0 before try/kernel; outcome=0 + return result after kernel; release only in finally; no `-21` literal and no payload comparison in generated C#/IR/IL segments; branch basis token only)
- build/lendbuf.ll + build/lendbuf-capability.json (sharedCaller @lend(shared)->sharedRead, mutableCaller @lend(mutable)->mutableAdd, kernel deny codes -11/-12 only, lend_outcome_codes success=0/acquire-denied=1, guard sites unchanged from Step 46 except read=3 for the mutableAdd element-0 return, exactly one kernel-trace call per kernel at entry); guard/lendguard.c byte-identical to Step 46, guard/kernel_trace.c accepted Step 51 trace unchanged
- logs/inspector-generated.log (5 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + 2 traces only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log; logs/first-failed/verify1.log (first verifier 113/116, verifier-only fixes, candidate unchanged)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step53.log (116/116 PASS); logs/compat-step53.log + logs/task-start-compat-step53.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- LEND-OUTCOME-1: generated ordinary callers (build/generated/LendGenerated.cs + IL segments) branch only on the acquire token and assign outcome=1 (refusal, dummy payload 0) / outcome=0 (success, kernel payload) on separate paths; capability records lend_outcome_codes and the no-payload-comparison contract; verifier-checked absence of any `-21` literal or payload comparison (`result ==`/`!=`) in generated C#/IR shows -21 is permitted data, not a renamed sentinel; executed payloads 360/15/10/-21 all succeed with outcome=0 while refusals carry outcome=1.
- LEND-OUTCOME-2: in each run the same ordinary callers deliver computed -21 as SUCCESS with a valid borrow in this step (shared: sum of pattern B, LINK_KERNEL_RETURN result=-21 outcome=0, RESULT outcome=0 payload=-21; mutable: element 0 after delta=-31 on pattern A, snapshot A-31 at the same address) and deliver acquire-denied (outcome=1, dummy payload 0, LINK_REFUSAL kernelLaunched=false) BEFORE any LINK_KERNEL_ENTER/KERNEL_ENTER of the target kernel under an incompatible held borrow (mutable token1 held for shared; shared token4 held for mutable), with no token issued in either denied interval.
- LEND-OUTCOME-3: successful shared calls leave snapshots byte-identical (no write); successful mutable calls rewrite the original buffer in place at the held address (A-31, A+5); refusals neither close nor release the other party's held borrow (first LEND_CLOSE follows the liveness probes; held tokens still operate after each refusal: zero-delta mutable write ==10, shared read ==-21) and issue no new borrow; every actually acquired token is released exactly once (LINK_RELEASE in finally per successful ordinary call; held tokens by single probeRelease), unissued token 0 never released; commands/versions/target/exit codes recorded in logs/env-* and per-action log headers.
- Compatibility: verify53.py + collect_compat53.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready53.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698.
===== pdca references/check.md =====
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
===== pdca-coder SKILL.md =====
---
name: pdca-coder
description: "Programming evidence, compatibility and safety for PDCA. PLAN selects it for software work; pdca-dotnet inherits it for .NET."
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
---

# pdca-coder: the programming overlay

## Composition

Before applying work, load base `pdca` by exact skill ID. If unavailable, stop and report the exact ID
and host loader's failure. Follow its §Preflight — required skill contracts. Preserve the active form and
overlay selection; if none exists, use base entry PLAN. This overlay adds no cycle, gate, permission
or status shape. Candidate CHECK receives the complete `../pdca/references/check.md` inline;
retrospective CHECK receives only the full retrospective section of `act.md`.

## When it applies

Apply to the software component of the current cycle, step or collection item: code, tests, build
configuration and related docs. Auxiliary verification code does not reclassify a non-coding goal.
Local acceptance covers only its scope.

## Toolchain and lenses

Use applicable user, host and repository requirements, including mandated methods, commands and
thresholds. Otherwise DO chooses implementation, tools and developer verification; CHECK chooses
independent verification per criterion. Use only applicable checks. Project practices take precedence
over generic guidance without overriding the governing contract, task, permissions or safety.
Record why a considered check is inapplicable or a required observation remains unverified.

## Code-specific plan deltas

Preserve the original task and supplied criteria verbatim. State observable correctness, public
behavior, security, measurement and documentation requirements where applicable, including relevant
failure behavior and variants. Record required methods and their sources, not a test strategy or
implementation recipe. Apply §Existing-test compatibility.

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

## Code-specific check deltas

CHECK independently judges the actual candidate (the combined result after integration), including
§Existing-test compatibility and every relevant variant of a criterion. A missing observation is
`unverified`, not a product defect. A failure assertion must distinguish the required refusal from
incidental failure; an exception class or nonzero exit alone does not prove its cause. Where an audit
flags a marker or suppression, judge its actual effect, not its presence. For a confirmed pattern
defect, account for all affected sites in the candidate scope. DO and specialists report evidence,
not acceptance.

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

### Optional specialists

Use available specialists such as `pdca-security-auditor` as needed; otherwise use base roles for facts, execution
and judgment. When stuck, seek missing facts or expert guidance through the governing route. An
expert can suggest concrete instructions or supply new facts; the requesting phase retains its
decision, permissions and responsibility to verify.

## Code-specific do/act deltas

### Parallel DO streams

DO owns decomposition and coordination. If work proceeds in parallel, give each write footprint one
owner and reconcile interfaces; CHECK judges the resulting candidate. Apply §Existing-test
compatibility. Required docs describe the delivered behavior.

### Worktree sub-tasks

If authorized, isolate unit edits within their worktrees and nest unit state and evidence in the
parent cycle. Branch creation, integration and cleanup require authorization; preserve recovery.

### Status, ACT and handoff additions

Apply §Existing-test compatibility. Keep the base defect history and touched-file ledger;
execution-unit metadata is DO's. Nest unit state, criteria, ownership and evidence in
`## DO result`. ACT records the outcome and retrospective, not product or documentation work.
Apply base §Git policy separately to commits and pushes, including in unit worktrees.
===== pdca-dotnet SKILL.md =====
---
name: pdca-dotnet
description: "PLAN selects this pdca-coder extension for .NET work: build identity, symbol evidence, integration and comparable measurements."
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
---

# pdca-dotnet: the .NET/C# overlay

## Composition

This overlay inherits `pdca-coder`. Apply both to the .NET component of the current scope, including C#, F#
and VB. Preserve the original task, supplied criteria, form, overlay selection and permissions.
Before applying work, load base `pdca` by exact skill ID and explicitly load `pdca-coder` by exact skill ID.
If `pdca` is unavailable, stop and report the exact ID and host loader's failure. Follow base
§Preflight — required skill contracts; if
no form is active, use base entry PLAN. Inherit base reference routing and evidence storage;
no separate counter, gate, status record or evidence path. Candidate CHECK receives the complete
`../pdca/references/check.md` inline.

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

## .NET check deltas

Keep nullability, analyzer, API and documentation obligations where the task or declared policy
requires them. Required XML or generated docs reflect the delivered signatures and behavior; apply
the project's actual warning and documentation conventions. .NET alone imposes neither bilingual
docs nor a line ending. CHECK alone judges candidate evidence. Missing or stale evidence is
`unverified`, not a product defect.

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

## .NET do/act deltas

Keep runner, artifact and measurement evidence in the base `evidence_root` and current cycle record.
Keep product files in place and preserve proof and recovery. Cleanup is not a gate; limit it to
authorized task-owned artifacts.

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
===== frozen PLAN step53 boundary (verbatim) =====
# PLAN — открыть шаг 53: отделить acquire-denied от результата `Int` в lend ABI

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 52 закрыт (`N=52/r=1/n=1/3`), чистый HEAD `1b1ce0c765e951dd3af8ae78e82e29e76efbcece`. Раздельные исход и payload приняты для синхронного callback и итогового возврата, **не** для lend или async. Шаги 50–51 исполнили обе ветви acquire-denied обычных lend callers, но не показали успешный результат `-21`.

## Результат и приёмка шага 53

**Один однозначный контракт возврата для обычных `sharedCaller` и `mutableCaller`: отказ acquire различим от успешного `Int`, даже если успешное вычисление даёт `-21`.** Проверяется граница возврата этих callers, а не коды read/write guard `-11` и `-12` или async retired-token.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-LEND-OUTCOME-1` — из `105-S3`, `105-S4` | Для обоих сгенерированных из Kolt callers решение **success или acquire-denied** не зависит от численного значения успешного `Int`. Значение `-21` не исключается из допустимых данных. | Документированный контракт и исполняемые сгенерированные границы показывают, откуда берётся признак отказа. Это отличает разделение исхода и данных от переименования sentinel. |
| `105-LEND-OUTCOME-2` — из `105-S3` | При действительном shared или mutable borrow соответствующий kernel выполняется и доставляет вычисленный `-21` как **успех**. В контрольных запусках с несовместимым заимствованием те же обычные callers доставляют **acquire-denied** до входа в kernel. | Зафиксированные при исполнении режим доступа, решение acquire, вход в kernel, исход и payload у получателя различают одинаковое числовое значение и реальный отказ. Контроль успешного `-21` нужно получить в этом шаге, а не предположить по прежним fixture. |
| `105-LEND-OUTCOME-3` — из `105-S3` | Успешные вызовы сохраняют scoped-доступ: shared не пишет, mutable обновляет исходный буфер на месте. Отказ не освобождает чужое действующее заимствование и не выдаёт новое; фактически приобретённые ресурсы освобождаются однократно. | События владения, изменения буфера и cleanup связаны с тем же вызовом и наблюдаются до выхода процесса. Команды, версии, target и exit codes позволяют воспроизвести оба исхода. |

DO выбирает представление исхода и контрольные данные, CHECK — доказательство. Прогоны с `-21` проверяют прежнюю точку неоднозначности; вывод о независимости **success/acquire-denied** от payload опирается также на действующий контракт и сгенерированное декодирование, не на перебор `Int`.

Шаг не засчитывает другие коды отказа lend guard, async outcome/retired-token, containment других исключений, статическое владение, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: изменения только в изолированном прототипе и свидетельствах; не менять артефакты #104, production-код, штатную сборку или существующие тестовые контракты. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=52 → N=53` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 53 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 53 candidate at N=53/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one unambiguous return contract for the ordinary Kolt-generated `sharedCaller`/`mutableCaller` — acquire refusal is distinguishable from a successful `Int` even when the successful computation yields `-21`, because the generated managed boundary carries the outcome on a separate `out int outcome` channel (0=success, 1=acquire-denied, assigned on every path; payload meaningful only on success, dummy 0 on refusal) and the caller branches only on the acquire token. Successor compiler `compiler/kolt_lend_outcome.py` leaves the lend subset, guard checks, kernel deny codes (-11/-12) and LINK/kernel traces of Steps 46/50/51 unchanged and removes the former `-21` payload-sentinel branch entirely; sample `samples/lendoutcome.kolt` is the accepted Step 46 sample's successor with one change — `mutableAdd` returns element 0 after the in-place update instead of the loop count, so a computed payload `-21` is reachable (the former count return could never yield it); `sharedRead` (sum) is unchanged; `guard/lendguard.c` is byte-identical to Step 46. The handwritten host only owns one stable unmanaged buffer and holds each conflicting borrow live via the probes; each conflicting acquire is issued inside the ordinary generated caller (host calls each ordinary caller exactly 3x: denied / ordinary success / computed -21 success). No production ownership syntax/FIR implementation is built or required. This checks overlapping borrow lifetimes, not a multithreaded race.
- LEND-OUTCOME-1 evidence (judge from sources/IR/IL + capability, no reruns needed): generated C# signatures are `sharedCaller(long buf, int len, out int outcome)` and `mutableCaller(long buf, int len, int delta, out int outcome)`; in both bodies the refusal path assigns `outcome = 1;`, emits `LINK_REFUSAL … outcome=1 payload=0 kernelLaunched=false tokenReleased=false` and returns the dummy `0` before the `try`/kernel, while the success path assigns `outcome = 0;` after the kernel call and returns the kernel payload unchanged. Capability records `lend_outcome_codes {success:0, acquire_denied:1}`, kernel deny codes `-11`/`-12` only (no managed payload sentinel), and the no-payload-comparison contract. Verifier-checked absence of any `-21` literal and of `result ==`/`result !=` payload comparisons in generated C#/IR (and no `-21` load in the IL `sharedCaller` segment; both IL segments show refusal<kernel-enter with the byref `outcome` parameter) shows `-21` is permitted data, not a renamed sentinel: the decision follows from the representation over the whole `Int` range, corroborated by exercised successes with payloads 360/15/10/-21 at outcome=0 and refusals at outcome=1.
- LEND-OUTCOME-2 evidence: in both runs (fresh processes, host CHECK 27/27, exit 0, one buffer address across all host/guard/kernel events) the computed `-21` is delivered as SUCCESS with a valid borrow in this step on BOTH ordinary callers — shared: sum of owner pattern B `[-21,0,0,0,0,0,0,0]` via `LINK_KERNEL_RETURN result=-21 outcome=0`, `RESULT shared_success_m21 outcome=0 payload=-21`; mutable: element 0 after `delta=-31` on pattern A via `LINK_KERNEL_RETURN result=-21 outcome=0`, `RESULT mutable_success_m21 outcome=0 payload=-21`, snapshot `[-21,-11,-1,9,19,29,39,49]` in place at the same address. The same ordinary callers deliver acquire-denied BEFORE kernel entry under incompatible borrows: held mutable token 1 -> shared `LINK_ENTER` -> guard `LEND_DENY_ACQUIRE mode=shared reason=mutable-active` -> `LINK_ACQUIRE token=0` -> `outcome=1` refusal -> `RESULT shared_caller_denied outcome=1 payload=0`, with no `LINK_KERNEL_ENTER`/`KERNEL_ENTER sharedRead` and no shared token issued in the held interval; held shared token 4 -> mutable(`delta=100`) symmetrically (`mode=mutable reason=borrow-active`, no mutable kernel/issue, snapshot unchanged). The receiver discriminating pair is explicit in RESULT lines: `outcome=0 payload=-21` (success data) vs `outcome=1 payload=0` dummy (refusal).
- LEND-OUTCOME-3 evidence: successful shared calls leave owner snapshots byte-identical (shared never writes: A after 360, B after -21); successful mutable calls update the original buffer in place at the same address (A-31 after delta=-31, A+5 after delta=5; kernel returns no buffer). Refusals neither close/release the other party's active borrow nor issue a new one: after the shared refusal the same held mutable token still performs a zero-delta probe write returning 10 (sole `KERNEL_ENTER mutableAdd token=1 delta=0`, snapshot unchanged, no `LEND_CLOSE` before its lawful single `probeRelease`); after the mutable refusal the same held shared token still reads -21 (pattern B sum, snapshot unchanged), then closes lawfully exactly once. Opens/closes are mutable1/shared2/shared3/shared4/mutable5/mutable6; each successful ordinary caller releases its acquired token exactly once in `finally` (`LINK_RELEASE released=1`), held tokens by single probeRelease, and unissued token 0 is never released (no `LINK_RELEASE token=0`, no deny-release events; refusal traces carry `tokenReleased=false`). Commands/versions/target/exit codes are recorded in the per-action log headers and `logs/env-*.log`.
- NOT proven and not to be credited: discrimination of the other lend guard deny codes (`-11`/`-12` are kernel-internal after entry; the outcome contract does not change or claim them); async outcome/retired-token discrimination; containment of other exception types; static ownership/borrow-checker guarantees (tokens are guard-table values); concurrent ABA; cleanup under forced GC; exhaustive `Int` enumeration (independence rests on the representation above plus exercised payloads, not a sweep); `mutableAdd` element-0 return at `len=0` (scenario is len=8 throughout); a multithreaded race (synchronous single process/thread — overlapping lifetimes only); movable CLR storage/GC behavior. Results are limited to the exercised scenario and environment (successor sample, one stable unmanaged buffer, both conflict directions, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify53.py 116/116 PASS exit 0 over saved artifacts (first verifier 113/116 preserved under `logs/first-failed/verify1.log` — verifier-only order/trajectory-exclusion fixes, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step53.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `fb5fafcd711d9096023198d7d89ae963322ee9da84997b74729e65dd8d7cd994` and its body binds `sha_src=5e4319e027de5b4ea2c5628f5d7301905a70d2252bfe7f53a0812269898b8508` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 53 packet has no MISSING pin; `freeze_status53.py` (sha256 `7a416c080a324f75461cfa9b9cfeb3f588d110ee490806ac113bc86f82685d32`) and `copy_checkpoint_freeze53.py` (sha256 `c0275014abad897fae56dbae88e13f6b36fadec6066ccd199bf59388a53acada`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready53.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one failed verifier run is preserved under `logs/first-failed/verify1.log`; disclosed in the observation.

<!-- end CHECK handoff -->
