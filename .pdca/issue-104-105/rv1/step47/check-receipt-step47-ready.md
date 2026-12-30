# CHECK receipt — Step 47 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=47/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-47 freeze checkpoint pair (N=47/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 123a0acb84346554a9aad3dd5ac6d47bc3a4b2283fb7ff48ca7e583be9f2f6b1 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2246329/2246329; mtimes 2026-12-28 05:41:42 +0500 / 05:41:44 +0500.
- Git: ahead 16 (steps 31–46 local commits, not pushed); only status file modified-uncommitted; no step-47 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 123a0acb…583be9f2f6b1, superseding 28005ad8… pair.

Proceed with independent CHECK of the frozen step-47 candidate (from the saved fault trace, no product reruns: the controlled callback exception was caught on the managed side; native received an explicit ABI outcome with no success branch (no unwinding through the C ABI); the original caller saw exactly one failure; the handle was released exactly once before exit; executor checks 67/67 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 47 READY (freeze pair attested by primary)

Packet kind: Step 47 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 47: ses_d45ee0a58ffeRttJZlVzrjVa5U,
N=47/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step47-boundary.md sha256 8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4.
Boundary pair opened against: 28005ad822fe3925327ce912b0ad3b36a962e47970d9ac674e31be524dc3df4a.

## Candidate identity (exact files CHECK must judge)

- observation-step47.md 37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91
- do-report-step47.md e956bc8b947e0613d13abdca69d001307c7fa42b1bb7aa6ef6438c9c08074f4a
- samples/faultsync.kolt cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb
- samples/u-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- samples/u-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/u-managed-adjust.kolt d77888387cdff27d19ca8610f5f1d45727bd8e8764040df6232a7e15fb4a8cdd
- samples/u-adjust-in-return.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/u-managed-local.kolt 198fd2873f4951cc3c2880acc8c4ac91512d67aff25b99fc71ee4fdfb41c2b2e
- compiler/kolt_fault_native.py 2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba
- bridge/bridge.c 008c91b2e1e7fe0f07f95cfe37a42fdfcc0c33e96d5723db2c3ce60b1dfbf79d
- fixture/SyncProbe.cs 659e28c08b3c744872ee39fcb5e3626caee1ac4e430b30f41be795c63717848d
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs a7683b422133736b94decb0a3f5743b4b6906255294bed9aebc05dcf46a13542
- host/FaultHost.csproj e88931e6cf986bee281f1f41b27f89c718e39fff7d2a034c7667faf582066118
- inspector/Program.cs 0f61c93a8500bb79c61f3a7c79c21aaa484dafe2cff96ee8c69c80dbac8b30b8
- inspector/Step47Inspector.csproj 2b6d3193ef472a8a47fb74f6fdb0a27b202e55794dea409680692405919282a2
- build/generated/ManagedCaller.cs 896ff2ecde99128b7f740759013cb4a66ed6866a3b18d23d7b3addec4f0035e9
- build/generated/FaultGenerated.csproj 35437915e68668f5e241451108fa7e9bb140b6e070ad986c76938d80a09a17e7
- build/faultsync.ll ab761c705761f9f6215ad93646465bb8cc020fc7d49084150be41eeb9382a8cb
- build/faultsync-capability.json 72b03a6b8e34d7d3a9c889f7994da7479028261ce604bebc222597d50656972c
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step47.py b8d31f9ab19d7300f2e270030751b9afcae5cdf1364042f562e246d9b2bdda41
- verify47.py fe374fd5c4235c2ca10b10b8ee897fbc2cf0fa7afd82ab4b106b83a30969eccd
- collect_compat47.py 1362cd64da8b288bcdc2bc416c48bb2ab154efe971dffdaa2fd95f24f4f2b471
- open_status47.py 07227d2d3222cf882db2ea86f623c3ee7e9897388a295429f204a3fffd735f59
- freeze_status47.py 9a8c5a4ec2ab4bce476f928cdb887dd82dd7fcf11ac37c9da11c51ee1402ed5a
- copy_checkpoint_freeze47.py 05767b19357a9ec6c7e87580f8ad6277a57743118f670ff9a69adce39720550e
- build_packet47.py 239d7073f80ebf78ba5c2d703baa60fdf23a18d7c90623e0804085dc6478798d
- build/faultsync.o feafd7cc57f5f7551b198572653a8c9f9f6be049366b4c008db5557ded8cf43f
- build/libfaultsync.so 88ea55182c2535803b041a76ae961ea7bdd43b9052858f891ec71e99fed46fbc
- runs/run-fault-seed13.log 64b41b37ef2507871c9e7cca2ec000af1b71baff68110aeb36373a3bdbcb10f1
- runs/run-success-seed7.log c2b88ddcf9c72604299dc34d45a6b7f8b54e67a26e4a76c5a1bf57029ec30db5
- runs/run-success-seed1000.log a9a9535e034dd40dce8fef3d9a371e5ee21242007e1f6e77b7173ee0502d3681
- runs/run-usage-noargs.log c1afbefd409e45b76ee10c82c7ba6a6178617b60566d67ea9456fcb4bf06fde0
- runs/run-usage-badseed.log f6f6ab8dedb605c0821d03ad8437bf4068f90eccb28b3a7c59acf245e13b8748
- logs/verify-step47.log 7b7af465e91b1c15bbc76b1dbab23423e2c13aa242a16d3936220f8a0fa00ede
- logs/compat-step47.log 9c5d642c63fe85bbb85e62d423b7f7606b6a96d3c5b6b1308916da2d36f4db96
- logs/task-start-compat-step47.log 9a33e0a5d1d971f94adc1eb0123e894642fafee275471e484c9325bb8acf38be
- logs/inspector-generated.log 6be285ad62d0af69ac4a5286b2ca06e72b3d0586b3e44aca1f7a283933ef2207
- logs/metadata-inspector-host.log 9ae6b201ab8a3ed2ded3e5c440397ef91d8728329e616666caae5607bdafaab3
- logs/il-inspector-generated.log fe0d13ec1641e99a304a733d33bc02b0c543b0016a1f94f1d50fd7e8c0ab08cc
- logs/il-inspector-host.log 8cc0369721803018d7e5f2954616496f99f243b91c0ba34b20b4e41099c9f194
- logs/nm-faultsync.log e91245b0695b198f01ae52be9c862e1463f4739c5b72a5fa41e0f981efb4cacc
- logs/nm-lib-faultsync.log 3f7c27365e558b97e489798f8e2919e7450b16e90ad266a7c21784b9f63d79f6
- logs/first-failed/verify1.log 12ba44b8b257f5cec7e1931ce6ae435dcff5f2f5f2e860db2bff592d02292000
- logs/first-failed/runner1/runner-traceback.log b6e28d5473597cc6fac68d7f375947b63d2a6640ba4886057fdcfada4c6ed734

## Evidence index

- runs/run-fault-seed13.log (argv/env/UTC header; HANDLE_ACQUIRED→CALLBACK_REGISTERED→BRIDGE_BEGIN→LOADER_ENTER→LINK1→stage1/10→adapter ENTER→fixture ENTER/THROW→adapter CATCH abiError=-2147483647→stage12/13→LINK5 error nativeReturned=true→exactly one CALLER_FAILURE_OBSERVED MixedFaultException code=-2147483647→LOADER_FAULT_RETURN would-be 85 notDelivered→CALLBACK_CLEARED→HANDLE_RELEASED beforeExit→BRIDGE_END→RESULT=FAULT_CONTAINED, exit 0, stderr empty)
- runs/run-success-seed{7,1000}.log (Step 40 path preserved: stages 1,10,11,2,3, results 49/6007, RESULT=OK, handle exactly-once); runs/run-usage-*.log (exit 2)
- logs/compile-probe-*.log + logs/unsupported-summary.log (7 probes exit 1, no IR/generated outputs, incl. Adjust-in-return)
- logs/metadata-inspector-*.log + logs/il-inspector-*.log (executed metadata: Native_kernel PInvokeImpl RVA0 ordinary DllImport/Cdecl; managedCaller/ContainedAdjust managed; host GetFunctionPointerForDelegate+GCHandle.Alloc/Free, no kernel P/Invoke)
- logs/generated-managed-source.log (generated C# + capability verbatim); logs/nm-faultsync.log (undefined = kolt_mixed_trace only), logs/nm-lib-faultsync.log, logs/objdump-*.log
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step47.log (67/67); logs/compat-step47.log + logs/task-start-compat-step47.log; logs/first-failed/ (runner1 host-out copy, verify1 accounting 66/67)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- SYNC-FAULT-1: IR stub/kernel + generated source link Kolt sample → generated caller P/Invoke → native kernel → generated transition stub → reverse P/Invoke generated adapter → fixture body; fault log binds same invocation=1/arg=13/pid/osTid across ENTER/THROW/CATCH. Missing-callback sentinel (-2147483648) is distinct in IR and not exercised; no host-substituted code (catch is generated, code flows adapter→stub→kernel→caller).
- SYNC-FAULT-2: order THROW→CATCH(abiError=-2147483647)→stage12→stage13→LINK5_MANAGED_CALLER_ERROR_RETURN(nativeReturned=true)→exactly one CALLER_FAILURE_OBSERVED; absence of stages 11/2/3 and success returns proves success branch skipped and 85 not delivered; post-catch native traces + exit 0/stderr empty prove no unwinding through C ABI / no crash for this controlled exception.
- SYNC-FAULT-3: HANDLE_ACQUIRED before LINK1, CALLBACK_CLEARED→HANDLE_RELEASED(releaseCount=1, beforeExit=true) after LINK5 and before RESULT in fault and both success runs; verify47 recomputes order/counts from saved logs; host IL shows GCHandle.Alloc/Free/GetFunctionPointerForDelegate.
- Compatibility: verify47.py + collect_compat47.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready47.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4.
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
===== frozen PLAN step47 boundary (verbatim) =====
# PLAN — открыть шаг 47: удержать исключение reverse callback внутри CLR-границы

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 46 закрыт (`N=46/r=1/n=1/3`), чистый HEAD `00642baf0b5dedd0f98350fd99bdc1575273cd77`. Приняты runtime-контракты `lend` и `lend mutable`, но не containment исключений. Шаг 40 подтвердил успешную синхронную цепочку с reverse P/Invoke. Статические deny-пробы и наличие ветви missing-callback не доказывают обработку исключения в реально вызванном callback.

## Результат и приёмка шага 47

**Один воспроизводимый отказный путь смешанного синхронного прототипа:** сгенерированный из Kolt native-регион вызывает managed callback, тот выбрасывает контролируемое исключение, а сгенерированная связка возвращает явный исход ошибки без unwinding через C ABI.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-SYNC-FAULT-1` — из `105-S1`, `105-S3` | Фактический Kolt-образец проходит через generated managed caller и native-регион к зарегистрированному managed callback через reverse P/Invoke. Тело callback действительно выбрасывает исключение в выбранном сценарии. | Исходник, generated IL/LLVM IR и события запуска связывают вызов из native с исполнением callback и исключением. Отсутствующий callback, отказ acquire или подставленный в хосте код ошибки не засчитываются. |
| `105-SYNC-FAULT-2` — из `105-S3`, `105-P3` | Исключение перехвачено на managed-стороне границы. Native получает предусмотренное ABI представление ошибки, не выполняет успешную ветвь, и исходный managed caller получает ровно один различимый отказ после возврата из native. Нет managed unwinding через C ABI или аварийного завершения процесса. | События исключения, передачи исхода, обработки в сгенерированном native-коде и возврата вызывающему связываются с одним вызовом. Ненулевой exit code или сообщение в логе сами по себе не доказывают containment. |
| `105-SYNC-FAULT-3` — из `105-S3` | Ресурсы, приобретённые для этого вызова, остаются действительными до последнего использования и освобождаются однократно. Если используются scoped lend или opaque rooted handle, отказ не оставляет живое заимствование или неосвобождённый handle. | События закрытия scope и освобождения наблюдаются до выхода процесса. Команды, версии, target и exit codes позволяют воспроизвести отказный путь и его cleanup. |

DO выбирает исключение fixture и представление ошибки на ABI, CHECK — доказательство. Сохранить принятый успешный путь и runtime-поведение `lend`. Этот шаг не доказывает containment для всех исключений, missing-callback или acquire-denied пути, полную eligibility-приёмку, статическое владение, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=46 → N=47` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 47 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 47 candidate at N=47/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible failure path of the isolated mixed synchronous Kolt prototype, on the accepted Step 40 success path (sample `samples/faultsync.kolt` byte-identical to the accepted Step 40 sample) and preserving accepted Step 46 lend artifacts untouched. Successor compiler `compiler/kolt_fault_native.py` generates both sides from the Kolt sample: LLVM IR native kernel (`build/faultsync.ll`, opt verify exit 0, target x86_64-pc-linux-gnu) plus generated `FaultGenerated` managed caller/adapter. The native kernel calls `SyncProbe.Adjust` only through the generated transition stub to a registered reverse-P/Invoke callback; the metadata binding to the exact `InteropProbe.SyncProbe.Adjust(int):int` declaration (blob 00010808) is inspector-derived, and tampered/no-descriptor sources are rejected (7 compiler probes exit 1 with no outputs, including Adjust nested in a return expression).
- Designed fault mechanism (judge from IR + generated source + saved trace, no reruns needed): fixture `SyncProbe.Adjust(13)` actually throws a controlled `InvalidOperationException("controlled-fault-step47")`; generated `FaultGenerated.CallbackAdapter.ContainedAdjust` catches only `InvalidOperationException` on the managed side of the reverse boundary and returns ABI sentinel -2147483647 (distinct from the stub's missing-callback sentinel -2147483648, which is not exercised or claimed); the generated stub branches on the sentinel (stage 12, no stage 11) and the generated kernel branches on it before any consuming arithmetic (stage 13, returns the sentinel, no stages 2/3, no `mid*2+5`); the generated managed caller, after the P/Invoke has returned, prints LINK5_MANAGED_CALLER_ERROR_RETURN (nativeReturned=true) and throws exactly one `FaultGenerated.MixedFaultException` carrying code -2147483647. The saved fault trace (runs/run-fault-seed13.log, exit 0, stderr empty) links one invocation end-to-end on one pid/osTid: adapter ENTER → fixture ENTER/THROW (invocation=1, arg=13, same exception type+message) → adapter CATCH (abiError=-2147483647) → native stage 12 → stage 13 → LINK5 error → exactly one CALLER_FAILURE_OBSERVED → LOADER_FAULT_RETURN (would-be success 85 explicitly notDelivered). Post-catch native traces before LINK5, plus absence of fixture/adapter returns, stages 11/2/3 and success LINK5/LOADER_RETURN, are the evidence for no success branch, no managed unwinding through the C ABI, and no crash — for this one controlled exception only.
- Cleanup (exactly once): the loader host roots the generated delegate in a `GCHandle` acquired before the call; after the last native use its `finally` first clears the native registration through the same generated setter (`SetAdjustCallback(IntPtr.Zero)`, CALLBACK_CLEARED count=1), then frees the handle (HANDLE_RELEASED releaseCount=1, beforeExit=true), all before the final RESULT line in the fault run and in both success runs. Disclosure: the runtime-created function-pointer thunk for a delegate has process lifetime per /dotnet/runtime docs; the released resource claimed here is the host's GCHandle root plus the cleared native registration, freed in that order — no broader thunk-release claim is made. Scoped lend is not used in this slice; Step 46 lend artifacts/behavior are preserved and hash-pinned, not re-exercised. Generated P/Invoke is ordinary (DllImport Cdecl + CallConvCdecl only; executed metadata: Native_kernel PInvokeImpl RVA 0; host IL has GetFunctionPointerForDelegate/GCHandle.Alloc/Free/generated managedCaller and no kernel P/Invoke). Success path preserved in the same candidate: seeds 7→49 and 1000→6007 with stages 1,10,11,2,3, RESULT=OK. Executor verification: verify47.py 67/67 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- NOT proven and not to be credited: containment for all exceptions (the generated catch is narrow — InvalidOperationException only — and other exception types are not contained by this slice), missing-callback or acquire-denied paths, full eligibility acceptance, static ownership/borrow checking, concurrent ABA, cleanup under forced GC, production ownership syntax or a production FIR ownership implementation, movable CLR storage / #34 GC claims, crossover or full 105-S2. Results are limited to this host/runtime/build (x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0), one machine, one OS thread, two identical success seeds and one fault seed per fresh process. 105-SYNC-FAULT beyond this single controlled path and #105 whole remain open.
- Freeze-log and pin-label disclosures (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step47.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `991c0c56edc4cb4f7a9d42c44a6c18be4ea6db24f7470ada523274389f831f3c` and its body binds `sha_src=123a0acb84346554a9aad3dd5ac6d47bc3a4b2283fb7ff48ca7e583be9f2f6b1` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). One packet pin is label-aliased: the frozen packet labels a pin `logs/inspector-generated.log` whose hash `6be285ad62d0af69ac4a5286b2ca06e72b3d0586b3e44aca1f7a283933ef2207` is that of the actual file `logs/metadata-inspector-generated.log`; the packet is frozen (its hash is recorded in the attested status), so this receipt resolves the alias at packaging and verifies the hash against the actual file rather than editing the candidate. The freeze/copy/packet-builder scripts are candidate pins in the packet; this receipt's own builder `make_ready47.py` is likewise post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. First-failed evidence is preserved in the candidate (runner1 host-out copy failure; verify1 66/67 verifier-accounting) and pinned in the packet.

<!-- end CHECK handoff -->
