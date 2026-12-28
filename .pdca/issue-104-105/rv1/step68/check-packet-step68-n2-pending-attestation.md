# CHECK packet — Step 68 corrective n=2 PENDING primary attestation (NOT a ready receipt)
PENDING: freeze status write and external checkpoint copy happen after this packet; attested pair returned to driver; NO ready receipt before primary attestation.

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

## PLAN Step 68 boundary (complete, verbatim)

# PLAN — открыть шаг 68: итоговый отчёт #105 и проверка всей цели

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** нет — результат документальный, без изменения прототипа. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #105 не меняются.

**Принятая опора.** Шаг 67 закрыт (`N=67/r=1/n=1/3`), чистый HEAD `42e6dfb823d7b10c56e3f0501f19f20b8ed96eaf`. Принята inline cancellation с отложенной доставкой после yield, не миграция. Обязательная миграция `105-M1` / `105-D3` проверена на шаге 29 в предписанном порядке после подтверждённого yield; шаги 64–65 отдельно проверили fault и cancellation в `after`. Это не доказывает A→B или прогресс loop в ранних порядках. Отсутствие этих комбинаций само по себе не вводит новый критерий: исходная задача не требует миграции при каждом await.

## Результат и приёмка шага 68

**Один итоговый отчёт #105 о достигнутой осуществимости, границах прототипа и оставшейся compiler/runtime-работе.** Он связывает выводы с применимыми принятыми свидетельствами, не заменяя их пересказом и не утверждая готовность production backend.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `105-FINAL-RESULT-1` — из `105-P1`, `105-E1`, `105-E3`, `105-S1..4` | Отчёт показывает, что удалось выполнить из фактического Kolt-исходника на async и mixed-sync путях, какие ограничения действуют и какая compiler/runtime-работа остаётся. Числа приводятся с условиями и единицами: await-cost не выдаётся за скорость; измерения перехода, native progress, callback delay и batch crossover сохраняют свои отдельные границы и неубедительные случаи. | Ссылки на принятые артефакты, трассы и воспроизводимые рецепты позволяют отличить измеренный результат от оценки и непроверенного предположения. |
| `105-FINAL-RESULT-2` — из `105-M1..2`, `105-E2`, `105-D1..4`, `105-S3` | Отчёт разделяет доказанные сценарии и пределы доказательств: миграцию той же корутины в `after`, ранние порядки без такого зачёта, наблюдённые race/GC-порядки, последовательную проверку retired token и runtime-поведение lend. Не заявляются общая потокобезопасность, конкурентная ABA-безопасность, статическое владение или containment для непроверенного пути. | Для каждого существенного вывода видны исходное требование, применимое свидетельство и его ограничение. Если обнаружен пробел, отчёт называет **конкретное исходное требование и недостающее наблюдение**, а не создаёт обязательный перебор комбинаций. |

DO выбирает форму отчёта, CHECK — доказательство. Новые прогоны, ретроспективные хэши и повторная приёмка закрытых шагов не являются самоцелью.

## Независимая проверка и условие остановки

**Локальный PASS шага 68** принимает отчёт и разрешает локальный автокоммит. Он не равен приёмке кампании. Независимый CHECK может в том же отчёте отдельно дать вывод по **всей исходной цели**: закрытый gate #104 и сохранность его результата, все обязательные критерии #105, соблюдение ограничений и применимость унаследованных свидетельств. Если локальный CHECK этого не охватывает, нужен отдельный whole-goal CHECK, **не новый нумерованный шаг**.

**Предустановленное условие `STOP/done`:** независимый PASS всей исходной цели. Если конкретный обязательный критерий не покрыт, вернуть его на границу PLAN с точным пробелом; не объявлять `done`. Само отсутствие A→B в `before`/`inline` не считать таким пробелом. В то же время реальный пробел в исходном требовании — например, возможность использовать retired token на поддерживаемом пути — нельзя закрыть ссылкой на успешный прогон другого порядка.

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только итоговый отчёт и свидетельства, без изменений кода, штатной сборки, тестовых контрактов или артефактов #104. Стартовый `make verify-frontend` на `a35bd10c25993937e578e981adc92c2c908fc7a4` — exit 0, 32 passed; не full gate.
- **Среда и Git:** закреплённые .NET, user-local LLVM 14 и loader caveat сохраняются. Без provisioning, `sudo`, удалённых операций, запросов или публикации. Локальный автокоммит только после независимого принятия, на `experiment/104-105-native-async`.
- **Граница:** outgoing ACT фиксирует **`N=67 → N=68` до открытия шага новым единственным executor**. Обновить `.pdca/status/issue-104-105.md` и назначенный внешний checkpoint; использовать внешнюю копию только после независимой аттестации primary.

**Передать executor шаг 68 без overlay.**

## Cycle brief

- mode: candidate (recheck after corrective DO)
- task: issue-104-105 · form: incremental · overlay: none (Step 68 documentary; no overlay sections — none selected)
- counters: N=68 · r=1 · n=2/3 · defect history: step68-native-progress-window-classification | first confirmed CHECK r1 at N=68/r=1/n=1/3 (ses_d44c7aed9ffe7kyut357TCOXyT, check-report-step68-r1.md sha256 d80b1fa8e4975192f60493fe90eb72afa736a4198bbdc3e3ffb8d591f734647d) | fixes applied: 1 (this corrective DO; report/status bindings only, no rerun) | evidence: observation-step68-n2.md + logs/verify-step68-n2.log | last outcome: pending recheck (no escalation; first fix, not a recurrence)
- worktree root: /home/alex/sources/kolt-lang-worktrees/issue-104-105 · branch: experiment/104-105-native-async · HEAD: 42e6dfb823d7b10c56e3f0501f19f20b8ed96eaf
- status path: .pdca/status/issue-104-105.md · evidence_root: .pdca/issue-104-105/rv1/step68/
- original task (verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- criteria: plan-step68-boundary.md below verbatim (105-FINAL-RESULT-1..2); originals via plan-r1.md sha256 b948a92ad9550e2ea735d9462455a6135d965b3f25a0948f277d8f7a4f04b65c, check-receipt-step1-ready.md sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198, scout-issue-104.md, scout-issue-105.md
- previous finding: CHECK r1 (pinned above) — 105-FINAL-RESULT-1 unmet solely for §4 native-progress window classification (425/444 called 'with progress', 30208 median over 'windows with progress'); 105-FINAL-RESULT-2 met; non-blocking §8 absent logs/verify68-summary.log. Corrective changes (only): (a) §4 now states 425/444 windows with strictly counted marks, one-mark window strict LB 0 so positive iteration progress is not proven for every marked window; medians preserved labelled 27392 over all 444 and 30208 over the 425 marked subset — per step42/logs/analysis42-corrected-summary.log:2 and step42/check-report-step42-accepted.md; (b) §8 path fixed to logs/verify-step68.log. n=1 candidate preserved byte-identical in n1-snapshots/ (manifest sha256 8fe9cad669e2b6028fab610474abbb7d1703cd607cd6e00d550b90949d07a361).
- candidate (frozen corrective): final-report-105.md sha256=f95b7693fddaa086ee178342596776ad581d4260fd511cf017670b1f681a606b (supersedes n=1 a7624e25… preserved in snapshot); observation-step68-n2.md sha256=c064acf84fd4f5f8758fbf6caf0fcd5247117f92fddebc03b3adb9c852c6c5c5; do-report-step68-n2.md sha256=e5e51dfeff7e645ed99abc1a00fc26175a3d1b3e2ec34b23587b5a785ea402fb
- whole-goal evidence-only round 1 (wg104-preserved-since-step23): logs/wg104-preserved-step68.log sha256=8e345e78b87c8eb84e4add0598a8b7aea146616bcbaf733623dedb393f90ddc0 — scope = Step 23 closure commit 65a4c180e8251d6e7321ae925b1e27329a9c28de tree under .pdca/issue-104-105/rv1/ (1001 paths; no exhaustive manifest exists in step23 report — 19 distinct hash pins only; living status excluded, stated limit); method git ls-tree + per-path rev-parse blob comparison step23 vs HEAD, cross dif name-status; result compared=1001 divergences=0, diff kinds A=8611 only; #104 NOT rerun. Machine manifest wg104-preserved-manifest-step68.json.
- evidence: logs/verify-step68-n2.log sha256=43855c06f75edfc1b5c430439f8b5813f212a69c9895b078c219e974897161f1 (51 PASS exit 0 incl. corrective anchors + wg104 + compat cumulative a35 9613 paths confined .pdca/); logs/first-failed/verify68-n2-firstpass.log (verifier-generation NameError exit 1, candidate unchanged between passes); n1 verify log restored logs/verify-step68.log sha256 e9a6a354…
- verdict scope: (1) recheck local 105-FINAL-RESULT-1..2 on corrected candidate; (2) whole-goal coverage as in CHECK r1 instruction — note CHECK r1 whole-goal matrix: #104 gate met, #104 preservation was unverified (now round-1 evidence above for your judgement), all 105-* met except 105-D2 unverified (G1 concurrent stale-token) routed to PLAN boundary; G2–G7 not independent blockers per CHECK r1. Local acceptance of Step 68 alone is not campaign done; STOP/done needs whole-goal PASS. No commit before acceptance; no push/PR without fresh approval.
- Note: freeze status write + external checkpoint copy happen after this packet in same dispatch; PENDING primary attestation, NOT a ready receipt.

<!-- end CHECK handoff -->
