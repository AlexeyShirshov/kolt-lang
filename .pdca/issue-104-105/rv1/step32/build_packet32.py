#!/usr/bin/env python3
"""Assemble Step 32 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step32"
OUT=STEP+"/check-packet-step32-pending-attestation.md"
HEAD="531a2aa4e2dee710e9e758b7106fb40aabcd8e94"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step32-boundary.md"
PLAN_SHA="df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46fd8b54ffeaTfnY80z6zRxF6")
BOUNDARY_PAIR="796a7a7889f764c405bd508b13f9543c3dc6492edb573e4e3c60e402c124978d"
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
    for rel in ["observation-step32.md","do-report-step32.md","run_step32.py","verify_step32.py","collect_compat32.py","cancel_predicate32.py","open_status32.py","scaffold32.py","adapt_runner32.py","adapt_verify32.py","fix_adapt32.py","make_packet32.py","compiler/kolt_cancel_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","inspector/Program.cs","inspector/Step32Inspector.csproj"]:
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

- Packet kind: Step 32 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 531a2aa4e2dee710e9e758b7106fb40aabcd8e94.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 32): .pdca/issue-104-105/rv1/step32/.
- Counters (from status): N=32, r=1, n=1/3; contract rv1. Step 31 closed N=31/r=1/n=1/3 @531a2aa4e2dee710e9e758b7106fb40aabcd8e94 preserved (accepted only the ack->fault ordering: same Task Pending->Faulted after proven yield acknowledgement, one terminal native fault code 31031 bound to the fixture InvalidOperationException, no Task.Result access and no managed exception through the C ABI, DT_TEXTREL confirmed non-blocking; cancellation of the same awaited Task NOT verified by accepted materials, single release/retired-token refusal on Step 31 do not prove concurrent-access or ABA safety; #105 whole NOT accepted, campaign not done); outgoing Step 31 writer ses_d470c04f8ffepuYeOQem3eu1zX idle/manual, no live handles. Step 32 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1357656/1357656). Defect history for Step 32: none (no prior CHECK/fix/recurrence); campaign history preserved (accepted Step 31 fault path, Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 32 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Passing a genuinely Canceled CLR Task across the ABI without a managed exception crossing the C ABI boundary (105-CANCEL-1..3): real Task<int> awaited by the generated Kolt coroutine goes pending -> terminal Canceled only after the proven yield acknowledgement (a cancellation request alone is insufficient); direct CLR continuation -> native C ABI trampoline via opaque token wakes the same frame exactly once after ack with one terminal canceled outcome distinct from fault and success, no false integer result; handle/token/frame retained to last use, the cancellation request itself releases nothing, exactly-once claim/release/destroy, previously scoped retired-token protection; no credit for migration on cancellation, cancel at other orderings, completion/cancellation/release/destroy races, late teardown, ABA, GC stress, metrics or mixed sync prototype. Retained Task-only, fast path, pending success, handoff and fault paths preserved; on managed await direct trampoline without libuv wakeup, dedicated waiting thread or Kolt scheduler, loop-affine work stays on the loop owner. Full #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CANCEL-1..3, from 105-P1..4/105-E1..2/105-D1..2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_cancel_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 (successor of accepted Step 31 compiler, preserved hash-checked) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/fault/cancel/Step24 assemblies). (2) Generated protocol: Step-30 single synchronized claim point retained (internal @kolt_token_try_claim_resume, the module only cmpxchg on token+24, also exactly one in lowered IR; both entries retired-check by pointer value before any dereference, seq_cst flag store, fence, claim; deferred stage 4/5, claimed stage 6, refused stage 9, retired stage 10), Step-31 fault branch retained, Step-32 addition is exactly one expressive step in the resume segment: probe_after first, then kolt_clr_task_is_canceled branch BEFORE the faulted query and BEFORE any result extraction. Success branch extracts/releases/computes seed+value storing outcome_kind=0/outcome_code=0/cancel_flag=0 (+72/+76/+80). Fault branch calls kolt_clr_task_fault_code, releases once, stores outcome_kind=2/outcome_code/fault result -987654321. Cancel branch calls kolt_clr_task_cancel_code, releases the handle exactly once, stores outcome_kind=3, outcome_code, cancel_flag=1 (+80), result=-987654322 (+16) and never calls kolt_clr_task_result_i32/fault_code and never computes seed+value (block-verified in pre-lowering and lowered IR). (3) Host cancel ordering on dedicated loop-owner thread A: generated coroutine observes the task pending (single is_completed query completed=False), registers the continuation on the opaque token, probe_before on A, genuinely suspends and returns; host then proves the yield acknowledgement FIRST (kolt_token_ack_yield -> stage11/stage5 deferred -> HOST_ACK_RETURN acked=1 outcome=0 claim=0), pumps 3 loop-dispatched items while Pending with bridgeRelease=0, prints HOST_CANCEL_REQUESTING taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0, and only then requests cancellation of the SAME task via fixture RequestCancelPending() (CancellationTokenSource.Cancel(); the fixture token callback synchronously transitions the same TCS via TrySetCanceled(token); the method returns 1 only when the same task is observed IsCanceled; HOST_CANCEL_REQUEST_RETURNED cancelRet=1 taskStatus=Canceled acked=1). The CLR continuation enters on a threadpool worker with antecedentStatus=Canceled for the same handle/taskId/token, calls the native trampoline directly, claims the single resume (origin=1), probe_after in the same frame/token on the continuation thread with A alive; the cancel segment maps the terminal Canceled state (TASK_CANCEL_QUERY/TASK_CANCEL_EXTRACT status=Canceled isCanceled=True cancelCode=32031) without accessing Task.Result/.Exception, then releases the handle (first and only release strictly after the extract), and the trampoline returns -987654322 normally to the managed continuation. Runs: cancel seed7 x2/seed0/seed10 all exit 0 with result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelExtracts=1, resultExtracts=0 faultExtracts=0 bridgeResult=0 bridgeIsFaulted=0, exactly one claim/resume/probe pair/cancel extract, live reprobe refused stage 9 with the same canceled result, destroys/token-release/handle-release exactly once, retired probes of both entries refused INT_MIN with unchanged retired claim snapshot; process exits 0 with empty stderr and no unhandled-exception text. (4) Controls earn no cancel credit: fault regression on the same library via FaultHost (result -987654321 faultKind=2 faultCode=31031 outcomeKind=2 cancelFlag=0, cancel query negative bridgeIsCanceled=1 bridgeCancelCode=0); after-mode success regression on the same cancel executable (CompletePending; result seed+35 outcomeKind=0 cancelFlag=0, exactly one result extraction); fastcompleted same module result 42 claim=0 with zero fault/cancel queries and no probes/registration; obtain Task-only bridges 1/0/0/0/0/0, pending after return+GC. (5) Same-executable receipt: cancel_predicate32.py accepts cancel traces under cancel (exit 0), the faultreg trace under fault (exit 0) and the after trace under after (exit 0), and rejects cross-mode traces plus fastcompleted/obtain controls (exit 1) although the three traces print result=-987654322/outcomeKind=3, result=-987654321/faultKind=2 and result=42 (logs/regression-*.log + regression-cancel-summary.log). (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1/result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER (host MODE differs cancel/nocall because entry ABI differs; recorded caveat as in Steps 27-31). (7) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet TrySetCanceled(CancellationToken) transitions to Canceled, token callbacks run synchronously inside Cancel(), IsCanceled/Status report terminal canceled; cancel extraction therefore reads Status/IsCanceled only and managed cancel callbacks never throw), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-31 artifacts hash-checked unchanged. (9) First runner pass exit 0 failures=[] (no preserved runner failure); first verifier pass 131/132 failed only its own first-pass-preservation check (snapshot not yet copied; candidate unchanged), preserved in logs/first-failed/; final verify 132/132 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs and no polling/synchronous wait for resume delivery (single is_completed query; cancel path performs no result extraction at all, and no release before the cancel extract).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 32 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 32 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step32.md — cancel protocol (is_canceled branch before fault/result, outcome_kind/code/cancel_flag token fields, sentinel outcome), ack-before-cancel ordering with request-vs-terminal-Canceled binding, retention-before-release lifetime, controls, predicate receipt, preserved first verifier pass, limits/non-claims.
  - logs/run-cancel-001.log, logs/run-cancel-002.log, logs/run-cancel-seed0.log, logs/run-cancel-seed10.log — cancel traces (ack stage11/5 first, HOST_CANCEL_REQUESTING with bridgeReleaseBefore=0, HOST_CANCEL_REQUEST_RETURNED taskStatus=Canceled, continuation antecedentStatus=Canceled, claim origin=1, probe_after, TASK_CANCEL_EXTRACT -> 32031, single release after extract, trampoline_result=-987654322, reprobe/retired tail).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction).
  - logs/cancel-summary.log — all cancel/faultreg/after/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-cancel-summary.log + cancel_predicate32.py — same-executable predicate: cancel traces exit 0 under cancel, faultreg under fault, after under after, cross-mode and control traces exit 1.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/cancelawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first verifier pass (131/132, preservation-check only; candidate unchanged; first runner pass exit 0).
  - logs/verify-step32.log — 132/132 PASS; logs/compat-step32.log, logs/task-start-compat-step32.log — backward-compatible PASS.
  - do-report-step32.md — DO summary of runs and non-claims.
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
