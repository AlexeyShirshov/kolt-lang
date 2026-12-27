#!/usr/bin/env python3
"""Assemble Step 39 CORRECTIVE (n=2) PENDING-attestation CHECK packet from
exact sources: complete check.md verbatim + PLAN-selected pdca-coder
and pdca-dotnet sections verbatim + boundary PLAN verbatim + cycle
brief. NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
OUT=STEP+"/check-packet-step39-pending-attestation-n2.md"
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step39-boundary.md"
PLAN_SHA="88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d468acdbdffeJOTrvQ3m9pcJ2C")
BOUNDARY_PAIR="af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78"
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
    for rel in ["observation-step39.md","do-report-step39.md","check-report-step39-r1.md","check-report-step39-r2.md","scout-step39-repeat-stale-token.md","repeat-stale-token-natural-reuse-round1.md","open_status39.py","scaffold39.py","patch_bridge39.py","patch_host39.py","fix_first_attempt39.py","fix_bridge_delta39.py","run_step39.py","verify_step39.py","collect_compat39.py","preserve_n1_39.py","corrective_open39.py","patch_bridge39_n2.py","fix_bridge_n2_include39.py","patch_compiler39_n2.py","patch_runner39_n2.py","fix_probe_postfix39.py","run_round1_probe39.py","run_round1_probe39_n2.py","fix_round1n2_runner39.py","patch_verify39_n2.py","fix_verify39_n2_confined.py","fix_verify39_n2_confined2.py","debug_diff39.py","freeze_round1_39.py","copy_checkpoint_round1_39.py","make_ready39.py","make_ready_recheck39.py","build_packet39.py","build_packet39_n2.py","compiler/kolt_repeat_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-cancel/CancelHost.csproj","host-sequential/Program.cs","host-sequential/SequentialHost.csproj","round1-probehost/Program.cs","round1-probehost/ProbeHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","inspector/Program.cs","inspector/Step39Inspector.csproj"]:
        pins.append(rel)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            if fn.startswith("native-") or fn.startswith("host-"): continue
            pins.append(f"{sub}/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        for fn in sorted(filenames):
            pins.append(os.path.relpath(os.path.join(root,fn),STEP))
    for fn in sorted(os.listdir(os.path.join(STEP,"n1-snapshots"))):
        pins.append(f"n1-snapshots/{fn}")
    files={}
    for n in pins:
        p=os.path.join(STEP,n)
        if not os.path.exists(p): errs.append(f"missing {n}")
        else: files[n]=sha(p)
    if errs:
        print("HOLD mismatch:",errs[:10],file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    brief = """mode: candidate

- Packet kind: Step 39 CORRECTIVE candidate freeze (attempt n=2), PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD d6c0b47909e047f61903e8e554a44ae569c56eae.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 39): .pdca/issue-104-105/rv1/step39/.
- Counters (from status): N=39, r=1, n=2/3 (current corrective attempt; n=1/3 preserved in n1-snapshots/ and historical packets/receipts); contract rv1. Prior CHECK history: r1 (check-report-step39-r1.md, ses_d4681baf1ffeGIixtb8FD6g7nT) not accepted with 105-REPEAT-3 unverified; evidence round 1 (repeat-stale-token-natural-reuse-round1.md + scout-step39-repeat-stale-token.md, attempt not spent) on the unchanged n=1 library; recheck r2 (check-report-step39-r2.md, same CHECK session) confirmed defect 105-repeat3-stale-token-alias-on-natural-reuse unmet at n=1 (first occurrence, no prior fix). Corrective DO at n=2 (this packet) implements fix 1 for that key only: generation-aware supported opaque-token boundary. Step 39 opened by fresh sole writer %SES% against boundary pair sha256 2ef6c531…; freeze pair af3fb6a3… attested before round 1. Campaign history preserved (accepted Steps 1-38 artifacts unchanged, hash-checked; production code/tests/build unchanged).
- Form/scope: pdca-incremental campaign, Step 39 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Corrective scope: a completed operation's saved identity must not access or mutate a new operation after natural pool-slot reuse through any supported state-changing/access boundary (resume/ack/release/close and equivalent host-presented entries), rejected on generation mismatch before state access/mutation, while the current operation's identity continues to work. Preserved: direct CLR→native resume, one-process >128 pending cycles, per-cycle cleanup, Task-only/completed controls, no waiting/polling/libuv/Kolt scheduler; no concurrent-ABA, GC-overlap, repeated completed-path-cycle, speed or mixed-prototype claim. Full original #105 remains open.
- Criteria sources: boundary PLAN inline above (105-REPEAT-1 from 105-P1..2/105-E2/105-D1; 105-REPEAT-2 from 105-P3..4/105-E2; 105-REPEAT-3 from 105-P4/105-D2). Full original #105 text preserved via scout refs.
- DO claims to judge: (1) Same Kolt source `samples/migrationawait.kolt` sha256 40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4 and canonical host `host/Program.cs` byte-identical to accepted Step 38; CORRECTIVE compiler `compiler/kolt_repeat_native.py` sha256 a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504 (patch_compiler39_n2.py from n1 compiler 72128018…: generated resume/ack entries take the host handle and resolve it first, stage-13 refusal on mismatch/null before ownership/frame access, all other generated code unchanged); CORRECTIVE bridge `bridge/bridge.c` sha256 f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510 (patch_bridge39_n2.py + fix_bridge_n2_include39.py from n1 bridge 12ddfa9a…); library `build/librepeat.so` sha256 7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666; pre-IR differs from Step 38 only in the two entry prologues + declarations (verifier confinement diff checks). (2) Generation-aware protocol: host-presented identity is handle (generation<<3|slot); token_create still returns the raw pool struct for the generated internal protocol; last_token/register forwarding present the encoded handle; kolt_clr_token_resolve_handle yields the struct only on exact live generation match; every host-presented bridge entry (getters, release, retired queries, ownership close/wait/state, generation) validates presented generation against the slot record before dereference/state change; generated-internal pointer-form calls after a successful resolve keep prior behavior. Pool/ring/ownership bounds unchanged (8 slots, retired ring 8, ownership <=8). (3) Regression comparability: preserved n=1 traces in logs/round1/ (library e6e04e0b…) show interference on natural reuse cycle1->cycle9 (resume mutated outcome then premature resume result INT_MIN+seed; ack mutated acked; release/close terminated cycle 9); post-fix targeted probes in logs/round1-n2/ (separate probe harness round1-probehost/Program.cs sha256 f1374a60…, six isolated processes) show the saved cycle-1 handle (0x8 gen1 slot0) refused at live cycle 9 (0x48 gen9 slot0) with no state change — resume/ack INT_MIN stage=13 (outcome/acked/claim stay 0), release 0 (liveTokens stays 1), close -1 (ownership stays OPEN) — and normal cycle-9 completion in every process (result 50 seed7 / 1043 seed1000-query, origin=1). (4) Preserved paths on the corrected candidate: canonical fastcompleted (result 42 claim=0), after (result 42 claim=1 one direct resume), obtain Task-only, sequential 200 cycles seed7 + 140 seed1000 in one process each (one bridge load, >128, verified seed+35 per cycle, per-cycle cleanup to live/active/rooted 0; predecessor and cleanup retired refusals now stage=13 INT_MIN with unchanged outcomes). (5) Preserved dev failures labelled: n=1 first runner failures (logs/first-failed/), first sequential expectation failure (logs/first-failed-seq/), round-1 first stale-resume pass (logs/first-failed-round1/), n=2 first targeted runner expectation pass (logs/first-failed-round1-n2/: handles must differ post-fix), verifier n=2 confinement first/second passes (logs/first-failed/verify-step39-n2-*.log, verifier-only). Final runner exit 0 failures=[], final verify 157/157 PASS (logs/verify-step39.log), compat + task-start-compat PASS backward-compatible confined to .pdca/. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; DT_TEXTREL non-blocking as in accepted steps; no new .NET API beyond accepted host usage (no separate Context7 required); codegraph consulted first for C# (probe symbol RunSequential not in index — .pdca prototype outside the production index; production untouched, facts by reading/compiler/traces). Steps 24-38 artifacts hash-checked unchanged; n=1 candidate snapshots preserved in n1-snapshots/ (manifest pins).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 39 CORRECTIVE n=2 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 39 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step39.md (§9 corrective n=2) — generation-aware protocol, IR confinement, post-fix probe outcomes, preserved-path reruns and limits.
  - logs/run-sequential-200-seed7.log, logs/run-sequential-140-seed1000.log — corrected-candidate series (>128 cycles/process, per-cycle cleanup, stage-13 predecessor/cleanup refusals with unchanged INT_MIN outcomes).
  - logs/run-fastcompleted-001.log, logs/run-after-seed7.log, logs/run-obtain-001.log — canonical controls on the corrected library.
  - logs/round1-n2/run-stale-{query-seed7,query-seed1000,resume-seed7,ack-seed7,release-seed7,close-seed7}.log + logs/round1-n2/round1-n2-summary.log — post-fix targeted natural-reuse probes (refusal, no mutation, normal cycle-9 completion) vs preserved n=1 interference traces in logs/round1/.
  - logs/round1/round1-summary.log + run-stale-*.log — n=1 regression baseline (interference) on library e6e04e0b… (snapshots in n1-snapshots/).
  - logs/seq-summary.log — corrected canonical/sequential rows + candidate hashes.
  - logs/metadata-inspector-*.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/repeat-capability.json — exact resolved CLR declaration + capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, objdump-lib-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log — 2 binding probes exit 1 no output.
  - logs/first-failed/, logs/first-failed-seq/, logs/first-failed-round1/, logs/first-failed-round1-n2/ — preserved dev failures (labelled by attempt).
  - logs/verify-step39.log + logs/verify-step39-stdout.log — 157/157 PASS (corrective n=2; historical n=1: 133/133 preserved in n1-snapshots/logs); logs/compat-step39.log, logs/task-start-compat-step39.log — backward-compatible PASS; logs/step38-pins.log — accepted Step 38 artifacts hash-checked; logs/round1-n2/identity.log — corrected candidate pins.
  - do-report-step39.md (Corrective n=2 section) — DO summary of the fix, regression evidence and non-claims.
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
