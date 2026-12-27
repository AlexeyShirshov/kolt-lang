#!/usr/bin/env python3
"""Assemble Step 27 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step27"
OUT=STEP+"/check-packet-step27-pending-attestation.md"
HEAD="f61ca1d8cb7c9216861c04741368175669532bd6"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step27-boundary.md"
PLAN_SHA="7e0b52d92cd7269367092399f4671b681933f9e9496e9cecc5b45abff2da8807"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47576f4cffeF5IoT97Waa0QDs")
BOUNDARY_PAIR="3cd19bb0661fc244b0f0cfb9ed95c564c42c04484ef602888d70554ce507f7f7"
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
    for rel in ["observation-step27.md","do-report-step27.md","run_step27.py","verify_step27.py","collect_compat27.py","open_status27.py","compiler/kolt_fastawait_native.py","bridge/bridge.c","host/Program.cs","host-completed/FastAwaitCompletedHost.csproj","host-pending/FastAwaitPendingHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","inspector/Program.cs","inspector/Step27Inspector.csproj"]:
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
    parts.append("# CHECK packet — Step 27 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 27 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 27 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 27): .pdca/issue-104-105/rv1/step27/.
- Counters (from status): N=27, r=1, n=1/3; contract rv1. Step 26 closed N=26/r=1/n=1/3 @{HEAD} preserved (Task-only slice only accepted, #105 whole NOT accepted, ordinary return of opaque handle to pending Task, value 35 read afterwards by managed observer not native await, campaign not done); outgoing Step 26 writer ses_d476c309cffehcgp4mmVAYy3T3 idle/manual, no live handles. Step 27 opened by fresh sole writer {SES} against primary-attested boundary pair sha256 {BOUNDARY_PAIR} (cmp exit 0, 1063454/1063454). Defect history for Step 27: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 27 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE reproducible successful fast path (105-FAST-AWAIT-1..3): actual Kolt readValue and its direct Kolt caller compile to native code; Reader.ReadAsync() returns an already-completed Task<int> whose result is extracted without suspension and used with the pre-await seed=7 value through the caller (42); suspension capability inferred from await and propagated to the caller without manual marking (Task-only stays non-suspending, static capability distinct from actual fast-path execution with no registration/suspend/resume/wait/poll/forced switch); rooted handle to last use, released exactly once; pending explicitly unsupported in this scope, no blocking fallback, no migration proof. All remaining 105-T/P/M/E/D/S NOT credited; no pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-FAST-AWAIT-1..3, from 105-T, 105-P1..4, 105-D3, 105-E1). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_fastawait_native.py` general parser/emitter for the documented multi-function subset; a Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration (inspector on System.Reflection.Metadata over completed, pending and preserved Step 24 dlls: resolved Task`1/System.Threading.Tasks/I4 identity equal in all three; completed raw blob byte-identical to Step 24, pending differs only in the assembly-local coded TypeRef row byte 14 vs 15). (2) Suspension capability source-derived: readValue directAwait=true/canSuspend=true; caller directAwait=false/canSuspend=true via propagation to callee readValue, with NO 'suspend' in the canonical source (and 'suspend fun' rejected as a probe); obtainTask canSuspend=false; capability JSON + IR capability comments; same-path nocall variant gives all-false for the same caller shape. (3) Generated IR: readValue = read_async -> is_completed query -> branch (completed: result_i32 extraction then release, then add seed+value, ordinary ret; pending: pending_unsupported trap + unreachable), caller = plain call to readValue, obtainTask = read+ret only; opt/llc/nm/link exit 0; no llvm.coro intrinsics anywhere. (4) Five completed-fixture runs (seed 7 x3, seed 0, seed 10): task created inside the generated call already completed=True/status=RanToCompletion/sameAsLast=True BEFORE the single completed query and single extraction on the same handle/taskId; adapter re-checks completed_before_extract=True before reading Result; bridge counts read/isCompleted/result/release = 1/1/1/1, pending=0; managed thread id unchanged across calling/callbacks/return (no forced switch); results 42/35/45 = runtime seed + 35 from the SAME task, added in native IR. (5) Handle: strong GCHandle Normal roots the task (liveRoots=1 through query+extract in fastawait, and through forced GC in obtain mode); last use is extraction; generated code releases exactly once (ret=1, releaseCount stays 1), host probe second release ret=0, query after release Missing. (6) Pending control on the same generated library: task completed=False -> single query false -> PENDING_UNSUPPORTED_BRIDGE exit_code=87 prompt exit, no extraction, no generated return: pending lowering explicitly unsupported, no blocking fallback, no migration proof. (7) Obtain control in the same module: bridges 1/0/0/0/0 (no query/extract/generated release), Completed after return and after forced GC. (8) Same-path sensitivity: identical argv/paths/signatures/bridge/host, only bodies differ — call body invocations=1/bridgeRead=1/result=42 vs const body invocations=0/bridgeRead=0/result=42 with no BRIDGE_ENTER. (9) Integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26 artifacts hash-checked unchanged. (10) Eight negative/binding probes exit 1 unsupported with no output (suspend modifier, task-as-Int, await on non-task, unknown call, await in return, other member, missing descriptor, tampered descriptor). (11) Verify 90/90 PASS (first pass 85/90 preserved, verifier-only defect, candidate unchanged; first runner failures preserved in logs/first-runner-failed/); compat + task-start PASS backward-compatible; host/bridge sources contain no continuation-registration/wait/poll constructs (single .Result read after completed check).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step27.md — route, fixture/metadata binding, capability inference (incl. nocall contrast), generated IR, ordered fast-path traces, handle lifetime, obtain/pending controls, sensitivity, negatives, recipe, limits/non-claims.
  - logs/run-fastawait-001..003.log, logs/run-fastawait-seed0.log, logs/run-fastawait-seed10.log + logs/fastawait-summary.log — canonical ordered traces (completed before query/extract, single query/extract/release, thread unchanged, seed data flow).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/generated release).
  - logs/run-pending-control.log + logs/pending-control-summary.log — pending trap exit 87, no extraction/return.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/fastawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 8 rejections.
  - logs/first-runner-failed/, logs/verify-step27-first-failed.log — preserved first failures (emitter arg types, host argv; verifier thread-threshold defect).
  - logs/verify-step27.log — 90/90 PASS; logs/compat-step27.log, logs/task-start-compat-step27.log — backward-compatible PASS.
  - do-report-step27.md — DO summary of runs and non-claims.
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
