# CHECK receipt — Step 44 evidence round 1 READY (freeze pair attested by primary)
READY for independent recheck: the round-1 freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen round-1 packet hash and every pin carried in the frozen round-1 packet before assembling this receipt (mismatch would hold packaging). Counters N=44/r=1/n=1/3 from status. Packaging only: candidate, status, counters and raw timing unchanged, no reruns, no edits, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-44 evidence-round-1 checkpoint pair (N=44/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 40c2223dc7ba42410493c5751e41ff673618c5349d014495c29af6c6251e4b4b (identical on both copies, primary-computed)
- cmp exit 0; sizes 2114891/2114891; mtimes 2026-12-28 04:51:35 +0500 / 04:51:35 +0500.
- Git: ahead 13 (steps 31–43 local commits, not pushed); only status file modified-uncommitted; no step-44 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 40c2223d…e4b4b, superseding d4c91bdf… pair.

Proceed with recheck of step 44 (evidence round): observation bound to the frozen build — path selection happens once per repetition, and per-iteration work outside the call matches across pairs by saved IL/machine-code observations except callee and local pointers; residual caller-loop difference bounded, stub/pinning/call-site kept inside the headline estimate; no re-measurement performed. No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 44 evidence round 1 READY (freeze pair attested by primary)

Packet kind: Step 44 evidence round 1, READY recheck receipt (round-1 freeze pair attested by primary; dispatch independent recheck from this receipt). Sole writer Step 44: ses_d461e7536ffeOKdhfr61lILsX2,
N=44/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step44-boundary.md sha256 05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839.
Frozen candidate unchanged (evidence-only round 1, counters unchanged, no timing/product reruns or rebuild):
observation-step44.md 7055b7a943ff743a5087fbdcdf00ef23a56868b17d150c8cbf9ea71308771d2d; do-report-step44.md fc4ed4ef335daf5eea65d2beb984a3a6ca2abeccc80342953ab17011d649be0a;
check-packet-step44-pending-attestation.md a766e39b85696162f475ec670eea4445815f1bcd8c852138d6179297f1ccbfd7; check-receipt-step44-ready.md c75ea08a30fb89c3f497cc69470cf28fe0f96a88e72b472b58a3443f176d434d.

## Round-1 finding and evidence identity

- Finding: step44-batch0-caller-loop-attribution (105-TRANSITION-2 unverified at CHECK r1; arithmetic/headline confirmed, caller-loop work comparability not established).
- check-report-step44-r1.md f9ea7171397a777eeb93be26b13dd7bee164bf5cf4d374f499b54de407fc09ea (literal CHECK source pinned verbatim; verdict not accepted, route CHECK -> DO evidence-only round 1)
- scout-step44-batch0-caller-loop-round1.md e67ef7dc4823aee378435c31b9b45662d685acd822e4d2900bf837fcd6befbc3 (literal scout source pinned verbatim)
- step44-batch0-caller-loop-attribution-round1.md 59441686c991b3f1a03c1661a1658640a56a5334baef45ed81c6e95f65694b75 (round-1 evidence observation: IL + objdump enumeration, denominators/hashes recomputed, residual bound, inseparable lump and unobservable JIT aspects explicit)
- caller_loop_inspect44.py 32b1483a7ebf4dad29fe38ca8829f38740628e36407fab3643c08c46daa5cb69 (read-only inspection driver; no candidate rebuild/reruns)
- logs/callerloop-ilspy-host-il.log 39e48441171c80dec05bae335b289b9b41a550193a2c997737c9309aa62dbf6c (IL of saved host.dll sha256 b4f7a11c402bca345a37c3f12ffa462a7bc3f69a3d08c1b4e26aa1bae9e858b5)
- logs/callerloop-objdump-control-main.log 32edcbf3273674ae69e0e60206153802dd13a24c68aa0f3bfe4724781a4c3da9 (objdump -d main of saved control sha256 bcf028630a2b9f3413e5d82145897aed791ae919e21bb49bdc1a7e2ce54484fe)
- logs/callerloop-nm-control.log fdfc763b558813936149620ae6a1df91468456a601a839a0c63fe25c7d28257b
- logs/callerloop-inspection-summary.log 708833557e159c61ff2c04d54f3f45662c1786d96275e58ac9e9ffdbec27cc85 (24 packet pins re-verified, denominators 61x2, batch0 kernel/headline recomputed, mempty-nativeempty quartile interval)

## Frozen candidate identity (re-emitted pins, recomputed at packet build)

- observation-step44.md 7055b7a943ff743a5087fbdcdf00ef23a56868b17d150c8cbf9ea71308771d2d
- do-report-step44.md fc4ed4ef335daf5eea65d2beb984a3a6ca2abeccc80342953ab17011d649be0a
- src/kernel.ll 37cf1aa15ec6243f66b0a46eb7733d5bdd009f094f01ffff7991ba1c9af037b9
- src/empty.c 58f2d2977abb226fb61611afda513b13285c1b54a6e1459a05b0183341690d8d
- src/control.c 7117eddb062a1af819dae8956d9208f541de6ceb1c4bbf933e1d2b445210932d
- src/calibrate.c 256e1743cac20680c68ab7846867ef37565d82e1e968ad0156a0e0e78e6885e5
- host/Program.cs 028c234b4626610a3409bad45ed52ed480d3a71534c9e08569ad7b555bece735
- host/host.csproj 5b9cda797c553088e12d6174cee1bc2a61785956677ec4f74320b7287a5daac9
- inspector/Program.cs 843bbca24ad7b8f621b311e8505fe8aa8d0d997a027a77afc5389b0d656f8e62
- calibrator/Program.cs 5f9d5d46681c6d10b57483216194ef69db89d1254007e1103ba51a440be4c8df
- run_step44.py 6ce05cdd41067548caad3eb65985822580c32ae088f0c7ff8db9aed0f358b407
- run_calibration44.py fc9b166ba37e6329427b644f21a1496a6f6b48ef1e4c19a667f1f56379a2c4fd
- run_inspector44_v2.py fe40fbaa6aab55baca6ebb79344ea430e9dfb36b455c51f3c12ad4fb53ac2dde
- analyze44.py f34c550ca1a87c1809aa28f7d2b68234782f3b74df94385db397d2180038b518
- verify44.py 72c81d2478e58a85447819c0cf7b2c0fd35a9cc77779e701269ed03b5932b329
- collect_compat44.py ebe11354e7c42ca41eec44229bdcc1709d580d8c3562a4f670e37ef6a675949b
- diag44.py ed69d4c5d1fbce4c366a89d49c565492bcd783c370266b22620fa720da5b33a1
- build/kernel.o fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92
- build/libsyncbase44.so d649a1a2a0ea6e2f14cfc50a77d0631d2f2f676ad47a1ff3eecd0aa085e26e3d
- logs/analysis44.json f516de2d3025c094899c1fa324077fdf496c6e64cc42efbfc8ec64219eefcf09
- logs/analysis44-summary.log db4dc832e208bc6d33358bcb5604be40ea7289522a3133ec11c0dabc663ac345
- logs/verify-step44.log d7857cb6e21fff4538c558256eefd78a4261978245a2670569085780d01fd037
- logs/compat-step44.log 0b4f291aaaae8170fd136b7b94661906d27ff5019a4b1cc43d8a2fdeefd1575a
- logs/task-start-compat-step44.log 6b8d062dc6153d583795f18a1e9925225727651a7a28f507b305a381d0609db0

## Proving route for recheck (CHECK owns the verdict)

- Finding step44-batch0-caller-loop-attribution: judge from preserved artifacts enumerated in the round-1 observation — IL of saved host.dll (path selection branches before loop heads, once per rep; pinvoke/mempty loop bodies identical outside call by opcode sequence/count, differing only in local slots and callee token; ManagedEmpty body ldarg.1/ret) and objdump of saved control main (selection cmp/je once per rep before loops; nativebatch/nativeempty loop bodies identical 6 outside-call instructions in same registers, differ only in callee and buffer-address materialization mov rdi,r12 vs lea rdi,[bufE]). Residual bound: per-rep dispatch amortized over 200000 calls/rep at batch0; native kernel_term interval [-0.422,+0.293] ns/call bounds native loop+kernel-entry difference; managed JIT machine code is NOT preserved and not claimed identical — stub/pinning/marshaling/GC-transition/call-site lump remains explicitly named inside headline. Candidate, counters and raw timing unchanged; verify the 24 pins and denominators above independently.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN — verbatim from frozen pending packet)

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
===== frozen PLAN step44 boundary (verbatim) =====
# PLAN — открыть шаг 44: выделить стоимость обычного P/Invoke-перехода

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 43 закрыт (`N=43/r=1/n=1/3`), чистый HEAD `2977177ad358008b5e2314969513d8b53ce834cb`. Приняты наблюдения задержки входа в reverse callback, не причинная оценка эффекта GC для произвольного вызова. Шаг 41 дал `+5.943 нс/вызов` при batch 0, но не отделил переход от обвязки и различий циклов вызывающего. Принятые шаги не переоткрывать.

## Результат и приёмка шага 44

**Одна воспроизводимая оценка добавленной стоимости обычного перехода managed → native → managed без принудительной GC**, отдельно от работы ядра, цикла вызывающего и reverse callback. Это отдельный срез `105-S2`, не повтор сравнения полных путей из шага 41.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-TRANSITION-1` — из `105-S2` | Измеряемый вызов проходит через ordinary P/Invoke **без** `SuppressGCTransition` и возвращается обычным путём. Контроль использует то же сгенерированное native-ядро и эквивалентную работу без managed/native перехода. Настройка, выделение storage и reverse callback не входят в измеряемый участок; ядро в нём не выделяет память. | Артефакты и результаты запусков связывают workload, действительный ABI-вызов и проверенный результат. Это отличает контроль перехода от сравнения разной работы IL и LLVM kernels. |
| `105-TRANSITION-2` — из `105-S2` | Добавка выражена в **нс на один завершённый вызов через границу и обратно**. Вклад работы ядра, цикла вызывающего и измерительной обвязки отделён либо ограничен настолько, чтобы было ясно, какую часть результата можно отнести к переходу. Неотделимый вклад stub или wrapper назван явно. | Записанные при замере интервалы, число фактических пересечений границы и сопоставимые контрольные наблюдения позволяют проверить атрибуцию. Разность полных длительностей с несопоставимыми циклами не засчитывается как изолированная стоимость перехода. |
| `105-TRANSITION-3` — из `105-S2` | Приведены повторные наблюдения после прогрева, условия сравнения, разброс и предел различимости. Если переход не удаётся отделить от остаточного вклада в пределах точности, отчёт даёт обоснованные границы или отмечает результат как неубедительный, а не подставляет ноль. | Сырые измерения, знаменатели, калибровка и отмеченные помехи позволяют проверить вывод. «Без forced GC» не означает отсутствия обычной GC. |

DO выбирает средства измерения и контроль, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. Порога ускорения нет; результат характеризует проверенную ABI-границу, а не универсальную стоимость внутренней операции CLR.

**Остаётся открытым:** batch crossover и полная сравнительная приёмка `105-S2`, включая применимые условия forced GC; `lend` / `lend mutable`, eligibility и containment исключений на отказных путях. Этот замер не подтверждает concurrent ABA или cleanup под forced GC. **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=43 → N=44` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 44 с `pdca-dotnet`.**

## Ready recheck scope and known limits (judge transparently)
- Ready recheck scope is the frozen Step 44 candidate at N=44/r=1/n=1/3 PLUS evidence round 1 for finding `step44-batch0-caller-loop-attribution` (candidate, counters and raw timing unchanged; evidence-only round, attempt not spent, no timing/product reruns or rebuild). Prior CHECK r1 (pinned verbatim in this receipt's packet pins: check-report-step44-r1.md) was not accepted: 105-TRANSITION-1 met, 105-TRANSITION-2 unverified, 105-TRANSITION-3 met, backward-compatible met; headline arithmetic +8.181 ns/call [+6.250, +10.938] confirmed, but caller-loop work comparability for batch0 was not established by the original verifier. Scout round-1 observation is pinned verbatim (scout-step44-batch0-caller-loop-round1.md). Round-1 executor evidence (step44-batch0-caller-loop-attribution-round1.md, bound to the frozen build by read-only inspection: saved host.dll sha256 b4f7a11c402bca345a37c3f12ffa462a7bc3f69a3d08c1b4e26aa1bae9e858b5 IL via ilspycmd, saved control sha256 bcf028630a2b9f3413e5d82145897aed791ae919e21bb49bdc1a7e2ce54484fe objdump main; 24 packet pins re-verified, denominators 61x2 recomputed) to judge, not to presume: path selection happens once per repetition in both environments (managed IL which brtrue/bne.un before loop heads; native cmp/je before loops) with no per-iteration dispatch; per-iteration work outside the call is identical by opcode sequence/count at IL level for pinvoke vs mempty (3 ldloc args, call, stloc result, counter increment, head compare/branch; only local slots and callee token differ; caller loads only the buffer reference, ManagedEmpty body is ldarg.1/ret) and identical in 6 outside-call machine instructions/registers for nativebatch vs nativeempty (mov edx,r13d; mov rdi,r12 vs lea rdi,[bufE]; add r14d,1; call; mov esi,eax; cmp/jne), differing only in callee and buffer-address materialization. Residual bound as reported: per-rep dispatch amortized over 200000 calls/rep at batch0 (<=0.005 ns/call even at a gross 1000 ns/rep bound); native kernel_term interval [-0.422, +0.293] ns/call bounds native loop+kernel-entry difference; cross-environment empty parity batch0 mempty-nativeempty median -0.018 ns/call, quartile interval [-0.579, +0.328] (supporting only; each empty control is subtracted within its own environment).
- Limits preserved for recheck: managed JIT machine code is NOT preserved (host.dll carries IL only), so identity of generated managed loops is NOT claimed; register allocation/spill/loop-rotation aspects of the JIT realization are unobservable from preserved artifacts. The inseparable P/Invoke stub / blittable-uint[] pinning / argument-result marshaling / ordinary GC-transition / runtime-check / call-site lump remains explicitly named inside the headline estimate (not set to zero, not separately priced); the diagnostic suppress contrast does not by itself prove a pure internal GC-operation price. No universal additive transition constant for kernels with work is claimed (batch16 +0.733 [+0.067, +1.824]; batch256 +1.664 [-6.526, +9.094] INCONCLUSIVE bounds, not zero). No batch-crossover claim, no full 105-S2 claim including forced-GC conditions, no lend/lend mutable claim, no eligibility claim, no failure-path exception-containment claim, no concurrent ABA claim, no cleanup-under-forced-GC claim. No-forced-GC is not presented as no ordinary GC (observed current-thread alloc/gen deltas zero over 1098 measured intervals only). No speedup threshold exists in the frozen contract. 105-S2 remains open beyond this slice; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-round1-step44.log` was written after the round-1 pending packet was built in the same DO dispatch, so it is not among the round-1 packet pins; its current sha256 is `6e88b50753d939f507efda391866214dfa7bded5a5084147efb171af77cb4be5` and its body binds `sha_src=40c2223dc7ba42410493c5751e41ff673618c5349d014495c29af6c6251e4b4b` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The round-1 status/copy/packet scripts (`evidence_round1_status44.py`, `copy_checkpoint_round1_44.py`, `build_packet44_round1.py`) are packaging bookkeeping likewise created around the round-1 packet; this receipt's own builder `make_ready44_round1.py` is likewise post-packet packaging. Portability beyond this host is not established.

<!-- end CHECK handoff -->
