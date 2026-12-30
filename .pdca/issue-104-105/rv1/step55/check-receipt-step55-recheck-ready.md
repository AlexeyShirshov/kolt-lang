# CHECK receipt — Step 55 evidence round 1 READY (freeze pair attested by primary)
READY for independent recheck CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=55/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-55 evidence-round-1 checkpoint pair (N=55/r=1/n=1/3; candidate unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb (identical on both copies, primary-computed)
- cmp exit 0; sizes 2629989/2629989; mtimes 2026-12-28 07:36:03 +0500 / 07:36:03 +0500.
- Git: ahead 24 (steps 31–54 local commits, not pushed); only status file modified-uncommitted; no step-55 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to a140b794…f0d0fecb, superseding 87b9dc9d… pair.

Proceed with recheck of step 55 (evidence round): only before/inline preservation runs were performed on the unchanged candidate — on the new ABI both orderings delivered successful payload 42 with exactly one claim/resume and exactly-once cleanup; the target extreme-value runs were NOT repeated. No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 55 evidence round 1 READY (freeze pair attested by primary)

Packet kind: Step 55 evidence round 1, READY recheck receipt (freeze pair attested by primary; dispatch independent recheck CHECK from this receipt). Sole writer Step 55: ses_d45898d3effe9Bap7it3sXWw2z,
N=55/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step55-boundary.md sha256 d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90.
Round-1 basis: check-report-step55-r1.md sha256 9ad69f435a631b869abba0b16faea4acdebea9bbe5e5fc396c77fe8b5cd1c6fc
(CHECK `not accepted` at n=1/3, evidence-only route `CHECK → DO` round 1:
105-ASYNC-OUTCOME-1..3 met; PLAN preservation of accepted `before`/`inline`
handoff variants unverified; candidate/library/counters unchanged by this round).
Original freeze pair opened against: 87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e.
Original pending packet pins were re-verified live by this builder (43 pins).

## Candidate + round-1 identity (exact files CHECK must judge)

- observation-step55.md 5a40eea03cbc9b39ed5c148b10e7953b209ab718128e16c64928a55b8802be9d
- do-report-step55.md 5253bd648680862e4ee1e012620d46e8170424fa1b581e18c9831eb352efad6e
- samples/migrationawait.kolt 40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
- compiler/kolt_async_outcome.py 4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf
- bridge/bridge.c b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383
- host/Program.cs fce6d23cd07a1dff8809d6bc1be60cd0b4ba4cacfd4ce2825fefa0feb074d7e4
- host-cancel/CancelHost.csproj 37962d2aa021d3be0980cfa60add851d82b9283a1c3977ad0c992131db4de009
- host-completed/MigrationCompletedHost.csproj c667efea670abb7630473b1168306a83687c924a8973bfd69f89c825d0e6bc94
- inspector/Program.cs 8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
- inspector/Step55Inspector.csproj 50ac16c79c80997121abbffeb31f0755ee759be8e2f27c6b9bd029bbca12a245
- fixture-pending/Reader.cs 534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
- fixture-cancel/Reader.cs c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5
- fixture-completed/Reader.cs 7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
- build/migrationawait.ll eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57
- build/migrationawait-lowered.ll 7b5ef7113de5471844653f6ecbc650ff777bbe2c0cbd80ba4866199ba579d1d5
- build/async-capability.json e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
- build/migrationawait.o cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5
- build/libasyncoutcome.so c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a
- run_step55.py 4b27db3bdd81cc925a645c6f471f32d8cfa7d6f7531e06b52aa7b5ec1384789d
- verify55.py e15d8f2921cf5153c0b9c6fd688e78dde438550543900fa55320cdaff3b5ff3b
- collect_compat55.py 559af26afe8b4ca39bada0907a62bc8c7df0bd6a477e3a06f37579e9c5d63a7d
- open_status55.py cd37bc665631f8c00c4b53771f48e1a4b526e1c16b48274fe4ca5fbb669462ff
- transform55.py a43ae9617c91147f7faf12ad493d9fbcb9bc2e391682a477efdd94e50e936e9e
- fix_first_attempt55.py d8463f7f61180ae8c89a40d8ccd60446998adc261623bfaad41351daaf251033
- fix_runner_order55.py c7258dbc507788d33e794a3665ca3ebe8a84d8d2656692b4b3b6bec966bc8c3b
- freeze_status55.py 4d22f54eb8f98979cc749284f6fb133ea3fe57ccd60c1f83e942709f9e22fb3d
- copy_checkpoint_freeze55.py d89302afddf5c061711b54a7e66c16b361bafdbaed03585a3b4d95249ecc1558
- build_packet55.py c1841ca221256c78e761932af7689ca816417bfa3d49bebfa4c8c1ed65327569
- logs/run-outcome-minus2147483647.log 61838222d38ee1baaedc12697a8d4f874c87d04c995f57674733828afcf499c4
- logs/run-outcome-minus2147483648.log 4051f40709053d956881fa29699d39b943fb96a92277f8e36998447fd764d8e5
- logs/run-after-seed7.log 2a4166de001350f61860314a543a0fd7637242a428b627d145ba88d793752e73
- logs/run-fastcompleted-001.log 954ed0eaf54a7aa49f7e9588b6e910e8ca7fd19114d82a32ab50ea5885530d37
- logs/run-fault-seed7.log 6bed203a127dae67c90eeb82604a50b8221d817ae7dab87b2ddb5a951e247953
- logs/run-cancel-seed7.log cc7c34bdbbfebac66d1d4a65c71562d3fac0bfdbe6e90eeea6bd71c1edf34c74
- logs/run-obtain-001.log 7e76c97e007d1bac160320e50213135e091a6ab8a2b6d76b0db6a9ceaf036791
- logs/verify-step55.log 1f066d87c528038e14c0b2362204c51820c68a19c4934931325e8251b1118c29
- logs/compat-step55.log 68c40e623b8ca3203feac580ebcc96e4f3c4fb821d471e5aa8a5c9a67fd1eedd
- logs/task-start-compat-step55.log d1670ab3147bd1c48602ddb76c184c438765ddddea10744e1781c8604645ca8f
- logs/predecessor-pins.log 8047825dd75cde3ebed90b667b769104df3bcb480f7d24bb9e3a6bd83a92ffa7
- logs/metadata-blob-compare.log 8c68c20334dc5b2607e869434129a0b6639b645a2a1f69537e2a54cff8c84668
- logs/unsupported-summary.log 0c1f470d325142df8dfc28ee74184628a6194e69e8bf934534b9fb752b96f086
- logs/first-failed/build-host-cancel.log 2b107e78efc04f6af8173334d2bc2cfed0329be98552882dc5bfc9c955e25208
- logs/first-failed-runner-order/run-outcome-minus2147483647.log 535aeeba7a37652a1c44aabb19b42f1fdc7ba742f2cf6de7b17e59ad07f66c22
- check-report-step55-r1.md 9ad69f435a631b869abba0b16faea4acdebea9bbe5e5fc396c77fe8b5cd1c6fc
- do-report-step55.md 5253bd648680862e4ee1e012620d46e8170424fa1b581e18c9831eb352efad6e
- evidence-round1-step55.md d8030c808916be8bc86158eaf4794abd7375f0e67480f0998d9e7c811d932421
- n1-snapshots/manifest.log 4faf2c671a2a6d7b8b60a5ee5e5500170d04aac29666fdc1c389ffafe2de9685
- n1-snapshots/status-n1-frozen.md 87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e
- n1-snapshots/do-report-step55-n1.md b4ce1fd36a57b5bf4be080a36dfb8076875c923dd42bb61f83facf3339db789a
- evidence-round1/host-handoff/Program.cs bd6249c48fc800cf126f31c1a07fe01b81ea65ff86ce576546a780c7c3558caa
- evidence-round1/transform_round1_55.py e175831dd51709654d04f58c332280aac5e6d51e7d796d8c83d0c1fd3863845e
- evidence-round1/fix_round1_first_attempt.py b396870f423823d39e29a305c6f664eea5424376c4bdd975bd703627d1cd4d8b
- evidence-round1/fix_round1_first_attempt2.py f1222caf7094187545b820be36e8ce95bc2ccaca40e5d621c77447facaacb016
- evidence-round1/run_round1_55.py 7200011876763b14c4cce2bc7b9bc2e129cee2e6f390c88e534998dbffd078b4
- evidence-round1/verify_round1_55.py b7d260234a6cfbd5eb1d4bb39a2efa99367327c6eb9c068e0bcddaefe33afbaf
- evidence-round1/fixture-pending/Reader.cs 534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
- evidence-round1/fixture-inline/Reader.cs f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27
- evidence-round1/host-before/HandoffBeforeHost.csproj 98e04cea177a8625b13626fac1541c4f78a02944bd5b2332553f38a232c0260c
- evidence-round1/host-inline/HandoffInlineHost.csproj b673a33e7d2fb93704f6652ec8ac94e66fe2758434a50cdf6e2e9fc272c09f96
- evidence-round1/logs/run-step55-handoff-before-preservation.log 147f432c34a0b44f26213560a41a038edf7d30f836dfb64b270373edaa6385f4
- evidence-round1/logs/run-step55-handoff-inline-preservation.log fa000f892395ea9a019829b9f85d0493ec244d5441c33b25545e1d2c91e66035
- evidence-round1/logs/verify-round1-step55.log d362063321198688c458c3b990b13b58d7dbe0c2992424fc4b8d1aea0ef426cd
- evidence-round1/logs/summary.log dbbfafacae533dfc1ff3ff335d214eae868fc2787395398e58184942fe9587bd
- evidence-round1/logs/candidate-binding.log 45c852f441956603cea88ea35055fe563cfa46f633e05fc5efd4d103afe09dd6
- evidence-round1/logs/candidate-binding-after.log b737c7ce3920841f3ff82dca44250de91b7a354085d9eb0c0714856481526cc7
- evidence-round1/logs/first-failed/build-host-before.log d6be3a66d20fdce43ce8baf4e70c7323eba40b06bcc1f2bfa67a7a940a69f72d
- evidence-round1/logs/first-failed2/build-host-before.log 55f3a9fd0caab931a82c46eb6fa5715153c1a91cce3bfcd3384f215a2f0a64e8
- build_packet55_round1.py dc7f5c6e35a518feafd33793029a610750bb17a75ea09b9115d38b2b3e6ee6d4
- freeze_round1_status55.py 4fe65e2761bd942088bcc438592e68564ce7b6137cba193b97adb183b79ffe0a
- evidence-round1/copy_checkpoint_round1_55.py 09c317bbafadeca90b1ed267e7f94a944f0371d189afb9b01c43ee3981aef28e

## Evidence index (round 1 additions; original evidence unchanged)

- check-report-step55-r1.md (literal CHECK: 105-ASYNC-OUTCOME-1..3 met; PLAN:17 preservation unverified for before/inline; nonblocking DO claim-order wording note)
- evidence-round1-step55.md (round-1 evidence report: harness binding, both preservation traces, claim-order correction, snapshots)
- evidence-round1/logs/run-step55-handoff-before-preservation.log (exit 0: yield Pending -> gate before ack -> stage=4 deferred trampoline_outcome=1 dummy0 on pool thread, no resume/extract before ack -> ack on A origin=2 ack_payload=42 outcome=0, stage=2 result=42, probe_after=A, cleanup once, retired outcome=2)
- evidence-round1/logs/run-step55-handoff-inline-preservation.log (exit 0: REGISTER_INLINE_GATE inside registration on A -> inline continuation stage=4 deferred before suspend -> HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> ack origin=2 payload=42 outcome=0 stage=2 result=42, cleanup once, retired outcome=2)
- evidence-round1/host-handoff/Program.cs + transform_round1_55.py (Step 30 host adapted only to two-channel ABI + 9 callbacks; ordering logic unchanged) + fixture-inline (Step 30) / fixture-pending (byte-identical to candidate fixture)
- evidence-round1/logs/candidate-binding.log + candidate-binding-after.log (lib c424b4a9… and compiler 4ba95a38… match before and after runs; candidate not rebuilt)
- evidence-round1/logs/first-failed/ + first-failed2/ (harness build CS0103 logs; host-log-only fixes, candidate untouched)
- evidence-round1/logs/verify-round1-step55.log (54/54 PASS: pins, ordering gate<ack / gate-inside-registration<continuation<registered, stage=4 no-resume, stage=6<extract<stage=2=42, exactly-once cleanup/retired)
- n1-snapshots/manifest.log (pre-round snapshots: status 87b9dc9d…, do-report b4ce1fd3…, packet 1319d694…, receipt 78f4ada6…; do-report claim-order sentence corrected in place, original preserved there)
- Original evidence index of the frozen packet (logs/run-outcome-*.log etc.) is carried by the re-verified original pins above; target extreme runs were NOT rerun in this round.

## Proving routes suggested for recheck CHECK (CHECK owns the verdict)

- Preservation (PLAN:17, the round-1 gap): `before` — publication before ack defers without resume (stage=4 claim=0/resume_count=0, trampoline_outcome=1 dummy payload, HOST_DEFERRED_OBSERVED acked=0), then ack claims exactly once (origin=2, ack_outcome=0 ack_payload=42, stage=2 result=42, probe_after on A = ack-path resume of the same frame); `inline` — gate inside the still-unreturned registration callback on A (REGISTER_INLINE_GATE_BEFORE/DONE, continuation entered inline before CONTINUATION_REGISTERED completes), defers before coro.suspend (stage=4 on A), yield observed Completed/outcome=1/acked=0, ack claims once origin=2 payload 42. Both: exactly one continuation enter, one extract (35), claim=1/resume_count=1, destroys=2 tokenRelease=1/0, retired probes outcome=2 after closure. Successful 42 through the new ABI in both orderings; classification by outcome channel only.
- Candidate binding: verify_round1_55.py pins candidate lib/compiler/host/observation unchanged and harness sources; candidate-binding logs show lib hash identical before/after; n1 snapshots pin the pre-round status/do-report/packet/receipt bytes.
- Original criteria 105-ASYNC-OUTCOME-1..3 remain as judged in check-report-step55-r1.md (met) on the unchanged round-0 evidence; this round adds only preservation evidence and the do-report claim-order wording correction. Compatibility: original compat logs unchanged (pins above); no tracked change outside .pdca/.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready55_round1.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90.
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
===== frozen PLAN step55 boundary (verbatim) =====
# PLAN — открыть шаг 55: отделить исход async handoff от результата `Int`

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 54 закрыт (`N=54/r=1/n=1/3`), чистый HEAD `340ee364e5071c4224edfe8a66e776a3b8b6746d`. Шаги 52–54 разделили исход и данные на синхронных границах; это не доказательство для async ABI. Шаг 39 подтвердил последовательный отказ для retired token, но наблюдал числовые ответы `-2147483647` для deferred acknowledgement и `-2147483648` для retired refusal. Успешная доставка этих значений как async-результатов не подтверждена.

## Результат и приёмка шага 55

**Один однозначный контракт async handoff:** успешный результат с полезной нагрузкой `Int`, ответ «исход ещё не готов» и отказ для retired token различаются независимо от численного значения результата. Проверяется фактический Kolt `await` с completion после подтверждённого yield и отдельный последовательный контроль retired refusal.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-ASYNC-OUTCOME-1` — из `105-P3..4`, `105-D2` | На проверяемых входах ack/resume протокольный исход отличим от полезной нагрузки `Int`. Deferred не завершает операцию, retired refusal не публикует результат, а успешное значение не классифицируется по совпадению с прежним sentinel. | ABI-контракт, generated IR и код потребителей показывают, по чему принимается решение на каждой границе. Это отличает разделение исхода и данных от переименования sentinel или изменения вывода логов. |
| `105-ASYNC-OUTCOME-2` — из `105-T`, `105-P1..2`, `105-E1`, `105-D1` | В успешных запусках с реальным pending Task продолжение, сгенерированное из Kolt, доставляет `-2147483647` и `-2147483648` **как успешные результаты на нативной границе**, где их можно было бы ошибочно принять за управляющий ответ. Каждый запуск подтверждает yield, прямой CLR continuation → native C ABI trampoline и один resume той же frame с сохранённым состоянием. | События запуска и generated IR связывают фактические данные Task, сохранённое локальное значение, вычисление результата и его получение native caller. Присутствие нужного числа только в managed fixture не засчитывается. |
| `105-ASYNC-OUTCOME-3` — из `105-P4`, `105-E2`, `105-D2` | В живой операции подтверждение yield до публикации исхода даёт deferred без преждевременного resume или терминального результата. После закрытия операции проверка её непрозрачной идентичности даёт retired refusal до доступа к её состоянию, без дополнительного resume, destroy или результата. Cleanup однократен. | Трасса связывает ack, публикацию, claim, завершение, retirement и отказ с соответствующей операцией. Контроль проходит через защищённую проверку идентичности, без обращения к освобождённой памяти или принудительного переиспользования адреса. |

DO выбирает представление исходов и контрольные значения, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Сохранить принятые fast, pending, fault, cancellation и handoff-пути, включая прямой resume без libuv wakeup, ожидания, polling или Kolt scheduler.

Вывод не распространяется на другие порядки с этими payload, миграцию в новых сценариях, конкурентный ABA, cleanup под forced GC или containment других исключений. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=54 → N=55` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 55 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 55 candidate at N=55/r=1/n=1/3 rechecked after evidence-only round 1 (no candidate code/library change in the round; counters unchanged): the round-0 verdict was `not accepted` solely because PLAN preservation of the accepted Step 30 `before`/`inline` handoff variants on the new two-channel async ABI was unverified, while 105-ASYNC-OUTCOME-1..3 were met (`check-report-step55-r1.md`, literal prior CHECK pinned in the packet). Round 1 adds only two targeted preservation runs on the unchanged candidate library via a hash-bound evidence-only harness (accepted Step 30 host adapted solely to the two-channel ABI and the 9-callback registration; ordering logic unchanged); the target extreme-value, fault and missing-callback runs were NOT repeated.
- Preservation evidence to judge: `step55-handoff-before-preservation` (exit 0, payload 42) — yield confirmed pending, gate/CompletePending(35) published BEFORE ack: continuation deferred (RESUME_TRACE stage=4, trampoline_outcome=1 with dummy payload 0, claim=0/resume_count=0, no TASK_RESULT_EXTRACT and no resume before the confirmed yield ack), then the ack path claimed exactly once (origin=2, ack_outcome=0 ack_payload=42), the resume segment extracted 35 from the same rooted handle and computed seed+35=42 (stage=2 result=42, probe_after on loop-owner A = ack-path resume of the same frame), cleanup exactly once (destroys=2, tokenRelease=1/0), retired probes outcome=2 after closure. `step55-handoff-inline-preservation` (exit 0, payload 42) — gate completed inside the still-unreturned registration callback on thread A (REGISTER_INLINE_GATE_BEFORE/DONE, inline fixture without RunContinuationsAsynchronously): the ExecuteSynchronously continuation ran inline during registration, before CONTINUATION_REGISTERED and before coro.suspend, published the outcome and deferred (stage=4 on A, trampoline_outcome=1 dummy), the genuine yield was then observed Completed/outcome=1/acked=0, and the ack claimed exactly once (origin=2) resuming the same frame (extract 35, stage=2 result=42, probe_after seq=1 on A), cleanup exactly once, retired outcome=2. In both orderings the successful 42 is classified only by the separate outcome channel (deferred continuation outcome=1/dummy 0 vs ack-published outcome=0/payload 42); verify_round1_55.py is 54/54 PASS over the saved logs and pins. Claim trace (stage=6) precedes extraction inside the resume segment in these traces — the do-report claim-order sentence was corrected for that point only, with the original preserved in n1-snapshots/.
- NOT proven and not to be credited by this round: any repetition or re-verification of the round-0 extreme payloads (-2147483647/-2147483648, not rerun), fault/cancel/missing-callback paths (unchanged round-0 evidence carries them), other orderings with these payloads, migration in new scenarios, concurrent ABA, cleanup under forced GC, containment of other exceptions, exhaustive Int enumeration, or timing. Results are limited to the exercised before/inline orderings on the unchanged candidate (library sha256 c424b4a9… verified identical before and after the runs; dotnet 10.0.401, pinned user-local LLVM 14 environment recorded in the round-1 logs, target x86_64-pc-linux-gnu). Executor verification: round-1 verify 54/54 PASS exit 0 (two harness build failures preserved under evidence-round1/logs/first-failed/ and first-failed2/ — host probe-log line fixes only, candidate untouched); round-0 verify 141/141 and compat PASS are carried unchanged by pin. #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `evidence-round1/logs/external-checkpoint-copy-round1-step55.log` was written after the recheck pending packet was built in the same dispatch, so it is not among the packet pins; its current sha256 is `209b3bb11257a3ea0d341e5d6c6579c67c33ff61dbfec9f73caa1377f5a62aac` and its body binds `sha_src=a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). `freeze_round1_status55.py` (sha256 `4fe65e2761bd942088bcc438592e68564ce7b6137cba193b97adb183b79ffe0a`) and `evidence-round1/copy_checkpoint_round1_55.py` (sha256 `09c317bbafadeca90b1ed267e7f94a944f0371d189afb9b01c43ee3981aef28e`) were authored alongside the recheck packet builder; the copy script is a packet pin, the freeze script is disclosed here and verified live at packaging. This receipt's own builder `make_ready55_round1.py` is post-packet packaging (derived from `make_ready55.py` by `patch_make_ready_round1.py`). Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging; the literal CHECK r1 report is pinned in the packet and verified live.

<!-- end CHECK handoff -->
