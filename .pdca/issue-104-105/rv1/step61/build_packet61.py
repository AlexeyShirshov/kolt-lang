#!/usr/bin/env python3
"""Build Step 61 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 60 pending packet (title
adjusted), boundary PLAN Step 61 verbatim, and a Step 61 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S60P=WT+"/.pdca/issue-104-105/rv1/step60/check-packet-step60-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step61-boundary.md"
S61=WT+"/.pdca/issue-104-105/rv1/step61"
OUT=S61+"/check-packet-step61-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214"
pkt60=open(S60P,encoding="utf-8").read()
marker="## PLAN Step 60 boundary (complete, verbatim)"
assert marker in pkt60
prefix=pkt60.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 60 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 60 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 61 PENDING primary attestation (NOT a ready receipt)",1)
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
    p=os.path.join(S61,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step61.md","do-report-step61.md"]:
    add(rel)
for fn in sorted(os.listdir(S61)):
    if fn.endswith(".py"):
        add(fn)
for d in ["compiler","bridge","host","host-completed","host-fault",
          "fixture-completed","fixture-pending","fixture-faultdiag",
          "inspector","samples"]:
    base=os.path.join(S61,d)
    for root,dirs,files in os.walk(base):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__")]
        for f in sorted(files):
            add(os.path.relpath(os.path.join(root,f),S61))
bdir=os.path.join(S61,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
sbase=os.path.join(S61,"sensitivity","preserved")
for root,dirs,files in os.walk(sbase):
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S61))
lbase=os.path.join(S61,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log"):
            add(os.path.relpath(os.path.join(root,f),S61))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S61,rel))}" for rel in pins)
HOST=sha(S61+"/host/Program.cs"); PRED=sha(S61+"/diag_predicate61.py")
RUNNER=sha(S61+"/run_step61.py"); VERIFIER=sha(S61+"/verify_step61.py")
FIX=sha(S61+"/fixture-faultdiag/Reader.cs")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 61 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 0581d61c0bc48ada74bfc9733b536a8ae54c5013.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 61): .pdca/issue-104-105/rv1/step61/.
- Counters (from status): N=61, r=1, n=1/3; contract rv1. Step 60 closed N=60/r=1/n=1/3 @0581d61c0bc48ada74bfc9733b536a8ae54c5013 preserved (accepted teardown-wins-under-GC scope only — teardown closed the resume right first, forced GC completed inside the overlap, delivered callback rejected without resume and without a second outcome, cleanup exactly once, verify 352/352; Step 31 confirmed one async yield->Faulted->native fault path and Step 58 protected Message reads on the synchronous boundary only — different evidence, neither confirms async diagnostic-failure delivery; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); outgoing Step 60 writer ses_d45372638ffeua5EXxavpFSQyJ idle/manual, no live handles. Step 61 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 75ab051b25b797e505d23377971f810fb7a838ce8475902d0245ca9542b9dea9 (cmp exit 0, 2938935/2938935; mtimes 2026-12-28 09:07:48 +0500 / 09:07:52 +0500; superseding 6ebfcfb8 pair). Defect history for Step 61: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iteration at n=1 before freeze is recorded in observation §6 and logs/first-failed/ (verifier first pass 98/99, sole failure its own first-pass preservation check; snapshot preserved, no verifier fixes needed, candidate unchanged); campaign history preserved (accepted teardown-wins Step 60, GC-overlap Step 59, sync containment Step 58, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged, hash-checked in runner pins and verifier §1 including Step 31 pins).
- Form/scope: pdca-incremental campaign, Step 61 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible async fault after a confirmed yield: the actual Kolt await suspends on the pending real Task<int>; after the proven yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; the real managed continuation directly calls the native C ABI trampoline with the opaque token, after the single synchronized claim the same generated frame resumes exactly once, and the native caller receives exactly one fault belonging to the original Task with no false success, cancellation or managed unwinding through the ABI; diagnostic extraction is protected and independent of the problematic Message accessor, and the evidence distinguishes a caught Message-read failure on the async path from an intentional decision not to read it; Task handle, token, frame and retained error data remain valid through last use, acquired resources are released exactly once with no repeated resume or retired-token access in this ordering; qualifications preserved: direct path without libuv wakeup, dedicated waiting thread or Kolt scheduler, no synchronous waiting or polling. Credited only for this scenario: no claim for other async orderings, migration on the fault path, arbitrary diagnostic accessors, concurrent ABA, or general cleanup safety under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-ASYNC-DIAG-1 from 105-P1..3/105-E2; 105-ASYNC-DIAG-2 from 105-P3/105-E2/105-D1..2; 105-ASYNC-DIAG-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 31: compiler `compiler/kolt_fault_native.py` sha256 0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0 and bridge `bridge/bridge.c` sha256 e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5 are byte-identical (canonical pre-lowering IR build/migrationawait.ll sha256 5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad identical to Step 31); generated @kolt_resume_token, single cmpxchg claim point and fault/success branches retained. Fixture `fixture-faultdiag/Reader.cs` sha256 __FIX__ adds only InteropProbe.BadMessageException (overridden Message getter prints DIAG_MESSAGE_GETTER_ATTEMPT and throws System.InvalidOperationException "second-exception-from-Message-getter-step61-diag") and FaultPendingBadMessage() on the same TCS Task; ReadAsync declaration/metadata, FaultPending and CompletePending unchanged. Host `host/Program.cs` sha256 __HOST__ (derived from the accepted Step 31 host by adapt_host61.py) adds only: mode faultdiag (gate calls FaultPendingBadMessage), protected Message read in OnFaultCodeCallback (local try/catch: caught-threw -> <message-getter-threw> + second exception identity, code 31061 bound to the original exception type; plain path 31031/messageDiag=ok unchanged), faultdiag expectations and RESULT diag fields. Context7 consulted before coding (TrySetException transitions the underlying Task to Faulted and binds the exception; Exception.Message is virtual and overridden in derived classes); codegraph consulted first for production C# symbols (.pdca prototype outside the production index). (2) Common binding: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending, HOST_FAULTING_GATE taskStatusBefore=WaitingForActivation acked=1, HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted for the SAME handle, CLR_CONTINUATION_ENTER antecedentStatus=Faulted same handle/taskId/token, stage1/stage6 claim origin=1, CORO_PROBE_AFTER same frame/token (A alive, distinct continuation tid). (3) Diagnostic-failure interval (3 faultdiag runs exit 0): TASK_FAULT_QUERY status=Faulted -> DIAG_MESSAGE_GETTER_ATTEMPT exactly once on the continuation thread (getter actually read on the async path, not presumed; verifier binds its thread to CLR_CONTINUATION_ENTER and orders it after CORO_PROBE_AFTER and before TASK_FAULT_EXTRACT) -> TASK_FAULT_EXTRACT status=Faulted innerType=InteropProbe.BadMessageException innerMessage=<message-getter-threw> messageDiag=caught-threw secondType=System.InvalidOperationException secondMessage=second-exception-from-Message-getter-step61-diag faultCode=31061 -> handle release once -> stage2/3 -> trampoline_result=-987654321 (no result extraction, bridgeResult=0, no managed unwinding through the ABI) -> HOST_RESUME_OBSERVED -> reprobe stage9 refused (same fault, claim/resume_count stay 1) -> destroys once -> token release 1/0 -> retired stage10 x2 INT_MIN -> RESULT=OK mode=faultdiag result=-987654321 faultKind=2 faultCode=31061 faultExtracts=1 resultExtracts=0 faultMessageDiag=caught-threw, stderr empty. This distinguishes a caught Message-read failure from an intentional decision not to read it (the in-getter marker is present exactly once) and from substituting the outcome (one fault for the original Task, code bound by type+caught-threw). (4) Lifetimes (105-ASYNC-DIAG-3): Task rooted until the single generated release after fault extraction (second host probe ret=0/Missing); diagnostic data extracted before release; token valid until release after destroys on loop owner A; destroy child/parent exactly once (repeats guarded); retired token refused by the bridge registry without dereference (retiredClaim 1 before/after); all cleanup observed before process exit. (5) Controls earn no diag credit: plain fault regression on the same library (31031, messageDiag=ok, no getter attempt), after success 42/35 (faultKind=0), fastcompleted claim=0, obtain Task-only. (6) Same-executable receipt: diag_predicate61.py sha256 __PRED__ accepts faultdiag traces only under mode=faultdiag with the getter-attempt/caught-threw evidence, fault traces only under fault, after only under after; all cross-mode and control traces rejected (4 accept / 6 reject in logs/regression-fault-summary.log). (7) Body sensitivity: same argv paths/host binary, call body (faultdiag) invocations=1 result=-987654321 faultKind=2 faultCode=31061 vs nocall invocations=0 no bridge read. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-31/59-60 artifacts hash-checked unchanged. (10) Preserved DO dev iteration before freeze: runner first and only pass exit 0 failures=[] (runner sha256 __RUNNER__); verifier first pass 98/99 — sole failure first-verifier-pass-preserved (snapshot did not exist before that pass), snapshot logs/first-failed/verify-step61-firstpass.log, no verifier fixes needed and candidate (host/fixture/IR/logs) unchanged; final verify 99/99 PASS (logs/verify-step61.log; verifier sha256 __VERIFIER__), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step61.md — unchanged Step 31 protocol, fixture/host delta, the ack→Faulted→getter-attempt→caught-threw causal chain, per-resource exactly-once cleanup, controls/predicate, preserved verifier first pass and explicit non-claims (other orderings, migration, arbitrary accessors, ABA, forced-GC cleanup safety, measurements/mixed).
  - logs/run-faultdiag-001.log, logs/run-faultdiag-002.log, logs/run-faultdiag-seed0.log — credited traces (HOST_ACK_RETURN -> HOST_FAULTING_GATE/GATE_DONE same Task Faulted -> CLR_CONTINUATION_ENTER -> claim/probe_after -> TASK_FAULT_QUERY -> DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> reprobe stage9 -> destroys -> token release -> retired stage10 x2 -> RESULT mode=faultdiag faultKind=2 faultCode=31061).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — plain fault regressions on the same library (31031, messageDiag=ok, no getter attempt; no diag credit).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regressions (42/35, faultKind=0).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/fault-summary.log — all faultdiag/faultreg/after/control run rows with exits and RESULT fields.
  - logs/regression-*.log + logs/regression-fault-summary.log + diag_predicate61.py — same-executable predicate receipts (4 accept / 6 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-faultdiag.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass 98/99 (sole failure its own preservation check); no verifier fixes, candidate unchanged as recorded in observation §6.
  - logs/verify-step61.log — 99/99 PASS; logs/compat-step61.log, logs/task-start-compat-step61.log — backward-compatible PASS.
  - do-report-step61.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__PRED__", PRED).replace("__RUNNER__", RUNNER).replace("__VERIFIER__", VERIFIER).replace("__FIX__", FIX)
text = prefix + "## PLAN Step 61 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
