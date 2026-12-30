#!/usr/bin/env python3
"""Build Step 59 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 36 packet (title adjusted),
boundary PLAN Step 59 verbatim, and a Step 59 cycle brief with frozen pins
computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S36P=WT+"/.pdca/issue-104-105/rv1/step36/check-packet-step36-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step59-boundary.md"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
OUT=S59+"/check-packet-step59-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"
pkt36=open(S36P,encoding="utf-8").read()
marker="## PLAN Step 36 boundary (complete, verbatim)"
assert marker in pkt36
prefix=pkt36.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 36 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 36 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 59 PENDING primary attestation (NOT a ready receipt)",1)
# sanity: the contract sections between header and PLAN are the step36 verbatim blocks
for needle in ["## Contract: pdca/references/check.md (complete, verbatim)",
               "## Overlay contract: pdca-coder selected sections (verbatim, exact headings)",
               "## Existing-test compatibility",
               "## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)",
               "## .NET toolchain and commands",
               "### Freeze order and line endings",
               "### Test host safety (DO and CHECK)"]:
    assert needle in prefix, needle
plan=open(PLANP,encoding="utf-8").read()
# frozen pins from current candidate files
pins=[]
def add(rel):
    p=os.path.join(S59,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step59.md","do-report-step59.md"]:
    add(rel)
for fn in sorted(os.listdir(S59)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel","host-race",
          "fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race",
          "inspector","samples"]:
    base=os.path.join(S59,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S59))
bdir=os.path.join(S59,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S59,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S59))
lbase=os.path.join(S59,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log"):
            add(os.path.relpath(os.path.join(root,f),S59))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S59,rel))}" for rel in pins)
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 59 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3213a1e1f9ebca838cc5398a1ec4518bf9353486.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 59): .pdca/issue-104-105/rv1/step59/.
- Counters (from status): N=59, r=1, n=1/3; contract rv1. Step 58 closed N=58/r=1/n=2/3 @3213a1e1f9ebca838cc5398a1ec4518bf9353486 preserved (accepted unified containment in the synchronous boundary only; its synchronous containment does NOT extend to async; Step 35 confirmed GC before completion while Task pending and Step 36 confirmed callback/teardown overlap without forced GC — their combination is untested at Step 58; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 58 writer ses_d456052fcffedMWmVOgt0PNMeO idle/manual, no live handles. Step 59 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 56f570b60eeb723b09665753ebf639fea993b8f82dfd3aa9a4d02df7e1645830 (cmp exit 0, 2821200/2821200; mtimes 2026-12-28 08:29:45 +0500 / 08:29:45 +0500; superseding e7f9737f pair). Defect history for Step 59: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §5 and logs/first-failed/ (verifier first pass 319/323 failed on three verifier anchor fragilities plus its own preservation check; snapshot preserved, verifier-only fixes by fix_verify59_firstpass.py, candidate protocol unchanged); campaign history preserved (accepted synchronous containment Step 58, ownership Step 36, gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 36 pins).
- Form/scope: pdca-incremental campaign, Step 59 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible scenario: forced managed GC during the observable overlap of a real CLR callback and a teardown request for one suspended Kolt coroutine, checking only the variant where the callback obtains the resume right and teardown releases resources after their use ends (105-GC-OVERLAP-1..3): after confirmed yield the real CLR continuation and teardown request enter the protocol of one operation with observable overlap; forced managed GC actually occurs in this interval while frame and still-needed callback resources are valid; the callback obtains the single synchronized resume right, the same Kolt-generated coroutine resumes exactly once using the saved value and delivers one correct result, teardown does not destroy the active frame or publish a second outcome; trace CLR continuation -> native C ABI trampoline -> claim -> resume -> result plus teardown events show frame ownership and when destruction became permissible, direct path preserved without libuv wakeup/polling/waiting on the Task; rooted handles, token and frame remain valid through last permitted use; after both attempts end operation resources are released exactly once with no retired-token access. Overlap of attempts is checked, not simultaneous resume/destroy execution. Credited only for this scenario: no claim for the second ordering under forced GC, concurrent ABA, other interthread combinations, new migration, general GC stress, immediate Task-object collection, measurements/mixed prototype or simultaneous internal resume/destroy execution. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-OVERLAP-1 from 105-P4/105-E2/105-D2; 105-GC-OVERLAP-2 from 105-M2/105-E2/105-D1..2; 105-GC-OVERLAP-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 36: compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 are byte-identical to Step 36 (canonical pre-lowering IR build/migrationawait.ll sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b identical); generated @kolt_resume_token still FIRST calls the ownership gate before any token dereference, single cmpxchg claim point and cancel/fault/success branches retained. Host `host/Program.cs` sha256 fcbf4afb549dcb856f8c1604360711cb66c2d5432a3ebd75fd3dbe8a47f2cfe7 (derived from pristine accepted Step 36 host by adapt_host59.py) adds only: mode gc-own-resume (own-resume ordering plus GC), the callback inside-frame hold gated on _gcOverlapRelease in this mode, the _ownTeardownReturned flag set by the teardown thread after its bridge wait returns, and one forced-GC block by loop-owner A. No new .NET API: GC.Collect(2, GCCollectionMode.Forced, true, true)/WaitForPendingFinalizers/CollectionCount/GetTotalMemory/AllocateGcGarbage are reused verbatim from the accepted Step 35 host (semantics reconfirmed via Microsoft Learn before coding; codegraph consulted first for production C# symbols, .pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending; HOST_OWN_BEGIN binds same handle=1/taskId=1/token/child/parent/Task-object with WaitingForActivation, ownershipState=0, liveRoots=1, continuationEnter=0, bridge release/result 0; teardown attempt thread ENTERS (OWN_TEARDOWN_ATTEMPT_ENTER, distinct OS tid) before A completes the SAME Task; exactly one actual CLR_CONTINUATION_ENTER on a distinct pool tid (A alive) with antecedentStatus=RanToCompletion and antecedentTaskObjectId equal to the snapshot. (3) GC-overlap interval (seed7 exit 0 result 42; seed0 exit 0 result 35): continuation acquires OPEN->RESUME_HELD, stage1/stage6 claim=1 resume_count=1, CORO_PROBE_AFTER seq=1 same childframe, OWN_RESUME_INSIDE_ENTER ownershipState=1 held inside the attempt; teardown close gets ret=2 (OWNERSHIP_TEARDOWN_HELD), OWNERSHIP_TEARDOWN_WAIT_ENTER seq=3, waits on the bridge condvar; loop-owner A then observes HOST_GCOVERLAP_OBSERVED (callbackInsideSignaled=True teardownWaitingSignaled=True teardownReturned=0 teardownAlive=True ownershipState=1 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True releaseCount=0 claim=1 resumeCount=1 tokenDone=0 childDone=0 parentDone=0 tokenChildSame=True bridgeRelease=0 bridgeResult=0, same Task/token/child/parent), allocates 8388608 bytes unreachable garbage, reads CollectionCount before the collect, and runs exactly one forced blocking compacting gen2 GC.Collect + WaitForPendingFinalizers: HOST_GCOVERLAP_COLLECT_RETURNED shows gen2Delta=1 (0->1, matching RESULT gc fields, memory fell) with the same retention snapshot (ownershipState=1, teardownReturned=0, continuationAfter=0, frames not done, roots live, bridgeRelease/Result still 0); HOST_GCOVERLAP_CONFIRMED, and only then A releases the callback (OWN_RESUME_INSIDE_RELEASED observes gcOverlapCompleted=1 gcGen2Delta=1 on the callback thread) -> TASK_RESULT_EXTRACT result=35 -> tokenResult=seed+35 -> stage2/stage3 -> generated HELD->DONE release wakes teardown (waited=1, seq 3) -> A joins teardown (HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3, mode/gc fields bound) BEFORE any destroy -> generic exactly-once cleanup (destroys=2, tokenRelease 1/0, retired probes INT_MIN, HOST_RELEASE_PROBE liveRoots=0 releaseCount=1 before exit). No stage12/teardown-won/destroy-by-teardown events; no second outcome. This distinguishes the interval from GC before callback begins (continuationEnter=0 there), GC after cleanup (roots released there) and two sequential attempts (attempt intervals overlap, bridge seq acquire1<held2<wait_enter3<release4). (4) Controls earn no gc-overlap credit: retained own-resume/own-teardown Step 36, gc Step 35, late Step 34, sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same library; fastcompleted claim=0; obtain Task-only. (5) Same-executable receipt: own_predicate59.py sha256 bac6e307df3939565b937ba695f060e24fcbbdd07d8365b8a2eecd0c8a69ea17 accepts gc-own-resume traces only under mode=gc-own-resume with the full own-resume evidence PLUS exactly-once HOST_GCOVERLAP_OBSERVED/GARBAGE_ALLOCATED/FORCING/COLLECT_RETURNED/CONFIRMED, a gen2 CollectionCount rise between the two overlap snapshots with retention at both, and causal order COLLECT_RETURNED < INSIDE_RELEASED < TASK_RESULT_EXTRACT; own-resume/gc/after/own-teardown traces rejected under gc-own-resume and gc-own-resume traces rejected under own-resume/gc (15 accept / 27 reject in logs/regression-own-summary.log sha256 9cce40c8081a34a0e52743996d188203a46456f09d883555a56de71d9e3828cc). (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (7) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-36 artifacts hash-checked unchanged. (9) Preserved DO dev iteration before freeze: runner first and only pass exit 0 failures=[] (no runner failure); verifier first pass 319/323 — host-gc-source-order anchored its GC.Collect search globally and found the new Step 59 overlap Collect before HOST_GC_BEGIN, host-gcoverlap-mode expected exactly 2 host Collect calls (a pre-existing third call site exists in the obtain control, total 3), own-summary-runs counted run=gc- which also matches run=gc-own-resume-, plus the first-pass preservation check itself — snapshot logs/first-failed/verify-step59-firstpass.log sha256 c1ca7f267b6ef0ff2b3c08fb20f4558ebc8a4980d81aa400fcaf2569af500def, verifier-only fixes by fix_verify59_firstpass.py, candidate (host/compiler/bridge/IR/logs) unchanged; final verify 323/323 PASS (logs/verify-step59.log sha256 afbfaaed956ba6157776f46b6a6a126dffbd9411716097c0694316b6450a7507), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step59.md — unchanged Step 36 protocol, host delta, the GC-inside-overlap scenario with both snapshots and causal distinctions, controls/predicate, preserved verifier first pass and explicit non-claims (second ordering under GC, ABA, other interthread combinations, simultaneous resume/destroy, migration, GC stress, immediate Task collection, measurements/mixed).
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — credited traces (HOST_ACK_RETURN -> HOST_OWN_BEGIN ownershipState=0 intendedWinner=callback -> OWN_TEARDOWN_ATTEMPT_ENTER distinct tid -> gate completes SAME Task -> CLR_CONTINUATION_ENTER same token/Task object -> OWNERSHIP_RESUME_ACQUIRED -> stage6 claim once + CORO_PROBE_AFTER same frame -> OWN_RESUME_INSIDE_ENTER state=1 held on _gcOverlapRelease -> OWN_TEARDOWN_HELD ret=2 + WAIT_ENTER seq=3 -> HOST_GCOVERLAP_OBSERVED retention snapshot -> GARBAGE_ALLOCATED/FORCING -> HOST_GCOVERLAP_COLLECT_RETURNED gen2Delta=1 retention snapshot -> CONFIRMED -> OWN_RESUME_INSIDE_RELEASED gcOverlapCompleted=1 -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 -> stage3 -> HELD->DONE -> WAIT_RETURNED waited=1 -> HOST_OWN_TEARDOWN_JOINED closeRet=2 state=3 before destroys -> destroys x2 -> TOKEN_RELEASE 1/0 + retired stage10 -> HOST_RELEASE_PROBE liveRoots=0 -> RESULT mode=gc-own-resume claim=1 gcCompleted=1).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 ownership regressions on the same library (no gc-overlap credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 pre-completion GC regression (no gc-overlap credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression (stage10 ordered refusal; no credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression (no credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression (result -987654321, faultKind=2).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression (result 42/35, exactly one extraction).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions (no credit).
  - logs/own-summary.log — all gc-own-resume/own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate59.py — same-executable predicate: gc-own-resume traces exit 0 only under mode=gc-own-resume requiring own-resume overlap evidence plus the exactly-once GC-overlap interval with an observed gen2 rise between retention snapshots and causal order; all cross-mode traces and fastcompleted exit 1 (15 accept / 27 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 319/323 (three verifier anchor fragilities plus its own preservation check); verifier-only fixes, candidate unchanged as recorded in observation §5.
  - logs/verify-step59.log — 323/323 PASS; logs/compat-step59.log, logs/task-start-compat-step59.log — backward-compatible PASS.
  - do-report-step59.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
text = prefix + "## PLAN Step 59 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
