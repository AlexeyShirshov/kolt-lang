# CHECK receipt — Step 49 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=49/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-49 freeze checkpoint pair (N=49/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: aebd642475477d3a49635c414ed17e55063c51c74c395c17a5b03f658d970e37 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2336192/2336192; mtimes 2026-12-28 06:10:26 +0500 / 06:10:29 +0500.
- Git: ahead 18 (steps 31–48 local commits, not pushed); only status file modified-uncommitted; no step-49 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to aebd6424…58d970e37, superseding 0849e20d… pair.

Proceed with independent CHECK of the frozen step-49 candidate (generated boundary detects the missing callback BEFORE the call and returns exactly one distinguishable missing-callback refusal; registered and fault-control paths preserved; executor checks 163/163 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 49 READY (freeze pair attested by primary)

Packet kind: Step 49 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 49: ses_d45d14ce5ffe5EmYDFZdm1z5Gd,
N=49/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step49-boundary.md sha256 add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4.
Boundary pair opened against: 0849e20d8526a57158de562753e466323e1a80e95e9d100331cafb1d73359c81.

## Candidate identity (exact files CHECK must judge)

- observation-step49.md 8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed
- eligibility-rule-105-S4.md 6e9e92621352eddfedff3fda12e0e59059ff202f0c7e02c0e8c8ed2654c68e7f
- do-report-step49.md f6188fa3fc4b0d42840606a477a85b9c496d30aadfa7f541e544c625bae53420
- samples/mixedsync.kolt cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb
- samples/rejected-triple.kolt fcc8177ea6f7976bbc8e35b57e034b6e92aaef7fbc977ae6ad0a7e7d4cd249a4
- samples/r-stringtype.kolt c07c6a2033cc63c075e5e82d8ec4a731f1d32e311e95e55b262c372aba01f901
- samples/r-unannotated.kolt 921747b3fa7f81491d9d206d4492cbde0d9bc456e1aa57acc93bb3221d31f9e1
- samples/r-managed-adjust.kolt 90df4ae939d5b16196f295be6d04b6fcf9a92a6d8f30e299930e14a2bdb04f8b
- samples/r-adjust-nested.kolt a3abc3f67c6f604338b03e39461aca11c12b6db7a0b1bc371dc78a2fed49b99a
- samples/r-unknown-call.kolt b2137430b2765109800dc57c3fd461dfc32effd4dc0a22a6600cbb9fff8dc7d3
- samples/r-await.kolt d667e8f2e294b95594d7089a2f1483bc59dd5d8ad45d02bed2fdab7506b1efdf
- compiler/kolt_missing_native.py ea2200b40226e253bbd19dd0943bb4010813e00057c50631782184075683f66a
- bridge/bridge.c 196dcb8ee0ab489503dafc23bd53dfe0d7f2562795aa20901fe3ffe6961dc796
- fixture/SyncProbe.cs ab30b31362c1a6f00715bcd4697e9eaf50898cf2a1a50a2692d773bcb7368416
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs a7e944ed021575b79e681bfccb0d3a49b4c39ef6fd65ddbf4b5b2f7a309f678d
- host/MissingHost.csproj 7ea3a887e0dee8bd4b3c5c16a9d810df00426e3f291a150bef58511f40e55f19
- inspector/Program.cs 15645e5b29b87960548425c371d953048f32f0e3b9483c7bf27ad7375e8ac954
- inspector/Step49Inspector.csproj c5c7c149bc00fc7e87aba49db4048f549dd06845e9b3ef3b51a49b7858c11ca5
- build/generated/ManagedCaller.cs c3e1374a01baecaa5058420b64d8c11f3b30936018ae02057c9ae6e7f2a9cda8
- build/generated/MissingGenerated.csproj 335c3c8561510fc0d82fdb4e0e30c0a41749272cde26154ebe7f47aab71f206f
- build/missing.ll b1924f40c00a8aa612dce79fa1c4b0a0db85de8c65880f6654e4b78ef266a2e7
- build/missing-capability.json fd6ba012b07b07250d108058f37956d233a37cf76fecffc0db00e20e504c98c9
- build/missing.o c9f6e1a1bb2e30860071d518d5decd1259239db1005ebd7343f5f5e680d6d8d1
- build/libmissing.so f4f1f69bcbf885036553ae239e6f9d3123fa2db520b788dc6b388e52967905cc
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- run_step49.py 4c57700a58cee7ebfead988d3f82c3e9a1364aff01957aa0c72b003ab02e8191
- verify49.py 96fefbf6c9197a534479cf64105539ec36afa63f88c11880cb690c7c5f9a0152
- collect_compat49.py 35ca17ad35b4f2b5474d3ab90b678900b1da8356d20c8e92528d06a2a5ce22fc
- open_status49.py ec15964d9235d8b71451b3ca14aa04bef9e1bd818837b59e95805bf8c8f881ec
- freeze_status49.py 0250a7a67ac719336cf9d887ff30037b3780220884397f5b5580f9d2f5070396
- copy_checkpoint_freeze49.py 7fe8e948f735876edc68e1ff1ddfa670db7d8c370d91d9ae8899f44ccc0714c2
- build_packet49.py a9531c066c1ee701fdce9d6fc0f18d0cddd7f37d28e94bf68f3060d51b100b0c
- transform_compiler49.py 11714f09a07e79686f02f6801eedfb2f4ae991eb80e9f8d77cc0e9b193b2ebef
- emit_managed49_snippet.txt be1beb1419d02bdd0dfa0c9d8d4197d517c9f68bf655816242a5ce24f31c21b4
- runs/run-registered-seed7.log 7b9091bac230068a807e038e10077cb909ab00d51474ae5f425c486e208725c5
- runs/run-registered-seed13-fault.log fff517693ae3392a42bc55d51c19dbe3dbc8caad9d179d2c7f85a55cfeb8b65c
- runs/run-missing-seed7.log 79d6a21103530b178a3c67c5928e4918751d5fdb30ca262aca82321ff9ca8461
- runs/run-missing-seed0.log 572c7e9bff9cbc113d1b42479b507abba817db1fe14f46068107d51cc40b85b8
- runs/run-usage-noargs.log 3282632487f3ee06ab1d39386b5d6d403b14c96ea5567fc02aed71275aa5986b
- runs/run-usage-noseed.log 29dfa6941006abf44132c7d3fded80ba1048e17153579a719db8c367485af40d
- runs/run-usage-badmode.log 609280b96833a465a5d1773ebecb4df9f7b52f92b36dd4c19acfed826c869f67
- runs/run-usage-badseed.log ae005018d6b1d561f9ee1968c2ae713c2a72d91b975613845657480c3a14c160
- logs/verify-step49.log 3456be8b134bf136428a386c764ccfc6919ba2985f574b6eb275b150b35267d1
- logs/compat-step49.log 93481b915a09ac7f43ab2807637e2597a2034084d0f36324fceaa617ad6157b9
- logs/task-start-compat-step49.log f4d24e7c413cdd12eeb4f2b1957fe6388b464138db514c827bf4f9dad08f7d08
- logs/metadata-inspector-fixture.log d24cf6633d0d2f3d13bd7d9543e1daac65acdbf377d8ef6e724214451defc5d2
- logs/metadata-inspector-generated.log 0adb52cab6c8cee0241fe1d0337f1431bfcd76807fdc520df520a7d4e3aac2d8
- logs/il-inspector-generated.log d328b574269123ba255faaa05b94ffc35c0350e8e2bb6de6e39e8dc1417cda09
- logs/metadata-inspector-host.log dee2188559dbb1fe61e963d8d789439ff3e1f03f718734adefc0ab997b0385ab
- logs/il-inspector-host.log 5a29d155b3621b97454710a8a2ca611cedceabab480b0f267b48f9cf0aa7d9d1
- logs/nm-missing.log 75b3b248258686fe380acd4789eace4294275b04cc45571e0465c83225932424

## Evidence index

- runs/run-missing-seed{7,0}.log (CALLBACK_NOT_REGISTERED callId=1→LOADER_ENTER mode=missing→LINK1→stage1→stage10→stage14 missing value=seed→stage15 value=-2147483648→LINK5_MANAGED_CALLER_MISSING_RETURN nativeReturned=true→exactly one MISSING_CALLBACK_OBSERVED MixedMissingCallbackException code=-2147483648 afterNativeReturn=true→LOADER_MISSING_RETURN would-be 49/7 notDelivered=true→HANDLE_NOT_ACQUIRED→RESULT=MISSING_CALLBACK_REFUSED traceCalls=4 adapter/fixture=0 handle 0/0, exit 0, stderr empty; no adapter/fixture/stage11-13/2/3 events)
- runs/run-registered-seed7.log (success control 49, stages 1,10,11,2,3, traceCalls=5, RESULT=OK, handle exactly-once) + runs/run-registered-seed13-fault.log (fault control: THROW→CATCH abiError=-2147483647→stages12/13→LINK5 error→exactly one MixedFaultException, RESULT=FAULT_CONTAINED) — both distinguish the missing outcome from success and from a called-callback exception
- logs/compile-probe-*.log + logs/unsupported-summary.log (9 probes exit 1 no outputs; rejected-triple ELIGIBILITY_REJECT/no-applicable-adapter without `unsupported syntax` — compile-time eligibility distinct from runtime missing refusal)
- logs/metadata-inspector-fixture.log (Adjust+Triple both blob 00010808 — Triple exists but unbound); logs/metadata-inspector-generated.log + logs/il-inspector-generated.log (Native_kernel PInvokeImpl ordinary Cdecl, ContainedAdjust calls Body with catch, both exception types, no suppress callconv); logs/il-inspector-host.log (generated managedCaller called, GetFunctionPointerForDelegate+GCHandle.Alloc/Free present as registered-branch call sites, no kernel PInvoke — runtime logs prove missing branch did not execute them)
- build/missing-capability.json (ruleId 105-S4, kernel native-eligible, one ADAPTER_ROUTE stub+boundDeclaration; managedCaller managed-caller-entry-not-native) + build/missing.ll (stub null-check before call, missing.cb trace14+ret -2147483648 with NO call to %cb, call.cb call+fault compare, kernel missing1 stage15/fault1 stage13/ok1 stage2 order); logs/generated-managed-source.log; logs/nm-missing.log (undefined=kolt_mixed_trace only)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step49.log (163/163); logs/compat-step49.log + logs/task-start-compat-step49.log; no first-failed runs

## Proving routes suggested for CHECK (CHECK owns the verdict)

- MISSING-CALLBACK-1: eligible sample mixedsync.kolt (byte-identical Step 40) passes eligibility (capability decision native-eligible + ADAPTER_ROUTE to exact Adjust blob 00010808, descriptor from actual fixture dll) and compiles; generated ManagedCaller enters native region (LINK1/stage1/stage10 in missing runs) where the generated stub detects the absent registration (stage14 after null-check, before any call in IR and in execution). Executed refusal is distinguished from linking error (process reaches kernel/stub), from a host guard (host invokes generated caller unconditionally in missing mode; no HANDLE_ACQUIRED/CALLBACK_REGISTERED events, yet LINK1/stages execute), and from a merely present IR branch (stage14/15 execute in both missing runs).
- MISSING-CALLBACK-2: in missing runs there is no CALLBACK_ADAPTER_*/FIXTURE_* event and IR missing.cb has no call to %cb (no attempted call, no body execution; adapter/fixture counts 0); after normal ABI return (LINK5 nativeReturned=true, post-CATCH-equivalent native continuation stages 14/15 before LINK5) the caller throws exactly one MixedMissingCallbackException (code -2147483648) — distinct by code/type/LINK5-event/stages from success (49/7, stage11/2/3, LINK5 return) and from called-callback fault (registered seed13: -2147483647, MixedFaultException, stages12/13); no success arithmetic (no stage2/3, would-be not delivered), no crash (exit 0, stderr empty, RESULT=MISSING_CALLBACK_REFUSED). Registration-check (CALLBACK_NOT_REGISTERED), native return (stage15/LINK5) and refusal handling (MISSING_CALLBACK_OBSERVED) share callId=1/pid/osTid/seed.
- MISSING-CALLBACK-3: registered runs acquire rooted handle before call and clear+free exactly once after LINK5 before RESULT; missing runs never create a handle (handleAcquired=0/handleReleased=0, HANDLE_NOT_ACQUIRED beforeExit=true, no CALLBACK_CLEARED/HANDLE_RELEASED) — actually acquired resources released once, never-created handle not released. Registered success+fault controls prove the adapter route was not disabled wholesale.
- Compatibility: verify49.py + collect_compat49.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready49.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4.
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
===== frozen PLAN step49 boundary (verbatim) =====
# PLAN — открыть шаг 49: отказ сгенерированного вызова при незарегистрированном callback

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 48 закрыт (`N=48/r=1/n=1/3`), чистый HEAD `a872a144efc970e46057519eae1281200d7161d7`. Приняты правило допуска native-регионов, явная маршрутизация через adapter и отклонение неподдержанного входа. Это не проверка наличия callback **при исполнении**. Шаг 47 проверил исключение из зарегистрированного callback; ветвь missing-callback была сгенерирована, но не исполнялась.

## Результат и приёмка шага 49

**Один воспроизводимый отказный путь смешанного синхронного прототипа:** допустимый Kolt-образец компилируется с явным adapter, но при запуске соответствующий callback не зарегистрирован. Сгенерированный путь обнаруживает это до попытки вызова и возвращает вызывающему определённый отказ.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-MISSING-CALLBACK-1` — из `105-S1`, `105-S4` | Фактический Kolt-образец проходит eligibility и компиляцию. Сгенерированный managed caller входит в native-регион, где сгенерированная граница adapter обнаруживает отсутствие регистрации callback. | Исходник, generated IL/LLVM IR/stubs и события запуска отличают исполненный runtime-отказ от ошибки связывания, защиты в тестовом хосте или одной лишь ветви в IR. |
| `105-MISSING-CALLBACK-2` — из `105-S1`, `105-S3` | Нет попытки вызова отсутствующей цели или исполнения тела callback. После штатного возврата через ABI managed caller получает ровно один исход missing-callback, различимый от успеха и исключения **вызванного** callback. Путь не продолжает успешное вычисление и не падает. | События проверки регистрации, native return и обработки отказа относятся к одному вызову. Один sentinel в логе или ненулевой exit code не доказывает прохождение ветви. |
| `105-MISSING-CALLBACK-3` — из `105-S3` | Все ресурсы, фактически приобретённые до отказа, освобождаются однократно после последнего использования. Не требуется освобождение handle, который не создавался. Путь с зарегистрированным callback сохраняется. | События освобождения наблюдаются до выхода процесса; контроль с зарегистрированным callback отличает устранение опасного вызова от отключения adapter целиком. Рецепт фиксирует команды, версии, target и exit codes. |

DO выбирает способ получить незарегистрированное состояние и представить отказ на ABI; CHECK — доказательство. Это проверка **одной исполняемой защитной ветви**, не требование покрыть все сгенерированные ветви. Не засчитывать ordinary-caller acquire-denied, отсутствие коллизий sentinel на всём диапазоне `Int`, containment других исключений, concurrent ABA или cleanup под forced GC. **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=48 → N=49` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 49 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 49 candidate at N=49/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one reproducible failure path of the mixed synchronous prototype. The eligible sample `samples/mixedsync.kolt` (byte-identical to the accepted Step 40 sample) compiles under the unchanged eligibility rule 105-S4 (`eligibility-rule-105-S4.md` + successor compiler `compiler/kolt_missing_native.py`): the managed call is allowed only as the explicitly labelled ADAPTER_ROUTE to the exact verified CLR declaration `InteropProbe.SyncProbe.Adjust(int):int` (inspector descriptor, blob 00010808) via the generated transition stub. Step 49 adds executed runtime refusal handling inside that generated route only: the stub loads the registered callback pointer and on null traces stage 14 and returns ABI sentinel `-2147483648` without calling the absent pointer; the kernel traces stage 15 and returns it before any consuming arithmetic; the generated managed caller, after the native call normally returns, throws exactly one `MixedMissingCallbackException`. The Step 47 called-callback fault path is preserved with its distinct sentinel `-2147483647` / `MixedFaultException` (generated adapter catches only the controlled `InvalidOperationException` on seed 13). No general automatic partitioner is built or required.
- MISSING-CALLBACK-1 evidence (judge from sources/IR/IL + saved traces, no reruns needed): capability shows kernel `native-eligible` with one ADAPTER_ROUTE to the bound declaration and `managedCaller` as managed-caller entry; descriptor binds Adjust blob 00010808 from the actual fixture dll. In both missing runs the generated managed caller is entered (LINK1, native stage 1 kernel-enter, stage 10 transition-enter) and the generated stub then executes its missing branch (stage 14 `transition-missing-callback-detected`) — distinguishing an executed runtime refusal from a linking error (the process reaches the kernel/stub), from a test-host guard (the handwritten host in `missing` mode creates no delegate/GCHandle/setter call yet still invokes the generated caller unconditionally; no HANDLE_ACQUIRED/CALLBACK_REGISTERED events occur while LINK1/stages do), and from a merely present IR branch (stage 14/15 actually execute in fresh processes for seeds 7 and 0; IR `missing.cb` contains trace 14 + `ret -2147483648` and no call to `%cb`, while `call.cb` contains the call).
- MISSING-CALLBACK-2 evidence: in missing runs there are no `CALLBACK_ADAPTER_*` or `FIXTURE_*` events (adapter/fixture/Triple invocation counts are all 0), so no callback body executed and — with the IR missing block containing no indirect call — the absent target was not attempted. After normal ABI return (stage 15 in native, then `LINK5_MANAGED_CALLER_MISSING_RETURN ... nativeReturned=true`) the caller produces exactly one refusal: one `MISSING_CALLBACK_OBSERVED` with `MissingGenerated.MixedMissingCallbackException`, code `-2147483648`, `afterNativeReturn=true`. It is distinguishable by code, exception type, LINK5 event name and trace stages from success (registered seed 7 → 49 via stages 11/2/3 and ordinary LINK5 return) and from a called-callback exception (registered seed 13 fault control: fixture throw → adapter catch `abiError=-2147483647` → stages 12/13 → LINK5 error return → exactly one `MixedFaultException`). No successful computation continues on the missing path (no stages 11/12/13/2/3; would-be results 49/7 explicitly not delivered) and nothing crashes (host exit 0, stderr empty, `RESULT=MISSING_CALLBACK_REFUSED`). Registration-check (`CALLBACK_NOT_REGISTERED`), native return (stage 15 / LINK5) and refusal handling (`MISSING_CALLBACK_OBSERVED`) relate to the same call: shared `callId=1`, single pid/osTid and matching seed across those events in each missing run.
- MISSING-CALLBACK-3 evidence: in registered runs the rooted delegate handle is acquired before the call, the native registration is cleared and the handle freed exactly once after the generated caller returns and before exit/final RESULT (observed in both success and fault controls). In missing runs no handle is ever created, so none is released: `handleAcquired=0`, `handleReleased=0`, `callbackCleared=0`, with one `HANDLE_NOT_ACQUIRED ... beforeExit=true` after last use — resources actually acquired before the refusal are released exactly once after last use, and releasing a never-created handle is neither required nor done. The preserved registered success and fault controls show the adapter route was not disabled wholesale. (The runtime thunk function pointer itself lives to process end per Context7 /dotnet/runtime; no broader thunk-release claim is made.)
- NOT proven and not to be credited: ordinary-caller acquire-denied behavior; sentinel non-collision over the full `Int` range (distinguishability is shown only for the exercised outcomes 49/7, `-2147483647`, `-2147483648` on the exercised seeds); containment of other exceptions (the adapter catches only the controlled `InvalidOperationException` type); concurrent ABA; cleanup under forced GC; a general automatic partitioner; production ownership syntax/FIR implementation. Results are limited to the exercised sample/seeds and environment (one bound adapter `Adjust`, whole-`val` shape, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Eligibility compile-time rejection is separate evidence (9/9 probes exit 1 with no outputs; `rejected-triple` reaches ELIGIBILITY_REJECT) and is not a substitute for the executed runtime refusal. Executor verification is verify49.py 163/163 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step49.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `1e86819116e5662c87a76aca41f5ca7c60d47afe97873695626adf3dd7bdd140` and its body binds `sha_src=aebd642475477d3a49635c414ed17e55063c51c74c395c17a5b03f658d970e37` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). Unlike Step 48, the Step 49 packet has no MISSING pin: `freeze_status49.py` existed before the packet builder ran and its packet pin (`0250a7a67ac719336cf9d887ff30037b3780220884397f5b5580f9d2f5070396`) is verified live below as part of all packet pins. This receipt's own builder `make_ready49.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. There were no first-failed runs in Step 49 (runner/verifier passed on first attempt), so no first-failed evidence exists to pin.

<!-- end CHECK handoff -->
