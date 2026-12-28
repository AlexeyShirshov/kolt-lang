# CHECK receipt — Step 56 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=56/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-56 freeze checkpoint pair (N=56/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2d2bebba4e01712329361f66db4262a4c567fe7d7d906c40f6db43ad5661152a (identical on both copies, primary-computed)
- cmp exit 0; sizes 2678914/2678914; mtimes 2026-12-28 07:48:33 +0500 / 07:48:36 +0500.
- Git: ahead 25 (steps 31–55 local commits, not pushed); only status file modified-uncommitted; no step-56 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2d2bebba…5661152a, superseding 399442f5… pair.

Proceed with independent CHECK of the frozen step-56 candidate (all four combinations before/inline × -2147483647/-2147483648 delivered as successful payload after exactly one claim/resume following confirmed yield; executor checks 206/206 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 56 READY (freeze pair attested by primary)

Packet kind: Step 56 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 56: ses_d457770efffe65G7l0dtSXEpGx,
N=56/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step56-boundary.md sha256 af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a.
Boundary pair opened against: 399442f55e882848a137d6b05ed071f13a93b065b825b556aeffd77f9d644003.

## Candidate identity (exact files CHECK must judge)

- observation-step56.md 16bdea24dd1eb65132417637957b528ed88bb0de31b7b3adbf03fa291a649e2a
- do-report-step56.md 53e5c8895676e1ff565804aacf658a4ac0767118dddb25e0b2b695b58bd2e965
- samples/migrationawait.kolt 40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4
- compiler/kolt_async_outcome.py 4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf
- bridge/bridge.c b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383
- host-handoff/Program.cs 5678eac4d7c86c1143459be924a324f8d2030f0fdabedc5d8dddbd6c8a664378
- host-before/HandoffBeforeHost.csproj 98e04cea177a8625b13626fac1541c4f78a02944bd5b2332553f38a232c0260c
- host-inline/HandoffInlineHost.csproj b673a33e7d2fb93704f6652ec8ac94e66fe2758434a50cdf6e2e9fc272c09f96
- host-completed/HandoffCompletedHost.csproj 0e0f78b10fc24ea116b1f530347449e9526e0b98bbcad4f48185b7e253f3f21e
- inspector/Program.cs 8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb
- inspector/Step56Inspector.csproj e5eb1325a5f8a8e33b9c94436d1ba9a00bc4285300cbaff0c6a5c9fd609caa55
- fixture-pending/Reader.cs 534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91
- fixture-inline/Reader.cs f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27
- fixture-completed/Reader.cs 7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3
- build/migrationawait.ll eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57
- build/migrationawait-lowered.ll 9ed54f43fd4dddde54ac5ed162b05a3acac258e9f24ea738f7eda46e408ca4eb
- build/async-capability.json e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b
- build/migrationawait.o cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5
- build/libasyncoutcome.so c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a
- run_step56.py c42b4e82119e0c1ccbd16fb4ab2ff38dcc91eacea2581a9a634596a5fdba08f0
- verify56.py 565e35f2c1b3d7257a9a33505a6ea362d88080a47e2fd265bbe092b69c455c76
- collect_compat56.py 0318cd369f8937b1bca5ccd167f81536588fcb5ea925f91bb909b579ffc86e69
- open_status56.py 5098a7ee95c1c891e0685453529a071047be3153e04e34b0d995f8834f8434d7
- transform56.py 12b6d7149bbb9555d8ba3db5ab3b86f9e9ac8ea590e5f02d11c56f3bab8eb62b
- fix_runner56.py 804b8000a80a348db481263cbeffe114cefc6b99afd17b2d9bb2c483fdcb2c28
- fix_verify56.py 57fe827bc0892ef496237f3c975626d854c065a882a5a476c4819264371d5323
- freeze_status56.py 3fc24c648335c021cb18f0875bce2191898dc9345771c208ff98ca3bcb269f99
- copy_checkpoint_freeze56.py 29eb01b93bbbca1deb2f706cd139a747b409788a6401051ca6f01d4791135b56
- build_packet56.py e6c701524ea79b745a12f78e9b5c56cdc72d0f137d1f0858e423d85404210063
- logs/run-before-minus2147483647.log 9166bef4624b394e09f7a42d2247100f3a9bd5aeceff9421fc9a36c0d9df9b3a
- logs/run-before-minus2147483648.log be98d145610fcc779a88fb1eea39f06723f9cf1faba210fe635ef9aa2166495e
- logs/run-inline-minus2147483647.log dfea9097cc94e285cda54609d9fb4efce5e618d3ec64cc0a51e95a5053534720
- logs/run-inline-minus2147483648.log 8a73fe928c0e7729db2deb37e48e40668187fb8c62b6c1b5770d1ba6db34df41
- logs/run-after-seed7-gate35.log 9f2af7673c4e4add41831cfcf5557e093dda562b85af91ccdab3fb8bab817c99
- logs/run-fastcompleted-seed7.log 2ee286649feca3f69e23c3e258c9398ae04967959a5d3b12ffebe787bce7a732
- logs/run-obtain-001.log 70da8649078265493630f3334b4d45a332bddaf56d0c6bf69318975afc345c53
- logs/verify-step56.log 4b77fc1e9461007578f708214d4c584c4b641a0eb631aa82cab757b8d9d07494
- logs/compat-step56.log c20243ba651a0012c4a166f92f47c9d81403eb7cb1826bdad2e73b241480b840
- logs/task-start-compat-step56.log d38714d7956ab38ca9e0903414aa365be2c689d3cca25a71f0b726c60c545f25
- logs/predecessor-pins.log 4f4d43f8c8bf8b3bbebe2a1077dcefb418eef71506f92989f1ed83cfce8873c2
- logs/metadata-blob-compare.log d1e7091dfa4fdfc1cc2b7285938d6c564bbfa0c7d53f6b4c85b1f7e8de985b35
- logs/unsupported-summary.log c30273856eca4656ca3788a3ac27e40f80fc496532682bb74675a1b6c654de7f
- logs/first-failed-runner/run-before-minus2147483647.log cb5157f56472507d3b9aae58a90c4fa1095c8c88e2947a12646abc399a79aab3
- logs/first-failed-runner/summary.log 87d4c108337f247f51425a45f7777dd0e791cacad3c36292f4677208d260f48b
- logs/first-failed-verify/verify-step56-first.log 628bfc099e1e86a68d5349ba8715190f390446778b5700d01088adf5ebebbf7c

## Evidence index

- logs/run-before-minus2147483647.log + logs/run-before-minus2147483648.log (fresh processes exit 0: TASK_QUERY completed=False -> CONTINUATION_REGISTERED antecedentCompleted=False continuationEnterSoFar=0 -> HOST_YIELD_OBSERVED Pending/outcome=0/acked=0/claim=0 probe_before seq=1 on A -> HOST_GATE_COMPLETED_BEFORE_ACK gateValue/completeRet=1/taskState=Completed/acked=0 on A -> CLR_CONTINUATION_ENTER pool thread osTid!=A same handle/taskId/token -> RESUME_TRACE stage=4 outcome=1 acked=0 claim=0 resume_count=0 -> HOST_DEFERRED_OBSERVED outcome=1 acked=0 continuationOutcome=1 -> HOST_YIELD_ACK -> stage=6 claim=1 origin=2 resume_count=1 -> TASK_RESULT_EXTRACT result=gate -> stage=2 result=payload -> HOST_ACK_RETURN ack_outcome=0 ack_payload=payload -> HOST_RESUME_OBSERVED tokenResult=payload -> RESULT result=payload cont_outcome=1 cont_payload=0 destroys=2 tokenRelease=1/0 -> HOST_RETIRED_PROBE outcome=2 dummy stage=13 x2 claim unchanged)
- logs/run-inline-minus2147483647.log + logs/run-inline-minus2147483648.log (fresh processes exit 0: TASK_QUERY completed=False pending branch -> REGISTER_INLINE_GATE_BEFORE gateValue/taskCompletedBeforeGate=False -> REGISTER_INLINE_GATE_DONE gateRet=1/taskCompletedAfterGate=True, all on A same handle/token -> CLR_CONTINUATION_ENTER osTid=A strictly before CONTINUATION_REGISTERED (continuationEnterSoFar=1) -> stage=4 outcome=1 acked=0 claim=0 on A before HOST_YIELD_OBSERVED -> HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> HOST_DEFERRED_OBSERVED inlineAlready=True -> ack stage=6 origin=2 -> extract=gate -> stage=2/HOST_ACK_RETURN payload outcome=0 -> same cleanup/retired probes)
- logs/run-after-seed7-gate35.log (payload 42 outcome=0 origin=1, ack deferred stage=5) + logs/run-fastcompleted-seed7.log (result 42 claim=0 bridgeRegister=0, no continuation — ordinary fast path distinct from inline pending branch) + logs/run-obtain-001.log (Task-only)
- build/migrationawait.ll (identical to Step 55) + build/migrationawait-lowered.ll (identical except ModuleID path line; verifier-checked) — both entries define void with i32* payload.out/outcome.out, entry stores 0/2, claim deferred stores 1, finish stores result/0, no -2147483647/-2147483648 literals in claim/entry segments, resolve_handle+stale_trace first in both entries; bridge/bridge.c byte-identical to accepted Step 39/55
- host-handoff/Program.cs (gate-parameterised derived host: delegate void out payload/outcome, classification by outcome only, no sentinel names, pending CompletePending(_gateValue) x3, HOST_START/gate logs/RESULT gateValue, inline same-thread and before pool-thread Expect checks)
- logs/metadata-inspector-*.log + logs/metadata-blob-compare.log (resolved TypeRef identity equal across pending/inline/completed fixtures); logs/unsupported-summary.log (tampered/no descriptor exit 1 no outputs); logs/nm-lib-migrationawait.log (kolt_resume_token/kolt_token_ack_yield/caller exported)
- logs/first-failed-runner/ (first runner pass: hosts exit 0 with target payloads, runner taskId/pin bugs) + logs/first-failed-verify/verify-step56-first.log (204/206, CONTINUATION_REGISTERED header-prose match) with fix scripts fix_runner56.py/fix_verify56.py
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step56.log (206/206 PASS); logs/compat-step56.log + logs/task-start-compat-step56.log; logs/predecessor-pins.log (Step 39/55 pins + Step 56 byte-identical copies)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- EARLY-PAYLOAD-1: before — registration completes with antecedent pending, yield observed Pending/unacked, gate completes on A before ack, real CLR continuation on a pool thread (same handle/taskId/token) publishes via native trampoline stage=4 outcome=1 dummy with claim/resume 0 (active frame not resumed), deferred observed before the ack call. Inline — generated code first observes the Task pending (TASK_QUERY completed=False), gate runs inside the still-unreturned registration callback on A, ExecuteSynchronously continuation enters on A strictly between gate-done and CONTINUATION_REGISTERED (continuationEnterSoFar=1) and publishes stage=4 outcome=1 before the registration mark returns and before HOST_YIELD_OBSERVED prints the genuine suspension return; same-thread TIMING distinguishes inline from the completed fast path (register=1, claim origin=2 later, query False; fast control register=0/claim=0) and from another thread's callback landing between registration marks (osTid=A, host CHECK_PASS same-thread expect, entry strictly inside the registration call window).
- EARLY-PAYLOAD-2: in each of the four runs, after confirmed yield (probe_before seq=1 on A, same child frame/token), the single ack claim (stage=6 origin=2 resume_count=1) resumes that same generated frame exactly once; the resume segment extracts the actual Task result (gate -7/0, same rooted handle) and adds the frame-saved seed; the native caller receives the extreme payload with success at the native-result boundary (stage=2 result=payload, HOST_ACK_RETURN ack_outcome=0 ack_payload=payload, HOST_RESUME_OBSERVED tokenResult=payload, RESULT result=payload); live reprobe returns outcome=0 with claim/resume still 1/1 (no repeated delivery, no lost wakeup — deferred event/ack ordering observed in trace).
- EARLY-PAYLOAD-3: rooted GCHandle/task, token and child frame stay identical from probe_before through extract and probe_after (seq=1/1, tokenChildNow==child) until cleanup after resume observation; destroys exactly 2 (child+parent, repeats guarded/refused in trace), tokenRelease 1/0, handle release exactly once (second release refused/Missing); post-closure opaque-handle probes on both entrances give outcome=2 dummy via stage=13 generation resolution before state access with retired claim unchanged and no additional resume/destroy/result; events are sequential in each checked run (no concurrent resume/destroy, no retired-token access after release beyond the refused probes).
- Compatibility: verify56.py + collect_compat56.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start. Step 56 library/compiler/bridge/sample/fixtures byte-identical to accepted Step 55 (verifier pins + lowered-IR ModuleID-only diff), so Step 55 after/fault/cancel acceptance is preserved by identity; Step 56 adds only the gate-parameterised harness and the four early-ordering extreme runs.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready56.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a.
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
===== frozen PLAN step56 boundary (verbatim) =====
# PLAN — открыть шаг 56: прежние sentinel-значения в `before` и `inline` handoff

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 55 закрыт (`N=55/r=1/n=1/3`), чистый HEAD `ffeb25ab1bf4f48fa2e885c033b6979a33c86ba8`. Успешные результаты `-2147483647` и `-2147483648` приняты для `after`. На том же ABI восстановлены `before` и `inline`, но только с результатом `42`. Ни одно из этих свидетельств не подтверждает крайние значения в ранних порядках.

## Результат и приёмка шага 56

**Одна проверочная серия из четырёх сочетаний:** `before` и `inline` × успешные `-2147483647` и `-2147483648`. Во всех случаях фактический Kolt `await` доставляет значение как данные, а не как ответ `deferred` или `retired`.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-EARLY-PAYLOAD-1` — из `105-P2`, `105-D1..2` | В `before` реальный CLR continuation публикует исход после регистрации, но до подтверждения yield. В `inline` тот же Task, исходно наблюдавшийся pending, даёт inline completion внутри ещё не вернувшегося вызова регистрации. В обоих случаях прямой native trampoline принимает исход, не возобновляя активную frame. | События при запуске связывают Task и token с границами регистрации, публикацией и фактическим acknowledgement. Они отличают inline от обычного completed fast path и от callback другого потока, случайно пришедшего между метками регистрации. |
| `105-EARLY-PAYLOAD-2` — из `105-T`, `105-P3`, `105-E1`, `105-D2` | В каждом из четырёх сочетаний после подтверждённого yield единый синхронизированный claim приводит к одному resume той же сгенерированной frame. Продолжение использует сохранённое состояние и результат Task. Нативный вызывающий получает ожидаемое крайнее значение с исходом **success**, без потери пробуждения или повторной доставки. | Generated IR и трасса связывают deferred до acknowledgement, claim, фактический resume и успешный payload **на границе нативного результата**. Значение только в managed fixture или строка лога без фактической доставки не проходят. |
| `105-EARLY-PAYLOAD-3` — из `105-P4`, `105-E2`, `105-D2` | Rooted handle, token и frame остаются действительными до последнего использования. Cleanup однократен, без concurrent resume/destroy или обращения через retired token в проверенных запусках. | События владения и освобождения привязаны к той же операции и наблюдаются до выхода процесса. Команды, версии, target и exit codes позволяют воспроизвести серию. |

DO выбирает способы управлять completion и подтверждать исполнение; CHECK — доказательство. Сохраняются обычный fast path, Task-only и прямой CLR → native путь без ожидания, polling, libuv wakeup или Kolt scheduler. **Эта серия не переносит приёмку миграции A→B на `before` или `inline`**, не доказывает concurrent ABA, cleanup под forced GC или containment других исключений. Все исходные требования сохраняются; **#105 остаётся открытым.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=55 → N=56` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 56 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 56 candidate at N=56/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one verification series of four combinations — `before` and `inline` × successful `-2147483647` and `-2147483648` — where in all cases the actual Kolt `await` delivers the value as data, not as a deferred or retired response. The candidate library is rebuilt in `build/` from compiler/bridge/sample sources byte-identical to accepted Step 55, and the rebuilt `libasyncoutcome.so` is byte-identical to the accepted Step 55 library (sha256 `c424b4a9…6199a`); pre-IR is identical, lowered IR differs only in the ModuleID path comment line. Only the managed handoff harness changes: `host-handoff/Program.cs` is derived from the accepted Step 55 round-1 host solely by parameterising the gate (`<seed> <gate>`, expected `seed+gate`, `gateValue` logged at registration/publication boundaries and in RESULT, plus explicit continuation-thread identity expects); ordering logic is unchanged. Seed/gate pairs are the accepted Step 55 after pairs: `-2147483647` = seed `-2147483640` + gate `-7`, `-2147483648` = seed `-2147483648` + gate `0`.
- EARLY-PAYLOAD-1 evidence (judge from saved runs/host/IR, no reruns needed): `before` — generated code registers the continuation while the Task is pending (`CONTINUATION_REGISTERED antecedentCompleted=False continuationEnterSoFar=0`), confirmed yield is observed `Pending/outcome=0/acked=0/claim=0`, the gate then completes on owner A before ack (`HOST_GATE_COMPLETED_BEFORE_ACK gateValue=<gate> completeRet=1 taskState=Completed acked=0`), and the real CLR continuation on a pool thread (`osTid` != A, same handle/taskId/token) publishes through the direct native trampoline as `RESUME_TRACE stage=4 outcome=1 acked=0 claim=0 resume_count=0` — the outcome is accepted without resuming the active frame, no extract occurs before ack, and `HOST_DEFERRED_OBSERVED` precedes the ack call. `inline` — the generated code first observes the same Task pending (`TASK_QUERY_COMPLETED completed=False`, the pending branch, not the completed fast path), the gate completes inside the still-unreturned registration callback on A (`REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False` -> `REGISTER_INLINE_GATE_DONE gateRet=1`), and the `ExecuteSynchronously` continuation enters on A strictly between gate-done and the `CONTINUATION_REGISTERED` mark (`continuationEnterSoFar=1`, host same-thread CHECK_PASS), publishing `stage=4 outcome=1 acked=0` before `CONTINUATION_REGISTERED` returns and before `HOST_YIELD_OBSERVED` prints the genuine suspension return (`Completed/outcome=1/acked=0`, `HOST_DEFERRED_OBSERVED inlineAlready=True`). That window plus `osTid`=A distinguishes inline from the ordinary completed fast path (fast control: `bridgeRegister=0 claim=0`, no continuation, query completed) and from another thread's callback accidentally arriving between registration marks.
- EARLY-PAYLOAD-2 evidence: in each of the four runs, after the confirmed yield a single synchronized claim (`RESUME_TRACE stage=6 claim=1 origin=2 resume_count=1`) leads to exactly one resume of the same generated frame (probe_before/probe_after seq=1/1, `tokenChildNow` equals the child captured at yield); the resume segment uses the frame-saved seed and the actual Task result (`TASK_RESULT_EXTRACT result=<gate>` exactly once, same rooted handle, `completed_before_extract=True`) and the native caller receives the expected extreme with success at the native-result boundary (`stage=2 result=<payload>`, `HOST_ACK_RETURN ack_outcome=0 ack_payload=<payload>`, `HOST_RESUME_OBSERVED tokenResult=<payload>`, `RESULT result=<payload> cont_outcome=1 cont_payload=0` — the early continuation trampoline itself returned deferred dummy, the ack claim delivered the payload). No lost wakeup or repeated delivery: deferred/already-deferred is observed before ack in every run, the live reprobe returns `second_outcome=0` with claim/resume still 1/1, and there is no `stage=5` deferred-ack trace in the four early runs (single claim origin=2 on ack).
- EARLY-PAYLOAD-3 evidence: rooted handle (`allocRoots=1`, single release after resume), token and child frame remain the same identities from probe_before through extract to probe_after and remain valid through last use; cleanup is exactly once (child+parent destroys=2 with guarded repeats refused in trace, tokenRelease first=1/second=0 bridgeTokenRelease=1, second handle release refused); after closure the opaque identity presented as-is gives retired refusal on both entrances (`HOST_RETIRED_PROBE resume_outcome=2 ack_result=2` dummy payloads 0, `RESUME_TRACE stage=13` x2 before state access, retired claim unchanged 1/1) with no additional resume/destroy/result. Events in each checked run are strictly sequential in the trace (no concurrent resume/destroy, no retired-token access beyond the refused probes).
- Preservation evidence in the same candidate/library: `after` seed7/gate35 exit 0 payload 42 outcome=0 origin=1 with deferred ack stage=5; fastcompleted exit 0 result=42 claim=0 bridgeRegister=0 with retired outcome=2; obtain Task-only exit 0; direct CLR continuation -> native C ABI path without waiting, polling, libuv wakeup or a Kolt scheduler in all runs. Fault/cancel controls were NOT rerun in Step 56; they are preserved only by byte-identity of compiler/bridge/library to accepted Step 55 (where fault `-987654321`/outcomeKind=2 and cancel `-987654322`/outcomeKind=3 were accepted) and are not credited as new Step 56 evidence.
- NOT proven and not to be credited: transfer of A→B migration acceptance to `before` or `inline` (explicitly excluded by the PLAN; probe_after on the ack caller in early orderings is not migration evidence); concurrent ABA or pool-slot reuse races (retired control is sequential post-closure presentation only); cleanup under forced GC; containment of other exceptions; other payload pairs/orderings or exhaustive Int enumeration (independence rests on the separate outcome channel plus the four exercised extreme deliveries); timing/speed (not measured). Results are limited to the exercised scenarios and environment (Step 55 two-channel prototype chain, pending/inline/completed fixtures with equal resolved Task<int> identity, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 absolute paths with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify56.py 206/206 PASS exit 0 over saved artifacts (first runner failure preserved under `logs/first-failed-runner/` — hosts already exit 0 with target payloads, runner-only taskId/pin fix in `fix_runner56.py`; first verifier failure preserved under `logs/first-failed-verify/` at 204/206 — verifier-only newline-anchored `CONTINUATION_REGISTERED` search fix in `fix_verify56.py`, candidate unchanged); compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step56.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `662deca62ac62093c4f29f9f656d2de62fdfe0157b5af47cf3e7857ea40f0f71` and its body binds `sha_src=2d2bebba4e01712329361f66db4262a4c567fe7d7d906c40f6db43ad5661152a` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 56 packet has no MISSING pin; `freeze_status56.py` (sha256 `3fc24c648335c021cb18f0875bce2191898dc9345771c208ff98ca3bcb269f99`) and `copy_checkpoint_freeze56.py` (sha256 `29eb01b93bbbca1deb2f706cd139a747b409788a6401051ca6f01d4791135b56`) were authored alongside the packet builder but are not packet pins; their current hashes are verified live at packaging and disclosed here. This receipt's own builder `make_ready56.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. The two failed first attempts are preserved under `logs/first-failed-runner/` and `logs/first-failed-verify/`; disclosed in the observation.

<!-- end CHECK handoff -->
