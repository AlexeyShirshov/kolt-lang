#!/usr/bin/env python3
"""Assemble Step 30 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step30"
OUT=STEP+"/check-packet-step30-pending-attestation.md"
HEAD="23821e10b73408c46caf888862addb9f81aade60"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step30-boundary.md"
PLAN_SHA="3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d471a5c14ffeq4xmDoQL5NzSd5")
BOUNDARY_PAIR="47d5173418c48481e99eef14ebae057f60181f82d9fbd63e6727bae0827b2d06"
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
    for rel in ["observation-step30.md","do-report-step30.md","run_step30.py","verify_step30.py","collect_compat30.py","handoff_predicate30.py","open_status30.py","compiler/kolt_handoff_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-pending/MigrationPendingHost.csproj","host-inline/HandoffInlineHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-inline/Reader.cs","fixture-inline/InteropProbe.csproj","inspector/Program.cs","inspector/Step30Inspector.csproj"]:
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

- Packet kind: Step 30 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 23821e10b73408c46caf888862addb9f81aade60.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 30): .pdca/issue-104-105/rv1/step30/.
- Counters (from status): N=30, r=1, n=1/3; contract rv1. Step 29 closed N=29/r=1/n=1/3 @23821e10b preserved (accepted mandatory A->B migration slice for completion after confirmed yield only, in-coroutine OS TIDs with A alive, 7+35=42 on B, DT_TEXTREL non-blocking; migration proof NOT transferred to early/inline paths; #105 whole NOT accepted, campaign not done); outgoing Step 29 writer ses_d472816d7ffepQvHIakTtVHwiV idle/manual, no live handles. Step 30 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1247407/1247407). Defect history for Step 30: none (no prior CHECK/fix/recurrence); campaign history preserved (incl. step28-pending-loop-dispatch-absent fixed at Step 28 n=2, not reproduced; Step 15 accepted hook boundary, Step 26/27 controls and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 30 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). CLR handoff orderings from actual Kolt source (105-CLR-HANDOFF-1..3): real Task continuation through the native C ABI trampoline with an opaque operation token; outcome published before and after the actual yield acknowledgement in separate controlled runs, in both the same genuinely suspended frame resumes exactly once after the confirmed yield with the correct result, direct path uses no libuv wakeup/dedicated waiting thread/Kolt scheduler/synchronous wait/polling and loop-affine work stays on the loop owner; separately the inline case (Task observed pending when the await branch was selected, continuation publishes the outcome inline inside the still-unreturned registration call, outcome not lost, no re-entry, distinguished from a completed-before-registration fast path and from an another-thread callback between labels); before each resume exactly one side obtains the right through a single synchronized claim point, no re-entry into an active frame, no repeated terminal outcome, no access through a retired token, ownership and exactly-once cleanup defined for the checked orders. Migration proof remains Step 29 only and is NOT transferred to early/inline paths; general atomicity beyond the tested path, completion/cancellation/release/destroy races, failure, cancellation, GC stress, timings and the mixed synchronous prototype are not in scope and not claimed. Completed fast path and Task-only controls kept separate with no handoff credit. Full #105 remains open. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CLR-HANDOFF-1..3, from 105-D1..2, 105-P2..3, 105-D2/105-P4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_handoff_native.py` (successor of accepted Step 29 compiler, preserved) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/inline/Step24 assemblies). (2) Generated claim protocol: one internal @kolt_token_try_claim_resume with the module's only cmpxchg instruction on token+24 (also exactly one in lowered IR); completion entry @kolt_resume_token and ack entry @kolt_token_ack_yield each store their own seq_cst flag (+32 outcome / +36 acked), fence seq_cst, and call the claim function, which loads both flags seq_cst and either defers (stage 4/5, DEFERRED sentinel -2147483647, frame untouched) or claims once (stage 6, origin 1/2, resume_count 1, child+parent resume, result). Both entries check the bridge retired registry by pointer value before any dereference (stage 10, -2147483648). Step-29 in-coroutine probes retained: probe_before last before coro.suspend in the pending branch, probe_after first in the resume segment; absent from obtainTask and from the completed branch. (3) Host orderings on dedicated loop-owner thread A: after — ack first (deferred stage 5, ack_result DEFERRED), 3 loop dispatches while Pending, gate completes, threadpool continuation claims (origin 1), probe_after on distinct B with A alive; before — gate completes before ack, continuation publishes and defers (stage 4 outcome=1 acked=0 claim=0), host observes deferred event, then ack claims and resumes the same suspended frame (origin 2); inline — plain-TCS fixture, host completes the gate inside the still-unreturned registration callback on A (query observed completed=False), ExecuteSynchronously continuation enters inline strictly between bridge register enter/exit on the registration TID, defers (stage 4) before coro.suspend, genuine suspension follows, ack then claims (origin 2). Runs: after seed7 x3/seed0/seed10, before seed7 x2/seed0, inline seed7 x2/seed10 — all exit 0, result seed+35, exactly one claim/resume/probe pair/extract, live reprobe refused stage 9, destroys/token-release/handle-release exactly once, retired probes of both entries refused with unchanged retired claim snapshot. (4) Controls earn no handoff credit: fastcompleted same module result 42 with claim=0/outcome=0/acked=0, no registration/claim/probes (only retired stage 10 after release); obtain Task-only bridges 1/0/0/0/0, pending after return+GC. (5) Same-executable receipt: handoff_predicate30.py accepts after/before/inline traces under their modes (exit 0) and rejects fastcompleted/obtain controls (exit 1) although fastcompleted prints 42 (logs/regression-*.log + regression-handoff-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (after mode) invocations=1/result=42 vs nocall invocations=0/result=42 no BRIDGE_ENTER (host MODE differs after/nocall because entry ABI differs; recorded caveat as in Steps 27-29). (7) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (/dotnet/docs RunContinuationsAsynchronously + ContinueWith TaskScheduler.Default; ExecuteSynchronously inline behavior observed empirically in traces), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-29 artifacts hash-checked unchanged. (9) First runner pass exit 1 (completed-host CompletePending compile guard, runner stage=1/stage=11 marker prefix, predicate bridge-enter line lacking osTid; preserved in logs/first-failed/; host changed only by #if COMPLETED_FIXTURE guards) and first verifier pass 239/240 (verifier internal-section search only; preserved); final runner exit 0 failures=[] and verify 241/241 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs and no polling/synchronous wait for resume delivery (single is_completed query, single Result extraction after completed check; host event waits only observe outcomes after gate/ack).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 30 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 30 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step30.md — claim protocol (single cmpxchg, seq_cst flags, deferred/claimed/refused/retired stages), three controlled orderings with inline distinction argument, lifetime/retired ownership, controls, predicate receipt, preserved first failures, limits/non-claims.
  - logs/run-after-001..003.log, logs/run-after-seed0.log, logs/run-after-seed10.log — after-ack traces (ack deferred stage5, loop while pending, completion claim origin=1).
  - logs/run-before-001.log, logs/run-before-002.log, logs/run-before-seed0.log — before-ack traces (completion deferred stage4 outcome=1/acked=0, ack claim origin=2).
  - logs/run-inline-001.log, logs/run-inline-002.log, logs/run-inline-seed10.log — inline traces (continuation between bridge register enter/exit on registration TID, deferred before suspend, ack claim origin=2).
  - logs/handoff-summary.log — all pending/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/register/token/claim).
  - logs/regression-*.log + logs/regression-handoff-summary.log + handoff_predicate30.py — same-executable predicate: pending traces exit 0 by mode, control traces exit 1.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-inline.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/handoffawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first runner/verifier failures.
  - logs/verify-step30.log — 241/241 PASS; logs/compat-step30.log, logs/task-start-compat-step30.log — backward-compatible PASS.
  - do-report-step30.md — DO summary of runs and non-claims.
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
