# Receipt (ready) — Step 1 CHECK handoff, scout snapshot pinned; packaging only

## 0. Source reconciliation (resolved)

Scout snapshot bodies supplied by the driver in this dispatch (complete
literal texts from ses_d495b6661ffeEL6Y7DwKgMSMLM, BEGIN/END delimiters not
content) are pinned verbatim at .pdca/issue-104-105/rv1/scout-issue-104.md
and .pdca/issue-104-105/rv1/scout-issue-105.md, and reproduced inline below.
Comparison against the executor's REST API bodies (logs/rest-issue-*.json;
gh view bodies already proven byte-equal to REST in
logs/issue-body-compare.log). Full data: logs/scout-compare.log.
Labels are exact: raw byte identity and normalized text identity are
reported separately, because scout presented the texts in markdown fenced
blocks while raw API records may carry CRLF/trailing-newline metadata.

- #104: raw_byte_identity=true
  (supplied sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487 vs API sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487);
  normalized_text_identity(CRLF->LF, trailing-newline-insensitive)=true
  (both 0f20c5d387644a69d348e0da7c7cac59b35e95766ecefe44ff49b015462b4b7b); API state=open,
  updated_at=2026-12-27T06:31:26Z, comments=0.
- #105: raw_byte_identity=true
  (supplied sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54 vs API sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54);
  normalized_text_identity(CRLF->LF, trailing-newline-insensitive)=true
  (both fa8ba2b3a6155b21858d62f093beac16ffbdc5886a198fc1bbdbb30c1e835467); API state=open,
  updated_at=2026-12-27T06:31:30Z, comments=0.

Conclusion: no unresolved source mismatch (any raw-byte difference is
limited to CRLF/trailing-newline fence metadata, as labeled above; the
texts themselves are identical). Required originals are reachable in this
file and through the exact .pdca references in the brief. This receipt
supersedes check-receipt-step1.md for routing; that file, the frozen
candidate and all counters are preserved unchanged.

## Immutable source preamble

User request: «pdca 104 105 автономно автокомит от релизной ветки 2».

## TASK (verbatim, as supplied by the driver; governing, not a revision)

Fetch full texts yourself: `gh issue view 104`, `gh issue view 105`.
- #104 (standalone, FIRST): C++20 generator via LLVM C++ API (IRBuilder) emitting a minimal Kolt-suspend-call function directly in LLVM IR — NO C++ co_await, NO Clang-generated coroutine IR as input, NO hand-written state machine, NO Kolt compiler integration, NO normal-build changes. LLVM coroutine intrinsics, verify module, lowering, native object + libuv adapter/host, IR before/after lowering, uv_fs_read with return-to-caller-while-pending, uv_run in host, callback→continuation, pre-suspension local validated after resume. Tracked ownership model (frame/request/buffer owners per step, cancellation lifetime, buffer-reuse point, checker invariants). Acceptance: build/run commands+versions+target+IR snapshots+trace (submit→return→callback→exactly one resume→verified result); immediate-submit failure (no callback), async failure, cancellation, deterministic fault injection, exactly-once cleanup, no late access/double resume, clean loop shutdown; allocations/bytes per read over repeated runs post-warmup separating frame/request/buffer/adapter from libuv internals, gaps stated, compiler/startup excluded; handwritten LOC split IR-gen vs runtime glue; libuv worker-pool caveat; GO/NO-GO recommendation + remaining work/effort. Plus: O0 vs O2 comparison, direct vs runtime-selected function-pointer indirect call (two ABI-compatible targets, different live state; confirm indirect stays indirect in emitted code), IR/machine-code/frame alloc+bytes, spills/inlining/elision, suspend/resume cost isolated from file latency, native stack usage entry/resume/destroy vs frame size/alignment (method stated, static vs observed peaks distinguished, unknown bounds flagged, unknown-target storage sizing explained), calling-convention implications. Plus handoff baseline (§Native handoff baseline: resume/destroy entry points, frame ownership, yield-acknowledgement point, loop-thread ownership; early-completion race test both orderings via native hook, no re-entry/lost wakeup/exactly-one resume; independent of CLR/Kolt) and synchronous baseline (§after #62: synchronous integer kernel via IRBuilder over preallocated unmanaged storage, same workload/checksum as #62 where practical, C ABI P/Invoke entry, transition-free baseline recorded for #105). Related: #85, #92. ADR 0004 + guide async.md + PR #106 are the docs baseline.
- #105 (DEPENDENT, after #104 findings; do not touch #104): native coroutine from ACTUAL Kolt source awaits CLR Task<int> (proposed syntax in issue; C# fixture Reader.ReadAsync with controllable completion; getting task alone must not suspend; pre-await local survives; integer first). Minimum isolated Kolt-source→native path, generated IR evidence; hand-written C++ coroutine or CLR-only method cannot satisfy end-to-end (components only). Managed adapter observes completion: completed→extract directly; pending→register continuation, suspend, return to loop, no sync waits/polling. Opaque rooted handles; cross-thread resumption via existing CLR worker facility; loop-affine libuv ops stay on loop thread; uv_async_send coalescing drained; registration/suspension handshake vs premature/duplicate resume; success/exception/cancellation across ABI; ownership/release points; late callbacks after cancellation/teardown. MANDATORY: pending await forced on thread A, confirmed suspension, resume SAME coroutine on distinct thread B while A alive, assert different OS tids inside coroutine before/after await correlated by coroutine ID (callback-on-B/resume-on-A FAILS); seed 7 + result 35 = 42 check from issue amendment; already-completed fast path separately without forced switch; synchronized frame ownership transfer, no concurrent resume/destroy; thread-affine resources/pointers-to-A-stack excluded/protected; completion/cancellation races across threads. Direct CLR completion via managed Task continuation → native C ABI trampoline + opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler; both orderings of outcome-publication vs suspension-ack incl. inline completion during registration; single synchronized claim before resume; no re-entry/no retired-token use. Mixed synchronous follow-up (#34/#62): actual Kolt sample managed→native→managed→native→managed (LLVM sync kernel + reverse P/Invoke, boundary glue generated in prototype, not handwritten C++ replacing kernel), #62 methodology (ordinary P/Invoke no SuppressGCTransition, alloc-free kernels, forced blocking GC, timestamped progress, transition/native-progress/callback-delay/batch-crossover measured separately, inconclusive cases reported), scoped lend/lend-mutable experimental contracts over stable unmanaged buffers (runtime checks vs static guarantees distinguished, opaque rooted handles, pinning, exceptions contained across ABI; #34 GC optional/not assumed safe), minimal eligible-region selection rule + generated IL/LLVM IR/stubs, unsupported ops rejected/routed via adapters. No production scheduler/Task library/production LLVM backend/ownership checker/custom GC in 0.2.0. Preserve all original #105 criteria.

## CAMPAIGN RULES (verbatim, as supplied by the driver; governing, not a revision)

- Follow AGENTS.md (new worktree) + docs/project/internal/agent-workflow.md. PDCA pattern per completed #34 campaign: .pdca/status/issue-104-105.md (tracked), evidence .pdca/issue-104-105/…, preparation first (it decides form/overlay per step — expected incremental, overlays per step PLAN), Step 1 = baseline/preparation + environment inventory + decomposition, then smallest independently CHECK-accepted increments. #104 steps before #105 steps.
- Environment facts (primary-verified at dispatch; executor re-verifies with evidence, do not trust blindly): Ubuntu 22.04 linux-x64, g++/gcc present, /usr/include/uv.h + libuv.so present, .NET SDK 10.0.401; NO clang/clang++/llvm-config in PATH, /usr/lib/llvm-14/lib only (no LLVM dev headers found). If LLVM C++ toolchain genuinely unavailable: record exact evidence (commands searched, paths), complete every feasible step (inventory, decomposition, libuv host skeleton, IR text/analysis, ownership model), stop at the precise blocked step with smallest unblocking action — never fabricate lowering/run results. No sudo assumption; user-local LLVM only if permitted and version-recorded.
- AUTOCOMMIT: local commits on experiment/104-105-native-async after CHECK-accepted steps, #34 style. NO push, NO PR, NO issue writes/comments, NO merges (release or main) — online publication requires user review of exact content+destination and explicit approval (global rule). Never push to main. No production compiler/backend/stdlib changes; #104 forbids Kolt integration/normal-build changes — experiments in isolated paths per plan (experiments/ or evidence) only.
- Reproducible evidence: exact commands, exit codes, versions, logs in evidence root. Distinguish observed lifetime behaviour from static guarantees needing a checker.

## REPORT BACK (verbatim, as supplied by the driver; governing, not a revision)

Compact: status file path, worktree/branch/base/head SHAs, preflight consumed (note any gap you still see), steps accepted/blocked with evidence refs, what was really built/run (commands+exit codes), environment blockers exact, commits created, and the exact next action + what user must approve before any push/PR. No publication claims.

## Issue bodies — pinned scout snapshot (verbatim; delimiters are not content)

--- BEGIN 104 ---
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
--- END 104 ---
--- BEGIN 105 ---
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
--- END 105 ---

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


## Cycle brief

mode: candidate

- Receipt kind: transport/reconciliation packaging only — no new attempt,
  no candidate change, no acceptance, no commit, no new tests.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK above;
  pinned scout issue bodies above (files scout-issue-104.md /
  scout-issue-105.md) with the §0 labeled comparison result.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root: .pdca/issue-104-105/rv1/
- Form/scope: pdca-incremental campaign issue-104-105, Step 1 only.
- Counters (from status; verify against it): Cycle N=1, Plan revision r=1,
  Attempt n=1/3, contract rv1. Defect history: none.
- Criteria sources (exact refs): verbatim blocks and pinned scout bodies in
  this file; PLAN r1 .pdca/issue-104-105/rv1/plan-r1.md (§Приёмка шага 1,
  B1–B4); logs/issue-body-compare.log (gh==REST); logs/scout-compare.log
  (scout vs API, this dispatch).
- Frozen candidate (unchanged): .pdca/issue-104-105/rv1/baseline-b1-b4.md
  sha256 c0e07f4b69033f7f0a9c28149f35e10228e7fb82293137939b28462ff3bc35f1
  at HEAD a35bd10c25993937e578e981adc92c2c908fc7a4 (branch
  experiment/104-105-native-async). Preparation r1 and PLAN r1 unchanged.
- Evidence pointers: logs/b1-git.log; logs/b2-inventory.log;
  logs/b1-verify-frontend.log (exit 0; Passed 32/32; full gate NOT run);
  logs/collect-inventory.out.log; logs/issue-body-compare.log;
  logs/scout-compare.log.
- Frozen Git policy (per CAMPAIGN RULES above): AUTOCOMMIT local commits on
  experiment/104-105-native-async after CHECK-accepted steps only; NO push,
  NO PR, NO issue writes/comments, NO merges; never push to main; online
  publication needs user review of exact content+destination and explicit
  approval. No commit created by this packaging.
- Known limitations (judge transparently): LLVM C++ dev toolchain absent;
  JDK absent; full product/gate not built/run (frontend component only) —
  recorded in candidate. Source equivalence: RESOLVED per §0 (normalized
  text identity; raw-byte label separate).
- Executor exposed binding (self-report only): provider opencode-go,
  model muse-ember-1.1. CHECK independence is the driver's to verify from
  trusted run metadata.
- Previous findings: none. Preserved packets: check-handoff-step1.md,
  check-receipt-step1.md (both unchanged).

<!-- end CHECK handoff -->
