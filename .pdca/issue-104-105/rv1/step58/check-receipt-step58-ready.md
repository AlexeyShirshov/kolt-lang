# CHECK receipt — Step 58 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=58/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-58 freeze checkpoint pair (N=58/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e7a9f8ecb800181240c12a482febfe0d88ffc80d3f0053e5657e26923f7eb183 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2777772/2777772; mtimes 2026-12-28 08:13:24 +0500 / 08:13:24 +0500.
- Git: ahead 27 (steps 31–57 local commits, not pushed); only status file modified-uncommitted; no step-58 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e7a9f8ec…23f7eb183, superseding 6ac48acf… pair.

Proceed with independent CHECK of the frozen step-58 candidate (unified containment on ONE build: a common catch converts both FormatException and InvalidOperationException into a fault outcome before returning through the C ABI; handle released exactly once; executor checks 196/196 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 58 READY (freeze pair attested by primary)

Packet kind: Step 58 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 58: ses_d456052fcffedMWmVOgt0PNMeO,
N=58/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step58-boundary.md sha256 3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281.
Boundary pair opened against: 6ac48acf17419dc5b70e1949ff83c57a829f416d7a0c14a6fa87c0b6ef7be1bd.

## Candidate identity (exact files CHECK must judge)

- observation-step58.md 0a1fec8c8dbf76bcbc5806cf16db77318769bfd4a503d9e37a2c69c65464434a
- do-report-step58.md 6ffe67eaa77d5878001ed2c48add788d1cfcc25c21a8a42818fd99a8a308cfd9
- samples/unifiedfaultsync.kolt 8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21
- samples/rejected-triple.kolt fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4
- samples/r-adjust-nested.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/r-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- samples/r-managed-adjust.kolt 90df4ae939d5b16196f295be6d04b6fcf9a92a6d8f30e299930e14a2bdb04f8b
- samples/r-stringtype.kolt c07c6a2033cc63c075e5e82d8ec4a731f1d32e311e95e55b262c372aba01f901
- samples/r-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/r-unknown-call.kolt b2137430b2765109800dc57c3fd461dfc32effd4dc0a22a6600cbb9fff8dc7d3
- compiler/kolt_unifiedfault_native.py bf76af19a88d9d20e88219395cb29ecde3d57789b3839f373c9008d0b41a458e
- transform58.py e65f9af2bfb7ecf9ca679aeec6c4ddac736f989a5ba9ab23edfa224de5995424
- bridge/bridge.c cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2
- fixture/SyncProbe.cs 2ecd1502193e800887d35c56bb780774415034b1acdb67e4fe2ec07919139f7b
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs 17fe19eff825543a2a356a757596ac5a77b7462853c2475f8ace45acaf20ca2c
- host/UnifiedFaultHost.csproj b989360173f27a3f8c91c4543a45cc3fd7ac09d031420b23d4de76f46446210f
- inspector/Program.cs 9c072f64e8afaf60d7a2b4ed6cd6cd17cfada7ff631039a154dc7fb18cf053f1
- inspector/Step58Inspector.csproj a36968f1116a6e7d7d37db9d12a389f52873cb24ad81b5f331a5ce008244687c
- build/generated/ManagedCaller.cs fa12f0af1bd77f6b4842e4a88bf9f117b26dbdd541a4d4693e9a5bbeff11084e
- build/generated/UnifiedFaultGenerated.csproj ff89b435e330d8705a5fb666b9552caaaa81a614ebf946743d9273d47aafd963
- build/unifiedfault.ll 65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4
- build/unifiedfault-capability.json 5ba058419997a7c53ad56952879b89bb85505fff8918b52934cb8ef7854c618a
- build/unifiedfault.o a8a22bc8fa959315786b57bb81ddf81ee05aa803efe59ffe1b11904387301ba4
- build/libunifiedfault.so 499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step58.py 7f4fcdee009e6bb702e88dbe2387861b88238dd5410cf2197c50f6928da5f003
- verify58.py 67a1384c45258c4b273f57fd4a1362e96aaa4ad4d5bf5d38d2f51acbb88e6857
- collect_compat58.py 9296a212f9ea7dc982bc764b96f3dd9c1d69a360da8006545f664b07c372d09a
- open_status58.py 32d861ff103f0660e6c168210fc687450cbbee901cc65315ea1945beecd367bf
- freeze_status58.py c3dd007e9af44ba26dae7fb150109af100cce00119a3d3bbc0b7c9ae9a73ea2e
- copy_checkpoint_freeze58.py e341bf3cb2355a75e937c85b637ee41d3e6c1ef9e9ba530a308c7ab6221aa7b5
- build_packet58.py 63cb62ee3f741b45b65deb5558124271db01da9c83b086869bd36952bad91437
- runs/run-registered-seed29-unified-fault-format.log 6061b346a1389e6c2279df59f5d6185726dec49ac36d20638aa792e465cc3060
- runs/run-registered-seed30-unified-fault-invalidoperation.log 45fc5da0d4f407855bac583ff67467c58afd7d2e40f95c44997c240b054dffe9
- runs/run-registered-seed7.log ffb6b99a264a63b312ccf06ea1c5355a9d7e0fa998679b54198ad5d748135715
- runs/run-registered-seed-2147483648-extreme.log 5d300b821ffa019c7835f9d1d49af3c6fc9da28b16281cb472a3789c21a873c9
- runs/run-missing-seed7.log a20001d8d5ac4ca743249de632d07c32c64260d5f7e9a773c425a9ff481c5e64
- runs/run-usage-noargs.log f7138a7a37f396f2c3b7d94b14aeafd6918d47686065d5a7670993e2660b30ba
- runs/run-usage-noseed.log fced8014bcbb17268466b141ed0d4763734f6f8f9bb45d658faf0d2afebf8704
- runs/run-usage-badmode.log 07d2e7e55a72f072621e8059ef1925a84a8e50ab525f8893dc60b036a79cb954
- runs/run-usage-badseed.log ed3acb18b7d288588012a547c420d402b72e911afceed22407804e4f72c2293f
- logs/verify-step58.log 720b87ab602ea6898f0153b42c7496b0876d49f5da0fcda158a2dadb20b13a87
- logs/compat-step58.log 34a284228eabf41f3d6f346c1e2163c068c8b10444b5a58242456213e2d4e49b
- logs/task-start-compat-step58.log 0d52a014de288d9ee9c19932108c603887b467d244d710c4abebcbae6b680fd6
- logs/unifiedfault-summary.log 819c353f098697177086803d738a0b5c10cb40b52fce1946b3e2be4e8152af8a
- logs/metadata-inspector-generated.log 3b5ec7066014eef7595620f5fe16828232066f60e9d3770f2558a4237be93198
- logs/metadata-inspector-host.log 088106ac49c1160ec085a72458243d17f1d6029cf8a4d623fbb02214a9c3ae25
- logs/il-inspector-generated.log dc82dd8ce352006624c0e040761d7092f3ccfb074ee62f8d4ed89bf58bced192
- logs/nm-unifiedfault.log 054d2f69ed2515ce143ba5f1bb1058173b91c57e1fb44c5e5c6457282a6a7440
- logs/first-pass/verify-step58-first-195of196.log 9b2108b3fb391f2b733eb07d0aeee34d961a2a9c1dc7393076ccae09ad1b4029
- logs/first-pass/unifiedfault-summary.log 819c353f098697177086803d738a0b5c10cb40b52fce1946b3e2be4e8152af8a

## Evidence index

- runs/run-registered-seed29-unified-fault-format.log (TARGET A: HANDLE_ACQUIRED -> LINK1/stage1/stage10 -> CALLBACK_ADAPTER_ENTER -> FIXTURE_ADJUST_ENTER -> FIXTURE_ADJUST_THROW System.FormatException controlled-unified-fault-step58-format invocation=1 arg=29 -> CALLBACK_ADAPTER_CATCH same type/invocation outcome=1 payload=0 -> stages12/13 -> LINK5 outcome=1 nativeReturned=true -> exactly one UnifiedFaultGenerated.MixedFaultException -> would-be 88 notDelivered -> CALLBACK_CLEARED/HANDLE_RELEASED once -> RESULT=FAULT_CONTAINED exit0 stderr empty; stdout has no InvalidOperationException)
- runs/run-registered-seed30-unified-fault-invalidoperation.log (TARGET B on the SAME build: identical chain, System.InvalidOperationException controlled-unified-fault-step58-invalidoperation invocation=1 arg=30, would-be 91 notDelivered, RESULT=FAULT_CONTAINED; stdout has no FormatException)
- logs/unifiedfault-summary.log (same_build_single_compile=true; lib/compiler/generated/fixture/ll/host-exe hashes; both target tags ok=True exit0 in one runner invocation)
- runs/run-registered-seed7.log + run-registered-seed-2147483648-extreme.log (success preserved: payload 22 / -2147483647 outcome=0 at both boundaries, traceCalls=5, handle 1/1)
- runs/run-missing-seed7.log (control only: stage14 before any call -> outcome=2 distinct from fault outcome=1, adapter/fixture 0, HANDLE_NOT_ACQUIRED)
- build/unifiedfault.ll + build/unifiedfault-capability.json (outcomeAbi 0/1/2 separate-channel; containmentRule ONE common catch (System.Exception) handler, no fixture type-name matching, before C-ABI return; exceptionTypesExercisedOnThisBuild=[System.FormatException, System.InvalidOperationException]; containmentScope supported-callback-body ordinary catchable only, fatal/other-ABI/lowering outside)
- build/generated/ManagedCaller.cs + logs/il-inspector-generated.log (adapter ONE catch (Exception ex) naming NEITHER fixture type — generated source contains zero FormatException/InvalidOperationException strings; returns Success/Fault only; caller branches only on outcomeCode; Native_kernel PinvokeImpl rva=0 ordinary Cdecl, no suppress callconv)
- logs/metadata-inspector-generated.log + logs/metadata-inspector-host.log + logs/il-inspector-host.log (host: GCHandle/GetFunctionPointerForDelegate/generated managedCaller, no Native_kernel, no catch of either fixture type)
- logs/nm-unifiedfault.log (kernel/transition/setter T; undefined only kolt_mixed_trace); logs/opt-verify-unifiedfault.log + logs/llc-unifiedfault.log exit 0
- logs/compile-probe-*.log (9 probes exit 1 no outputs) + runs/run-usage-*.log (exit 2 x4); logs/first-pass/ (runner first run clean; verify first run 195/196 verifier-phrase preserved, candidate unchanged)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step58.log (196/196 PASS); logs/compat-step58.log + logs/task-start-compat-step58.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- 105-SYNC-CONTAIN-1: sample/compiler/fixture/generated/IR + BOTH target traces link the generated native region (stage1/stage10, stub call) to actual callback entry (CALLBACK_ADAPTER_ENTER/FIXTURE_ADJUST_ENTER invocation=1) and to each thrown type (seed29 FormatException, seed30 InvalidOperationException). CHECK should confirm ONE build: single compile log, summary hashes == current lib/compiler/generated/fixture/ll/host-exe, both run argv/log lines name the same host exe with identical LD_LIBRARY_PATH, each target stdout absent the other type/message; callback pointer is the registered rooted delegate (HANDLE_ACQUIRED/CALLBACK_REGISTERED before LINK1, host IL GetFunctionPointerForDelegate + generated setter); throws are in the fixture body (fixture source, seeds 29/30); host catches neither fixture type (no host-substituted status).
- 105-SYNC-CONTAIN-2: common rule is in generated adapter source/IL + capability: ONE catch (Exception ex) handler converting to outcome=1/dummy before C-ABI return, naming no concrete exception type (generated source contains zero FormatException/InvalidOperationException occurrences — conversion cannot depend on matching the two fixture names); capability containmentRule/containmentScope state rule and limits (supported callback body ordinary catchable exceptions only; fatal process failures/other ABI paths/general CLR lowering outside scope). Trace order throw->catch->stage12->stage13->LINK5(nativeReturned=true)->exactly one caller fault in BOTH traces proves native handled the refusal (no stages 11/2/3, would-be 88/91 notDelivered) and no unwinding through the ABI (no CHECK_FAIL/Unhandled, host exit 0 with RESULT, not a crash/nonzero code alone). Two runs alone do not prove generality; judge the rule representation in compiler/generated/capability/IR.
- 105-SYNC-CONTAIN-3: handle history in both targets + success runs (acquired before LINK1, cleared+released once after LINK5 before RESULT, beforeExit=true) with opaque rooted handle (GCHandle nonzero in trace/inspector); success path preserved on the same binary/protocol (seed7 and extreme payload outcome=0 at both boundaries); reproducible argv/versions/exits in logs.
- Compatibility: verify58.py + collect_compat58.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready58.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281.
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
===== frozen PLAN step58 boundary (verbatim) =====
# PLAN — открыть шаг 58: единый containment managed-исключений в sync callback

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 57 закрыт (`N=57/r=1/n=1/3`), чистый HEAD `6fe6470f5170045f29fd5507e88dc31d06967f9d`. Шаги 47 и 57 исполнили `InvalidOperationException` и `FormatException` в разных вариантах с узкими обработчиками. Это не свидетельство единой защищённой границы. Приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield; порядки и payload шага 56 не расширяют её на `before` или `inline`.

## Результат и приёмка шага 58

**Один сгенерированный синхронный reverse-P/Invoke adapter, который преобразует обычные перехватываемые managed-исключения из тела поддерживаемого callback в `fault` до возврата через C ABI.** Нужна общая обработка на этой границе, а не ещё одна сборка с заменённым типом `catch`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-SYNC-CONTAIN-1` — из `105-S1`, `105-S3` | На **одной сборке** смешанного прототипа из фактического Kolt-исходника реально исполняются оба отказа: `InvalidOperationException` и `FormatException` из зарегистрированного managed callback. В обоих случаях вызов приходит из сгенерированного native-региона. | Исходники, generated IL/LLVM IR/stubs и события запуска связывают вход в реальный callback, выброшенный тип и тот же adapter. Две специализированные сборки или подставленный в хосте статус не засчитываются. |
| `105-SYNC-CONTAIN-2` — из `105-S3` | Для обычных перехватываемых исключений, вышедших из тела поддерживаемого callback, правило преобразования в `fault` не зависит от совпадения с двумя именами fixture-типов. В проверенных запусках native получает отдельный исход ошибки, не `Int` payload; managed caller получает один отказ после штатного native return. Нет managed unwinding через ABI или успешного результата на отказном пути. | Артефакт границы показывает область действия правила; трассы связывают исключение, ABI-исход и обработку вызывающим. Два прогона сами по себе не доказывают общность правила, а ненулевой exit code не доказывает containment. |
| `105-SYNC-CONTAIN-3` — из `105-S3` | Ресурсы, приобретённые в каждом проверенном вызове, действительны до последнего использования и освобождаются однократно. Сохранены успешный вызов и разделение исхода и payload. | События владения и освобождения видны до выхода процесса. Рецепт фиксирует команды, версии, target и exit codes; успешный контроль отличает containment от отключения callback. |

DO выбирает реализацию границы, CHECK — доказательство. Область проверки — **тело поддерживаемого синхронного callback**, не фатальные отказы процесса, другие ABI-пути или общий CLR exception lowering. Не засчитывать новые async-отказы, конкурентное освобождение, ABA, forced-GC cleanup или статическое владение. Все исходные требования сохраняются; **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=57 → N=58` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 58 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 58 candidate at N=58/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): successor of the accepted Step 52 separate outcome/data channel (outcome codes 0/1/2 and payload out-parameters on both boundaries, never compared), with unified synchronous-callback containment in the mixed Kolt chain. The Kolt sample (`samples/unifiedfaultsync.kolt`, sha256 `8acf1741…dea7d21`) and bridge are byte-identical to accepted Steps 52/57; the compiler is the Step 58 successor confined to the unified containment handler/scope plus step58/unifiedfault renames (predecessor compiler/observation pinned unchanged in verify58).
- SYNC-CONTAIN-1 evidence (judge from saved target traces/sources/IR, no reruns needed): generated native region (stage 1 kernel-enter, stage 10 transition-enter) actually enters the registered managed callback through reverse P/Invoke — `CALLBACK_ADAPTER_ENTER invocation=1 arg=<seed>` then `FIXTURE_ADJUST_ENTER invocation=1 arg=<seed>` on the same pid/osTid, with the rooted handle acquired and the callback pointer registered before LINK1 (host IL: `GCHandle.Alloc`/`GetFunctionPointerForDelegate`, no kernel P/Invoke in host). On ONE build (single compile log; summary `same_build_single_compile=true` with lib/compiler/generated/fixture/ll/host-exe hashes re-verified by verify58 against current artifacts; both run argv lines name the same host exe with identical LD_LIBRARY_PATH) seed 29 fixture body throws `System.FormatException` (`controlled-unified-fault-step58-format`, would-be 88) and seed 30 throws `System.InvalidOperationException` (`controlled-unified-fault-step58-invalidoperation`, would-be 91); each target stdout contains neither the other type nor the other message (verify58 checks literally), adapter/fixture invocations are 1 (not the missing path), and no status is substituted by the host (host has no catch of either fixture type).
- SYNC-CONTAIN-2 evidence: the generated adapter (`CallbackAdapter.ContainedAdjust`, generated source + IL catch region) has ONE common handler `catch (Exception ex)` on the managed side converting any ordinary catchable escape from the supported callback body to fault outcome `1` with dummy payload `0` BEFORE returning through the C ABI — and it names no concrete exception type: generated `ManagedCaller.cs` contains zero `FormatException`/`InvalidOperationException` occurrences (verify58 checks), so the conversion cannot depend on matching the two fixture type names; two runs alone do not prove generality, judge the rule representation (compiler/generated/capability/IR). Capability `outcomeAbi.containmentRule`/`exceptionTypesExercisedOnThisBuild`/`containmentScope` states the rule and its limits (supported synchronous callback body ordinary catchable exceptions only; fatal process failures, other ABI paths and general CLR exception lowering outside scope, not exercised). Native handles the refusal by code only (stage 12 `transition-fault-detected`, stage 13 `kernel-fault-return`, stored code 1/dummy payload; no stages 11/2/3, would-be successes 88/91 `notDelivered=true`), and the managed caller receives exactly one error outcome after the native return in each case (`LINK5_MANAGED_CALLER_ERROR_RETURN outcome=1 nativeReturned=true`, exactly one `UnifiedFaultGenerated.MixedFaultException`, `afterNativeReturn=true`). Trace order throw→catch→native stages→LINK5 with no `CHECK_FAIL`/`Unhandled exception`, host exit 0 `RESULT=FAULT_CONTAINED`, proves no unwinding through the C ABI and no process crash (not a nonzero exit code alone).
- SYNC-CONTAIN-3 evidence: the opaque rooted delegate handle is acquired before each synchronous call and the native registration is cleared then the handle freed exactly once after LINK5 and before the final RESULT/process exit (`HANDLE_ACQUIRED count=1` → `CALLBACK_CLEARED count=1` → `HANDLE_RELEASED releaseCount=1 beforeExit=true`), in both targets and both success runs. Successful path preserved on the same binary/protocol: seed 7 → payload 22 outcome=0 and seed -2147483648 → payload -2147483647 outcome=0 at both boundaries (traceCalls=5). Missing control seed 7 → outcome=2 via stub stage 14 before any call (no adapter/fixture body, `HANDLE_NOT_ACQUIRED`), distinct on the separate channel from fault outcome=1.
- NOT proven and not to be credited: fatal process failures (outside stated scope); other ABI paths or general CLR exception lowering; async failure paths; concurrent release/ABA; cleanup under forced-GC overlap; static ownership/borrow guarantees; exhaustive Int enumeration or exhaustive CLR exception-type enumeration (common-rule generality rests on the handler representation in compiler/generated/capability plus the two exercised types on one build; channel separation rests on the Step 52 representation in contract/IR/IL plus the exercised runs). Results are limited to the exercised scenario and environment (Step 52 identity-kernel successor chain, single thread/process, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify58.py 196/196 PASS exit 0 over saved artifacts (runner first run clean failures=[]; verify first run 195/196 was a verifier phrase-vs-docstring-line-wrap bug only, candidate unchanged, preserved under `logs/first-pass/`; verifier whitespace-normalization fix only, rerun clean); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step58.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `5273f2e3fa73e8a466d412b606f19b5e85a57e0c74235960417bd75bc51f6920` and its body binds `sha_src=e7a9f8ecb800181240c12a482febfe0d88ffc80d3f0053e5657e26923f7eb183` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). `freeze_status58.py` (sha256 `c3dd007e9af44ba26dae7fb150109af100cce00119a3d3bbc0b7c9ae9a73ea2e`) and `copy_checkpoint_freeze58.py` (sha256 `e341bf3cb2355a75e937c85b637ee41d3e6c1ef9e9ba530a308c7ab6221aa7b5`) ARE packet pins (authored before the packet builder ran) and their hashes are re-verified live at packaging via the pin loop. This receipt's own builder `make_ready58.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging.

<!-- end CHECK handoff -->
