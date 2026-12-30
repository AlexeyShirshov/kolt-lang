#!/usr/bin/env python3
"""Assemble Step 28 CORRECTIVE (fix 1, n=2) PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
OUT=STEP+"/check-packet-step28-pending-attestation.md"
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step28-boundary.md"
PLAN_SHA="15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d4745dc82ffepUc9HpVyMiTQq8")
BOUNDARY_PAIR="9ba9e49f63781e64e1108588f5efccb8596f823f28eebe681b4b9be7a155c008"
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
    for rel in ["observation-step28.md","do-report-step28.md","run_step28.py","verify_step28.py","collect_compat28.py","open_status28.py","make_compiler28.py","make_runner28.py","make_verify28.py","make_packet28.py","probe_opt28.py","smoke28.py","compiler/kolt_pending_native.py","bridge/bridge.c","host/Program.cs","host-completed/PendingCompletedHost.csproj","host-pending/PendingPendingHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","inspector/Program.cs","inspector/Step28Inspector.csproj","check-report-step28-r1.md","check-report-step28-recheck.md","step28-pending-loop-dispatch-round1.md","corrective_start28.py","round1_status28.py","copy_checkpoint_round1_28.py","make_packet28c.py","build_packet28c.py","sensitivity/preserved/red-old-host/Program.cs","sensitivity/preserved/red-old-host/RedOldHost.csproj","logs/first-corrective-failed/run-red-old-001.log"]:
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
    for fn in sorted(os.listdir(os.path.join(STEP,"logs"))):
        p=os.path.join(STEP,"logs",fn)
        if os.path.isfile(p): pins.append(f"logs/{fn}")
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
    parts=[]
    parts.append("# CHECK packet — Step 28 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 28 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 28 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 28): .pdca/issue-104-105/rv1/step28/.
- Counters (from status): N=28, r=1, n=1/3; contract rv1. Step 27 closed N=27/r=1/n=1/3 @{HEAD} preserved (fast-path slice only accepted, static capability judged separately, pending explicitly refused not suspended in that artifact, #105 whole NOT accepted, campaign not done); outgoing Step 27 writer ses_d47576f4cffeF5IoT97Waa0QDs idle/manual, no live handles. Step 28 opened by fresh sole writer {SES} against primary-attested boundary pair sha256 {BOUNDARY_PAIR} (cmp exit 0, 1111586/1111586). Defect history for Step 28: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 28 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE successful pending await from actual Kolt source (105-PENDING-1..4): generated native coroutine awaits a real pending Task<int> from Reader.ReadAsync(), registers a continuation, genuinely suspends and returns control to the loop without synchronous wait or polling, completion held until confirmed yield and observable loop progress while the Task is still pending; CORRECTIVE (fix 1 at n=2 for defect step28-pending-loop-dispatch-absent): after the confirmed yield and before the gate opens, the loop-owner thread pumps a queue of three real work items unrelated to resume delivery (library bytes/text reads with checksums and an in-memory payload checksum), each traced LOOP_DISPATCH_EXECUTED with taskState=Pending on the owner thread — this dispatch never delivers the resume, which still arrives only via the CLR continuation calling the native trampoline after gate completion; managed Task continuation calls a native C ABI trampoline with an opaque operation token directly, the same generated coroutine resumes exactly once after yield acknowledgement without libuv wakeup, dedicated waiting thread or Kolt scheduler (existing CLR worker allowed; loop-affine operations stay on the loop-owner thread); the continuation of the same frame uses the pre-suspension seed=7 value and the actual Task result 35, the native caller receives one terminal result 42; the Task is held by an opaque rooted handle and frame/token stay valid to last use, resources released exactly once with no concurrent resume/destroy. Mandatory A→B migration NOT credited in this step (separate OS-TID proof even though a run may switch thread), early/inline completion, races, failures, cancellation, GC behaviour and measurements not claimed. All remaining 105-T/P/M/E/D/S NOT credited; no pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement, no Step-15 native-hook substitution. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-PENDING-1..4, from 105-T, 105-P1..4, 105-D1, part 105-D2, 105-E1, 105-E2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_pending_native.py` general parser/emitter for the documented multi-function subset plus pending lowering; a Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration (inspector over completed, pending and preserved Step 24 dlls: resolved Task`1/System.Threading.Tasks/I4 identity equal in all three; completed raw blob byte-identical to Step 24, pending differs only in the assembly-local coded TypeRef row byte 14 vs 15). (2) Suspension capability source-derived as in Step 27 (readValue direct, caller propagated, obtainTask none; 'suspend fun' rejected). (3) Generated IR: readValue/caller are real LLVM coroutine ramps (coro.id/alloc/begin/save/suspend/done, coroutine.presplit); child pending branch = read_async -> single is_completed query -> register_continuation(handle, token) -> coro.suspend -> return frame; completed branch = Step-27 fast path; resume segment = result_i32 -> release -> add seed,result -> store token result; parent ramp suspends when child not done and on resume republishes result+done; exported C-ABI trampoline @kolt_resume_token claims the token exactly once (stage traces 1/2/3, refused 9), coro.resume(child) then coro.resume(parent), returns token result; legacy-PM lowering (new-PM names unknown in LLVM 14, probe preserved) + verify pre/post + llc + link exit 0; lowered IR has outlined .resume/.destroy/.cleanup for both frames and seed spilled to child-frame slot 4, reloaded in resume. (4) Five pending-fixture runs (seed 7 x3, seed 0, seed 10): task created inside the generated call already pending completed=False/status=WaitingForActivation/sameAsLast=True; single query; CONTINUATION_REGISTERED with antecedentCompleted=False; HOST_AFTER_YIELD_RETURN with parentDone=0 and childDone=0 (genuine suspension); HOST_YIELD_ACK then 3 LOOP_PROGRESS iterations each taskState=Pending/tokenDone=0/claim=0/continuationEnter=0 on the loop-owner thread; only then Reader.CompletePending(35) — in the corrective candidate the interval between HOST_YIELD_ACK and the gate additionally contains three LOOP_DISPATCH_EXECUTED events (items lib-bytes/lib-text/payload-checksum, results recomputed by the verifier from the actual library artifact) executed by the owner-thread pump before the gate; the comparable RED run of the preserved original host source against the same library exits 0 with result 42 but zero dispatch events (logs/run-red-old-001.log), and the first red attempt with an apphost-only copy failed exit 154 and is preserved (logs/first-corrective-failed/); CLR continuation (existing CLR worker, thread recorded) directly calls kolt_resume_token(token): RESUME_TRACE stage 1 -> TASK_RESULT_EXTRACT result=35 same handle/taskId (completed_before check) -> release -> stage 2 result=42 -> stage 3 done=1 -> CLR_CONTINUATION_AFTER_TRAMPOLINE result=42; tokenResult=42=seed+35 (35/45 for seed 0/10), claim=1, continuationEnter=1; bridge counts read/isCompleted/result/release/register=1/1/1/1/1 (single status query, no polling, no sync wait); trampoline reprobe stage=9 refused with claim still 1 and no repeated result/release bridge calls (no re-entry). Loop-affine ack/progress/gate/destroys/token-release stay on the loop-owner OS thread in every run; continuation thread is recorded only and mandatory A→B migration is NOT claimed or credited. (5) Lifetime: strong GCHandle Normal roots the task through registration and suspend to extraction in the resume segment; generated release exactly once there (host probe second_ret=0, Missing); both frames destroyed exactly once by the host on the loop thread after observed done and after the continuation completed (repeats guarded, no concurrent resume/destroy in any trace); token released exactly once by the bridge (1 then 0); frame/token valid to last use. (6) Fastcompleted control on the same module (completed fixture): done immediately, bridgeRegister=0, claim=0, no continuation/trampoline traces, result 42, destroys/token-release exactly once. (7) Obtain control in the same module (pending fixture): bridges 1/0/0/0/0 with tokenCreate=0, handle to still-pending task, state Pending after return and after forced GC. (8) Same-path sensitivity: identical argv/paths/bridge and same pending-host binary, only the readValue body differs — call body full pending route invocations=1/result=42 vs const body invocations=0/result=42 with no BRIDGE_ENTER, no coro in IR, capability all-false (host MODE differs pending/nocall because the caller ABI differs; recorded caveat, execution conclusions rest on main traces + lowered IR). (9) Integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26/27 artifacts hash-checked unchanged. (10) Ten negative/binding probes exit 1 unsupported with no output (incl. two-awaits and suspending-call subset rejections, missing/tampered descriptor). (11) Verify 124/124 PASS (first pass 122/124 preserved, verifier-only defects, candidate unchanged; probe-opt/smoke/first-runner failures preserved); compat + task-start PASS backward-compatible; host/bridge contain exactly one ContinueWith registration (ExecuteSynchronously + TaskScheduler.Default), a direct kolt_resume_token call, and no GetAwaiter/Wait-on-task/Thread.Sleep/Task.Delay/polling constructs (single .Result read after completed check; the one ManualResetEventSlim wait is host outcome observation after gate completion, not resume delivery; corrective loop dispatch likewise never delivers resume — it is unrelated queued work pumped by the owner thread before the gate).
- Corrective comparable red/green (fix 1): RED = original-candidate host rebuilt by the runner from the preserved byte-identical source `sensitivity/preserved/red-old-host/Program.cs` sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e against the same `libpendingawait.so` (unchanged, sha256 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e): exit 0, RESULT=OK result=42, LOOP_PROGRESS present, LOOP_DISPATCH_EXECUTED absent. GREEN = corrected host (Program.cs sha256 ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118): five pending runs exit 0, each with exactly three LOOP_DISPATCH_EXECUTED (lib-bytes length/checksum, lib-text lines, payload weighted checksum — all recomputed by the verifier from the actual artifacts) on the loop-owner thread/osTid between HOST_YIELD_ACK and HOST_COMPLETING_GATE while taskState=Pending, loopDispatched=3 in RESULT. Prior CHECK r1 (`check-report-step28-r1.md` sha256 0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f, 105-PENDING-1 unverified) and recheck (`check-report-step28-recheck.md` sha256 67f7952681c3045b2b18a5c5942d232121456d171337931babe881803410ebf2, 105-PENDING-1 unmet, defect confirmed) and the round-1 investigation (`step28-pending-loop-dispatch-round1.md` sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37) are pinned in the file list for the recheck judge; verifier now 134/134 PASS (logs/verify-step28.log sha256 068124312f9e426290c78faa807dcd737a5ca0ac929bff55b9dbf73b07558eb0).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - check-report-step28-r1.md, check-report-step28-recheck.md, step28-pending-loop-dispatch-round1.md — prior CHECK verdicts (unverified → unmet defect step28-pending-loop-dispatch-absent) and the evidence-only round-1 investigation that located the absent dispatch in the frozen host window.
  - logs/run-red-old-001.log + logs/build-red-old-host.log, sensitivity/preserved/red-old-host/ (Program.cs, RedOldHost.csproj, out/) — comparable RED from the preserved original host source against the same library (no dispatch); logs/first-corrective-failed/ — preserved apphost-only red failure exit 154.
  - observation-step28.md — route, fixture/metadata binding, capability + pre/lowered coroutine IR (seed spill), ordered pending traces (register/suspend/yield-ack/loop-progress/gate/continuation/trampoline 1-2-3/reprobe-9), lifetime/destroy, fastcompleted/obtain/sensitivity controls, negatives, probe/smoke/first-runner preservations, recipe, limits/non-claims.
  - logs/run-pending-001..003.log, logs/run-pending-seed0.log, logs/run-pending-seed10.log + logs/pending-summary.log — canonical ordered traces (pending at yield, outcome held through loop progress, exactly one direct resume, 42/35/45).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/trampoline/continuation).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/register/token).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/pendingawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 10 rejections.
  - logs/probe-opt28.log, logs/first-smoke-failed.log, logs/first-runner-failed/, logs/verify-step28-first-failed.log — preserved first failures (new-PM opt names, host CS0136/CS0117, runner marker/mode/path/pin defects, verifier defects).
  - logs/verify-step28.log — 124/124 PASS; logs/compat-step28.log, logs/task-start-compat-step28.log — backward-compatible PASS.
  - do-report-step28.md — DO summary of runs and non-claims.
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
