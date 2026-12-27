# CHECK receipt — Step 7 RECHECK READY (evidence-round-1 checkpoint pair attested by primary)
Status of this receipt: unchanged frozen documentary sketch candidate; evidence-round-1 checkpoint pair attested by primary (literal attestation below). Ready for driver routing to independent recheck. Candidate, status and counters are preserved unchanged by this packaging (no status/product/counter change, no evaluation runs here, no commit, no publication).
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
mode: candidate (recheck after evidence-only round 1)

- Receipt kind: Step 7 RECHECK ready (primary-attested evidence-round-1 pair); packaging only.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK and pinned scout bodies in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 354c3ba7713e020b3c2ffd47e8f65c8edda15a3a567ba244f27def676204b960, attested evidence-round-1 pair)
- Evidence root (Step 7): .pdca/issue-104-105/rv1/step7/
- Form/scope: pdca-incremental campaign issue-104-105, Step 7 only; no overlay; ONE documentary annotated pre-lowering IR sketch for the minimal suspend-read of #104 bound to the accepted Step 6 ownership model. Sketch only — not a generated/verified LLVM module, not lowering input, not a handwritten coroutine substitute. No runtime/tests/code/build changes, no LLVM installation/provisioning, no claims of verifier/lowering/compiled/run outcomes. #105 not opened.
- Counters (from status; verify against it): Cycle N=7, Plan revision r=1, Attempt n=1/3, contract rv1. Evidence-only round 1 spent no attempt and changed no counters. Step 6 closed N=6/r=1/n=1/3 (ACT completed, accepted, commit 69e34047f8ea742ac5f383f864d3717742fce75a); Steps 1-5 closed history preserved.
- Defect history: Step 7 — none (CHECK r1 found no confirmed candidate defects; evidence gap only). Campaign Steps 1-6 history preserved in status.
- Criteria sources (exact refs): Step 7 boundary PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` (parent directory `rv1/`, not `step7/`) sha256 aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352 (104-IR-TEXT-1..3 at lines 9-17; derived from 104-ST1..4, 104-H1, 104-E1 in TASK/scout-104). Global criteria unchanged in PLAN r1 (ref in status). Note: the scout did not independently confirm this PLAN or any hash (its preserved §Unconfirmed says so); the executor confirmed all three identities and binds them in the executor binding below — do not attribute hash/PLAN confirmation to the scout.
- Accepted basis: Step 6 ownership model @69e34047f8ea742ac5f383f864d3717742fce75a (`step6/ownership-model-104.md` sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499); host observations Steps 2-5 cited in the model appendix; Step 2-6 files untouched by Step 7.
- Freeze checkpoint attested by primary (superseded for recheck reliance by the evidence attestation below): pair sha256 53f42227efa0675421b1bb9b521c66adf47675cc72a0026b792f9137639cbcbc (cmp exit 0, 205240/205240; log `../logs/external-checkpoint-copy-freeze-step7.log`); ready receipt `check-receipt-step7-ready.md` sha256 53e49fa635818b1ee578261dd00f8ddbd0309332e6e7abfa270171db6678e97b.
- Frozen candidate (Step 7, unchanged since freeze; the single deliverable is ir-text-sketch-104.md; scripts are evidence/bookkeeping tools only):
  - ir-text-sketch-104.md sha256=62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3
  - do-report-step7.md sha256=0a183eeee07b55239b31204dbd12ec5c8367188830df23ce30f8f5955de7740f
  - check-packet-step7-pending-attestation.md sha256=a97ace0a789f9f876fba5c43ff55ff7059a7e0231e64f966a56e67cf2316d646
  - check-receipt-step7-ready.md sha256=53e49fa635818b1ee578261dd00f8ddbd0309332e6e7abfa270171db6678e97b
  - check-report-step7-r1.md sha256=40c8b92b16ce540cefdb878bc78790c710c1065f53bc53f4c944c902beb152a6
  - step7-ir-sketch-semantic-observation.md sha256=8b9114f48edf62e005ee24929dd218db8d3dab462be070392c2c4f1dc7a892fe
  - evidence-round1-step7.md sha256=9d1b101072752fc9b111923d161ab1bc91650c0bad96441b7ceb8f87f87803ec
  - verify_sketch.py sha256=60573ae66af648766b0b76a2e3a43236746198e2cc0311f679279579d0486da0
  - collect_compat.py sha256=b81c409085d5383a6edb3f4534cddf1be007500c96fa065065eebefe0a41fe5a
  - copy_checkpoint.py sha256=632d6f2aa009b648dd98dce514c7c65aab213a39921de077fd9cd27bf5c2bf0a
  - copy_checkpoint_round1.py sha256=8dbbdbd830fee764f230d1712fe28eb5989beaea051a4b7e6500ebd4218d6600
  - build_packet.py sha256=61b53e5d8d6080920c45aa321eb28fe0c8bdbeeedbfc9b0cc95a316d38376881
  - build_ready_receipt.py sha256=bba4ef42ed892215706ce3b102e5021677cc8816283a69a5cd9d1f29991a04e5
  - logs/verify-sketch-step7.log sha256=262fc96ba955b2c687072170d276e3f5c66966920ed4756e14ccb9b8e5a69e38
  - logs/compat-step7.log sha256=3b5daed281c6f6861ff61631e79807c758972a83f0c37015c7f4c50ca0ceb5b7
  - logs/task-start-compat-step7.log sha256=7df0edcea5213d64ce3984a8d83faeca6a8db6954608aeb80f80a49239174e75
- Evidence pointers (all under evidence root; full logs/originals, not summaries):
  - logs/verify-sketch-step7.log — DO source-bound check (freeze evidence, reused unchanged): exit 0, 6/6 cited sources, ordering/spill-shape checks.
  - logs/compat-step7.log / logs/task-start-compat-step7.log — compat PASS exit 0 (freeze evidence, reused unchanged): 207 tracked paths confined to .pdca/; existing tests not run (none changed; JDK/full gate not claimed).
  - check-report-step7-r1.md — prior CHECK verbatim, reproduced in full below.
  - step7-ir-sketch-semantic-observation.md — round-1 scout observation verbatim, reproduced in full below (including its §Unconfirmed limits: scout computed no hashes and confirmed neither PLAN nor model identity; no LLVM module/verifier/post-lowering IR/object/native trace obtained; Q2/Q3/Q5/Q6 and concrete target LLVM version unconfirmed).
  - evidence-round1-step7.md — executor identity binding verbatim, reproduced in full below (executor independently computed sketch sha256 62f3a71c...7cd3, confirmed the exact frozen PLAN in the parent `rv1/` directory sha256 aaaf9a1e...b4352 and the accepted model sha256 404a55ca...a2499; candidate/counters unchanged).
- Git policy (frozen): NO commit before independent CHECK acceptance; NO new push/PR/issue-write/merge by this packaging; never main. Step-6 commit 69e34047f is local-only ahead 1 and is NOT covered by any earlier push approval (Steps 1-5 at b856e3110 are the pushed set); any push of the Step-6 commit or a Step-7 commit needs a fresh user show+approve. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48e76e77ffeKCmWgmmHIDys5J, fresh sole writer for Step 7. CHECK independence is the driver's to verify from trusted run metadata.
- Known limitations: sketch only — no assembled module exists in this candidate; no verifier acceptance, lowering, generated frame layout/spills, direct-or-indirect resume/destroy replacement, allocation elision, buffer-inside-frame alternative, real immediate uv_fs_read rejection, async-error/cancel execution in a generated frame, native handoff in either ordering, measurements or synchronous #62 baseline is claimed or tested; LLVM-dependent #104 remainder and all #105 remain open.

## Prior CHECK r1 (verbatim: check-report-step7-r1.md)

## Вердикт: `not accepted` — шаг 7, `N=7 / r=1 / n=1/3`

Критерии `104-IR-TEXT-1..3` из `plan-step7-boundary.md:9–17` покрывают согласованный документальный объём шага, проверяемы и не противоречат исходной задаче. Приёмка эскиза не заменяет ни одного требования к исполняемому эксперименту #104 и не открывает #105.

| Критерий | Статус | Основание |
|---|---|---|
| `104-IR-TEXT-1` | `unverified` | `python3 verify_sketch.py`, exit 0 (`step7/logs/verify-sketch-step7.log:18–25`): подтверждены текстовый порядок вычисления `%expected`, suspend и валидации, наличие ветвей switch и чтение скопированного байта. Порядок в тексте не устанавливает, куда ведут ветви возврата, resume и destroy, и соответствует ли объяснение intrinsics выбранному ABI. |
| `104-IR-TEXT-2` | `unverified` | Тот же лог (`:14–22`) подтверждает, что 7/7 ссылок `OWN-*` находятся в принятой модели. Он не показывает, что эскиз сохраняет её правила выделения и освобождения frame, жизни request/buffer, подтверждения yield и доставки completion при обоих порядках событий. |
| `104-IR-TEXT-3` | `unverified` | Тот же лог (`:7–8,24–25`): все 71 обязательный текстовый маркер найдены, искомых утвердительных заявлений о verifier/lowering/запуске нет. Это не подтверждает, что сами утверждения верно разделены на документированные свойства, допущения и вопросы будущей проверки. |
| Изоляция и обратная совместимость — `plan-step7-boundary.md:21`, `plan-r1.md:84` | `met` | `python3 collect_compat.py`, exit 0: от базы `a35bd10c…` все 207 отслеживаемых путей с изменениями в разрешённой области; от принятого `69e34047…` изменён только status среди отслеживаемых файлов, артефакты шагов 2–6 не затронуты. `step7/logs/{compat-step7,task-start-compat-step7}.log`. Штатные тесты не перезапускались; прохождение полного гейта не установлено. |
| Git и внешний checkpoint на freeze — `plan-step7-boundary.md:22–24` | `met` | На `experiment/104-105-native-async` HEAD остаётся `69e34047…`, коммита шага 7 нет. `cmp` завершился с кодом 0, обе копии status по 205 240 байт; совпадение подтверждено аттестацией primary в ready receipt (`:309–319`) и `logs/external-checkpoint-copy-freeze-step7.log`. |

**Находка — подтверждённый блокирующий пробел свидетельств по `104-IR-TEXT-1..3`, не дефект эскиза.** Идентичность кандидата `62f3a71c…7cd3` и результаты структурных проверок подтверждены записями. Содержательная корректность эскиза остаётся непроверенной. Установка LLVM, запуск verifier, lowering или native-тесты не нужны для закрытия этого пробела.

**Маршрут: CHECK → DO, только сбор свидетельств.** Раунд 1, действие `step7-ir-sketch-semantic-observation`, для `104-IR-TEXT-1..3`. Через драйвер запросить у `pdca-scout` одно наблюдение на месте, с привязкой к замороженному эскизу, PLAN, принятой модели шага 6 и применимым разделам LLVM Coroutines:

- Проследить переходы от входа через suspend и возврат вызывающему до resume либо destroy. Показать, где вычисляется `%expected` и где именно оно используется после resume; сверить роли intrinsics и пределы применимости описания LLVM.
- Сопоставить обязанности IR, генератора и адаптера с моделью шага 6: frame/request/buffer, подтверждение yield, оба порядка публикации completion и подтверждения yield, единственное право на resume или destroy, освобождение и переиспользование ресурсов при отказе подачи, отмене и отказе от продолжения.
- Указать по конкретным утверждениям, где свойства LLVM отделены от допущений, а вопросы verifier, lowering и native-запуска оставлены открытыми. Отметить расхождения и то, что наблюдение не смогло подтвердить.

Достаточно ссылок на строки и кратких наблюдений по критериям; копия эскиза не нужна. Кандидат, счётчики и история дефектов остаются без изменений. Автокоммит шага 7 до принятия не выполняется.

## Round 1 scout observation (verbatim: step7-ir-sketch-semantic-observation.md)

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

## Executor identity binding (verbatim: evidence-round1-step7.md)

# Evidence round 1 — Step 7 (evidence-only; candidate unchanged)

Action: `step7-ir-sketch-semantic-observation` (CHECK → DO evidence gathering only, round 1, for criteria `104-IR-TEXT-1..3`).
Route source: first CHECK pinned verbatim at `step7/check-report-step7-r1.md` (sha256 40c8b92b16ce540cefdb878bc78790c710c1065f53bc53f4c944c902beb152a6; session ses_d48e2b761ffeuL4fh9sww5Fi03 as supplied by the driver): verdict `not accepted` at N=7/r=1/n=1/3 — `104-IR-TEXT-1` unverified, `104-IR-TEXT-2` unverified, `104-IR-TEXT-3` unverified (substantive semantic observation missing; isolation/compatibility met, Git/checkpoint met; confirmed evidence gap, no sketch defect established); route CHECK → DO evidence-only round 1.

## Independent executor binding (this dispatch)

Executor independently computed, in this dispatch:

- Frozen sketch `.pdca/issue-104-105/rv1/step7/ir-text-sketch-104.md` sha256 `62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3` — unchanged candidate.
- Exact frozen PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` (parent rv1/, not step7/) sha256 `aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352`.
- Accepted Step 6 model `.pdca/issue-104-105/rv1/step6/ownership-model-104.md` sha256 `404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499`.

The scout did NOT compute hashes (its §Unconfirmed states this explicitly and is preserved verbatim in the pinned observation). No hash claim is made for the scout; identity binding above is the executor's only, for the judge.

## Scout observation (pinned verbatim)

`step7/step7-ir-sketch-semantic-observation.md` (sha256 8b9114f48edf62e005ee24929dd218db8d3dab462be070392c2c4f1dc7a892fe; session ses_d48e162e5ffeX1K2zkvuxOWC7g as supplied by the driver), bound above to the unchanged sketch by the executor:

- Transition/`%expected`: computed in `entry` before `coro.save`/submit/`coro.suspend` (sketch :112–118); used after resume in `validate.success` via `trunc` compare to the first copied byte (:154–162); `%seed` unused after the computation; frame preservation framed as expected lowering property, not shown spill (:243–251, 308).
- Entry → yield → resume/destroy: `coro.begin` → `coro.save` → submit → `coro.suspend`; default returns handle via `suspend.exit`, case `0` to outcome check, case `1` to `cleanup` (:105–110, 115–120, 137–185); final suspend routes resume-case to trap and destroy-case to cleanup (:164–184); external `coro.resume`/`coro.destroy`/`coro.done` assigned to the adapter, not shown inside the function (:203–212).
- Step 6 model comparison: `coro.free`/`free` release only the frame; request cleanup, result copy, outcome publication and transition right remain adapter duties (:190–201, 274–286); model requires callback → byte copy → cleanup → publication before buffer reuse (model :47–52, 110–121); `rc<0` path cleans up and publishes a separate outcome without callback/resume (sketch :122–128; model :56–68).
- Both orderings and single transition: `coro.save` before submit and pre-suspend ready check (sketch :115–135); after handle return the adapter confirms yield and rechecks the outcome, and resume/destroy requires the single claim (:207–212); model separates outcome before/after confirmation, deferred transition, and the single claim (model :84–104); cancel request/acceptance alone frees nothing, and abandon-destroy is possible only after terminal outcome + claim (model :74–82, 106–108).
- Confirmation boundaries: LLVM claims separated from assumptions A1–A11 and open Q1–Q10; no verifier/lowering/object/native-trace claim (sketch :60–76, 296–330, 357–359); Context7/docs support save/suspend/final/destroy roles and carry the cross-release compatibility warning.
- Contradictions: no substantive mismatch found between Step 6 ownership rules and the sketch duty table; observation boundary noted — the early-outcome path is modelled via `await_outcome`/A6 while the model distinguishes outcome published while the frame still runs from outcome published after `YIELDED` return but before confirmation recording (sketch :130–145; model :92–98), described as a form assumption unconfirmed by lowering/native handoff.

Limits preserved verbatim in the scout original (§Unconfirmed): hashes not checked by scout; no LLVM module/verifier log/post-lowering IR/object/native trace obtained; `%save`-without-suspend (Q2), `coro.end` placement after split (Q3), actual spill/reload (Q5) and both handoff orderings by native run (Q6) unconfirmed; Context7/docs confirm general LLVM properties, not the future implementation's concrete target version (sketch itself notes this, :298, 330).

## Invariants of this round

Candidate sketch, counters N=7/r=1/n=1 and defect history are unchanged; no tests were rerun, no LLVM/verifier/lowering/native run was performed, and no commit was created. Previous evidence (freeze packet, ready receipt, verify/compat logs, freeze checkpoint log) is preserved unchanged. Frozen for recheck pending fresh primary attestation of the new checkpoint pair; no ready recheck receipt is issued before that attestation.

## PRIMARY ATTESTATION (literal, supplied by the driver)

PRIMARY ATTESTATION — step-7 evidence-round-1 checkpoint pair (N=7/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 354c3ba7713e020b3c2ffd47e8f65c8edda15a3a567ba244f27def676204b960; cmp exit 0; sizes 213563/213563; mtimes 2026-12-27 15:52:26 +0500 / 15:52:29 +0500. Matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-evidence-round1-step7.log`.
- Git: ahead 1 (step-6 local commit, not pushed); only status file modified-uncommitted; no step-7 commit; no new publications.

Attested: same current record accessible externally, byte-identical. Binds to 354c3ba7…204b960, superseding 53f42227… pair.

Proceed with recheck of step 7 (semantic IR-transition observations bound to unchanged sketch/plan/ownership model). No commit before acceptance; no push.

<!-- end CHECK handoff -->
