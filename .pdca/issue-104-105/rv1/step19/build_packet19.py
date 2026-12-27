#!/usr/bin/env python3
"""Assemble Step 19 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + applicable pdca-coder sections verbatim +
boundary PLAN verbatim + cycle brief. NOT a ready receipt: no primary
freeze attestation yet (status freeze + external copy happen after).
Verifies frozen candidate pins BEFORE writing; holds on mismatch.
End marker is the last line."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step19"
OUT=STEP+"/check-packet-step19-pending-attestation.md"
HEAD="0cac535ee3db86f8ab8969e720f68cd8e31b8f04"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step19-boundary.md"
SES="ses_d47fd0cfdffe1kkEOxFOcoOW9v"
PINS={
 "src/host.cpp":"42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721",
 "run_stack.py":"a9ab972476b788e139a7afe7195764f57b91a3ffeca4f24be80528ec7e7e0f3d",
 "verify_step19.py":"e82f505c2b41e26214905dc91c2ea1c3d0a626463c6c609138a2b085888e222f",
 "probe_wrongseed.py":"696930c504bee98ac9e2c563d42064bbfa10c1d5f536d08f04beac2a775432ab",
 "collect_compat19.py":"0d324f1c1d974d681c1735fc300947434439e64d8c180c94cf0d160f04428062",
 "observation-step19.md":"798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109",
 "do-report-step19.md":"aae29010273a3aed920f2656f565e718729f4ee9d090de80113d1362008c917a",
 "build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 "build/run-001/o2.ll":"6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b",
 "build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 "build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 "build/run-001/host-o0":"0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41",
 "build/run-001/host-o2":"42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22",
 "logs/run-step19-run-001.log":"f67b92c20f47b34cd1dd716697f74122693cb325ac11c57b464ec40a1a490f4e",
 "logs/run-step19-run-002.log":"f83d12ba2892a89e770f665926aaa4eae94d26f59f2512073547768691e71916",
 "logs/run-step19-run-003.log":"737e59c1b2aadeb959ae38e2dea610ae9c2e67a12374751e04cbffd139ec6bdf",
 "logs/run-step19-run-001-first-failed.log":"33ac822558684b87d08b3364950ee0fe000eed44ee67ac613b799b4534aa98ab",
 "logs/verify-step19.log":"75c58a06768fd83021b24318f2eef41e0bd7d59dd0f9b7719d3277cd9798efb0",
 "logs/verify-step19-first-failed.log":"ab2618dc6094d8f8202d8eaea195fe55c33a874a09abb2fc245a52bd90d8cc00",
 "logs/probe-wrongseed-step19.log":"b7e31d381ae619999274365e3a4e03cc0d1f8e672305f702e2244c5d03014741",
 "logs/compat-step19.log":"9a7f7ea04c1b2a300b6d198eeb222972120a1db422320ddc9824f3cb4b5d1fba",
 "logs/task-start-compat-step19.log":"71de72bc0fc2b42efee89cc0d324f577ad929e33210379fee436060a8bdb029d",
 "logs/compat-step19-first-failed.log":"c353cc73a9e5bad287bc9d6ddf022c83905968976ef97bc1b4bbd441c3008f35",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract_coder(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append((h,i))
    out=[]
    for h,s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append((h,"".join(lines[s:e]).rstrip()+"\n"))
    return out
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel} {sha(p) if os.path.exists(p) else 'MISSING'}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract_coder(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD coder sections {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK packet — Step 19 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 19 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 19 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 19 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 0cac535ee3db86f8ab8969e720f68cd8e31b8f04.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 19): .pdca/issue-104-105/rv1/step19/.
- Counters (from status): N=19, r=1, n=1/3; contract rv1. Step 18 closed N=18/r=1/n=3/3 @0cac535 preserved. Defect history: none for Step 19 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 19 only, overlay pdca-coder. ONE comparative native-stack report for entry/resume/destroy on the same eight generated matrix variants with controlled completion without file I/O. Persistent frame (40/72B align 8) reported separately, never as stack. Total read costs, handwritten LOC, libuv worker-pool caveat, ABI conclusions/recommendation and sync baseline #62 remain #104 remainder; #105 not opened.
- Treatment (exact): common input accepted Step17 post-lowering sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; O0=`opt -passes=default<O0>`+`llc -O0`, O2=`opt -passes=default<O2>`+`llc -O2` (pic x86_64-pc-linux-gnu), pinned LLVM14 absolute paths with LD_LIBRARY_PATH caveat for extracted tools; objects/IR byte-identical to Step17 canonical (pins below). Host (step19/src/host.cpp) identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror -mno-red-zone host.cpp <obj> -Wl,--wrap,malloc -Wl,--wrap,free`, no -luv; seed=63 warmup=500 measured=2000; cell order O0(direct/small,direct/large,indirect/small,indirect/large) then O2 same; sequential processes, one main thread. Canonical exe: host-o0 sha256 0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41 (30632 B), host-o2 sha256 42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22 (30448 B), byte-identical across runs 001-003.
- Hook: adapter_submit_read returns 0 source=HOOK, never calls uv_fs_read; no file in argv; executable/object undefined symbols contain no uv_*; LIBUV_CALLED_TOTAL=0/READ_CALLBACK_TOTAL=0 asserted per cell. Publish happens AFTER pending acknowledgement (yield_confirmed), writes tag=1 count=15 first='h' payload `hook-step19-ok\\n` into the operation record.
- Dynamic method (DO claims; CHECK judges): per phase, baseline_sp = RSP in main immediately before the phase call statement (same thread); flag+iter_max set/reset before call, cleared immediately after return. Sampled host functions (__wrap_malloc/__wrap_free and adapter_*) read RSP as first statement (after endbr64, sample_alloc=0 verified in this exe) and record depth=baseline_sampled_RSP difference, point counts/maxima while flag active. Excluded: reset/resolve, done-checks, ack/publish between phases, printf between iterations, compilation/startup, other threads (none). Per-iteration entry/resume/destroy depths are printed (baselines and min_sample_sp included per line) and never summed. Point counts per iteration asserted by host (points_ok) and by runner totals: malloc_wrap=free_wrap=submit=tag=count=first=store=1, live_word 8/0, live_checksum 1/0, cleanup_once=publish_rejected=0 on the covered successful path.
- Static method (bound to same exe): frame_alloc(F) = RSP decrease from F entry to first call/unconditional-jmp/ret in llvm-objdump -d layout order (push=8, sub rsp imm); chain depth to sampled-callee entry = 8 per call level (tail-jmp inherits, +0) + caller frame_allocs on covered path. Own-function frames and whole-chain depths are reported separately in observation/run logs. Below-RSP scan: no negative disp(%rsp) operand in listed generated/host functions in exe; host built -mno-red-zone; no mov rsp,rbp frame in generated chain functions.
- DO-observed results (claims to judge): measured depths (min=median=p10=p90=p99=max, stdev=0, n=2000/cell, identical in warmup and across 3 runs) EQUAL static chain depths to sampled-callee entry: O0 direct small 88/72/72, O0 direct large 88/120/120, O0 indirect small 104/72/72, O0 indirect large 104/120/120, O2 direct small 72/56/8, O2 direct large 72/120/8, O2 indirect small 72/56/8, O2 indirect large 72/120/8 bytes (entry/resume/destroy). Per-point maxima equal the phase value for sampled points of that phase.
- Unknowns NOT recorded as zero (required): entry_total = table value + UNKNOWN_malloc (additional depth inside libc __real_malloc after __wrap_malloc tail-jmp entry; lower bound 0, upper bound unknown); destroy_total = table value + UNKNOWN_free likewise. Resume covered path: sampled adapters are leaf frame-0 no-call bodies in this exe, so additional depth beyond their entry is proven 0 for those bodies (covered zero from disassembly, distinct from unknown). Unsampled points cleanup_once/publish_rejected (count 0 on covered path) have NO observed maximum (host printed initial 0 is not a depth) and none is claimed. Observed peak is NOT a proven worst case.
- Uncovered/alternate paths (boundary of both methods): entry submit-rejected branch (not taken with hook 0); O0 .resume cleanup/free branch present in code but not taken on covered path; O0 destroy-before-completion validation branch (sequence here destroys after completed resume, slot0 empty -> free path); separate .cleanup bodies exist at O0 and are absent as symbols at O2, not entered as separate functions on covered paths. Real uv_fs_read/libuv/libc-interior depths are not measured.
- Indirect ENTRY proof: call_entry_indirect in measured exe has single `callq *%rax` at O0/O2, no direct target call; runtime selected_fn_ptr equals chosen ramp ptr in every STACK line; resume dispatch via helper frame slots (O0 call slots / O2 tail jmpq table) is a separate path inside resume only.
- Criteria sources: boundary PLAN inline above (104-STACK-1..3; from 104-O1/104-O3). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - logs/run-step19-run-001/002/003.log — 437/437 PASS each (opt/llc/nm/objdump exits, host builds with wrap+mno-red-zone, static frame tables + chain terms per cell, 8 cells exit 0, raw STACK lines with baselines/point-ok + recomputed stats; denominators 2000 confirmed measured iterations/cell). logs/run-step19-run-001-first-failed.log (+002/003 first-failed) — runner parser first pass 433/437 (sample register %r9), candidate exe hashes unchanged.
  - logs/verify-step19.log — 257/257 PASS independent recomputation from artifacts (pins, exe objdump static frames, all raw STACK lines, header stats, point totals; no stack reruns). logs/verify-step19-first-failed.log — verifier's own 257/259 (required sample in generated helper), candidate unchanged.
  - logs/probe-wrongseed-step19.log — 18/18 expected-negative (generated result_valid=false, exit 1, zero confirmed, depths equal static on the failed iteration).
  - logs/compat-step19.log, logs/task-start-compat-step19.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (18 commits, 772 paths .pdca-only, ignored step19 = 34 at compat recording). logs/compat-step19-first-failed.log — compat script pin typo first pass, accepted artifacts unchanged.
  - observation-step19.md / do-report-step19.md — method definitions, own-frame vs chain tables, per-phase unknown segments, uncovered branches, limits, reproduction.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for h,s in sections: assert s.rstrip() in text, h
    for n,d in files.items(): assert d in text, n
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} sections={len(sections)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
