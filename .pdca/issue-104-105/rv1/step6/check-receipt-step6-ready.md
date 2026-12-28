# CHECK receipt — Step 6 READY (freeze checkpoint pair attested by primary)
Status of this receipt: frozen documentary candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).
## Contract: pdca/references/check.md (complete, verbatim)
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
Step 6 has no overlay; no overlay sections are included.
## Cycle brief
mode: candidate

- Receipt kind: Step 6 candidate freeze READY for CHECK (primary-attested freeze pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 c18644d652aa8bb097df4341f6a402f789165ccdcea6b908b03a1b631bbd439a, attested freeze pair)
- Evidence root (Step 6): .pdca/issue-104-105/rv1/step6/
- Form/scope: pdca-incremental campaign issue-104-105, Step 6 only; no overlay; ONE documentary ownership model for frame/request/buffer of the future generated #104 coroutine (yield boundary, resume/destroy rights, safe buffer reuse in both completion orderings — model, not execution proof). No product code, no IR deliverable, no tests, no build changes, no claims on executable lowering or races, no provisioning/publication. #105 not opened.
- Counters (from status; verify against it): Cycle N=6, Plan revision r=1, Attempt n=1/3, contract rv1. Step 5 closed N=5/r=1/n=1/3 (ACT completed, accepted, commit b856e31105eb7d0534d9c5784fbd6e87968d1a75); Steps 1-4 closed history preserved.
- Defect history: Step 6 — none. Campaign Steps 1-5 history preserved in status.
- Criteria sources (exact refs): Step 6 boundary PLAN `.pdca/issue-104-105/rv1/plan-step6-boundary.md` sha256 389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a (104-OWN-1..3; derived from 104-ST4, 104-E2, 104-H1..2, 104-E5 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 5 host @b856e31105eb7d0534d9c5784fbd6e87968d1a75 (`step5/src/host.cpp` sha256 d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169; `step5/check-report-step5-accepted.md`); Steps 2-4 accepted hosts/checks cited in the model appendix; Step 2-5 files untouched by Step 6.
- Boundary checkpoint attested by primary (opening pair, superseded for freeze reliance by the attestation below): pair sha256 b599e293895b498bb1cc1b0a617ae51934b883bb212af7dbf28c02f0ec7d0b4b (cmp exit 0, 146973/146973; log `../logs/external-checkpoint-copy-boundary-step6.log`).
- Frozen candidate (Step 6; the single deliverable is ownership-model-104.md; scripts are evidence/bookkeeping tools only):
  - ownership-model-104.md sha256=404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499
  - verify_model.py sha256=de9b878788344acd887a04431f6d9c4759df4dbe1d075ac59cab664dfa855bba
  - collect_compat.py sha256=8bf20fbd02ac1f97b4baf023dbbc261673b7c3265e91feb506fdd065810b270f
  - copy_checkpoint.py sha256=c83eb080e907c75cc9fb19733690115aa91a6b62a7fe824cf44d4ee755a4d465
  - build_packet.py sha256=974181e440e7d41c8672370debad19d95c535c74b5b7cf108185328078d906c0
  - do-report-step6.md sha256=29bf555a916593aeac673f5679d2fa39e827916c4f8ff11b250297283f11f550
  - check-packet-step6-pending-attestation.md sha256=1c48da2499e15a9e2badf9b623ac676cc66f3d7d06670f9e29d1b75c8c37e742
  - logs/verify-model-step6.log sha256=b313676e585f045214d56d7fad2253749f65524e2d2c6e6a789492f706bfa0f9
  - logs/compat-step6.log sha256=3968957bb3e48576921eb347d1f07f2c15a9e665df84f8728462038f7c59aacd
  - logs/task-start-compat-step6.log sha256=8f1296f9c263a456c210514c71fa419e025fae289a11cb51cbb3dceb29368214
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/verify-model-step6.log — DO structural/citation check: root/HEAD/branch match, 12/12 cited accepted sources hash-match and are cited in the model appendix, all required 104-OWN/OWN-R/OWN-I/OWN-U strings present; exit 0. DO evidence only, not an independent verdict, checker, or execution proof.
  - logs/compat-step6.log — backward-compatible comparison vs accepted Step 5 HEAD b856e311...: exit 0 PASS; tracked touches confined to .pdca/status/issue-104-105.md; git diffs over step2/, step3/, step4/, step5/ empty; no existing test/product/build file touched; existing tests not run (none changed; JDK/full gate not claimed).
  - logs/task-start-compat-step6.log — cumulative comparison from task-start a35bd10c25993937e578e981adc92c2c908fc7a4 (in the first packet): exit 0 PASS; 5 cumulative commits (Steps 1-5); 180 committed/worktree tracked paths all confined to .pdca/status + .pdca/issue-104-105/; uncommitted tracked = status only; untracked non-ignored 0; ignored step6 inputs enumerated in log.
  - ownership-model-104.md — sole deliverable: phase ownership table for frame/request/buffer; immediate rejection vs accepted operation; cancel requested/accepted/finished distinguished; confirmed-yield boundary; both outcome orderings with outcome custodian and single-transition claimant; loop-affine operations for #104; formal buffer-reuse point; host observations bound to accepted Steps 2-5 with limits; OWN-R runtime obligations, OWN-I future checker invariants, OWN-U untested execution claims kept separate.
- Git policy (frozen): NO commit before independent CHECK acceptance; NO new push/PR/issue-write/merge by this packaging; never main. The PUSH FACT below is provenance only (a previously completed, separately user-approved push of b856e311... by primary) and is not authority to publish more; later step commits are NOT pre-approved for push. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48f82518ffem8jgvzxOTiEjit, fresh sole writer for Step 6. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: model only — no generated frame exists in this candidate; no executable lowering, native handoff, race, already-executing/refused cancel, real immediate uv_fs_read rejection, multi-operation or cross-thread behaviour is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-6 freeze checkpoint pair (N=6/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c18644d652aa8bb097df4341f6a402f789165ccdcea6b908b03a1b631bbd439a; cmp exit 0; sizes 161793/161793; mtimes 2026-12-27 15:27:21 +0500 / 15:27:26 +0500. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step6.log`.
- Git: HEAD b856e3110; only status file modified-uncommitted; no step-6 commit yet.

Attested: same current record accessible externally, byte-identical. Binds to c18644d6…bbd439a, superseding b599e293… pair.

## PUSH FACT (literal, supplied by the driver; provenance only)

PUSH FACT (user-approved, for your records): at user's explicit instruction «пуш комиты» + approval of the exact shown list (5 commits, 180 files, +24733, all under .pdca/), primary pushed exactly b856e31105eb7d0534d9c5784fbd6e87968d1a75 to origin/experiment/104-105-native-async (new remote branch, ls-remote confirmed). No PR created, no merge, step-6 uncommitted work NOT included. Campaign continues locally; later step commits are NOT pre-approved for push — each future push needs fresh show+approve.

<!-- end CHECK handoff -->
