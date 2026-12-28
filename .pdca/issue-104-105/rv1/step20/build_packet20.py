#!/usr/bin/env python3
"""Assemble Step 20 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + applicable pdca-coder sections verbatim +
boundary PLAN verbatim + cycle brief. NOT a ready receipt: no primary
freeze attestation yet (status freeze + external copy happen after).
Verifies frozen candidate pins BEFORE writing; holds on mismatch.
End marker is the last line."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step20"
OUT=STEP+"/check-packet-step20-pending-attestation.md"
HEAD="931e353f53a6879b3202f5ff6c87d1bf0952717e"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step20-boundary.md"
SES="ses_d47ebe0bdffe3nyH6tkkxyjWyr"
PINS={
 "src/host20.cpp":"3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7",
 "src/alloctrace.c":"56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a",
 "run_alloc20.py":"6f7175a35a990a62aabe7c42d72cda5fb617f91dbe7e499ce0f968106e966b53",
 "verify_step20.py":"31caeb5990240084767cef89c1300d0678548d1d764da70065e4885d12651e48",
 "probe_semantics20.py":"6f4a96fe0fad015672140b0e4aa0aff64df9d6575efbac42c89cd579c51f1c99",
 "collect_compat20.py":"d6c9a25becb3a3a51099f6476b9c2ad294fa1d3d35c6e9df1575cfa8f067efd9",
 "probes/worker_probe.cpp":"47e27844e20a03f6e6712cacac23d4be9b6589b76076cd452b9bbb24d7cb8f8a",
 "observation-step20.md":"0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f",
 "do-report-step20.md":"8b40c012828e06443c0d2098255346e24f3a03cbaea3cb722f1cdb80e3c4dea6",
 "build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 "build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 "build/run-001/host20":"38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1",
 "build/run-001/alloctrace.so":"bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4",
 "build/run-001/trace.bin":"d2a9f6d53e7f77718683336c524d0636209b273401e33999042f66107857d8f6",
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
    if sha(PLAN)!="450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f": errs.append("plan sha")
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
    parts.append("# CHECK packet — Step 20 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 20 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 20 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 20 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 931e353f53a6879b3202f5ff6c87d1bf0952717e.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 20): .pdca/issue-104-105/rv1/step20/.
- Counters (from status): N=20, r=1, n=1/3; contract rv1. Step 19 closed N=19/r=1/n=1/3 @931e353 preserved. Defect history: none for Step 20 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 20 only, overlay pdca-coder. ONE reproducible separated allocation report for successful real uv_fs_read through the generated coroutine in the single accepted O0/direct/small configuration from Step 17. Mandatory #104 remainder (handwritten LOC split, libuv worker-pool caveat text, ABI/GO-NO-GO conclusions, sync baseline #62) stays open; #105 not opened.
- Treatment (exact): common input accepted Step17 post-lowering sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; O0=`opt -passes=default<O0>` + verify + `llc -O0` (pic x86_64-pc-linux-gnu), pinned LLVM14 absolute paths with LD_LIBRARY_PATH caveat for extracted tools; o0.ll/o0.o byte-identical to Step17 canonical run-001 (pins below). Host20 (`g++ -std=c++20 -O2 -Wall -Wextra -Werror host20.cpp o0.o -o host20 -luv`, NO --wrap) identical in all runs; seed=67 warmup=20 measured=100; sequential processes. Canonical exe sha256 38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1 (24136 B), alloctrace.so sha256 bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4 (47200 B), byte-identical across runs 001-003.
- Scenario per iteration (claimed): ITER_BEGIN (preparation incl. field reset + buffer memset) -> call_entry_direct_small -> ramp frame malloc -> adapter_submit_read (SUBMIT_BEGIN/END around uv_buf_init+uv_fs_read rc) -> coro.suspend return (RAMP_RETURN done_before=0) -> YIELD/stage INFLIGHT -> uv_run worker completion -> CALLBACK_BEGIN result=20 -> REQ_CLEANUP (uv_fs_req_cleanup) -> OUTCOME tag=1 count=20 -> RESUME (done_after=1, generated store=true) -> DESTROY (frame freed) -> ITER_COMPLETE ok=1. uv_fs_open before iteration 0 and uv_fs_close after the last iteration are OUTSIDE the per-read boundary (once per process); warmup iterations 0-19 excluded by SNAPSHOT at iteration=20; denominator = ok=1 iterations >=20 = 100/run. Every window's 14-mark sequence is asserted by runner.
- Accounting means (DO claims; CHECK judges): LD_PRELOAD interposer alloctrace.so intercepts PLT malloc/calloc/realloc/free/memalign/aligned_alloc/posix_memalign/valloc/pvalloc/strdup/strndup/reallocarray process-wide (exe + libuv loop + libuv workers), records 136B entries (seq, func, requested size, ptr/oldptr, tid, iter/stage, caller0=exact wrapper return address, caller1/2=backtrace used only when caller0 is non-exe, module headers from dl_iterate_phdr). Host emits marks only (weak symbols; no printf/string allocation in window; static Op). seq order == file order (spinlock). Dropped-reentrant counter: 10 at SNAPSHOT, unchanged at HOST_END in every run (0 after snapshot). Classification is a partition with priority frame(ramp caller + ptr==handle) > request(uv_fs_read bufs heap-copy callsite) > buffer(ptr==embedded buffer) > libuv(caller0 libuv, or caller1 libuv when caller0 non-exe; loop/worker sublabel by tid) > adapter(exe adapter_/host caller) > unattributed; frees inherit the producing allocation's category. Shared storage counted once: frame event once by ptr==handle; uv_buf descriptor copy inside req is memcpy into embedded storage, not an allocation; Op embedding listed once structurally.
- DO-observed results (claims to judge): measured per successful read in EACH run (and pooled 300): frame alloc=1.000000/40.000000 requested bytes, frame free=1; request=0/0, buffer=0/0, adapter=0/0, libuv=0/0, unattributed in windows=0/0 (alloc/bytes). Spread degenerate: every measured iteration frame=1x40B (caller suspend_read_small+32, phase entry_pre_submit), all other categories 0. Warmup (context): frame 20x40B, others 0. No event with tid != loop tid exists in any whole-process trace. Frame free matched 1/read via ptr inheritance.
- Structural embedding (claimed, from HOST_START + libuv disassembly in run logs): static Op 1704B; read_req uv_fs_t 440B @480 (open @40, close @920, same objects reused all reads); buffer capacity 64B @1365; uv_buf_t 16B @1432; payload 20B/read is fixture length, not an allocation. System libuv 1.43.0 (/lib/x86_64-linux-gnu/libuv.so.1.0.0 sha256 553416c6997adcb8b61eb6a15747736f5deccc6a79e5dca0e7747ba96703c750): uv_fs_read with nbufs<=4 (cmp $0x4,%r8d) memcpy's bufs into embedded req+0x178 (our nbufs=1); heap bufs copy only in nbufs>4 branch (callsite present, return offsets logged); threadpool queue node embedded @req+0x168.
- Zero vs unobservable (required): zeros above are measured zeros WITHIN interposed PLT coverage, for request/buffer additionally forced by embedded/reused storage on this call path. Explicitly NOT observed by this means (unknown, not zero): glibc-internal allocations not crossing a PLT entry point (internal allocator users incl. stdio growth inside libc), ld.so internals, pthread internals/thread stacks (mmap), mmap allocations generally, libuv allocations through a libc intermediary deeper than caller1 (would fall to unattributed; none occurred in windows), allocations in submit-rejected/generated-cleanup branches (not taken on success path; generated-cleanup count=0), whole-process startup/open/close/threadpool-init allocations (outside per-read windows, present in traces, excluded by boundary). Worker execution of the read itself is libuv threadpool mechanism (embedded queue in disassembly); the tid performing pread is NOT directly logged — the claim is only that worker-tid PLT allocations in windows are zero, with a positive-control probe proving off-loop INFLIGHT allocations are observable.
- Probes: worker_probe (spawned thread mallocs 1234/77B during INFLIGHT stage -> both events observed off-loop tid, stage=2 iter=0); wrong-seed seed=0 (host exit 1 expected-negative, 0 successful, frame 40B still observed); no-preload (host exit 0 OK but trace absent = unobservable, never a measured zero).
- Comparison with Step 17 frame-only (context only): same byte-identical o0.o/fixture/seed/series; Step17 frame 1/read 40B via --wrap ramp-window, caller offset 32; Step20 definitions differ (interposer + handle/caller), host differs as declared. Not an equivalence proof; no pooling across definitions.
- Criteria sources: boundary PLAN inline above (104-READ-ALLOC-1..3; from 104-E3/104-ST3). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - logs/run-step20-run-001/002/003.log — 73/73 PASS each (llvm versions/g++ versions, opt/llc/nm/objdump exits, libuv disasm structure, interposer+host builds, host run exit 0 seed=67 warmup=20 measured=100, binary traces build/run-00X/trace.bin, measured/warmup tables, phase split, spread, dropped counters). logs/run-step20-run-001-first-failed.log (+v2/v3) — pre-freeze tooling iterations (interposer compile atomic type; backtrace caller0 wrong frame; backtrace skips frame-less ramp), final candidate byte-identical across runs.
  - logs/verify-step20.log — 58/58 PASS independent recomputation from artifacts (own classifier on traces, pins, cross-run byte identity, runner-log/analysis agreement, libuv structure; no read reruns).
  - logs/probe-semantics-step20.log — 13/13 (worker positive control off-loop INFLIGHT allocations observed; wrong-seed expected-negative; no-preload unobservable). logs/probe-semantics-step20-first-failed.log — probe parser KV line-combining bug first pass.
  - logs/compat-step20.log, logs/task-start-compat-step20.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (19 commits, 814 paths .pdca-only, ignored step20 = 43 at compat recording).
  - observation-step20.md / do-report-step20.md — boundary, accounting coverage, partition rule, structural embedding, per-category results, worker scope, explicit gaps/remainder, reproduction.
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
