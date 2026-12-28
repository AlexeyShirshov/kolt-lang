# CHECK receipt — Step 46 READY (freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen-packet hash and every candidate pin carried in the frozen packet before assembling this receipt (mismatch would hold packaging). Counters N=46/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-46 freeze checkpoint pair (N=46/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2a61af33ff0cf226cbb2548e8737e60606045228b2b8a0f742b6bc3a9af6c12a (identical on both copies, primary-computed)
- cmp exit 0; sizes 2203790/2203790; mtimes 2026-12-28 05:25:36 +0500 / 05:25:36 +0500.
- Git: ahead 15 (steps 31–45 local commits, not pushed); only status file modified-uncommitted; no step-46 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2a61af33…a9af6c12a, superseding dcba6395… pair.

Proceed with independent CHECK of the frozen step-46 candidate (scoped lend semantics: shared access reads the source buffer without writing; mutable access changes the same buffer in place; a stale token after scope closure is rejected without access to freed memory; executor checks 59/59 as reported). No commit before acceptance; no push/PR without fresh approval.

# CHECK receipt — Step 46 READY (freeze pair attested by primary)

Packet kind: Step 46 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt). Sole writer Step 46: ses_d45fb3529ffeSalawUMRsYliVU,
N=46/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step46-boundary.md sha256 a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf.
Boundary pair opened against: dcba639545a59e74708a07012ecc59479b12055de88b441afaacc1728d746882.

## Candidate identity (exact files CHECK must judge)

- observation-step46.md 6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576
- do-report-step46.md bf8ff4d8317a826669353dfc9569747fabb64b44b3bd1ff8f2380cb90d9360dc
- samples/lendbuf.kolt 65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef
- samples/u-await.kolt 3f13fb1e69aaf99c0b7cd1fb913fc4c16d7734e131956f561314dc047f36bbbd
- samples/u-unannotated.kolt 7556697a9422e003129474afb6c2c8d8c5850463ba2aa84e6aac55142cc4a60e
- samples/u-managed-local.kolt bf50afcbd606ac683dc1890cb2d1ba2141473bcb1325124355408155a7453dc7
- samples/u-arg-mismatch.kolt 9a897ac4627a02b4e32e6cc45e3dc026307cba9453fa50163364ba58639b9b29
- compiler/kolt_lend.py e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77
- guard/lendguard.c 4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806
- host/Program.cs d2b7d6aa8374218e9145de0ef90efce480ffd6f285a74034cd96e3ec3e300231
- host/LendHost.csproj 005e60323f9cff9c7fa69f38105526437d4b82582d80abfe23b67d92bbcab7cc
- inspector/Program.cs a183771fefee1fdc43afba7960acc9130936991e8ca9629dce2a169cfec672be
- inspector/inspector.csproj 6e1f4086621fda91f84afa991f52a8b41692c56b25f91253d695aadf628ff417
- build/generated/LendGenerated.cs 6d02a5a6a3c4b12d254ec3bacec7d9fec9d91649a7bb82ea1a3533076ef11b1c
- build/generated/LendGenerated.csproj 7076667e5c3599104828447a2769e83886c5bc611505b418c41aac1d6d938660
- build/lendbuf.ll 198fe60868d9e2e5f968be81aadf7fdd606840bb2f386828034fa26e72601295
- build/lendbuf-capability.json e11ba2a88246035aa520234174ffbd344a0737f31541211b2fbeca8926e4d4de
- run_step46.py 4fa1615ef6fa8ea5fc5cce7693c42e90cf43664a4705ea94f4b9f4af5438565d
- verify46.py 34de716aec1ad01b9dae4355dacdcb1a18242be271c9a1f1e19faa3d963bb861
- collect_compat46.py 8558e8219ef5c88b9f3fa9777061baaad473ad1233d0cbf13ba99c2bb62b89c3
- diag_verify46.py e11a372ffaee21794945b34982f190697988c8495006f76ee500098d1444d219
- open_status46.py ec3628c2b61129a19ec961fcb94e87226b5d1c38118ffee3cbfbdb31396c3afc
- freeze_status46.py ac8baa2fd9fdddab56d7ad27cdf3acc3ed43bed7a3d46417abc62e628aedf821
- copy_checkpoint_freeze46.py 0454f75e3a5668983daedf632af4af3823c207849340d6d0c14719a1ac342c33
- build/kernel.o d2396c3b4d514bdff649eff41fdd3bee4bb01ac84cb7282ce8cafd995cf48999
- build/liblendbuf.so a2dc62e3fbc3df203bb7dfd74945aa158bf11ccac1afc1025b05bc6f8357d5fb
- runs/run1.log db6539ef747db216ca5e1d365544144bceaabbc4cab4abadd74318022cc64fe0
- runs/run2.log fa5d3a5fbb5d5f71bcdcf29c2c2a8874969753d64834d7dffdcc3498b939f492
- runs/run-usage.log 64532b521bc5ba8ed670be7bed57a22e5c360264eab9bc47507d3d7598869898
- logs/verify-step46.log a6506ef84496d8bf2c75a190dcdf40c39aa659987bb00dfee3cbf18ac038f4b8
- logs/compat-step46.log 9902a7137842ae9ac390867fad99014e26391ddb89f0238891ca441cea2ce280
- logs/task-start-compat-step46.log f169b6f61836f41e5130d1855ab5b0eaab1864d06125f1f0eb044da79ad555ee
- logs/inspector-generated.log 25d7754043009abc25be069a19e093a4ca7c4d2e458cfbc7caaafa82e1fb51db
- logs/inspector-host.log 20b5d3a4e344191d85e165c37bb3525651cc8f425589a5f8535cb847db8730a0
- logs/nm-kernel-undefined.log 09888ccd35f97b5be2aa18af16a7484832cc3ef624b7e95a33c9f49b3c18333d
- logs/diag-verify46.log b4bb123914008cd2caa64dae9b595ca0f9e05d75d763f2536c0f0cfb04b015ec

## Evidence index

- runs/run{1,2}.log (argv/env/UTC headers; OWNER_ALLOC/SNAPSHOT addr+values, LEND_OPEN/CLOSE/DENY_* guard events with buf/token, RESULT codes, 24 host CHECK PASS each, OWNER_REUSE before OWNER_FREED, RUN_OK exit 0); runs/run-usage.log (exit 2)
- logs/probe-u-{await,unannotated,managed-local,arg-mismatch}.log (exit 1 unsupported, probe out dirs empty)
- logs/inspector-generated.log + logs/inspector-host.log (executed metadata: Native_* PInvokeImpl rva=0 ordinary DllImport/Cdecl, suppress-typeref-count=0; wrappers managed)
- logs/il-inspect-generated.log + logs/il-inspect-host.log (acquire/call/release in generated lend scopes)
- logs/generated-source.log (generated C# + capability verbatim); logs/nm-kernel-undefined.log (guard symbols only), logs/nm-liblendbuf-symbols.log, logs/ldd-liblendbuf.log
- logs/env-*.log, logs/build-*.log (argv/env/exit identities, pinned LLVM14 absolute paths + LD_LIBRARY_PATH); logs/first-failed/ (runner1 missing-using build, runner2 write-check-order runs, verify1 accounting, runner3 pre-symmetric-probe run+verify); logs/diag-verify46.log

## Proving routes suggested for CHECK (CHECK owns the verdict)

- LEND-1: run logs (sharedCaller token1 open/close, sum 360 from original pattern, snapshot after == init at same addr) + shared-token write probe DENY_WRITE reason=shared-token code −12 with snapshot unchanged (boundary evidence, not mere absence) + mutable acquire during shared denied 0. IR: sharedRead check_read before load, deny −11 block; generated C# scope; inspector ordinary PInvoke.
- LEND-2: mutable-held exclusivity denies (shared-acquire 0 mutable-active, second mutable-acquire 0 borrow-active) + probeWrite(+7) under held mutable token 3 changes owner snapshot at same address to init+7 (kernel returns only count 8, no buffer — distinguishes in-place write from copy/return) + mutableCaller(+100) path to init+107 + sharedCaller re-reads 1216. IR: mutableAdd check_read+check_write before load/store, deny −12.
- LEND-3: stale-token write/read probes after CLOSE (codes −12/−11, reason=not-active-token, snapshots unchanged) executed while buffer still allocated (no freed-memory access needed); then OWNER_REUSE sentinel at same addr, OWNER_FREED last, RUN_OK. Observation §5 separates proven runtime restrictions from unproven static guarantees (no borrow checker, integer token, single-threaded, no ABA claim); ABI carries no managed refs (i64 addr + i32 token), stable unmanaged memory, no pinning/#34 claim.
- Compatibility: verify46.py + collect_compat46.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)


Originals bound unchanged at packaging (exact hashes re-verified by make_ready46.py): check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487; scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54; frozen PLAN sha256 a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf.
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
===== frozen PLAN step46 boundary (verbatim) =====
# PLAN — открыть шаг 46: scoped `lend` и `lend mutable` над unmanaged buffer

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-dotnet`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 45 закрыт (`N=45/r=1/n=1/3`), чистый HEAD `3d3bd3a5c9374cef69a9064e598bd59b0e039f22`. Принято, что crossover не установлен в измеренных условиях, а не что его нет. Шаг 40 подтвердил смешанную цепочку, но не заимствование буфера. Шаг 45 не переоткрывать ради получения различимого знака.

## Результат и приёмка шага 46

**Один исполняемый срез `105-S3`: два режима scoped-доступа к стабильному unmanaged buffer в изолированном смешанном прототипе из Kolt — shared `lend` для чтения и исключительный `lend mutable` для записи на месте.** Это экспериментальные контракты, не требование реализовать production-синтаксис владения.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-LEND-1` — из `105-S3` | В shared-сценарии сгенерированный код читает исходный буфер в пределах scope, не меняя его. Shared-доступ не даёт права записи или несовместимого mutable-доступа. | Исходник, сгенерированный путь, идентичность storage, результат чтения и состояние буфера связывают наблюдения с исходной памятью. Свидетельство о границе доступа отличает соблюдение контракта от случая, когда конфликтующего доступа просто не было видно. |
| `105-LEND-2` — из `105-S3` | В mutable-сценарии доступ исключителен в пределах scope. Сгенерированный код меняет данные **на месте**, и владелец после завершения заимствования видит ожидаемые изменения в том же буфере. Несовместимый доступ не допускается. | События выдачи и завершения доступа, идентичность storage и значения до/после отличают реальную запись от изменения копии или возврата вычисленного результата без записи. |
| `105-LEND-3` — из `105-S3`, `105-S4` | Заимствование не передаёт владение и не сохраняет право доступа после выхода из scope. После последнего использования владелец может безопасно переиспользовать или освободить storage. Эксперимент явно разделяет проверенные runtime-ограничения и недоказанные статические гарантии. | Наблюдения открытия и закрытия scope, последнего доступа и последующего действия владельца связываются с тем же буфером. Проверка запрета доступа после scope не требует обращения к освобождённой памяти. Команды, версии, target и exit codes позволяют воспроизвести сценарии. |

DO выбирает способ выразить контракты в изолированном прототипе; CHECK — доказательство. Если через ABI передаются managed references, они остаются непрозрачными rooted handles. Для стабильной unmanaged памяти pinning не нужен; шаг не проверяет перемещаемое CLR storage и не предполагает безопасность или необходимость GC из #34.

**Не засчитывать этим шагом:** containment исключений на отказных ABI-путях, полную eligibility-приёмку, static ownership, concurrent ABA или cleanup под forced GC. Полная приёмка `105-S2` и остальные исходные требования сохраняются. **#105 не завершён.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Среда:** существующий .NET и закреплённый user-local LLVM 14, без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без удалённых операций, запросов и публикации. Outgoing ACT фиксирует **`N=45 → N=46` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 46 с `pdca-dotnet`.**

## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 46 candidate at N=46/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one executable 105-S3 slice in the isolated mixed Kolt prototype — scoped shared `lend` for reading and exclusive `lend mutable` for in-place writing over a stable unmanaged (AllocHGlobal) uint32 buffer. Kolt sample `samples/lendbuf.kolt` with `@lend(shared|mutable)` on `@managed` callers and `@native sharedRead/mutableAdd` accessing the buffer only via `readU32/writeU32` intrinsics; experimental compiler `compiler/kolt_lend.py` emits LLVM IR (guard check before every access, deny blocks ret -11 read / -12 write without dereferencing; writeU32 checks write permission before evaluating its RMW value) and generated managed `LendGenerated` callers (acquire → try → finally release; acquire denial token 0 → return -21 without access). Guard support `guard/lendguard.c`: one buffer's token table; shared acquire denied while mutable active (mutable-active), mutable acquire denied while any borrow active (borrow-active); check_write admits only an active mutable token of the same buffer (shared-token / not-active-token denials); check_read admits an active token of the same buffer. Tokens issued sequentially, never reused in-process; single-threaded scenario. Generated P/Invoke is ordinary (DllImport Cdecl + CallConvCdecl only; executed metadata: Native_* PInvokeImpl rva=0, suppress-typeref-count=0 in generated and host assemblies; wrappers managed). Handwritten host is loader/owner only (alloc/fill/snapshot/reuse/free plus calls into generated wrappers/probes); kernels and callers derive from the Kolt sample.
- Executor-reported runtime trajectories (runs/run1.log and runs/run2.log, fresh processes, identical value/event trajectories, one buffer address within each run across all owner snapshots and guard events, host CHECK 24/24 PASS, RUN_OK exit 0): pattern [10,20,30,40,50,60,70,80] sum 360 → sharedCaller (token 1) sum=360, snapshot unchanged → probe-held shared token 2: probeWrite denied (LEND_DENY_WRITE reason=shared-token, -12, snapshot unchanged — access-boundary evidence, not mere absence of a conflicting access), probeRead allowed (360), probeAcquireMutable denied 0 (borrow-active) → probe-held mutable token 3: probeAcquireShared denied 0 (mutable-active), second probeAcquireMutable denied 0 (borrow-active), probeWrite(+7) returns 8 and the owner observes init+7 [17,27,37,47,57,67,77,87] at the SAME address (kernel returns only the iteration count, no buffer — in-place write distinguished from modifying a copy or returning a computed result) → mutableCaller(+100) (token 4) snapshot init+107 [117,…,187] → sharedCaller (token 5) re-reads 1216. After token closes: stale probeWrite → -12 and stale probeRead → -11 (reason=not-active-token, snapshots unchanged), all while the buffer is still allocated, so after-scope denial never requires accessing freed memory; then owner reuse (sentinel 0xDEADBEEF written and read back at the same address) and only then FreeHGlobal, with no access after free. Per run: opens/closes tokens 1..5 = shared,shared,mutable,mutable,shared; DENY_WRITE 3, DENY_READ 1, DENY_ACQUIRE 3. Compiler probes 4/4 exit 1 unsupported with no outputs; host usage negative exit 2. Executor verification: verify46.py 59/59 PASS exit 0 over saved artifacts (pins, IR guard sites/deny codes, generated provenance, executed metadata/IL, nm symbols, both run trajectories, git compat).
- Proven runtime restrictions vs unproven static guarantees are separated explicitly in observation §5 and must be judged as such: proven are the guard behaviors above on the generated path (shared token cannot write; mutable token writes only its own buffer in place; incompatible acquires denied; closed token gets no read/write before any load/store; owner reuses/frees after scope). NOT proven and not to be credited: any static ownership/borrow-checker guarantee (token is an integer in a guard table; native code outside the generated intrinsics is not stopped by the guard), forged-token resistance, concurrent-thread exclusivity/ABA (single-threaded scenario, tokens never reused in-process but races unexercised), failure-path exception containment, full eligibility acceptance, a second concurrent shared acquire (guard code permits it; scenario does not exercise or claim it), the generated callers' acquire-denied -21 path (normal callers are only invoked with a free buffer; acquire denial itself is exercised via probe wrappers), cleanup under forced GC, movable CLR storage behavior, or any GC-safety/necessity claim from #34. No managed references cross the ABI (i64 address + i32 token/len/delta values only), so the rooted-handle clause is vacuous here; stable unmanaged memory needs no pinning and none is claimed. Experimental prototype contracts only — not production ownership syntax, not a production FIR ownership implementation. Results limited to this host/runtime/build (x86_64-pc-linux-gnu, dotnet 10.0.401, pinned LLVM 14). 105-S3 beyond this slice and #105 whole remain open. Compatibility: backward-compatible, isolated experiment only under .pdca/ (per frozen PLAN; baseline make verify-frontend exit 0, 32 passed at task start, not a full gate).
- Freeze-log pin disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step46.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `4bebdc46ab5410966d356e3a04e482d189ef3982977cbc90f8711f8726dc6c08` and its body binds `sha_src=2a61af33ff0cf226cbb2548e8737e60606045228b2b8a0f742b6bc3a9af6c12a` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The freeze/copy/packet-builder scripts `freeze_status46.py`, `copy_checkpoint_freeze46.py`, `build_packet46.py` are listed as candidate pins in the packet where they existed at packet build; this receipt's own builder `make_ready46.py` is likewise post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Portability beyond this host is not established.

<!-- end CHECK handoff -->
