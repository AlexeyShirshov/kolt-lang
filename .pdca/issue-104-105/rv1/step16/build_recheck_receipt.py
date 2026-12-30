#!/usr/bin/env python3
"""Assemble Step 16 READY RECHECK receipt (packaging only, no runs):
complete pdca/references/check.md verbatim + pdca-coder sections verbatim
+ Cycle brief with frozen PLAN/corrected candidate, exact prior CHECK and
clarification inline, fix history, retained evidence, literal primary
attestation. HOLD (exit 1, no write) on any pair/candidate hash drift.
Candidate/status/counters untouched; no tests executed."""
import hashlib, os, subprocess, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
OUT=os.path.join(STEP,"check-receipt-step16-recheck-ready.md")
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_SHA="f99be59125cb042ead1000c16bc0418e7b716ae55223a2d48baa085cefa8183a"
EXPECTED={
 "src/host.cpp":"f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f",
 "observation-step16.md":"d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0",
 "observation-step16-n1-superseded.md":"0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf",
 "do-report-step16.md":"8bc213e15de6eca31b94c1d41f5849f6646eaff10f17938cbfaec45101b859a8",
 "check-report-step16-r1.md":"48f7333f6f7942420b67573c4782b7eba3ab125884d144274f4c4315b6d7bd41",
 "check-clarification-step16-r1.md":"0c510cc911f741e5d4ee75ce9b4eed930f567c0c575e9ffd4aa10531b1a49909",
 "check-clarification-step16-ready.md":"295bdb3458304cba51e0b5fb5386e36e49b8e5c2f5bc3733834215924a6fb5bb",
 "build/run-001/o0.ll":"95624b05664a7ef95c92db004e8b2c03b4168cfbbfc3ca3369e24b9e062b3827",
 "build/run-001/o2.ll":"b1e887f9c0777a9ea166d703d4861881ef13b620a72b9471fdee1a74e23fa125",
 "build/run-001/o0.o":"ea72e7f681bb77f4d827dabde4b16a14270cffc4a1c96f82f990c64af258fd05",
 "build/run-001/o2.o":"b711a61c655b1b2fe92036e0d38356441a85caa699fed7072cc642de793aa401",
 "build/run-001/host-o0":"043697d0c0abf1e77fb7bb626392338da152459febf0f997a758a5aa46081b38",
 "build/run-001/host-o2":"b82e7a517018c8cd0287b7c17d0d7ac065eb8a7853a3e0408442fc3e5b812e10",
 "logs/run-step16-run-001.log":"f186f1fd6078ead7d857d9f5f5ebe25c7a1f231515508570cbc5ee7294e6503f",
 "logs/verify-step16.log":"25b5e6640fe1dd7f71a1383d1a78f5253221fe0699e6add4c5c7a615aeff5635",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-16 corrective-attempt checkpoint pair (N=16/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: f99be59125cb042ead1000c16bc0418e7b716ae55223a2d48baa085cefa8183a (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective-step16.log`)
- cmp exit 0; sizes 604734/604734; mtimes 2026-12-27 18:42:25 +0500 / 18:42:30 +0500.
- Git: ahead 1 (step-15 local commit 978340b21, not pushed); only status file modified-uncommitted; no step-16 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to f99be591…8183a, superseding 7d06bb25… pair."""
PROCEED="""Proceed with recheck of step 16 (corrective attempt n=2/3): mandatory comparative report corrected to attribute frame release on the measured O0 path to the subsequent .destroy of the same frame, not .resume; sources, IR, binaries and raw traces unchanged; no new runs performed. No commit before acceptance; no push/PR without fresh approval."""
def extract(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append(i)
    out=[]
    for s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append("".join(lines[s:e]).rstrip()+"\n")
    return out
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    h1,h2=sha(STATUS),sha(EXTERNAL)
    cmp_rc=subprocess.run(["cmp","--",STATUS,EXTERNAL],capture_output=True).returncode
    sizes=(os.path.getsize(STATUS),os.path.getsize(EXTERNAL))
    drifts=[n for n,exp in EXPECTED.items() if sha(os.path.join(STEP,n))!=exp]
    plan_sha=sha(WT+"/.pdca/issue-104-105/rv1/plan-step16-boundary.md")
    if not (h1==h2==ATTESTED_SHA and cmp_rc==0 and sizes==(604734,604734) and not drifts and plan_sha=="f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39"):
        print(f"HOLD mismatch: source_sha={h1} external_sha={h2} cmp_exit={cmp_rc} sizes={sizes} drifts={drifts} plan_sha={plan_sha}",file=sys.stderr)
        return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"ERROR extracted {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    prior_check=open(os.path.join(STEP,"check-report-step16-r1.md")).read()
    clarification=open(os.path.join(STEP,"check-clarification-step16-r1.md")).read()
    rel=list(EXPECTED.keys())+["build/run-002/o0.o","build/run-002/o2.o","build/run-003/o0.o","build/run-003/o2.o","build/run-001/input.txt","check-packet-step16-pending-attestation.md","check-receipt-step16-ready.md","check-clarification-step16-ready.md","run_compare.py","verify_step16.py","probe_wrongseed.py","logs/run-step16-run-002.log","logs/run-step16-run-003.log","logs/probe-wrongseed-step16.log","logs/compat-step16.log","logs/task-start-compat-step16.log"]
    files={n:sha(os.path.join(STEP,n)) for n in rel}
    if any(v=="MISSING" for v in files.values()):
        print("HOLD missing candidate file",file=sys.stderr); return 1
    freeze_log_sha=sha(WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective-step16.log")
    parts=[]
    parts.append("# CHECK receipt — Step 16 RECHECK READY (corrective-attempt checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: corrected candidate frozen at attempt n=2/3; corrective checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to the same checker for recheck. Candidate, prior reports and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here, no new runs).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 16 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: recheck (corrective attempt n=2/3; same checker that issued the pinned first CHECK)

- Receipt kind: Step 16 corrective candidate freeze (RECHECK READY; corrective pair attested by primary, literal attestation below).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks (exact refs, not retyped): TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198); pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 16): .pdca/issue-104-105/rv1/step16/
- Form/scope: pdca-incremental campaign issue-104-105, Step 16 only; overlay pdca-coder; ONE comparable O0/O2 pair for a direct call of the already-working generated coroutine (treatment = opt IR pipeline level + llc level on the generated module from the common accepted Step 9 post-lowering input; host identical both variants and not the treatment), successful result via the seed saved before suspension. This recheck judges ONLY the corrected mandatory comparative report attribution for finding 104-DIRECT-OPT-2/free-path-attribution plus the unchanged candidate/evidence it binds; indirect call and native-stack measurement remain out of scope.
- Counters (from status; verify against it): Cycle N=16, Plan revision r=1, Attempt n=2/3 (advanced 1/3 → 2/3 at corrective-DO start per clarification Q3; cycle/revision unchanged), contract rv1. Step 15 closed N=15/r=1/n=1/3 (accepted @978340b2195bb5cee1ff4d907aa5d6066cce2027).
- Frozen ORIGINAL PLAN (exact ref, unchanged): `.pdca/issue-104-105/rv1/plan-step16-boundary.md` sha256 f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39 — criteria 104-DIRECT-OPT-1..3 at lines 9–19.
- Accepted basis: Step 15 @978340b2195bb5cee1ff4d907aa5d6066cce2027 (step15 host sha256 d5017dd8…35f4 unchanged; step10 object sha256 c1f72e3d…a39d9; step9 post-lowering IR sha256 7f7fbbc1…c50df; step9 generator sha256 8f0a9693…eca3 — all unchanged, see ready receipt check-receipt-step16-ready.md sha256 79c12e62…e247 for the full first-freeze brief).
- Boundary attestation (exact ref): step-16 boundary pair sha256 dcf4d2a8f5f1aec150ec19acca035f36039e76ec623c49907c0e9b39d73bae42 (cmp 0, 573868/573868; log ../logs/external-checkpoint-copy-boundary-step16.log). Original freeze pair sha256 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4 (cmp 0, 594844/594844; log ../logs/external-checkpoint-copy-freeze-step16.log sha256 1aca32e6ca29ca469f10c08cae26205281fe66663746c2ff8959eb9b2d453fb0) — attested and superseded by the corrective pair below. Provisioning ref unchanged (pinned kit 1:14.0.0-1ubuntu1.1, LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; no provisioning in this dispatch).
- Corrective checkpoint attested by primary (literal attestation below, verbatim): pair sha256 f99be59125cb042ead1000c16bc0418e7b716ae55223a2d48baa085cefa8183a (cmp exit 0, 604734/604734; log `../logs/external-checkpoint-copy-corrective-step16.log`""" + f" sha256 {freeze_log_sha}" + """); this recheck receipt is produced only after that attestation; supersedes 7d06bb25… pair.
- Fix history (stable key `104-DIRECT-OPT-2/free-path-attribution`): first observed at first CHECK n=1/3 (confirmed; no earlier fix/recurrence — key absent from status history before correction, verified by corrective DO); fixes applied: 1 (n=2 corrective DO: observation-step16.md corrected free-path attribution + do-report binding only); last recurrence: none yet (pending this recheck); escalation: n/a (first fix). Evidence-tooling first failures from the original freeze (runner ELF parser 116/118 ×3, verifier token 44/45, probe regex 18/20 — all preserved *-first-failed.log, candidate unchanged at fixes) are unchanged history, not recurrences of this key.
- Frozen corrected candidate (source-bound; product files hash-identical to the n=1 freeze, only the comparative report attribution changed):
""")
    parts.append("\n"+ATTESTATION+"\n\n")
    parts.append("""- Corrected candidate files:
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""
- What changed in corrective DO (n=2) and what did not:
  - CHANGED: `observation-step16.md` — the free-path attribution formerly at lines 220–222 now states that on the measured success path `.resume` bypasses the free in BOTH variants (frame alive after resume_end(done=1)) and the frame is freed by the subsequent `.destroy` of the same handle (O0 dyn.free path of `.destroy`; O2 simplified `.destroy`), bound to `run-step16-run-001.log:595–615,670–695` (disassembly) and `:1155–1160` (resume_end→destroy→frame_free_classified matched=1 trace). Previous n=1 report preserved byte-identical as `observation-step16-n1-superseded.md` sha256 0420a4fa…cdf.
  - CHANGED (binding only): `do-report-step16.md` — corrective-DO section + updated observation binding (no erroneous attribution was present there); otherwise identical content.
  - UNCHANGED: host.cpp, both IRs, both objects, both executables, fixture, all raw logs (runs 118/118 ×3, verify 45/45, wrong-seed probe 20/20, compat PASS) — hashes above equal the n=1 freeze hashes. No new runs were performed for the correction.
- Retained runtime evidence pointers (unchanged files; recheck re-binds the corrected report to them):
  - logs/run-step16-run-001.log / -002.log / -003.log — 118/118 PASS each exit 0: IR 17924→5784 B, object 3568→2120 B, .text 1031→293 B, coroutine symbols 935→236 B; measured frame 100 allocations / 4000 requested bytes per 100 successful reads per variant per run (1 / 40 B per read); layout 40 B align 8; caller offsets inside suspend_read.
  - logs/verify-step16.log — 45/45 PASS (no product rerun at original freeze; its observation-hash bindings refer to the superseded n=1 snapshot — the recheck should treat the corrected observation hash above as current and the *-n1-superseded.md hash as the preserved prior).
  - logs/probe-wrongseed-step16.log — 20/20 PASS; logs/compat-step16.log + logs/task-start-compat-step16.log — PASS (vs HEAD 978340b21… and cumulative vs a35bd10c…, confined to .pdca/).
- Prior CHECK and clarification, exact and verbatim inline (pinned files above; reproduced from those files byte-for-byte):

### Prior CHECK report (check-report-step16-r1.md)

""")
    parts.append(prior_check.rstrip()+"\n\n")
    parts.append("### Clarification (check-clarification-step16-r1.md)\n\n")
    parts.append(clarification.rstrip()+"\n\n")
    parts.append("""- Git policy (frozen for this dispatch): NO commit before recheck acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only after acceptance (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d484ed11affeCbGBy5MbeHk0pF. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits (unchanged): one generated target/workload/seed/toolchain; indirect call, native stack, timing isolated from I/O, full #104 matrix and #105 remain open and unmeasured; ASan not run (see original brief).
""")
    parts.append(PROCEED+"\n\n")
    parts.append("<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert check_md.rstrip() in text, "check.md not verbatim-complete"
    assert all(s.strip() in text for s in sections), "a coder section missing verbatim"
    assert prior_check.rstrip() in text and clarification.rstrip() in text, "prior CHECK/clarification not verbatim inline"
    assert ATTESTATION in text and PROCEED in text, "attestation/proceed missing"
    assert text.rstrip().endswith("<!-- end CHECK handoff -->"), "end marker not last"
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)} status_sha256={h1}")
    return 0
if __name__=="__main__": sys.exit(main())
