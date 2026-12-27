#!/usr/bin/env python3
"""Assemble Step 40 corrective (n=2) PENDING-attestation CHECK packet
from exact sources: complete check.md verbatim + PLAN-selected
pdca-coder and pdca-dotnet sections verbatim + boundary PLAN verbatim
+ cycle brief. NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
OUT=STEP+"/check-packet-step40-n2-pending-attestation.md"
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step40-boundary.md"
PLAN_SHA="a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca"
SES=os.environ.get("OPENCODE_SESSION_ID","")
BOUNDARY_PAIR="1c60c0e6196da734ae78899338b3e2cf8cc7b2a45b320473c4ef0f92d0da48d3"
CHK_SHA="3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15"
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
    if not SES.startswith("ses_"): errs.append(f"session {SES!r}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    pins=[]
    for rel in ["observation-step40.md","do-report-step40.md","native-region-boundary.md","check-report-step40-r1.md","corrective_open40_n2.py","preserve_n1_40.py","fix_n2_first40.py","run_step40_n2.py","verify_step40_n2.py","collect_compat40.py","compiler/kolt_mixed_native2.py","bridge/bridge.c","fixture/SyncProbe.cs","fixture/InteropProbe.csproj","host/Program.cs","host/MixedHost.csproj","inspector-il/Program.cs","inspector-il/Step40Inspector.csproj","n1-snapshots/manifest.log"]:
        pins.append(rel)
    for sub in ["samples"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            pins.append(f"{sub}/{fn}")
    for fn in sorted(os.listdir(os.path.join(STEP,"build"))):
        p=os.path.join(STEP,"build",fn)
        if not os.path.isfile(p): continue
        pins.append(f"build/{fn}")
    for fn in sorted(os.listdir(os.path.join(STEP,"build","generated"))):
        p=os.path.join(STEP,"build","generated",fn)
        if not os.path.isfile(p): continue
        pins.append(f"build/generated/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        dirs.sort()
        for fn in sorted(filenames):
            pins.append(os.path.relpath(os.path.join(root,fn),STEP))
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

- Packet kind: Step 40 corrective candidate freeze at n=2, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD df7a33ec421ab4e999a5d5b9a81466f342266e24.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 40): .pdca/issue-104-105/rv1/step40/.
- Counters (from status): N=40, r=1, n=2/3 (corrective DO started at n=2; N/r unchanged); contract rv1. CHECK r1 (ses_d4662ab24ffeZGNDLtN5awMylG, check-report-step40-r1.md sha256 %CHK%) verdict not accepted at n=1/3 on attested freeze pair 10e278df…a2e643: 105-MIXED-SYNC-2 met, 105-MIXED-SYNC-1 unmet (key 105-mixed-sync-managed-caller-not-from-kolt), 105-MIXED-SYNC-3 unmet (key 105-mixed-sync-boundary-dllimport-mismatch); both keys first confirmed at n=1, no prior CHECK fixes (verified absent from defect history before editing); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 020bc7f0…dc385, status-n1-frozen.md = attested pair 10e278df…). Step 39 closed N=39/r=1/n=3/3 preserved; outgoing Step 39 writer ses_d468acdbdffeJOTrvQ3m9pcJ2C idle/manual. Step 40 opened by fresh sole writer %SES% against boundary pair %PAIR%.
- Form/scope: pdca-incremental campaign, Step 40 corrective only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Correct the n=1 candidate so the initial managed caller is generated from the actual Kolt sample with demonstrable provenance Kolt source -> generated managed IL/assembly -> traced invocation; a handwritten host/fixture may load and invoke the generated managed entry and provide the explicit adapter environment but must not itself implement the managed caller that invokes the native kernel. Preserve the one-call chain managed → native → managed → native → managed, ordinary P/Invoke entry metadata, reverse-P/Invoke callback, native continuation using the callback result, and final result at the original managed caller on both seeds. Correct native-region-boundary.md and related bindings so the transition description exactly matches executed artifact metadata (no absent DllImport argument claimed). No #62 timing, lend, eligibility, exception-containment, concurrent-ABA or forced-GC claims. Full original #105 remains open; no production/normal-build/existing-test changes.
- Criteria sources: boundary PLAN inline above (105-MIXED-SYNC-1 from 105-S1/105-S4; 105-MIXED-SYNC-2 from 105-S1 with 105-S2 preserved; 105-MIXED-SYNC-3 from 105-S1 part 105-S4). Full original #105 text preserved via scout refs.
- DO corrective claims to judge: (1) Two-region Kolt sample `samples/mixedsync.kolt` sha256 cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb (@native kernel: Adjust then mid*2+5; @managed managedCaller: whole-return kernel(seed)) compiled by NEW successor compiler `compiler/kolt_mixed_native2.py` sha256 96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69 (n=1 compiler preserved unchanged in n1-snapshots; Adjust bound by inspector descriptor blob 00010808; 8/8 probes exit 1 with no IR and no generated managed source, including unannotated, @managed-Adjust and @managed-non-tail). (2) Generated managed caller provenance: compiler emits `build/generated/ManagedCaller.cs` sha256 364008d964dbd543f84de380cd64fbe3fd01b6e3fe0fd6ae8f0d3605db33f35c + csproj sha256 fcd04bea517ec19a60973fed5e15aa78d132e747c42d3974bffeaaba443867d3; built MixedGenerated.dll sha256 18f3f83d1f51f188b743ba252a628a98d18e9e5cded2914ad6f363905ffc8205. Generated IL: managedCaller traces LINK1, calls Native_kernel P/Invoke (DllImport EntryPoint=kernel CallingConvention=Cdecl + UnmanagedCallConv CallConvCdecl; no suppress-GC-transition callconv in source or IL; no such DllImport argument exists or is claimed), traces LINK5. Handwritten host (host/Program.cs sha256 86527959c4c4814a05c033b65c36fb7fc1527dd68b3719fa55b297abbc83c701) contains no kernel P/Invoke and no NativeCaller; its IL calls only MixedGenerated.ManagedCaller.managedCaller and registers the rooted adapter delegate via the generated setter. Comparable regression: n=1 IL (snapshots) Main->Program.NativeCaller vs n=2 IL host->generated caller->Native_kernel. (3) Generated LLVM IR `build/mixedsync.ll` sha256 fb852305db7b3995d0707851346f5f62be1db12445df2466fdde01b7d2599aa7 defines @kernel + generated transition stub/setter (no native @caller); kernel order transition-return -> stage-2 trace(mid) -> mul -> add -> ret; library sha256 c43a509e1701718386627f0bb61db4c00a3046983b227979e47a3cf08f0da9a4 with logging-only bridge (unchanged). (4) Runtime through the generated caller, one synchronous call per fresh process on one OS thread: LOADER_ENTER -> LINK1 (generated, seed) -> kernel-enter -> transition-enter -> LINK3 callback arg=seed -> fixture mid -> transition-return -> native continuation stage2(mid) -> kernel result -> LINK5 (generated, final) -> LOADER_RETURN; seed7 7->22->49, seed1000 1000->3001->6007; callback=fixture=1, traceCalls=5. (5) Boundary corrected: native-region-boundary.md sha256 073d384ec2c5c67dc565b511cd4eaecc0a7a0fb8c3ba8613f39e06524fca4e4b quotes the exact generated DllImport/UnmanagedCallConv declaration, states DllImportAttribute has no SuppressGCTransition named argument and none is claimed, and confines the claim to the sample regions (@native arithmetic+adapter; @managed whole-return forwarding), not a general partitioner. (6) Pinned LLVM 14.0.0 absolute tools + recorded LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; Context7 re-consulted for the reused P/Invoke/callconv and delegate APIs; code-graph-mcp CLI absent from PATH (recorded), no production C# touched, semantic facts via inspector on both assemblies. (7) Preserved failures: n=1 logs/first-failed* (snapshots cover key traces) and n=2 logs/first-failed-n2/ (NETSDK1022 duplicate Compile items in generated csproj + 63-char pin, fixed by fix_n2_first40.py); final runner exit 0 failures=[], verify 150/150 PASS (logs/verify-step40.log sha256 2926c47b…bd565), compat + task-start-compat PASS.
- Git policy: no commit before independent recheck acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR).replace("%CHK%", CHK_SHA)
    parts=[]
    parts.append("# CHECK packet — Step 40 corrective n=2 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 40 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step40.md — corrective §0 (keys, snapshots, comparable regression), two-region sample/compiler, generated IL provenance (§2), IR/stub and both runtime chains through the generated caller (§3), corrected boundary (§4), preserved failures, environment/compatibility, limits.
  - native-region-boundary.md — exact generated P/Invoke declaration, no-absent-argument correction, sample regions vs adapter-only operations.
  - check-report-step40-r1.md — literal CHECK r1 verdict (not accepted at n=1) with both confirmed keys.
  - logs/run-mixed-seed7.log, logs/run-mixed-seed1000.log — LOADER->LINK1(generated)->native->LINK3->native-continuation->LINK5(generated)->LOADER chains with values.
  - logs/generated-managed-source.log — compiler-generated ManagedCaller.cs/csproj with hashes (provenance from Kolt).
  - logs/il-inspector-generated.log, logs/metadata-inspector-generated.log — generated caller IL/metadata: managedCaller->Native_kernel, EntryPoint=kernel, Cdecl/[CallConvCdecl], no suppress.
  - logs/il-inspector-host.log, logs/metadata-inspector-host.log — handwritten host IL: calls only the generated entry, no NativeCaller/kernel EntryPoint.
  - logs/mixed-summary.log — both RESULT lines + usage negatives + all candidate hashes incl. generated cs/csproj/dll.
  - logs/compile-mixedsync-n2.log, opt-verify-mixedsync.log, llc-mixedsync.log, nm-*.log, objdump-*.log, gcc-link-mixedsync.log; logs/unsupported-summary.log — 8 probes exit 1, no IR/managed output.
  - logs/first-failed-n2/ — first n=2 runner attempt (csproj Compile duplication); n1-snapshots/ — preserved n=1 candidate/evidence incl. Program.Main->Program.NativeCaller IL regression.
  - logs/verify-step40.log — 150/150 PASS; logs/compat-step40.log, logs/task-start-compat-step40.log — backward-compatible PASS; logs/step39-pins.log — accepted artifacts + n1 snapshots hash-checked.
  - do-report-step40.md — DO summary of the correction and non-claims.
- CHECK independence/evidence note: candidate frozen at n=2; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO (a further correction would be n=3 only per base counters).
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
