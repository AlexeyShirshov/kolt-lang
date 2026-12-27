# CHECK packet — Step 21 PENDING primary attestation (NOT a ready receipt)
PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.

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

## PLAN Step 21 boundary (complete, verbatim)

# PLAN — открыть шаг 21: handwritten LOC и влияние libuv worker pool

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** нет — результат документальный, без изменений кода или сборки. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии не меняются.

**Принятая опора.** Шаг 20 закрыт (`N=20/r=1/n=1/3`), чистый локальный HEAD `7980b0696388473d53adccffede357255027e049`. На реальном чтении `O0/direct/small` приняты одна аллокация frame и 40 запрошенных байт на чтение. Нули для request, buffer, adapter и libuv internals означают отсутствие событий **в пределах перехвата**, а не отсутствие выделений вообще. Шаг 20 не переоткрывать.

## Результат и приёмка шага 21

**Один воспроизводимый отчёт по `104-E4`: раздельный объём рукописного кода принятого standalone async-эксперимента #104 и объяснение того, как worker-pool file I/O ограничивает интерпретацию результата.**

| ID / источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-LOC-1` — из `104-E4` | Для одной явно указанной принятой версии эксперимента приведены два итога: **handwritten LOC генератора IR** и **handwritten LOC runtime glue**. Единица — физическая непустая строка кода; строки только с комментариями исключены. Сгенерированный IR, машинный код и сторонний код не входят. Общие строки и копии артефактов не считаются дважды; вспомогательный код и измерительная обвязка явно включены, исключены либо показаны отдельно. | Перечень исходников и границы подсчёта позволяют воспроизвести оба итога и отличить стоимость реализации от объёма generated output или архивных копий. Порога LOC нет; применимость чисел ограничена указанной версией и правилом подсчёта. |
| `104-WORKER-1` — из `104-E4` | Пояснение отделяет эффект coroutine lowering от работы libuv worker pool. Возврат управления до callback показывает, что хост может продолжить работу, но не доказывает отсутствие блокирующего файлового вызова на worker или величину его задержки. Управляемый замер suspend/resume без `uv_fs_read` не выдаётся за время реального чтения. | Сопоставление принятых трасс реального чтения и замеров с hook показывает, что наблюдалось на каждом пути. Неизмеренные очередь, файловая задержка и вклад worker pool не обозначаются нулём и не приписываются LLVM. |

DO выбирает формат отчёта и средство подсчёта, CHECK — доказательство. **Для шага 21 данные #62 не нужны.** `104-N1/N2` остаются обязательными; неудачный scout lookup не устанавливает, что сравнение с #62 непрактично. Также остаются итоговые выводы об ABI и `104-E5`: GO/NO-GO, оставшаяся работа, блокеры и оценка интеграции. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: меняются только отчёт и свидетельства; код, штатная сборка и существующие тестовые контракты не меняются. Новая сборка не требуется; закреплённый user-local LLVM 14 и прежняя loader-привязка сохраняются, без provisioning или `sudo`.
- **Git:** локальный автокоммит только после независимого CHECK, на `experiment/104-105-native-async`. Без push, PR, записей в issues, merge, fetch или изменений tracking refs.
- **Граница:** outgoing ACT фиксирует **`N=20 → N=21` до открытия шага новым executor**. Вести `.pdca/status/issue-104-105.md` и свидетельства под `.pdca/issue-104-105/`; назначенный внешний checkpoint обновить и использовать только после независимой аттестации primary.

**Передать executor шаг 21 без overlay.**

## Cycle brief

mode: candidate

- Packet kind: Step 21 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 7980b0696388473d53adccffede357255027e049.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 21): .pdca/issue-104-105/rv1/step21/.
- Counters (from status): N=21, r=1, n=1/3; contract rv1. Step 20 closed N=20/r=1/n=1/3 @7980b0696 preserved. Defect history: none for Step 21 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 21 only, overlay none (documentary). ONE reproducible report on 104-E4: separated handwritten LOC (IR generator vs runtime glue) for one explicitly specified accepted version of the standalone async experiment #104, plus explanation of how libuv worker-pool file I/O limits interpretation. No new product build/test, no #62 lookup (not needed for this step), no #105 work, no provisioning, no production/normal-build/existing-test changes. Mandatory #104 remainder (ABI conclusions, GO/NO-GO + integration estimate, sync baseline #62) stays open; #105 not opened before #104 completion.
- Pinned configuration (exact): accepted Step 17 O0/direct/small successful real read (host-o0 argv seed=67 warmup=20 measured=100 direct small; uv_fs_read rc=0 LIBUV, callback result=20, exactly one resume/destroy). Same byte-identical O0 ll/o reused by accepted Step 20 (12 copies across step17/step20 runs 001-003 identical to canonical run-001: o0.ll sha256 7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88, o0.o sha256 f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0).
- Pinned sources (whole accepted files, counted once each): generator `.pdca/issue-104-105/rv1/step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638 (15387 B); runtime glue `.pdca/issue-104-105/rv1/step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d (39840 B; adapter_submit_read lines 655-680 real uv_fs_read, call_entry_direct_small line 378).
- Counting rule (DO claims; CHECK judges): unit = physical non-empty code line; comment-only lines excluded; blank/comment/code partition sums to physical; scanner handles //, /* */ and string/char literals; second independent method (nonblank, not //-prefixed) must agree line-by-line on the pinned pair (no /* */ or raw strings in them, verified by counter); anchor partitions must sum to each headline. DO-observed (claims): generator 267 code (346 physical, 32 blank, 47 comment-only); glue host 858 code (943 physical, 48 blank, 37 comment-only). Partitions/range tables in observation and logs/count-loc21.log (28/28 PASS). Numbers are whole accepted Step 17 file versions, NOT a per-cell minimal slice (generator builds small+large+callers in one module; host runtime-selects modes in one file) — limitation stated in observation.
- Measurement inside glue (shown, not subtracted): --wrap accounting range lines 60-117 = 50 code lines; tracing-call lines ev(op)=32, std::printf=81, union=113 (overlap ranges); generator errs()/outs() stage lines=11 inside its headline. No glue-minus-measurement total is claimed.
- Exclusions/dedup (DO claims): excluded and shown once each with same rule — step20 host20.cpp 388 (measurement successor), step20 alloctrace.c 308 (probe), step20 probes/worker_probe.cpp 32, step18 host.cpp 386 (hook timing, no libuv), step19 host.cpp 471 (hook stack, no libuv), step15 host.cpp 1319 (predecessor), step9 gen.cpp 211 (predecessor), step11 host.cpp 531 (predecessor); python helpers of step17 shown for scale only. Emitted IR/machine excluded and shown for scale: pre-lowering.ll 295 physical/10751 B, post-lowering.ll 939/46648 B, o0.ll 932/46589 B, o2.ll 280/16070 B (other opt branch), o0.o 7200 B, host-o0 49320 B. Source vs emitted: 267 generator code lines produce that IR; output volume is not handwritten cost. Third-party LLVM/libuv/libc code excluded (API use lines count, library code does not). Dedup scan (size+sha256 under rv1/): each pinned source occurs exactly once (canonical); identical O0 ll/o copies add 0.
- Worker-pool caveat (DO claims from accepted traces): Step 17 O0/direct/small (120 iterations: submit LIBUV, pending return, callback 20, one resume, one destroy; run log PASS submit_real_libuv/pending_yield/result20/store_true) and Step 20 marks (SUBMIT rc=0, RAMP_RETURN done_before=0, CALLBACK result=20, cleanup once, resume done_after=1, destroy once; 100/run x3) prove pending return + loop-thread completion delivery order only. They do not measure submit-to-callback latency, queue wait, blocking worker call duration, file latency, or the tid executing the read; worker-tid allocation absence in Step 20 PLT coverage is not proof of no worker work. Documented mechanism (Context7 /libuv/libuv consulted this step; claims to judge): all fs operations run on the threadpool (default size 4, UV_THREADPOOL_SIZE at startup of pool use, blocking functions inside pool, loop notified); installed libuv is 1.43.0, so io_uring handoff described for >=1.45 (default reverted >=1.49) is NOT claimed for this stand; Step 20 disasm anchor: threadpool queue node embedded @req+0x168 (labeled inference there). Hook traces isolate suspend/resume only: Step 18 same generated variants with hook-only adapter_submit_read (source=HOOK, libuv_called=0, no -luv; LIBUV_CALLED_TOTAL=0 per cell; O0/direct/small median pair 64 ns entry 32/resume 32 x3 runs, timer floor 21 ns quantum ~11 ns) and Step 15 both native-hook orderings exit 0 kind no-libuv-read. Completion delivery is distinguished from I/O latency in a three-row table; full real-read time (queue+worker I/O+delivery) is unmeasured and given no value; unmeasured effects are not stated as zero and not attributed to LLVM.
- Criteria sources: boundary PLAN inline above (104-LOC-1, 104-WORKER-1; from 104-E4). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session ses_d47dac4a5ffehHM0Rg3BpDJpVd. Independence is driver's to verify.
- Frozen candidate pins (sha256):
  - observation-step21.md sha256=a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792
  - do-report-step21.md sha256=75290f25bf88fc55db3e6a3e2f5b30022e5bbd016517a66bf7c9554b2df4b094
  - count_loc21.py sha256=a098df54d14cea54ab2dbcf2dfb959075e8af8890aa04eb7dbec504c8b36ea41
  - verify_step21.py sha256=71c0f3fa9ae9e424efcaa04f8715ad3733829c25f9ef15208bdff29d6b96d491
  - collect_compat21.py sha256=f8cf2d618f0c690405f7bd8134ff42e04026e07a906d09cf19c5bd07b182d252
  - open_status21.py sha256=2e0f5964a070ecc132851b7e76a7ca1262f8182a54ae5b71e758caf2214cfd14
  - loc-manifest21.json sha256=5f0abf23115046d434e5b0da67b847b750c3e661d1e579df9f893fe8d4ca4be3
  - logs/count-loc21.log sha256=8351ce61c811192b533a6611413c77a00cc0d4ab9f0ac8c18bda9b356c410d35
  - logs/verify-step21.log sha256=c883a71b54987cba8ebb235f571cae1b37f474816c0ad66740218cf62a6a49a4
  - logs/compat-step21.log sha256=05ab3436df3e7110ef3722beac971f3e7ed5b0239b10b4a1d2929ea15aa1f398
  - logs/task-start-compat-step21.log sha256=62961c6b2b355352e691bf8e73c3d109e8024bd41c5a66b1f17e999e0bd98e95
- Evidence pointers (full logs under evidence root):
  - logs/count-loc21.log — 28/28 PASS (pins, headline counts by two methods, partitions, excluded C/C++ counts, python scale counts, emitted IR table, dedup scan, O0 byte identity; no product build/test executed).
  - logs/verify-step21.log — 45/45 PASS (accepted-report/observation pins for Steps 15/17/18/19/20, manifest recount, Step 17 cell parse recomputed_alloc=100/bytes=4000, Step 20 analysis.json x3 frame 100x40B others 0, Step 18 TIMING parse 20000/run all HOOK + LIBUV_CALLED_TOTAL=0 x8/run + host18 code lines contain no uv_fs_read, Step 15 both hook orderings x3 runs; no reruns).
  - logs/compat-step21.log, logs/task-start-compat-step21.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (20 commits, 863 paths .pdca-only).
  - observation-step21.md / do-report-step21.md — pinned configuration, rule, headline + partition tables, exclusions/dedup, worker caveat with three-quantity table, semantic check description, reproduction, limits/remainder.

<!-- end CHECK handoff -->
