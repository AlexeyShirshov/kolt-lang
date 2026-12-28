# CHECK receipt — Step 43 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=43/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-43 freeze checkpoint pair (N=43/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2065284/2065284; mtimes 2026-12-28 04:31:48 +0500 / 04:31:48 +0500.
- Git: ahead 12 (steps 31–42 local commits, not pushed); only status file modified-uncommitted; no step-43 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2e05842b…cca042b4d52, superseding ac952d08… pair.

Proceed with independent CHECK of the frozen step-43 candidate (reverse-callback entry delay from regenerated analysis of saved traces, no re-measurement: in the forced series 229 attempts confirmed inside guaranteed windows across 153 pauses, median callback-entry delay 16,847,124 ns; baseline control sample median 128 ns; executor checks 54/54 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 43 READY (freeze pair attested by primary)

Packet kind: Step 43 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 43: ses_d462f9d77ffeoZ7pZMCW7OhLrW,
N=43/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step43-boundary.md sha256 aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7.
Boundary pair opened against: ac952d08cd96c1a08131d425b37c953f54b37dad4f7d5172cb61f4714dd62aeb.

## Candidate identity (exact files CHECK must judge)

- observation-step43.md a61a1d3d86cef80872129a53ae377af50d0778369ab23cd5bc1f29efc34e5f6d
- do-report-step43.md 1fee19a3639f4031d788b9043c9dc714290a01b1c6f0b02dd9cf831fabca13af
- samples/mixedsync.kolt cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb
- compiler/kolt_callback_native.py e8e4bcaea129aa17fa8dc23ebcf9aede840c45ce0b485a70f69f83fc70e6fc20
- bridge/bridge.c ff26cd143b6647f7f02d6d678d5ec2d3521d654c600c3470de249889529fe526
- fixture/SyncProbe.cs afdbca875df0e1afd3b12cbf3c342cc14262efeba3b40262c6808a45ec817c13
- fixture/InteropProbe.csproj 652f986a8d2bc70d925fd6b11ba86c43dddc889849cdfcd7f301edcf67b4d8a1
- host/Program.cs 679631bb8f7dc8651cae1bf71bcd2de7f70ef38107bcc8b3c82f4317bec46d2c
- host/CallbackHost.csproj 18356ae5f910311b7d39cf3b98138f7fcd87f6b6d0639ca4687ea60f66a4d9ea
- inspector/Program.cs 269729fa8b59cf3e7cd946fba9b4d8b1ee5a5093eaff81bb9bb474d516adc7d9
- inspector/Step43Inspector.csproj 0493f3103fbfae92e1dada8c3810115f8243a9faa2b2edce112be82beebdd780
- run_step43.py dcf4cea78f30d61fdad62c719f7cfc4ada752e679ddb3703835f449bd85a31d5
- analyze43.py 4fbb291d95d7ccc2f85ef882aa3426fe24b05ae1ed81acb43157f760ab95fc32
- verify43.py f0c9bff4d3f60487aeedcacc6df5eed78be56b153e5d30355a9bc34e4b40a991
- collect_compat43.py 8942d3fe56a0dab5d4a1b7dc02f2051661227ed159f115369c8286a2ebdaedbc
- build/mixedsync.ll 27383161967886ffe4d529793b93514ba58e542013354f7e08170eb41935abba
- build/libcallbacksync.so ee3d4ebcf0180e9f034dec90fd837f506b149779619ae82fac7e51c735d57304
- build/generated/ManagedCaller.cs 41cc99cd264d47812246f7221e748723a05eebadb3601cd8505789257d13c8ca
- build/metadata-descriptor.json 9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574
- logs/analysis43.json 10ee4682dcbc04cda4dd9c67855ec878eccd686c97283e876c31855d86695407
- logs/analysis43-summary.log 48b1d9edc80b8c92103fb023ec1cd1e64e02a1994bf156235627b8a27a5ad1ce
- logs/verify-step43.log 9d1555f2937980add173d511375e79a2ee4bc60bb3ee7f2b25dff3226db995c9
- logs/compat-step43.log bdbc8522c1d16c3fc08ba466be9642275314eb1e49294e3abb1cd6ba33606f19
- logs/task-start-compat-step43.log 2e750d23b230bf8faf91bbb54af22b8170450622b67fc6cae7e445fcce49048a

## Evidence index

- runs/r{1..5}-{control,forced}/ (10 cells: run.log wrapper with argv/exit+summary, decode.log, raw.nettrace, events.csv, anchors.csv, clocks.csv, calls.csv stored pairs; denominators totalCalls in summary lines)
- logs/host-verify.log 1013796736f519b53108465ca338b8652cab5d330b03e62f2580132e3921310a (seed7=49, seed1000=6007, stages 1,10,11,2,3 x2)
- logs/stampcost-1..3.log (empty/Stopwatch/stamp ns per op medians)
- logs/il-inspector-generated.log 53b03678cd420a93feb0e44084f8c8559778b6046f931f9fb163ba574d54cccc + logs/metadata-inspector-generated.log 97f45683c7b072a795d1ed7e6fb8046236898c4302723b3086ce65e8762a1fe8 (ordinary P/Invoke, no SuppressGCTransition)
- logs/il-inspector-host.log 6c4814fe4e597e1ebb7ce535d558c25bf8e10e209d77c8848c1d9fdb945ddcb5 (host invokes only generated caller; callback via generated setter; no kernel P/Invoke)
- logs/metadata-inspector-fixture.log c3fe753e5b162733cc2150e1e3d1dd785d365a693f0b897e36881c8b92746da7 (Adjust blob 00010808)
- logs/generated-managed-source.log d6602ea959055c45d766259a5c176c3d4a932fec80feadf65490a014da50bde2
- logs/unsupported-summary.log d30c0f9042dae80d7863593e5796674319481cc3b2be4c243d0a3c8057a1577b (8 expected-negative probes exit 1 no output)
- logs/first-failed-v1/, logs/first-failed-v2/, logs/first-failed-v3/, logs/first-failed/ (preserved failed measurement constructions with causes)
- logs/env-*.log, logs/build-*.log, logs/compile-*.log, logs/opt-verify-mixedsync.log, logs/prior-pins.log, logs/artifact-manifest.log (argv/env/exit identities, pinned LLVM14)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- CALLBACK-TIME-1: sample byte-identical to accepted Step 40 sample; successor compiler emits generated caller + kernel + stub from it; executed metadata (inspector logs) shows ordinary P/Invoke Cdecl without SuppressGCTransition and a real reverse-P/Invoke callback registered via the generated setter; stage order in host-verify; identical seed/result in both series; differences from #62 stated in observation §2.
- CALLBACK-TIME-2: recompute from runs/*/events.csv+anchors.csv+clocks.csv+calls.csv: guaranteed inner windows [SuspendEEStop+ehi, RestartEEStart+elo] (event width <=1577ns), whole attempt interval strictly inside required for confirmed (229 in 153 windows), edge-uncertain 16 counted separately, GC.Collect elapsed never a window; blocking confirmed by suspend pairs + gen deltas == forcedCalls; verify43.py independent recount 54/54.
- CALLBACK-TIME-3: delay = entry mark (first callback instruction) minus attempt mark (generated stub immediately before reverse call), ns per callback with confirmed entry: forced-confirmed p50 16847124 (n=229), control baseline sample p50 128 (n=58735 of 58648617, systematic sampling disclosed); clock width <=40ns, stampcost ~24ns/op reported; entry-after-restart dominance stated, not equated to remaining pause; control gen-0 observed only, not claimed GC-free.
- Compatibility: verify43.py + collect_compat43.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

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
===== frozen PLAN step43 boundary (verbatim) =====
# PLAN — открыть шаг 43: задержка входа в managed callback при forced GC

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 42 закрыт (`N=42/r=1/n=2/3`), чистый HEAD `e1cf6e623dc50ece767aa1bbcdbf2d21eb3cf46a`. Приняты наблюдения native progress внутри подтверждённых GC-пауз, не точное число итераций на краях пауз и не задержка callback. Шаг 40 подтвердил смешанную цепочку функционально. Ни его трасса, ни разница `+5.943 нс/вызов` шага 41 не являются замером reverse P/Invoke.

## Результат и приёмка шага 43

**Одна парная серия по `105-S2`: измерить задержку от нативной попытки reverse P/Invoke до первого наблюдаемого входа в managed callback, с forced blocking GC и без неё.** Это замер входа в callback, а не времени его тела, полного round trip или чистой стоимости CLR transition.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-CALLBACK-TIME-1` — из `105-S1`, `105-S2` | В обеих сериях исполняется одна и та же сгенерированная из Kolt цепочка `managed → native → managed → native → managed` с одинаковой нагрузкой и проверенным результатом. Вход в native остаётся ordinary P/Invoke без `SuppressGCTransition`; измеряемый callback — реальный reverse P/Invoke. Указать отличия от методики #62. | Артефакты и события связывают попытку вызова, managed entry, возврат в native и итог для managed caller. Это отличает замер настоящего callback от заглушки или двух независимых вызовов. |
| `105-CALLBACK-TIME-2` — из `105-S2` | В forced-серии подтверждена фактическая blocking collection и хотя бы одна попытка reverse P/Invoke **внутри подтверждённой managed-паузы**. Для того же вызова фиксируется первый наблюдаемый вход в managed callback. | Метки, снятые при исполнении, связывают попытку и вход с одним callback и окном паузы на общей либо откалиброванной временной шкале. Границы вызова `GC.Collect` не заменяют границы паузы. Попытки на неопределённых краях окна не засчитываются как подтверждённое перекрытие. |
| `105-CALLBACK-TIME-3` — из `105-S2` | Для обоих режимов приведена задержка в **нс на callback с подтверждённым входом**: от отметки непосредственно перед reverse P/Invoke до первой наблюдаемой отметки в managed callback. Указаны число пригодных наблюдений, разброс, погрешность сопоставления часов и вклад измерительной обвязки. | Сырые пары меток, классификация относительно GC-пауз и знаменатели позволяют воспроизвести сравнение. Работа внутри callback и возврат из него не входят в интервал. Неразличимый эффект отмечается как неубедительный, а не нулевой. |

**Условия сравнения:** повторные серии после прогрева на одной сборке, с одинаковыми границами измерения и входами. Компиляция, startup и подготовка вне измеряемого вызова исключены. Контроль без принудительной GC не объявляется свободным от обычной GC. Порога задержки или ускорения нет. DO выбирает инструменты и способ получить перекрытие, CHECK — доказательство; рецепт фиксирует фактические команды, версии, target и exit codes.

**Остаётся открытым:** отдельная оценка transition overhead, batch crossover, `lend` / `lend mutable`, eligibility и containment исключений на отказных путях. Замер callback не доказывает безопасность конкурентного cleanup под GC или ABA. **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=42 → N=43` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 43 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 43 candidate at N=43/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): 105-CALLBACK-TIME-1..3 over one paired 105-S2 series measuring delay from the native reverse-P/Invoke attempt to first observable entry into the managed callback, forced blocking GC vs no-forced-GC control, on the same Kolt-generated managed->native->managed->native->managed chain (sample byte-identical to accepted Step 40; successor compiler emits generated caller + kernel + transition stub stamping the attempt immediately before the reverse call; ordinary P/Invoke Cdecl without SuppressGCTransition per executed metadata; callback a real reverse P/Invoke). Executor-reported results to judge, not to presume: forced blocking confirmed by 881 SuspendEEStop->RestartEEStart pairs and gen deltas == forcedCalls per run ([172,183,183,176,167]); 229 attempts strictly inside guaranteed inner windows across 153 pauses (edge-uncertain 16 counted separately, never as overlap), confirmed-in-pause entry delay p50 16847124 ns (min 198164, p99 185009571, max 250105515); control baseline sample p50 128 ns (n=58735 stored of 58648617 calls, storage rule disclosed, denominator asserted); entry-after-inner-end p50 16214317 ns reported honestly (dominated by post-restart entry under 32-thread load, not equated to remaining pause). Clock-matching width <=40ns; event anchor width <=1577ns; stampcost stamp() p50 23.646815 ns/op.
- Limits preserved: no isolated transition-overhead price claimed, no batch-crossover claim, no lend/lend mutable claim, no eligibility claim, no failure-path exception-containment claim, no concurrent-cleanup-safety-under-GC claim, no ABA claim. No-forced-GC control observed gen deltas [0,0,0] over recorded spans only, not presented as no-GC-occurred. No delay/speedup threshold exists in the frozen contract. Results limited to this host/runtime, 32-worker phases, and the disclosed pair-storage sampling rule. 105-S2 remains open beyond this series; #105 whole is not accepted by this step.
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step43.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `63b20fd21a1b010947a707e360b6b72d8536d6cea5bb4101e58d19bebbcff2c4` and its body binds `sha_src=2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy scripts `freeze_status43.py` and `copy_checkpoint_freeze43.py` are packaging bookkeeping likewise created after the packet pins; this receipt's own builder `make_ready43.py` is likewise post-packet packaging. Portability beyond this host is not established.

<!-- end CHECK handoff -->
