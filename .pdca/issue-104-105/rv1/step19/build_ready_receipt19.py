#!/usr/bin/env python3
"""Assemble Step 19 READY CHECK receipt from exact sources (no transcription
except the literal primary attestation supplied by the driver):
complete check.md verbatim + applicable pdca-coder sections verbatim +
boundary PLAN verbatim + cycle brief. Verifies the attested freeze pair
and frozen candidate pins BEFORE writing; holds (exit 1, no write) on
any mismatch. End marker is the last line. Packaging only: status,
candidate and counters untouched, no reruns."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step19"
OUT=STEP+"/check-receipt-step19-ready.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783"
HEAD="0cac535ee3db86f8ab8969e720f68cd8e31b8f04"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step19-boundary.md"
FREEZE_LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step19.log"
ORIGINALS={
 WT+"/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
PINS={
 "src/host.cpp":"42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721",
 "run_stack.py":"a9ab972476b788e139a7afe7195764f57b91a3ffeca4f24be80528ec7e7e0f3d",
 "verify_step19.py":"e82f505c2b41e26214905dc91c2ea1c3d0a626463c6c609138a2b085888e222f",
 "probe_wrongseed.py":"696930c504bee98ac9e2c563d42064bbfa10c1d5f536d08f04beac2a775432ab",
 "collect_compat19.py":"0d324f1c1d974d681c1735fc300947434439e64d8c180c94cf0d160f04428062",
 "build_packet19.py":"f01ff4af6fb5c5fa428a8643cf4c608262615fa2436eb06d2f13994ce207ced6",
 "observation-step19.md":"798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109",
 "do-report-step19.md":"aae29010273a3aed920f2656f565e718729f4ee9d090de80113d1362008c917a",
 "check-packet-step19-pending-attestation.md":"2683bdd174d0473850569fb371120c019f5b3f9eea991585ab5a46fede39409b",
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
 "logs/run-step19-run-002-first-failed.log":"a45dc8ad7cb81638a17a0d53c19000c647096412af9dc36d0084747fe8df82ab",
 "logs/run-step19-run-003-first-failed.log":"54ef93a4742fcf5516133e3a7f2ef7fa0206faa0e93f55738613c2358fbeb744",
 "logs/verify-step19.log":"75c58a06768fd83021b24318f2eef41e0bd7d59dd0f9b7719d3277cd9798efb0",
 "logs/verify-step19-first-failed.log":"ab2618dc6094d8f8202d8eaea195fe55c33a874a09abb2fc245a52bd90d8cc00",
 "logs/probe-wrongseed-step19.log":"b7e31d381ae619999274365e3a4e03cc0d1f8e672305f702e2244c5d03014741",
 "logs/compat-step19.log":"9a7f7ea04c1b2a300b6d198eeb222972120a1db422320ddc9824f3cb4b5d1fba",
 "logs/task-start-compat-step19.log":"71de72bc0fc2b42efee89cc0d324f577ad929e33210379fee436060a8bdb029d",
 "logs/compat-step19-first-failed.log":"c353cc73a9e5bad287bc9d6ddf022c83905968976ef97bc1b4bbd441c3008f35",
 "logs/task-start-compat-step19-first-failed.log":"1368af0f911a9c3394cdb0f9294685010b17e8b911e42edcd04eab06adba642f",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-19 freeze checkpoint pair (N=19/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step19.log`)
- cmp exit 0; sizes 746852/746852; mtimes 2026-12-27 20:05:58 +0500 / 20:06:02 +0500.
- Git: ahead 1 (step-18 local commit 0cac535ee, not pushed); only status file modified-uncommitted; no step-19 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 6ef35be5…9e215783, superseding 11525daf… pair.

Proceed with independent CHECK of the frozen step-19 candidate (static estimates + observed native-stack peaks per phase across all 8 cells — entry 72–104 B, resume 56–120 B, destroy 8–120 B; persistent frame reported separately 40/72 B alignment 8; internal malloc/free contributions and upper bounds explicitly NOT established, peaks are NOT worst case — as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    if os.path.exists(OUT):
        print(f"HOLD output already exists: {OUT}",file=sys.stderr); return 1
    errs=[]
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXT)!=PAIR_SHA: errs.append(f"external sha {sha(EXT)}")
    cmp_rc=subprocess.run(["cmp",STATUS,EXT],capture_output=True).returncode
    if cmp_rc!=0: errs.append(f"cmp exit {cmp_rc}")
    if os.path.getsize(STATUS)!=746852 or os.path.getsize(EXT)!=746852: errs.append("pair sizes")
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8": errs.append("plan sha")
    for p,h in ORIGINALS.items():
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"original {p}")
    fl=open(FREEZE_LOG).read() if os.path.exists(FREEZE_LOG) else ""
    if PAIR_SHA not in fl or "RESULT=PASS" not in fl or "cmp" not in fl: errs.append("freeze log binding")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    st=open(STATUS).read()
    if "Step 19 candidate FROZEN pending attestation" not in st: errs.append("status frozen marker missing")
    if "Phase: DO   Cycle: 19   Plan revision: r1   Attempt: 1/3" not in st: errs.append("status counters marker missing")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract_coder(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD coder sections {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 19 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=19/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n"+ATTESTATION+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 19 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 19 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append("""mode: candidate

- Receipt kind: Step 19 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step19-pending-attestation.md` sha256 2683bdd174d0473850569fb371120c019f5b3f9eea991585ab5a46fede39409b preserved unchanged in place).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783, == external copy, cmp exit 0 — attested above)
- Evidence root (Step 19): .pdca/issue-104-105/rv1/step19/
- Form/scope: pdca-incremental campaign issue-104-105, Step 19 only; overlay pdca-coder; ONE comparative native-stack report for entry, resume and destroy on the same eight generated matrix variants with controlled completion without file I/O. Per phase separately: static estimate in bytes bound to generated machine code with analysis boundary stated, and observed peak of additional same-thread native-stack depth relative to pre-call baseline. Persistent frame size/alignment reported separately for the corresponding variant and never substitutes dynamic data. Observed peak is NOT a proven worst case. Compilation, startup, inter-phase wait and other threads' stacks excluded. No improvement threshold; conclusions limited to the verified x86_64-pc-linux-gnu stand. Full separate accounting of real-read costs, handwritten LOC, libuv worker-pool caveat, ABI conclusions/recommendation/integration estimate and sync baseline #62 remain #104 remainder; #105 not opened.
- Treatment definition (exact): common input = accepted Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (gen17 CoroEarly->CoroSplit->CoroElide->CoroCleanup already applied; pre sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; gen17 sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638). O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`; O2 = `opt -passes=default<O2>` then same llc at `-O2`; objects/IR byte-identical to Step 17 canonical run-001 (pins below). Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; no provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror -mno-red-zone step19/src/host.cpp <variant.o> -Wl,--wrap,malloc -Wl,--wrap,free -o <exe>` (no -luv; -mno-red-zone and --wrap are declared Step 19 host choices, generated object unchanged). Canonical exe run-001 (byte-identical across runs 001-003): host-o0 sha256 0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41 (30632 B), host-o2 sha256 42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22 (30448 B). Execution per cell identical and sequential: `<exe> 63 500 2000 <direct|indirect> <small|large>` (seed 63, warmup 500, measured 2000); order O0(direct/small,direct/large,indirect/small,indirect/large) then O2(same). Conditions recorded per run log (uname x86_64, cpu, loadavg before/after).
- Measured-site construction: synchronous host main thread (single thread), no file argument. Per iteration: reset + one-time resolve_target + point-count snapshot OUTSIDE phase windows; ENTRY window flag set immediately before the entry call statement (direct call_entry_direct_small/large or indirect call_entry_indirect(selected_fn,...) in generated object) — ramp: malloc(frame 40/72 via __wrap_malloc), coro.begin, large 8x adapter_live_word, coro.save, hook adapter_submit_read (silent, returns 0, NO uv_fs_read), coro.suspend return (done_before=0, submit_source=HOOK=3). Then pending check + yield acknowledgement + single hook publish (tag=1, count=15, first_byte='h'=104, payload `hook-step19-ok\\n` in operation record) OUTSIDE all windows. RESUME window: exactly one adapter_resume_or_destroy(handle,false); continuation getters tag/count/first x1, validation, large term recomputation + 1 adapter_live_checksum, adapter_store_result_valid=true (done_after=1). DESTROY is its own separate window after the done-check: exactly one adapter_resume_or_destroy(handle,true) (destroy_count=1). One STACK printf per iteration AFTER destroy (between iterations, outside windows). Peaks of entry/resume/destroy are recorded separately and NEVER summed.
- Dynamic method (exact, DO-owned): baseline_sp per phase = RSP read in main immediately before that phase's call statement (printed per iteration as entry/resume/destroy_baseline_sp; runner checks all three equal within an iteration and constant within the process, and min_sample_sp == baseline-depth). Named host functions on the covered path (__wrap_malloc, __wrap_free, adapter_submit_read, adapter_live_word, adapter_live_checksum, adapter_outcome_tag, adapter_outcome_count, adapter_copied_first_byte, adapter_store_result_valid, adapter_cleanup_request_once, adapter_publish_submit_rejected) call probe_sample(point) as FIRST statement: reads RSP (in this exe the instruction `movq %rsp,%r8|%r9` sits right after endbr64, sample_alloc=0 statically verified for all 11 points in both variants), and while a phase flag is active records depth=baseline_sp-sampled_RSP into iter/total/point maxima and counts. Host asserts per-iteration point deltas (points_ok) and runner asserts totals: malloc_wrap=free_wrap=submit=tag=count=first=store=1, live_word 8 (large)/0, live_checksum 1/0, cleanup_once=publish_rejected=0 per iteration on the covered path. Measurement influence on depth: sampled functions have frame_alloc=0 and no stack-moving prologue before the sample in this exe (statically checked), so probes add instructions/time only, no stack depth at sample points; wrappers tail-jmp to __real_malloc/__real_free (PLT), adapters are leaf no-call bodies (disasm-checked). No timing is claimed in Step 19.
- Static method (bound to the same exe artifacts): frame_alloc(F) = RSP decrease from F entry to first callq/unconditional jmp/ret in `llvm-objdump -d` layout order (push=8, sub rsp imm; pop/add negative), parsed from THIS executable (full tables + min_rsp_disp + call targets in run logs). Chain depth to a sampled callee's entry = 8 per call level (return address; tail-jmp levels inherit the caller's return address and add 0) + sum of caller frame_allocs along the covered path. Own-function frame vs whole-chain estimate are distinguished (own frames: O0 direct caller 8, indirect caller 24, ramp small/large 56/56, .resume 40/88, .destroy 40/88, helper 8; O2 direct 8, indirect 8, ramp 40/40, .resume 40/104, .destroy 0/0 tail-jmp-free, helper 0 tail-jmpq; all sampled host functions 0 — both variants, from exe). Below-RSP scan over listed functions: no negative disp(%rsp) operand (minima >=0 or none) and no mov %rsp,%rbp frame in generated chain functions; host compiled -mno-red-zone so host locals move RSP. Async signal delivery stack use is outside the synchronous chain and is not sampled (measured calls raise no signals).
- DO-observed results (claims to judge): measured per-iteration depths are CONSTANT per cell/phase (min=median=p10=p90=p99=max, stdev 0, n=2000 measured and same in 500 warmup, identical across 3 runs) and EQUAL the static chain depths to sampled-callee entry: O0 direct small entry 88 / resume 72 / destroy 72, O0 direct large 88/120/120, O0 indirect small 104/72/72, O0 indirect large 104/120/120, O2 direct small 72/56/8, O2 direct large 72/120/8, O2 indirect small 72/56/8, O2 indirect large 72/120/8 bytes. Per-point maxima equal the phase value for sampled points of that phase (entry: malloc_wrap/submit/live_word; resume: tag/count/first/live_checksum/store; destroy: free_wrap).
- Unknown contributions NOT recorded as zero (explicit): entry_total = table value + UNKNOWN_malloc (additional depth inside libc __real_malloc after __wrap_malloc tail-jmp entry; additional >=0, upper bound UNKNOWN, never written as 0); destroy_total = table value + UNKNOWN_free likewise. Resume on the covered successful path: sampled adapters are leaf frame-0 no-call functions in this exe, so additional depth beyond their entry is proven 0 by disassembly for those bodies (a covered zero from code, distinct from an unknown contribution). Points cleanup_once/publish_rejected have count 0 on the covered path: NO sample exists for them, no maximum is claimed (the host's printed initial 0 for unsampled points is not an observed depth). Observed peaks are NOT proven worst cases.
- Uncovered/alternate paths (analysis boundary): entry submit-rejected branch (cleanup/publish/store in ramp when submit<0) not executed with hook 0; O0 .resume cleanup/free branch present in code but not taken on the covered path (its depth-to-free-entry would be the same resume-frame arithmetic plus UNKNOWN_free); O0 destroy-before-completion validation branch inside .destroy not executed in this sequence (destroy follows completed resume with empty slot0 -> free path); separate .cleanup bodies exist at O0 and are absent as symbols at O2 and are not entered as separate functions on covered paths (destroy-window point counts confirm no adapter calls there). Real uv_fs_read/libuv/libc-interior stack depths are NOT measured.
- Indirect ENTRY proof: call_entry_indirect in the measured exe is a single `callq *%rax` at O0 and O2 with no direct target call (objdump in run logs); runtime selected_fn_ptr equals the chosen ramp address (HOST_START) and repeats in every STACK line of indirect cells; direct callers call their ramp directly. Resume dispatch via generated helper frame slots (O0 call *(%rax)/*8(%rax) / O2 tail jmpq *(%rdi,%rsi,8)) is a separate path counted only inside resume.
- Counters (from status): Cycle N=19, Plan revision r=1, Attempt n=1/3, contract rv1. Step 18 closed N=18/r=1/n=3/3 (ACT completed, accepted, commit 0cac535ee3db86f8ab8969e720f68cd8e31b8f04); Steps 1-18 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 19 candidate — no product defect recorded (formal runs 437/437 x3). Evidence-tooling first failures preserved, candidate exe/source hashes unchanged at each fix: (1) runner first pass 433/437 — parser only recognized `mov %rsp,%r8` samples, live_word/store use %r9; logs/run-step19-run-00X-first-failed.log x3 preserved, exe sha256 before/after identical (host-o0 0cbc6526..., host-o2 42723b97...), rerun 437/437; (2) verifier first pass 257/259 — its sample_at_entry check wrongly included generated adapter_resume_or_destroy (not a sampled host function); logs/verify-step19-first-failed.log preserved, verifier only fixed, rerun 257/257; (3) compat first pass FAIL — pin typo for step9/gen.cpp in collect script only; logs/compat-step19-first-failed.log + task-start twin preserved (accepted-artifact hashes inside were already matching), rerun PASS. Campaign defect history (incl. closed Step 16/17/18 keys) preserved in status; no recurrence in this step.
- Criteria sources (exact refs): Step 19 boundary PLAN `.pdca/issue-104-105/rv1/plan-step19-boundary.md` sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8 (104-STACK-1..3, from 104-O1/104-O3; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 18 @0cac535ee3db86f8ab8969e720f68cd8e31b8f04 (step18 host sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; step18 observation sha256 6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a) and Step 17 @89882b0c507611050b570f3dcdaafe3db48c3c90 (`step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; `step17/ir/post-lowering.ll` sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; `step17/ir/pre-lowering.ll` sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; `step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; Step 15 hook host `step15/src/host.cpp` sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 11525daf447c36bad0467cbb15164a31c7fea66b5c9a0ef787f26b1053e31314 (cmp exit 0, 729015/729015; log `../logs/external-checkpoint-copy-boundary-step19.log`), superseded as current record by the attested freeze pair above. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen candidate (Step 19, source-bound; run-001..003 IR/objects/executables byte-identical by sha256, o0/o2 objects+IR identical to Step 17 canonical run-001):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step19-run-001.log / -002.log / -003.log — per run: opt/verify exits 0 both variants; llc exits 0; object inspections (llvm-nm -S/-u, llvm-objdump -dr, llvm-readobj --sections) exit 0; host builds exit 0 with recorded argv (g++ -O2 -mno-red-zone + --wrap malloc/free, no -luv); exe nm defined includes __wrap_malloc/__wrap_free, exe nm-u has no uv_* and has malloc/free via __real_*; exe objdump -d exit 0 with static_frame_alloc_exe / static_sample_alloc_exe / static_min_rsp_disp_exe / static_call_targets_exe tables and per-cell static_chain terms; 8 cell executions exit 0: checks 437/437 each. Raw per-iteration STACK lines (entry/resume/destroy depths, three baseline SPs, three min sample SPs, ok, points_ok, handle, selected_fn_ptr, done flags, result_valid, counts) embedded in command records — 2500 lines per cell process (500 warmup + 2000 measured), nothing dropped. Header stats per cell recomputed by runner from measured lines (quantile = linear interpolation at q*(n-1); all depth stats constant).
  - Static results (from exe in run logs, independently re-parsed by verifier): own frames O0 direct caller 8, indirect caller 24, ramp 56/56, .resume 40/88, .destroy 40/88, helper 8; O2 direct 8, indirect 8, ramp 40/40, .resume 40/104, .destroy 0/0, helper 0; sampled host functions frame 0 and sample_alloc 0 at both variants; no negative disp(%rsp) in chain functions; ramp calls __wrap_malloc + adapter_submit_read (+8x adapter_live_word large); resume calls tag/count/first/store (+checksum large); destroy O0 calls __wrap_free, O2 tail-jmps __wrap_free; helper O0 callq *(%rax)/*8(%rax), O2 jmpq *(%rdi,%rsi,8); .cleanup bodies present O0 only and not entered on covered paths.
  - Persistent frame layout (runner-checked in IR): small 40B/align8, large 72B/align8 both variants; malloc retained in ramps at 40/72 — heap frame, reported separately from native-stack depths.
  - logs/probe-wrongseed-step19.log — semantic probe (expected-negative): seed 0 (expected byte 41 != hook 'h'=104) for O0/direct/large, O2/indirect/small, O2/indirect/large gives host exit 1, RESULT=FAIL_HOOK_STACK_PAIRS, zero confirmed pairs, generated result_valid=0 with resume_count=1/destroy_count=1, and the single iteration's depths equal that cell's static values (88/120/120; 72/56/8; 72/120/8); 18/18 PASS.
  - logs/verify-step19.log — 257/257 PASS (exit 0), no stack reruns: pin hashes, cross-run byte-identity vs Step 17 canonical, independent exe objdump static-frame re-parse + chain formulas, STACK recount (counts, all-ok/points, depths==independent static, baseline equality + min-SP arithmetic, live counts, summary point counts/totals/samples, header-stats recomputation tolerance 0.11 float formatting), nm-u no-uv re-read, first-failed preservation checks, probe/compat PASS. logs/verify-step19-first-failed.log — preserved 257/259 verifier-logic first pass.
  - logs/compat-step19.log — backward-compatible vs HEAD 0cac535ee...: exit 0 PASS, touches confined to status + step19/, no test/src/production touches, accepted Step 9/10/15/17/18 product hashes unchanged. logs/compat-step19-first-failed.log (+ task-start twin) — preserved pin-typo first pass.
  - logs/task-start-compat-step19.log — cumulative from a35bd10c...: exit 0 PASS; 18 commits (Steps 1-18); 772 tracked paths confined to .pdca/, no violations; ignored step19 inputs 34 at compat recording (count is at that log's recording time).
  - Versions/target in run logs: g++ 11.4.0 (host), kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1), uname x86_64 WSL2, AMD Ryzen 7 5800HS; selection per formal run = 2 opt + 2 verify + 2 llc + 8 object inspections + 2 host builds + 2 exe nm + 2 exe nm-u + 2 exe objdump + 8 executions of 2500 iterations (no stale executable, no zero-selection; vacuous-run guard: denominator 2000 confirmed measured iterations + depth==static asserted per cell/phase, point counts asserted per iteration by host and in totals by runner).
  - DO method notes: Step 19 is the successor measurement context to Step 18 (same generated targets, same hook-after-acknowledgement discipline, synchronous no-libuv context) with only declared host changes: fixed-point RSP probes, -mno-red-zone, --wrap malloc/free; silent adapters keep printf cost outside phase windows (STACK printed between iterations); Context7 (/websites/gcc_gnu_onlinedocs_gcc, extended asm output operands) consulted before first use of inline asm RSP reads; --wrap is the accepted Step 17 technique (Context7 GNU ld gave no match; binding proven by executed point counts).
  - Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
  - Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47fd0cfdffe1kkEOxFOcoOW9v. CHECK independence is the driver's to verify from trusted run metadata.
  - Known limits: observed peaks are maxima over sampled points on the covered successful path only (seed 63, hook completion, this stand), NOT proven worst cases over all paths/inputs; libc malloc/free interior depths and their upper bounds are UNKNOWN (not 0); alternate branches listed above are statically bounded as stated but not dynamically measured; real-read (uv_fs_read/libuv worker) stack depths not measured; async signal stack use not sampled; results under this toolchain/ABI/host only, x86_64-pc-linux-gnu. Full per-read cost accounting, handwritten LOC + libuv worker-pool caveat, ABI conclusions/recommendation/integration estimate and sync baseline #62 remain #104 remainder; #105 not opened. Step 19 dir ~61MB bounded (three PASS run logs + three first-failed duplicates ~10.4MB each).
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    lines=text.splitlines()
    assert lines[-1]=="<!-- end CHECK handoff -->", lines[-1]
    assert check_md.rstrip() in text, "check.md verbatim missing"
    assert plan_text.rstrip() in text, "plan verbatim missing"
    assert ATTESTATION in text, "attestation missing"
    assert "mode: candidate" in text
    for h,s in sections:
        assert s.rstrip() in text, f"coder section missing {h}"
    for n,d in files.items():
        assert d in text, f"hash missing {n}"
    for p,h in ORIGINALS.items():
        assert h in text, f"original hash missing {p}"
    assert PAIR_SHA in text
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={hashlib.sha256(disk.encode()).hexdigest()} sections={len(sections)} pair_sha={PAIR_SHA} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
