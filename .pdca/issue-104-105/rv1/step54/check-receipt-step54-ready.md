# CHECK receipt — Step 54 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=54/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-54 freeze checkpoint pair (N=54/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2568814/2568814; mtimes 2026-12-28 07:14:51 +0500 / 07:14:53 +0500.
- Git: ahead 23 (steps 31–53 local commits, not pushed); only status file modified-uncommitted; no step-54 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 5e52afe8…528e9a8ec68, superseding 48b86195… pair.

Proceed with independent CHECK of the frozen step-54 candidate (from saved results: read/write guard refusals after a successful acquire are distinguishable via the separate outcome channel, and successful -11 and -12 are delivered as data; executor checks 183/183 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 54 READY (freeze pair attested by primary)

Packet kind: Step 54 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 54: ses_d45982ef7ffeneLtvp34vQKlLa,
N=54/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step54-boundary.md sha256 d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e.
Boundary pair opened against: 48b8619532b9384d8112e929aebcd3d18e1bc2d889abb5101efa956aa4d08117.

## Candidate identity (exact files CHECK must judge)

- observation-step54.md 1cbdb2b0d112f51006033f20ce54aac2dd76ada22cee1649c0fe3d199f54eeff
- do-report-step54.md 86250c4344deae60cec8b28c49cec8a35fd322168c0cafafbc2da9db38a32450
- samples/lendguard.kolt 9781791b454c8d3ef9c64a3f75f1484770f37e16eb84a8386ee086a373a1e630
- samples/u-await.kolt 3f13fb1e69aaf99c0b7cd1fb913fc4c16d7734e131956f561314dc047f36bbbd
- samples/u-unannotated.kolt 7556697a9422e003129474afb6c2c8d8c5850463ba2aa84e6aac55142cc4a60e
- samples/u-managed-local.kolt bf50afcbd606ac683dc1890cb2d1ba2141473bcb1325124355408155a7453dc7
- samples/u-arg-mismatch.kolt 9a897ac4627a02b4e32e6cc45e3dc026307cba9453fa50163364ba58639b9b29
- compiler/kolt_lend_guard.py d33b588445e80c6e26d74b0e3f46c699ff91c14c025e689d65e160feb1f7f679
- guard/lendguard.c 4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806
- guard/kernel_trace.c 490d11f8c6e46aa8d208e09c3a8cb67108b4b2efb211a12bf7e1f141719784e5
- host/Program.cs 905d680009c84934dbe1b4fe2be4b07f204ed4fa19b37fdac954bec6db45f8a2
- host/LendGuardHost.csproj 0dba8e0877a3796fa1030751cf7f606dec5c6c92c96d825615afb5bc356d9439
- inspector/Program.cs a183771fefee1fdc43afba7960acc9130936991e8ca9629dce2a169cfec672be
- inspector/inspector.csproj 6e1f4086621fda91f84afa991f52a8b41692c56b25f91253d695aadf628ff417
- build/generated/LendGenerated.cs 8d9dba50ac648f1c8e7b13841b6e61248d7e346504fa678a68380a1fcf20a202
- build/generated/LendGenerated.csproj 7076667e5c3599104828447a2769e83886c5bc611505b418c41aac1d6d938660
- build/lendbuf.ll c27c42e886ee0b473942c80d0afd9e7f2a971209ae86f20b80a8ccf9bcaca972
- build/lendbuf-capability.json 102e9780d2e045b49dddd4a3cef693752120e989795ee9b635b416472705b166
- build/kernel.o 60ad6e0dbaf0171b5ea547e10f434a8ea0d2e0fd674fe9b3342aba26ab983cf4
- build/liblendbuf.so dcce26b318f900a417f628494ebf960cad61015be7125f0734dc7c40c539f885
- run_step54.py 9f8edc8ea2038907c848dc6c012dfc77e0f597c402ee95bafee5e48e5b661599
- verify54.py 89e6ceaf421f8e441230f45d986df296f728b6e7e4fdf45dcb57ee75ba045da9
- collect_compat54.py 1e56b19b2ded17aba885ce57507a89b7d37fe536a7d3aa1b26899af44265b655
- open_status54.py d3bb0e1d89bdf90053f1056e7b9677c10e776be5be29e7affad352d8b56238b5
- transform54.py bb5ef3ed09fe3d7901e639197f664afb183a983fa568d76977f0134cea8797fe
- freeze_status54.py 6ee90bce218d412ec3904320fa1e8fe7253c36164729ecae634d3913c4f5bd9c
- copy_checkpoint_freeze54.py 8359ede3af6675feb9c1e575d48b9d9a43e5db3b7ab7e91a46093fd46dfd4fec
- build_packet54.py 91e8f7e330198a07cf069bdf46df9e1ed882f83bb13e9c110dec4f604f907db6
- runs/run1.log 74553588e14bc86de6e48169a60131a5fb7979cc94ceaf1b13e9c09a09f78a14
- runs/run2.log d95c758cb42acac8990e0c402fcb038767f780e3b5e6d896bf1da55ddccdc6e0
- runs/run-usage.log 54bc2438d899e2c3e0ead921bcffbcf2486775cdc3bcef78616cb1efccacbc43
- logs/verify-step54.log 0988b0759551c9710127444801df9cdd3eaaddf35e6c77cb1feea460b802c993
- logs/first-failed/verify1.log 8b4bc76503a3513410d9d7156bff04fb25686fa7a923d7bda78e87a06a512f3f
- logs/compat-step54.log 01270458a70f2fe7e1050096acfb372b1283db49709f8c0e2feb2c389be454b7
- logs/task-start-compat-step54.log b8dab26076067eee8c7cca9232ced9f2dc974872807b9f8de25633b62fce6022
- logs/inspector-generated.log 2c8c00740bab7bd832cc9500bf082cdc641f3335abd61794072d46b497e082da
- logs/inspector-host.log f3e06aa2f4bfc673aa3a1c27394ca9525a400a61671275413960df4053ab8f47
- logs/il-inspect-generated.log 0d096700d402689e815500c7b97a27f428a25312943ef2051be5d9351854720a
- logs/il-inspect-host.log fe995ce4cb833096e8df12bb89dcf5cd078fc99d40665f8def842b340d74fc7d
- logs/nm-kernel-undefined.log fe63b023bb88db7cd6a02e5a890317611847501bd679f398442aaa4a20676e41

## Evidence index

- runs/run{1,2}.log (two buffer addrs main/other across all events; step53 prefix tokens1-6 preserved: held token1 -> sharedCaller outcome=1 refusal before kernel -> liveness write0=10 -> 360 -> -21 success -> held token4 -> mutableCaller outcome=1 refusal -> probeRead -21 -> mutable -21 (A-31) -> 15 (A+5); then token7 shared success -11 outcome=0 (result=-11 kernelOutcome=0, snapshot C11) -> token8 mutable success -12 outcome=0 (result=-12 kernelOutcome=0, snapshot M12 in place) -> token9 readGuardCaller: LEND_OPEN shared9 on main -> KERNEL_ENTER readWrongBuf -> LEND_DENY_READ buf=other token9 buf-mismatch -> LINK_KERNEL_RETURN result=-11 kernelOutcome=2 -> LINK_GUARD_DENIED outcome=2 -> RESULT read_guard_denied outcome=2 payload=0, snapshots A+Other unchanged, release9 once -> token10 writeGuardCaller: LEND_OPEN shared10 -> KERNEL_ENTER sharedWriteAttempt delta=7 -> LEND_DENY_WRITE token10 shared-token -> result=-12 kernelOutcome=3 -> LINK_GUARD_DENIED outcome=3 -> RESULT write_guard_denied outcome=3, snapshot A unchanged, release10 once -> token11 sharedCaller outcome=0 payload=360 -> OWNER_FREED -> OTHER_FREED last; host CHECK 43/43 exit 0; opens/closes 1..11 matched; exactly 4 guard denies (2 acquire+1 read+1 write); no LINK_RELEASE token=0, no deny-release)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (four ordinary @lend callers with `out int outcome` 0/1/2/3 and Native_* lend kernels with `out int kernelOutcome` 0/2/3: outcome=1+refusal+dummy before try/kernel; kernelOutcome!=0 -> outcome=kernelOutcome+LINK_GUARD_DENIED+dummy return; outcome=0+return result otherwise; release only in finally; no `-21` literal and no payload comparison in generated C#/IR/IL; branches only on token and kernelOutcome)
- build/lendbuf.ll + build/lendbuf-capability.json (sharedCaller/mutableCaller/writeGuardCaller/readGuardCaller mappings, kernel-internal deny codes -11/-12, lend_outcome_codes 0/1/2/3, kernel_outcome_codes 0/2/3, guard sites read=5/write=2, i32* %kernel_outcome stored 0 at kernel entry and 2/3 before -11/-12 returns in deny blocks, guard check before buffer-address computation in guard-attempt kernels, exactly one kernel-trace call per kernel at entry); guard/lendguard.c byte-identical to Steps 46/53, guard/kernel_trace.c accepted Step 51 traces plus two Step 54 traces
- logs/inspector-generated.log (7 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + 4 traces only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log; logs/first-failed/verify1.log (first verifier 179/183, verifier-only pair-counting fix, candidate unchanged)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step54.log (183/183 PASS); logs/compat-step54.log + logs/task-start-compat-step54.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- LEND-GUARD-1: read refusal executed separately through ordinary readGuardCaller — LINK_ENTER -> LEND_OPEN shared token9 on main (successful acquire) -> LINK_KERNEL_ENTER/KERNEL_ENTER readWrongBuf -> LEND_DENY_READ buf=other token9 reason=buf-mismatch -> LINK_KERNEL_RETURN result=-11 kernelOutcome=2 -> LINK_GUARD_DENIED outcome=2 -> RESULT outcome=2, with no acquire/write denial in the interval and no host-supplied token (not a direct probe, not acquire-denied, not a substituted final status: the guard event, kernel entry and caller outcome are linked in one call); write refusal symmetrically through ordinary writeGuardCaller — LEND_OPEN shared token10 -> KERNEL_ENTER sharedWriteAttempt -> LEND_DENY_WRITE token10 reason=shared-token (write check precedes value evaluation in IR) -> result=-12 kernelOutcome=3 -> outcome=3. IR order (check before inttoptr in both guard-attempt kernels) plus unchanged snapshots show the guard rejects before reading/writing.
- LEND-GUARD-2: success/read-denied/write-denied/acquire-denied are distinguished independently of the numeric Int — generated callers branch only on acquire token (pre-kernel) and kernelOutcome (post-kernel), never on payload (verifier-checked absence of payload comparisons and of any -21 literal in generated C#/IR/IL; capability records both code tables and the contract); executed pairs share the kernel-internal number but differ by channel: shared success result=-11 kernelOutcome=0 -> outcome=0 payload=-11 (computed sum, snapshot intact) vs read-denied result=-11 kernelOutcome=2 -> outcome=2 dummy; mutable success result=-12 kernelOutcome=0 -> outcome=0 payload=-12 (element 0 after in-place +5, snapshot [-12,5,...]) vs write-denied result=-12 kernelOutcome=3 -> outcome=3 dummy; acquire-denied outcome=1 before kernel entry and -21 successes on both callers preserved from step 53 in the same runs.
- LEND-GUARD-3: denied accesses not performed — main snapshot A unchanged across write denial (element0 still 10) and other snapshot Other unchanged across read denial, both buffers live throughout (no freed-memory access); every issued token 1..11 released exactly once after last use (ordinary callers in finally including both guard-denied calls, held controls by single probeRelease), unissued token0 never released, no deny-release; shared successes do not write, mutable successes update the original buffer in place; commands/versions/target/exit codes recorded in logs/env-* and per-action log headers.
- Compatibility: verify54.py + collect_compat54.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready54.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e.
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
===== frozen PLAN step54 boundary (verbatim) =====
# PLAN — открыть шаг 54: отличить отказы read/write guard от успешного `Int`

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 53 закрыт (`N=53/r=1/n=1/3`), чистый HEAD `458fbaa457fb2257262860fae98ac72449fd0be1`. Принято разделение success и acquire-denied, включая успешное значение `-21`. Это отказ **до входа в kernel**. Пробы шага 46 показывали отказы read/write guard, но не их доставку через обычных сгенерированных callers.

## Результат и приёмка шага 54

**Один исполняемый результат для lend ABI:** после успешного acquire обычный Kolt-generated caller получает различимый исход отказа read или write guard. Успешные `Int` со значениями `-11` и `-12` при этом остаются данными. Готовый контроль для этих запусков не подтверждён; его создание входит в шаг.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-LEND-GUARD-1` — из `105-S3`, `105-S4` | Отдельно исполнены отказ read guard и отказ write guard **после успешного acquire**, через обычные generated callers. Guard реально отклоняет запрошенный доступ до чтения или записи; вызывающий получает соответствующий отказ. Прямой guard probe, acquire-denied или подставленный итоговый статус не засчитываются. | События одного вызова связывают borrow, вход в kernel, решение guard и исход у вызывающего. Они отличают отказ самого доступа от недопуска к kernel. |
| `105-LEND-GUARD-2` — из `105-S3` | На проверяемой границе success, read-denied, write-denied и acquire-denied различаются независимо от численного значения успешного `Int`. В реальных успешных вызовах сгенерированный kernel выдаёт `-11` и `-12`, и вызывающий получает их как данные. | ABI-контракт и generated artifacts показывают, откуда берётся признак отказа; запуски подтверждают оба прежних конфликтных значения. Числовое совпадение само по себе не определяет исход. |
| `105-LEND-GUARD-3` — из `105-S3` | Отклонённый доступ не выполняется. В проверенных путях заимствование и приобретённые ресурсы освобождаются однократно после последнего использования; сохраняются принятые shared/mutable и acquire-denied пути. | События guard, доступа и освобождения связываются с теми же buffer и scope до выхода процесса. Рецепт фиксирует фактические команды, версии, target и exit codes. |

DO выбирает представление исходов и безопасные контрольные условия, CHECK — доказательство. Проверяется работа guard до запрещённого доступа, не обращение к освобождённой памяти. Шаг не засчитывает async retired-token, containment других исключений, статическое владение, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=53 → N=54` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 54 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 54 candidate at N=54/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one executable lend-ABI result — after a successful acquire an ordinary Kolt-generated caller receives a distinguishable read-guard or write-guard refusal outcome, while successful `Int` values `-11` and `-12` remain data. Successor compiler `compiler/kolt_lend_guard.py` leaves the lend subset, guard checks, kernel-internal deny codes (-11/-12) and LINK/kernel traces of Steps 46/50/51/53 unchanged in function and extends the accepted two-channel outcome principle to the kernel boundary: lend kernels (`sharedRead`, `mutableAdd`, new `sharedWriteAttempt`, `readWrongBuf`) carry a synthetic kernel-outcome channel (`i32* %kernel_outcome` in IR, `out int kernelOutcome` at the generated P/Invoke boundary) storing 0 at entry and 2 (read) / 3 (write) in the guard-deny block before returning the kernel-internal -11/-12; every generated `@lend` caller assigns `out int outcome` (0 success / 1 acquire-denied / 2 read-denied / 3 write-denied) on every path, branching only on the acquire token before kernel entry and only on `kernelOutcome` after kernel return (`outcome = kernelOutcome`, `LINK_GUARD_DENIED`, dummy payload 0). Sample `samples/lendguard.kolt` is the accepted Step 53 sample's successor with all prior declarations unchanged plus the two guard-attempt kernels and two ordinary `@lend(shared)` callers `writeGuardCaller`/`readGuardCaller`; `guard/lendguard.c` is byte-identical to Steps 46/53, `guard/kernel_trace.c` adds two entry traces. The handwritten host owns two stable unmanaged buffers (main and other, fixed roles) and holds each conflicting borrow live via the probes; the guard-refusal tokens come from inside the ordinary callers (host calls sharedCaller 5x, mutableCaller 4x, readGuardCaller/writeGuardCaller 1x each; no host-supplied token enters the guard scenarios — not direct probes). This checks guard-before-forbidden-access with both buffers live across overlapping scopes, not freed-memory access and not a multithreaded race.
- LEND-GUARD-1 evidence (judge from saved runs/IR/generated code, no reruns needed): read refusal executed separately through ordinary `readGuardCaller` — `LINK_ENTER` -> guard `LEND_OPEN mode=shared token=9` on the main buffer (acquire succeeds) -> `LINK_KERNEL_ENTER`/`KERNEL_ENTER readWrongBuf` -> guard `LEND_DENY_READ buf=<other> token=9 reason=buf-mismatch` -> `LINK_KERNEL_RETURN result=-11 kernelOutcome=2` -> `LINK_GUARD_DENIED … outcome=2 payload=0` -> `RESULT read_guard_denied outcome=2 payload=0`, with no acquire/write denial in the interval and token 9 released exactly once in `finally` after the denial. Write refusal executed separately through ordinary `writeGuardCaller` — `LEND_OPEN shared token=10` -> `KERNEL_ENTER sharedWriteAttempt delta=7` -> guard `LEND_DENY_WRITE token=10 reason=shared-token` (generated IR checks write permission before evaluating the value argument, so no read masks it) -> `result=-12 kernelOutcome=3` -> `outcome=3`, token 10 released once, no read/acquire denial in the interval. Direct guard probes, acquire-denied outcomes and substituted final statuses are thus excluded by construction and events: one call links borrow issuance, kernel entry, guard decision and receiver outcome. IR order (`lend_check_read`/`lend_check_write` precede the buffer `inttoptr` computation in both guard-attempt kernels) plus unchanged snapshots show the guard rejects before reading/writing.
- LEND-GUARD-2 evidence: success/read-denied/write-denied/acquire-denied are distinguished independently of the numeric successful `Int` — generated callers branch only on the acquire token (pre-kernel) and on `kernelOutcome` (post-kernel); verifier-checked absence of any `-21` literal and any payload comparison (`result ==`/`!=`) in generated C#/IR (and no `-21` load in the IL `sharedCaller` segment; all four IL lend segments show refusal<kernel-enter<guard-denied with the byref `outcome` parameter) shows no numeric value decides the outcome; capability records both code tables (`lend_outcome_codes` 0/1/2/3, `kernel_outcome_codes` 0/2/3) and the contract. Executed distinguishing pairs share the kernel-internal number but differ only by channel: shared success `result=-11 kernelOutcome=0` -> `RESULT shared_success_m11 outcome=0 payload=-11` (computed sum of pattern [-11,0,...] created in this step, snapshot intact) vs read-denied `result=-11 kernelOutcome=2` -> `outcome=2` dummy; mutable success `result=-12 kernelOutcome=0` -> `RESULT mutable_success_m12 outcome=0 payload=-12` (element 0 after in-place delta=+5 on [-17,0,...], snapshot [-12,5,...] at the same address) vs write-denied `result=-12 kernelOutcome=3` -> `outcome=3` dummy. Acquire-denied (`outcome=1` before kernel entry) and computed `-21` successes on both ordinary callers are preserved from Step 53 in the same runs (tokens 1–6).
- LEND-GUARD-3 evidence: denied accesses not performed — main snapshot A is unchanged across the write denial (element 0 still 10, not 17) and the other-buffer snapshot Other is unchanged across the read denial, with both buffers live throughout (owner reuse/free only at the end, free last, no post-free access). Successful shared calls leave snapshots byte-identical (shared never writes); successful mutable calls update the original buffer in place at the held address (A-31, A+5, M12). Every issued token is released exactly once after last use — ordinary callers in `finally` including both guard-denied calls, held control tokens by single `probeRelease` — with opens/closes mutable1/shared2/shared3/shared4/mutable5/mutable6/shared7/mutable8/shared9/shared10/shared11, exactly four guard denies per run (2 acquire + 1 read buf-mismatch + 1 write shared-token), no deny-release, and unissued token 0 never released (no `LINK_RELEASE token=0`). Commands/versions/target/exit codes are recorded in the per-action log headers and `logs/env-*.log`.
- NOT proven and not to be credited: async retired-token discrimination; containment of other exception types; static ownership/borrow-checker guarantees (tokens are guard-table values); concurrent ABA; cleanup under forced GC; freed-memory access (both buffers remain allocated for the whole scenario — guard-before-access is what is shown); exhaustive `Int` enumeration (independence rests on the representation above plus exercised payloads 360/15/-21/-11/-12 as successes and dummy 0 on refusals, not a sweep); `mutableAdd` element-0 return at `len=0` (scenario is len=8 throughout); a multithreaded race (synchronous single process/thread — overlapping lifetimes and in-scope boundary violations only); movable CLR storage/GC behavior; guard scenarios beyond buf-mismatch read and shared-token write. Results are limited to the exercised scenario and environment (successor sample, two stable unmanaged buffers with fixed roles, both acquire-conflict directions, read/write guard refusals, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify54.py 183/183 PASS exit 0 over saved artifacts (first verifier 179/183 preserved under `logs/first-failed/verify1.log` — verifier-only pair-counting fix over LINK_GUARD_DENIED lines, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step54.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `2d79772a7e383f65c5b66548699b4d6c66c8521a4d129ab3b118668f0dccae5d` and its body binds `sha_src=5e52afe88a7bddb1662971a8e75013c1e3e77e110cb6710ca7256528e9a8ec68` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 54 packet has no MISSING pin; `freeze_status54.py` (sha256 `6ee90bce218d412ec3904320fa1e8fe7253c36164729ecae634d3913c4f5bd9c`) and `copy_checkpoint_freeze54.py` (sha256 `8359ede3af6675feb9c1e575d48b9d9a43e5db3b7ab7e91a46093fd46dfd4fec`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready54.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one failed verifier run is preserved under `logs/first-failed/verify1.log`; disclosed in the observation.

<!-- end CHECK handoff -->
