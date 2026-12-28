#!/usr/bin/env python3
"""Assemble Step 29 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step29"
OUT=STEP+"/check-packet-step29-pending-attestation.md"
HEAD="59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step29-boundary.md"
PLAN_SHA="707eaa86dab00aa238a8e5e14bae65c186f9533330b4dc7033d78b9c9e5e532c"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d472816d7ffepQvHIakTtVHwiV")
BOUNDARY_PAIR="dc50e015b85bd5f6b6ac0abb5d091f8a5ae3efcf04a02da9a501a7ac985ce572"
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
    for rel in ["observation-step29.md","do-report-step29.md","run_step29.py","verify_step29.py","collect_compat29.py","migration_predicate29.py","run_predicate_receipt29.py","open_status29.py","compiler/kolt_migration_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-pending/MigrationPendingHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","inspector/Program.cs","inspector/Step29Inspector.csproj"]:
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

- Packet kind: Step 29 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 29): .pdca/issue-104-105/rv1/step29/.
- Counters (from status): N=29, r=1, n=1/3; contract rv1. Step 28 closed N=28/r=1/n=2/3 @59a5adef5 preserved (accepted pending await + loop dispatch slice incl. corrective fix 1 and regression receipt; differing continuation TID and result 42 explicitly NOT migration proof; #105 whole NOT accepted, campaign not done); outgoing Step 28 writer ses_d4745dc82ffepUc9HpVyMiTQq8 idle/manual, no live handles. Step 29 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1193952/1193952). Defect history for Step 29: none (no prior CHECK/fix/recurrence); campaign history preserved (incl. step28-pending-loop-dispatch-absent fixed at Step 28 n=2, not reproduced).
- Form/scope: pdca-incremental campaign, Step 29 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE forced successful migration from actual Kolt source (105-MIGRATION-1..4): the same generated Kolt coroutine suspends on actual OS thread A with a real pending CLR Task, completion held until the native caller confirms the suspended state, the same frame resumes exactly once on distinct actual OS thread B while A remains alive; actual OS TIDs recorded inside the same generated coroutine immediately before suspension and immediately after entering the continuation, correlated by one coroutine/frame identity (a distinct continuation callback/TID alone is failure and earns no credit); seed=7, same Task result=35, native caller receives exactly 42; direct managed Task continuation to native C ABI trampoline with opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler for this await (existing CLR threadpool worker running the registered continuation is the delivery thread; loop-affine work stays on the loop owner); exactly one claim/resume, no concurrent resume/destroy, retained frame/request/token through actual completion and exactly-once cleanup, A-stack/thread-affine pointers excluded or protected explicitly. Task-only and completed fast-path controls kept separate with no migration credit. Early/inline completion, races/cancellation/GC-stress/measurements not in scope and not claimed. Full #105 remains open; no pre-created Task, no CLR-only demonstration, no Step-15 native-hook substitution. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-MIGRATION-1..4, from 105-M1, 105-M2, 105-D3, 105-D1, 105-E1, 105-P3..4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_migration_native.py` (successor of accepted Step 28 compiler, preserved) emits source-derived capability (readValue directAwait/canSuspend, caller propagated, obtainTask none) and real LLVM coroutine ramps; a Reader.ReadAsync() call is emitted only with an inspector metadata descriptor resolving InteropProbe.Reader.ReadAsync(): Task<int> (resolved Task`1/System.Threading.Tasks/I4 identical across completed/pending/Step24 assemblies). (2) Step-29 lowering adds exactly two bridge calls inside @readValue.coro: kolt_clr_coro_probe_before(token) between register_continuation and coro.suspend in the pending branch, and kolt_clr_coro_probe_after(token) as the first action of resume.after_suspend before result extraction; both survive legacy-PM lowering (lowered-probes-survive) and are absent from obtainTask and from the completed branch. (3) Host: supervisor main thread spawns and joins a dedicated non-pool Thread 'loop-owner-A'; on A the generated coroutine creates the pending task inside the generated call (invocations 0 before, 1 inside, completed=False, single is_completed query), registers the CLR continuation on the opaque token, probe_before records gettid()==A with the child frame pointer stored by the coroutine at coro.begin, suspends/returns not-done handles; A prints yield observed/ack and executes 3 unrelated loop dispatches while Pending/tokenDone=0/claim=0, only then Reader.CompletePending(35). (4) Fixture TCS uses RunContinuationsAsynchronously and the continuation is registered on TaskScheduler.Default ExecuteSynchronously, so completion cannot run it inline on A (Context7 /dotnet/docs consulted before the code); the CLR continuation on an existing threadpool worker B records Thread A IsAlive, then directly calls exported kolt_resume_token(token): claim 0->1, coro.resume(child) whose first action probe_after records gettid()==B != A, the same token and the same child frame pointer, with /proc/<pid>/task/<A> present at that instant (a_alive=1, distinct=1); resume extracts 35 from the same rooted handle, adds frame-reloaded seed, stores 42; parent resumes, trampoline returns single 42; reprobe on A refused stage 9, claim stays 1. Five migration runs (seed 7 x3, seed 0, seed 10) all exit 0 with beforeTid==aTid, afterTid==continuation osTid, distinct, seqs 1/1, aAliveAtAfter=1. (5) Lifetime/ownership: frame heap coro-alloc, token heap calloc, rooted GCHandle Normal until extraction in resume; generated release exactly once (probe second=0 Missing); destroys exactly once on A after signaled outcome with guarded repeats; token release on A exactly once (1 then 0); continuation captures only opaque token pointer + handle/taskId values, no A-stack or loop-affine pointers; loop-affine ack/dispatch/gate/destroys/token-release/reprobe all on A; no libuv, no dedicated waiting thread for this await, no Kolt scheduler (supervisor only joins A after the outcome; A blocks only as loop owner observing the outcome). (6) Controls earn no migration credit: fastcompleted same module result 42 with claim=0/register=0 and zero CORO_PROBE lines; obtain Task-only bridges 1/0/0/0/0, pending after return+GC, zero probes. (7) Same-executable receipt: migration_predicate29.py (one predicate, no mode flag) applied unchanged to traces — migration x5 exit 0 PASS, fastcompleted/obtain/nocall exit 1 FAIL 'missing required in-coroutine probes: before=0 after=0' although fastcompleted prints 42 (logs/regression-*.log + regression-migration-summary.log, argv/UTC/exits/hashes per case). (8) Body sensitivity: same argv paths/host binary/lib path, call body invocations=1/result=42 vs nocall invocations=0/result=42 no BRIDGE_ENTER (host MODE differs migration/nocall because entry ABI differs; recorded caveat as in Steps 27/28). (9) Integer slice through the new compiler (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (10) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs, codegraph for existing C# (production untouched); Steps 24-28 artifacts hash-checked unchanged. (11) First runner pass exit 1 (runner marker order only; candidate unchanged; preserved in logs/first-failed/) and first verifier passes exit 1 (verifier-only defects; preserved); final runner exit 0 failures=[] and verify 149/149 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Bridge/host contain no libuv/scheduler constructs, no wait/poll on the Task (single query, single .Result after completed check; the outcome wait is host observation after the gate, not resume delivery).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 29 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 29 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step29.md — route (supervisor/A/probe_before/suspend/yield-ack/loop/gate/continuation B/probe_after/resume/42/cleanup on A), determinism argument for B!=A, frame/token correlation, lifetime and A-stack exclusions, fastcompleted/obtain/sensitivity controls, same-executable predicate receipt, preserved first failures, limits/non-claims.
  - logs/run-migration-001..003.log, logs/run-migration-seed0.log, logs/run-migration-seed10.log + logs/migration-summary.log — canonical traces (A/B TIDs inside the coroutine, same frame/token, A alive, single 42/35/45).
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/trampoline/probes, no credit).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/register/token/probes).
  - logs/regression-*.log + logs/regression-migration-summary.log + migration_predicate29.py — same-executable predicate: migration traces exit 0, control traces exit 1 on missing probes.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/migrationawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first runner/verifier failures (verifier/runner-only defects, candidate unchanged).
  - logs/verify-step29.log — 149/149 PASS; logs/compat-step29.log, logs/task-start-compat-step29.log — backward-compatible PASS.
  - do-report-step29.md — DO summary of runs and non-claims.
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
