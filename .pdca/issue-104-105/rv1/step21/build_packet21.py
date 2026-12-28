#!/usr/bin/env python3
"""Assemble Step 21 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim (overlay none) + boundary PLAN verbatim +
cycle brief. NOT a ready receipt: freeze status write and external
checkpoint copy happen after this packet in the same DO dispatch;
primary attestation of the pair is required before any ready receipt.
Verifies frozen candidate pins BEFORE writing; holds on mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
OUT=STEP+"/check-packet-step21-pending-attestation.md"
HEAD="7980b0696388473d53adccffede357255027e049"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step21-boundary.md"
SES="ses_d47dac4a5ffehHM0Rg3BpDJpVd"
PINS={
 "observation-step21.md":"a410c253cad4a969d0b9027b3355fda514634284770e728b432e5f8fd6c59792",
 "do-report-step21.md":"75290f25bf88fc55db3e6a3e2f5b30022e5bbd016517a66bf7c9554b2df4b094",
 "count_loc21.py":"a098df54d14cea54ab2dbcf2dfb959075e8af8890aa04eb7dbec504c8b36ea41",
 "verify_step21.py":"71c0f3fa9ae9e424efcaa04f8715ad3733829c25f9ef15208bdff29d6b96d491",
 "collect_compat21.py":"f8cf2d618f0c690405f7bd8134ff42e04026e07a906d09cf19c5bd07b182d252",
 "open_status21.py":"2e0f5964a070ecc132851b7e76a7ca1262f8182a54ae5b71e758caf2214cfd14",
 "loc-manifest21.json":"5f0abf23115046d434e5b0da67b847b750c3e661d1e579df9f893fe8d4ca4be3",
 "logs/count-loc21.log":"8351ce61c811192b533a6611413c77a00cc0d4ab9f0ac8c18bda9b356c410d35",
 "logs/verify-step21.log":"c883a71b54987cba8ebb235f571cae1b37f474816c0ad66740218cf62a6a49a4",
 "logs/compat-step21.log":"05ab3436df3e7110ef3722beac971f3e7ed5b0239b10b4a1d2929ea15aa1f398",
 "logs/task-start-compat-step21.log":"62961c6b2b355352e691bf8e73c3d109e8024bd41c5a66b1f17e999e0bd98e95",
}
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="37932025858f803ea59fe223e7e3494f59f6c5d54a5d9c1a6f6a099ae604aa59": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK packet — Step 21 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## PLAN Step 21 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 21 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing verbatim/cmdline refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 7980b0696388473d53adccffede357255027e049.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 21): .pdca/issue-104-105/rv1/step21/.
- Counters (from status): N=21, r=1, n=1/3; contract rv1. Step 20 closed N=20/r=1/n=1/3 @7980b0696 preserved. Defect history: none for Step 21 (no prior CHECK/fix/recurrence); campaign history in status preserved.
- Form/scope: pdca-incremental campaign, Step 21 only, overlay none (documentary). ONE reproducible report on 104-E4: separated handwritten LOC (IR generator vs runtime glue) for one explicitly specified accepted version of the standalone async experiment #104, plus explanation of how libuv worker-pool file I/O limits interpretation. No new product build/test, no #62 lookup (not needed for this step), no #105 work, no provisioning, no production/normal-build/existing-test changes. Mandatory #104 remainder (ABI conclusions, GO/NO-GO + integration estimate, sync baseline #62) stays open; #105 not opened before #104 completion.
- Pinned configuration (exact): accepted Step 17 O0/direct/small successful real read (host-o0 argv seed=67 warmup=20 measured=100 direct small; uv_fs_read rc=0 LIBUV, callback result=20, exactly one resume/destroy). Same byte-identical O0 ll/o reused by accepted Step 20 (12 copies across step17/step20 runs 001-003 identical to canonical run-001: o0.ll sha256 7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88, o0.o sha256 f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0).
- Pinned sources (whole accepted files, counted once each): generator `.pdca/issue-104-105/rv1/step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638 (15387 B); runtime glue `.pdca/issue-104-105/rv1/step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d (39840 B; adapter_submit_read lines 655-680 real uv_fs_read, call_entry_direct_small line 378).
- Counting rule (DO claims; CHECK judges): unit = physical non-empty code line; comment-only lines excluded; blank/comment/code partition sums to physical; scanner handles //, /* */ and string/char literals; second independent method (nonblank, not //-prefixed) must agree line-by-line on the pinned pair (no /* */ or raw strings in them, verified by counter); anchor partitions must sum to each headline. DO-observed (claims): generator 267 code (346 physical, 32 blank, 47 comment-only); glue host 858 code (943 physical, 48 blank, 37 comment-only). Partitions/range tables in observation and logs/count-loc21.log (28/28 PASS). Numbers are whole accepted Step 17 file versions, NOT a per-cell minimal slice (generator builds small+large+callers in one module; host runtime-selects modes in one file) — limitation stated in observation.
- Measurement inside glue (shown, not subtracted): --wrap accounting range lines 60-117 = 50 code lines; tracing-call lines ev(op)=32, std::printf=81, union=113 (overlap ranges); generator errs()/outs() stage lines=11 inside its headline. No glue-minus-measurement total is claimed.
- Exclusions/dedup (DO claims): excluded and shown once each with same rule — step20 host20.cpp 388 (measurement successor), step20 alloctrace.c 308 (probe), step20 probes/worker_probe.cpp 32, step18 host.cpp 386 (hook timing, no libuv), step19 host.cpp 471 (hook stack, no libuv), step15 host.cpp 1319 (predecessor), step9 gen.cpp 211 (predecessor), step11 host.cpp 531 (predecessor); python helpers of step17 shown for scale only. Emitted IR/machine excluded and shown for scale: pre-lowering.ll 295 physical/10751 B, post-lowering.ll 939/46648 B, o0.ll 932/46589 B, o2.ll 280/16070 B (other opt branch), o0.o 7200 B, host-o0 49320 B. Source vs emitted: 267 generator code lines produce that IR; output volume is not handwritten cost. Third-party LLVM/libuv/libc code excluded (API use lines count, library code does not). Dedup scan (size+sha256 under rv1/): each pinned source occurs exactly once (canonical); identical O0 ll/o copies add 0.
- Worker-pool caveat (DO claims from accepted traces): Step 17 O0/direct/small (120 iterations: submit LIBUV, pending return, callback 20, one resume, one destroy; run log PASS submit_real_libuv/pending_yield/result20/store_true) and Step 20 marks (SUBMIT rc=0, RAMP_RETURN done_before=0, CALLBACK result=20, cleanup once, resume done_after=1, destroy once; 100/run x3) prove pending return + loop-thread completion delivery order only. They do not measure submit-to-callback latency, queue wait, blocking worker call duration, file latency, or the tid executing the read; worker-tid allocation absence in Step 20 PLT coverage is not proof of no worker work. Documented mechanism (Context7 /libuv/libuv consulted this step; claims to judge): all fs operations run on the threadpool (default size 4, UV_THREADPOOL_SIZE at startup of pool use, blocking functions inside pool, loop notified); installed libuv is 1.43.0, so io_uring handoff described for >=1.45 (default reverted >=1.49) is NOT claimed for this stand; Step 20 disasm anchor: threadpool queue node embedded @req+0x168 (labeled inference there). Hook traces isolate suspend/resume only: Step 18 same generated variants with hook-only adapter_submit_read (source=HOOK, libuv_called=0, no -luv; LIBUV_CALLED_TOTAL=0 per cell; O0/direct/small median pair 64 ns entry 32/resume 32 x3 runs, timer floor 21 ns quantum ~11 ns) and Step 15 both native-hook orderings exit 0 kind no-libuv-read. Completion delivery is distinguished from I/O latency in a three-row table; full real-read time (queue+worker I/O+delivery) is unmeasured and given no value; unmeasured effects are not stated as zero and not attributed to LLVM.
- Criteria sources: boundary PLAN inline above (104-LOC-1, 104-WORKER-1; from 104-E4). Global criteria unchanged (status).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication (no fresh approval in this dispatch).
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - logs/count-loc21.log — 28/28 PASS (pins, headline counts by two methods, partitions, excluded C/C++ counts, python scale counts, emitted IR table, dedup scan, O0 byte identity; no product build/test executed).
  - logs/verify-step21.log — 45/45 PASS (accepted-report/observation pins for Steps 15/17/18/19/20, manifest recount, Step 17 cell parse recomputed_alloc=100/bytes=4000, Step 20 analysis.json x3 frame 100x40B others 0, Step 18 TIMING parse 20000/run all HOOK + LIBUV_CALLED_TOTAL=0 x8/run + host18 code lines contain no uv_fs_read, Step 15 both hook orderings x3 runs; no reruns).
  - logs/compat-step21.log, logs/task-start-compat-step21.log — backward-compatible PASS vs HEAD and cumulative from a35bd10c (20 commits, 863 paths .pdca-only).
  - observation-step21.md / do-report-step21.md — pinned configuration, rule, headline + partition tables, exclusions/dedup, worker caveat with three-quantity table, semantic check description, reproduction, limits/remainder.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for n,d in files.items(): assert d in text, n
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
