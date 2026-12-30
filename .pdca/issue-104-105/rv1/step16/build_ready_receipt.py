#!/usr/bin/env python3
"""Assemble Step 16 READY CHECK receipt from exact sources (no transcription):
complete pdca/references/check.md verbatim + pdca-coder sections (verbatim
heading-to-heading) + Cycle brief incl. literal primary attestation.
HOLD (exit 1, no write) if the freeze pair hash differs from the attestation.
Packaging only: candidate/status/counters untouched, no tests run."""
import hashlib, os, subprocess, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
OUT=os.path.join(STEP,"check-receipt-step16-ready.md")
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_SHA="7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4"
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-16 freeze checkpoint pair (N=16/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step16.log`)
- cmp exit 0; sizes 594844/594844; mtimes 2026-12-27 18:36:05 +0500 / 18:36:12 +0500.
- Git: ahead 1 (step-15 local commit 978340b21, not pushed); only status file modified-uncommitted; no step-16 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 7d06bb25…02a4ffe4, superseding dcf4d2a8… pair."""
PROCEED="""Proceed with independent CHECK of the frozen step-16 candidate (O0 vs O2 on a direct call of one generated coroutine, 3 series, identical real read in both variants; coroutine machine code 935→236 bytes; measured in BOTH variants: 1 frame allocation and 40 requested bytes per successful read, layout 40 bytes alignment 8; indirect call and stack NOT measured — out of step scope). No commit before acceptance; no push/PR without fresh approval."""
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
    if not (h1==h2==ATTESTED_SHA and cmp_rc==0 and sizes==(594844,594844)):
        print(f"HOLD mismatch: source_sha={h1} external_sha={h2} cmp_exit={cmp_rc} sizes={sizes} expected={ATTESTED_SHA} 594844/594844",file=sys.stderr)
        return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"ERROR extracted {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    rel=["src/host.cpp","build/run-001/o0.ll","build/run-001/o2.ll","build/run-001/o0.o","build/run-001/o2.o","build/run-001/host-o0","build/run-001/host-o2","build/run-001/input.txt","observation-step16.md","do-report-step16.md","check-packet-step16-pending-attestation.md","run_compare.py","verify_step16.py","probe_wrongseed.py","collect_compat.py","collect_task_start_compat.py","open_status.py","logs/run-step16-run-001.log","logs/run-step16-run-002.log","logs/run-step16-run-003.log","logs/run-step16-run-001-first-failed.log","logs/run-step16-run-002-first-failed.log","logs/run-step16-run-003-first-failed.log","logs/verify-step16.log","logs/verify-step16-first-failed.log","logs/probe-wrongseed-step16.log","logs/probe-wrongseed-step16-first-failed.log","logs/probe-opt-llc-step16.log","logs/probe-smoke-step16.log","logs/compat-step16.log","logs/task-start-compat-step16.log"]
    files={n:sha(os.path.join(STEP,n)) for n in rel}
    if any(v=="MISSING" for v in files.values()):
        print("HOLD missing candidate file",file=sys.stderr); return 1
    freeze_log_sha=sha(WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step16.log")
    parts=[]
    parts.append("# CHECK receipt — Step 16 READY (freeze checkpoint pair attested by primary)\n")
    parts.append("Status of this receipt: frozen candidate; freeze checkpoint pair attested by primary (literal attestation in Cycle brief below). Ready for driver routing to independent CHECK. Candidate and status are preserved unchanged by this packaging (no status/product/counter change, no tests run here).\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 16 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: candidate

- Receipt kind: Step 16 candidate freeze (READY; freeze pair attested by primary, literal attestation below).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root (Step 16): .pdca/issue-104-105/rv1/step16/
- Form/scope: pdca-incremental campaign issue-104-105, Step 16 only; overlay pdca-coder; ONE comparable O0/O2 pair for a direct call of the already-working generated coroutine: identical real direct read/workload/target (fixture 20 bytes, seed 67, offset 0) and explicit real coroutine lowering in both variants (common accepted Step 9 post-lowering input, CoroEarly/Split/Elide/Cleanup already applied there), actual coroutine optimization at the stated level in both (treatment = opt IR pipeline level + llc level on the generated module; O0 object plus O2 host alone is NOT the comparison and is not claimed as one), successful result via the seed saved in the frame before suspension (generated validate inside the single resume). IR/machine-code/generated-code-size comparison over identically defined scopes, retained spills/inlining/elision only where proved. Runtime frame metric: actually executed frame allocations and requested frame bytes per successful read in repeated post-warmup runs (denominator/population/limits defined; startup/compiler/other categories excluded by construction). Persistent frame layout size/alignment reported separately from the runtime metric and from native stack (out of scope). No timing-isolated-from-I/O claim, no full-matrix claim; indirect call and native-stack measurement remain open. Accepted Step 9 generator/IR, Step 10 object and Step 15 host/provenance preserved unchanged; work only in isolated step16/. #105 not opened.
- Treatment definition (exact): common input step9 post-lowering IR sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df. O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`. O2 = `opt -passes=default<O2>` then same llc at `-O2`. Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; no provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror step16/src/host.cpp <variant.o> -o <exe> -luv -Wl,--wrap,malloc -Wl,--wrap,free` (host -O2 is a fixed background constant, not the treatment). Execution identical: `<exe> build/run-00X/input.txt 67 20 100` (warmup 20, measured 100). Supplementary cross llc objects (O0-IR at llc -O2, O2-IR at llc -O0) are recorded per run but NOT executed and make no execution claim.
- Frame metric definition: denominator = successful reads (every per-iteration condition incl. generated result_valid=true) with iteration >= warmup in the same process. A frame allocation is a wrapped (--wrap,malloc, statically linked objects only) malloc during the synchronous suspend_read window whose returned pointer equals that iteration's frame handle; requested bytes = its size argument. Snapshot at first measured iteration excludes startup/warmup; shared-library internals are unwrapped/excluded. matched=0 would be printed explicitly with the window candidate list and cross-checked against the object's malloc reference (in this candidate matched=1/40B on every iteration, so no zero case arose).
- Counters (from status; verify against it): Cycle N=16, Plan revision r=1, Attempt n=1/3, contract rv1. Step 15 closed N=15/r=1/n=1/3 (ACT completed, accepted, commit 978340b2195bb5cee1ff4d907aa5d6066cce2027); Steps 1–15 history and historical STOP/retrospective-campaign.md preserved.
- Defect history: Step 16 candidate — no candidate defect (formal runs 118/118 ×3). Evidence-tooling first failures preserved, candidate unchanged at each fix: (1) runner ELF parser e_shoff offset 116/118 ×3 (logs/run-step16-run-00X-first-failed.log); (2) verifier substring token false positive on "synchronous" 44/45 (logs/verify-step16-first-failed.log); (3) wrong-seed probe KV regex missing digits 18/20 (logs/probe-wrongseed-step16-first-failed.log). Campaign history preserved in status.
- Criteria sources (exact refs): Step 16 boundary PLAN `.pdca/issue-104-105/rv1/plan-step16-boundary.md` sha256 f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39 (104-DIRECT-OPT-1..3; derived from 104-O1/O2, 104-ST3, 104-E3 in scout-issue-104 refs above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 15 @978340b2195bb5cee1ff4d907aa5d6066cce2027 (`step15/src/host.cpp` sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4, unchanged; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; its input `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; accepted verdict `step15/check-report-step15-accepted.md` sha256 4b5fb3064185b6461f88300b2c6342ab35357dc64e01a9c5523e759c2ad45328; retrospective `step15/retrospective-step15.md` sha256 dc7687f9f50553f5692720cf73f8a0c60b1e8b6522a00f6969c2915dae9e8974; Step 6 ownership-model acceptance not revised).
- Boundary checkpoint attested by primary: pair sha256 dcf4d2a8f5f1aec150ec19acca035f36039e76ec623c49907c0e9b39d73bae42 (cmp exit 0, 573868/573868; mtimes 2026-12-27 18:28:37 +0500 / 18:28:40 +0500; log `../logs/external-checkpoint-copy-boundary-step16.log`); supersedes 626835e2… pair. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14; LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools). No provisioning in this step.
- Freeze checkpoint attested by primary (literal attestation below, verbatim): pair sha256 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4 (cmp exit 0, 594844/594844; log `../logs/external-checkpoint-copy-freeze-step16.log`""" + f" sha256 {freeze_log_sha}" + """); this ready receipt is produced only after that attestation; supersedes dcf4d2a8… pair.
""")
    parts.append("\n"+ATTESTATION+"\n\n")
    parts.append("""- Frozen candidate (Step 16, source-bound; run-001 files identical across runs 001–003 by sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step16-run-001.log / -002.log / -003.log — per run: opt exits 0 + verify exits 0 for both IRs; llc exits 0 both objects (+ labelled supplementary cross objects, not executed); pinned-kit inspections (llvm-nm -g/-u/-S, llvm-readobj --sections, llvm-objdump -d, llvm-size) exit 0; identical host builds exit 0; identical executions (warmup 20 + measured 100) exit 0: checks 118/118 each. Key per-variant numbers (identical every run): IR 17924B (O0, sha256 95624b05…) vs 5784B (O2, b1e887f9…); object 3568B (ea72e7f6…) vs 2120B (b711a61c…); .text 1031B vs 293B; coroutine symbol sum (suspend_read/.resume/.destroy/.cleanup) 935B (199/227/262/247) vs 236B (132/99/5/absent); module function sum incl helpers 984B vs 250B; measured frame allocations 100/100 successful reads and 4000 requested bytes per variant per run (1.000000 and 40.000000 per read, all sizes 40, zero variance); frame-free matched 100 measured; caller offset inside suspend_read (O0 32<199, O2 26<132).
  - Per-iteration trace (every iteration, both variants): iteration_begin → suspend_read_call_begin → adapter_submit_read_begin/returned(rc=0, LIBUV, offset=0) → suspend_read_returned(done=0, direct_call=1) → frame_allocation_classified(matched=1, requested_size=40, candidate_count=1, overflow=0) → yield_confirmed → read_callback(result=20) → read_bytes_copied(20) → read_cleanup(1) → outcome_published(tag=1) → resume_begin → generated tag/count/first getters → adapter_store_result_valid(1) inside resume → resume_end(done=1) → buffer_reusable → destroy(1) → frame_free_classified(matched=1) → iteration_complete(ok=1). Snapshot event at iteration 20 binds measured delta to summary; runner recomputes numerator/denominator from events independently of host summary.
  - IR observations (in run logs, rechecked by verifier): frame type identical both variants `{void(Frame*)*, void(Frame*)*, i8*, i8*, i32, i1}`; malloc(40) resolved in both IRs (O0 via zext %size.ext, O2 literal tail call) and undefined malloc/free in both objects (no allocation elision); 3 spill stores in ramp and seed reload in resume in both (spills retained); O2 merges/eliminates the separate .cleanup body (destroy = single tail free), resumers table and devirt trigger absent at O2 (present/absent as recorded); adapter_coro_done/adapter_resume_or_destroy remain separate defines in both (no helper inlining claimed); no coro body calls / no presplit in either variant IR.
  - Frame layout (separate from runtime metric): offsets 0/8/16/24/32/36, size 40 bytes, alignment 8 (computed by verifier from the IR type + datalayout; corroborated by dereferenceable(40) and malloc argument 40 in both). Not native stack usage; allocator overhead not claimed.
  - logs/probe-wrongseed-step16.log — semantic probe on run-001 executables: seed 0 (expected byte 41 ≠ 'l') gives real 20-byte read but generated store=false, exit 1 expected-negative, 0 successful reads, frame allocation of the failed iteration still matched=1/40B, per-read q6 sentinel -1 DEN=0 (undefined, not zero); 20/20 PASS.
  - logs/verify-step16.log — 45/45 PASS (exit 0), no product rerun: cross-run IR/object identity, layout computation 40/8, ELF .text parse, cleanup/resumers presence pattern, run-log event recounts (240 frame events matched=1/40 per log, 240 iteration_complete ok), probe/compat bindings, host wrap/handle anchors, no clock API tokens in host.
  - logs/probe-opt-llc-step16.log (exploratory, not candidate) — pinned-kit opt/llc matrix on the accepted input incl. legacy-shorthand equivalence of -O2 output and cross llc sizes; logs/probe-smoke-step16.log — tiny-count smoke (2+3) both variants + wrong-seed smoke, exit 0 recorded.
  - logs/compat-step16.log — backward-compatible vs HEAD 978340b21…: exit 0 PASS, tracked touches confined to status, no test/src/production touches, accepted step diffs (incl. Step 15 host, Step 10 object, Step 9 product files) empty.
  - logs/task-start-compat-step16.log — cumulative from a35bd10c…: exit 0 PASS; 15 commits (Steps 1–15); 584 tracked paths confined to .pdca/, no sensitive paths; uncommitted tracked = status only; ignored step16 inputs 61 at recording.
  - Versions/target in run logs: g++ 11.4.0, libuv 1.43.0, uname -m x86_64, kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1); selection per formal run = 2 opt + 2 verify + 2 primary llc + 2 supplementary llc + 12 inspections + 2 host builds + 2 executions of 120 direct reads (no stale executable, no zero-selection).
- DO method notes: the Step 16 host reuses the accepted Step 15 success-path discipline (single suspend_read call, single resume transition, generated validate from spilled seed, exactly-once cleanup/destroy) and adds (a) bounded repetition chaining the next direct read only after callback+cleanup+resume+destroy of the previous, and (b) --wrap accounting classified retroactively by handle-pointer equality inside the ramp window (caller offset cross-checked against the linked suspend_read symbol). Context7 (/llvm/llvm-project v14) supplied the opt default-pipeline and llc forms before first use; GNU ld --wrap form confirmed by local ld --help. No new libuv API beyond the accepted Step 15 surface.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d484ed11affeCbGBy5MbeHk0pF. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: one generated target, one 20-byte workload at offset 0, one seed, loop-thread serialization, one toolchain — indirect call comparison, native stack measurement, full #104 matrix (two ABI-compatible targets with different live state, sync baseline #62, ABI conclusions for an unknown target), timing isolated from I/O, and all of #105 remain open and are not claimed; ASan not run for this step (--wrap conflicts with sanitizer malloc interposition; object uninstrumented) with the substitute bindings above.
""")
    parts.append(PROCEED+"\n\n")
    parts.append("<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert check_md.rstrip() in text, "check.md not verbatim-complete in assembled text"
    assert all(s.strip() in text for s in sections), "a coder section missing verbatim"
    assert ATTESTATION in text and PROCEED in text, "attestation/proceed missing"
    assert text.rstrip().endswith("<!-- end CHECK handoff -->"), "end marker not last"
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)} status_sha256={h1}")
    return 0
if __name__=="__main__": sys.exit(main())
