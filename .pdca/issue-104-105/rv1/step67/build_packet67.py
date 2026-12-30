#!/usr/bin/env python3
"""Build Step 67 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 66 pending packet (title
adjusted), boundary PLAN Step 67 verbatim, and a Step 67 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S66P=WT+"/.pdca/issue-104-105/rv1/step66/check-packet-step66-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step67-boundary.md"
S67=WT+"/.pdca/issue-104-105/rv1/step67"
OUT=S67+"/check-packet-step67-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c"
pkt66=open(S66P,encoding="utf-8").read()
marker="## PLAN Step 66 boundary (complete, verbatim)"
assert marker in pkt66
prefix=pkt66.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 66 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 66 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 67 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S67,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step67.md","do-report-step67.md"]:
    add(rel)
for fn in sorted(os.listdir(S67)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel","host-cancelinline",
          "fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-cancelinline",
          "inspector","samples"]:
    base=os.path.join(S67,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S67))
bdir=os.path.join(S67,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S67,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S67))
lbase=os.path.join(S67,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step67.log":
            add(os.path.relpath(os.path.join(root,f),S67))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S67,rel))}" for rel in pins)
HOST=sha(S67+"/host/Program.cs"); PRED=sha(S67+"/inlinecancel_predicate67.py")
RUNNER=sha(S67+"/run_step67.py"); VERIFIER=sha(S67+"/verify_step67.py")
FIXI=sha(S67+"/fixture-cancelinline/Reader.cs")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 67 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD fe57954d0e035feb68ee924eb078132fcbfe22a4.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 67): .pdca/issue-104-105/rv1/step67/.
- Counters (from status): N=67, r=1, n=1/3; contract rv1. Step 66 closed N=66/r=1/n=1/3 @fe57954d0e035feb68ee924eb078132fcbfe22a4 preserved (accepted early-cancel scope only — cancellation published after ramp return but before acknowledgement, remained deferred with no resume, after ack the same frame resumed exactly once with the terminal canceled outcome, verify 225/225; this is not inline cancellation and not migration, Steps 56 and 63 confirmed inline timing for success and fault respectively, no ready inline-cancellation control confirmed; #105 whole NOT accepted, campaign not done); outgoing Step 66 writer ses_d44eae422ffebN0WHiG6KUY34f idle/manual, no live handles. Step 67 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 2e35b5aca019f0459b4c0c6bd50c2719ed4cf7ed060265c21e72ae07423e2d2d (cmp exit 0, 3282512/3282512; mtimes 2026-12-28 10:33:37 +0500 / 10:33:39 +0500; superseding 4d4fe179 pair). Defect history for Step 67: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed*/ (scaffold anchor asserts before candidate write; runner first pass exit 1 NameError STEP66 before any build/run — snapshots logs/first-failed-runner/ via preserve_runner67_firstpass.py, fix confined to adapt_runner67.py, runner restored from accepted Step 66 copy and re-adapted; adapt anchor stops + one runner summary-note regex corruption restored/fixed before any candidate run; verifier first pass 270/271 — sole failure first-verifier-pass-preserved, snapshot logs/first-failed/verify-step67-firstpass.log via preserve_firstpass67.py, candidate unchanged between verifier passes); campaign history preserved (accepted early-cancel Step 66, cancellation migration Step 65, fault migration Step 64, inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, cancellation transfer Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 32/64/65/66 pins).
- Form/scope: pdca-incremental campaign, Step 67 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible inline-cancellation scenario from the actual Kolt await: the SAME Task observed pending at await-path selection transitions to Canceled inside the still-unreturned registration call; its real CLR continuation nested on the registration thread calls the native C ABI trampoline with an opaque operation token before registration returns; runtime-recorded Task state, registration boundaries, OS TID and the nested call distinguish this from an already-cancelled Task, another thread's callback between registration marks, and before after ramp return. Inline publication is deferred: before acknowledgement no claim, resume or terminal delivery; after actual yield and acknowledgement exactly one synchronized claim leads to exactly one resume of the same generated frame; the native caller receives exactly one canceled, not fault or success, with no re-entry, lost outcome or managed unwinding through the C ABI; the sequence Canceled -> inline publication -> defer -> yield/ack -> claim -> resume -> native canceled is linked to the same Task, token and frame. Task handle, token and frame remain valid through last use including active registration; cleanup exactly once with no repeated resume, concurrent destroy or retired-token use in the checked scenario. Direct CLR -> native path without libuv wakeup, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler, loop affinity preserved. No claim for migration in before or inline, loop progress in before, a completion/cancellation race, concurrent ABA, or cleanup under forced GC (inline TID proves registration ordering, not coroutine transfer). Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-INLINE-CANCEL-1 from 105-P1..2/105-D1..2; 105-INLINE-CANCEL-2 from 105-P3/105-E2/105-D1..2; 105-INLINE-CANCEL-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 32/65/66: compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 and bridge `bridge/bridge.c` sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b identical to Step 32; library build/libcancelawait.so sha256 75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de); single cmpxchg claim point with outcome/ack flags, cancel branch before fault branch and before result extraction, stage4 deferred completion trace and stage5 deferred ack trace, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_canceled query (verifier IR checks). New fixture `fixture-cancelinline/Reader.cs` sha256 __FIXI__ (derived from the accepted Step 66 cancel fixture: TCS WITHOUT RunContinuationsAsynchronously + CancellationTokenSource registered TrySetCanceled; RequestCancelPending() returns 1 only on observed IsCanceled of the same Task). Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 66 host by adapt_host67.py) adds only: mode cancelinline on the separate host-cancelinline host (inline gate inside OnRegisterContinuationCallback before ContinueWith -> HOST_DEFERRED_OBSERVED_INLINE after ramp return -> ack origin=2), inlineCancel/inlineAlready/inlineGateRet RESULT fields, and explicit inline continuation/probe_after Expects; all other modes unchanged. Context7 consulted before coding (/dotnet/runtime: ContinueWith with ExecuteSynchronously on an already-completed antecedent may run before ContinueWith returns; TCS without RunContinuationsAsynchronously admits inline continuations, with it canInlineContinuations=false); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield). (3) Inline interval (3 cancelinline runs exit 0): TASK_QUERY_COMPLETED completed=False -> BRIDGE_ENTER register_continuation -> REGISTER_INLINE_GATE_BEFORE taskCompletedBeforeGate=False/WaitingForActivation -> RequestCancelPending transitions the SAME Task to Canceled -> REGISTER_INLINE_GATE_DONE gateRet=1/taskStatusAfterGate=Canceled (same handle/taskId/token, osTid=A) -> CLR_CONTINUATION_ENTER antecedentStatus=Canceled nested on A during ContinueWith -> stage1/stage4 deferred (outcome=1 acked=0 claim=0 resume_count=0, no resume/extraction) -> CLR_CONTINUATION_DEFERRED trampoline_result=DEFERRED -> CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1 -> BRIDGE_EXIT register_continuation -> CORO_PROBE_BEFORE on A -> genuine suspend/ramp return HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 -> HOST_DEFERRED_OBSERVED_INLINE inlineAlready=True outcome=1 acked=0 claim=0 cancelExtracts=0 bridgeCancelCode=0 bridgeIsCanceled=0 bridgeRelease=0 antecedentStatus=Canceled -> HOST_YIELD_ACK -> stage11/stage6 claim origin=2 on A (single synchronized claim) -> CORO_PROBE_AFTER tid=A == probe_before == continuation osTid (distinct=0, a_alive=1, same token/childframe/seq=1) -> TASK_CANCEL_EXTRACT exactly once on A (status=Canceled, isCanceled=True, code 32031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, cancelExtracts=1, faultExtracts=0) -> handle release once in the cancel branch strictly after the extract -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> RESULT=OK mode=cancelinline result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647 loopDispatched=0, stderr empty. Example run1: A=1676412 for gate, continuation, probe_before, probe_after and extract. This distinguishes cancelinline (gate inside unreturned registration, continuation nested on A before CONTINUATION_REGISTERED, stage4 before suspend, origin=2, resume only after ack) from already-cancelled (query completed=False + gate-before False), from another thread's callback between registration marks (osTid==A asserted), from before (pool continuation after ramp return, Pending/0/0 at yield, before-ack markers absent here), from after (stage5 ack-first, origin=1), and from cancelling only a continuation or host-only completion (predicate/verifier require terminal Canceled of the same Task in gate, continuation antecedent and extract, plus the ack-claimed resume of the same frame); premature resume is excluded by claim/resume_count=0 and absent probe_after before ack, lost wakeup by the inline-deferred outcome being claimed exactly once after ack. (4) Lifetimes (105-INLINE-CANCEL-3): the inline gate/cancellation and deferred publication release nothing (bridgeRelease=0 in HOST_DEFERRED_OBSERVED_INLINE; first and only BRIDGE_ENTER op=release strictly after TASK_CANCEL_EXTRACT); Task rooted in a GCHandle until the single generated release in the cancel branch (second host probe ret=0/Missing), valid through the active registration call; token valid in the bridge live registry through last use (publication stage4, ack stage11/stage6, reprobe stage9 refused with claim/resume_count unchanged at 1); frame destroyed exactly once (child+parent on loop owner A, repeats guarded), token released exactly once (1 then 0), retired token refused by the bridge registry without dereference (stage10 x2 INT_MIN, retiredClaim 1 before/after), no repeated resume or concurrent destroy in the checked ordering; cleanup observed before process exit (SUPERVISOR_JOINED). Delivery is the ack claim, not a wait on the awaited Task. (5) Controls earn no inline-cancel credit: cancelbefore/cancelmig/cancel ack-first and before regressions (Steps 66/65/32; rejected under cancelinline), fault regression (31031, outcomeKind=2), after success 42/35 (outcomeKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: inlinecancel_predicate67.py sha256 __PRED__ accepts cancelinline traces only under mode=cancelinline (inline gate inside unreturned registration + nested continuation on A + stage4 deferred + origin=2 + inlineCancel binding required), cancelbefore only under cancelbefore, cancelmig only under cancelmig, cancel only under cancel, fault only under fault, after only under after; all cross-mode traces (incl. inline rejecting before/ack-first traces and vice versa) and control traces rejected (9 accept / 34 reject in logs/regression-inlinecancel-summary.log). (7) Body sensitivity: same argv paths/cancelinline host binary, call body (cancelinline) invocations=1 result=-987654322 outcomeKind=3 inlineCancel=1 inlineAlready=1 inlineGateRet=1 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-32/64/65/66 artifacts hash-checked unchanged. (10) Preserved DO dev iterations before freeze: scaffold67 anchor asserts stopped before candidate write (fixture derivation corrected, final derived sha256 stable); runner first pass exit 1 NameError STEP66 before any build/run (snapshots logs/first-failed-runner/ via preserve_runner67_firstpass.py; fix confined to adapt_runner67.py, runner restored from accepted Step 66 copy and re-adapted); adapt anchor stops + one runner summary-note regex corruption restored/fixed before any candidate run; verifier first pass 270/271 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step67-firstpass.log via preserve_firstpass67.py), candidate unchanged between verifier passes; final verify 271/271 PASS (logs/verify-step67.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step67.md — unchanged Step 32 protocol, fixture/host cancelinline delta, the pending-on-A -> inline-gate -> nested continuation stage4-deferred -> registration-return -> probe_before -> suspend -> ack-claim origin=2 -> probe_after-on-A -> cancel-extract-on-A causal chain, lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (migration in before/inline, loop progress in before, completion/cancellation races, ABA, forced-GC cleanup).
  - logs/run-cancelinline-001.log, logs/run-cancelinline-002.log, logs/run-cancelinline-seed0.log — credited traces (TASK_QUERY completed=False -> BRIDGE_ENTER register -> REGISTER_INLINE_GATE_BEFORE -> same Task Canceled -> CLR_CONTINUATION_ENTER nested on A antecedent Canceled -> stage1/stage4 deferred -> CONTINUATION_REGISTERED -> BRIDGE_EXIT register -> CORO_PROBE_BEFORE on A -> HOST_YIELD_OBSERVED Completed/1/0 -> HOST_DEFERRED_OBSERVED_INLINE -> HOST_YIELD_ACK stage11/stage6 origin=2 -> CORO_PROBE_AFTER on A same frame -> TASK_CANCEL_EXTRACT on A code 32031 -> stage2/3 -> HOST_ACK_RETURN ack_result=-987654322 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=cancelinline origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1).
  - logs/run-cancelbefore-*.log — accepted Step 66 before-ordering regressions on the same library (no inline credit; rejected under cancelinline).
  - logs/run-cancelmig-*.log — accepted Step 65 ack-first migration regressions (no inline credit).
  - logs/run-cancel-*.log — accepted Step 32 cancel regressions (no inline credit).
  - logs/run-faultreg-*.log — fault regressions (31031, outcomeKind=2; no cancel credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, outcomeKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/inlinecancel-summary.log — all cancelinline/cancelbefore/cancelmig/cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-inlinecancel-summary.log + inlinecancel_predicate67.py — same-executable predicate receipts (9 accept / 34 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-cancelinline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed-runner/, logs/first-failed/ — preserved runner first pass (exit 1 NameError STEP66 before any build/run; fix in adapt_runner67.py only), verifier first pass 270/271 (sole preservation-check failure); candidate changes between passes recorded in observation §6.
  - logs/verify-step67.log — 271/271 PASS; logs/compat-step67.log, logs/task-start-compat-step67.log — backward-compatible PASS.
  - do-report-step67.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER).replace("__FIXI__", FIXI)
text = prefix + "## PLAN Step 67 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
