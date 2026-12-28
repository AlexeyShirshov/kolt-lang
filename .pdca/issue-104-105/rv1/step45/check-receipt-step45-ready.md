# CHECK receipt — Step 45 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=45/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-45 freeze checkpoint pair (N=45/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2159554/2159554; mtimes 2026-12-28 05:10:12 +0500 / 05:10:14 +0500.
- Git: ahead 14 (steps 31–44 local commits, not pushed); only status file modified-uncommitted; no step-45 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to adfa6574…cfe6d027d12, superseding e4acb13e… pair.

Proceed with independent CHECK of the frozen step-45 candidate (batch crossover: resolved difference only for batch0 — +6.197 ns/batch without forced GC and +8.010 with forced GC; all non-zero batch sizes inconclusive, so NO crossover is established in either mode and none must be interpolated; executor checks 35/35 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 45 READY (freeze pair attested by primary)

Packet kind: Step 45 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 45: ses_d460e5d8cffelGdlR1wV4Tp6fq,
N=45/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step45-boundary.md sha256 236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2.
Boundary pair opened against: e4acb13e3fc56f011b1ced8b08dd7795055e7367b33b033e0c5d39fa68558bd2.

## Candidate identity (exact files CHECK must judge)

- observation-step45.md 6edeaffaf622c5c4247ed57b654665df7252539e9d341aa9b90f0ff3ac995302
- do-report-step45.md 12a8b848f7712fc7ac9d0a43123ca28dbd92a9b236f5e3cbe3717a27eb53dd2d
- src/kernel.ll a2b3163c936971918fbce9a85384017bee9bdba9515d03511361eb5483c1f0ff
- src/kernel-stamped.ll 3243b801ebac3a10967d64c222db74727fd32fd41fa159532bfba06b3da5bdd8
- src/stamp.c a2d4ed97df3691540e7cc89f05a60d5f94fe4d5c81a83008498ca479492e1061
- timing/Program.cs 7443967ab2b72f8cdd225d46edb3d113001138d0787380d97a3ee150571a8fd3
- timing/timing.csproj f5f4d548a8d3fdd201b377be05b258e3b8ea79abdcc3fd1b5173b265d5fb9d6c
- classify/Program.cs 432a2dcbb36855da0bd976a3cbdf5af7a1283e961f0658db4e5efb255b489ed3
- classify/classify.csproj 79ec3368cda9ecb347baf22670dd745b16fa940db828ffd8de800bccdfc46eaf
- inspector/Program.cs 9cc1c61ca71c8544a37c2e5ed42f2bafd4e05dfc99f1c2d0e4d606da185ef5e1
- calibrator/Program.cs 572759d2af70170d45bc2ef2df4782912a865716aacbbb4e71ffe3b82896e5b2
- run_timing45.py c4311f08735a1acdb3d04a9654d2ca6da39fadd579b75c0cd3acaa5ae23022ba
- run_classify45.py 94a983f13ae1d2eef8bb196817e81e6d11276f139b9b1ca92132ad2dc2581d14
- analyze45_timing.py d4827291bd7689ba8167db652d294e3d8aaa83b4c81a009c5ca0a55dd592ba58
- analyze45_classify.py 906c02ff657f3ea3d84a152a90e5bda55c6e9c359f9a9a0c56ed5a6de88dd304
- bootstrap45.py fb080a25f937333c17692571e49a74269eafd81e4ea44d02d4a357f5cb8eb72e
- verify45.py 7ab50e71eb780986137ff00034d95d499f88182e7fcca453971a5095473b2476
- collect_compat45.py 31a2f8cc5c7ca777f77e3686093d0abb7c3b2b22bfb53a8502be1b5e3d2653c5
- diag_classify45.py 48da798b27c902aa9d5703291cfc6148a170e0ca5897d3bab394c8e5a5fa2fe9
- open_status45.py 454fad47f63dabaf519a88a8bba365da97c25c30ebde43d78dd4d392052b6a84
- freeze_status45.py e69b0633b6397947d4009fa2ff84bfe929476d7d8d8c67bc0ea3e6fbeec2e14f
- copy_checkpoint_freeze45.py 3e6bf8459e1786d453950100a2ab3766e2ddf41d9de3a686ac95c23997c8a0c4
- build/kernel.o fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92
- build/libsyncbase45.so d649a1a2a0ea6e2f14cfc50a77d0631d2f2f676ad47a1ff3eecd0aa085e26e3d
- build/kernel_classify.o f67bc6e4604854e9af24d127e589064bd52febb6b1942b94499f859cebf7bbcc
- build/libgcprog45.so fc8ecc105c618da672706f58eb906d5180025df4635b8d9c2202716c082d0ae6
- logs/analysis45-timing.json f5efdd0e28e46880ec10f409228be648d6e04c2887f71c685d67da05075725df
- logs/analysis45-timing-summary.log 114e3c692422dc2cbdfe7c6f4a0d77c35d8d3cfb99797ae69e8069c0c353c23d
- logs/analysis45-classify.json 9a4b7adf79ba6a2d380b1c3cf1167e2b15e203f0fec3aef51c74daf3cfd9ee47
- logs/analysis45-classify-summary.log 0c5d77d82cf7aeaa1bee48e81027ad735e3359a9a7feaabe45a1538acdc9b3c7
- logs/bootstrap45.json f60559a5616a53faff5b852005a9bbc417727e9fd33b7f9710470ae8e0fd372b
- logs/bootstrap45.log 3c6132aeb91604a18cb7be8eb108c26ff407b7c6f6f5b2a7d5ece6348ee66d6d
- logs/verify-step45.log f7080cac4a1e906fa61919692e0ccfca811561486c75d678b5c9a35a79baa444
- logs/compat-step45.log d9ce54ec896267eaf3a6284f6133267087a03c470c47f302dd97556f0d7d7bdb
- logs/task-start-compat-step45.log 1db48d12c6da8dcc68c19c6fec7dd0f15bc92a7a5d97277cce66dc1c64913268
- logs/diag-classify45.log 8310471fe9c75a22a765b6408bdd9a31c38c4c89a492784f47b3749aa6327303

## Evidence index

- runsA/{control,forced}-run{1,2}/run.log (raw rep t0/t1 rows for both paths, alloc/gen/forced deltas, checkpoints; argv/env/UTC headers) + events.csv/anchors.csv/decode.log/raw.nettrace per run (3298/3306 forced suspend pairs == forcedCalls; control 0)
- runsB/r{1..3}-{size}-{forced,control}-{managed,native}/ (points.bin per-batch start/end + progress stamps, anchors/clocks/events, run.log gen/forced counters; 60 runs)
- logs/timing-verify-{1,2}.log (il == pinvoke == python model, all sizes), logs/classify-verify-{1,2}.log (managed == native == native-unstamped == model, marks=stride)
- logs/inspector-timing-host.log + logs/inspector-classify-host.log (executed metadata: NativeBatch ordinary PInvokeImpl rva=0, DllImport only, suppress-typeref-count=0 both; IlKernel NoInlining 0x8)
- logs/il-inspect-timing.log (one IlKernel + one NativeBatch call per loop; selection before loops), logs/il-inspect-classify.log
- logs/calibration45.log (pair median 21ns n=200000); logs/stampcost-{size}-{1,2,3}.log (stamped vs unstamped per size/impl)
- logs/nm-kernel-undefined.log (empty), logs/nm-kernel-classify-undefined.log (only stamp), logs/nm-kernel-symbols.log, logs/nm-kernel-classify-symbols.log
- logs/env-*.log, logs/build-*.log (argv/env/exit identities, pinned LLVM14 absolute paths + LD_LIBRARY_PATH); logs/first-failed/ (build v1, dll naming v2, analyzer assert note)
- logs/diag-classify45.log (direct scan: 0 band-only batches on checked windows)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- CROSSOVER-1: inspector logs (suppression absent everywhere), IL dump (single call per loop per path, IlKernel NoInlining not inlined), kernel bodies == accepted step41/step42 (verify45), verify equality vs python models in both subseries, checkpoint trajectories identical (timing mismatches 0), storage/setup/warmup outside measured intervals by construction. Recompute model values from verify logs.
- CROSSOVER-2: series A forced traces (pairs==forcedCalls, gen2 per-rep deltas, rep windows classification) + series B per-batch classification (inner/outer windows, batch interval classes, progress stamps strictly inside: native 60783 probes on b65536 vs managed 0; uncertain=0 observed with widths ≤1752ns event / ≤41ns clock; direct-scan diag). Control: A pairs 0, B confirmed-in-span windows 0 (2 pairs outside spans on small sizes recorded, not counted). GC outside a batch never counted for that batch (classification is per batch interval).
- CROSSOVER-3: recompute Delta table from runsA raw rows (verify45 35/35): primary quartile bounds resolve only b0 (+ both modes); all non-zero inconclusive; paired/bootstrap sensitivity (forced ≥4096 negative) is reported in observation/logs as secondary only — DO claims no crossover, no interpolation, no monotonicity. Denominators: 122 reps/path/size/mode and completed batches 122000000/30500000/4880000/244000/61000/15250.
- Compatibility: verify45.py + collect_compat45.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready45.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2.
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
===== frozen PLAN step45 boundary (verbatim) =====
# PLAN — открыть шаг 45: определить batch crossover с forced GC и без неё

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 44 закрыт (`N=44/r=1/n=1/3`), чистый HEAD `b0e56ada0a60f536feee31d1c1eaeedc534a9bf2`. Принята ограниченная оценка round trip без forced GC; batch 256 неубедителен. Ни эта оценка, ни native progress шага 42, ни callback delay шага 43 не устанавливают crossover.

## Результат и приёмка шага 45

**Одна парная серия по `105-S2`: сравнить стоимость эквивалентной работы managed/IL и native через ordinary P/Invoke по размерам batch, отдельно с forced blocking GC и без неё.** Результат — наблюдаемый интервал смены преимущества либо обоснованный вывод, что на проверенном диапазоне crossover не обнаружен или неразличим.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-CROSSOVER-1` — из `105-S2` | На одном указанном диапазоне размеров batch сопоставляются эквивалентные allocation-free IL и native kernels над заранее подготовленным storage. Native-путь использует ordinary P/Invoke без `SuppressGCTransition`. Входы, объём работы и проверка результата совпадают; отличия от методики #62 указаны. | Артефакты IL/LLVM, размеры batch и проверенные результаты связывают каждую пару с одинаковой работой. Неравнозначный дополнительный callback или работа обвязки не выдаются за разницу ядер. |
| `105-CROSSOVER-2` — из `105-S2` | Для обоих путей есть сопоставимые серии с принудительной blocking GC и без неё. В forced-серии подтверждены фактические паузы, а временные отметки batch и прогресса позволяют различить перекрытие работы с паузой, отсутствие перекрытия и неопределённые случаи. | Зафиксированные при исполнении окна GC и метки работы показывают, какие измерения действительно относятся к режиму с паузой. Сборка вне измеряемого batch не засчитывается как воздействие паузы на него. «Без forced GC» не означает отсутствия обычной GC. |
| `105-CROSSOVER-3` — из `105-S2` | Для каждого размера и режима приведена разница `Δ = время native через P/Invoke − время managed/IL` в **нс на завершённый проверенный batch**. Crossover заявляется только между измеренными размерами с различимыми противоположными знаками. При устойчивом одном знаке вывод ограничен проверенным диапазоном; при недостаточной различимости результат обозначен как неубедительный. | Сырые длительности, число завершённых batch, повторные наблюдения и границы неопределённости позволяют проверить знак и интервал. Нет интерполяции до мнимой точной точки, предположения о монотонности или сравнения несопоставимых серий. |

**Семантика замера:** повторные серии после прогрева, одинаковые границы от начала batch до возврата. Компиляция, startup, подготовка storage и отдельная сверка результатов исключены. Нулевой batch, если используется, — контроль вызова, не замер на итерацию. Указать разброс, влияние обвязки и неопределённость классификации пауз. Порог выигрыша не задан. DO выбирает метод измерения и размеры в пределах обоснованной серии, CHECK — доказательство.

Этот шаг не переопределяет оценки transition overhead, native progress или callback delay и не устанавливает общий причинный эффект GC. Полная приёмка `105-S2`, `lend` / `lend mutable`, eligibility, containment исключений на отказных путях и непроверенные границы concurrent ABA/cleanup под GC остаются открытыми. **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=44 → N=45` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 45 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 45 candidate at N=45/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-CROSSOVER-1..3 over one paired 105-S2 series comparing equivalent allocation-free managed/IL and native-via-ordinary-P/Invoke work across batch sizes 0/16/256/4096/16384/65536, separately with forced blocking GC and without it. Series A (headline): unstamped kernels in one process, IL NoInlining vs ordinary P/Invoke (no SuppressGCTransition anywhere, suppress-typeref-count=0 in both hosts by executed metadata), identical inputs/workload/boundaries (rep start to return, calls/rep 1000000/250000/40000/2000/500/125), 61 reps x 2 runs per path/size/mode (completed verified batches per path 122000000/30500000/4880000/244000/61000/15250), verify IL==PInvoke==Python model (x=1939088510, fnv=17200345779834422467), checkpoint mismatches 0. Executor-reported Delta (native via P/Invoke minus managed/IL, ns per completed verified batch, conservative quartile-difference primary bound): control b0 +6.197 [+6.053,+6.300] resolved+, b16 +0.163 [-0.268,+0.615], b256 +1.168 [-6.605,+9.740], b4096 +6.962 [-218.425,+207.932] (per-run sign flip), b16384 +29.451 [-375.072,+385.787], b65536 +128.544 [-1245.898,+1281.760] (per-run flip) — all non-zero inconclusive; forced b0 +8.010 [+7.698,+8.339] resolved+, b16 -0.343 [-2.756,+1.569], b256 +0.757 [-24.986,+18.286], b4096 -132.707 [-443.737,+217.514], b16384 -513.258 [-1923.622,+688.572], b65536 -4680.120 [-10809.590,+455.412] — all non-zero inconclusive under the primary bound. Secondary sensitivity is reported, not claimed: paired intervals resolve + at b0 both modes, + control b16/b256, - forced b65536 [-7875.372,-2437.036]; seeded bootstrap 95% resolves + control b0/b16 and - forced b4096/b16384/b65536. Zero batch is a call control, not a per-iteration measurement.
- Series B (classification, stamped step42-body kernels, 60 traced runs): actual pauses confirmed (series A forced suspend pairs 3298/3306 == forcedCalls, gen2 deltas in 1450/1464 reps; series B confirmed windows per cell 124..520); per-batch classification overlap/no-overlap by batch interval vs inner/outer windows with progress stamps (native stamps strictly inside windows: 0/0/2/708/11346/60783 probes for batches 0/16/256/4096/16384/65536; managed 0 everywhere); uncertain observed 0 in all runs at event widths <=1752 ns and native-clock widths <=41 ns (direct scan in logs/diag-classify45.log); a GC outside a measured batch is never counted for that batch; control confirmed windows inside measured spans 0 (2 suspend pairs outside spans on small control sizes, recorded). Overlap batch durations (p50 0.52-0.60 ms) are pause-remainder dominated and descriptive class Deltas are inconclusive; series B stamped durations are not the headline Delta (stampcost stamped/unstamped x1.85 at batch16 to x1.05 at >=4096, both paths). Glue series A: Stopwatch pair median 21 ns (n=200000), <=0.168 ns/batch, cancelling within Delta.
- Limits preserved: NO crossover is established in either mode under the primary bound and none must be interpolated (no exact point, no monotonicity assumption, no comparison of incomparable series); no winning threshold exists; this step does not redefine transition overhead (step 44), native progress (step 42) or callback delay (step 43), and establishes no general causal GC effect. No-forced-GC is not presented as no ordinary GC: observed deltas inside measured intervals only (series A control alloc/gen deltas zero over 1464 rep intervals observed; series B control gen deltas zero in measured spans). No full 105-S2 claim, no lend/lend mutable, no eligibility, no failure-path exception containment, no concurrent ABA, no cleanup-safety-under-GC claim. Results limited to this host/runtime/build. 105-S2 remains open beyond this slice; #105 whole is not accepted by this step. Compatibility: backward-compatible, isolated experiment only under .pdca/ (per frozen PLAN; baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step45.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `7b7cd6e7f441fbb68e0691cf7e6b33081e7a5b5193d8678a221a9f7ca1fee0d7` and its body binds `sha_src=adfa6574f6ac2be747c9cd5d99c75ec0a4cee6c10dd22f688bff5cfe6d027d12` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy/packet-builder scripts `freeze_status45.py`, `copy_checkpoint_freeze45.py`, `build_packet45.py` are packaging bookkeeping created after the packet pins were frozen in the packet list itself where listed; this receipt's own builder `make_ready45.py` is likewise post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Portability beyond this host is not established.

<!-- end CHECK handoff -->
