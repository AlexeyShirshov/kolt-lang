# CHECK receipt — Step 23 RECHECK READY (corrective n=2, freeze pair attested by primary)
READY for independent recheck: the corrective freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original/prior-CHECK hashes before assembling this receipt (mismatch would hold packaging). Counters N=23/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-23 corrective-attempt checkpoint pair (N=23/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 618ad3493e247a19afd2e20f825b7a47f31a525052a9a8d620cf53c8e661fdf4 (identical on both copies, primary-computed)
- cmp exit 0; sizes 900966/900966; mtimes 2026-12-27 21:19:41 +0500 / 21:19:48 +0500.
- Git: only status file modified-uncommitted; no step-23 commit yet; no new publication/PR; #105 closed.

Attested: same current record accessible externally, byte-identical. Binds to 618ad349…661fdf4, superseding 4b662c7c… pair.

Proceed with recheck of step 23 (corrective attempt n=2/3), preserving the two separate verdicts — (a) final report acceptance, (b) full #104 requirement coverage: report corrected from saved traces (frame release via destroy vs .cleanup role described separately, no O2-merger claim withdrawn-in; yield-confirmation rule now distinguishes an awaiting frame from an already-completed frame after immediate rejection, which may be destroyed without yield confirmation); code, IR and raw traces unchanged; report verification 117/117 as reported. No commit before acceptance; no push/PR without fresh approval; #105 stays closed until both verdicts accept.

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

## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)

## Decision to inform
Can a future Kolt native backend implement a suspending file read using LLVM coroutine lowering and libuv without a custom scheduler, green threads, CLR or GC? Measure the compiler and runtime work needed before choosing a backend.

## Standalone experiment
1. Write an isolated C++20 generator using the LLVM C++ API (IRBuilder). Emit a minimal function representing a Kolt suspend call directly in LLVM IR. Do not use C++ co_await, Clang-generated coroutine IR as input, or a hand-written state machine. No Kolt compiler integration or changes to the normal build.
2. Emit LLVM coroutine intrinsics for the chosen ABI, including suspension, resumption and destruction. Verify the module, run LLVM coroutine lowering, emit a native object and link it with a small libuv adapter and test host. Save IR before and after lowering. Identify which state LLVM preserves and which allocation and cleanup operations the generator must supply.
3. Submit uv_fs_read against a known file through the libuv C API. Return control to the caller while pending. Drive uv_run in the host. Pass the result from the callback to the generated continuation on the loop thread. Use a local value computed before suspension to validate the bytes after resumption.
4. Model tracked ownership explicitly. Document who owns the frame, request and buffer at each step. Keep them alive until the operation has actually finished, including after a cancellation request. Define the point at which the caller can reuse the buffer. Identify invariants a future Kolt checker must enforce.

## Acceptance and evidence
- [ ] Provide standalone build and run commands, versions, target, IR snapshots and a trace showing submission, return to caller, callback, exactly one resumption and verified result.
- [ ] Exercise immediate submission failure (no callback), asynchronous failure and cancellation. Allow deterministic fault injection. Check exactly-once cleanup, no late access or double resume, and clean loop shutdown.
- [ ] Report allocations and bytes per read over repeated runs after warm-up. Separate frame, request, buffer and adapter costs from libuv internals. State measurement gaps and exclude compiler and startup costs.
- [ ] Report handwritten code size separately for IR generation and runtime glue. Explain how libuv worker-pool file I/O affects the result.
- [ ] Recommend whether to proceed. Identify remaining work, blockers and estimated integration effort. Distinguish observed lifetime behavior from static ownership guarantees that still need a compiler.

## LLVM optimization and indirect calls
Use the [Zig 0.14 async limitations](https://ziglang.org/documentation/0.14.0/#Async-Functions) as hypotheses to test for this backend.

- [ ] Compare O0 and O2 with required coroutine lowering enabled in both. Run the same read directly and through a runtime-selected function pointer. Use two ABI-compatible targets with different amounts of live state across suspension. Confirm in the emitted code that the indirect case remains indirect.
- [ ] For each case, compare IR and machine code, generated code size, frame allocations and bytes. Identify retained spills, inlining and allocation elision where observed. Isolate suspend/resume cost with a controlled completion path so file latency cannot mask compiler effects.
- [ ] Report native stack usage of entry, resume and destroy paths separately from the persistent coroutine frame size and alignment. Document measurement method, distinguish static estimates from observed peaks, and flag unknown bounds. Explain how the caller or callee obtains correctly sized storage when the target is unknown at compile time. Verify both targets resume and clean up correctly.
- [ ] Summarize the implications for Kolt's native calling convention and whether indirect calls require extra allocation or ABI changes.

No general Task library or production backend commitment. Related work: #85 and #92.

[LLVM coroutines](https://llvm.org/docs/Coroutines.html) · [libuv filesystem API](https://docs.libuv.org/en/v1.x/fs.html)

## Native handoff baseline for #105

[ADR 0004](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/kolt/adr/0004-async-interop.md) · [Guide](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/guide/async.md) · PR #106

- [ ] Document the generated resume and destroy entry points, frame ownership and the exact point where the caller knows the coroutine has yielded. Show which thread owns the libuv loop and which operations must stay there.
- [ ] Add a deterministic early-completion test using a native test hook. Publish completion before suspension is acknowledged and again in the opposite order in a separate run. Demonstrate no re-entry into an active frame, no lost wakeup and exactly one resume. Report which parts can be reused by #105.
- [ ] Keep this baseline independent of CLR and Kolt. Cross-thread execution of Kolt code belongs to #105.

## Synchronous native baseline after #62
- [ ] Emit a synchronous integer kernel via LLVM IRBuilder over preallocated unmanaged storage, using the same workload and checksum as #62 where practical. Export a C ABI entry point usable by ordinary P/Invoke. Keep this standalone, without Kolt compiler integration.
- [ ] Record ABI, optimization level, transition-free native baseline and reproducible artifacts for #105. Do not duplicate the GC benchmark or expand into a production backend.

## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)

## Question
Can a native coroutine compiled from Kolt source call a CLR method, await its Task<T> without blocking the native event loop, and resume on a different OS thread with the correct result?

Keep #104 standalone. Reuse its findings about LLVM coroutine lowering and libuv. #85 is a self-hosting audit and does not guarantee this capability.

## Target Kolt source (proposed syntax)
```kotlin
import InteropProbe.Reader

fun readValue(seed: Int): Int {
    val task = Reader.ReadAsync()
    val value = task.await()
    return seed + value
}
```

Provide a small C# fixture returning Task<int> with controllable completion. Getting the task alone must not suspend. Infer suspension from await in this example and its direct caller. Verify that the pre-await local survives. Use an integer first to isolate scheduling and lifetime from string marshalling.

## Prototype boundary
- Identify missing compiler support first. Build the minimum isolated path from actual Kolt source to native code for this sample and document any experimental restrictions. Show generated IR or equivalent evidence. A hand-written C++ coroutine or a CLR-only Kolt method can help test components but cannot satisfy the end-to-end goal.
- Use CLR interop for the call and a managed adapter to observe completion. For an already completed task, extract the outcome directly. For pending work, register a continuation, suspend the native coroutine and return control to the loop. No synchronous waits or polling.
- Keep managed objects rooted via opaque handles. Support cross-thread native resumption using an existing execution facility such as a CLR worker. Keep libuv operations that require loop affinity on the owning loop. If using uv_async_send, drain queued records despite coalescing. Returning all continuations to the original loop thread cannot satisfy the migration requirement. Define the registration/suspension handshake to prevent premature or duplicate resume. Transport success, exceptions and cancellation safely across the ABI.
- Specify ownership and release points for the native frame, pending operation and managed handles. Handle late callbacks after cancellation or teardown.

## Mandatory cross-thread resumption
- [ ] Force a pending await on OS thread A. After confirmed suspension, resume the same native coroutine on a distinct OS thread B while A remains alive. Record and assert different OS thread IDs inside the coroutine immediately before and after await. Correlate by coroutine ID. A callback on B followed by resumption on A fails this test. Migration must be supported, not forced for every await.
- [ ] Verify that the saved local and result are visible on B. Establish synchronized ownership transfer of the suspended frame, with no concurrent resume or destruction. Document how thread-affine resources and pointers into the original thread's stack are excluded or protected. Exercise completion and cancellation races across threads.

## Acceptance evidence
- [ ] Reproducible build/run steps and a trace from the Kolt call through CLR completion back to the native caller with the expected result. Demonstrate loop progress while the task is pending.
- [ ] Test immediate and delayed success, completion during registration, failure, cancellation and concurrent completions. Verify exactly one terminal outcome per operation, no lost wakeups, no leaked handles or frames, including under forced GC.
- [ ] Measure added allocations, handle counts and interop transitions for immediate and pending paths. Summarize remaining compiler/runtime work and feasibility.

No production scheduler, general Task library or changes to #104.

## Direct CLR completion and native resume

[ADR 0004](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/kolt/adr/0004-async-interop.md) · [Guide](https://github.com/AlexeyShirshov/kolt-lang/blob/59b86dbd58f874d09c4a078c67df2c9f80fd0441/docs/guide/async.md) · PR #106

- [ ] Demonstrate direct resumption via a managed Task continuation calling a native C ABI trampoline with an opaque operation token. Use an existing CLR worker if needed. Show that the managed await path works without a libuv wakeup, a dedicated waiting thread or a Kolt scheduler. Keep loop-affine work on the owning loop.
- [ ] Trace both orderings of outcome publication and suspension acknowledgement, including inline completion during registration. Require a synchronized single claim before resume, no re-entry into a running frame, and no use of a retired token. Exercise cancellation racing completion and prove safe handle release under GC.
- [ ] For the mandatory migration test, hold completion until the native caller confirms suspension on A. Arrange execution on distinct B while A remains alive. ConfigureAwait(false) alone cannot guarantee this. Record the native thread IDs inside the same coroutine and verify seed 7 plus result 35 yields 42. Separately verify the already-completed fast path without forcing a thread switch.
- [ ] Show that returning a Task alone does not infer suspension. Compare it with awaiting the same Task and calling the suspending wrapper. Record any unsupported compiler steps explicitly.

## Mixed synchronous execution prototype — follow-up to #34 and #62
- [ ] Compile a small actual Kolt source sample containing a managed caller, an LLVM-generated synchronous native kernel and a managed call from native through a reverse P/Invoke adapter. Demonstrate managed → native → managed → native → managed execution with correct results; generate boundary glue in the isolated prototype, not by replacing the Kolt kernel with handwritten C++.
- [ ] Reuse #62 methodology: ordinary P/Invoke (no SuppressGCTransition), equivalent allocation-free IL/native kernels, forced blocking GC and timestamped progress. Measure transition overhead, native progress during suspension, managed callback/re-entry delay and batch-size crossover separately. Compare without forced GC and report inconclusive cases.
- [ ] Exercise scoped shared and exclusive mutable access to stable unmanaged buffers (lend / lend mutable as experimental contracts, not production ownership syntax support). Verify in-place updates, lifetime and no retention; explicitly distinguish runtime checks from static guarantees. Use opaque rooted handles for managed references, pin movable storage when required, and contain exceptions across ABI boundaries. #34 experimental GC is optional and must not be assumed safe or required; any optional zero-copy CLR-array test must state its prerequisites and limitations.
- [ ] Document a minimal rule for selecting eligible native regions and show generated IL/LLVM IR and transition stubs; reject unsupported managed operations or route them through explicit adapters. No general automatic partitioner, production LLVM backend, production ownership checker or custom GC integration in 0.2.0. Preserve existing async and cross-thread acceptance criteria.

## Prior CHECK r1 — two-scope verdict (complete, verbatim: check-report-step23-r1.md sha256 b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19)

## A. Шаг 23 — `not accepted`

`N=23 / r=1 / n=1/3`. Проверен замороженный `step23/final-report-104.md`, SHA‑256 `614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9`, на HEAD `fa6f3bc5081a648d5a9d67354935e2670a499ba0`. Привязка — READY receipt, журнал проверки и аттестация checkpoint (`cmp` exit 0, SHA‑256 `4b662c7c67b4f411c50fcc4cc5e07f1baf6a6c3e3f6e3801f7282c66cfc2f705`).

Критерии `plan-step23-boundary.md:11–21` покрывают итоговый отчёт и отделяют его приёмку от полного gate #104. Критерии проверяемы; дефекта PLAN не установлено. Метод: сверка утверждений отчёта с принятыми наблюдениями IR, дизассемблированием и трассами. `verify_step23.py` завершился с exit 0, 108/108, но его проверки пинов, чисел и формулировок не разрешают приведённые ниже семантические противоречия.

| Критерий | Статус | Основание |
|---|---|---|
| `104-O4` | `unmet` | Основной вывод подтверждён: выбранный ramp выделяет кадр **40/72 Б**, alignment **8 Б**; при одинаковой цели и оптимизации — **1 frame allocation/read**, та же сигнатура и тот же путь resume. `llvm-objdump -dr` (exit 0) показывает косвенный вход при O0 и O2; `run_matrix.py` — три запуска, каждый exit 0, 321/321. Синхронный C ABI отделён. Но описание освобождения кадра и механизма исчезновения `.cleanup` не согласуется со свидетельствами. |
| `104-E5` | `unmet` | **GO для изолированного прототипа / NO-GO для production** обоснованы в пределах стенда. Блокеры отделены от рисков; сумма **39–76 человеко-дней** верна, допущения и исключения указаны, срок не обещан. Границы timing, stack, PLT и native-only baseline соблюдены. Но отчёт утверждает соблюдение инварианта владения на исполненных путях, когда сохранённая трасса прямо показывает исключение. |

**Подтверждённые находки, обе существенные, `N=23/r=1/n=1/3`:**

- **`104-O4/outlined-cleanup-attribution`.** В `final-report-104.md:40–50` отдельному `.cleanup` приписано освобождение живого кадра. `step9/observation-step9.md:103–117` различает освобождение блока в destroy-пути и `free(null)` в отдельном `.cleanup`. В `final-report-104.md:88` отсутствие символа при O2 названо слиянием тел, хотя строка 40 механизм не утверждает. Для матрицы шага 17 доказано отсутствие отдельного символа, не слияние (`step17/observation-step17.md:94–129,214–228`). Это возвращение отдельного утверждения, уже снятого коррекцией №1 шага 17; ошибка того шага о составе сохранённого состояния здесь не повторилась.
- **`104-E5/terminal-destroy-guard`** (также `104-ST4`). В `final-report-104.md:171–176` запрет destroy при `yield_confirmed=false` сформулирован без оговорки, и заявлено, что адаптер выполняет этот инвариант на исполненных путях. На детерминированном reject ramp уже вернулся с `done=1, yield_confirmed=0`, после чего тот же кадр был уничтожен ровно один раз, без callback и resume (`step12/observation-step12.md:112–124,144–171`). Трасса не показывает дефект runtime: она опровергает описание инварианта. Запрет входа в активный или ещё не подтверждённый **pending** frame не равен запрету уничтожить уже завершённый frame. Для шага 23 это новая находка; прежнего исправления нет.

## B. Полный gate #104 — `not accepted`

Проверены все пункты оригинала #104 по ID из `plan-r1.md:34–55`. Прежние результаты зачтены по тому, что показали их наблюдения и прогоны, а не по одному факту прежней приёмки.

| Критерий | Статус | Свидетельство и граница |
|---|---|---|
| `104-ST1` | `met` | Изолированный C++20/LLVM IRBuilder генерирует IR напрямую, без `co_await`, Clang IR и ручной корутины (`step9/observation-step9.md:36–76`). Сравнение от базы `a35bd10c…` — exit 0, 964 tracked-пути, все в `.pdca/`; штатная сборка и Kolt не затронуты. |
| `104-ST2` | `met` | `opt -passes=verify` до и после lowering — exit 0; `llc` — три выпуска объекта, exit 0; `g++ … -luv` — три успешные линковки. Снимки разделяют spill/reload, введённые lowering, и протокол allocation/free, заданный генератором (`step9/`, `step10/`, `step11/`). |
| `104-ST3` | `met` | Реальный `uv_fs_read`, возврат при pending, callback и один resume того же кадра на loop-потоке. В исходном IR ожидаемый байт вычисляется до suspend; lowering сохраняет `seed` и восстанавливает из него то же значение, не создавая независимое значение после resume. При тех же 20 байтах `host input.txt 67` дал exit 0, а контроль с seed 68 — `valid=0`, ожидаемый exit 1. Доказана сохранность семантического значения, не отдельного слота `%expected` (`step9/observation-step9.md:58–99`, `step11/check-report-step11-accepted.md:7–10`). |
| `104-ST4` | `unmet` | Владельцы, удержание до терминального callback, cleanup и переиспользование буфера подтверждены моделью и трассами. Но итоговая формулировка checker-инварианта противоречит терминальному reject, как указано выше. |
| `104-E1` | `met` | Рецепт, версии LLVM 14.0.0/GCC 11.4.0/libuv 1.43.0, target, парные IR-снимки и трассы сохранены. Три `host <fixture> 67` — exit 0, 34/34 на запуск (`step11/observation-step11.md:24–37,68–104`). |
| `104-E2` | `met` | Инъекция `UV_EINVAL` без callback/resume, реальная async-ошибка `UV_EISDIR`, реальная queued-отмена `UV_ECANCELED`. Сценарии дали ожидаемый exit 1, однократный cleanup/destroy и `uv_loop_close=0`; позднего доступа или двойного resume в этих сценариях не наблюдалось (`step12/`–`step14/`). Реальный отрицательный возврат libuv при подаче и гонка поздней отмены через корутину не проверены и не подменяются инъекцией. |
| `104-E3` | `met` | `host20 <input> 67 20 100` — три запуска, exit 0; 300 чтений после прогрева: **1 × 40 Б/read** для frame, остальные категории — 0 только в PLT-окнах O0/direct/small. Встроенное хранилище и пробелы перехвата указаны; startup и компилятор не входят в выборку (`step20/`). |
| `104-E4` | `met` | `count_loc21.py` — exit 0, 28/28: **267** строк IR-gen и **858** строк glue. Worker pool отделяет блокирующую файловую работу от доставки на loop; hook без I/O не измеряет очередь или чтение (`step21/observation-step21.md:222–304`). |
| `104-E5` | `unmet` | Рекомендация и оценка подтверждены; остаётся противоречие в описании проверенных гарантий владения. |
| `104-O1` | `met` | Матрица проверяет гипотезы об оптимизации и косвенном входе: одинаковое реальное чтение, lowering при O0/O2, две ABI-совместимые цели с разным live state, runtime-адрес и `callq *%rax`. Три `run_matrix.py` — exit 0, 321/321 каждый (`step17/`). |
| `104-O2` | `met` | Принятые артефакты шагов 17–18 покрывают IR, машинный код, размер, spills/inlining/elision и frame bytes по ячейкам. 24 hook-запуска — exit 0, **54–152 нс** медианы пары без I/O; причинная цена indirect/O2 не установлена. Утверждение нового отчёта о слиянии тел не зачтено. |
| `104-O3` | `met` | `run_stack.py` — три запуска, exit 0, 437/437. Покрытые пики entry/resume/destroy — **72–104 / 56–120 / 8–120 Б**, отдельно от heap frame **40/72 Б**, alignment **8 Б**. Static и sampled различены, вклады `malloc/free` неизвестны, worst case не заявлен. Обе цели успешно resume/destroy (`step17/`, `step19/`). |
| `104-O4` | `unmet` | Вывод о callee-allocated storage и отсутствии дополнительной frame-аллокации или смены ABI подтверждён; итоговое описание cleanup не принято. |
| `104-H1` | `met` | Шаг 15 подтверждает generated helpers, владельца frame и loop-affine операции. Возврат ramp с `done=0` и отдельная запись `yield_confirmed` различены по событиям. |
| `104-H2` | `met` | Оба native hook-порядка исполнены отдельно, exit 0: один resume того же кадра, без re-entry и потерянного пробуждения. Ранний исход опубликован после возврата ramp, но до acknowledgement. Переиспользуемые слот, recheck и claim описаны (`step15/`, отчёт § Native handoff). |
| `104-H3` | `met` | Рецепт линковки и трассы шага 15 подтверждают standalone native handoff без CLR/Kolt; межпоточное возобновление не заявлено. |
| `104-N1` | `met` | `host_verify_o{0,2} verify` — exit 0, по 16 случаев. IRBuilder-ядро использует предварительно выделенные unmanaged-буферы, экспортирует SysV C ABI, состояние и checksum совпадают с исполненным C-эталоном #62 (`step22/`). Пригодность сигнатуры не означает проверенную CLR-загрузку. |
| `104-N2` | `met` | ABI, уровни оптимизации и воспроизводимые артефакты записаны. 30 нативных запусков — exit 0; при `n=4096` **11 722 / 5 872 нс/batch** на O0/O2, без managed transition и без повторения GC-бенчмарка (`step22/`). |

**Маршрут: CHECK → DO, содержательная коррекция отчёта.** Сохранённых свидетельств достаточно для устранения противоречий о cleanup и terminal destroy; повторять прогоны при неизменных входах не требуется. Затем повторный CHECK отчёта и gate. До принятия шага локальный автокоммит не выполнять; **#105 остаётся закрытым**, удалённых действий нет.

Уверенность высокая в подтверждённых находках и результатах на закреплённом LLVM 14/libuv 1.43.0/x86‑64. Этот CHECK не устанавливает production ABI, статическую безопасность владения, полные границы стека или поведение CLR.

## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).

## Cycle brief

mode: candidate

- Receipt kind: Step 23 CORRECTIVE candidate at n=2/3, READY for recheck (corrective freeze pair attested above; corrective pending packet `check-packet-step23-corrective-pending-attestation.md` sha256 70515aca8c575c9ac24fad36e019cc886ea9473931c44a778faf4a3874d81d0a preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; n=1 pending packet and n=1 ready receipt also preserved unchanged).
- TWO DISTINCT VERDICTS required (do not merge, do not infer one from the other; NOT a campaign whole-goal CHECK):
  (a) STEP verdict on the corrected final report itself against criteria 104-O4 and 104-E5 (ABI, frame storage for unknown target, matched direct/indirect, sync-vs-coroutine separation, scoped GO/NO-GO, blockers vs risks, 39-76 person-day estimate, observed-vs-static separation, evidence-bound numbers, and the two corrected claims below).
  (b) SEPARATE GATE verdict: explicit independent coverage of ALL original #104 requirements (complete original inline above) using earlier accepted evidence where it covers each requirement, including standalone experiment and its limits, behavior and measurements, native handoff, sync baseline, and the corrected report. If recheck confirms only (a) or finds a mandatory gap, #105 stays closed.
  Acceptance of the report under (a) does NOT by itself open #105 or imply (b); #105 stays closed until both verdicts accept (and a planner boundary decision opens it).
- Prior CHECK and exact fix history (judge the corrections against these keys):
  - CHECK r1 at N=23/r=1/n=1/3 `not accepted` both scopes (verbatim section above, ses_d47b962c1ffesih9R5a2mPF7sb): findings `104-O4/outlined-cleanup-attribution` and `104-E5/terminal-destroy-guard` (also 104-ST4), both confirmed substantial.
  - History verified before correction: both Step23 keys first occurrence at Step 23 (grep count 0 in status before corrective write, no prior fix/recurrence for either key); Step 17 stable key `104-INDIRECT-MATRIX-3/retained-state-attribution` is DISTINCT (first there at n=1, fix 1 applied at Step 17 n=2, recurrence refuted at recheck; cleanup-merge wording was secondary in that fix, not this key). No confirmed same-key recurrence -> no hold applied. Outgoing n=1 preserved; attempt advanced 1/3 -> 2/3 only when substantive correction started (status Step 23 record + progress rows, defect-history rows for both keys in status Step 23 §Defect history).
  - Fix 1 (`104-O4/outlined-cleanup-attribution`): corrected cleanup/destroy attribution from saved facts only — live-block release is in the destroy path (`dyn.free` -> `@free(block)`, step9 post:212,302); separate outlined `.cleanup` calls `@free(null)` (post:398) and does not free the live block; at O2 the separate `.cleanup` body is absent as a symbol and `.destroy` is observably simplified, with NO merger/elision mechanism claimed. Swept across entry-point table, storage section, allocation-elision bullet, handoff section and coverage matrix.
  - Fix 1 (`104-E5/terminal-destroy-guard`, also 104-ST4): unqualified "no destroy when yield_confirmed=false / adapter enforces on executed paths" removed. Corrected rule distinguishes an AWAITING (pending) frame — no resume/entry/destroy before yield confirmation, incl. yield_confirmed=false for such a frame — from an ALREADY-COMPLETED frame after immediate rejection (final suspend nulled ResumeFn, done=1 at ramp return with yield_confirmed=0), which may be destroyed exactly once without yield confirmation (step12 seq 12-15; model state completed -> destroyed, step6). Model wording vs runtime behaviour now stated explicitly; no runtime defect is claimed by the trace. Swept across lifetime bullets, invariant paragraph, handoff yield point and coverage matrix rows (intrinsics/ownership/immediate-failure).
- Saved runtime proof (exact refs, unchanged; judge corrections against these, no reruns performed or needed):
  - step9/observation-step9.md:112-117,126 — dyn.free in resume/destroy bodies calls `@free(block)` (post:212,302); cleanup function `@free(null)` (post:398) literally as printed by lowering, not interpreted as freeing a live block; generator-side `coro.free` + conditional `@free` form from pre-IR carried into outlined bodies.
  - step12/observation-step12.md:107-124,144-171 — reject trace seq: submit rc=-22 INJECTED (no libuv call) -> generated cleanup/publish/store(false) -> `suspend_read_returned(done=1)` -> `terminal_submit_rejected_detected(done=1, yield_confirmed=0, resume_count=0, read_callback_count=0)` -> destroy_begin/destroy_end same handle exactly once -> buffer reusable; final suspend (ResumeFn nulled, post:90-91) distinguished from pending by observation.
  - step17/observation-step17.md:94-129,214-228 — matrix scope incl. `.cleanup` when a separate body exists; at O2 no separate `.cleanup` body as symbol (observed absence, mechanism not claimed — corrective finding there was retained-state attribution under the distinct Step17 key); runtime frame free matched in destroy window, 1 alloc/read all cells.
  - step16/observation-step16.md (O2 `.destroy` simplified to tail free observed) and step15/observation-step15.md (two yield phenomena: ramp return done=0 vs host yield_confirmed record; helpers/frame ownership) — cited in corrected report without widening claims.
  - step6/ownership-model-104.md — state machine incl. `completed → destroyed`, OWN-R/OWN-I/OWN-U separation (checker invariants are future work; pending/completed distinction now required in their formulation).
- Unchanged substance to re-judge under (a)/(b) (correction was report-only; code, IR and raw traces unchanged; report verification 117/117 as reported): callee-allocated storage 40/72B align8 with indirect requiring no extra frame allocations or ABI change in the tested configuration (matched within-target O0/O2 direct/indirect); sync C ABI separated and native-only (no CLR/PInvoke/GC claimed); Step18 timing descriptive only (hook, timer floor 21ns quantum ~11ns, no causal attribution); Step19 stack covered values + UNKNOWN_malloc/UNKNOWN_free without upper bounds, not worst case; Step20 zeros within PLT interception coverage for O0/direct/small only; Step21 LOC 267/858 with corrected unmeasured wording (neither measured zero nor proven nonzero); scoped GO for isolated prototype / NO-GO for production; estimate 39-76 person-days is an integration estimate with assumptions/exclusions, not a deadline.
- Criteria sources: boundary PLAN inline above (104-O4, 104-E5 for output (a)); complete original #104 inline above (output (b)). Global criteria unchanged (status top-level record).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD fa6f3bc5081a648d5a9d67354935e2670a499ba0.
- Status path: .pdca/status/issue-104-105.md (sha256 618ad3493e247a19afd2e20f825b7a47f31a525052a9a8d620cf53c8e661fdf4, == external copy, cmp exit 0 — attested above). Status/candidate/counters preserved by this packaging dispatch; no new tests/reruns/commit/provisioning/remote/publication.
- Evidence root (Step 23): .pdca/issue-104-105/rv1/step23/.
- Counters: Cycle N=23, Plan revision r=1, Attempt n=2/3, contract rv1. Step 22 closed preserved; outgoing Step 22 writer idle/manual (recorded at boundary). Defect history (exact): Step23 keys above (fixes applied at n=2, recheck pending); Step17 key distinct, closed with recurrence refuted — full rows in status Step 23 §Defect history and campaign history.
- Git policy (frozen for this dispatch): NO commit before independent recheck acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after recheck (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47be6d36ffepTo1w0gEMG56tR. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen corrected candidate (Step 23, n=2):
  - final-report-104.md sha256=d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8
  - do-report-step23.md sha256=88f09768db2967bf3598be8d0f6c452e3139752c69555ba7475fac2fe0b9bcfd
  - check-report-step23-r1.md sha256=b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19
  - check-packet-step23-corrective-pending-attestation.md sha256=70515aca8c575c9ac24fad36e019cc886ea9473931c44a778faf4a3874d81d0a
  - check-packet-step23-pending-attestation.md sha256=d23ee03b6cb613a8ff634157ac2abc6462b4be60ca0b43f3c301ea148bfa7455
  - check-receipt-step23-ready.md sha256=fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3
  - final-report-104-n1-superseded.md sha256=614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9
  - do-report-step23-n1-superseded.md sha256=9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594
  - verify_step23.py sha256=b8945739aba5364d739ed2d6e47c689df3dc9ee2c2d8646f60e0477d70a4db47
  - advance_status23.py sha256=248289c567d9447e21e78849147ac40ee3d21cf12d31ac3cb059fbe5e9e47de2
  - freeze_corrective_status23.py sha256=9c85fac68d6d72d8e7916df6cc45197d1c03a49c7b5cfb339791e2a6b08e9558
  - copy_checkpoint_correct23.py sha256=fe7e34bc23eeadeb125953310323bd58e852d545597330ad9b0dd8c4174ef45c
  - build_corrective_packet23.py sha256=68cde49861d5ae6eaf2dac16327609ef80f9ceb42a0343865aef46a3469793ac
  - logs/verify-step23.log sha256=cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac
  - logs/verify-step23-n1.log sha256=c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12
  - logs/verify-step23-first-failed.log sha256=aae51526c7c71f50606433e155408e67bf4e75d9f8220cdd749aca827962360b
  - logs/compat-step23.log sha256=9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf
  - logs/task-start-compat-step23.log sha256=07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5
- Evidence map / pointers (accepted artifacts by exact ref; full logs under their step evidence roots, not summaries):
  - final-report-104.md §«Карта покрытия исходных требований #104» (as corrected) — row per original requirement bound to accepted evidence; appendix pins in the report are the evidence-map anchors.
  - step6/ownership-model-104.md sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499 — ownership model OWN-R/OWN-I/OWN-U, completed -> destroyed state.
  - step9/observation-step9.md sha256 a61890f2816ff43f8e4329e7092b088ae2f4db553e8106bb8db26b27a3579ed9 — IRBuilder pre/post lowering (runtime proof for cleanup fix: post:212,302 vs post:398).
  - step11/observation-step11.md sha256 31f2286b11ac9ac9e5a8618a1a93b835edcde82f0b5a89e010f21ea5f84cae2f — successful real read; step12/observation-step12.md sha256 657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7 — injected reject terminal trace (runtime proof for guard fix: done=1, yield_confirmed=0, destroy once, seq 12-15); step13/observation-step13.md sha256 be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238 — async UV_EISDIR; step14/observation-step14.md sha256 0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64 — queued cancel UV_ECANCELED.
  - step15/observation-step15.md sha256 f104105e55356602a464fc053269d2bb4a7d650a5ff595dd3fcaf24a6b224049 — native handoff both hook orderings, yield points.
  - step16/observation-step16.md sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0 — O0/O2 direct corrected; O2 destroy simplification observed.
  - step17/observation-step17.md sha256 9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b — matrix, code sizes, spills/elision, frame 1/read 40/72B; corrective section on cleanup-absence language under the distinct Step17 key.
  - step18/observation-step18.md sha256 6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a — isolated suspend/resume timing, no causal attribution.
  - step19/observation-step19.md sha256 798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109 — native stack covered/UNKNOWN.
  - step20/observation-step20.md sha256 0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f — separated real-read allocations O0/direct/small.
  - step21/observation-step21.md sha256 a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792 — LOC 267/858 + worker caveat (wording corrected only in Step23 report).
  - step22/observation-step22.md sha256 f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873 — sync native baseline.
  - logs/verify-step23.log — 117/117 PASS at n=2 (prior 108 + 9 corrective checks); logs/verify-step23-n1.log — preserved n=1 verifier PASS against superseded snapshot; logs/verify-step23-first-failed.log — preserved n=1 first pass 106/108.
  - logs/compat-step23.log — backward-compatible vs HEAD PASS (status only, n=1 basis preserved; verifier rechecked tracked diff at n=2); logs/task-start-compat-step23.log — cumulative from a35bd10c25993937e578e981adc92c2c908fc7a4 PASS (22 commits, 964 delta paths .pdca-only).
  - ../logs/external-checkpoint-copy-freeze-step23.log — n=1 freeze copy (pair 4b662c7c…); ../logs/external-checkpoint-copy-corrective-step23.log — corrective copy cp/cmp exits 0, both sha256 618ad349…661fdf4, sizes 900966/900966, HEAD/branch recorded; pair attested above (literal).
  - do-report-step23.md — corrective DO summary: provenance/fix history, corrections, evidence exits and boundary.
- Known limits (judge transparently): corrections are report-only from saved traces (no reruns); Step18 timing has no causal attribution; Step19 stack upper bounds unknown (UNKNOWN_malloc/UNKNOWN_free), not worst case; Step20 zeros are PLT-coverage-scoped and single-cell; Step21 unmeasured real-read time is neither zero nor proven nonzero; Step22 is native-only (no CLR/PInvoke/GC); static ownership checker unimplemented (observed lifetimes only, with pending/completed distinction now stated); estimate 39-76 person-days is an estimate, not a deadline. #105 not opened by this step.

<!-- end CHECK handoff -->
