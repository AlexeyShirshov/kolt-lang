# CHECK receipt — Step 7 RECHECK R2 READY (evidence-round-2 checkpoint pair attested by primary)
Status of this receipt: unchanged frozen documentary sketch candidate; evidence-round-2 checkpoint pair attested by primary (literal attestation below). Ready for driver routing to independent recheck. Candidate, status and counters are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).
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
Step 7 has no overlay; no overlay sections are included.
## Cycle brief
mode: candidate (recheck r2 after evidence-only round 2; round-1 sufficient proof retained for 104-IR-TEXT-1/3)

- Receipt kind: Step 7 RECHECK r2 ready (primary-attested evidence-round-2 pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 fef58c5a72d80f1e33acc6263b227dbc80eb91014bb19e8448e258d4b96b1b6f, attested evidence-round-2 pair)
- Evidence root (Step 7): .pdca/issue-104-105/rv1/step7/
- Form/scope: pdca-incremental campaign issue-104-105, Step 7 only; no overlay; ONE documentary annotated pre-lowering IR sketch for the minimal suspend-read of #104 bound to the accepted Step 6 ownership model. Sketch only — not a generated/verified LLVM module, not lowering input, not a handwritten coroutine substitute. No runtime/tests/code/build changes, no LLVM installation/provisioning, no claims of verifier/lowering/compiled/run outcomes. #105 not opened.
- Counters (from status; verify against it): Cycle N=7, Plan revision r=1, Attempt n=1/3, contract rv1. Evidence-only rounds 1-2 spent no attempt and changed no counters. Step 6 closed N=6/r=1/n=1/3 (ACT completed, accepted, commit 69e34047f8ea742ac5f383f864d3717742fce75a); Steps 1-5 closed history preserved.
- Defect history: Step 7 — none (CHECK r1/r2 found no confirmed candidate defects; evidence gaps only, TEXT-1/3 closed in round 1, TEXT-2 frame-allocation point gathered in round 2). Campaign Steps 1-6 history preserved in status.
- Criteria sources (exact refs): Step 7 boundary PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` (parent directory `rv1/`, not `step7/`) sha256 aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352 (104-IR-TEXT-1..3 at lines 9-17; derived from 104-ST1..4, 104-H1, 104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status). Note: the scout confirmed no hashes and no PLAN in either round (preserved §Unconfirmed / closing lines); the executor confirmed all identities and binds them — do not attribute hash/PLAN confirmation to the scout.
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499); host observations Steps 2-5 cited in the model appendix; Step 2-6 files untouched by Step 7.
- Prior checkpoints (superseded for recheck reliance by the attestation below): freeze pair 53f42227... (205240/205240; ready receipt sha256 53e49fa6...e97b); evidence-round-1 pair 354c3ba7... (213563/213563; recheck receipt sha256 69f697c6...07e1).
- Retained prior sufficient proof: CHECK r2 already judged 104-IR-TEXT-1 met and 104-IR-TEXT-3 met on the round-1 scout observation bound in `evidence-round1-step7.md`; that proof is reused unchanged (no reruns) and the round-1 observation is reproduced verbatim below for completeness. Round 2 gathers only the TEXT-2 frame-allocation/free point.
- Frozen candidate (Step 7, unchanged since freeze; the single deliverable is ir-text-sketch-104.md; scripts are evidence/bookkeeping tools only):
  - ir-text-sketch-104.md sha256=62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3
  - do-report-step7.md sha256=0a183eeee07b55239b31204dbd12ec5c8367188830df23ce30f8f5955de7740f
  - check-packet-step7-pending-attestation.md sha256=a97ace0a789f9f876fba5c43ff55ff7059a7e0231e64f966a56e67cf2316d646
  - check-receipt-step7-ready.md sha256=53e49fa635818b1ee578261dd00f8ddbd0309332e6e7abfa270171db6678e97b
  - check-report-step7-r1.md sha256=40c8b92b16ce540cefdb878bc78790c710c1065f53bc53f4c944c902beb152a6
  - step7-ir-sketch-semantic-observation.md sha256=8b9114f48edf62e005ee24929dd218db8d3dab462be070392c2c4f1dc7a892fe
  - evidence-round1-step7.md sha256=9d1b101072752fc9b111923d161ab1bc91650c0bad96441b7ceb8f87f87803ec
  - check-receipt-step7-recheck-ready.md sha256=69f697c6ec786c9444e418a93ccee43d7cf3db2204560e65ac48c071101b07e1
  - check-report-step7-r2.md sha256=af6d2604d9f4ceaa49b2f75f5536cdc30fec32c2c6c47965e961692311ad8761
  - step7-ir-sketch-semantic-observation-round2.md sha256=1bf214d0f933d9a0ea8e097ecdba098fc3f7d229e00b5f546b9dfbe9c875ca94
  - evidence-round2-step7.md sha256=cf08e5727966ed4fc80588771a2ad6e3525c9876d8109884adc964ea837e1e77
  - verify_sketch.py sha256=60573ae66af648766b0b76a2e3a43236746198e2cc0311f679279579d0486da0
  - collect_compat.py sha256=b81c409085d5383a6edb3f4534cddf1be007500c96fa065065eebefe0a41fe5a
  - copy_checkpoint.py sha256=632d6f2aa009b648dd98dce514c7c65aab213a39921de077fd9cd27bf5c2bf0a
  - copy_checkpoint_round1.py sha256=8dbbdbd830fee764f230d1712fe28eb5989beaea051a4b7e6500ebd4218d6600
  - copy_checkpoint_round2.py sha256=10e4239d435daf5e5a915520a8216f3ffe1c75d681590418aa9e7756c15dbfe3
  - build_packet.py sha256=61b53e5d8d6080920c45aa321eb28fe0c8bdbeeedbfc9b0cc95a316d38376881
  - build_ready_receipt.py sha256=bba4ef42ed892215706ce3b102e5021677cc8816283a69a5cd9d1f29991a04e5
  - build_recheck_receipt.py sha256=9a4ec0724cc1af2a8b2b5a4837954243977350733109eb1b54f439707fa9bf83
  - logs/verify-sketch-step7.log sha256=262fc96ba955b2c687072170d276e3f5c66966920ed4756e14ccb9b8e5a69e38
  - logs/compat-step7.log sha256=3b5daed281c6f6861ff61631e79807c758972a83f0c37015c7f4c50ca0ceb5b7
  - logs/task-start-compat-step7.log sha256=7df0edcea5213d64ce3984a8d83faeca6a8db6954608aeb80f80a49239174e75
- Evidence pointers (all under evidence root; full logs/originals, not summaries):
  - logs/verify-sketch-step7.log — DO source-bound check (freeze evidence, reused unchanged): exit 0, 6/6 cited sources, ordering/spill-shape checks.
  - logs/compat-step7.log / logs/task-start-compat-step7.log — compat PASS exit 0 (freeze evidence, reused unchanged): 207 tracked paths confined to .pdca/; existing tests not run (none changed; JDK/full gate not claimed).
  - check-report-step7-r2.md — latest prior CHECK verbatim, reproduced in full below (TEXT-1/3 met, TEXT-2 unverified on the frame-memory point).
  - step7-ir-sketch-semantic-observation-round2.md — round-2 scout observation verbatim, reproduced in full below (generator @malloc -> %mem -> coro.begin; coro.free + conditional @free; lowering return of original block / elision absence explicitly unconfirmed; scout verified no SHA).
  - evidence-round2-step7.md — executor identity binding round 2 verbatim, reproduced in full below (executor independently computed sketch sha256 62f3a71c...7cd3; PLAN/model reused unchanged from round-1 binding).
  - step7-ir-sketch-semantic-observation.md + evidence-round1-step7.md — retained sufficient round-1 proof for TEXT-1/3 (hashes in list above; round-1 observation reproduced verbatim below).
- Git policy (frozen): NO commit before independent CHECK acceptance; NO new push/PR/issue-write/merge by this packaging; never main. Step-6 commit 69e34047f is local-only ahead 1 and is NOT covered by any earlier push approval (Steps 1-5 at b856e3110 are the pushed set); any push of the Step-6 commit or a Step-7 commit needs a fresh user show+approve. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48e76e77ffeKCmWgmmHIDys5J, fresh sole writer for Step 7. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: sketch only — no assembled module exists in this candidate; no verifier acceptance, lowering, generated frame layout/spills, direct-or-indirect resume/destroy replacement, allocation elision (explicitly unconfirmed in round 2), buffer-inside-frame alternative, real immediate uv_fs_read rejection, async-error/cancel execution in a generated frame, native handoff in either ordering, measurements or synchronous #62 baseline is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## Prior CHECK r2 (verbatim: check-report-step7-r2.md)

## Вердикт: `not accepted` — шаг 7, `N=7 / r=1 / n=1/3`

Раунд 1 закрыл пробелы по `104-IR-TEXT-1` и `104-IR-TEXT-3`. По `104-IR-TEXT-2` осталось подтвердить один обязательный пункт: **кто предоставляет память для coroutine frame и как это отражено в эскизе**. Дефект эскиза не установлен.

Критерии `plan-step7-boundary.md:9–17` проверяемы, покрывают документальный объём шага и не противоречат исходной задаче. Наблюдение scout привязано исполнителем к неизменному эскизу `62f3a71c…7cd3`, точному PLAN и принятой модели шага 6 (`step7/evidence-round1-step7.md:6–14`).

| Критерий | Статус | Основание |
|---|---|---|
| `104-IR-TEXT-1` | `met` | Наблюдение прослеживает возврат handle через `suspend.exit`, переход `0` к проверке исхода и `1` к cleanup. `%expected` вычисляется до suspend и сравнивается с копией байта после resume. Роли intrinsics сверены с описанием LLVM для switched-resume; фактический spill не заявлен (`step7-ir-sketch-semantic-observation.md:3–7,14,19–20`). |
| `104-IR-TEXT-2` | `unverified` | Наблюдение подтверждает освобождение frame, обязанности адаптера по request/buffer и completion, подтверждение yield с повторной проверкой исхода и единственное право на переход. Но оно описывает вход начиная с `coro.begin` и не устанавливает, откуда берётся память frame и кто отвечает за её выделение (`step7-ir-sketch-semantic-observation.md:4–6`; `plan-step7-boundary.md:14`). |
| `104-IR-TEXT-3` | `met` | Документированные свойства, допущения и открытые вопросы разделены. Вариант раннего исхода `await_outcome`/A6 отмечен как допущение, а не подтверждённый handoff. Целевая версия LLVM, verifier, lowering и native-запуск остаются открытыми (`step7-ir-sketch-semantic-observation.md:7,16–25`). |
| Изоляция и обратная совместимость | `met` | Переиспользованы результаты `python3 collect_compat.py`, exit 0: все 207 изменённых отслеживаемых путей от release base в разрешённой области, существующие тесты и сборка не затронуты. Сбор свидетельств не изменил входы проверки (`step7/logs/{compat-step7,task-start-compat-step7}.log`). |
| Git и внешний checkpoint | `met` | HEAD `69e34047…`, коммита шага 7 нет. Для новой пары checkpoint `cmp` завершился с кодом 0, обе копии по 213 563 байта; SHA-256 `354c3ba7713e020b3c2ffd47e8f65c8edda15a3a567ba244f27def676204b960` подтверждён аттестацией primary (`check-receipt-step7-recheck-ready.md:401–410`). |

**Маршрут: CHECK → DO, только сбор свидетельств.** Раунд 2 того же действия `step7-ir-sketch-semantic-observation`, только для `104-IR-TEXT-2`. Нужна короткая сверка на месте: указать строки неизменного эскиза, где видно, кто предоставляет хранилище frame, как оно передаётся в `coro.begin` или иначе связывается с выбранной формой IR, и согласуется ли это с описанным освобождением. Если документ этого не определяет, зафиксировать отсутствие. Другие проверки не повторять; LLVM запускать не нужно. Кандидат, счётчики и история дефектов не меняются; оснований для автокоммита пока нет.

## Round 2 scout observation (verbatim: step7-ir-sketch-semantic-observation-round2.md)

- В эскизе хранилище frame явно выделяет генератор: `@malloc(i32 %size)` создаёт `%mem`, который передаётся вторым аргументом в `@llvm.coro.begin(token %id, ptr %mem)` (`ir-text-sketch-104.md:108–110`). Допущение A2 прямо называет это демонстрационной схемой аллокации (`:66–67`).
- Освобождение связано с той же схемой через `coro.free(token %id, ptr %hdl)`. Возвращённый указатель освобождается через `@free` только если он ненулевой (`:173–180`). В таблице обязанностей это отнесено к памяти frame отдельно от request и записи операции (`:199–200, 278–279`).
- Согласованность показана на уровне эскиза: выделенная `%mem` передана в `coro.begin`, а cleanup получает освобождаемый блок через `coro.free`. Сам эскиз **не подтверждает**, что lowering вернёт именно исходный блок или что allocation elision отсутствует; он допускает `null` и оставляет фактический allocation/lowering открытым (`:269, 310, 324`).

**Идентичность кандидата:** прочитан файл по указанному пути; SHA prefix в этой сверке отдельно не проверял.

## Executor identity binding round 2 (verbatim: evidence-round2-step7.md)

# Evidence round 2 — Step 7 (evidence-only; only 104-IR-TEXT-2; candidate unchanged)

Action: `step7-ir-sketch-semantic-observation`, round 2 (same action ID as round 1; round allowance is per proving action already consumed by round 1 for TEXT-1/TEXT-3 — this round gathers only the newly named missing observation for `104-IR-TEXT-2`). Route source: recheck pinned verbatim at `step7/check-report-step7-r2.md` (sha256 af6d2604d9f4ceaa49b2f75f5536cdc30fec32c2c6c47965e961692311ad8761; session ses_d48e2b761ffeuL4fh9sww5Fi03 as supplied by the driver): verdict `not accepted` at N=7/r=1/n=1/3 — `104-IR-TEXT-1` met and `104-IR-TEXT-3` met on the round-1 semantic observation (reused unchanged, not rerun), `104-IR-TEXT-2` unverified on one mandatory point only (who provides coroutine-frame memory and how the sketch shows it); isolation/compatibility met (compat logs reused, inputs unchanged), Git/checkpoint met; no sketch defect established; route CHECK → DO evidence-only round 2 for that point only.

## Independent executor binding (this dispatch)

Executor independently computed, in this dispatch:

- Frozen sketch `.pdca/issue-104-105/rv1/step7/ir-text-sketch-104.md` sha256 `62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3` — unchanged candidate (identical to the round-1 binding).
- Exact frozen PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` sha256 `aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352` (parent rv1/; binding reused from round 1, unchanged file).
- Accepted Step 6 model `.pdca/issue-104-105/rv1/step6/ownership-model-104.md` sha256 `404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499`.

The scout did NOT verify the SHA prefix in this round-2 check either (its closing line states this; preserved verbatim in the pinned observation). No hash claim is made for the scout; identity binding above is the executor's only.

## Round-2 scout observation (pinned verbatim)

`step7/step7-ir-sketch-semantic-observation-round2.md` (sha256 1bf214d0f933d9a0ea8e097ecdba098fc3f7d229e00b5f546b9dfbe9c875ca94; session ses_d48e162e5ffeX1K2zkvuxOWC7g as supplied by the driver), bound above to the unchanged sketch by the executor, on the single missing TEXT-2 point:

- Frame storage provider: the generator explicitly allocates in the sketch — `@malloc(i32 %size)` creates `%mem`, passed as the second argument to `@llvm.coro.begin(token %id, ptr %mem)` (sketch :108–110); assumption A2 names this a demonstration allocation scheme (:66–67).
- Linked release: cleanup calls `coro.free(token %id, ptr %hdl)` and frees the returned pointer via `@free` only when non-null (:173–180); the duty table assigns this to frame memory separately from request and operation record (:199–200, 278–279).
- Consistency boundary stated by the scout: consistency is shown at sketch level (`%mem` into `coro.begin`; cleanup obtains the block via `coro.free`); the sketch itself does not confirm that lowering returns exactly the original block or that allocation elision is absent — it admits `null` and leaves actual allocation/lowering open (:269, 310, 324).

## Reused proof (no reruns in this round)

- `104-IR-TEXT-1` met and `104-IR-TEXT-3` met per recheck r2 on the round-1 observation (`step7-ir-sketch-semantic-observation.md`, sha256 8b9114f4…892fe) bound in `evidence-round1-step7.md` (sha256 9d1b1010…03ec) — reused unchanged; no new observation for those criteria was gathered or needed.
- Isolation/compatibility met per reused `collect_compat.py` exit-0 logs (`logs/compat-step7.log`, `logs/task-start-compat-step7.log`); evidence inputs unchanged since freeze, so no rerun could change them.
- No tests, verifier, lowering or native run was performed in this round, per the CHECK route ("Другие проверки не повторять; LLVM запускать не нужно").

## Invariants of this round

Candidate sketch, counters N=7/r=1/n=1 and defect history are unchanged; no new attempt was spent (evidence gathering on unchanged inputs); no commit or publication. Previous evidence (freeze packet, ready/recheck receipts, round-1 reports and binding, verify/compat logs, freeze and round-1 checkpoint logs) is preserved unchanged. Frozen for recheck pending fresh primary attestation of the new checkpoint pair; no final CHECK receipt is issued before that attestation.

## Retained prior proof — round 1 scout observation (verbatim: step7-ir-sketch-semantic-observation.md)

## Answer

- **Переход и `%expected`.** Эскиз вычисляет `%expected = %seed + 41` в `entry` до `coro.save`, подачи и `coro.suspend`; после resume использует его в `validate.success`: `trunc %expected` → сравнение с первой скопированной байтой → запись результата (`ir-text-sketch-104.md:112–118, 154–162`). `%seed` после вычисления не используется. Сохранение `%expected` в frame — ожидаемое свойство lowering, не показанный spill (`:243–251, 308`).
- **Вход → yield → resume/destroy.** Ramp вызывает `coro.begin`, затем `coro.save` и submit. При принятой подаче путь доходит до `coro.suspend`; default-ветвь возвращает handle через `suspend.exit`. Resume-case `0` ведёт к проверке исхода; destroy-case `1` — к `cleanup` (`:105–110, 115–120, 137–185`). Финальный suspend направляет resume-case в `trap`, destroy-case — в cleanup (`:164–184`). Внешние вызовы `coro.resume`/`coro.destroy` и проверка `coro.done` отнесены к адаптеру, а не показаны внутри функции (`:203–212`).
- **Сопоставление с моделью шага 6.** Разделение frame, request, buffer и записи операции отражено явно: `coro.free`/`free` освобождают frame, а request cleanup, копирование результата, публикация исхода и право на переход остаются обязанностями адаптера (`:190–201, 274–286`). Модель требует после принятой подачи дождаться callback, скопировать успешные байты, выполнить cleanup и опубликовать исход; только после cleanup и публикации разрешено переиспользовать buffer (`ownership-model-104.md:47–52, 110–121`). Для `rc<0` эскиз делает cleanup и публикует отдельный отказ без callback/resume (`sketch:122–128`; модель:56–68).
- **Оба порядка и единственный переход.** Эскиз ставит `coro.save` до submit и проверяет уже опубликованный исход перед suspend (`sketch:115–135`); после возврата handle адаптер должен подтвердить yield и повторно проверить исход, а resume/destroy требует единственного claim (`:207–212`). Модель отдельно задаёт исход до/после подтверждения, отложенный переход до подтверждения и единственный claim (`ownership-model-104.md:84–104`). Запрос или принятие отмены сами по себе не освобождают request/buffer и не уничтожают frame; для отказа от продолжения destroy возможен только после терминального исхода и claim (`:74–82, 106–108`).
- **Границы подтверждения.** LLVM-утверждения отделены от предположений A1–A11 и открытых Q1–Q10. Документ прямо не заявляет verifier, lowering, объект или native trace (`sketch:60–76, 296–330, 357–359`). Context7 `/websites/llvm` подтверждает роли `coro.save`/`coro.suspend`, три исхода suspend, финальный suspend и отдельный destroy; сама документация предупреждает об отсутствии гарантии совместимости между релизами.

## Pointers

- Эскиз: `.pdca/issue-104-105/rv1/step7/ir-text-sketch-104.md:112–162, 190–212, 243–272, 296–330`.
- Модель шага 6: `.pdca/issue-104-105/rv1/step6/ownership-model-104.md:39–52, 84–121, 138–175`.
- Граница шага 7: `.pdca/issue-104-105/rv1/plan-step7-boundary.md:9–17`.
- LLVM Coroutines: https://llvm.org/docs/Coroutines.html — switched-resume, suspend/save/final suspend и предупреждение о совместимости релизов.

## Unconfirmed

- **Хэши не проверены мной.** Файлы прочитаны по указанным путям; в этом CHECK я не запускал hash-команду. Поэтому не подтверждаю, что содержимое совпадает с заявленными SHA-256/prefix для эскиза, плана и модели.
- Не получены LLVM-модуль, журнал verifier, post-lowering IR, объект или native trace; отдельно не подтверждены ветвь `%save` без фактического suspend (Q2), размещение `coro.end` после split (Q3), фактические spill/reload (Q5) и оба порядка handoff native-запуском (Q6).
- Context7/docs подтверждают описанные общие свойства LLVM, но не конкретную целевую версию LLVM будущей реализации; документ сам отмечает это ограничение (`sketch:298, 330`).

## Contradictions / mismatches

- Существенного расхождения между описанными ownership-правилами шага 6 и таблицей обязанностей эскиза не обнаружил.
- Граница наблюдения: путь раннего исхода эскиз моделирует через `await_outcome`/A6, тогда как модель различает исход, опубликованный ещё при работающем frame, и исход после возврата `YIELDED`, но до записи подтверждения (`sketch:130–145`; `ownership-model-104.md:92–98`). Это описано как допущение формы, не подтверждено lowering или native handoff.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-7 evidence-round-2 checkpoint pair (N=7/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: fef58c5a72d80f1e33acc6263b227dbc80eb91014bb19e8448e258d4b96b1b6f; cmp exit 0; sizes 221501/221501; mtimes 2026-12-27 15:55:49 +0500 / 15:55:52 +0500. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round2-step7.log`.
- Git: ahead 1 (step-6 local commit, not pushed); only status file modified-uncommitted; no step-7 commit; no new publications.

Attested: same current record accessible externally, byte-identical. Binds to fef58c5a…d4b96b1b6f, superseding 354c3ba7… pair.

Proceed with recheck of step 7 (frame allocation/free evidence bound to unchanged sketch). No commit before acceptance; no push.

<!-- end CHECK handoff -->
