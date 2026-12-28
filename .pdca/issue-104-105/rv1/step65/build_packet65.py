#!/usr/bin/env python3
"""Build Step 65 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 64 pending packet (title
adjusted), boundary PLAN Step 65 verbatim, and a Step 65 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S64P=WT+"/.pdca/issue-104-105/rv1/step64/check-packet-step64-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step65-boundary.md"
S65=WT+"/.pdca/issue-104-105/rv1/step65"
OUT=S65+"/check-packet-step65-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="9ec6cdd1c1ab54ad0731c23f81c5f4809cb27f86176ff7649197b9a7b680f6e1"
pkt64=open(S64P,encoding="utf-8").read()
marker="## PLAN Step 64 boundary (complete, verbatim)"
assert marker in pkt64
prefix=pkt64.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 64 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 64 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 65 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S65,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step65.md","do-report-step65.md"]:
    add(rel)
for fn in sorted(os.listdir(S65)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel",
          "fixture-completed","fixture-pending","fixture-fault","fixture-cancel",
          "inspector","samples"]:
    base=os.path.join(S65,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S65))
bdir=os.path.join(S65,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S65,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S65))
lbase=os.path.join(S65,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step65.log":
            add(os.path.relpath(os.path.join(root,f),S65))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S65,rel))}" for rel in pins)
HOST=sha(S65+"/host/Program.cs"); PRED=sha(S65+"/cancelmig_predicate65.py")
RUNNER=sha(S65+"/run_step65.py"); VERIFIER=sha(S65+"/verify_step65.py")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 65 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD e82220065b1afc6f9667056ace8cd3b929a48633.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 65): .pdca/issue-104-105/rv1/step65/.
- Counters (from status): N=65, r=1, n=1/3; contract rv1. Step 64 closed N=64/r=1/n=1/3 @e82220065b1afc6f9667056ace8cd3b929a48633 preserved (accepted fault-path migration scope only — same Task became Faulted only after confirmed yield, in-coroutine distinct OS TIDs on A and B with A alive, fault extracted exactly once on B, verify 224/224; Step 29 confirms A->B for success and Step 32 confirms cancellation transfer through the ABI but not resume on B, neither confirms before/inline migration; #105 whole NOT accepted, campaign not done); outgoing Step 64 writer ses_d450434ffffe5coUOUilZrY2Om idle/manual, no live handles. Step 65 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 510878ef6b3f70fc8854fcdc461b2da99b92ca2075f35253aab4b0a76eed5811 (cmp exit 0, 3158894/3158894; mtimes 2026-12-28 10:03:59 +0500 / 10:03:59 +0500; superseding c3da97c0 pair). Defect history for Step 65: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed/ (runner first pass exit 0 failures=[]; regression-summary filename renamed by the runner adapt replace-all and corrected in the verifier before its first run, candidate traces unchanged; verifier first pass 182/183 — sole failure its own first-pass preservation check, snapshot logs/first-failed/verify-step65-firstpass.log kept verbatim via preserve_firstpass65.py, candidate traces/host/fixture/IR unchanged between verifier passes); campaign history preserved (accepted fault-migration Step 64, inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, cancellation transfer Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 32/64 pins).
- Form/scope: pdca-incremental campaign, Step 65 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible after scenario: the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop while loop progress is observed while the Task is pending; only after confirmed yield the same Task transitions to terminal Canceled, and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one canceled outcome. Actual OS TIDs are recorded inside the same generated coroutine immediately before await (probe_before) and at entry to its resumed continuation on the cancellation path (probe_after); TIDs distinct, coroutine ID/frame/token match, A alive during resume on B; resume goes directly through the CLR continuation -> native C ABI trampoline with opaque token (managed callback/trampoline/external caller TIDs do not substitute for the in-coroutine proof, and a callback on B with resume on A does not count); the continuation on B handles the cancellation of the same Task (exactly one canceled, distinguishable from fault and success, no false integer result, no managed unwinding through the C ABI); frame ownership transfer is synchronized (one claim, one resume, no concurrent destroy), Task handle/token/frame valid through last use, cleanup exactly once, A-stack references excluded or protected as stated in observation §3, loop-affine work stays on the loop owner. Direct path without libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler. This result does not replace the accepted success check 7 + 35 = 42 and does not require migration at every await. Credited only for this scenario: no claim for before/inline migration, cancellation/completion races, concurrent ABA, or cleanup under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CANCEL-MIGRATION-1 from 105-P1..2/105-E1..2 with 105-M1/105-D3; 105-CANCEL-MIGRATION-2 from 105-M1/105-D1/105-D3; 105-CANCEL-MIGRATION-3 from 105-P3/105-E2; 105-CANCEL-MIGRATION-4 from 105-M2/105-P4/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 32: compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 and bridge `bridge/bridge.c` sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b identical to Step 32; lowered IR differs only in the ModuleID path comment; library build/libcancelawait.so sha256 75976784184481183540fd3d309df7cfd3012be6985b3b3e6c4e88bd348fc0de identical to Step 32); single cmpxchg claim point with outcome/ack flags, cancel branch before fault branch and before result extraction, stage5 deferred ack trace, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_canceled query (verifier IR checks). No new fixture: cancelmig reuses the accepted Step 32 cancel fixture surface (fixture-cancel Reader.cs sha256 c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5, TCS with RunContinuationsAsynchronously + CancellationTokenSource registered TrySetCanceled, RequestCancelPending() 32031) on the existing CancelHost binary. Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 32 host by adapt_host65.py) adds only: mode cancelmig on the cancel ack-first path (cancelMode includes cancelMig), _cancelExtractOsTid recorded in the cancel-code callback, an explicit cancelmig probe_after Expect (distinct B + extraction thread == probe_after), and cancelMig/cancelExtractOsTid RESULT fields; all other modes unchanged. Context7 consulted before coding (/dotnet/runtime: TCS with RunContinuationsAsynchronously never runs continuations inline on the completing thread (canInlineContinuations=false), continuations scheduled asynchronously; TrySetCanceled(token) transitions the Task to Canceled); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield). (3) Migration interval (3 cancelmig runs exit 0): HOST_YIELD_ACK -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0 -> 3 LOOP_PROGRESS dispatches while Pending -> HOST_CANCEL_REQUESTING (WaitingForActivation, bridgeReleaseBefore=0) -> HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled acked=1 outcome=0 claim=0 (SAME handle) -> CLR_CONTINUATION_ENTER antecedentStatus=Canceled on distinct B (same token) -> THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True (aOsTid=A, continuationOsTid=B) -> stage1/stage6 claim origin=1 on B (single claim/resume) -> CORO_PROBE_AFTER tid=B != A, distinct=1, a_alive=1 (/proc check of A), same token/childframe/seq=1 (TID recorded inside the SAME generated coroutine at resume-segment entry; managed callback/trampoline/caller TIDs are bound to it by the predicate/verifier but do not substitute for it) -> TASK_CANCEL_EXTRACT exactly once on B (status=Canceled, isCanceled=True, code 32031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, cancelExtracts=1, faultExtracts=0) -> handle release once in the cancel branch strictly after the extract -> stage2/3 -> continuation trampoline result=-987654322 -> RESULT=OK mode=cancelmig result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 cancelMig=1 cancelExtractOsTid=B, stderr empty. Example run1: A=1605461 -> B=1605462. This distinguishes cancelmig (ack deferred stage5, loop Pending, cancellation after ack, B resume with distinct in-coroutine TIDs) from completed fast path (no suspend/outcome-held window), from cancelling only a continuation or closing the native operation without cancelling the Task (predicate requires terminal Canceled of the same Task in gate, continuation and extract), and from after-success/fault (distinct outcomes bound by extract markers); an error in the managed host instead of the resume, or a substituted native status, does not count (predicate requires the full marker chain and RESULT=OK). (4) Lifetimes (105-CANCEL-MIGRATION-4): values live across suspend are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (ack touches only bridge-owned token flags and returns deferred without resuming; between ack and the cancellation gate A runs loop work through the rooted handle, then blocks on the done event); the single cmpxchg claim winner on B (seq_cst both flags) is the only frame access on B; A touches token/frame again only after the B trampoline return signals the done event, and all loop-affine cleanup (destroy child/parent exactly once, token release 1/0, retired probes stage10 x2 INT_MIN) runs on loop owner A; Task handle rooted until the single generated release in the cancel branch on B (second host probe ret=0/Missing); the cancellation request itself releases nothing (bridgeRelease=0 before the gate, first release strictly after TASK_CANCEL_EXTRACT); token valid in the bridge live registry through last use (ack, claim, reprobe stage9 refused with claim/resume_count unchanged at 1); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); no repeated resume/concurrent destroy in the checked ordering. (5) Controls earn no migration credit: cancel regression (Step 32 ordering without cancelMig fields; rejected under cancelmig), fault regression (31031, outcomeKind=2), after success 42/35 (outcomeKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: cancelmig_predicate65.py sha256 __PRED__ accepts cancelmig traces only under mode=cancelmig with the distinct-TID migration binding, cancel only under cancel, fault only under fault, after only under after; all cross-mode traces (incl. cancelmig rejecting the original Step 32 cancel traces) and control traces rejected (5 accept / 14 reject in logs/regression-cancelmig-summary.log). (7) Body sensitivity: same argv paths/cancel host binary, call body (cancelmig) invocations=1 result=-987654322 outcomeKind=3 cancelMig=1 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-32/64 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 0 failures=[]; regression-summary filename renamed by the runner adapt replace-all and corrected in the verifier before its first run (candidate traces unchanged); verifier first pass 182/183 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step65-firstpass.log via preserve_firstpass65.py), candidate traces/host/fixture/IR unchanged between verifier passes; final verify 183/183 PASS (logs/verify-step65.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step65.md — unchanged Step 32 protocol, host cancelmig delta, the pending-on-A -> probe_before -> ack-deferred -> loop-Pending -> cancel-after-ack -> continuation-on-B -> probe_after-distinct-A-alive -> cancel-extract-on-B causal chain, A-stack exclusion and lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (before/inline migration, cancellation/completion races, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-cancelmig-001.log, logs/run-cancelmig-002.log, logs/run-cancelmig-seed0.log — credited traces (TASK_QUERY completed=False -> CORO_PROBE_BEFORE on A -> suspend return -> HOST_YIELD_ACK stage11/stage5 -> HOST_ACK_RETURN deferred -> LOOP_PROGRESS x3 Pending -> HOST_CANCEL_REQUESTING same Task -> HOST_CANCEL_REQUEST_RETURNED Canceled -> CLR_CONTINUATION_ENTER on B antecedent Canceled -> THREAD_A_ALIVE A alive -> stage1/stage6 origin=1 -> CORO_PROBE_AFTER distinct B same frame a_alive=1 -> TASK_CANCEL_EXTRACT on B code 32031 -> stage2/3 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=cancelmig origin=1 cancelMig=1).
  - logs/run-cancel-*.log — accepted Step 32 cancel regressions on the same library (no migration credit; rejected under cancelmig).
  - logs/run-faultreg-*.log — fault regressions (31031, outcomeKind=2; no cancel credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, outcomeKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/cancelmig-summary.log — all cancelmig/cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-cancelmig-summary.log + cancelmig_predicate65.py — same-executable predicate receipts (5 accept / 14 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 182/183 (sole preservation-check failure); runner first pass exit 0 (no first-failed-runner snapshot needed); candidate changes between verifier passes recorded in observation §6.
  - logs/verify-step65.log — 183/183 PASS; logs/compat-step65.log, logs/task-start-compat-step65.log — backward-compatible PASS.
  - do-report-step65.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER)
text = prefix + "## PLAN Step 65 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
