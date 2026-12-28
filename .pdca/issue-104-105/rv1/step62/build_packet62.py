#!/usr/bin/env python3
"""Build Step 62 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 61 pending packet (title
adjusted), boundary PLAN Step 62 verbatim, and a Step 62 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S61P=WT+"/.pdca/issue-104-105/rv1/step61/check-packet-step61-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step62-boundary.md"
S62=WT+"/.pdca/issue-104-105/rv1/step62"
OUT=S62+"/check-packet-step62-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="8da2aee1c0a9fc83d2c927c20d268e0af3c33ddd7e32e1afcba672e33d16ac60"
pkt61=open(S61P,encoding="utf-8").read()
marker="## PLAN Step 61 boundary (complete, verbatim)"
assert marker in pkt61
prefix=pkt61.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 61 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 61 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 62 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S62,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step62.md","do-report-step62.md"]:
    add(rel)
for fn in sorted(os.listdir(S62)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault",
          "fixture-completed","fixture-pending","fixture-faultdiag",
          "inspector","samples"]:
    base=os.path.join(S62,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S62))
bdir=os.path.join(S62,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S62,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S62))
lbase=os.path.join(S62,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step62.log":
            add(os.path.relpath(os.path.join(root,f),S62))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S62,rel))}" for rel in pins)
HOST=sha(S62+"/host/Program.cs"); PRED=sha(S62+"/earlyfault_predicate62.py")
RUNNER=sha(S62+"/run_step62.py"); VERIFIER=sha(S62+"/verify_step62.py")
FIX=sha(S62+"/fixture-faultdiag/Reader.cs")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 62 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 62): .pdca/issue-104-105/rv1/step62/.
- Counters (from status): N=62, r=1, n=1/3; contract rv1. Step 61 closed N=61/r=1/n=1/3 @a90f00a8a4f7ec7b0d023e2de2d1dc3baf605841 preserved (accepted async-diagnostic scope only — after confirmed yield the same Task transitioned to Faulted with a throwing Message, protected diagnostic read did not substitute the outcome, native received exactly one fault after one claim/resume, cleanup exactly once, verify 99/99; Step 61 confirmed async Faulted with throwing Message in the after ordering and Step 56 confirmed early publication for successful outcomes but not fault delivery; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 61 writer ses_d452a2c93ffe9Dbs9MXWTw0Nt2 idle/manual, no live handles. Step 62 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 00f8727382a15537a77ee2934f2df4e700948394499a1478b728dfc8c45cf64d (cmp exit 0, 2989218/2989218; mtimes 2026-12-28 09:21:59 +0500 / 09:22:02 +0500; superseding 144912bc pair). Defect history for Step 62: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed*/ (runner first pass exit 1 build-host-completed CS0117, fixed by COMPLETED_FIXTURE guard in host only, snapshot logs/first-failed-runner/; verifier first pass 136/137, sole failure its own first-pass preservation check, snapshot logs/first-failed/, candidate unchanged between verifier passes); campaign history preserved (accepted async-diagnostic Step 61, early-payload Step 56, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31/61 pins).
- Form/scope: pdca-incremental campaign, Step 62 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible async fault in the before ordering: the actual Kolt await suspends on the pending real Task<int> and yields control; after native ramp return but before yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; the CLR continuation of the same Faulted Task publishes fault through the native C ABI trampoline after ramp return but before yield acknowledgement, the outcome is deferred with no premature resume or frame re-entry; after acknowledgement the single synchronized claim leads to exactly one resume of the same frame and one terminal native fault for the original Task; the problematic Message is read under protection (evidence distinguishes a protected caught Message-read failure from an intentional decision not to read it; in the latter case the getter throwing on this path is not claimed), secondary diagnostic error does not substitute the outcome or cross the C ABI; trace deferred → acknowledgement → claim → resume → fault linked to one operation; Task handle, token and frame remain valid through last use, cleanup exactly once with no retired-token use in the checked ordering; qualifications preserved: direct CLR → native path without libuv wakeup for await, synchronous waiting, polling, dedicated waiting thread or Kolt scheduler. Credited only for this scenario: no claim for inline-fault delivery, fault-path migration, other diagnostic accessors, concurrent ABA, or new cleanup guarantees under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-EARLY-FAULT-1 from 105-P1..3/105-D1..2; 105-EARLY-FAULT-2 from 105-P3/105-E2/105-D2; 105-EARLY-FAULT-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Steps 31/61: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Steps 31/61); generated entries, single cmpxchg claim point with outcome/ack flags, fault/success branches and stage4/stage5 deferred traces retained. Fixture `fixture-faultdiag/Reader.cs` sha256 __FIX__ is byte-identical to accepted Step 61 (BadMessageException + FaultPendingBadMessage on the same TCS Task). Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 61 host by adapt_host62.py) adds only: mode faultbefore (gate before ack, deferred observation print, ack-claim expectations origin=2, probe_after on thread A, RESULT early/deferred/continuationResult fields) plus a COMPLETED_FIXTURE guard on the gate call (dev fix, see (10)); protected Message read, plain fault and after paths unchanged. Context7 consulted before coding (/dotnet/runtime: RunContinuationsAsynchronously continuations are scheduled asynchronously, never inline on the completing thread; TrySetException transitions the underlying Task to Faulted); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_YIELD_OBSERVED Pending/outcome=0/acked=0, HOST_FAULTING_GATE_BEFORE_ACK acked=0, same handle/taskId throughout. (3) Early-fault interval (3 faultbefore runs exit 0): the SAME Task faults after ramp return (HOST_FAULT_GATE_DONE_BEFORE_ACK faultRet=1 taskStatus=Faulted acked=0), CLR_CONTINUATION_ENTER antecedentStatus=Faulted same handle/taskId/token on a pool thread (≠A, A alive), stage1→stage4 outcome=1 acked=0 claim=0 resume_count=0 (deferred without resume/re-entry), trampoline_result=DEFERRED, HOST_DEFERRED_OBSERVED_BEFORE_ACK faultExtracts=0 resultExtracts=0 bridgeFaultCode=0 bridgeIsFaulted=0, then HOST_YIELD_ACK→stage11→stage6 claim origin=2→CORO_PROBE_AFTER same frame on A (afterTid=beforeTid=A≠continuation)→TASK_FAULT_QUERY Faulted→DIAG_MESSAGE_GETTER_ATTEMPT exactly once on thread A (getter actually read after ack, not presumed; verifier binds its thread to THREAD_A_ENTER and orders it after HOST_YIELD_ACK/CORO_PROBE_AFTER and before TASK_FAULT_EXTRACT)→TASK_FAULT_EXTRACT caught-threw code 31061→handle release once→stage2/3→HOST_ACK_RETURN ack_result=-987654321→reprobe stage9 refused (same fault, claim/resume_count stay 1)→destroys once→token release 1/0→retired stage10 x2 INT_MIN→RESULT=OK mode=faultbefore result=-987654321 faultKind=2 faultCode=31061 origin=2 loopDispatched=0, stderr empty. This distinguishes before (stage4/origin2) from after (stage5/origin1) and from inline (continuation on pool thread, not inside registration), and a caught Message-read failure from not reading it (in-getter marker present exactly once, after ack). (4) Lifetimes (105-EARLY-FAULT-3): Task rooted until the single generated release after fault extraction (second host probe ret=0/Missing); diagnostic data extracted before release; token valid until release after destroys on loop owner A; destroy child/parent exactly once (repeats guarded); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); all cleanup observed before process exit. (5) Controls earn no early-fault credit: faultdiag after regression on the same library (origin=1, 31061), plain fault (31031, messageDiag=ok), after success 42/35 (faultKind=0), fastcompleted claim=0, obtain Task-only. (6) Same-executable receipt: earlyfault_predicate62.py sha256 __PRED__ accepts faultbefore traces only under mode=faultbefore, faultdiag only under faultdiag, plain fault only under fault, after only under after; all cross-mode (incl. faultbefore↔faultdiag) and control traces rejected (5 accept / 9 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/host binary, call body (faultbefore) invocations=1 result=-987654321 faultKind=2 faultCode=31061 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/61 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first pass exit 1 failures=[build-host-completed, run-fastcompleted-001] (CS0117: unguarded FaultPendingBadMessage call in shared host under COMPLETED_FIXTURE; snapshots logs/first-failed-runner/), fixed by #if COMPLETED_FIXTURE guard only (same form as Step 61 gate; fault-build behavior unchanged), final runner exit 0 failures=[] (runner sha256 __RUNNER__); verifier first pass 136/137 — sole failure first-verifier-pass-preserved (snapshot did not exist before that pass), snapshot logs/first-failed/verify-step62-firstpass.log, no verifier fixes needed and candidate (host/fixture/IR/logs) unchanged between verifier passes; final verify 137/137 PASS (logs/verify-step62.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step62.md — unchanged Step 31/61 protocol, host faultbefore delta, the ramp-return→Faulted→stage4-deferred→ack-claim→getter-after-ack causal chain, per-resource exactly-once cleanup, controls/predicate, preserved dev iterations and explicit non-claims (inline, migration, arbitrary accessors, ABA, forced-GC cleanup, measurements/mixed).
  - logs/run-faultbefore-001.log, logs/run-faultbefore-002.log, logs/run-faultbefore-seed0.log — credited traces (HOST_YIELD_OBSERVED -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted -> CLR_CONTINUATION_ENTER/stage4 deferred -> HOST_DEFERRED_OBSERVED_BEFORE_ACK acked=0 no extraction -> ack stage6 origin=2/probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> HOST_ACK_RETURN fault -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultbefore origin=2).
  - logs/run-faultdiag-*.log — accepted Step 61 after-ordering regressions on the same library (origin=1, no early credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions (31031, messageDiag=ok, no getter attempt; no early credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultbefore/faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + earlyfault_predicate62.py — same-executable predicate receipts (5 accept / 9 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed-runner/ — preserved runner first pass (build-host-completed CS0117 exit 1; fault traces already exit 0); logs/first-failed/ — preserved verifier first pass 136/137 (sole failure its own preservation check); candidate changes between passes recorded in observation §6.
  - logs/verify-step62.log — 137/137 PASS; logs/compat-step62.log, logs/task-start-compat-step62.log — backward-compatible PASS.
  - do-report-step62.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER).replace("__FIX__", FIX)
text = prefix + "## PLAN Step 62 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
