#!/usr/bin/env python3
"""Assemble Step 34 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step34"
OUT=STEP+"/check-packet-step34-pending-attestation.md"
HEAD="3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step34-boundary.md"
PLAN_SHA="0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46dfd095ffe26J4B2Nvd75Jl5")
BOUNDARY_PAIR="39782d5101d9bd6806e82a073754e7cfaef93a38b3ba63e129da3d532817dd3e"
CODER_HEADINGS=[
 "## Existing-test compatibility",
 "### Code evidence requirements",
 "### Semantic probes",
 "### Coverage evidence lifecycle",
 "### Build and test command forms",
 "### Test run safety (every phase — DO and CHECK)",
 "### Security boundaries",
]
DOTNET_HEADINGS=[
 "## .NET toolchain and commands",
 "### Semantic tooling for C# symbols",
 "### Tests are judged on the applicable complete scope",
 "### Coverage comparison and report reuse",
 "### Freeze order and line endings",
 "### Integration lane",
 "### Test host safety (DO and CHECK)",
]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(path, heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#"))
    start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading:
            start=i; break
    if start is None: raise AssertionError(f"heading not found {heading} in {path}")
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#"):
            l2=len(ln)-len(ln.lstrip("#"))
            if l2<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    pins=[]
    for rel in ["observation-step34.md","do-report-step34.md","run_step34.py","verify_step34.py","collect_compat34.py","late_predicate34.py","open_status34.py","scaffold34.py","adapt_runner34.py","adapt_verify34.py","adapt_host34.py","adapt_predicate34.py","make_packet34.py","compiler/kolt_late_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","host-race/RaceHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","fixture-race/Reader.cs","fixture-race/InteropProbe.csproj","inspector/Program.cs","inspector/Step34Inspector.csproj"]:
        pins.append(rel)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            if fn.startswith("native-") or fn.startswith("host-"): continue
            pins.append(f"{sub}/{fn}")
    for name in ("call","nocall"):
        d=os.path.join(STEP,"sensitivity","preserved",name)
        for fn in sorted(os.listdir(d)):
            pins.append(f"sensitivity/preserved/{name}/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        for fn in sorted(filenames):
            p=os.path.join(root,fn)
            pins.append(os.path.relpath(p,STEP))
    files={}
    for n in pins:
        p=os.path.join(STEP,n)
        if not os.path.exists(p): errs.append(f"missing {n}")
        else: files[n]=sha(p)
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    brief = """mode: candidate

- Packet kind: Step 34 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 34): .pdca/issue-104-105/rv1/step34/.
- Counters (from status): N=34, r=1, n=1/3; contract rv1. Step 33 closed N=33/r=1/n=1/3 @3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b preserved (accepted only overlapping success/cancellation attempt intervals after proven yield with exactly one winner per run, simultaneous internal TCS CAS explicitly NOT claimed, exactly one claim/resume/terminal outcome per run, DT_TEXTREL confirmed non-blocking; cleanup ran after trampoline return and a late callback after teardown was NOT verified; single claim and sequential retired-token probes do not prove concurrent safety; #105 whole NOT accepted, campaign not done); outgoing Step 33 writer ses_d46ee7ff7ffe4r0hJJZfKEW3m2 idle/manual, no live handles. Step 34 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1475109/1475109). Defect history for Step 34: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/dev-failed-runner1/ + logs/dev-failed-runner2/ (host compile typo; regression instrumentation stdout/status races) with candidate compiler/bridge/IR unchanged by their fixes; campaign history preserved (accepted race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 34 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One controlled ordered late-callback sequence (105-LATE-CALLBACK-1..3): a generated Kolt coroutine registers a continuation on a real pending CLR Task and control is confirmed yielded; teardown destroys the frame and releases operation state while the Task is still pending (callback-needed data lifetime separated as documented); only then does the same CLR Task terminally complete and actually invoke the earlier registered continuation; the late notification is safely refused before any access to destroyed frame/state with no resume claim, no second terminal outcome and no repeat destroy, bound by identity-identifying direct observation of the actual continuation delivery (not a manual trampoline probe, not mere absence of callback); still-live operations keep the accepted direct CLR-to-native path; one terminal outcome in the tested scenario with acquired frame/handles freed exactly once after last use. This step verifies a callback after teardown, not their concurrent execution: races with release/destroy, ABA, forced GC, concurrent completions, timings and mixed synchronous prototype are not claimed or credited. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-LATE-CALLBACK-1 from 105-P1..2/105-P4; 105-LATE-CALLBACK-2 from 105-P4/105-D2/105-E2; 105-LATE-CALLBACK-3 from 105-P3..4/105-E2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_late_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 is byte-identical to the accepted Step 32/33 compiler (hash-checked unchanged); bridge sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 unchanged; generated @kolt_resume_token checks the bridge retired registry by pointer value BEFORE any getelementptr/load of the token and its retired branch only traces stage 10 and returns INT_MIN (verifier IR checks). Step 34 delta is the host mode=late teardown-before-completion lifecycle only (host sha256 3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421, derived by adapt_host34.py from pristine Step 33 host). (2) Teardown protocol on loop-owner A after proven yield (single is_completed completed=False, registration once, probe_before, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending): HOST_LATE_TEARDOWN_BEGIN proves WaitingForActivation/acked=1/claim=0/resumeCount=0/bridgeReleaseBefore=0/continuationEnter=0 for the same handle=1/taskId=1/token/child and snapshot Task object; HOST_LATE_DESTROY_CHILD/PARENT destroy each suspended frame exactly once while still WaitingForActivation; token release exactly once (bridge retire-snapshot into its separate static registry, then free of the 88-byte token); adapter handle release exactly once (liveRoots=0); HOST_LATE_TEARDOWN_COMPLETE with retiredClaim=0 and continuationEnter=0 still proves nothing completed before teardown finished; only then HOST_LATE_COMPLETING_GATE + CompletePending(35). After token release the host never dereferences token/child/parent (verifier host-segment check); callback-needed data lives separately: bridge retired registry records (pointer value + claim snapshot) and the managed continuation closure (captured handle/taskId/token values plus the antecedent Task object delivered at invocation), both outliving the freed native token/frames in this ordered scenario; no new token is created between release and callback (bridgeTokenCreate stays 1), so no address reuse intervenes (ABA not claimed). (3) Actual late delivery and refusal: exactly one CLR_CONTINUATION_ENTER on a pool thread (distinct from A, A alive) with the same handle/taskId/token and antecedentStatus=RanToCompletion; CLR_CONTINUATION_IDENTITY binds the antecedent Task object (t.Id equal to the teardown snapshot, ReferenceEquals True); exactly one RESUME_TRACE stage=10 entry=resume_token for the same token; trampoline result -2147483648 observed by the continuation itself (CLR_CONTINUATION_AFTER_TRAMPOLINE + CLR_CONTINUATION_RETIRED) and signaled to the host (HOST_LATE_OUTCOME_WAIT); no stage1/6/9, no CORO_PROBE_AFTER, no TASK_RESULT/FAULT/CANCEL_EXTRACT, bridge result/release/fault/cancel counters stay 0 after registration, retired claim snapshot stays 0 before and after the callback, destroys stay 2, second token/handle releases return 0 — i.e. no resume granted, no second terminal outcome, no repeat destroy/release, distinguished positively from a manual probe (no HOST_TRAMPOLINE_REPROBE/HOST_RETIRED_PROBE in late traces) and from mere absence of callback (the registered continuation demonstrably entered). Runs: late seed7/seed0 exit 0 stderr empty, RESULT=OK mode=late result=none_retired claim=0. (4) Controls earn no late credit: sequential Step 32 cancel regression on the same library (mode=cancel); retained Step 31 fault regression (-987654321 kind2/31031, cancel query negative); after-mode success regression on the same cancel executable (42/35 outcomeKind=0, live operations keep the direct CLR-to-native path); retained Step 33 race-success/race-cancel on fixture-race; fastcompleted result 42 claim=0 zero fault/cancel queries; obtain Task-only bridges 1/0/0/0/0/0. (5) Same-executable receipt: late_predicate34.py accepts late traces only under mode=late (requiring teardown-before-completion indices, single identity-bound CLR delivery, exactly one stage10, zero claim/resume/extract/manual-probe markers) and sequential/race traces only under their own modes, rejecting cross-mode traces and the fastcompleted control (7 accept / 8 reject in logs/regression-late-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (7) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (a continuation registered on a pending task is not scheduled until the antecedent completes; with RunContinuationsAsynchronously continuations are queued asynchronously — observed on a pool thread), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-33 artifacts hash-checked unchanged. (9) Preserved DO dev failures before freeze (candidate compiler/bridge/IR unchanged by their fixes): runner attempt 1 host CS0103 compile typo (logs/dev-failed-runner1/, exit 1); runner attempt 2 inherited regression-instrumentation races — gate-done stdout print on A vs pool ENTER print ordering and race HOST_RACE_JOINED Table status vs continuation handle release (logs/dev-failed-runner2/) — fixed instrumentation-only in the Step 34 host/predicate/runner/verifier copies by ordering on the causal request-before-call markers (done prints remain field-checked) and reading race terminal status via the identical fixture Task object; final runner exit 0 failures=[]; first verifier pass 201/202 failed only its own first-pass-preservation check (snapshot not yet copied; candidate unchanged), preserved in logs/first-failed/; final verify 202/202 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Late callback itself releases/destroys nothing a second time; its only native effect is the pointer-value retired refusal.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 34 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 34 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step34.md — teardown protocol and separated callback-data lifetimes, yield->teardown->completion->actual-continuation ordering, stage10 refusal before dereference, exactly-once accounting, controls, predicate receipt, preserved dev failures (runner1 compile typo; runner2 instrumentation races) and first verifier pass, limits/non-claims.
  - logs/run-late-seed7.log, logs/run-late-seed0.log — credited late traces (HOST_LATE_TEARDOWN_BEGIN WaitingForActivation claim=0 -> DESTROY_CHILD/PARENT x1 each -> TOKEN_RELEASE/HANDLE_RELEASE x1 -> TEARDOWN_COMPLETE continuationEnter=0 -> COMPLETING_GATE -> same-Task RanToCompletion -> CLR_CONTINUATION_ENTER/IDENTITY same handle/taskId/token/Task object -> stage10 resume_token -> trampoline_result=-2147483648 -> retired claim 0/0, destroys=2, RESULT mode=late result=none_retired claim=0).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (live direct path; no late credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no late credit).
  - logs/late-summary.log — all late/sequential/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-late-summary.log + late_predicate34.py — same-executable predicate: late traces exit 0 only under mode=late requiring teardown indices + identity-bound single CLR delivery + exactly one stage10 + zero claim/resume/extract/manual-probe markers; sequential/race traces only under their modes; cross-mode traces and fastcompleted exit 1 (7 accept / 8 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/lateawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/dev-failed-runner1/, logs/dev-failed-runner2/ — preserved pre-freeze DO dev failures (host compile typo; regression instrumentation races) with instrumentation-only fixes; logs/first-failed/ — preserved first verifier pass (201/202, preservation-check only; candidate unchanged).
  - logs/verify-step34.log — 202/202 PASS; logs/compat-step34.log, logs/task-start-compat-step34.log — backward-compatible PASS.
  - do-report-step34.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    for n,d in files.items(): assert d in text, n
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
