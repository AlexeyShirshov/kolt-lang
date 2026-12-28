# CHECK receipt — Step 52 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=52/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-52 freeze checkpoint pair (N=52/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2470292/2470292; mtimes 2026-12-28 06:48:04 +0500 / 06:48:04 +0500.
- Git: ahead 21 (steps 31–51 local commits, not pushed); only status file modified-uncommitted; no step-52 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4a6a988e…805ae1b7, superseding ab6a0655… pair.

Proceed with independent CHECK of the frozen step-52 candidate (two-channel outcome ABI: successful -2147483647 and -2147483648 pass as payload data on BOTH boundaries, while fault and missing-callback on the same protocol yield distinguishable refusals without unwinding; executor checks 174/174 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 52 READY (freeze pair attested by primary)

Packet kind: Step 52 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 52: ses_d45af9554fferSYfsYNFVkWvcI,
N=52/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step52-boundary.md sha256 0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16.
Boundary pair opened against: ab6a065526311bfe0130f5ba88750e291fa2f85017ef0bf144c0a8966b090989.

## Candidate identity (exact files CHECK must judge)

- observation-step52.md 2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044
- do-report-step52.md 2cd30952340becb4962c3afe3b0a327b76c15dc6d50d7fb8dc7834e6d02549c4
- samples/outcomesync.kolt 8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21
- samples/rejected-triple.kolt fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4
- samples/r-adjust-nested.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/r-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- samples/r-managed-adjust.kolt 90df4ae939d5b16196f295be6d04b6fcf9a92a6d8f30e299930e14a2bdb04f8b
- samples/r-stringtype.kolt c07c6a2033cc63c075e5e82d8ec4a731f1d32e311e95e55b262c372aba01f901
- samples/r-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/r-unknown-call.kolt b2137430b2765109800dc57c3fd461dfc32effd4dc0a22a6600cbb9fff8dc7d3
- compiler/kolt_outcome_native.py ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d
- splice_compiler52.py cc846a9b02f049ebdb953a5410290f24ac15bca123b6f9791654f4763ef82d61
- emit_ir52.txt 0287c8762e38b1772617e57b995e65c60ad276c6f8ffa44c247cf12c64af805c
- emit_managed52.txt 52ea4c29b045b5cd967ca2edcf05a8fa0a4ab092fc4844dae7b1efb2133813a8
- bridge/bridge.c cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2
- fixture/SyncProbe.cs 013d68e838e89a0450a8feac8a7fa1ee39f8f85ca45370a6c4e56e65d546d8eb
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs c5999c43ad6a8927a74bad91f7aba4b954d08673890e06ec3237546f18307064
- host/OutcomeHost.csproj 47df16756195ff20ae3a37295328f0607cce7a4c5c65d2bf92abef61caa3ea78
- inspector/Program.cs 0d86dc60cba2830294a9838a75c4334f5ff391191f0f27ee3f97cfed3f993c9d
- inspector/Step52Inspector.csproj b438921bcd0b8bf7ddd3a0fa45df95cae5e02b23e6704a36f325dc0857cb4797
- build/generated/ManagedCaller.cs 0e204118db74f1fe06bbfaf5b818d5ffe16baf8dd68453a98dcccbb34da9573a
- build/generated/OutcomeGenerated.csproj 250186d29254dd244a2ca3e5b39f7e44617aa2226db42c38d217772b83ee1c25
- build/outcome.ll 4e3e4a643423ef4dbdd177c5d9be546eb739c7cfcfc49f38e965b305741fe8ed
- build/outcome-capability.json 348b47370ff84a656cd2d7c6a5a2fefff094c32b6ed24b2a95cf8252f1e8ab26
- build/outcome.o 5450f8956d96058b712230e98e907722ad93ee7949bd16c676f6ab44d86de197
- build/liboutcome.so 6c0623828b2edfc672f87efea64d3a3ca54e284df499fdfe744c29e5cc4f7309
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step52.py c7cc9a372d910d8c5630c82a7429a4f8fad7fa0a39abfe4423dae704e618e344
- make_run52.py 309a24ff7da0c73cb1109e0cdb5cf7ae7ec82dcedc4e11a0c9ae58059fa52d57
- check_success52.txt 5f93dd19080dbdd27ba8a14be0f4df9d5ed46529e89689a6c8d0cbaa84a23d83
- check_fault52.txt 7eb738d9d9f37368511ef55f938b58900a9f5e7b90b7ce1973b29f77ca5eda0a
- check_missing52.txt 847d87e897821d7851b21f60acdea944099676ee55b9cd6363e3be78fda3b4ac
- runs52.txt 9ae705ddaaf54c81a8dedbd9330f360392d2af4ad6818eb878a50c0c37550499
- verify52.py 26369bf6a27ffa4ed8b048396f70e0469580bfe401805150e7726fbd6839dc10
- collect_compat52.py 51a991cc9e9884eb96de1980be10b6626779a514da5c489c6f0523e82157eb8c
- open_status52.py a5fd112bc2b45fdc71e4622641293c057a747feffc144fa3296daecd36dd08de
- freeze_status52.py 51763351c428bdd9cffc8faa281527ba03cab33021a79fab15bbbf5fec1ef15e
- copy_checkpoint_freeze52.py 1722f23be284c5f0c2c23cbd54979d445c10d3bb892e17b7c1de8ffda1305752
- build_packet52.py de774527bce900c88226c4c165f6beee29d31880f31af4dfce8105db603ea495
- runs/run-registered-seed7.log a1e47765d171e7b9736cb0a49dc902a289c69a9a0b87d144029a5967ec582f4e
- runs/run-registered-seed-2147483648-extreme.log 673c89af40537c4902605db55114f030da8b07b70cb16e9794883f2137f2e821
- runs/run-registered-seed-715827883-extreme.log e790f640b5fc040f9b2f4671e155a761917b04d0cc3de274de02d0f70c922ab2
- runs/run-registered-seed13-fault.log 6454750d8fbfe7980bf6d76868c3d7f570a940716c07553ff48c7ff746d75de9
- runs/run-missing-seed7.log e4a4a971c5bf20a239eda16451fde2035871ed814b2b37dc416c4f38f3951c69
- runs/run-missing-seed-715827883.log 31758c479fa658c932deab25bd1d898400b6b198edeb4f542c70f39f9caf177a
- runs/run-usage-noargs.log b0c16239684b029a5364f8e329d6c07f34bcb273babdd4360eae4ff65a65d655
- runs/run-usage-noseed.log 3eacac216aa0ddb81a30713c26f658df54a31eb37acd7a07e01785f9eafdac7a
- runs/run-usage-badmode.log 22746ff9175f2947c844372e6aed4c123609c525d2fceb2fe06bece62e8d35e7
- runs/run-usage-badseed.log e43bcad10309d2451ae25af1e9f0788c1589918fd5fd16d938a81f02038c83a9
- logs/verify-step52.log a9d231ecce03ff1496a6a70fed080f0b7a0cac9e5f8a021ade3b11c191919a01
- logs/compat-step52.log 525eaaa88f6df85f98c6a5b2d4dc562458a55618281eb05e53e33bf141f05a24
- logs/task-start-compat-step52.log 0e49dd42e212f0a7d80803d245bf1d5ff3c8684d072e95f1bae58b98a2c84a5c
- logs/outcome-summary.log b46e6e7827c5851325a8ab9a3ce9bc66660f27d36704ab0d47545a61afff1581
- logs/metadata-inspector-generated.log 1f42c87dd84cf0ba0e721a37942abbb9eff7378641a38b0993aff89eaefa8edd
- logs/metadata-inspector-host.log b24188f93da927767899b7cde23ed3249d14b8a63ef60ec4b739b90b36fe9887
- logs/il-inspector-generated.log d83213e7a629d554646881758f112de70d1ea28a0743e68c03d7cfeeb6c26ba2
- logs/il-inspector-host.log da27644d34855790d276cfe0161bb09d2294e91efe0a4c344237351b024799bf
- logs/nm-outcome.log e2bc1514866e173cb5bdf0c6969a90233609b2ef05bbff86ca4d5dbe01abd973
- logs/first-failed/verify1.log faa55e0de780fe0af5f6cf3c8d10d16d52aec4d2689caee78417b4a579ceb225

## Evidence index

- runs/run-registered-seed-2147483648-extreme.log + run-registered-seed-715827883-extreme.log (each: FIXTURE_ADJUST_RETURN payload=former sentinel -> CALLBACK_ADAPTER_RETURN outcome=0 payload=same -> stub stage11 value=same -> stages 2/3 -> LINK5_MANAGED_CALLER_RETURN outcome=0 payload=same -> LOADER_RETURN payload=same -> RESULT=OK outcome=0; one pid/osTid/invocation per run; both boundaries delivered the extreme as data) + run-registered-seed7.log ordinary control (payload 22)
- runs/run-registered-seed13-fault.log (FIXTURE_ADJUST_THROW controlled InvalidOperationException -> CALLBACK_ADAPTER_CATCH outcome=1 payload=0 -> stages 12/13 -> LINK5 outcome=1 nativeReturned=true -> exactly one MixedFaultException; would-be 40 notDelivered; no stages 11/2/3; handle released once after LINK5 before RESULT)
- runs/run-missing-seed7.log + run-missing-seed-715827883.log (CALLBACK_NOT_REGISTERED -> LINK1/stage1/stage10 -> stage14 -> stage15 outcome=2 -> LINK5 outcome=2 nativeReturned=true -> exactly one MixedMissingCallbackException; adapter/fixture invocations 0; would-be 22 / -2147483648 notDelivered; HANDLE_NOT_ACQUIRED once; discriminating pair vs registered extreme run on same would-be -2147483648)
- build/outcome.ll + build/outcome-capability.json (outcomeAbi 0/1/2 separate-channel; stub null-check before call returns 2; call.cb branches on code==0 only; kernel void(i32, code_out*, payload_out*) branches code==2 then code==0 storing codes 2/propagated/0; no -2147483647/-2147483648 literals or payload icmp in IR)
- build/generated/ManagedCaller.cs + logs/il-inspector-generated.log (AbiOutcome 0/1/2; delegate (int,out int)->int; adapter returns Success/Fault only, payload=Body result or dummy 0; caller branches only on outcomeCode, missing before fault, success returns payload; no outcomePayload comparisons and no sentinel literals in generated source; Native_kernel PinvokeImpl rva=0 ordinary Cdecl, no suppress callconv)
- logs/metadata-inspector-generated.log + logs/metadata-inspector-host.log + logs/il-inspector-host.log (host: GCHandle/GetFunctionPointerForDelegate/generated managedCaller calls, no Native_kernel, no EntryPoint=kernel)
- logs/nm-outcome.log (kernel/transition/setter T; undefined only kolt_mixed_trace); logs/opt-verify-outcome.log + logs/llc-outcome.log exit 0
- logs/compile-probe-*.log (9 probes exit 1 no outputs) + runs/run-usage-*.log (exit 2 x4); logs/generated-source.log; logs/first-failed/ (runner1/runner2/verify1 preserved failures)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step52.log (174/174 PASS); logs/compat-step52.log + logs/task-start-compat-step52.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ABI-OUTCOME-1: contract is in capability outcomeAbi + IR + generated source/IL: outcome code (0/1/2) and payload travel in separate channels on BOTH boundaries (callback returns code + out payload; kernel void with code_out/payload_out stores); every branch (stub call.cb, kernel missing/checkfault, generated caller) compares only the code variable (IR icmp on %code/kernel code, C# outcomeCode ==/!=), never %payload/outcomePayload; IR and generated source contain no -2147483647/-2147483648 at all, so no payload value is treated specially or excluded. CHECK should confirm no payload comparison exists in IR/generated/IL and that the code domain produced is exactly {0,1,2} (adapter {0,1}, stub adds 2, kernel propagates/stores 0).
- ABI-OUTCOME-2: two fresh registered runs deliver former sentinels as data at both boundaries with full linkage: seed -2147483648 -> payload -2147483647 (fixture return -> adapter outcome0/payload -> stub stage11 -> kernel stages2/3 -> LINK5 outcome0/payload -> loader payload, same pid/osTid/invocation) and seed -715827883 -> payload -2147483648 identically; ordinary seed7 -> 22 shows the chain computes (fixture *3+1 wrap) rather than echoing the seed. Prior seeds are not relied on (all runs are this candidate's).
- ABI-OUTCOME-3: same protocol controls: fault seed13 (real InvalidOperationException from fixture body, caught only inside generated adapter -> outcome1, stages12/13, exactly one generated fault exception after native return, would-be 40 not delivered, no success stages) and missing seeds 7/-715827883 (no delegate/handle/setter, stub stage14 before any call -> outcome2, exactly one generated missing exception, adapter/fixture invocations 0, would-be values not delivered); discriminating pair on would-be -2147483648 (outcome0 delivered vs outcome2 refused); trace order catch->native stages->LINK5 proves no unwinding through C ABI; registered handle acquired before call and released exactly once after LINK5 before RESULT, missing handle never acquired/released.
- Compatibility: verify52.py + collect_compat52.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready52.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16.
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
===== frozen PLAN step52 boundary (verbatim) =====
# PLAN — открыть шаг 52: отделить исход синхронного ABI-вызова от значения `Int`

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 51 закрыт (`N=51/r=1/n=1/3`), чистый HEAD `6cadaabeaa2047fdda4be02d4378d018bb59565a`. Он подтвердил отказ обычного `sharedCaller` при активном mutable borrow, но не глобальную уникальность `-21`. Шаги 47 и 49 исполнили callback-fault и missing-callback; они не доказали, что числовые sentinel не совпадут с успешным `Int`.

## Результат и приёмка шага 52

**Одна однозначная граница результатов для смешанного синхронного вызова из Kolt:** успех с произвольной полезной нагрузкой `Int` различим от callback-fault и missing-callback. Область шага — reverse callback и итоговый возврат из native-региона в managed caller. ABI отказа `lend` с `-21` в этот срез не входит.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-ABI-OUTCOME-1` — из `105-P3`, `105-S1`, `105-S3` | На обеих проверяемых границах success, callback-fault и missing-callback различаются **независимо от численного значения успешного `Int`**. Нельзя исключить прежние sentinel из допустимых успешных результатов, чтобы скрыть неоднозначность. | Контракт ABI и сгенерированные IL, LLVM IR и stubs показывают, на чём основано различение исходов. Это отличает свойство представления во всём диапазоне `Int` от отсутствия коллизии в нескольких запусках. |
| `105-ABI-OUTCOME-2` — из `105-S1`, `105-S3` | В реальных запусках Kolt-прототипа успешные `-2147483647` и `-2147483648` проходят как данные и при возврате из managed callback в native, и при итоговой доставке из native в managed caller. Для двух границ допустимы разные контрольные вызовы. | Зафиксированные при исполнении исход, payload и значение у получателя отличают доставленный успешный `Int` от ложного отказа или заготовленного результата хоста. Прежние seeds не считаются доказательством этих случаев. |
| `105-ABI-OUTCOME-3` — из `105-S1`, `105-S3` | На том же протоколе реально исполненные контролируемый `InvalidOperationException` и отсутствие зарегистрированного callback дают два соответствующих отказа, не успешный `Int`. Нет managed unwinding через C ABI; фактически приобретённые ресурсы освобождаются однократно. | Трассы связывают причину отказа, исход на ABI, результат у вызывающего и cleanup до выхода процесса. Команды, версии, target и exit codes позволяют воспроизвести проверенные случаи. |

DO выбирает представление исходов и способы получить контрольные значения; CHECK — доказательство. Не требуется перебор всего `Int`: свойство разделения следует из действующего контракта и сгенерированных границ, а запуски проверяют прежние конфликтные значения. Приёмка не распространяется на `-21` в lend ABI, другие типы исключений, async retired-token paths, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: изменение только внутри изолированного прототипа; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=51 → N=52` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 52 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 52 candidate at N=52/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one unambiguous outcome boundary for the mixed synchronous Kolt call — success with an arbitrary Int payload is distinguishable from callback-fault and missing-callback independently of the successful numeric value, on both checked boundaries (reverse callback into native, final native return into the managed caller). The sample `samples/outcomesync.kolt` is the identity-kernel variant of the accepted Step 40/49 sample (`@native kernel { val mid = SyncProbe.Adjust(seed); return mid }`, `@managed managedCaller { return kernel(seed) }`); the adapter-route shape, eligibility rule 105-S4, parser and metadata binding are unchanged from Step 49 in successor compiler `compiler/kolt_outcome_native.py`. Step 52 scope is the reverse callback and final return only; the lend -21 ABI is not redefined in this slice.
- ABI-OUTCOME-1 evidence (judge from contract/IR/generated source/IL + saved traces): outcome code (0=success/1=callback-fault/2=missing-callback) and Int payload travel in SEPARATE channels on both boundaries — the callback delegate returns the code and writes payload via `out int`, the generated stub returns code 2 itself before any call on a null pointer, the kernel is `void(seed, code_out*, payload_out*)` storing code+payload, and the generated caller branches only on `outcomeCode`. IR shows the stub branching on `code == 0`, the kernel comparing its code with 2 (missing) then 0 (success) and storing 2/propagated/0, and the generated caller checking missing before fault before success; neither IR nor generated C# contains -2147483647/-2147483648 literals, and no comparison applies to the payload — so every Int in the full range is a permitted successful payload and former sentinel values are not excluded to hide ambiguity. Discrimination follows from this representation, not from exercised values; exhaustive Int enumeration is not claimed or required.
- ABI-OUTCOME-2 evidence: in fresh-process real runs of this candidate, successful -2147483647 (seed -2147483648, fixture `*3+1` wrap) and successful -2147483648 (seed -715827883) each pass as data at BOTH boundaries with full same-call linkage — `FIXTURE_ADJUST_RETURN` payload -> `CALLBACK_ADAPTER_RETURN outcome=0 payload` -> stub stage 11 value -> kernel stages 2/3 -> `LINK5_MANAGED_CALLER_RETURN outcome=0 payload` -> `LOADER_RETURN payload` (single pid/osTid, invocation=1) — distinguishing delivered success payloads from false refusals and from any host-canned value (the value is computed by the fixture body and traced independently at adapter, stub, kernel, generated caller and loader; ordinary seed 7 -> 22 shows the chain computes rather than echoing the seed). Prior step seeds are not relied on.
- ABI-OUTCOME-3 evidence: on the same outcome protocol, registered seed 13 executes a real controlled `InvalidOperationException` from the fixture body, caught only inside the generated adapter on the managed side (outcome 1, dummy payload 0, stub/kernel stages 12/13, exactly one `MixedFaultException` thrown by the generated caller after the native call normally returned, would-be 40 not delivered, no success stages) and the unregistered-callback control (host creates no delegate/handle and calls no setter yet still invokes the generated caller; stub stage 14 before any call, outcome 2, exactly one `MixedMissingCallbackException`, adapter/fixture invocations 0, would-be 22 and -2147483648 not delivered) produce the two corresponding refusals, not a successful Int. The discriminating pair — the same would-be -2147483648 delivered with outcome 0 when registered and refused with outcome 2 when missing — shows discrimination is by code channel, not value. There is no managed unwinding through the C ABI (the exception never leaves the managed adapter; only the i32 code and out-payload cross, and both refusals are thrown after `nativeReturned=true` in trace order); actually acquired resources are released exactly once (registered handle acquired before the call, registration cleared then freed once after LINK5 before RESULT; missing mode acquires nothing and releases nothing).
- NOT proven and not to be credited: lend `-21` discrimination (outside this slice; Step 51 did not establish whole-Int -21 uniqueness); containment of exception types other than the controlled `InvalidOperationException` (narrow catch only); async retired-token paths; concurrent ABA; cleanup under forced GC; static ownership guarantees; exhaustive enumeration of every Int (representation property is shown in contract/IR/IL, runs exercise the former conflicting values). Results are limited to the exercised scenario and environment (identity-kernel sample, one bound adapter, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify52.py 174/174 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step52.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `a0592e1b1b433a578dd43886149bef02e752e8508ad3be76d0947a1d205e451c` and its body binds `sha_src=4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 52 packet has no MISSING pin: `freeze_status52.py` and `copy_checkpoint_freeze52.py` existed before the packet builder ran and their packet pins are verified live below as part of all packet pins. This receipt's own builder `make_ready52.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Failed runs preserved: runner1 (inspector csproj name in runner), runner2 (LLVM typed-pointer in emitted IR), verify1 (173/174, verifier-only global-search bug) — all under `logs/first-failed/`, disclosed in the observation.

<!-- end CHECK handoff -->
