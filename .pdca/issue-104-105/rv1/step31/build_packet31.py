#!/usr/bin/env python3
"""Assemble Step 31 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step31"
OUT=STEP+"/check-packet-step31-pending-attestation.md"
HEAD="2b7842d99d3b11150af07331fc7fc73db97de8f4"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step31-boundary.md"
PLAN_SHA="bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d470c04f8ffepuYeOQem3eu1zX")
BOUNDARY_PAIR="9e4b27e730ba9b206720d2134fe854d94be33e85de181031ee0329903d0dbfb9"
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
    for rel in ["observation-step31.md","do-report-step31.md","run_step31.py","verify_step31.py","collect_compat31.py","fault_predicate31.py","open_status31.py","scaffold31.py","adapt_host31.py","make_packet31.py","compiler/kolt_fault_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","inspector/Program.cs","inspector/Step31Inspector.csproj"]:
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

- Packet kind: Step 31 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 2b7842d99d3b11150af07331fc7fc73db97de8f4.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 31): .pdca/issue-104-105/rv1/step31/.
- Counters (from status): N=31, r=1, n=1/3; contract rv1. Step 30 closed N=30/r=1/n=1/3 @2b7842d99d3b11150af07331fc7fc73db97de8f4 preserved (accepted three controlled CLR handoff orderings after/before/inline via single synchronized cmpxchg claim, seed+35, DT_TEXTREL confirmed non-blocking; Faulted-Task runs NOT established by accepted materials; step-29 migration acceptance remains limited to successful completion after yield and is NOT transferred to before/inline or fault path; #105 whole NOT accepted, campaign not done); outgoing Step 30 writer ses_d471a5c14ffeq4xmDoQL5NzSd5 idle/manual, no live handles. Step 31 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1303914/1303914). Defect history for Step 31: none (no prior CHECK/fix/recurrence); campaign history preserved (accepted Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 31 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Passing a genuinely Faulted CLR Task across the ABI without a managed exception crossing the C ABI boundary (105-FAULT-1..3): real Task<int> awaited by the generated Kolt coroutine goes pending -> Faulted only after the proven yield acknowledgement; direct CLR continuation -> native C ABI trampoline via opaque token wakes the same frame exactly once after ack with one terminal native fault outcome tied to the controlled fixture exception, no result 42 and no success/cancel confusion; handle/token/frame retained to last use, exactly-once claim/release/destroy, previously scoped retired-token protection; no credit for cancellation, fault at other orderings, migration on the error path, completion/cancellation/release/destroy races, ABA, GC stress, metrics or mixed sync prototype. Retained Task-only, fast path, pending success and handoff paths preserved; on managed await direct trampoline without libuv wakeup, dedicated waiting thread or Kolt scheduler, loop-affine work stays on the loop owner. Full #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-FAULT-1..3, from 105-P1..4/105-E1..2/105-D1..2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_fault_native.py` (successor of accepted Step 30 compiler, preserved) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/fault/Step24 assemblies). (2) Generated protocol: Step-30 single synchronized claim point retained (internal @kolt_token_try_claim_resume, the module only cmpxchg on token+24, also exactly one in lowered IR; both entries retired-check by pointer value before any dereference, seq_cst flag store, fence, claim; deferred stage 4/5, claimed stage 6, refused stage 9, retired stage 10). Step-31 addition is exactly one expressive step in the resume segment: probe_after first, then kolt_clr_task_is_faulted branch BEFORE any result extraction. Success branch extracts/releases/computes seed+value and stores fault_kind=0/fault_code=0 (+72/+76). Fault branch calls kolt_clr_task_fault_code, releases the handle exactly once, stores fault_kind=2, fault_code, result=-987654321 (+16) and never calls kolt_clr_task_result_i32 and never computes seed+value (verified by block inspection of pre-lowering and lowered IR). (3) Host fault ordering on dedicated loop-owner thread A: generated coroutine observes the task pending (single is_completed query completed=False), registers the continuation on the opaque token, probe_before on A, genuinely suspends and returns; host then proves the yield acknowledgement FIRST (kolt_token_ack_yield -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0), pumps 3 loop-dispatched items while Pending, and only then faults the SAME task via fixture FaultPending() (TrySetException InvalidOperationException kolt-step31-fixture-fault; HOST_FAULT_GATE_DONE faultRet=1 taskStatus=Faulted acked=1). The CLR continuation enters on a threadpool worker with antecedentStatus=Faulted for the same handle/taskId/token, calls the native trampoline directly, claims the single resume (origin=1), probe_after in the same frame/token on the continuation thread with A alive; the fault segment maps the stored exception (TASK_FAULT_EXTRACT status=Faulted innerType=System.InvalidOperationException innerMessage=kolt-step31-fixture-fault faultCode=31031) without accessing Task.Result, releases the handle, and the trampoline returns -987654321 normally to the managed continuation (printed after the call). Runs: fault seed7 x2/seed0/seed10 all exit 0 with result=-987654321 faultKind=2 faultCode=31031, resultExtracts=0 bridgeResult=0, exactly one claim/resume/probe pair/fault extract, live reprobe refused stage 9 with the same fault result, destroys/token-release/handle-release exactly once, retired probes of both entries refused INT_MIN with unchanged retired claim snapshot; process exits 0 with empty stderr and no unhandled-exception text (the terminal fault is carried by token/ABI values, not by process termination). (4) Controls earn no fault credit: after-mode success regression on the same executable/library (CompletePending; result seed+35, faultKind=0 faultCode=0, faultExtracts=0, bridgeFaultCode=0, exactly one result extraction); fastcompleted same module result 42 claim=0 with zero fault queries and no probes/registration; obtain Task-only bridges 1/0/0/0/0, pending after return+GC. (5) Same-executable receipt: fault_predicate31.py accepts fault traces under fault (exit 0) and the after trace under after (exit 0), and rejects cross-mode traces plus fastcompleted/obtain controls (exit 1) although the after trace prints result=42 and the fault trace prints faultKind=2 (logs/regression-*.log + regression-fault-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (fault mode) invocations=1/result=-987654321 faultKind=2 faultCode=31031 vs nocall invocations=0 no BRIDGE_ENTER (host MODE differs fault/nocall because entry ABI differs; recorded caveat as in Steps 27-30). (7) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet TrySetException transitions to Faulted, Result on a faulted task throws AggregateException; fault extraction therefore reads Status/Exception only and managed fault callbacks never throw), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-30 artifacts hash-checked unchanged. (9) First runner pass exit 0 failures=[] (no preserved runner failure); first verifier pass 89/91 and second 90/91 were verifier region-extraction defects only (delegate declarations matched instead of method definitions; fault-extract region cut before its method), preserved in logs/first-failed/, candidate unchanged; final verify 91/91 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs and no polling/synchronous wait for resume delivery (single is_completed query; fault path performs no result extraction at all).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 31 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 31 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step31.md — fault protocol (is_faulted branch before any extraction, fault_kind/code token fields, sentinel outcome), ack-before-fault ordering with same-task binding, lifetime/retired ownership, controls, predicate receipt, preserved verifier first passes, limits/non-claims.
  - logs/run-fault-001.log, logs/run-fault-002.log, logs/run-fault-seed0.log, logs/run-fault-seed10.log — fault traces (ack stage11/5 first, fault gate on the same task, continuation antecedentStatus=Faulted, claim origin=1, probe_after, TASK_FAULT_EXTRACT fixture exception -> 31031, trampoline_result=-987654321, reprobe/retired tail).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regression on the same executable/library (result 42/35, faultKind=0, exactly one extraction).
  - logs/fault-summary.log — all fault/after/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/register/token/claim).
  - logs/regression-*.log + logs/regression-fault-summary.log + fault_predicate31.py — same-executable predicate: fault traces exit 0 under fault, after trace exit 0 under after, cross-mode and control traces exit 1.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/faultawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first/second verifier passes (verifier-only region defects; candidate unchanged; first runner pass exit 0).
  - logs/verify-step31.log — 91/91 PASS; logs/compat-step31.log, logs/task-start-compat-step31.log — backward-compatible PASS.
  - do-report-step31.md — DO summary of runs and non-claims.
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
