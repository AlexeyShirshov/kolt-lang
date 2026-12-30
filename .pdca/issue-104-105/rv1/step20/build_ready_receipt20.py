#!/usr/bin/env python3
"""Assemble Step 20 READY CHECK receipt from exact sources (no transcription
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
STEP=WT+"/.pdca/issue-104-105/rv1/step20"
OUT=STEP+"/check-receipt-step20-ready.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b"
HEAD="931e353f53a6879b3202f5ff6c87d1bf0952717e"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step20-boundary.md"
FREEZE_LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step20.log"
ORIGINALS={
 WT+"/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
PINS={
 "src/host20.cpp":"3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7",
 "src/alloctrace.c":"56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a",
 "run_alloc20.py":"6f7175a35a990a62aabe7c42d72cda5fb617f91dbe7e499ce0f968106e966b53",
 "verify_step20.py":"31caeb5990240084767cef89c1300d0678548d1d764da70065e4885d12651e48",
 "probe_semantics20.py":"6f4a96fe0fad015672140b0e4aa0aff64df9d6575efbac42c89cd579c51f1c99",
 "collect_compat20.py":"d6c9a25becb3a3a51099f6476b9c2ad294fa1d3d35c6e9df1575cfa8f067efd9",
 "build_packet20.py":"d4e947fc765f1fbc20e4abb220ae11a42bba0184aff2711c9e9a9bd5c4b2fd30",
 "probes/worker_probe.cpp":"47e27844e20a03f6e6712cacac23d4be9b6589b76076cd452b9bbb24d7cb8f8a",
 "observation-step20.md":"0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f",
 "do-report-step20.md":"8b40c012828e06443c0d2098255346e24f3a03cbaea3cb722f1cdb80e3c4dea6",
 "check-packet-step20-pending-attestation.md":"c41a42af95f5902b34b267184c2845f5e6437f5b02e23f01394e68b19bddcaac",
 "build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 "build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 "build/run-001/host20":"38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1",
 "build/run-001/alloctrace.so":"bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4",
 "build/run-001/trace.bin":"d2a9f6d53e7f77718683336c524d0636209b273401e33999042f66107857d8f6",
 "build/run-002/trace.bin":"1e2694783b7bd38819f8222b93ca3e4932d84f7fda8b18e43a30dacf471a090a",
 "build/run-003/trace.bin":"5b7a9bab2799ea4770fdb42c5097809f0a40a888e7b82261b87a8ad9246ef150",
 "logs/run-step20-run-001.log":"4ae4edf7d403b4084a37a781f206b58facd88eddd398c42c39e3654f74138125",
 "logs/run-step20-run-002.log":"2c4350bb08ac573350ed0d1ccce065c5fd1ff3cd28212cdbb1704cc71bd93e00",
 "logs/run-step20-run-003.log":"d2c4bceced81443760cd74a04db0dcfb9207229cadea08180e33c3de6ec8278a",
 "logs/run-step20-run-001-first-failed.log":"52f0668549c3799516711badb452d483ef16a96b6a2316eb7acaaa551d3c9497",
 "logs/run-step20-run-001-first-failed-v2.log":"37496ca35e20988f77cc0ffd5cb4c7b492e9d7b1a692b74e16a53ea2dff1fc4d",
 "logs/run-step20-run-001-first-failed-v3.log":"63481e0ba00b55ec9e9b82b725752a49218d6f87225507853468a94726c6f783",
 "logs/verify-step20.log":"24131ef60604b7f7358707bd380e1f97dea5d41f2520c4f9a183cab7c7265102",
 "logs/probe-semantics-step20.log":"b02869e616a7756120452a1236212558703ddd2e8ad635bb14c434a48629afec",
 "logs/probe-semantics-step20-first-failed.log":"7d8d68ad35b9f90eaf14e96d844bb410ab9a826e5325184b0787d976901bbcf1",
 "logs/compat-step20.log":"714bf22b03c1321ec0820d305aa6e0f45a932f9e704a285755eecd894ae5dae3",
 "logs/task-start-compat-step20.log":"c5d4133b8689a489ae715be2b78db01a2b79a18850d59faa04ed45965370a402",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-20 freeze checkpoint pair (N=20/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-freeze-step20.log`)
- cmp exit 0; sizes 782570/782570; mtimes 2026-12-27 20:25:08 +0500 / 20:25:10 +0500.
- Git: ahead 1 (step-19 local commit 931e353f5, not pushed); only status file modified-uncommitted; no step-20 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to c692ecd5…20628e8b, superseding 98ca691b… pair.

Proceed with independent CHECK of the frozen step-20 candidate (separate allocation accounting on real reads, O0/direct/small: 3 series × 100 successful reads after warmup — exactly 1 frame allocation and 40 requested bytes per read; for request/buffer/adapter/libuv no new allocations registered within the observed interception window — reported as zero within coverage, explicitly NOT proof of absence of calls outside interception; total counted once, no double-counting — as reported). No commit before acceptance; no push/PR without fresh approval."""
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
    if os.path.getsize(STATUS)!=782570 or os.path.getsize(EXT)!=782570: errs.append("pair sizes")
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f": errs.append("plan sha")
    for p,h in ORIGINALS.items():
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"original {p}")
    fl=open(FREEZE_LOG).read() if os.path.exists(FREEZE_LOG) else ""
    if PAIR_SHA not in fl or "RESULT=PASS" not in fl or "cmp" not in fl: errs.append("freeze log binding")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    st=open(STATUS).read()
    if "Step 20 candidate FROZEN pending attestation" not in st: errs.append("status frozen marker missing")
    if "Phase: DO   Cycle: 20   Plan revision: r1   Attempt: 1/3" not in st: errs.append("status counters marker missing")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract_coder(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD coder sections {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 20 READY (freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=20/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n"+ATTESTATION+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 20 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 20 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append("""mode: candidate

- Receipt kind: Step 20 candidate freeze, READY for CHECK (freeze pair attested above; pending packet `check-packet-step20-pending-attestation.md` sha256 c41a42af95f5902b34b267184c2845f5e6437f5b02e23f01394e68b19bddcaac preserved unchanged in place).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b, == external copy, cmp exit 0 — attested above)
- Evidence root (Step 20): .pdca/issue-104-105/rv1/step20/
- Form/scope: pdca-incremental campaign issue-104-105, Step 20 only; overlay pdca-coder; ONE reproducible separated allocation report for successful real uv_fs_read through the generated coroutine in the single accepted O0/direct/small configuration from Step 17 (repeated post-warmup series; denominator = completed successful measured reads; compilation/startup/warmup excluded). No savings threshold. Comparison against the Step 17 frame-only result only under matching conditions/definitions. Mandatory #104 remainder (handwritten LOC split for IR generation vs runtime glue, libuv worker-pool caveat, ABI conclusions and GO/NO-GO with integration estimate, sync baseline #62) stays open; #105 not opened.
- Treatment definition (exact): common input = accepted Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (pre sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; gen17 sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638). O0 = `opt -passes=default<O0>` + verify + `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`; o0.ll/o0.o byte-identical to Step 17 canonical run-001 (pins below). Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; no provisioning/downloads/sudo/external new tools. Host20 build (identical all runs): `g++ -std=c++20 -O2 -Wall -Wextra -Werror step20/src/host20.cpp <o0.o> -o host20 -luv` (NO --wrap); interposer: `gcc -O2 -g -fPIC -shared -fno-omit-frame-pointer -Wall -Wextra -Werror step20/src/alloctrace.c -o alloctrace.so -ldl -lpthread`; canonical artifacts (byte-identical across runs 001-003): host20 sha256 38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1 (24136 B), alloctrace.so sha256 bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4 (47200 B). Execution per run sequential: `LD_PRELOAD=<alloctrace.so> ALLOC_TRACE_PATH=<build/run-00X/trace.bin> <host20> <input.txt> 67 20 100` (seed 67, warmup 20, measured 100; fixture `libuv-host-step2-ok\\n` 20 B, first byte = seed+41).
- Scenario per iteration (claimed): ITER_BEGIN (preparation incl. field reset + buffer memset) -> call_entry_direct_small -> ramp frame malloc -> adapter_submit_read (SUBMIT_BEGIN/END around uv_buf_init+uv_fs_read; rc in mark) -> coro.suspend return (RAMP_RETURN done_before=0) -> YIELD/stage INFLIGHT -> uv_run worker completion -> CALLBACK_BEGIN result=20 -> REQ_CLEANUP_BEGIN/END (uv_fs_req_cleanup) -> OUTCOME tag=1 count=20 -> RESUME_BEGIN/END (done_after=1, generated store=true) -> DESTROY_BEGIN/END (frame freed) -> ITER_COMPLETE ok=1 read_n=20. Exactly one resume/destroy/cleanup per iteration (host counters + mark sequence asserted by runner). uv_fs_open before iteration 0 and uv_fs_close after the last iteration are OUTSIDE the per-read boundary (once per process; their events sit in whole-process traces outside windows and enter no category). Warmup iterations 0-19 excluded by SNAPSHOT mark at iteration=20; denominator = ok=1 iterations >=20 = 100/run (equals host SUCCESSFUL_MEASURED_READS).
- Accounting means (exact, DO-owned): LD_PRELOAD interposer intercepts PLT malloc/calloc/realloc/free/memalign/aligned_alloc/posix_memalign/valloc/pvalloc/strdup/strndup/reallocarray process-wide (executable, libuv loop thread, libuv worker threads, libc, others — unlike Step 17 --wrap, libuv-internal PLT calls are visible). Records are 136B entries (seq, kind, func, requested size [calloc/reallocarray = nmemb*size], ptr/oldptr, tid, iteration/stage [TLS for host thread, atomic globals inherited by workers], caller0/caller1/caller2, plus MODULE header records from dl_iterate_phdr). caller0 = exact wrapper return address (__builtin_return_address(0) in the noinline interposed function) because generated ramp code has no .eh_frame and backtrace() skips it (observed in preserved first-failed iterations); caller1/caller2 from backtrace() are trusted by the classifier only when caller0 is non-executable. Emission under spinlock (seq order == file order); thread-local reentrancy guard; dropped counter exported: 10 at SNAPSHOT, unchanged at HOST_END in every run (0 added after snapshot; the 10 are startup/warmup coverage). Host emits marks only in-window (weak symbols, no printf/std::string/exception allocation in the loop; summary printf after HOST_END) and allocates no heap per read by construction (single static Op in BSS). Interposer adds backtrace+write work per event (timing not measured or claimed; sizes/success unaffected — all 360 iterations succeed under preload).
- Classification (partition, exactly one category per allocation event; frees inherit the producing allocation's category by pointer, realloc removes oldptr): (1) frame — caller0 in exe inside symbol suspend_read_small AND ptr==handle of that iteration; (2) request — caller0 in libuv at a uv_fs_read bufs heap-copy return site (nbufs>4 branch); (3) buffer — exe caller AND ptr==embedded Op buffer; (4) libuv — caller0 in libuv, or caller1 in libuv when caller0 is non-exe (loop/worker sublabel by tid); (5) adapter — exe caller in adapter_*/host window functions; (6) unattributed — everything else (libc-internal without libuv frame, instrumentation, other modules, ramp-other). Shared storage counted once: the frame event is counted once (host storing the handle is not a second allocation); the uv_buf_t copy libuv makes by memcpy into the request is not an allocation; Op/request/buffer embedding is one reused storage, listed structurally once and never added to requested bytes.
- DO-observed results (claims to judge): measured per successful read in EACH run (and pooled 300): frame alloc=1.000000, requested bytes=40.000000, free=1 (sublabel ramp+32, phase entry_pre_submit); request alloc=0 bytes=0; buffer 0/0; adapter 0/0; libuv 0/0; unattributed-in-windows 0/0. Spread degenerate: every measured iteration in every run has frame=1x40B and zeros elsewhere (runner spread tables; verifier recomputes). Warmup context (not in denominator): frame 20x40B per run, other categories 0. No calloc/realloc/memalign/strdup-class events recorded in measured windows at all. No event with tid != loop_tid exists in any whole-process trace (verifier). Frame requested bytes = malloc size argument; glibc usable chunk size, frame layout size (40B/align8 per accepted Step 17 for the byte-identical object) and peak RSS are NOT claimed and do not substitute requested bytes.
- Structural embedding (claimed, HOST_START in run logs + libuv disassembly in run logs): static Op sizeof=1704 (BSS, one per process); read_req uv_fs_t sizeof=440 @offset 480 (open_req @40, close_req @920 — same three objects reused every iteration); buffer capacity 64B @1365 (same array, memset per iteration); uv_buf_t sizeof=16 @1432 (uv_buf_init per submit); payload 20B/read is fixture length, not allocation or capacity. System libuv 1.43.0 (/lib/x86_64-linux-gnu/libuv.so.1.0.0 sha256 553416c6997adcb8b61eb6a15747736f5deccc6a79e5dca0e7747ba96703c750): uv_fs_read disassembly shows nbufs<=4 branch (cmp $0x4,%r8d) memcpy'ing bufs into embedded req+0x178 (our nbufs=1), heap bufs copy only in the nbufs>4 branch (callsite present; return offsets logged), threadpool queue node embedded @req+0x168.
- Zero vs unobservable (explicit): request/buffer/adapter/libuv zeros are measured zeros WITHIN the interposed PLT coverage, for request/buffer additionally forced by embedded/reused storage on this call path (nbufs=1 embedded branch; static Op). Explicitly NOT observed (unknown, never recorded as zero): glibc-internal allocations that never cross a PLT entry point (internal-allocator users incl. stdio buffer growth inside libc), ld.so internals, pthread internals and thread stacks (mmap), mmap allocations generally; a libuv allocation through a libc intermediary deeper than caller1 would land in unattributed (conservative gap; none occurred in windows); reentrant-capture drops before SNAPSHOT (10, startup/warmup — unattributed by construction, excluded by the snapshot boundary); submit-rejected/generated-cleanup branch allocations (not taken on the covered success path; generated-cleanup count=0); whole-process startup/open/close/threadpool-init allocations (present outside windows, excluded by the declared boundary). Worker execution: the tid performing pread is NOT directly logged; the claim is bounded to (a) no worker-tid PLT allocation/free events anywhere in the three traces, (b) the positive-control probe below proving off-loop INFLIGHT allocations are observable, (c) libuv threadpool queueing structure in disassembly.
- Semantic probes (claimed): (1) worker positive control — spawned thread mallocs 1234B and 77B while stage=INFLIGHT/iter=0; both events observed with tid != loop tid, stage=2, iter=0 (mechanism sees the exact worker situation); (2) wrong-seed seed=0 — host exit 1 (expected-negative), 0 successful iterations, ITER_COMPLETE ok=0, frame allocation 40B still observed; (3) no-preload — same host exit 0 RESULT OK with trace file absent (absence is unobservable, never a measured zero).
- Comparison with Step 17 frame-only (context only, not equivalence): same byte-identical o0.o, fixture, seed and warmup/measured counts; Step 17 frame = 1 allocation/read, 40 requested bytes/read, ramp caller offset 32 via --wrap ramp-window classification; Step 20 uses interposer + RA0/handle classification and a declaredly different host (static Op, marks-only window). Numerical coincidence under different definitions is context, not a control; no pooling across definitions.
- Counters (from status): Cycle N=20, Plan revision r=1, Attempt n=1/3, contract rv1. Step 19 closed N=19/r=1/n=1/3 (ACT completed, accepted, commit 931e353f53a6879b3202f5ff6c87d1bf0952717e); Steps 1-19 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: Step 20 candidate — no product defect recorded (formal runs 73/73 x3). Pre-freeze tooling iterations preserved, final candidate byte-identical across runs: (1) first run FAIL — interposer compile error (atomic_int64_t in C) left preload missing (host ran trace-less); logs/run-step20-run-001-first-failed.log preserved; (2) second pass FAIL — caller0 taken from backtrace pointed into the interposer itself; logs/run-step20-run-001-first-failed-v2.log preserved; (3) third pass FAIL — backtrace skipped the frame-less generated ramp (caller attributed to call_entry_direct_small), fixed by exact __builtin_return_address(0) caller0; logs/run-step20-run-001-first-failed-v3.log preserved; (4) probe semantics first pass FAIL — probe's own KV parser on a combined line (probe printf split afterwards); logs/probe-semantics-step20-first-failed.log preserved. Campaign defect history (incl. closed Step 16/17/18 keys) preserved in status; no recurrence in this step.
- Criteria sources (exact refs): Step 20 boundary PLAN `.pdca/issue-104-105/rv1/plan-step20-boundary.md` sha256 450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f (104-READ-ALLOC-1..3, from 104-E3/104-ST3; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 19 @931e353f53a6879b3202f5ff6c87d1bf0952717e (step19 host sha256 42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721; step19 observation sha256 798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109) and Step 17 (`step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; `step17/ir/post-lowering.ll` sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; `step17/ir/pre-lowering.ll` sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; `step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; Step 18 host `step18/src/host.cpp` sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; Step 15 hook host sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 98ca691b40a7d51902acef7046ba29265e420e67ef0821ae6c8381f4cd756252 (cmp exit 0, 763660/763660; log `../logs/external-checkpoint-copy-boundary-step20.log`), superseded as current record by the attested freeze pair above. Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen candidate (Step 20, source-bound; runs 001-003 IR/object/exe/interposer byte-identical by sha256, o0.ll/o0.o identical to Step 17 canonical run-001):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs and binary traces, not summaries):
  - logs/run-step20-run-001.log / -002.log / -003.log — per run: tool versions (llvm-config/opt/llc 14.0.0 with LD caveat, g++ 11.4.0, gcc, python3), opt/verify/llc exits 0, object inspections (llvm-nm -S/-u, llvm-objdump -dr) exit 0, direct-small caller shape in object disassembly, libuv uv_fs_read disassembly structure checks (nbufs<=4 cmp, embedded bufs @0x178, heap-callsite return offsets), interposer+host builds exit 0 with recorded argv (no --wrap), exe nm/ldd records, host run exit 0 (seed=67 warmup=20 measured=100; HOST_START structural sizes/offsets; summary KV incl. TRACE_DROPPED), binary trace build/run-00X/trace.bin persisted, measured/warmup category tables, phase split, per-iteration spread, dropped-at-snapshot/host-end values; checks 73/73 each. Vacuous-run guard: denominator asserted three ways (host KV, trace ITER_COMPLETE ok count, window count) and raw-event partition recount vs classifier sums.
  - logs/run-step20-run-001-first-failed.log (+v2/v3) — preserved pre-freeze tooling failures (interposer build atomic type + missing preload; backtrace caller0 indexing; backtrace skipping the frameless ramp). Final candidate after fixes is byte-identical across runs 001-003.
  - logs/verify-step20.log — 58/58 PASS (exit 0), no read reruns: independent recomputation from the three binary traces with the verifier's own classifier (totals per category, warmup frame, denominator, dropped zero after snapshot, worker-tid census over whole traces), pin hashes, cross-run byte-identity of exe/so/object/IR, runner-log MEASURED-line and analysis.json agreement, libuv embedded-branch re-check, probe-log and worker-trace reparse.
  - logs/probe-semantics-step20.log — 13/13 PASS: worker positive control (off-loop tid, stage=INFLIGHT iter=0, sizes 1234/77 observed), wrong-seed expected-negative (host exit 1, ok=0, frame 40B observed), no-preload (host exit 0 OK, TRACE_PRESENT=0, trace absent). logs/probe-semantics-step20-first-failed.log — preserved probe-parser first pass.
  - logs/compat-step20.log — backward-compatible vs HEAD 931e353f...: exit 0 PASS, touches confined to status + step20/, no test/src/production touches, accepted Step 9/10/15/17/18/19 product hashes unchanged.
  - logs/task-start-compat-step20.log — cumulative from a35bd10c...: exit 0 PASS; 19 commits (Steps 1-19); 814 tracked paths confined to .pdca/, no violations; ignored step20 inputs 43 at compat recording (count is at that log's recording time).
  - DO method notes: Context7 consulted before code — glibc (/websites/sourceware_glibc_manual_html_node: backtrace/backtrace_symbols_fd safety, dladdr/dl_iterate_phdr module ranges, dlsym RTLD_NEXT interposition) and libuv (/libuv/libuv: uv_fs_read async threadpool semantics, uv_fs_req_cleanup deallocates only libuv-owned memory). Time/suspend-resume duration is not measured or claimed (retained Step 18 timing evidence is separate and not reused); sequential single-read-at-a-time workload only.
  - Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
  - Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d47ebe0bdffe3nyH6tkkxyjWyr. CHECK independence is the driver's to verify from trusted run metadata.
  - Known limits: zeros are bounded by interposed PLT coverage (non-PLT glibc/ld/pthread/mmap allocations unobservable — listed above, never written as measured zeros); caller1 attribution depth limited (caller2 recorded, unused); pre-snapshot reentrant drops (10) unattributed, zero added after snapshot proven by counter; worker pread tid not directly logged (bounded claim + positive control + disassembly queue structure); rejected/error branch allocations not covered; whole-process/startup/open/close/threadpool-init allocations outside the per-read boundary are excluded by definition, not zero in process; results under this toolchain/libuv 1.43.0/ABI/host only, x86_64-pc-linux-gnu, one sequential read at a time. Handwritten LOC, ABI conclusions/GO-NO-GO and sync baseline #62 remain #104 remainder; #105 not opened. Step 20 dir ~2.1MB bounded at observation time (packaging adds this receipt).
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
