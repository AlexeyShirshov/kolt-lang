# CHECK handoff (source-bound) — Step 17 recheck, N=17/r=1/n=2/3

Executor packaging note: this handoff binds the literal primary confirmation below to the prior complete recheck packet, reproduced verbatim inline after it. The original packet remains byte-identical in place at /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md (sha256 7e62710e652a08135b487839354c829e3492a198199b512c91ce44aa9e8d236d, 61140 bytes); it was not renamed or moved. Status/candidate/counters unchanged (status sha256 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049).

## Primary confirmation of access (literal)

PRIMARY CONFIRMATION OF ACCESS — step-17 recheck handoff. The previously denied read used a MALFORMED path missing the '.pdca/issue-104-105' segment: /home/alex/sources/kolt-lang-worktrees/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md (verified absent). The CORRECT path is a different, permitted path, live-verified by primary just now (sha256sum+stat): relative '.pdca/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md' (absolute /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md), sha256 7e62710e652a08135b487839354c829e3492a198199b512c91ce44aa9e8d236d, 61140 bytes, mode 644, owner alex. Your read allow '.pdca/**' covers it; in this same session you completed reads of the correct absolute '.pdca/…' first receipt and many relative '.pdca/…' artifacts. Access to this exact path is therefore confirmed restored; reading it is a new operation on a different path, not a retry of the denied call. Please read it through its end marker and proceed with the recheck verdict. Candidate, packet and counters N=17/r=1/n=2/3 unchanged; no new runs.

## Prior complete recheck packet (verbatim inline; original sha256 7e62710e652a08135b487839354c829e3492a198199b512c91ce44aa9e8d236d)

# CHECK receipt — Step 17 READY RECHECK (corrective freeze pair attested by primary)
READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads); executor verified pair/candidate hashes before assembling this receipt (mismatch would hold packaging). Counters N=17/r=1/n=2/3 from status (corrective attempt).

## Primary attestation (literal, supplied by driver)

PRIMARY ATTESTATION — step-17 corrective-attempt checkpoint pair (N=17/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective-step17.log`)
- cmp exit 0; sizes 651237/651237; mtimes 2026-12-27 19:06:37 +0500 / 19:06:37 +0500.
- Git: ahead 2 (steps 15–16 local commits, not pushed); only status file modified-uncommitted; no step-17 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2c1a6a57…ddada0049, superseding 9c6de795… pair.

Proceed with recheck of step 17 (corrective attempt n=2/3): comparative report corrected — frame-preserved state is `seed` (plus eight source words for the large target); derived values are computed after resume; the .cleanup-merger claim is withdrawn (O2: absence of a separate .cleanup body confirmed, merger not claimed); code, IR and raw logs unchanged; no new runs. No commit before acceptance; no push/PR without fresh approval.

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

## Overlay: pdca-coder sections applicable to Step 17 (verbatim)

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

## PLAN Step 17 boundary (complete, verbatim)

# PLAN — открыть шаг 17: матрица прямых и косвенных вызовов #104

**Форма:** `pdca / incremental`, по `plan-r1`. **Overlay:** `pdca-coder`. Запрос «pdca 104 105 автономно автокомит от релизной ветки 2» и исходные критерии #104/#105 не меняются.

**Принятая опора.** Шаг 16 закрыт (`N=16/r=1/n=2/3`), чистый HEAD `708961da585d796a4e87c955e0f006bb785ff450`. Для прямой пары O0/O2 приняты `1 frame allocation/read` и `40` запрошенных байт на чтение в обоих вариантах; layout кадра — `40 B`, alignment — `8 B`. Исправленный отчёт подтверждает освобождение при `.destroy` того же handle, а не при `.resume`. Это baseline одного прямого вызова, не результат для второй цели или косвенного вызова. Шаг 16 не переоткрывать.

## Результат и приёмка шага 17

**Одна воспроизводимая сравнительная матрица O0/O2 × прямой/косвенный вызов × две ABI-совместимые цели** на одном и том же успешном чтении. В этом шаге сравниваются сгенерированный код и затраты на persistent frame; время suspend/resume и native stack остаются отдельными замерами.

| ID и источник | Критерий шага | Наблюдаемость |
|---|---|---|
| `104-INDIRECT-MATRIX-1` — из `104-O1`, `104-O3` | Обе цели имеют один ABI вызова и разный объём состояния, вычисленного до suspension и реально нужного после resume. Для каждой цели работают прямой и runtime-selected вызов при O0 и O2; **фактический coroutine lowering выполнен в обоих вариантах**. Во всех случаях проверяются результат одного и того же чтения, resume и cleanup. | IR и параметры цепочек сборки показывают разницу live state и lowering, а трассы — выбранную цель и завершение операции. Различие исходного live state не требует заранее заданного различия физических размеров frame после оптимизации. |
| `104-INDIRECT-MATRIX-2` — из `104-O1`, `104-O3` | Цель косвенного вызова выбирается во время исполнения; машинный код сохраняет косвенный **входной вызов выбранной цели** при O0 и O2. Описано, как обе цели получают storage нужного размера и выравнивания, когда цель не известна при компиляции вызывающего. | Машинный код исполняемого пути и запись реально выбранной цели отличают косвенный входной вызов от двух прямых веток, девиртуализации или косвенного `.resume` в coroutine ABI. Описание storage связывается с фактическим layout и наблюдаемым выделением/освобождением обеих целей. |
| `104-INDIRECT-MATRIX-3` — из `104-O2` | Для каждой ячейки сопоставлены IR, машинный код и размер сгенерированного кода в байтах по явно заданной сопоставимой области. Retained spills, inlining и allocation elision отмечены там, где они наблюдаемы. | IR, дизассемблирование и границы подсчёта отделяют код корутины от dispatch glue, хоста и размера ELF-файла. Оптимизация не засчитывается только по отсутствию ожидаемого символа или записи в логе. |
| `104-INDIRECT-MATRIX-4` — из `104-E3`, `104-O2..3` | По каждой ячейке измерены фактически выполненные `frame allocations/read` и запрошенные `frame bytes/read`. Размер и выравнивание persistent frame указаны отдельно, в байтах. | События выделения и освобождения связаны с завершёнными чтениями и правильным handle. Они отличают фактический runtime учёт от `malloc` в IR; отсутствие вызова аллокатора не означает отсутствия frame storage или расхода native stack. |

**Семантика сравнения:** повторные успешные чтения одной нагрузки после прогрева; знаменатель — число завершённых чтений в ячейке. Startup и компилятор исключены; request, buffer, adapter и libuv internals не входят в счётчики frame. Фиксируются условия, разброс и пробелы учёта. Шаг 16 служит численным контролем только при совпадающих условиях; иначе сравнение опирается на прямые контроли новой матрицы. Порога ускорения или экономии нет.

**Обязательный остаток:** изолированное время suspend/resume без файловой задержки; native stack entry/resume/destroy отдельно от frame, со статическими оценками, наблюдёнными пиками и неизвестными границами; полный раздельный учёт затрат на чтение, handwritten LOC и оговорка о libuv worker pool; выводы о calling convention, дополнительных allocations и изменениях ABI; sync baseline #62 и итоговая рекомендация с оценкой интеграции. **#105 не открывать до завершения #104.**

## Ограничения и передача

- **Среда:** закреплённый user-local LLVM 14 (`1:14.0.0-1ubuntu1.1`), без provisioning или `sudo`. Для извлечённых `opt`/`llvm-config` сохраняется `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu`, где `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; для собственных бинарников допустим встроенный rpath. Не полагаться на системный `llvm-config` или `PATH`.
- **Область:** до записи подтвердить `git rev-parse --show-toplevel` = `/home/alex/sources/kolt-lang-worktrees/issue-104-105`. `backward-compatible`: только изолированный эксперимент и свидетельства, без CLR/Kolt-интеграции, изменений штатной сборки, production-кода или существующих тестовых контрактов. Стартовый baseline на `a35bd10c25993937e578e981adc92c2c908fc7a4`: `make verify-frontend`, exit 0, 32 passed; не full gate.
- **Git и граница:** локальный автокоммит только после независимого CHECK и применимых focused checks, на `experiment/104-105-native-async`. Без push, PR, записей в issues, merge, fetch или изменений tracking refs. Outgoing ACT фиксирует **`N=16 → N=17` до открытия шага новым executor**. Назначенный внешний checkpoint обновить и использовать после независимой аттестации.

**Передать executor шаг 17 с `pdca-coder`.**

## Prior CHECK report r1 (complete, verbatim; ses_d4832176cffeZZ0enJ2Z58rs0o)

## Вердикт: `not accepted` — шаг 17, `N=17/r=1/n=1/3`

Все восемь ячеек матрицы подтверждены запусками. Отклонён сравнительный отчёт: он неверно описывает, какие значения LLVM сохраняет в кадре, а какие вычисляет заново после возобновления.

Критерии сверены с `plan-step17-boundary.md:11–18` и исходными требованиями #104. Для границы шага они полны, непротиворечивы и проверяемы. Свидетельства привязаны к аттестованной паре checkpoint: `9c6de795f935cd3d1c9e76d9c07b3bce2c086605eec4a41d436e8f21a01855f6`, `cmp` — exit 0.

| Критерий | Статус | Основание |
|---|---|---|
| `104-INDIRECT-MATRIX-1` | `met` | Генератор и `opt -passes=verify` для обеих ветвей завершились с exit 0. Обе цели имеют общий ABI; large сохраняет восемь дополнительных значений, реально используемых после resume. Все 8 ячеек в каждом из трёх прогонов прошли одинаковое чтение через libuv с проверкой результата, resume и cleanup: 321/321 проверок на прогон. Три пробы с неверным seed дали ожидаемый exit 1 и ноль успешных чтений. |
| `104-INDIRECT-MATRIX-2` | `met` | `llvm-objdump -dr` (exit 0) показывает `callq *%rax` именно в `call_entry_indirect` при O0 и O2; прямые обёртки имеют релокации на соответствующие цели. Трассы связывают выбранный адрес с выполненной целью. Кадр выделяет сама цель; вызывающий не передаёт ни размер, ни storage. |
| `104-INDIRECT-MATRIX-3` | `unmet` | Размеры кода по заявленной области подтверждены: direct/small **943→244 Б**, direct/large **1699→562 Б**, indirect/small **980→252 Б**, indirect/large **1736→570 Б**. Но описание сохранённых значений противоречит дизассемблированию; см. finding ниже. |
| `104-INDIRECT-MATRIX-4` | `met` | В каждой из 24 исполненных ячеек после 20 прогревочных чтений — 100 выделений и 100 совпавших по handle освобождений на 100 успешных чтений. Запрошено **40 Б/чтение** для small, **72 Б/чтение** для large, без разброса между сериями. Отдельно подтверждён layout **40/72 Б**, выравнивание **8 Б**. Основание: `logs/run-step17-run-00{1,2,3}.log:41–49` и `logs/verify-step17.log:17–38`. |

**Подтверждённый дефект отчёта — `104-INDIRECT-MATRIX-3/retained-state-attribution`, существенный, первый на `N=17/r=1/n=1/3`.** Receipt (`:446,477`) и DO-отчёт (`:22–24`) приписывают кадру `%expected` и производные `live.acc`. В `logs/run-step17-run-001.log:519–546,769–774,1625–1628,1795–1807` видно, что small сохраняет `seed`, а `+41` выполняется в `.resume` при обоих уровнях оптимизации. Large сохраняет `seed` и восемь **необработанных** результатов `adapter_live_word`; сложения с `seed` выполняются уже в `.resume` (`:598–655,1013–1041,1675–1717,1846–1870`). Это не дефект выполнения и не опровержение размеров кадра. Отдельно: отсутствие тела `.cleanup` при O2 подтверждено, но само по себе не доказывает заявленное в `observation-step17.md:85–86` слияние.

**Маршрут: CHECK → DO, содержательная коррекция отчёта.** По `104-INDIRECT-MATRIX-3` сравнение должно согласовать исходный IR, фактически сохранённые значения и вычисления после resume. Существующих логов достаточно для коррекции; при неизменных исполняемых входах повторять матрицу не требуется. Локальный автокоммит — только после принятия; публикация не разрешена.

Для записи перехода: в сводном заголовке status (`:20`) остались `ACT` и `2/3`, тогда как запись самого шага (`:1189–1198`) и журнал открытия/заморозки (`:1425–1429`) однозначно фиксируют первую попытку шага 17. Это расхождение учёта, не дефект измерений.

Уверенность высокая в пределах одного 20-байтового workload, двух целей и закреплённого LLVM 14/x86-64. Изолированное время suspend/resume, native stack, полный учёт затрат и синхронный baseline #62 остаются открытыми. #105 не открывать до завершения #104.

## Cycle brief

mode: candidate

- Receipt kind: Step 17 RECHECK of corrected candidate (corrective attempt n=2/3; corrective freeze pair attested above). Prior CHECK r1 (inline above): not accepted at n=1/3 — MATRIX-1/2/4 met, MATRIX-3 unmet on confirmed key 104-INDIRECT-MATRIX-3/retained-state-attribution; route CHECK -> corrective DO -> recheck.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049, == external copy, cmp exit 0 — attested above; supersedes n=1 freeze pair 9c6de795...)
- Evidence root (Step 17): .pdca/issue-104-105/rv1/step17/
- Form/scope: pdca-incremental campaign issue-104-105, Step 17 only; overlay pdca-coder; ONE reproducible 8-cell comparison matrix O0/O2 x direct/runtime-indirect entry x two ABI-compatible generated targets on the same successful read (fixture 20 bytes, seed 67, offset 0). Both targets share one calling ABI and differ in live state computed before suspension and really needed after resume; direct and runtime-selected entry calls work for each target at O0 and O2 with actual coroutine lowering in both. Machine code preserves the indirect ENTRY call of the selected target at O0 and O2; storage obligation for an unknown target is described and bound to observed layout/allocations. Per cell: IR, machine code and generated-code size over an explicitly defined comparable scope; retained spills/inlining/elision only where observable. Per cell: actually executed frame allocations/read and requested frame bytes/read (post-warmup); persistent frame size/alignment separately. Suspend/resume timing and native stack are NOT measured and NOT claimed (separate measurements); #105 not opened. Step 16 is a numeric control ONLY if conditions match (they do not — new generator/module/host successor; observation explains); comparison rests on direct controls inside the new matrix.
- Treatment definition (exact): common input = Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (gen17 CoroEarly->CoroSplit->CoroElide->CoroCleanup already applied by the Step 17 generator, verify pre/post). O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`. O2 = `opt -passes=default<O2>` then same llc at `-O2`. Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; generator binary baked-rpath (run with LD unset in gen log). No provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror step17/src/host.cpp <variant.o> -o <exe> -luv -Wl,--wrap,malloc -Wl,--wrap,free` (host -O2 is a fixed background constant, not the treatment; treatment covers the generated module incl. in-module entry callers). Execution per cell identical: `<exe> build/run-00X/input.txt 67 20 100 <direct|indirect> <small|large>` (warmup 20, measured 100).
- Entry-call construction: in-module callers call_entry_direct_small/large (direct call to the ramp) and call_entry_indirect(fn,seed,op,buf) (call through the function-pointer argument), entry calls marked notail so the transfer stays a literal call instruction; ramps marked noinline and remain separate definitions. Indirect fn is produced host-side by noinline resolve_target(runtime target code) from argv; call_entry_indirect lives in the separately compiled generated object (no LTO), so fn is opaque at the call site. This entry indirect call is distinct from the coroutine .resume dispatch through adapter_resume_or_destroy (coroutine ABI), which is not counted as the entry call.
- Live-state construction (CORRECTED n=2, key 104-INDIRECT-MATRIX-3/retained-state-attribution): source IR computes %expected=seed+41 (small) and live.acc.0..7=adapter_live_word(op,i)+seed (large) BEFORE coro.save/suspend, but the PHYSICAL frame fields are seed (offset 32, both targets) and, for large, the eight RAW adapter_live_word results (offsets 36..64); derived values (+41, word+seed) are rematerialized in .resume at BOTH O0 and O2 (disassembly binding in observation). After resume the generated continuation compares the weighted checksum of the recomputed accumulators against adapter_live_checksum(op) (valid = first-byte && count!=0 && checksum-ok). A first probe with purely seed-derived accumulators was rematerialized by CoroSplit into identical frames — preserved in gen probes and recorded in observation; the opaque-word design is what makes the large frame physically larger (eight raw-word fields).
- Frame metric definition: denominator = successful reads (every per-iteration condition incl. generated result_valid=true and target-correct live-call counts: small 0/0, large 8 word + 1 checksum) with iteration >= warmup in the same process. A frame allocation is a wrapped (--wrap,malloc, statically linked objects only) malloc during the synchronous entry window whose returned pointer equals that iteration's frame handle; requested bytes = its size argument. Snapshot at first measured iteration excludes startup/warmup; shared-library internals unwrapped/excluded. Frame frees classified by handle equality over resume/destroy windows (balance check: matched=1 per iteration in every cell). Persistent frame layout reported separately; no native-stack claim.
- Counters (from status): Cycle N=17, Plan revision r=1, Attempt n=2/3 (corrective; first CHECK r1 at n=1 preserved as outgoing attempt), contract rv1. Step 16 closed N=16/r=1/n=2/3 (ACT completed, accepted, commit 708961da585d796a4e87c955e0f006bb785ff450); Steps 1-16 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: 104-INDIRECT-MATRIX-3/retained-state-attribution — first occurrence N=17/r=1/n=1 (CHECK r1 confirmed; grep of status before correction: 0 prior occurrences/fixes/recurrences); fix 1 applied at n=2 corrective DO (observation/do-report attribution only + builder brief alignment; n=1 snapshots preserved; product untouched, no new runs); recurrence pending this recheck. Evidence-tooling first failures preserved, candidate unchanged at each fix: (1) generator probe build error (IRBuilder indirect-call FTy) and verify failure (function-pointer arg type) — logs/gen-probe001/002-first-failed.log, candidate fixed before freeze; (2) rematerialization probe (identical frames) — logs/gen-probe003/004-first-failed.log, design changed to opaque live words before freeze; (3) runner parser defects (i1/i32 layout, *_Q6 key regex) 307/321 x3 — logs/run-step17-run-00X-first-failed.log, objects byte-identical before/after runner-only fix. Campaign defect history (incl. closed 104-DIRECT-OPT-2/free-path-attribution at Step 16 n=2) preserved in status; no recurrence in this step.
- Criteria sources (exact refs): Step 17 boundary PLAN `.pdca/issue-104-105/rv1/plan-step17-boundary.md` sha256 e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588 (104-INDIRECT-MATRIX-1..4; derived from 104-O1/O2/O3, 104-E3 in scout-issue-104; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 16 @708961da585d796a4e87c955e0f006bb785ff450 (`step16/src/host.cpp` sha256 f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f unchanged; `step16/observation-step16.md` sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 (cmp exit 0, 626656/626656; log `../logs/external-checkpoint-copy-boundary-step17.log`); n=1 freeze pair 9c6de795... superseded as current record by the attested corrective freeze pair above (log `../logs/external-checkpoint-copy-corrective-step17.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen CORRECTED candidate (Step 17 n=2, source-bound; product/IR/raw logs identical to n=1 freeze — pins below include corrected docs, prior CHECK and n=1 snapshots; run-001..003 IR/objects/executables byte-identical by sha256):
  - src/gen17.cpp sha256=8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638
  - src/host.cpp sha256=bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d
  - ir/pre-lowering.ll sha256=a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a
  - ir/post-lowering.ll sha256=8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551
  - observation-step17.md sha256=9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b
  - do-report-step17.md sha256=18c5b3318b000ea797fcf6c728e9cca97b641a39b1d9b866d3dfd4a1e25c03e9
  - check-packet-step17-pending-attestation.md sha256=e98c6ca4ab3af939c0343073b4ba0909f69199b9e9e7c3079a22f59b902fc107
  - build/run-001/o0.ll sha256=7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88
  - build/run-001/o2.ll sha256=6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b
  - build/run-001/o0.o sha256=f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0
  - build/run-001/o2.o sha256=63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925
  - logs/run-step17-run-001.log sha256=028963f0698fc0859b4e7549672363331480889dcc4098f6a83c42fffc65cc89
  - logs/run-step17-run-002.log sha256=3583562e4ff8d4e619f345d980aeba362f8332ddc400ebc70d5a427a33827c67
  - logs/run-step17-run-003.log sha256=0c81eccd8474a61522eca3b57fdeeee6312e885117a2834a83a32a8264826022
  - logs/verify-step17.log sha256=38a060b97056c0374fe294cf1456cbc1783482484158232774f50b78fdceda34
  - logs/probe-wrongseed-step17.log sha256=e8193d1e3700529f409ccaa5c801b85ffd8acb9d1291a71b65b23c689fd81bae
  - logs/compat-step17.log sha256=2000c7d43347425419115e2d708f4e240a56a377f0d0d7138308ec065bcb00e4
  - logs/task-start-compat-step17.log sha256=c124293ddfd0086e5ebd0b49e1d9ee64ee73b18fa66c557ade4f2a51b556756e
  - logs/gen-run001.log sha256=ac922e626163510173157ace22c528c4b874b391c3847069cb49210b39c868fb
  - check-report-step17-r1.md sha256=014c4e7805fe30fab9fb13f6401f5d87edde04bbb592e2860fcfc2fd30ce5392
  - observation-step17-n1-superseded.md sha256=43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c
  - do-report-step17-n1-superseded.md sha256=77c23faf621591ae4561fc569cd3568fda0153da1668f6e597b8cf4ed78f6970
  - advance_status17.py sha256=5492cbc3a282e4a938b2c55e2bdb3363dbf44a616a69e899dc7137193ddd6165
  - freeze_correct_status17.py sha256=1cd6fc6adbe9d70ba21468f41651d359f07093c02dc67d7295d6f7c5c898ef79
- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/gen-run001.log — generator build (pinned llvm-config queries, baked rpath) + run exit 0, VERIFY_PRE_OK/VERIFY_POST_OK, pre/post IR identities. logs/gen-probe001..004-first-failed.log — preserved probe failures incl. rematerialization probe (exploratory, not candidate).
  - logs/run-step17-run-001.log / -002.log / -003.log — per run: opt/verify exits 0 both variants; llc exits 0 both objects; inspections (llvm-nm -S/-u, llvm-objdump -dr, llvm-readobj --sections) exit 0; identical host builds exit 0; 8 cell executions exit 0: checks 321/321 each. Key per-variant numbers (identical every run): IR 46589B (O0, sha256 7bb0bb54...) vs 16070B (O2, 6a9f22d5...); object 7200B (f47d59bb...) vs 3960B (63145f93...); .text 2835B vs 917B; cell code scope (caller + ramp/.resume/.destroy [+ .cleanup when a separate body exists]) O0: direct/small 943B, direct/large 1699B, indirect/small 980B, indirect/large 1736B; O2: 244B, 562B, 252B, 570B (separate .cleanup body absent at O2 by symbols — absence alone does not establish merge, not claimed); measured frame metric every cell: 100 allocations/100 successful reads = 1.000000/read, 4000B small / 7200B large = 40.000000 / 72.000000 requested bytes/read, zero variance across 24 cell executions; frame-free matched 100 measured per cell; matched-caller offset inside the chosen ramp (O0 32; O2 25-26 by target).
  - Per-iteration trace (every iteration, every cell): iteration_begin(entry_mode/selected_target) -> suspend_read_call_begin(selected_fn_ptr == runtime address of chosen ramp, direct_call/indirect_call token by mode) -> [large only: 8x adapter_live_word_call] -> adapter_submit_read(rc=0, LIBUV, offset=0) -> suspend_read_returned(done=0, mode/target tokens) -> frame_allocation_classified(matched=1, requested_size=40|72, overflow=0) -> yield_confirmed -> read_callback(result=20) -> read_bytes_copied(20) -> read_cleanup(1) -> outcome_published(tag=1) -> resume_begin -> generated tag/count/first getters [large: adapter_live_checksum_call] -> adapter_store_result_valid(1) inside resume -> resume_end(done=1) -> destroy(1) -> frame_free_classified(matched=1) -> iteration_complete(ok=1, live counts, mode/target). Snapshot event at iteration 20 binds measured delta; runner recomputes numerator/denominator from events independently of host summary (321 checks/runner run cover IR structure, symbols, disassembly shapes, per-cell traces/metrics).
  - IR/machine-code observations (in run logs, re-checked by verifier): frame types small {ptr,ptr,i8*,i8*,i32,i1} size 40 align 8 and large {ptr,ptr,i8*,i8*,i32x9,i1} size 72 align 8, identical across variants (dereferenceable(40)/(72) corroborate); malloc retained in both ramps (O2 literals 40/72, O0 coro.size resolved 40/72 by runner) and undefined malloc/free in both objects (no allocation elision observed); spills retained (ramp stores small 7 / large 15; resume loads small 8-12 / large 33-37 across variants; stored physical values are args seed/op/buf plus raw adapter_live_word results for large — %expected/live.acc derivatives are rematerialized in .resume, not frame fields; adapter_live_checksum only in large.resume); ramps remain separate noinline definitions and direct callers contain the ramp call, not its body (no inlining observed/claimed); call_entry_indirect IR is a single indirect call `call i8* %0(...)` with no @suspend_read_ reference, machine code `callq *%rax` at O0 and O2 with no PLT32 ramp relocation in that function, while direct callers carry `callq` + R_X86_64_PLT32 to their ramp (entry calls notail; distinct from coroutine resume dispatch via adapter_resume_or_destroy).
  - Frame layout (separate from runtime metric): small type elements at offsets 0/8/16/24/32/36 size 40B align 8; large adds eight i32 slots (nine i32 total incl. expected) size 72B align 8 (element sequence in observation; computed by runner/verifier from IR types + datalayout). Not native stack usage; allocator overhead not claimed.
  - logs/probe-wrongseed-step17.log — semantic probe (expected-negative): seed 0 for O0/direct/large, O2/indirect/small, O2/indirect/large gives real read but generated store=false, exit 1, 0 successful reads, frame allocation of the failed iteration still matched=1 at the target size (72/40/72B), live calls on the failed iteration as expected (large 8+1, small 0); 15/15 PASS. Success is not fabricated by the host.
  - logs/verify-step17.log — 37/37 PASS (exit 0), no product rerun: pin hashes, cross-run byte-identity of IR/objects/executables, run-log recounts (321/321, 8 cells, zero variance), independent llvm-objdump readback of indirect/direct shapes, dereferenceable 40/72.
  - logs/compat-step17.log — backward-compatible vs HEAD 708961da5...: exit 0 PASS, touches confined to status + step17/, no test/src/production touches, accepted Step 9/10/16 product hashes unchanged.
  - logs/task-start-compat-step17.log — cumulative from a35bd10c...: exit 0 PASS; 16 commits (Steps 1-16); 640 tracked paths confined to .pdca/, no sensitive paths; ignored step17 inputs 52 at recording.
  - Versions/target in run logs: g++ 11.4.0, libuv 1.43.0, uname -m x86_64, kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1); selection per formal run = 2 opt + 2 verify + 2 llc + 8 inspections + 2 host builds + 8 executions of 120 reads (no stale executable, no zero-selection).
- DO method notes: Step 17 host reuses the accepted Step 16 success-path discipline (single entry call, single resume transition, generated validate from pre-suspension state, exactly-once cleanup/destroy, handle-pointer --wrap classification with caller-offset cross-check inside the chosen ramp) and adds runtime entry-mode/target selection plus the large target's opaque live words. Context7 (/llvm/llvm-project v14) supplied coroutine intrinsic/pass forms before first use; GNU ld --wrap inherited from accepted Step 16 measurement host. No new libuv API beyond the accepted surface.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48382fb1ffeEfaJUO1xwf6Hh3. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: one 20-byte workload at offset 0, one seed, one toolchain, two targets in one module; suspend/resume timing isolated from I/O NOT measured, native stack (entry/resume/destroy) NOT measured, full per-read cost accounting (request/buffer/adapter/libuv internals outside frame counters), sync baseline #62, and all of #105 remain open and are not claimed; ASan not run (--wrap harness; substitute bindings in evidence); Step 16 numeric values coincide for small cells but are NOT a control (conditions differ).

<!-- end CHECK handoff -->

<!-- end CHECK handoff -->
