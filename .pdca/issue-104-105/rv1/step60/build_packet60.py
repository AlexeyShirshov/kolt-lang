#!/usr/bin/env python3
"""Build Step 60 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 59 packet (title adjusted),
boundary PLAN Step 60 verbatim, and a Step 60 cycle brief with frozen pins
computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S59P=WT+"/.pdca/issue-104-105/rv1/step59/check-packet-step59-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step60-boundary.md"
S60=WT+"/.pdca/issue-104-105/rv1/step60"
OUT=S60+"/check-packet-step60-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb"
pkt59=open(S59P,encoding="utf-8").read()
marker="## PLAN Step 59 boundary (complete, verbatim)"
assert marker in pkt59
prefix=pkt59.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 59 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 59 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 60 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S60,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step60.md","do-report-step60.md"]:
    add(rel)
for fn in sorted(os.listdir(S60)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault","host-cancel","host-race",
          "fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race",
          "inspector","samples"]:
    base=os.path.join(S60,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S60))
bdir=os.path.join(S60,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S60,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S60))
lbase=os.path.join(S60,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log"):
            add(os.path.relpath(os.path.join(root,f),S60))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S60,rel))}" for rel in pins)
HOST=sha(S60+"/host/Program.cs"); PRED=sha(S60+"/own_predicate60.py")
RUNNER=sha(S60+"/run_step60.py"); VERIFIER=sha(S60+"/verify_step60.py")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 60 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 4d27e92b15f1a932bd9c0fc2305a406193eaf0d5.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 60): .pdca/issue-104-105/rv1/step60/.
- Counters (from status): N=60, r=1, n=1/3; contract rv1. Step 59 closed N=59/r=1/n=2/3 @4d27e92b15f1a932bd9c0fc2305a406193eaf0d5 preserved (accepted GC-overlap in the callback-wins variant only — forced Gen2 GC inside overlap, single resume 42/35, rooted handle released exactly once only after trampoline return AND teardown join via deferred release, defect 105-GC-OVERLAP-3/root-release-before-both-attempts-end refuted for n=2 and closed; Step 36 confirmed the reverse outcome without forced GC and Step 35 GC before completion — neither confirms the reverse outcome under forced GC; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 59 writer ses_d454d272cffe5ZBglPmRfVZfKQ idle/manual, no live handles. Step 60 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 19521acf9aadb45aa35f4be5cdda2fdc1c5ed0883c80c184b4e59da5e49fa45e (cmp exit 0, 2888018/2888018; mtimes 2026-12-28 08:53:41 +0500 / 08:53:44 +0500; superseding 7b64a60d pair). Defect history for Step 60: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §5 and logs/first-failed/ (verifier first pass 351/352, sole failure its own first-pass preservation check; snapshot preserved, no verifier fixes needed, candidate unchanged); campaign history preserved (accepted GC-overlap callback-wins Step 59, ownership Step 36, gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 36 pins).
- Form/scope: pdca-incremental campaign, Step 60 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible scenario after confirmed yield: the real CLR continuation and teardown of one Kolt operation overlap, a forced managed GC actually completes inside this interval, and teardown first closes the resume right; the callback is safely rejected and the closed coroutine does not resume (105-GC-TEARDOWN-WINS-1..3): for actual Kolt await the registered CLR continuation and teardown enter one operation protocol with observable overlap of attempts on different OS threads; forced managed GC actually completes inside this overlap; runtime events link yield, Task/token/frame identity, both attempt boundaries and completed GC, distinguishing this from GC-then-callback or teardown-completed-then-callback, without requiring simultaneous internal execution; teardown closes the resume right before the callback, the callback is rejected before access to closed state with no resume, repeated destroy or second terminal outcome and one documented closure outcome; linked ownership-decision, actual callback-delivery, refusal and closure events distinguish safe refusal from absent callback, timeout or retired-state access; frame, rooted handles and data needed for safe callback handling remain valid through each participant last use, acquired resources are released exactly once, ending of both attempts and cleanup are observed before process exit, the lifetime of data needed to reject the callback is kept separate from the destroyed frame lifetime and no resource order is inferred from one teardown signal or transferred automatically from the callback-wins order; the protected path is checked, not freed-memory access; direct CLR-to-native resume and loop affinity are preserved for live operations. Credited only for this scenario: no claim for concurrent ABA, general registry thread safety, arbitrary GC orderings, simultaneous resume/destroy execution, GC-before-close placement, new migration, general GC stress, immediate Task-object collection, measurements/mixed prototype; A-to-B acceptance remains with the Step 29 after-yield scenario. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-TEARDOWN-WINS-1 from 105-P4/105-E2/105-D2; 105-GC-TEARDOWN-WINS-2 from 105-M2/105-P4/105-D2/105-E2; 105-GC-TEARDOWN-WINS-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 36/59: compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b identical); generated @kolt_resume_token still FIRST calls the ownership gate before any token dereference, single cmpxchg claim point and cancel/fault/success branches retained. Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 59 n=2 host by adapt_host60.py) adds only: mode gc-own-teardown, one forced-GC block by loop-owner A after the teardown close win and before destroys, the _ownTeardownReturned flag in the teardown-wins branch, the OWN_CALLBACK_GC_OBSERVED delivery line, and RESULT gc fields. No new .NET API: GC.Collect(2, GCCollectionMode.Forced, true, true)/WaitForPendingFinalizers/CollectionCount/GetTotalMemory/AllocateGcGarbage are reused verbatim from the accepted Step 35/59 hosts (semantics reconfirmed via Context7 before coding; codegraph consulted first for production C# symbols, .pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending; HOST_OWN_BEGIN binds same handle=1/taskId=1/token/child/parent/Task-object with WaitingForActivation, ownershipState=0, liveRoots=1, continuationEnter=0, bridge release/result 0, intendedWinner=teardown; teardown attempt thread ENTERS (OWN_TEARDOWN_ATTEMPT_ENTER, distinct OS tid) before A completes the SAME Task; exactly one actual CLR_CONTINUATION_ENTER on a distinct pool tid (A alive) with antecedentStatus=RanToCompletion and antecedentTaskObjectId equal to the snapshot; OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True on the continuation tid. (3) GC-teardown interval (seed7 exit 0 result=none_closed; seed0 exit 0 result=none_closed): teardown close wins OPEN->TEARDOWN_CLOSED (OWNERSHIP_TEARDOWN_WON seq=1 ret=1 on the teardown tid, OWN_TEARDOWN_CLOSE_RETURNED callbackEnteredSignaled=True ownershipState=2); loop-owner A then observes HOST_GCTEARDOWN_OBSERVED (teardownWonSignaled=True closeRet=1 teardownReturned=0 teardownAlive=True ownershipState=2 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True releaseCount=0 claim=0 resumeCount=0 tokenDone=0 childDone=0 parentDone=0 tokenChildSame=True bridgeRelease=0 bridgeResult=0, same Task/token/child/parent, pairwise distinct OS tids), allocates 8388608 bytes unreachable garbage, reads CollectionCount before the collect, and runs exactly one forced blocking compacting gen2 GC.Collect + WaitForPendingFinalizers: HOST_GCTEARDOWN_COLLECT_RETURNED shows gen2Delta=1 (0->1, matching RESULT gc fields, memory fell) with the same retention snapshot (ownershipState=2, teardownReturned=0, continuationAfter=0, claim=0, frames not done, roots live, bridgeRelease/Result still 0); HOST_GCTEARDOWN_CONFIRMED; only then A destroys/releases exactly once (HOST_OWN_DESTROY_CHILD/PARENT, HOST_OWN_TOKEN_RELEASE first=1 retiredClaimAtTeardown=0, HOST_OWN_HANDLE_RELEASE first=1 liveRoots=0, HOST_OWN_TEARDOWN_COMPLETE ownershipState=2) and releases the callback: OWN_CALLBACK_ATTEMPT_RELEASED teardownCompleteSignaled=True -> OWN_CALLBACK_GC_OBSERVED gcCompleted=1 gcGen2Delta bound on the callback thread before the trampoline -> OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 -> RESUME_TRACE stage=12 -> trampoline_result=-2147483648; teardown attempt returns and joins (HOST_GCTEARDOWN_OUTCOME binds gc fields, teardownJoined=True, closeRet=1, ownershipState=2, destroys=2) BEFORE exit. No acquire/stage1/stage6/probe-after/extraction events; no second outcome (single documented closure outcome result=none_closed). This distinguishes the interval from GC-then-callback (collection after callback-enter and close-win seq=1, strictly before callback delivery/refusal seq=2), teardown-completed-then-callback (teardownReturned=0/alive during both snapshots; attempt return and join only after destroys), GC before the callback entered (continuationEnter=1 and callbackEnteredSignaled=True at close), and two sequential attempts (attempt intervals overlap, bridge seq won1<refused2). (4) Per-resource lifetimes (105-GC-TEARDOWN-WINS-3): frame last dereference is the GC retention snapshots (tokenChildSame/childDone/parentDone) before exactly-once destroys on A; token allocation last dereferenced in the GC snapshots and the retire-snapshot inside tokenRelease, after which only pointer-value bridge queries (ownershipState/retiredClaim) are used; the TEARDOWN_CLOSED control record and retired registry persist by pointer value separately from the freed token/frames (state=2 observed after token release, at teardown complete, after refusal, and in RESULT); the rooted handle is released exactly once by A after its last table uses in the GC snapshots and the refusal path needs no handle callbacks (bridge release/result/cancel counts 0), while the managed Task object remains separately rooted by host statics for identity checks — no order is inferred from the single teardown-complete signal and the callback-wins deferred release order is not transferred (predicate requires TASK_RELEASE_CALLBACK_DEFERRED/HOST_GCOVERLAP_HANDLE_RELEASE absent in gc-teardown traces). (5) Controls earn no gc-teardown-wins credit: retained own-teardown/own-resume Step 36, gc-own-resume Step 59, gc Step 35, late Step 34, sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same library; fastcompleted claim=0; obtain Task-only. (6) Same-executable receipt: own_predicate60.py sha256 __PRED__ accepts gc-own-teardown traces only under mode=gc-own-teardown with the full own-teardown refusal evidence PLUS exactly-once HOST_GCTEARDOWN_OBSERVED/GARBAGE_ALLOCATED/FORCING/COLLECT_RETURNED/CONFIRMED/OUTCOME and OWN_CALLBACK_GC_OBSERVED, a gen2 CollectionCount rise between the two teardown-wins snapshots with retention at both (ownershipState=2, claim=0), and causal order WON < COLLECT_RETURNED < DESTROY < CALLBACK_RELEASED < GC_OBSERVED < REFUSED; own-teardown/gc-own-resume/gc/after traces rejected under gc-own-teardown and gc-own-teardown traces rejected under own-teardown/gc-own-resume (17 accept / 33 reject in logs/regression-own-summary.log sha256 5c135ef0cbf2e9426c561924f32e958d79187942f55464a71a51cc58420132df). (7) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-36/59 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first and only pass exit 0 failures=[] (runner60-stdout.log sha256 6be10dee9008b38c7c1799e5c5d903bdb785a8b061bcb9be50c006f80bbcd768; runner sha256 __RUNNER__); verifier first pass 351/352 — sole failure first-verifier-pass-preserved (snapshot did not exist before that pass), snapshot logs/first-failed/verify-step60-firstpass.log sha256 adbfe3b72a397ae1bae1fbaf338c157969f73da8c90842417be32648f2873efd, no verifier fixes needed and candidate (host/compiler/bridge/IR/logs) unchanged; final verify 352/352 PASS (logs/verify-step60.log sha256 1fbe2932ec10b29fe7c37ed5b54de3a37cb23d92f8d82400d7bc422aa5ac4168; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step60.md — unchanged Step 36/59 protocol, host delta, the GC-inside-teardown-wins-overlap scenario with both snapshots and causal distinctions, per-resource last-use/lifetime evidence, controls/predicate, preserved verifier first pass and explicit non-claims (ABA, general registry thread safety, arbitrary GC orderings, simultaneous resume/destroy, GC-before-close placement, migration, GC stress, immediate Task collection, measurements/mixed).
  - logs/run-gc-own-teardown-seed7.log, logs/run-gc-own-teardown-seed0.log — credited traces (HOST_ACK_RETURN -> HOST_OWN_BEGIN ownershipState=0 intendedWinner=teardown -> OWN_TEARDOWN_ATTEMPT_ENTER distinct tid -> gate completes SAME Task -> CLR_CONTINUATION_ENTER + OWN_CALLBACK_ATTEMPT_ENTER same token/Task object, held before trampoline -> OWNERSHIP_TEARDOWN_WON seq=1 -> HOST_GCTEARDOWN_OBSERVED retention snapshot state=2 claim=0 -> GARBAGE_ALLOCATED/FORCING -> HOST_GCTEARDOWN_COLLECT_RETURNED gen2Delta=1 retention snapshot -> CONFIRMED -> HOST_OWN_DESTROY_CHILD/PARENT -> HOST_OWN_TOKEN_RELEASE/HANDLE_RELEASE -> HOST_OWN_TEARDOWN_COMPLETE -> OWN_CALLBACK_ATTEMPT_RELEASED + OWN_CALLBACK_GC_OBSERVED gcCompleted=1 -> OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 + stage12 -> trampoline INT_MIN -> teardown ATTEMPT_RETURN/joined -> HOST_GCTEARDOWN_OUTCOME -> RESULT mode=gc-own-teardown result=none_closed claim=0 gcCompleted=1).
  - logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log, logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log — retained Step 36 ownership regressions on the same library (no gc-teardown credit).
  - logs/run-gc-own-resume-seed7.log, logs/run-gc-own-resume-seed0.log — retained Step 59 callback-wins GC-overlap regression (no gc-teardown credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 pre-completion GC regression (no credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression (stage10 ordered refusal; no credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression (no credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression (result -987654321, faultKind=2).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression (result 42/35, exactly one extraction).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions (no credit).
  - logs/own-summary.log — all gc-own-teardown/gc-own-resume/own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate60.py — same-executable predicate: gc-own-teardown traces exit 0 only under mode=gc-own-teardown requiring own-teardown refusal evidence plus the exactly-once GC-teardown interval with an observed gen2 rise between retention snapshots and causal order; all cross-mode traces and fastcompleted exit 1 (17 accept / 33 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 351/352 (sole failure its own preservation check); no verifier fixes, candidate unchanged as recorded in observation §5.
  - logs/verify-step60.log — 352/352 PASS; logs/compat-step60.log, logs/task-start-compat-step60.log — backward-compatible PASS.
  - do-report-step60.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER)
text = prefix + "## PLAN Step 60 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
