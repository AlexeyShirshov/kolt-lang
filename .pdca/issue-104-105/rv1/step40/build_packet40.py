#!/usr/bin/env python3
"""Assemble Step 40 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
OUT=STEP+"/check-packet-step40-pending-attestation.md"
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step40-boundary.md"
PLAN_SHA="a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca"
SES=os.environ.get("OPENCODE_SESSION_ID","")
BOUNDARY_PAIR="1c60c0e6196da734ae78899338b3e2cf8cc7b2a45b320473c4ef0f92d0da48d3"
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
    for rel in ["observation-step40.md","do-report-step40.md","native-region-boundary.md","open_status40.py","fix_first_attempt40.py","fix_second_attempt40.py","fix_ilattr40.py","fix_verify40.py","fix_pin40.py","run_step40.py","verify_step40.py","collect_compat40.py","compiler/kolt_mixed_native.py","bridge/bridge.c","fixture/SyncProbe.cs","fixture/InteropProbe.csproj","host/Program.cs","host/MixedHost.csproj","inspector-il/Program.cs","inspector-il/Step40Inspector.csproj"]:
        pins.append(rel)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            pins.append(f"{sub}/{fn}")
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

- Packet kind: Step 40 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD df7a33ec421ab4e999a5d5b9a81466f342266e24.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 40): .pdca/issue-104-105/rv1/step40/.
- Counters (from status): N=40, r=1, n=1/3 (first attempt; no corrective rounds); contract rv1. Step 39 closed N=39/r=1/n=3/3 @df7a33ec421ab4e999a5d5b9a81466f342266e24 preserved (accepted only repeated pending cycles in one process — 340 sequential cycles with per-cycle cleanup to zero live/active and former-token rejection after natural slot reuse without disclosing the current generation or changing state, defect 105-repeat3-stale-token-alias-on-natural-reuse closed in the sequential scenario after fix 1 (n=2 state-changing) and fix 2 (n=3 read/query); neither proves concurrent ABA safety or forced-GC overlap safety; 105-REPEAT-1..3 met on final recheck, #105 whole NOT accepted, campaign not done); outgoing Step 39 writer ses_d468acdbdffeJOTrvQ3m9pcJ2C idle/manual, no live handles. Step 40 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1873216/1873216; superseding 0a9bf1a2 pair). Defect history: none for Step 40 (no CHECK finding yet); preserved DO dev iterations at n=1 before freeze are recorded in observation §5 and logs/first-failed* (first runner: DllImport SuppressGCTransition property error + inspector MetadataTokens/ImplMap API errors; second: Adjust signature blob is 4 bytes 00010808 and IL-null P/Invoke methods skipped attribute printing; third: green copies preserved before expanding nested CallConvs attribute printing; fourth: first verifier 110/113 — a 63-char pin transcription for the Step 39 bridge, a wrapped boundary phrase, and an over-strict bridge-comment check); campaign history preserved (accepted Steps 1-39 artifacts unchanged, hash-checked).
- Form/scope: pdca-incremental campaign, Step 40 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One executable sample from actual Kolt source demonstrating, in a single synchronous call, managed → native → managed → native → managed with the correct final result. The isolated prototype compiles the actual Kolt sample and shows generated IL for the managed caller, LLVM IR for the synchronous native kernel, and generated transition stubs for this scenario; a handwritten fixture/host provides only the execution environment and does not replace the Kolt kernel or generated linkage. Runtime events link all five links and the passed/returned values to the same call. Managed→native entry uses ordinary P/Invoke without SuppressGCTransition; native→managed uses reverse P/Invoke; after the callback the native continuation demonstrably uses its result before returning to the original managed caller. The admissible native-region boundary and adapter-only managed operations are described explicitly; this proves the sample boundary, not a general automatic partitioner. No claim for #62 timing comparisons with/without forced blocking GC, lend/lend mutable, full eligibility checking, exception containment on failure paths, concurrent ABA, or cleanup safety under forced GC. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104 and Steps 26-39 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-MIXED-SYNC-1 from 105-S1/105-S4; 105-MIXED-SYNC-2 from 105-S1 with 105-S2 preserved; 105-MIXED-SYNC-3 from 105-S1 part 105-S4). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Actual .kolt sample `samples/mixedsync.kolt` sha256 2928a6c093a2c87a084d3fdfb816d169cdfedb5987326184bc267b1f195a6374 (`kernel` = Adjust then mid*2+5; `caller` tail-calls kernel) compiled by the NEW isolated compiler `compiler/kolt_mixed_native.py` sha256 82f54207abb5e00f09806e9088c2eff1ddb13e709c72b613842a3f8c1aaa6868, bound by metadata descriptor to InteropProbe.SyncProbe.Adjust(int):int (blob 00010808, paramCount 1) produced by the inspector from the actual fixture DLL; tampered/missing descriptor and out-of-region sources (await, unknown member, missing import) refused exit 1 with no output (5/5 probes). Accepted Step 26-39 compilers unchanged (pins). (2) Generated LLVM IR `build/mixedsync.ll` sha256 5001f963304feafd3181c5d035ed7d744b2e84c577f8876a58988d3499ff3950 (opt verify exit 0, x86_64-pc-linux-gnu) defines @kernel/@caller, the generated transition stub @kolt_mixed_adjust_transition (loads and calls the registered callback pointer), and the generated setter @kolt_mixed_set_adjust_callback; kernel order is transition call -> stage-2 continuation trace with the returned mid -> mul mid,2 -> add 5 -> ret. Library `build/libmixedsync.so` sha256 ab9b351373d2d2f001cb6d857fe329c9691cabf1ada509e55137c1f3acbd10ee exports caller/kernel/transition/setter, linked with the logging-only bridge/bridge.c sha256 4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea (no kernel arithmetic, no stub definition). (3) Generated IL for the managed caller: host metadata shows NativeCaller as PinvokeImpl EntryPoint=caller Cdecl; IL attribute dump shows DllImportAttribute EntryPoint=caller and UnmanagedCallConv CallConvs=[CallConvCdecl] with no CallConvSuppressGCTransition in IL or source; Main IL calls Program.NativeCaller once and Marshal.GetFunctionPointerForDelegate + the generated setter; OnAdjustCallback IL calls InteropProbe.SyncProbe.Adjust. Host/fixture are environment only: fixture computes Adjust(x)=3x+1 (host expected value is a post-return test oracle), final 2*mid+5 is generated native code. (4) Runtime, one synchronous call per fresh process, one OS thread, same callId/pid/osTid: seed 7 log run-mixed-seed7 (LINK1 seed=7 ordinary P/Invoke -> native caller-enter/kernel-enter/transition-enter 7 -> LINK3 reverse-P/Invoke callback arg=7 -> fixture result 22 -> transition-return 22 -> native continuation stage2 value=22 -> kernel result 49 -> caller result 49 -> LINK5 managed return 49) and seed 1000 (1000 -> 3001 -> 6007); callbackInvocations=1, fixtureInvocations=1, traceCalls=7, stderr empty, RESULT=OK both. Runner order/value/single-thread parse and the independent verifier re-parse both confirm. (5) Boundary: native-region-boundary.md sha256 fcf73f72f5c17722dfe11815e18dbea5092be533ff6b48ab56725f23794ad9e3 states the admissible region (Int arithmetic, same-program calls, explicit SyncProbe.Adjust via the generated stub) and that await/Task/managed objects/allocation/strings/exceptions/control-flow/lend/other managed members are outside and available only through an explicit metadata-bound adapter; it proves the sample boundary, not a general automatic partitioner. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; Context7 consulted before the P/Invoke/callconv and GetFunctionPointerForDelegate changes (rooted static delegate); code-graph-mcp CLI absent from PATH (recorded) and no production C# touched — prototype C# symbol facts established semantically by the Step40Inspector (System.Reflection.Metadata + reflection IL token resolution), not text search alone. Steps 38-39 artifacts and #104/#105 originals hash-checked unchanged. (7) Preserved DO dev failures (see counters); final runner exit 0 failures=[], verify 113/113 PASS (logs/verify-step40.log), compat + task-start-compat PASS backward-compatible confined to .pdca/ (baseline a35bd10c make verify-frontend 32 passed recorded in PLAN, not rerun this step).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 40 PENDING primary attestation (NOT a ready receipt)\n")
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
  - observation-step40.md — sample/compiler/binding, generated IL/IR/stubs, both five-link runtime chains with values, region boundary, preserved failures, environment/compatibility, limits/non-claims.
  - native-region-boundary.md — admissible native region vs explicit-adapter-only operations; sample boundary, not a general partitioner.
  - logs/run-mixed-seed7.log, logs/run-mixed-seed1000.log — the two single synchronous calls (LINK1..LINK5 with callId/pid/osTid and seed->arg->mid->final values interleaved with native traces).
  - logs/mixed-summary.log — both RESULT lines + usage negatives + lib/bridge/compiler/sample/host/IR hashes.
  - logs/metadata-inspector-fixture.log, logs/metadata-inspector-host.log, logs/il-inspector-host.log, build/metadata-descriptor.json, build/mixedsync-capability.json — exact Adjust binding, PinvokeImpl metadata, DllImport/Cdecl-no-suppress attributes, Main/callback IL call tokens.
  - logs/compile-mixedsync.log, opt-verify-mixedsync.log, llc-mixedsync.log, nm-mixedsync.log, objdump-mixedsync.log, gcc-link-mixedsync.log, nm-lib-mixedsync.log, objdump-lib-mixedsync.log — argv/exit per stage; logs/unsupported-summary.log — 5 probes exit 1 no output.
  - logs/first-failed/, logs/first-failed2/ — preserved DO dev failures; logs/first-failed3/ — pre-expansion green copies; logs/first-failed4/ — first verifier 110/113.
  - logs/verify-step40.log — 113/113 PASS; logs/compat-step40.log, logs/task-start-compat-step40.log — backward-compatible PASS; logs/step39-pins.log — accepted artifacts hash-checked.
  - do-report-step40.md — DO summary of runs and non-claims.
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
