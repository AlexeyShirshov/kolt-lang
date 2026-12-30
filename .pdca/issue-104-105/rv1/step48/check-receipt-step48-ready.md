# CHECK receipt — Step 48 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=48/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-48 freeze checkpoint pair (N=48/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2290824/2290824; mtimes 2026-12-28 05:56:36 +0500 / 05:56:38 +0500.
- Git: ahead 17 (steps 31–47 local commits, not pushed); only status file modified-uncommitted; no step-48 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 13baead6…2808017f1, superseding 6c65852c… pair.

Proceed with independent CHECK of the frozen step-48 candidate (eligibility rule applied to the original sample and a semantic variant: the permitted call goes through the exact adapter; the unsupported operation is rejected at the eligibility boundary with no native outputs; executor checks 182/182 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 48 READY (freeze pair attested by primary)

Packet kind: Step 48 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 48: ses_d45df03d5ffeIlidkuTcKNWwIc,
N=48/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step48-boundary.md sha256 1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e.
Boundary pair opened against: 6c65852ca796ae11c92d0126786c501b680e63b96509a3ec9f18bbac252e736e.

## Candidate identity (exact files CHECK must judge)

- observation-step48.md 993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108
- eligibility-rule-105-S4.md 8471af60b1ea59db6e444afebafe71497a475717460e227d1be6f06277906c53
- do-report-step48.md 5fee837df06f19be4722e3e7ee45bd856b5bda3178bba39980ef9a56c5be65b4
- samples/mixedsync.kolt cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb
- samples/variant.kolt e47f5deb91e83171f593280e71f62b2726ed6adbbe044b780abebcc071423e32
- samples/rejected-triple.kolt fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4
- samples/r-stringtype.kolt c07c6a2033cc63c075e5e82d8ec4a731f1d32e311e95e55b262c372aba01f901
- samples/r-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/r-managed-adjust.kolt 90df4ae939d5b16196f295be6d04b6fcf9a92a6d8f30e299930e14a2bdb04f8b
- samples/r-adjust-nested.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/r-unknown-call.kolt b2137430b2765109800dc57c3fd461dfc32effd4dc0a22a6600cbb9fff8dc7d3
- samples/r-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- compiler/kolt_eligibility_native.py a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6
- bridge/bridge.c 3ee9d3cd40829cf779f54ab7ebeae55d4e497d594d9c2d2aed5e96c6d6cd14f9
- fixture/SyncProbe.cs 58c9050dd95b224016fa4dbeaa602ceb44c0d7b8e765f76f49036303d659a6a6
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs 6be81565e7703853fb1f43a8177ebedca90ba62f1bddd5c81909113c39e2b7b6
- host/EligibilityHost.csproj bb05f6bca3d5593568dec57c43f8f2012e88bfebcc2926253ea528bee9474682
- inspector/Program.cs 793210f78f597f0b220d675e523c8e7041f08aae524ff07ced76f1565edc6bf8
- inspector/Step48Inspector.csproj ccb8e86a6593516b63263a1ec2e20d7a870beabc4f9148f97aa7710765bcef6a
- build/original-snapshot/ManagedCaller.cs daf910f79afb75169ac6e2c093b0445a059816b71924225066c30e506a698c48
- build/original-snapshot/EligibilityGenerated.csproj 6ce116c13adf1570fb3a6f7b00dd7ae96f90e4471d0d6c5e5a0b9e0838b83121
- build/original-snapshot/eligibility.ll 1e90c10f174cd84bf75122d17c4c1fa3757fdfe92538824403e35027a425eea9
- build/original-snapshot/eligibility-capability.json cd43140c17e6273edc2e4fc4ed33494c3bb9721f4bba6b50b9fc1100923d4467
- build/original-snapshot/eligibility.o 798d46536bf15096e10cc2214e762d305fceccb5fd5ad5efdd798d853fcad27a
- build/original-snapshot/libeligibility.so ad58d1331f7077b7d9c67778387b200b6e480128e3ce6c7b425d06d5ce3e4e46
- build/variant-snapshot/ManagedCaller.cs 20b46028943a10cd53cfac14e4e743b40345f361871760a41a0d5be3cb22e6d4
- build/variant-snapshot/EligibilityGenerated.csproj 6ce116c13adf1570fb3a6f7b00dd7ae96f90e4471d0d6c5e5a0b9e0838b83121
- build/variant-snapshot/eligibility.ll 12544dfee3e8517f10eafe976be224257d4a85dabcd3dd58f7249085c3c94f2a
- build/variant-snapshot/eligibility-capability.json ff6c3e042aab09a2072ff4c6b6d99b8ad7131291df63c68aa89e0589f6a030f9
- build/variant-snapshot/eligibility.o 6e27ceed6d33d36d0a8c8b5ff5d2cb83ef8fe3fdd5dc2d30d2595804756b5b07
- build/variant-snapshot/libeligibility.so 14bb2d617d596af5276624db41bafc8acd7e2573dcf9a00f0b31a1bdf5346f7a
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step48.py ff37c0dd2cb28854a9e94486f8d7c841c96f6fc996ef23bc670a54d2cf2c0d7a
- verify48.py 4398bd856bc7479330dd29d8b12ee463499899025a168df1d2326557f57c0f9b
- collect_compat48.py 5e53278011c664e11b82d497954b717fcd82335064f3502ad573f653d506e138
- open_status48.py 3297620b3ebefbef3c9e2422f17145b590fe095903f70af1d32e440567ec5824
- freeze_status48.py MISSING
- copy_checkpoint_freeze48.py 35c8affad1f2294d1c5f9030ad825cf62c67aa52e2530785586328e6610bf223
- build_packet48.py a47246ad60f6ed23785cb9feed1a86cacf3e4cbee3676eae8a1aa980a308d457
- transform_compiler48.py e4118783cb5036f0019d90840d722a149382bd00fc4c684a9497a51647a9359f
- transform_compiler48b.py 8038bff7e0f503971e2e917e6858d954bd27d4948516a9c908d19e003a0a6195
- runs/run-original-seed7.log 3a6fc40ffb9a6d11a68be5b67d1f98f779c0eecf03f0968dc72c6c1a11e1145b
- runs/run-original-seed0.log 9b7fdbba0c27fdd20d6344f8f85f467554d9ced8feb0a17774ea509ec703ab45
- runs/run-variant-seed5.log 33bd2f5a4c1d66ff52aa7390cd283d44cab21f80efd18d9d0d74d3e2b3b9abf0
- runs/run-variant-seed10.log d85d29850a1cc8fa18231f773e7c09be411840b98d2cbd3f2dc1046b08f0e807
- runs/run-usage-noargs.log 7a80617b945e4071bdcdd3465420015f159ccbc7862c5fe2e7b8a0777b193ea8
- runs/run-usage-noseed.log b5822a8ff2a9b95db2019991d7c4ecc986ab6fa1ceb4af3ee2e9091d0b9ae561
- runs/run-usage-badmode.log d7d1f6d80616390ebee33c97f3bae05683c8b1c78cd5e9407c0d4b7279076175
- runs/run-usage-badseed.log 75f24ab82991fb2be88072ec9534ed8e7cb0573a8f0eacf127e9eb0835316769
- logs/verify-step48.log f97a852760a35f4199162dcdebadd98f72d79194e7eb8503f5cf996285b10830
- logs/compat-step48.log ecd5db52b906cbe3f581df215b5064df343b2f1f84dbfe1c0a4c15ec198a14f7
- logs/task-start-compat-step48.log 5df0b634df19db6b30c868adc5723481bdddf893a9bf27108a653e77a615ebd2
- logs/metadata-inspector-fixture.log 978c531cc3699571755f0d9c37f5a4513b0e3f39e0335a970eda1ed6450cfb4d
- logs/metadata-inspector-generated-original.log 94ce0d91015662d48ad72f55988f5476cbfb01ab2ad8c4c15553d291c3bc1d27
- logs/metadata-inspector-generated-variant.log da91885499a2790a13d526b25a717f5d4d741d2c872e9391c40117e56bbe215b
- logs/il-inspector-generated-original.log 22d5844552e8c40533ade5c096dcb2b9a35ea3cb01d5f90ce5a395e2d1d92439
- logs/il-inspector-generated-variant.log efc7cc901632d3f87fefd2608bf4c9af82902adb28d49d3876c636cb50dd3f74
- logs/il-inspector-host-original.log f95cd2efb89f9c59624af3092ad88daf0569fb57a4c5c2ea27a3c4025a80bf5f
- logs/il-inspector-host-variant.log 41b9dd22dfea06e6ab115ee384725e3fcdca2df156ccc959f98752ae5ef5071b
- logs/nm-original.log d9fd7e57b0a79bb21a88db1f178479a2702eb76beeca6997851f919ac32c1e73
- logs/nm-variant.log d3c826f274df8a652fddb43d1a5132865d738ed70d5a72086e68cdabdb52bf56
- logs/first-failed/verify1.log 69ffe3e3981fdec520306710850acf51314942ad53d567f61e4f14de1c5df25b
- logs/first-failed/runner1/run-variant-seed5.log 97253ac21096540cb9d4d68170e1e3dd3bf41352415486c4dd4acf0546c4ddf8

## Evidence index

- runs/run-original-seed{7,0}.log (LINK1→stage1→stage10→adapter ENTER arg=seed→fixture ENTER/RETURN mid→adapter RETURN→stage11→stage2 continuation=mid→stage3→LINK5→loader, results 49/7, traceCalls=5, RESULT=OK, handle exactly-once, exit 0, stderr empty)
- runs/run-variant-seed{5,10}.log (same adapter route with arg=seed+2, mid 22/37, helper stage1/stage3, kernel results 82/142, traceCalls=7, RESULT=OK; Triple invocations 0)
- logs/compile-probe-*.log + logs/unsupported-summary.log (9 probes exit 1 no outputs; rejected-triple ELIGIBILITY_REJECT/no-applicable-adapter without `unsupported syntax`; r-stringtype/r-unannotated/r-managed-adjust/r-adjust-nested ELIGIBILITY_REJECT reasons; tampered/no descriptor refused)
- logs/metadata-inspector-fixture.log (Adjust+Triple both blob 00010808 — Triple exists but unbound); logs/metadata-inspector-generated-*.log + logs/il-inspector-generated-*.log (Native_kernel/variantKernel PInvokeImpl ordinary Cdecl, AdjustRoute calls Body, no suppress callconv, no fault exception); logs/il-inspector-host-*.log (generated managedCaller called, GetFunctionPointerForDelegate+GCHandle.Alloc/Free, no kernel PInvoke)
- build/<mode>-snapshot/eligibility-capability.json (ruleId 105-S4, kernel decision native-eligible, one ADAPTER_ROUTE stub+boundDeclaration; managedCaller managed-caller-entry-not-native) + eligibility.ll (decision comments, ADAPTER_ROUTE labelled not native-eligible, variant add2/mul4/sub7); logs/generated-managed-source-*.log; logs/nm-*.log (undefined=kolt_mixed_trace only)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step48.log (182/182); logs/compat-step48.log + logs/task-start-compat-step48.log; logs/first-failed/ (runner1 variant traceCalls expectations, verify1 substring accounting 181/182)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ELIGIBILITY-1: eligibility-rule-105-S4.md R1-R4 + compiler check_eligibility() (runs before metadata/emission; parser accepts qualified calls/types as syntax) decide original mixedsync.kolt and semantic variant.kolt (different names, seed+2 argument, scaleHelper, different arithmetic) into the same NATIVE+ADAPTER_ROUTE partition — capability JSONs + IR comments show decisions per function, variant IR shows add2->transition->scaleHelper->sub7; hence a rule for the subset, not one-file/template recognition. @native rejected-triple proves marking alone does not authorize.
- ELIGIBILITY-2: descriptor binds Adjust(int):int blob 00010808 from the actual fixture dll (inspector); generated stub @kolt_mixed_adjust_transition in IR calls the registered callback; generated CallbackAdapter.AdjustRoute calls Body; run traces show adapter ENTER arg -> fixture RETURN mid -> stub stage11 -> kernel stage2 continuation consuming mid -> final result (49/7 original, 82/142 variant). Tampered/missing descriptor probes refuse. Route is labelled ADAPTER_ROUTE everywhere; the Adjust operation itself is never claimed native-eligible.
- ELIGIBILITY-3: rejected-triple.kolt (@native, SyncProbe.Triple — a real fixture declaration per metadata log, with no adapter) exits 1 with ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter, contains no `unsupported syntax` (eligibility reached, not parser/missing-callback), and leaves no IR/capability/generated outputs, so no executable native path bypasses the rule. Supplementary ELIGIBILITY_REJECT probes cover type/region/managed-region/shape.
- Compatibility: verify48.py + collect_compat48.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready48.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e.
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
===== frozen PLAN step48 boundary (verbatim) =====
# PLAN — открыть шаг 48: проверяемое правило допуска native-регионов #105

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 47 закрыт (`N=47/r=1/n=1/3`), чистый HEAD `0a037f52365105c1b3b04a0af43b33bde6cb8e41`. Принят один реально исполненный путь containment исключения. Это не проверка missing-callback, caller acquire-denied или бесколлизионности ABI для всего `Int`. Шаг 40 показал границу одного образца и явный adapter, но не подтвердил применение правила допуска к другим входам.

## Результат и приёмка шага 48

**Одно минимальное, задокументированное и применяемое компилятором правило `105-S4` для изолированного синхронного Kolt-прототипа.** Оно определяет, что исполняется нативно, что допускается только через явный adapter и что отклоняется. Общий автоматический partitioner не требуется.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-ELIGIBILITY-1` — из `105-S4` | Правило указывает допустимые операции, типы и границы вызовов в экспериментальном native-регионе. Прототип действительно применяет его к фактическим Kolt-входам, включая смысловой вариант исходного образца. Маркировка региона сама по себе не разрешает неподдержанные managed operations. | Исходники, решения о допуске и generated IL/LLVM IR/stubs связывают форму программы с полученным разделением. Это отличает правило для поднабора от распознавания одного файла или неизменного шаблона. |
| `105-ELIGIBILITY-2` — из `105-S4`, с сохранением `105-S1` | Допустимый managed-вызов из native-региона проходит только через явно разрешённый adapter, связанный с точной CLR-декларацией. Сгенерированные stubs используются в исполнении, и нативное продолжение получает ожидаемый результат вызова. | Метаданные, IL/LLVM IR, stubs и события запуска отличают разрешённый adapter route от жёстко подставленного вызова, неявного fallback или неисполненного объявления. |
| `105-ELIGIBILITY-3` — из `105-S4` | Неподдержанная managed operation без применимого adapter явно отклоняется на границе eligibility. Вариант должен достичь этой проверки: отказ парсера или runtime missing-callback не заменяет её. Для отклонённого региона не появляется исполняемый native-путь, обходящий правило. | Диагностика указывает отклонённую операцию и причину; выходные артефакты подтверждают, что она не прошла в native. Рецепт фиксирует входы, команды, версии, target и exit codes. |

DO выбирает форму правила и реализацию, CHECK — доказательство. Шаг не обобщает containment шага 47 на другие исключения и не доказывает отсутствие sentinel-коллизий на всём `Int`, исполнение missing-callback или acquire-denied ветвей, static ownership, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Перед переходом сверить строку `Current step: 47` в `.pdca/status/issue-104-105.md` с закрытым ACT и принятым HEAD; не переоткрывать шаг 47 и не дублировать переход. Outgoing ACT фиксирует **`N=47 → N=48` до открытия шага новым единственным executor**. Обновить назначенный внешний checkpoint и использовать его только после независимой аттестации primary.

**Передать executor шаг 48 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 48 candidate at N=48/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one minimal documented compiler-applied eligibility rule 105-S4 for the isolated synchronous Kolt prototype (`eligibility-rule-105-S4.md` + `compiler/kolt_eligibility_native.py`), applied to factual Kolt inputs. R1: only `Int` parameters/locals/result are native-eligible. R2: native execution is Int arithmetic (`+ - *`, unary `-`, parentheses), `val` locals, final return, and calls to other `@native` functions in the same program. R3: a managed call from a native region is allowed only as the explicitly labelled ADAPTER_ROUTE `val x = SyncProbe.Adjust(<Int expr>)`, bound to the exact verified CLR declaration `InteropProbe.SyncProbe.Adjust(int):int` (inspector descriptor, blob 00010808) and lowered to the generated transition stub `@kolt_mixed_adjust_transition` plus generated `EligibilityGenerated.CallbackAdapter`; the operation itself is never presented as native-eligible. R4: native→managed only via R3, `@managed` is exactly one whole-return forwarding call generated as ordinary Cdecl P/Invoke, every function must declare `@native`/`@managed`. The parser accepts qualified calls and arbitrary type names as syntax so classification happens in `check_eligibility()` before metadata binding/emission; on any rejection nothing is written (no IR, capability report or generated managed source), hence no executable native path bypasses the rule.
- ELIGIBILITY-1 evidence (judge from rule doc + compiler + capability/IR + saved traces, no reruns needed): the original sample `samples/mixedsync.kolt` (byte-identical to the accepted Step 40 sample) and the semantic variant `samples/variant.kolt` (different native names `variantKernel`/`scaleHelper`, adapter argument expression `seed + 2`, added pure `@native` helper, different arithmetic `scaleHelper(mid) - 7`) receive the same NATIVE+ADAPTER_ROUTE partition (capability ruleId 105-S4, kernel decision native-eligible with one ADAPTER_ROUTE to the bound declaration via the generated stub; variant IR shows `add i32 %p0, 2` before the transition call, helper `mul 4`/`add 1`, kernel `sub 7`), which distinguishes a rule for the subset from recognition of one file or an unchanged template. Region marking alone authorizes nothing: see the rejected variant below.
- ELIGIBILITY-2 evidence: permitted calls execute only through the generated stub/adapter — traces show LINK1 → native stage 1 → transition stage 10 → generated adapter ENTER (arg = seed for original, seed+2 for variant) → fixture `SyncProbe.Adjust` ENTER/RETURN (mid) → adapter RETURN → transition stage 11 → kernel continuation stage 2 carrying exactly that mid → consuming native arithmetic → stage 3/LINK5 result (original seeds 7→49, 0→7, traceCalls=5; variant seeds 5→82, 10→142, traceCalls=7 including helper stages). Generated IL shows ordinary P/Invoke (DllImport Cdecl + CallConvCdecl only, no suppress-GC callconv) and the adapter calling its registered Body; host IL has no kernel P/Invoke. Tampered/missing metadata descriptors are refused before emission (probes exit 1, no outputs). The rooted delegate handle is acquired before the call and cleared/freed exactly once after last use before exit in all four runs (observed preserved behavior; no broader thunk-release claim).
- ELIGIBILITY-3 evidence: `samples/rejected-triple.kolt` marks its kernel `@native` but calls `SyncProbe.Triple(seed)` — a real CLR declaration present in the same fixture metadata (inspector log shows both Adjust and Triple, blob 00010808) that has no authorized adapter. Compilation exits 1 with `ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter function=kernel boundDeclaration=InteropProbe.SyncProbe.Adjust(int):int`, contains no `unsupported syntax` (the variant reaches the eligibility check; parser failure and runtime missing-callback do not substitute), and produces zero outputs (no IR, capability or generated managed source). Supplementary probes (9/9 exit 1, no outputs): String parameter type, unannotated function, adapter call inside `@managed`, adapter call nested in return — all ELIGIBILITY_REJECT with named reasons; unknown callee and await rejected as unsupported. Fixture Triple invocations are 0 in every accepted run.
- NOT proven and not to be credited: a general automatic partitioner (explicitly not required and not built); generalization of Step 47 containment to other exceptions (Step 47 fault branches/sentinel are not reused in this compiler); sentinel non-collision over all `Int`; missing-callback or acquire-denied execution; static ownership/borrow checking; concurrent ABA; cleanup under forced GC; production ownership syntax/FIR implementation. Results are limited to the exercised subset and environment (one bound adapter `Adjust`, whole-`val` shape, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify48.py 182/182 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log and pin disclosures (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step48.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `be9893f4d4bd11d00ef3e3ae0de1be01628e0b6cfa576c3fb6d7fb088a22ca75` and its body binds `sha_src=13baead64713e863b153376d5728a7e453add8be521edc655fb346c2808017f1` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). One packet pin is unresolved at packet time: the frozen packet carries `freeze_status48.py MISSING` because that script was written after the packet builder ran; the packet is frozen (its hash is recorded in the attested status), so this receipt resolves it at packaging — the actual final `freeze_status48.py` (the script that wrote the attested freeze status) has sha256 `aff92fba64f32d55c04116c16d72f1c0cdc2f29a86b0669c450d3b8157dd8ea9`, verified live by this script — rather than editing the candidate. The freeze/copy/packet-builder scripts are otherwise candidate pins in the packet; this receipt's own builder `make_ready48.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. First-failed evidence is preserved in the candidate (runner1 variant traceCalls/helper-stage expectations; verify1 181/182 markdown-substring accounting) and pinned in the packet.

<!-- end CHECK handoff -->
