# CHECK receipt — Step 50 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=50/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-50 freeze checkpoint pair (N=50/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 9366426b45043af196c69d8d1b3beedbc07386c840384b9c853cd1bf2df59cb6 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2380016/2380016; mtimes 2026-12-28 06:23:50 +0500 / 06:23:53 +0500.
- Git: ahead 19 (steps 31–49 local commits, not pushed); only status file modified-uncommitted; no step-50 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 9366426b…cd1bf2df59cb6, superseding d906f600… pair.

Proceed with independent CHECK of the frozen step-50 candidate (ordinary mutableCaller under a held shared borrow refused via guard -21 with no kernel launch and no buffer change; after shared-scope closure the same caller successfully updated the buffer; executor checks 86/86 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 50 READY (freeze pair attested by primary)

Packet kind: Step 50 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 50: ses_d45c4e56affe0zcMG5VpxFBjuM,
N=50/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step50-boundary.md sha256 0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86.
Boundary pair opened against: d906f600d99211b7630f7df24545abe66370f7ec01939995bef4400d28de3069.

## Candidate identity (exact files CHECK must judge)

- observation-step50.md f7ef91c2d82820ee1b934e61f179c5031b1168b98ba956f93dc14795f56f61c5
- do-report-step50.md cb433e1fbd5a005c54b10de98a2df851840c85e013e9497f99b4f7ed687d9014
- samples/lendbuf.kolt 65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef
- samples/u-await.kolt 3f13fb1e69aaf99c0b7cd1fb913fc4c16d7734e131956f561314dc047f36bbbd
- samples/u-unannotated.kolt 7556697a9422e003129474afb6c2c8d8c5850463ba2aa84e6aac55142cc4a60e
- samples/u-managed-local.kolt bf50afcbd606ac683dc1890cb2d1ba2141473bcb1325124355408155a7453dc7
- samples/u-arg-mismatch.kolt 9a897ac4627a02b4e32e6cc45e3dc026307cba9453fa50163364ba58639b9b29
- compiler/kolt_denied.py 77e5f1c501433e578f773ddb14cda28b0f8c173bb06e01b211c746e0f42f96bc
- guard/lendguard.c 4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806
- guard/kernel_trace.c e3de88382055c68467d1ab53c9a5f84b7b8aad50bc7d1f90fa2d738d60c8e1d1
- host/Program.cs fda3d9e1fb56a249d488edeaf8b5a6f9436b3b34207c805529ba3b0057e44f88
- host/DeniedHost.csproj ab4f658a176dcc0b821174e8235649e1650c9508db3659264b9c751abbc689e7
- inspector/Program.cs a183771fefee1fdc43afba7960acc9130936991e8ca9629dce2a169cfec672be
- inspector/inspector.csproj 6e1f4086621fda91f84afa991f52a8b41692c56b25f91253d695aadf628ff417
- build/generated/LendGenerated.cs bb9172bf81b5e1a726d722c94fc982ba3347a7f639f845b019808035c80e283f
- build/generated/LendGenerated.csproj 7076667e5c3599104828447a2769e83886c5bc611505b418c41aac1d6d938660
- build/lendbuf.ll fc92c03c7504a4323a091d413aeb88559be8f0b6be323a08f4e2a2657d466048
- build/lendbuf-capability.json dd79887e7ccb7771c195766042a28437ce1683b568821481db54544a014745c9
- build/kernel.o 2fe2ae4641abe6fda13ada39ed55f9da4b457949658e4e132b2e219112284f0d
- build/liblendbuf.so 715e88ac905ca4b2a4d3e40fc54bcf12966c082fef3816697a404b615a3013d8
- run_step50.py adc823e55c0968979c0653a9e68324a564d0f6c1e2363f4231ef46c55d5c01c3
- verify50.py cea4dd616db5ee64fcf93fc6b28e6202a37b055205b787f4f458589c65114e6a
- collect_compat50.py e4e8d662909e2f614cc915dffba15a371497dbf6a3c918c8923ea84b8ae00aed
- open_status50.py c4d7d84e82c9ac24ae163cd3b9e9ce3ad9eb99e267b86e9313b383201b503d91
- freeze_status50.py 3fdb3013e7753865b218e4ffcb7ceabdfed40d42fcdcfaba3833c8ca51deef65
- copy_checkpoint_freeze50.py 27da3a49e25f264260545f89b1f42972e457a68d728de78226e0bf985a1e04be
- build_packet50.py 833a25a8164aa28a12d48adc56111fd3b4126d0c22ca65ab8ff8fd08ebaa5b37
- runs/run1.log 5351c1de58001f7ba24382916c46edc53c3bb0b11dadec76442a5828e0e27219
- runs/run2.log 8df102467cf2fe223b9906152604ffb7a7a7575d1ccf6e5b7d0e704ef8a0223b
- runs/run-usage.log e052172d360b12652477e3f3f7efff1dd7b0c2b860b1afb68a83860a69abdc15
- logs/verify-step50.log 1b8fc6696f15eb9a55988474c5841faeb996820881c6a71cbd91f6b71a8c096d
- logs/first-failed/verify1.log 11fbaa202b48eae78c9b5c35b52312d991c1adcb101615a3e7661aad9f4f8b8b
- logs/compat-step50.log 31541388ec58dceb65a7ee9b8500800ea1c40b1749d7a335e9049b074c44360c
- logs/task-start-compat-step50.log 32e7541325867dd3cf2aa85a7443c2610020ad35d46c421c1805f0433c06ae7d
- logs/inspector-generated.log 33764fcfc17ac8ce18b0114ad42a680ab62c9d43ee7cd83145e0e672975185f1
- logs/inspector-host.log 719a0e6c11cce884bfc80929f2bef7a6f0b26ca4a679b50a3698797a6eccf841
- logs/il-inspect-generated.log 30a9e29fee6dbaf26161a9ee621e0aa1c30fcc32b22df4fb9aa4f919617ccadb
- logs/il-inspect-host.log 2555bd3378ea489d363ea1d5125872aea34687dfa5ae26d7f231c3e8cf8fda59
- logs/nm-kernel-undefined.log 04b2c0dd2dadddb69610432918e390331b4198bfda1581603bdc79e07665692c

## Evidence index

- runs/run{1,2}.log (SHARED_SCOPE_HELD token=1 same addr -> LINK_ENTER caller=mutableCaller delta=100 -> LEND_DENY_ACQUIRE mode=mutable reason=borrow-active -> LINK_ACQUIRE token=0 -> LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false -> RESULT mutable_caller_denied=-21 -> snapshot==init -> RESULT shared_read_after_denied=360 same token -> LEND_CLOSE/SHARED_SCOPE_CLOSED token=1 -> LINK_ENTER mutableCaller again -> LEND_OPEN mutable token=2 -> LINK_KERNEL_ENTER -> KERNEL_ENTER mutableAdd (sole) -> LINK_KERNEL_RETURN result=8 -> LEND_CLOSE token=2/LINK_RELEASE released=1 -> RESULT=8 -> snapshot init+100 same addr -> sharedCaller reread 1160 token3 -> OWNER_REUSE/OWNER_FREED; host CHECK 12/12, exit 0; no kernel-enter/mutable-open while shared held, no LINK_RELEASE token=0, exactly one guard deny, opens/closes shared1/mutable2/shared3)
- build/generated/LendGenerated.cs + logs/il-inspect-generated.log (ordinary mutableCaller: enter trace, acquire, refusal trace + `ldc.i4.s -21` IL_00ef before kernel-enter trace IL_0104 in try, kernel call, release only in finally; probeAcquireMutable exists in generated API but host source contains no call to it)
- build/lendbuf.ll + build/lendbuf-capability.json (mutableCaller @lend(mutable)->mutableAdd, deny codes -11/-12/-21, guard sites unchanged from Step 46, exactly one lend_trace_kernel_mutable call at mutableAdd entry before write-check); guard/lendguard.c byte-identical to Step 46, guard/kernel_trace.c adds only KERNEL_ENTER sink
- logs/inspector-generated.log (5 Native_* PInvokeImpl rva=0, UnmanagedCallConv+DllImport, suppress-typeref-count=0) + logs/inspector-host.log (host Main, suppress=0, no own Native_*) + logs/il-inspect-host.log; logs/nm-kernel-undefined.log (5 guard + trace only)
- logs/probe-u-*.log + runs/run-usage.log (4 compiler probes exit 1 no outputs, usage exit 2); logs/generated-source.log
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step50.log (86/86 PASS); logs/first-failed/verify1.log (73/89 verifier-only first run preserved); logs/compat-step50.log + logs/task-start-compat-step50.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ACQUIRE-DENIED-1: sample lendbuf.kolt (byte-identical Step 46) compiles (exit 0, opt verify 0); host holds shared token 1 on the same buffer address and invokes the ordinary generated mutableCaller (not probeAcquireMutable — host source has no such call; the only deny in each run comes from inside mutableCaller: LINK_ENTER same addr/delta=100 -> guard LEND_DENY_ACQUIRE mode=mutable borrow-active -> LINK_ACQUIRE token=0 -> LINK_REFUSAL executed -> RESULT -21). Buffer identity (single addr across host snapshots and guard/kernel buf fields), live shared scope (token1 open, no close before the attempt), caller entry and refusal are linked in one trace per run (x2).
- ACQUIRE-DENIED-2: refusal branch returns -21 in generated source/IL before any kernel-enter trace (IL_00ef -21 vs IL_0104 kernel-enter in try); in execution there is no LINK_KERNEL_ENTER target=mutableAdd and no KERNEL_ENTER mutableAdd while shared is held, exactly one of each in the whole run after shared close; snapshot unchanged after the denied attempt. The guard acquire call through the ABI (LEND_DENY_ACQUIRE) is distinguished from kernel entry (KERNEL_ENTER at mutableAdd entry in IR and execution) — proving -21 alone is not relied on.
- ACQUIRE-DENIED-3: after denial, same-token probeRead returns 360 (shared borrow not terminated/released by the failed attempt; no LEND_CLOSE token1 before its normal probeRelease), then the identical ordinary mutableCaller acquires token2, launches mutableAdd once, updates the same address in place to init+100 (kernel returns only count 8), and releases token2 exactly once in finally; token0 is never released (no LINK_RELEASE token=0, no LEND_DENY_RELEASE, LINK_REFUSAL tokenReleased=false executed). Shared-scope close is normal (probeRelease==1) and precedes the successful call in trace order.
- Compatibility: verify50.py + collect_compat50.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready50.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86.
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
===== frozen PLAN step50 boundary (verbatim) =====
# PLAN — открыть шаг 50: acquire-denied через обычный generated caller

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 49 закрыт (`N=49/r=1/n=1/3`), чистый HEAD `21aa14fbe64e5bdd21ba8519b5a327b1c47e5c91`. Принят отказ при незарегистрированном callback. Отдельно, шаг 46 подтвердил отказ конфликтующего acquire через **probe**, но обычный сгенерированный caller запускался при свободном буфере и ветвь `-21` не исполнял.

## Результат и приёмка шага 50

**Один воспроизводимый отказ обычного Kolt-generated mutable caller, пока на тот же unmanaged buffer действует shared borrow.** Проверяется путь от обычного вызова до отказа на границе acquire, а не повтор прямой пробы guard.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-ACQUIRE-DENIED-1` — из `105-S3`, `105-S4` | При действующем shared borrow обычный managed caller, сгенерированный из Kolt, пытается получить исключительный mutable-доступ к **тому же** буферу. Guard отказывает, и исполняется ветвь отказа самого caller. | Артефакты генерации и события запуска связывают идентичность буфера, живой shared scope, вход в обычный caller и отказ acquire. Прямой вызов denial probe вместо caller не засчитывается. |
| `105-ACQUIRE-DENIED-2` — из `105-S3` | Отказ возвращается вызывающему как acquire-denied (`-21` в текущем экспериментальном ABI). Native **kernel** не запускается и буфер не изменяется. Вызов самого guard через ABI допустим и не считается входом в kernel. | Наблюдения ветки отказа, результата caller, событий kernel и состояния буфера отличают отказ от успешного вычисления или ошибки callback. Одного значения `-21` недостаточно. |
| `105-ACQUIRE-DENIED-3` — из `105-S3` | Неудачная попытка не прекращает и не освобождает действующий shared borrow. После штатного закрытия shared scope тот же обычный mutable caller может получить доступ и выполнить ожидаемое обновление на месте. Приобретённые ресурсы освобождаются однократно; невыданный mutable token не освобождается. | События владения, отказа, закрытия shared scope и успешного контрольного вызова связаны с одним буфером. Наблюдение до выхода процесса отличает корректный отказ от повреждения действующего borrow, утечки или безусловного возврата `-21`. |

DO выбирает способ удержать shared borrow и получить конфликт; CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Шаг не засчитывает обратное направление конфликта через обычный caller, бесколлизионность sentinel для всего `Int`, статическое владение, containment других исключений, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=49 → N=50` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 50 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 50 candidate at N=50/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible refusal of the ordinary Kolt-generated mutable caller while a shared borrow is active on the same unmanaged buffer, exercised through the path from the ordinary call to refusal at the acquire boundary — not a repetition of the direct guard probe credited in Step 46. The sample `samples/lendbuf.kolt` is byte-identical to the accepted Step 46 sample (`@lend(mutable) @managed mutableCaller` -> `@native mutableAdd`); successor compiler `compiler/kolt_denied.py` leaves the lend subset, guard checks and deny codes (-11/-12/-21) unchanged and adds only execution traces (`LINK_*` in generated callers, `KERNEL_ENTER` at `mutableAdd` entry via `guard/kernel_trace.c`); `guard/lendguard.c` is byte-identical to Step 46. The handwritten host only owns the buffer and holds the shared scope live (shared token 1 via `probeAcquireShared`); it never calls `probeAcquireMutable` — the conflicting acquire is issued inside the ordinary generated caller. No production ownership syntax/FIR implementation is built or required.
- ACQUIRE-DENIED-1 evidence (judge from sources/IR/IL + saved traces, no reruns needed): capability/IR/generated source show the ordinary `mutableCaller` (`@lend(mutable)` -> `mutableAdd`) acquiring before access; IL shows `LINK_REFUSAL` trace then `ldc.i4.s -21` (IL_00ef) with the kernel-enter trace/call only in the `try` that follows a successful acquire (IL_0104). In both runs (fresh processes, host CHECK 12/12, exit 0), one buffer address appears across all host snapshots and guard/kernel `buf` fields; the trace order is `SHARED_SCOPE_HELD token=1` -> `LINK_ENTER caller=mutableCaller buf=<same> delta=100` -> guard `LEND_DENY_ACQUIRE mode=mutable reason=borrow-active` -> `LINK_ACQUIRE token=0` -> executed `LINK_REFUSAL code=-21 kernelLaunched=false tokenReleased=false` -> `RESULT mutable_caller_denied=-21`. This distinguishes an executed ordinary-caller refusal from a direct probe: host source contains no `probeAcquireMutable(` call, the packet carries exactly one guard deny per run, and it occurs between the ordinary caller's entry and refusal traces on the same buffer/scope.
- ACQUIRE-DENIED-2 evidence: the refusal branch returns -21 before the kernel in generated source and IL; in execution, while the shared scope is held there is no `LINK_KERNEL_ENTER target=mutableAdd`, no `KERNEL_ENTER mutableAdd` (IR emits that trace at `mutableAdd` entry, before the guard write-check) and no mutable token opened, and the owner snapshot after the attempt is byte-identical to init `[10,20,30,40,50,60,70,80]`. Exactly one `LINK_KERNEL_ENTER`/`KERNEL_ENTER mutableAdd` pair occurs in each whole run, after shared closure. The guard call through the ABI (`LEND_DENY_ACQUIRE`) is thus distinguished from kernel entry; -21 alone is not the proof. Outcomes are distinguishable on the exercised values (-21 refusal vs success count 8 vs deny codes -11/-12 in capability/IR).
- ACQUIRE-DENIED-3 evidence: the failed attempt does not terminate/release the held shared borrow — same-token `probeRead` after the denial returns 360 with the snapshot unchanged and no `LEND_CLOSE token=1` before the normal release; the shared scope then closes normally exactly once (`probeRelease` -> 1, `SHARED_SCOPE_CLOSED`). The same ordinary `mutableCaller` then opens mutable token 2, launches `mutableAdd` exactly once, returns 8, releases token 2 exactly once in `finally` (`LINK_RELEASE released=1`), and the owner sees init+100 `[110,...,180]` at the same address (in-place; the kernel returns only the count, not the buffer); `sharedCaller` control rereads 1160 with token 3. Opens/closes are shared1/mutable2/shared3; the unissued token 0 is never released (no `LINK_RELEASE token=0`, no deny-release events, `LINK_REFUSAL tokenReleased=false` executed) — acquired resources released exactly once, never-issued token not released.
- NOT proven and not to be credited: the reverse conflict direction through an ordinary caller (shared caller under a held mutable borrow); sentinel non-collision for `-21` over the full `Int` range (distinguishability shown only against the exercised success/deny outcomes); static ownership/borrow-checker guarantees (tokens are guard-table values; code outside the generated intrinsics is not gated by this scenario); containment of other exceptions; concurrent ABA; cleanup under forced GC; production ownership syntax/FIR implementation; movable CLR storage/GC behavior. Results are limited to the exercised scenario and environment (byte-identical Step 46 sample, one stable unmanaged buffer, held shared->mutable direction, delta=100, synchronous single process/thread, two runs, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify50.py 86/86 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step50.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `4ad29a906b94f46e91a9920687f496b95f2299d295c06a83386dd0ceec1d9c45` and its body binds `sha_src=9366426b45043af196c69d8d1b3beedbc07386c840384b9c853cd1bf2df59cb6` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 50 packet has no MISSING pin: `freeze_status50.py` and `copy_checkpoint_freeze50.py` existed before the packet builder ran and their packet pins (`3fdb3013e7753865b218e4ffcb7ceabdfed40d42fcdcfaba3833c8ca51deef65` for the freeze script) are verified live below as part of all packet pins. This receipt's own builder `make_ready50.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The one preserved failed run is the first verifier invocation (`logs/first-failed/verify1.log`, 73/89 — verifier-only bugs, candidate unchanged; the runner passed on its first attempt); it is pinned in the packet and disclosed in the observation.

<!-- end CHECK handoff -->
