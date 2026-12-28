#!/usr/bin/env python3
"""Build Step 66 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 65 pending packet (title
adjusted), boundary PLAN Step 66 verbatim, and a Step 66 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S65P=WT+"/.pdca/issue-104-105/rv1/step65/check-packet-step65-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step66-boundary.md"
S66=WT+"/.pdca/issue-104-105/rv1/step66"
OUT=S66+"/check-packet-step66-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb"
pkt65=open(S65P,encoding="utf-8").read()
marker="## PLAN Step 65 boundary (complete, verbatim)"
assert marker in pkt65
prefix=pkt65.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 65 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 65 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 66 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S66,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step66.md","do-report-step66.md"]:
    add(rel)
for fn in sorted(os.listdir(S66)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel",
          "fixture-completed","fixture-pending","fixture-fault","fixture-cancel",
          "inspector","samples"]:
    base=os.path.join(S66,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S66))
bdir=os.path.join(S66,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S66,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S66))
lbase=os.path.join(S66,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step66.log":
            add(os.path.relpath(os.path.join(root,f),S66))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S66,rel))}" for rel in pins)
HOST=sha(S66+"/host/Program.cs"); PRED=sha(S66+"/earlycancel_predicate66.py")
RUNNER=sha(S66+"/run_step66.py"); VERIFIER=sha(S66+"/verify_step66.py")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 66 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 62a382e34a12277bc9cb7db3db72636b308337cc.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 66): .pdca/issue-104-105/rv1/step66/.
- Counters (from status): N=66, r=1, n=1/3; contract rv1. Step 65 closed N=65/r=1/n=1/3 @62a382e34a12277bc9cb7db3db72636b308337cc preserved (accepted cancellation-path migration scope only — same Task transitioned to Canceled only after confirmed yield, in-coroutine distinct OS TIDs on A and B with A alive, exactly one canceled outcome extracted on B, verify 183/183; Steps 56 and 62 showed early publication for success and fault respectively but not cancellation in that ordering, neither proves before/inline migration; #105 whole NOT accepted, campaign not done); outgoing Step 65 writer ses_d44f6db35ffe7Q5aFap8lQxTcZ idle/manual, no live handles. Step 66 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 7197000ede2ab01077ec55df94c8bae0a49063782daf93f61a808658bef71ecc (cmp exit 0, 3219912/3219912; mtimes 2026-12-28 10:17:01 +0500 / 10:17:04 +0500; superseding 0f829631 pair). Defect history for Step 66: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed*/ (runner first pass exit 1 — credited cancelbefore traces RESULT=OK/exit 0 but order lists placed gate-done before continuation-enter and ack-first gate observations raced with the B-thread continuation; snapshots logs/first-failed-runner/ via preserve_runner66_firstpass.py; fix confined to host ack-first gate observation + helper partial orders in adapt_host66b/adapt_predicate66b/adapt_runner66b/adapt_verify66b, cancelbefore block unchanged; runner second pass exit 1 only because the new gate messages contained TASK_CANCEL_EXTRACT/TASK_FAULT_EXTRACT substrings counted as extract lines — snapshots logs/first-failed-runner-pass2/ via preserve_runner66_pass2.py, messages reworded in adapt_host66c.py; verifier first pass 224/225 — sole failure its own first-pass preservation check, snapshot logs/first-failed/verify-step66-firstpass.log via preserve_firstpass66.py, candidate unchanged between verifier passes); campaign history preserved (accepted cancellation-path migration Step 65, fault-path migration Step 64, inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, cancellation transfer Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 32/64/65 pins).
- Form/scope: pdca-incremental campaign, Step 66 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible before scenario: the actual Kolt await suspends on a real pending CLR Task; after native ramp return, while acknowledgement has NOT yet been given, cancellation transitions the SAME Task to terminal Canceled; the registered CLR continuation publishes the outcome through the native C ABI trampoline with an opaque operation token BEFORE acknowledgement; source, generated IR and runtime events link Task, token and frame with ramp return, terminal Task state, publication and acknowledgement, distinguishing before from after, inline registration, and cancellation of only a continuation or native wait. Before acknowledgement cancellation remains a deferred outcome conferring no resume right; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame; the native caller receives exactly one canceled outcome distinguishable from fault and success, without managed unwinding through the C ABI; the trace Canceled -> publication -> defer -> acknowledgement -> claim -> resume -> native canceled distinguishes real delivery from premature resume, lost wakeup, or host-only completion. The early outcome alone releases no Task handle, token or frame; resources remain valid through last use and are released exactly once, with no repeated resume, concurrent destroy, or retired-token use in the checked scenario. Direct path without libuv wakeup, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler. No claim for inline cancellation, migration in before/inline, a new completion/cancellation race, concurrent ABA, or cleanup under forced GC; A->B acceptance remains with the separately checked after scenarios. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-EARLY-CANCEL-1 from 105-P1..3/105-E2/105-D1..2; 105-EARLY-CANCEL-2 from 105-P3/105-E2/105-D2; 105-EARLY-CANCEL-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 32/65: compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 and bridge `bridge/bridge.c` sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b identical to Step 32); single cmpxchg claim point with outcome/ack flags, cancel branch before fault branch and before result extraction, stage4 deferred completion trace and stage5 deferred ack trace, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_canceled query (verifier IR checks). Fixture unchanged: fixture-cancel Reader.cs sha256 c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5 (TCS with RunContinuationsAsynchronously + CancellationTokenSource registered TrySetCanceled; RequestCancelPending() returns 1 only on observed IsCanceled of the same Task). Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 65 host by adapt_host66.py, with adapt_host66b.py/adapt_host66c.py observation fixes in the ack-first branch only) adds only: mode cancelbefore on the early ordering (HOST_CANCEL_REQUESTING_BEFORE_ACK -> RequestCancelPending before ack -> deferred-observation wait -> HOST_YIELD_ACK origin=2), _cancelExtractOsTid already present from Step 65 reused for the ack-thread extraction binding, earlyCancel/deferredBeforeAck/continuationResult RESULT fields, and an explicit cancelbefore probe_after Expect (ack thread A, extraction on A); all ack-first modes otherwise unchanged. Context7 consulted before coding (/dotnet/runtime: TCS with RunContinuationsAsynchronously never runs continuations inline on the completing thread (canInlineContinuations=false), continuations scheduled asynchronously; TrySetCanceled transitions the Task to Canceled); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield). (3) Before interval (3 cancelbefore runs exit 0): HOST_YIELD_OBSERVED Pending/outcome=0/acked=0 -> HOST_CANCEL_REQUESTING_BEFORE_ACK (WaitingForActivation, acked=0, bridgeReleaseBefore=0) -> RequestCancelPending transitions the SAME Task to Canceled -> CLR_CONTINUATION_ENTER antecedentStatus=Canceled on distinct pool thread B (same handle/taskId/token, A alive) -> stage1/stage4 deferred (outcome=1 acked=0 claim=0 resume_count=0, no resume/extraction) -> CLR_CONTINUATION_DEFERRED trampoline_result=DEFERRED -> HOST_CANCEL_GATE_DONE_BEFORE_ACK cancelRet=1 taskStatus=Canceled acked=0 (same handle) -> HOST_DEFERRED_OBSERVED_BEFORE_ACK deferredSignaled=True outcome=1 acked=0 claim=0 cancelExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled -> HOST_YIELD_ACK -> stage11/stage6 claim origin=2 on A (single synchronized claim) -> CORO_PROBE_AFTER tid=A == probe_before (distinct=0, a_alive=1, same token/childframe/seq=1; TID recorded inside the SAME generated coroutine at resume-segment entry) -> TASK_CANCEL_EXTRACT exactly once on A (status=Canceled, isCanceled=True, code 32031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, cancelExtracts=1, faultExtracts=0) -> handle release once in the cancel branch strictly after the extract -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> RESULT=OK mode=cancelbefore result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 earlyCancel=1 deferredBeforeAck=1 continuationResult=-2147483647 loopDispatched=0, stderr empty. Example run1: A=1639004 continuation B=1639005, probe_after/extract on A. This distinguishes cancelbefore (stage4 deferred before ack, origin=2, resume only after ack) from after (stage5 ack-first, origin=1, continuation claims), from inline registration (continuation on pool B after ramp return, TCS RunContinuationsAsynchronously), and from cancelling only a continuation or host-only completion (predicate/verifier require terminal Canceled of the same Task in gate, continuation antecedent and extract, plus the ack-claimed resume of the same frame); premature resume is excluded by claim/resume_count=0 and absent probe_after before ack, lost wakeup by the deferred outcome being claimed exactly once after ack. (4) Lifetimes (105-EARLY-CANCEL-3): the cancellation request and the deferred publication release nothing (bridgeRelease=0 in HOST_DEFERRED_OBSERVED_BEFORE_ACK; first and only BRIDGE_ENTER op=release strictly after TASK_CANCEL_EXTRACT); Task rooted in a GCHandle until the single generated release in the cancel branch (second host probe ret=0/Missing); token valid in the bridge live registry through last use (publication stage4, ack stage11/stage6, reprobe stage9 refused with claim/resume_count unchanged at 1); frame destroyed exactly once (child+parent on loop owner A, repeats guarded), token released exactly once (1 then 0), retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim 1 before/after), no repeated resume or concurrent destroy in the checked ordering; cleanup observed before process exit (SUPERVISOR_JOINED). The bench wait on _deferredEvent synchronises observation of the deferred trampoline return only (as in accepted Step 62); delivery is the ack claim, not a wait on the awaited Task. (5) Controls earn no early-cancel credit: cancelmig/cancel ack-first regressions (Steps 65/32; rejected under cancelbefore), fault regression (31031, outcomeKind=2), after success 42/35 (outcomeKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: earlycancel_predicate66.py sha256 __PRED__ accepts cancelbefore traces only under mode=cancelbefore (stage4 deferred before ack + origin=2 + earlyCancel binding required), cancelmig only under cancelmig, cancel only under cancel, fault only under fault, after only under after; all cross-mode traces (incl. cancelbefore rejecting ack-first cancel/cancelmig traces and vice versa) and control traces rejected (7 accept / 23 reject in logs/regression-earlycancel-summary.log). (7) Body sensitivity: same argv paths/cancel host binary, call body (cancelbefore) invocations=1 result=-987654322 outcomeKind=3 earlyCancel=1 deferredBeforeAck=1 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-32/64/65 artifacts hash-checked unchanged. (10) Preserved DO dev iterations before freeze: runner first pass exit 1 (order-list/gate-observation races; snapshots logs/first-failed-runner/; fixes in adapt_*66b.py confined to ack-first observation + helper partial orders, cancelbefore block unchanged; first-pass cancelbefore traces already RESULT=OK/exit 0); runner second pass exit 1 (gate messages contained extract substrings counted by helpers; snapshots logs/first-failed-runner-pass2/; messages reworded in adapt_host66c.py); verifier first pass 224/225 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step66-firstpass.log via preserve_firstpass66.py), candidate unchanged between verifier passes; final verify 225/225 PASS (logs/verify-step66.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step66.md — unchanged Step 32 protocol, host cancelbefore delta, the pending-on-A -> probe_before -> ramp-return -> cancel-before-ack -> continuation stage4-deferred -> ack-claim origin=2 -> probe_after-on-A -> cancel-extract-on-A causal chain, lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (inline cancellation, before/inline migration, completion/cancellation races, ABA, forced-GC cleanup).
  - logs/run-cancelbefore-001.log, logs/run-cancelbefore-002.log, logs/run-cancelbefore-seed0.log — credited traces (TASK_QUERY completed=False -> CORO_PROBE_BEFORE on A -> suspend/ramp return -> HOST_CANCEL_REQUESTING_BEFORE_ACK -> same Task Canceled -> CLR_CONTINUATION_ENTER on B antecedent Canceled -> stage1/stage4 deferred -> HOST_DEFERRED_OBSERVED_BEFORE_ACK -> HOST_YIELD_ACK stage11/stage6 origin=2 -> CORO_PROBE_AFTER on A same frame -> TASK_CANCEL_EXTRACT on A code 32031 -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=cancelbefore origin=2 earlyCancel=1 deferredBeforeAck=1).
  - logs/run-cancelmig-*.log — accepted Step 65 ack-first migration regressions on the same library (no early-cancel credit; rejected under cancelbefore).
  - logs/run-cancel-*.log — accepted Step 32 cancel regressions (no early-cancel credit).
  - logs/run-faultreg-*.log — fault regressions (31031, outcomeKind=2; no cancel credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, outcomeKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/earlycancel-summary.log — all cancelbefore/cancelmig/cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-earlycancel-summary.log + earlycancel_predicate66.py — same-executable predicate receipts (7 accept / 23 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed-runner/, logs/first-failed-runner-pass2/, logs/first-failed/ — preserved runner first pass (exit 1; order/gate-observation races in helpers/host ack-first observation), runner second pass (exit 1; gate-message substrings counted as extracts), verifier first pass 224/225 (sole preservation-check failure); candidate changes between passes recorded in observation §6.
  - logs/verify-step66.log — 225/225 PASS; logs/compat-step66.log, logs/task-start-compat-step66.log — backward-compatible PASS.
  - do-report-step66.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER)
text = prefix + "## PLAN Step 66 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
