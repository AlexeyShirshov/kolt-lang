# CHECK receipt — Step 42 recheck READY (corrective freeze pair attested by primary)
READY for independent RECHECK: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=42/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-42 corrective-attempt checkpoint pair (N=42/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: affc35771ac13e2e539ba2694e85eaf00b1bf6bee68d272e27989592a646a6d7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2022141/2022141; mtimes 2026-12-28 04:15:06 +0500 / 04:15:06 +0500.
- Git: ahead 11 (steps 31–41 local commits, not pushed); only status file modified-uncommitted; no step-42 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to affc3577…92a646a6d7, superseding 4da599ad… pair.

Proceed with recheck of step 42 (attempt n=2/3): all affected windows enumerated from saved traces; median strict lower bound corrected to 27,392 (previous 27,393 withdrawn), mark-less windows classified only within the proven scope; numeric inconsistencies in the report fixed; no re-measurement performed. No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 42 recheck READY (corrective freeze pair attested by primary)

Packet kind: Step 42 corrective candidate freeze, READY recheck receipt (corrective freeze pair attested by primary; dispatch independent recheck from this receipt). Sole writer Step 42: ses_d4644cb92ffebeKsKrXOtnm6v2,
N=42/r=1/n=2/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step42-boundary.md sha256 928d3f0ca77eaf76c87c7d5062d837918dab96d7af1abfd397d14b7a9ac3ff74.
CHECK r1 not accepted at n=1 (check-report-step42-r1.md 790393b6aad06613eed180cb25ba413ce7e806d5981165c9f76694ab32fd5c0f); corrective scope: keys step42-no-mark-classification, step42-iteration-bound-endpoints (evidence round 1, step42-iteration-bound-endpoints-observation.md bb518d41a48311d04630f62366b6ecd7e34b6b545768aae58221c5d99432fb30), step42-report-numeric-consistency. n=1 snapshots preserved (n1-snapshots/manifest.log 2cdcff8625f0c18aebcad938ff1d1a888a8bf5bdd0036cde67891b7defcc06db).
Boundary pair opened against: bf1c63d58d796f902950cce7dd72739bd6ff478ddd2a12d10e6a1a770f7b4177; n=1 freeze pair corrected against: 4da599addc6be0bf70ea2b4b7b0b0afbf9c5d85fd7fed64f125a5414c4926816.

## Candidate identity (exact files CHECK must judge)

- observation-step42.md 94059b5daa94f8b18aa948948eed5980bf1458dc3d3a1c0f3e184c972a7f1688
- do-report-step42.md cb089fc7e2f84e9809bea1b95bf7aa9f8c23e271193f3c7f46ec71d76163fcaa
- src/kernel.ll a3759598f7343ffd6ff8571ee3a8de896d73cb19114381ad3a134896f72bee4a
- src/stamp.c 949a56846a6b16a5511749259c47d36d4605372cd12f2156ae3a661ec8e04263
- host/Program.cs 587539bd521916fbb242981f861aa26d85222e7f5e1772d6b62a1e949ac5492d
- host/host.csproj 79ec3368cda9ecb347baf22670dd745b16fa940db828ffd8de800bccdfc46eaf
- inspector/Program.cs 122d8667f3766df075de081e36c17665e786179a71ef73cf3e965168692dfd90
- run_step42.py 451ca7bc49faf3bb9c2192a6aa6bfd31cf9c5193b593cbb52227651b179539fe
- analyze42.py b90449b54e983a8117af39851631544ef08b5dbdd9bbc3f3bf0ec0ce2203111d
- verify42.py 9f2a0a3ae4b85133a3f0328f2e6edc5d2ba7ff7026bae8572c9aabd14ae0bc06
- analyze42_n2.py 15fde3d4ddf5c8a6cdba8de3a15ac4b6770ec40b5d32d5460c04df4b92340220
- verify42_n2.py 408c827b872e94303712f7aa4fe366923c0c39aee92cd4f46f6dc38ec07061d7
- logs/analysis42.json ad39a6f196085ec565e19ce46d4b10df4e5cc6a74e463c62219b4f7c72dc6652
- logs/verify-step42.log 286825b012f2b8fdc88ea7dd152d27dc17039e818779dd75ae04221ac7504821
- logs/endpoint-proof-step42.csv 7658750e1389222db5cc884c74b5f088ff0bd27fdc81a8d683b0aebe48dc17d9
- logs/endpoint-summary-step42.log 9379f4d5dbcb0ca94edb607f5a7f5c46608889b6354e5725122781594c617b51
- logs/analysis42-corrected-summary.log eec853e8ff1bc776491a4199b8da0a90e0f4b67683aafc21853a7e6b740a2d44
- logs/verify-step42-n2.log 02e34c1938eaaf5e5580c17d65bd15c756d939bb2fdb114cca6f68944ba12cc2
- check-report-step42-r1.md 790393b6aad06613eed180cb25ba413ce7e806d5981165c9f76694ab32fd5c0f
- step42-iteration-bound-endpoints-observation.md bb518d41a48311d04630f62366b6ecd7e34b6b545768aae58221c5d99432fb30

## Evidence index

- runs/r{1..5}-65536-{control,forced}-{managed,native}/ (20 cells: run.log wrapper with argv/exit+summary line, decode.log, raw.nettrace, events.csv, anchors.csv, clocks.csv, points.bin 2048 batches x 259 int64)
- logs/host-timing-equivalent: logs/host-verify.log 7c9aa725142d32c0512cbda81a36bfc1f38716d5dcc8ba5bb50ec34506166e64 (managed=native=native-unstamped, n=256/4096/65536)
- logs/stampcost-1..3.log (instrumentation impact, stamped vs unstamped blocks)
- logs/inspector-host.log 34344f1e51f4b1d2c3a7900d61c6a685faf6de2a5f8efece33377f01d1de9a54 (ordinary P/Invoke metadata, suppress-typeref-count=0)
- logs/il-inspect.log abd58f3adcfe2d691564983170495011d7b7f9b55ccc440dddb9a0b541cde4d9 (ManagedKernel body in measured host.dll)
- logs/analysis42-summary.log bad72c69569b7a4996706b92160d808a83e4c7cf0fd32a31e6f71957ce728cdd (original n=1, preserved)
- logs/endpoint-run-n2.log c8daea65790bfe7b30a7020c7c83304a44a3bb430189bea03e3c90daf0bc7320 (analyze42_n2.py exit 0 on saved traces)
- n1-snapshots/manifest.log 2cdcff8625f0c18aebcad938ff1d1a888a8bf5bdd0036cde67891b7defcc06db (n=1 candidate/report/evidence preserved pre-edit)
- logs/first-failed-smoke.log, logs/first-failed-verify42-v1.log, logs/first-failed-verify42-v2.log (preserved failed attempts)
- logs/env-*.log (dotnet/gcc/trace/opt/llc/llvm-config/python/cpu/git identities), logs/build-*.log (argv/env/exit per build, pinned LLVM14)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- GC-PROGRESS-1: audit/rebuild kernels via run_step42.py logs; confirm IL body in the
  measured host.dll (il-inspect.log), LLVM IR body, identical verify results vs Python
  model, in-kernel marks in both kernels, ordinary P/Invoke metadata (inspector), and
  the stated differences from #62 methodology in observation-step42.md.
- GC-PROGRESS-2: recompute from raw runs/*/events.csv+anchors.csv+clocks.csv+points.bin:
  guaranteed inner windows [SuspendEEStop+ehi, RestartEEStart+elo] (per-cell event
  widths native-forced <=1449ns, overall <=1455ns / native-clock <=40ns), strict-inside
  mark counting, forced blocking confirmed by Gen2 deltas + forcedCalls (not GC call
  elapsed time); managed-forced 0 marks as negative control. (Met at n=1; recheck only
  if the corrective recomputation disturbs it.)
- GC-PROGRESS-3 (corrective focus): audit logs/endpoint-proof-step42.csv against raw
  points.bin for every affected window — 19 no-mark windows with rigorous upper bound
  0 inside the inner window (adjacent final mark k256 before L, next batch start >= R),
  the single one-mark window with rigorous LB 0 (counted-mark evidence only), and the
  corrected rigorous median LB 27392 (stamp-gap/final-mark semantics); check corrected
  numerics (managed-forced inner p50 472158ns, per-cell clock maxima, stampcost
  per-mark units native +17.054 / managed +15.585 ns); control comparable intervals and
  natural-collection wording as at n=1.
- Compatibility: verify42_n2.py compat vs a35bd10c25993937e578e981adc92c2c908fc7a4
  (diff confined to .pdca/); baseline make verify-frontend exit 0 32 passed at task start.
  Kernels/timing artifacts unchanged from n=1 by hash (verify42_n2 checks).

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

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
===== frozen PLAN step42 boundary (verbatim) =====
# PLAN — открыть шаг 42: измерить native progress в паузе forced blocking GC

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 41 закрыт (`N=41/r=1/n=2/3`), чистый HEAD `8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd`. Принят baseline **без принудительной GC**. Разница `+5.943 нс/вызов` при batch 0 включает различия обвязки, а checkpoints после повтора не показывают прогресс внутри паузы. Шаг 41 не переоткрывать и не использовать его числа как сопоставимый контроль без проверки границ замера.

## Результат и приёмка шага 42

**Одна парная серия по `105-S2`: измерить, сколько работы нативное ядро выполняет внутри подтверждённой managed-паузы forced blocking GC, и сопоставить с прогоном без принудительной сборки.** Это отдельный замер native progress, не замер transition overhead, callback delay или batch crossover.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-GC-PROGRESS-1` — из `105-S2` | В режимах с forced blocking GC и без неё используются эквивалентные allocation-free IL/native kernels, одинаковая проверяемая нагрузка над заранее выделенным storage и сопоставимые отметки прогресса **внутри ядра**. Native-вход — ordinary P/Invoke без `SuppressGCTransition`. Отличия от методики #62 указаны. | Артефакты IL/LLVM, результаты и записи условий запуска отличают эквивалентное исполнение от разной нагрузки, аллокаций в kernel или checkpoints, снятых только после возврата. |
| `105-GC-PROGRESS-2` — из `105-S2` | В forced-серии подтверждены фактическая blocking collection и перекрытие **managed-паузы** с исполнением native batch. Метки прогресса соотнесены с подтверждённым интервалом паузы на общей временной шкале либо с проверенной погрешностью сопоставления. | События runtime либо эквивалентное свидетельство установят окно остановки managed-исполнения. Время между вызовом и возвратом запроса GC само по себе не считается окном паузы. Метки до или после окна не доказывают прогресс внутри него. |
| `105-GC-PROGRESS-3` — из `105-S2` | Для подтверждённых окон указаны длительность в нс и наблюдённый прогресс в **итерациях на паузу**; если метки дают только нижнюю оценку, она так и обозначена. Контроль без принудительной GC показывает прогресс в явно сопоставленных интервалах работы с той же обвязкой. | Сырые timestamps, номера итераций, число повторов и охват позволяют проверить расчёт. Отчёт отличает наблюдённый прогресс, наблюдаемое отсутствие прогресса и неубедительный случай из-за разрешения меток или неопределённой границы. |

**Семантика замера:** повторные серии после прогрева; одинаковые входы, выбранная нагрузка и границы учёта, с проверкой результата. Компиляция, startup, подготовка storage и сверка результата не входят. Указать влияние измерительной обвязки и замеченные естественные сборки в контрольной серии; «без forced GC» не означает «GC не было». Порога ускорения нет.

DO выбирает способ наблюдать GC и прогресс, CHECK — доказательство. Рецепт фиксирует фактические команды, версии, target и exit codes. **Остаются открытыми:** отдельная оценка transition overhead, callback/re-entry delay, batch crossover, `lend` / `lend mutable`, отказные пути и остальные критерии #105. Этот результат не доказывает безопасность конкурентного teardown под GC или ABA. **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=41 → N=42` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 42 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen CORRECTIVE Step 42 candidate at N=42/r=1/n=2/3 for RECHECK (first CHECK at n=1 was `not accepted`: 105-GC-PROGRESS-1/2 met, 105-GC-PROGRESS-3 unmet; pinned `check-report-step42-r1.md`). Corrective fixes applied at n=2 (fix 1 for each key, no recurrence recorded yet, recheck pending): (a) `step42-no-mark-classification` (confirmed at n=1) — all 19 native-forced windows without strictly counted marks enumerated in `logs/endpoint-proof-step42.csv` with rigorous upper bound 0 iterations inside the guaranteed inner window (previous-batch final mark before L, next batch start >= R); the n=1 blanket absence wording is withdrawn outside that scoped proof and mapping-width slivers outside inner windows are not established either way. (b) `step42-iteration-bound-endpoints` (unverified at n=1; evidence action round 1, scout observation pinned) — rigorous bound recomputed from saved traces with stamp-gap/final-mark semantics: median corrected 27393 -> **27392** (with-progress 30209 -> 30208), labelled median of per-window rigorous bounds; the single one-mark window has rigorous LB 0 (counted-mark evidence only). n=1 values 27393/30209 appear in this receipt only as labelled withdrawn history. (c) `step42-report-numeric-consistency` (confirmed at n=1) — managed-forced inner quantiles corrected to machine values (p50 472158 ns; n=1 table's 474960 was the outer quantile), per-cell clock maxima corrected (overall event width <=1455 ns, native-forced <=1449 ns), stampcost per-mark units corrected per kernel (native +17.054 ns/mark, managed +15.585 ns/mark). No re-measurement was performed; kernels/timing artifacts/raw traces unchanged by hash; n=1 candidate preserved in `n1-snapshots/`.
- Executor-reported corrected results to judge, not to presume: native forced 425/444 confirmed guaranteed-inner windows with strictly-inside marks (51206 marks, inner duration p50 493454 ns, rigorous iterations-per-pause lower bound median 27392); managed forced negative control 449 windows / 0 marks; no-forced-GC control 0 confirmed windows with Gen0/1/2 deltas 0 over measured loops (observed only) and comparable D=493454 ns intervals at p50 1458 native / 1446 managed marks.
- Limits preserved: no separate transition-overhead claim, no callback/re-entry delay measurement, no batch-crossover claim, no lend/lend mutable, no failure-path claim, no concurrent teardown-safety-under-GC claim, no ABA claim. No-forced-GC control is not presented as no-GC-occurred. No speedup threshold exists in the frozen contract. Results are limited to batch 65536, this host/runtime, and stamped kernels. 105-S2 remains open beyond this series; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step42-n2.log` was written after the pending n=2 packet was built in the same corrective dispatch, so it is not among the packet pins; its current sha256 is `c1920125dc85c1b425dde511034d4fbc17ae9a9e2ef31d1bf7bbf953535cae5c` and its body binds `sha_src=affc35771ac13e2e539ba2694e85eaf00b1bf6bee68d272e27989592a646a6d7` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status42_n2.py` and `copy_checkpoint_freeze42_n2.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready42_n2.py` is likewise post-packet packaging. Portability beyond this host is not established.

<!-- end CHECK handoff -->
