# CHECK packet — Step 23 CORRECTIVE n=2 PENDING primary attestation (NOT a ready receipt)
PENDING: corrective freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready recheck receipt is issued before primary attestation. Corrected candidate pinned by sha256 below.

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

## PLAN Step 23 boundary (complete, verbatim)

# PLAN — открыть шаг 23: итоговый отчёт #104 об ABI и GO/NO-GO

**Форма:** `pdca / incremental`, по исходному `plan-r1`. **Overlay:** нет — результат документальный. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и дословные критерии #104/#105 не меняются.

**Принятая опора.** Шаг 22 закрыт (`N=22/r=1/n=1/3`), чистый локальный HEAD `fa6f3bc5081a648d5a9d67354935e2670a499ba0`. Синхронный baseline принят только для нативного вызова: пригодность C ABI для ordinary P/Invoke не доказывает CLR-загрузку, P/Invoke timing или поведение GC. Ранее принятые эксперименты и их ограничения сохраняются; повторная приёмка отдельных шагов не требуется.

## Результат и приёмка шага 23

**Один итоговый отчёт #104:** выводы об экспериментальном coroutine ABI и storage для неизвестной цели, затем обоснованная рекомендация GO/NO-GO с оставшейся работой, блокерами и оценкой интеграции. Шаг не меняет код, не утверждает production ABI и не предрешает рекомендацию.

| ID / исходный критерий | Принимаемый результат | Наблюдаемость |
|---|---|---|
| `104-O4` с опорой на `104-O1..3` | Отчёт объясняет, кто и как получает frame storage нужного размера и выравнивания, когда вызывающий не знает цель при компиляции. Он отвечает, потребовал ли косвенный вызов дополнительных allocations или изменений ABI **в проверенной конфигурации**, и формулирует последствия для calling convention Kolt. ABI синхронного ядра отделён от coroutine ABI. | Сопоставление direct/indirect для одной цели и одного уровня оптимизации опирается на принятые IR, машинный код, layout и наблюдённые allocations. Это позволяет отличить цену косвенного вызова от различий между small/large и от выводов за пределами стенда. |
| `104-E5` | Дана явная GO/NO-GO рекомендация с областью применимости. Указаны оставшаяся compiler/runtime-работа, установленные блокеры отдельно от рисков и диапазон оценки интеграции в человеко-днях с допущениями и исключениями. Наблюдаемое владение отделено от гарантий, для которых ещё нужен checker. | Каждый существенный вывод опирается на применимые принятые свидетельства. Время контролируемого suspend/resume не выдаётся за задержку чтения, наблюдённый stack peak — за worst case, нули в пределах перехвата — за отсутствие аллокаций вообще, а native-only baseline — за CLR-замер. Оценка усилий явно обозначена как оценка, не замер или обязательный срок. |

DO выбирает форму отчёта, CHECK — способ доказательства. Новые прогоны не являются условием сами по себе: применимые принятые свидетельства можно использовать с их исходными границами.

## Приёмка шага и gate #104

- **Локальный PASS шага 23** принимает новый отчёт и разрешает предусмотренный локальный автокоммит. Сам по себе он **не открывает #105**.
- **Gate #104** требует явного независимого вывода о покрытии **всех исходных требований #104**, включая standalone эксперимент и его ограничения, поведение и измерения, native handoff, sync baseline и новый отчёт. Этот вывод может быть дан в том же CHECK отдельно от вердикта по отчёту. Прежние принятые свидетельства засчитываются там, где покрывают исходный критерий; нового аудита или повторного прогона ради самой процедуры не требуется. Если CHECK подтвердил только отчёт или обнаружил обязательный пробел, **#105 остаётся закрытым**.
- **GO/NO-GO — техническая рекомендация, не вердикт PDCA.** Даже полная приёмка #104 не означает `done` кампании: для этого нужен независимый CHECK всей цели, включая #105. Прежний ресурсный STOP — другой исход: он фиксирует конкретный блокер и минимальное разблокирование, когда достижимая разрешённая работа исчерпана. Он не требует PASS всей цели и не следует автоматически из рекомендации NO-GO.

## Ограничения и передача

До записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только отчёт и свидетельства, без изменений кода, штатной сборки или тестовых контрактов. Закреплённый user-local LLVM 14 и loader caveat сохраняются; новых установок или `sudo` нет. Автокоммит — только после независимого принятия, локально на `experiment/104-105-native-async`. Удалённые операции и публикация запрещены.

Outgoing ACT фиксирует **`N=22 → N=23` до открытия шага новым executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; опираться на внешнюю копию только после независимой аттестации. **Передать executor шаг 23 без overlay.**

## Cycle brief

mode: candidate

- Packet kind: Step 23 CORRECTIVE candidate at n=2/3, PENDING primary attestation of the corrective freeze checkpoint pair (do not dispatch recheck from this packet alone; ready recheck receipt follows attestation).
- Previous CHECK: r1 at N=23/r=1/n=1/3 `not accepted` (two scopes: step report 104-O4/104-E5 unmet; full gate #104 not accepted, 104-ST4/104-E5/104-O4 unmet, all other original IDs met), pinned verbatim `check-report-step23-r1.md` sha256 b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19 (ses_d47b962c1ffesih9R5a2mPF7sb). Route CHECK -> DO report-only correction; no reruns.
- Defect keys (first fixes at Step 23): `104-O4/outlined-cleanup-attribution` and `104-E5/terminal-destroy-guard` (also 104-ST4), both first occurrence at Step 23 n=1, no prior fix. Provenance: Step 17 stable key `104-INDIRECT-MATRIX-3/retained-state-attribution` is DISTINCT (first there, fix 1 applied at Step 17 n=2, recurrence refuted at recheck); cleanup-merge wording was secondary in that fix, not this key. No confirmed same-key recurrence -> no hold; correction proceeded at n=2 with outgoing n=1 preserved.
- Corrections to judge (accepted saved facts only; no code/IR/objects/raw-log changes, no new runs): (1) cleanup attribution — live-block free is in destroy path (`dyn.free` -> `@free(block)`, step9 post:212,302); separate outlined `.cleanup` calls `@free(null)` (post:398) and does not free the live block; at O2 separate `.cleanup` body absent as symbol and `.destroy` simplified, mechanism (merger/elision/other lowering decision) NOT claimed; allocation elision none (malloc retained, 1 alloc/read). Sweep across entry table, storage section, allocation-elision bullet, handoff section and coverage matrix. (2) terminal destroy guard — unqualified "no destroy when yield_confirmed=false / adapter enforces on executed paths" removed. Corrected distinction: no resume/entry/destroy into an active or not-yet-confirmed PENDING frame (incl. yield_confirmed=false for such a frame); a completed frame (done=1 after final suspend, ResumeFn nulled) transitions completed -> destroyed without pending-yield confirmation. Step12 reject trace: ramp returned done=1, yield_confirmed=0, resume_count=0, same frame destroyed exactly once, no callback/resume (seq 12-15) — runtime trace shows no defect, it refutes only the unqualified invariant wording. Model (step6) vs runtime now stated explicitly; future checker must carry pending/completed distinction. Sweep across lifetime bullets, invariant paragraph, handoff yield point and coverage matrix (ST4/immediate-failure/intrinsics rows).
- Unchanged substance (recheck unless CHECK finds otherwise): callee-allocated storage 40/72B align8, indirect no extra alloc/ABI in tested config (matched within-target), sync C ABI separated/native-only, Step18 no causal timing, Step19 UNKNOWN upper bounds/not worst case, Step20 PLT-coverage-scoped zeros single-cell, Step21 corrected unmeasured wording (neither zero nor proven nonzero), scoped GO (prototype) / NO-GO (production), estimate 39-76 person-days (estimate, not deadline).
- TWO DISTINCT OUTPUTS still required from recheck (per PLAN): (a) step verdict on corrected report vs 104-O4/104-E5; (b) separate explicit gate verdict on ALL original #104 requirements. Not campaign whole-goal CHECK; (a) alone does not open #105 and does not imply (b). #105 remains closed until gate (b) is separately accepted by CHECK and opened by planner decision.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487, `.pdca/issue-104-105/rv1/scout-issue-105.md` sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54 (exact refs; complete texts inline in the n=1 ready receipt preserved unchanged).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD fa6f3bc5081a648d5a9d67354935e2670a499ba0.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 23): .pdca/issue-104-105/rv1/step23/.
- Counters (from status): N=23, r=1, n=2/3 (corrective advance recorded at correction start); contract rv1. Outgoing n=1 preserved; Step 22 closed preserved. Defect history: the two Step23 keys (first fix in progress -> applied at this freeze), Step17 key distinct/closed preserved in status.
- Git policy: no commit before independent recheck acceptance; no push/PR/fetch/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d47be6d36ffepTo1w0gEMG56tR. Independence is driver's to verify.
- Frozen corrected candidate pins (sha256):
  - final-report-104.md sha256=d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8
  - do-report-step23.md sha256=88f09768db2967bf3598be8d0f6c452e3139752c69555ba7475fac2fe0b9bcfd
  - check-report-step23-r1.md sha256=b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19
  - final-report-104-n1-superseded.md sha256=614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9
  - do-report-step23-n1-superseded.md sha256=9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594
  - check-packet-step23-pending-attestation.md sha256=d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455
  - check-receipt-step23-ready.md sha256=fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3
  - verify_step23.py sha256=b8945739aba5364d739ed2d6e47c689df3dc9ee2c2d8646f60e0477d70a4db47
  - logs/verify-step23.log sha256=cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac
  - logs/verify-step23-n1.log sha256=c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12
  - logs/verify-step23-first-failed.log sha256=aae51526c7c71f50606433e155408e67bf4e75d9f8220cdd749aca827962360b
  - logs/compat-step23.log sha256=9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf
  - logs/task-start-compat-step23.log sha256=07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5
  - advance_status23.py sha256=248289c567d9447e21e78849147ac40ee3d21cf12d31ac3cb059fbe5e9e47de2
- Evidence pointers:
  - logs/verify-step23.log — 117/117 PASS at n=2 (108 n=1 checks + 9 corrective checks: merger/cleanup-free/unqualified-guard phrases absent; free(null)/dyn.free/done=1/yield_confirmed=0/completed->destroyed present and source-bound).
  - logs/verify-step23-n1.log — preserved n=1 verifier PASS (108/108) against superseded report snapshot.
  - logs/compat-step23.log, logs/task-start-compat-step23.log — n=1 compat PASS preserved (same HEAD/tracked-status basis; verifier rechecked tracked diff at n=2).
  - final-report-104-n1-superseded.md / do-report-step23-n1-superseded.md — preserved outgoing snapshots (hashes in pins).
  - check-receipt-step23-ready.md — n=1 ready receipt preserved unchanged (attested n=1 pair; superseded as candidate binding by this corrective freeze, not edited).
  - final-report-104.md / do-report-step23.md — corrected candidate and DO summary with provenance.
- CHECK independence/evidence note: candidate frozen at n=2; recheck must judge both scopes again on this corrected candidate; any CHECK-directed observation recorded under this evidence root, candidate unchanged unless CHECK routes a further defect.

<!-- end CHECK handoff -->
