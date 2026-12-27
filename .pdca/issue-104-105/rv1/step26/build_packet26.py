#!/usr/bin/env python3
"""Assemble Step 26 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step26"
OUT=STEP+"/check-packet-step26-pending-attestation.md"
HEAD="84ab475fca4be204e7c899d75e1e1676336166f1"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step26-boundary.md"
PLAN_SHA="9a8c5eb17c04d44b385f30709684544b8c2386eeda1926f29cef87c2e28b08ee"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d476c309cffehcgp4mmVAYy3T3")
BOUNDARY_PAIR="95bbb1104db0e30226bd9fc29ce51cf5fde5d62a07c54521842d2f71367e2291"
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
    for rel in ["observation-step26.md","do-report-step26.md","run_step26.py","verify_step26.py","collect_compat26.py","open_status26.py","compiler/kolt_task_native.py","bridge/bridge.c","host/Program.cs","host/TaskOnlyHost.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","inspector/Program.cs","inspector/Step26Inspector.csproj"]:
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
    parts.append("# CHECK packet — Step 26 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 26 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 26 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 26): .pdca/issue-104-105/rv1/step26/.
- Counters (from status): N=26, r=1, n=1/3; contract rv1. Step 25 closed N=25/r=1/n=1/3 @{HEAD} preserved (synchronous integer slice only accepted, #105 whole NOT accepted, calls/Task/suspension not checked, campaign not done); outgoing Step 25 writer ses_d477e6318ffegcJ4HxBXmAsPqQ idle/manual, no live handles. Step 26 opened by fresh sole writer {SES} against primary-attested boundary pair sha256 {BOUNDARY_PAIR} (cmp exit 0, 1007256/1007256). Defect history for Step 26: none (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 26 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE Task-only path (105-TASK-ONLY-1..3): a function from actual .kolt source calls InteropProbe.Reader.ReadAsync(): Task<int> from generated native code and returns an opaque handle to the still-pending Task WITHOUT suspension; handle roots the same managed Task while usable and is released exactly once after last use. Await/migration and all remaining 105-T/P/M/E/D/S are NOT credited; no pre-created Task, no fixture-name substitution, no CLR-only call, no hand-written body replacement. No production parser/binder or stage-0 koltc required; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-TASK-ONLY-1..3, from 105-T, 105-P1..4, 105-D4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_task_native.py` is a general parser/emitter for the documented two-shape subset; a Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration (inspector on System.Reflection.Metadata over both the pending fixture and the preserved Step 24 dll: resolved Task`1/System.Threading.Tasks/I4 identity equal; raw blob differs only in the assembly-local coded TypeRef row byte 15 vs 14 — first raw-blob failures preserved). (2) Generated IR declares @kolt_clr_reader_read_async and obtainTask calls it then returns ordinarily; opt/llc/nm/link exit 0; no llvm.coro intrinsics in IR. (3) Three fresh host processes: InvocationCount 0 before registration AND after registration, 1 only inside the generated call (CALLBACK_AFTER_READER pending=True sameAsLast=True); HOST_STATE_AFTER_RETURN=Pending strictly before HOST_COMPLETING_GATE; Pending again after forced GC on the same handle; after gate the same handle Completed/result=35 (managed observer only, labelled); release first=1, second=0 with count staying 1, query after release Missing. (4) Same-path sensitivity: identical argv/paths/signature/bridge/host, only body differs — call body invocations=1/bridge=1 vs return-0 body invocations=0/bridge=0 with no BRIDGE_ENTER. (5) Integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 25/24 artifacts hash-checked unchanged. (6) Six negative/binding probes exit 1 unsupported with no output. (7) Verify 49/49 PASS (first pass 47/49 preserved, verifier-only defects); compat + task-start PASS backward-compatible.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step26.md — route, fixture/metadata binding (incl. coded-row explanation), generated IR, ordered traces, handle lifetime, sensitivity, negatives, recipe, limits/non-claims.
  - logs/run-task-001..003.log + logs/task-summary.log — canonical ordered traces (return-before-completion).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control.
  - logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json — exact resolved CLR declaration.
  - logs/compile-*.log, opt-verify-*.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 6 rejections.
  - logs/first-runner-failed/, logs/sensitivity-summary-first-misparse.log, logs/verify-step26-first-failed.log — preserved first failures.
  - logs/verify-step26.log — 49/49 PASS; logs/compat-step26.log, logs/task-start-compat-step26.log — backward-compatible PASS.
  - do-report-step26.md — DO summary of runs and non-claims.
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
