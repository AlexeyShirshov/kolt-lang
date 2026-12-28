#!/usr/bin/env python3
"""Build Step 64 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 63 pending packet (title
adjusted), boundary PLAN Step 64 verbatim, and a Step 64 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S63P=WT+"/.pdca/issue-104-105/rv1/step63/check-packet-step63-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step64-boundary.md"
S64=WT+"/.pdca/issue-104-105/rv1/step64"
OUT=S64+"/check-packet-step64-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2"
pkt63=open(S63P,encoding="utf-8").read()
marker="## PLAN Step 63 boundary (complete, verbatim)"
assert marker in pkt63
prefix=pkt63.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 63 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 63 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 64 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S64,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step64.md","do-report-step64.md"]:
    add(rel)
for fn in sorted(os.listdir(S64)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-inline",
          "fixture-completed","fixture-pending","fixture-faultdiag","fixture-faultinline",
          "inspector","samples"]:
    base=os.path.join(S64,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S64))
bdir=os.path.join(S64,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S64,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S64))
lbase=os.path.join(S64,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step64.log":
            add(os.path.relpath(os.path.join(root,f),S64))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S64,rel))}" for rel in pins)
HOST=sha(S64+"/host/Program.cs"); PRED=sha(S64+"/faultmig_predicate64.py")
RUNNER=sha(S64+"/run_step64.py"); VERIFIER=sha(S64+"/verify_step64.py")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 64 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 64): .pdca/issue-104-105/rv1/step64/.
- Counters (from status): N=64, r=1, n=1/3; contract rv1. Step 63 closed N=63/r=1/n=1/3 @0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816 preserved (accepted inline-fault scope only — inline delivery after yield with throwing Message read under protection, native received exactly one fault after one claim/resume, cleanup exactly once, verify 183/183; Step 63 confirmed inline-fault delivery after yield, not migration; Step 31 separately confirmed a real fault after yield and Step 29 A->B for successful completion with 7 + 35 = 42, neither confirms fault-path transfer; #105 whole NOT accepted, campaign not done); outgoing Step 63 writer ses_d4510a62affeLNiIN1fpKCd5qn idle/manual, no live handles. Step 64 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 844476e0f1d4e1d93eb0d1aa1bf171504b2ce6cb5ec90943147b269d3d68757e (cmp exit 0, 3099068/3099068; mtimes 2026-12-28 09:49:18 +0500 / 09:49:23 +0500; superseding ee701919 pair). Defect history for Step 64: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed/ (runner first pass exit 0 failures=[]; adapt_runner64 anchor assert stopped before any candidate write, anchor fixed in the adapt script only; verifier first pass 223/224 — sole failure its own first-pass preservation check, snapshot logs/first-failed/verify-step64-firstpass.log kept verbatim via preserve_firstpass64.py, candidate traces/host/fixture/IR unchanged between verifier passes); campaign history preserved (accepted inline-fault Step 63, before-fault Step 62, async-diagnostic Step 61, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31/61/62/63 pins).
- Form/scope: pdca-incremental campaign, Step 64 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible after scenario: the Kolt-generated coroutine suspends on A on a real pending Task<int> and returns control to the loop; the fixture holds the fault until the native caller confirms the yield, then the same Task transitions to Faulted and the same coroutine resumes on a distinct OS thread B while A remains alive, the native caller receiving exactly one fault. Actual OS TIDs are recorded inside the same generated coroutine immediately before await (probe_before) and at entry to its resumed continuation on the fault path (probe_after); TIDs distinct, coroutine ID/frame/token match, A alive during resume on B; resume goes directly through the CLR continuation -> native C ABI trampoline with opaque token (managed callback/trampoline/external caller TIDs do not substitute for the in-coroutine proof); the continuation on B handles the fault of the same Task (no success, cancellation, or managed unwinding through the C ABI); frame ownership transfer is synchronized (one claim, one resume, no concurrent destroy), Task handle/token/frame valid through last use, cleanup exactly once, A-stack references excluded or protected as stated in observation §3, loop-affine work stays on the loop owner. Direct path without libuv wakeup, polling, synchronous waiting, dedicated waiting thread or Kolt scheduler. This result does not replace the accepted success check 7 + 35 = 42 and does not require migration at every await. Credited only for this scenario: no claim for migration in before/inline, cancellation on B, other diagnostic accessors, concurrent ABA, or cleanup under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-FAULT-MIGRATION-1 from 105-P1..2/105-E1..2 with 105-M1/105-D3; 105-FAULT-MIGRATION-2 from 105-M1/105-D1/105-D3; 105-FAULT-MIGRATION-3 from 105-P3/105-E2; 105-FAULT-MIGRATION-4 from 105-M2/105-P3..4/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 31/61/62/63: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Steps 31/61/62/63; library build/libfaultawait.so sha256 e875a999ab60d5f624a7ce3f196ba3130250223b2fca0f1515a3bc665aeba5c1 identical to Steps 61/62/63); single cmpxchg claim point with outcome/ack flags, fault/success branches, stage4/stage5 deferred traces, and in-coroutine probe_before/probe_after (Step 29) retained, with probe_before immediately before coro.suspend and probe_after first in the resume segment before the is_faulted query (verifier IR checks). No new fixture: faultmig reuses the accepted plain-fault fixture surface (fixture-faultdiag Reader.cs sha256 92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a, TCS with RunContinuationsAsynchronously, FaultPending() 31031) on the existing FaultHost binary. Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 63 host by adapt_host64.py) adds only: mode faultmig on the plain-fault ack-first path (faultMode includes faultMig), _faultExtractOsTid recorded in the fault-code callback, an explicit faultmig probe_after Expect (distinct B + extraction thread == probe_after), and faultMig/faultExtractOsTid RESULT fields; all other modes unchanged. Context7 consulted before coding (/dotnet/runtime: TCS with RunContinuationsAsynchronously never runs continuations inline on the completing thread (canInlineContinuations=false), continuations scheduled asynchronously; ContinueWithCore with TaskScheduler.Default schedules on the thread pool); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False (WaitingForActivation), registration once, probe_before on A seq=1 same token/child frame (match_a=1), genuine suspension (parentDone=0 at yield), HOST_YIELD_OBSERVED taskState=Pending outcome=0 acked=0 claim=0 at yield. (3) Migration interval (3 faultmig runs exit 0): HOST_YIELD_ACK -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0 -> 3 LOOP_PROGRESS dispatches while Pending -> HOST_FAULTING_GATE -> HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1 outcome=0 claim=0 (SAME handle) -> CLR_CONTINUATION_ENTER antecedentStatus=Faulted on distinct B (same token) -> THREAD_A_ALIVE_AT_CONTINUATION_ENTER aThreadAlive=True (aOsTid=A, continuationOsTid=B) -> stage1/stage6 claim origin=1 on B (single claim/resume) -> CORO_PROBE_AFTER tid=B != A, distinct=1, a_alive=1 (/proc check of A), same token/childframe/seq=1 (TID recorded inside the SAME generated coroutine at resume-segment entry; managed callback/trampoline/caller TIDs are bound to it by the predicate/verifier but do not substitute for it) -> TASK_FAULT_EXTRACT exactly once on B (status=Faulted, System.InvalidOperationException kolt-step31-fixture-fault, code 31031, handle/taskId == continuation, osTid == probe_after) with no Task.Result access (bridgeResult=0, resultExtracts=0, faultExtracts=1) -> handle release once in the fault branch -> stage2/3 -> continuation trampoline result=-987654321 -> RESULT=OK mode=faultmig result=-987654321 faultKind=2 faultCode=31031 origin=1 faultMig=1 faultExtractOsTid=B, stderr empty. Example run1: A=1580390 -> B=1580407. This distinguishes faultmig (ack deferred stage5, loop Pending, fault after ack, B resume with distinct in-coroutine TIDs) from completed fast path (no suspend/probes), from inline (registration-internal fault, stage4, origin=2, same-thread), from before (fault before ack, stage4, origin=2), and from after-success (distinct TIDs but faultKind=0/result=seed+35); an error in the managed host instead of the resume, or a single nonzero exit code, does not count (predicate requires the full marker chain and RESULT=OK). (4) Lifetimes (105-FAULT-MIGRATION-4): values live across suspend are spilled into the coro frame by the lowering; on A after suspend return the host holds only opaque handle/token/frame values and does not dereference the frame while B resumes (ack touches only bridge-owned token flags and returns deferred without resuming; between ack and fault gate A runs loop work and the fault gate through the rooted handle, then blocks on the done event); the single cmpxchg claim winner on B (seq_cst both flags) is the only frame access on B; A touches token/frame again only after the B trampoline return signals the done event, and all loop-affine cleanup (destroy child/parent exactly once, token release 1/0, retired probes stage10 x2 INT_MIN) runs on loop owner A; Task handle rooted until the single generated release in the fault branch on B (second host probe ret=0/Missing); token valid in the bridge live registry through last use (ack, claim, reprobe stage9 refused with claim/resume_count unchanged at 1); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); no repeated resume/concurrent destroy in the checked ordering. (5) Controls earn no migration credit: faultinline regression (Step 63 inline ordering, origin=2, same-thread A, 31061), faultbefore regression (Step 62 before ordering, origin=2, 31061), faultdiag regression (Step 61 after ordering distinct TIDs but code 31061/mode binding), plain fault regression (31031 without faultmig fields), after success 42/35 (faultKind=0), fastcompleted claim=0/register=0, obtain Task-only. (6) Same-executable receipt: faultmig_predicate64.py sha256 __PRED__ accepts faultmig traces only under mode=faultmig with the distinct-TID migration binding, faultinline only under faultinline, faultbefore only under faultbefore, faultdiag only under faultdiag, plain fault only under fault, after only under after; all cross-mode traces (incl. faultmig rejecting same-thread inline/before fault traces) and control traces rejected (8 accept / 31 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/fault host binary, call body (faultmig) invocations=1 result=-987654321 faultKind=2 faultCode=31031 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/56/61/62/63 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 0 failures=[]; adapt_runner64 anchor assert stopped before any candidate write (anchor fixed in adapt script only); verifier first pass 223/224 — sole failure first-verifier-pass-preserved (snapshot absent before that pass; verbatim snapshot logs/first-failed/verify-step64-firstpass.log via preserve_firstpass64.py), candidate traces/host/fixture/IR unchanged between verifier passes; final verify 224/224 PASS (logs/verify-step64.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step64.md — unchanged Step 31/61/62/63 protocol, host faultmig delta, the pending-on-A -> probe_before -> ack-deferred -> loop-Pending -> fault-after-ack -> continuation-on-B -> probe_after-distinct-A-alive -> fault-extract-on-B causal chain, A-stack exclusion and lifetime/claim discipline, controls/predicate, preserved dev iterations and explicit non-claims (before/inline migration, cancellation on B, other accessors, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-faultmig-001.log, logs/run-faultmig-002.log, logs/run-faultmig-seed0.log — credited traces (TASK_QUERY completed=False -> CORO_PROBE_BEFORE on A -> suspend return -> HOST_YIELD_ACK stage11/stage5 -> HOST_ACK_RETURN deferred -> LOOP_PROGRESS x3 Pending -> HOST_FAULTING_GATE same Task Faulted -> CLR_CONTINUATION_ENTER on B antecedent Faulted -> THREAD_A_ALIVE A alive -> stage1/stage6 origin=1 -> CORO_PROBE_AFTER distinct B same frame a_alive=1 -> TASK_FAULT_EXTRACT on B code 31031 -> stage2/3 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultmig origin=1 faultMig=1).
  - logs/run-faultinline-*.log — accepted Step 63 inline-ordering regressions on the same library (same-thread A; no migration credit).
  - logs/run-faultbefore-*.log — accepted Step 62 before-ordering regressions (origin=2; no migration credit).
  - logs/run-faultdiag-*.log — accepted Step 61 after-ordering regressions (origin=1, 31061; no faultmig credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions (31031, no faultmig fields; no migration credit under faultmig predicate).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0; accepted 7 + 35 = 42 preserved).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultmig/faultinline/faultbefore/faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + faultmig_predicate64.py — same-executable predicate receipts (8 accept / 31 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-faultinline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 223/224 (sole preservation-check failure); runner first pass exit 0 (no first-failed-runner snapshot needed); candidate changes between verifier passes recorded in observation §6.
  - logs/verify-step64.log — 224/224 PASS; logs/compat-step64.log, logs/task-start-compat-step64.log — backward-compatible PASS.
  - do-report-step64.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER)
text = prefix + "## PLAN Step 64 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
