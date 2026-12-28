#!/usr/bin/env python3
"""Build Step 63 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 62 pending packet (title
adjusted), boundary PLAN Step 63 verbatim, and a Step 63 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S62P=WT+"/.pdca/issue-104-105/rv1/step62/check-packet-step62-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step63-boundary.md"
S63=WT+"/.pdca/issue-104-105/rv1/step63"
OUT=S63+"/check-packet-step63-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955"
pkt62=open(S62P,encoding="utf-8").read()
marker="## PLAN Step 62 boundary (complete, verbatim)"
assert marker in pkt62
prefix=pkt62.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 62 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 62 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 63 PENDING primary attestation (NOT a ready receipt)",1)
for needle in ["## Contract: pdca/references/check.md (complete, verbatim)",
               "## Overlay contract: pdca-coder selected sections (verbatim, exact headings)",
               "## Existing-test compatibility",
               "## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)",
               "## .NET toolchain and commands",
               "### Freeze order and line endings",
               "### Test host safety (DO and CHECK)"]:
    assert needle in prefix, needle
plan=open(PLANP,encoding="utf-8").read()
pins=[]
def add(rel):
    p=os.path.join(S63,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step63.md","do-report-step63.md"]:
    add(rel)
for fn in sorted(os.listdir(S63)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-inline",
          "fixture-completed","fixture-pending","fixture-faultdiag","fixture-faultinline",
          "inspector","samples"]:
    base=os.path.join(S63,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S63))
bdir=os.path.join(S63,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S63,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S63))
lbase=os.path.join(S63,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step63.log":
            add(os.path.relpath(os.path.join(root,f),S63))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S63,rel))}" for rel in pins)
HOST=sha(S63+"/host/Program.cs"); PRED=sha(S63+"/inlinefault_predicate63.py")
RUNNER=sha(S63+"/run_step63.py"); VERIFIER=sha(S63+"/verify_step63.py")
FIXI=sha(S63+"/fixture-faultinline/Reader.cs"); FIXD=sha(S63+"/fixture-faultdiag/Reader.cs")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 63 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD eada4cf71e53660bdf91300a3c59b50fdcb9e823.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 63): .pdca/issue-104-105/rv1/step63/.
- Counters (from status): N=63, r=1, n=1/3; contract rv1. Step 62 closed N=62/r=1/n=1/3 @eada4cf71e53660bdf91300a3c59b50fdcb9e823 preserved (accepted before-fault scope only — fault published after ramp return but before yield acknowledgement, throwing Message read under protection, native received exactly one fault after one claim/resume, cleanup exactly once, verify 137/137; Step 62 confirmed before-ordering fault with throwing Message and Step 56 confirmed inline timing for successful outcomes, not for fault; A->B acceptance remains with the Step 29 scenario after confirmed yield, inline ordering does not extend it; #105 whole NOT accepted, campaign not done); outgoing Step 62 writer ses_d451d414bffen2eUFxxDSZlJkU idle/manual, no live handles. Step 63 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 31f4e743d37a454469d098da743e9af1e032da44403fb1854d7ba504fa23cdc7 (cmp exit 0, 3041064/3041064; mtimes 2026-12-28 09:35:47 +0500 / 09:35:54 +0500; superseding fa0b9066 pair). Defect history for Step 63: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed/ (runner first pass exit 0 failures=[]; adapt-script anchor asserts stopped before any candidate write, anchors fixed in the adapt scripts only; verifier first pass 181/183 — predicate-receipts count expectation 18 vs actual 19 plus its own first-pass preservation check, snapshot logs/first-failed/verify-step63-firstpass.log kept verbatim, verifier-only fix fix_verify63.py count 18->19, candidate traces/host/fixture/IR unchanged between verifier passes); campaign history preserved (accepted before-fault Step 62, async-diagnostic Step 61, early-payload Step 56, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31/61/62 pins).
- Form/scope: pdca-incremental campaign, Step 63 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible inline-fault scenario from the actual Kolt await: an initially pending Task<int> completes with an exception and the real CLR continuation publishes fault inside the still-unreturned registration call; the protocol defers delivery until confirmed yield, then the same coroutine resumes exactly once and passes the original fault to the native caller; at await path selection the same real Task is still pending, inside the active registration call it becomes Faulted, and its continuation inline, on the registration thread, calls the native C ABI trampoline with an opaque token; the outcome is preserved with no claim or resume of the active frame; runtime-recorded Task state, registration boundaries, nested continuation call and OS TID distinguish inline-fault from completed fast path, before after ramp return, and another thread's callback arriving between registration marks; after actual yield and its acknowledgement, exactly one synchronized claim and one resume of the same generated frame occur; the native caller receives exactly one fault belonging to the original Task, not success, cancellation or a secondary diagnostic fault; fixture with throwing Message — if the getter is read, the secondary exception is held on the managed side, evidence distinguishes a protected executed Message read from an intentional decision not to read it, an unexecuted accessor does not count; Task handle, token and frame remain valid through last use, including the active registration call; cleanup exactly once, with no repeated resume, concurrent destroy, or retired-token use in the checked ordering; qualifications preserved: direct CLR → native path without libuv wakeup, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler. Credited only for this scenario: no claim for fault-path migration, cancellation discrimination, other diagnostic accessors, concurrent ABA, or cleanup under forced GC; A→B acceptance remains Step 29's after-yield scenario and inline does not extend it. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-INLINE-FAULT-1 from 105-P1..3/105-D1..2; 105-INLINE-FAULT-2 from 105-P3/105-E2/105-D2; 105-INLINE-FAULT-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 31/61/62: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Steps 31/61/62; library build/libfaultawait.so sha256 e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1 identical to Steps 61/62); generated entries, single cmpxchg claim point with outcome/ack flags, fault/success branches and stage4/stage5 deferred traces retained. New fixture `fixture-faultinline/Reader.cs` sha256 __FIXI__ derived from the accepted faultdiag fixture by scaffold63.py with only: TCS without RunContinuationsAsynchronously, step63 secondary Message text, comments (same ReadAsync declaration + BadMessageException); faultdiag fixture sha256 __FIXD__ byte-identical to accepted Step 61/62 for regressions. Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 62 host by adapt_host63.py) adds only: mode faultinline (REGISTER_INLINE_GATE_BEFORE/DONE inside the still-unreturned registration callback before ContinueWith, HOST_DEFERRED_OBSERVED_INLINE, ack-claim expectations origin=2, inline RESULT fields) built by host-inline/FaultInlineHost against fixture-faultinline, plus COMPLETED_FIXTURE guard on the inline gate call; protected Message read, faultbefore/faultdiag/plain-fault/after paths unchanged. Context7 consulted before coding (/dotnet/runtime: ContinueWithCore with ExecuteSynchronously may invoke the continuation before ContinueWith returns when the antecedent is already completed (canInlineContinuationTask); TCS without RunContinuationsAsynchronously can inline continuations while with RCA RunContinuations never runs them inline on the completing thread); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 (recorded after inline publication, same token/child frame), genuine suspension (parentDone=0 at yield), HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 claim=0. (3) Inline interval (3 faultinline runs exit 0): the SAME Task is still pending at REGISTER_INLINE_GATE_BEFORE (taskCompletedBeforeGate=False, WaitingForActivation), FaultPendingBadMessage() inside the active registration call makes it Faulted (REGISTER_INLINE_GATE_DONE gateRet=1, taskStatusAfterGate=Faulted, same handle/taskId/token, osTid=A), CLR_CONTINUATION_ENTER antecedentStatus=Faulted on thread A strictly between gate-done and CONTINUATION_REGISTERED (continuationEnterSoFar=1, antecedentCompleted=True, host CHECK_PASS same-thread; verifier binds cont.osTid and stage4.osTid to THREAD_A_ENTER/gate osTid — this distinguishes inline from the completed fast path and from another thread's callback between registration marks), stage1→stage4 outcome=1 acked=0 claim=0 resume_count=0 osTid=A (deferred without resume/re-entry), trampoline_result=DEFERRED, HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True faultExtracts=0 resultExtracts=0 bridgeFaultCode=0 bridgeIsFaulted=0, then HOST_YIELD_ACK→stage11→stage6 claim origin=2→CORO_PROBE_AFTER same frame on A (afterTid=beforeTid=A=continuation osTid)→TASK_FAULT_QUERY Faulted→DIAG_MESSAGE_GETTER_ATTEMPT exactly once on thread A (getter actually read after ack, not presumed; verifier binds its thread to THREAD_A_ENTER and orders it after HOST_YIELD_ACK/CORO_PROBE_AFTER and before TASK_FAULT_EXTRACT; unexecuted accessor would not count)→TASK_FAULT_EXTRACT caught-threw code 31061 (step63 secondary held on the managed side)→handle release once→stage2/3→HOST_ACK_RETURN ack_result=-987654321→reprobe stage9 refused (same fault, claim/resume_count stay 1)→destroys once→token release 1/0→retired stage10 x2 INT_MIN→RESULT=OK mode=faultinline result=-987654321 faultKind=2 faultCode=31061 origin=2 inlineFault=1 inlineAlready=1 loopDispatched=0, stderr empty. This distinguishes inline (gate markers inside registration, continuation on A before CONTINUATION_REGISTERED, yield observed already Completed/outcome=1) from before (HOST_FAULTING_GATE_BEFORE_ACK after ramp return, pool continuation, yield observed Pending/outcome=0) and from after (stage5/origin1), and a caught Message-read failure from not reading it (in-getter marker present exactly once, after ack). (4) Lifetimes (105-INLINE-FAULT-3): Task rooted through the active registration call and until the single generated release after fault extraction (second host probe ret=0/Missing); diagnostic data extracted before release; token valid through inline publication inside registration until release after destroys on loop owner A; destroy child/parent exactly once (repeats guarded); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); all cleanup observed before process exit; no repeated resume/concurrent destroy in the checked ordering. (5) Controls earn no inline credit: faultbefore regression on the same library (Step 62 before-ordering, origin=2, 31061, pool thread), faultdiag after regression (origin=1, 31061), plain fault (31031, messageDiag=ok), after success 42/35 (faultKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: inlinefault_predicate63.py sha256 __PRED__ accepts faultinline traces only under mode=faultinline, faultbefore only under faultbefore, faultdiag only under faultdiag, plain fault only under fault, after only under after; all cross-mode (incl. inline↔before/faultdiag) and control traces rejected (6 accept / 19 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/inline host binary, call body (faultinline) invocations=1 result=-987654321 faultKind=2 faultCode=31061 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/56/61/62 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 0 failures=[]; adapt-script anchor asserts stopped before any candidate write (anchors fixed in adapt scripts only); verifier first pass 181/183 — failures predicate-receipts (expected reject count in the verifier 18 vs actual 19 in the runner list/summary) and first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step63-firstpass.log), fixed verifier-only by fix_verify63.py (count 18->19 + snapshot copy), candidate traces/host/fixture/IR unchanged between verifier passes; final verify 183/183 PASS (logs/verify-step63.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step63.md — unchanged Step 31/61/62 protocol, host faultinline delta + faultinline fixture derivation, the pending→Faulted-inside-registration→inline-stage4→deferred→ack-claim→getter-after-ack causal chain, per-resource exactly-once cleanup, controls/predicate, preserved dev iterations and explicit non-claims (fault-path migration/A→B extension, cancellation, arbitrary accessors, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-faultinline-001.log, logs/run-faultinline-002.log, logs/run-faultinline-seed0.log — credited traces (TASK_QUERY completed=False -> REGISTER_INLINE_GATE (same Task Faulted inside registration) -> CLR_CONTINUATION_ENTER osTid=A/stage4 deferred before CONTINUATION_REGISTERED -> suspend return HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> HOST_DEFERRED_OBSERVED_INLINE no extraction -> ack stage6 origin=2/probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> HOST_ACK_RETURN fault -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultinline origin=2 inlineAlready=1).
  - logs/run-faultbefore-*.log — accepted Step 62 before-ordering regressions on the same library (pool continuation after ramp return, no inline credit).
  - logs/run-faultdiag-*.log — accepted Step 61 after-ordering regressions on the same library (origin=1, no inline credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions (31031, messageDiag=ok, no getter attempt; no inline credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultinline/faultbefore/faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + inlinefault_predicate63.py — same-executable predicate receipts (6 accept / 19 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-faultinline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 181/183 (predicate-count expectation + its own preservation check); runner first pass exit 0 (no first-failed-runner snapshot needed); candidate changes between verifier passes recorded in observation §6.
  - logs/verify-step63.log — 183/183 PASS; logs/compat-step63.log, logs/task-start-compat-step63.log — backward-compatible PASS.
  - do-report-step63.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER).replace("__FIXI__", FIXI).replace("__FIXD__", FIXD)
text = prefix + "## PLAN Step 63 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
