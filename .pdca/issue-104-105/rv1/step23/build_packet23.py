#!/usr/bin/env python3
"""Assemble Step 23 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim (overlay none) + boundary PLAN verbatim +
cycle brief. NOT a ready receipt: freeze status write and external
checkpoint copy happen after this packet in the same DO dispatch;
primary attestation of the pair is required before any ready receipt.
Verifies frozen candidate pins BEFORE writing; holds on mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
OUT=STEP+"/check-packet-step23-pending-attestation.md"
HEAD="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step23-boundary.md"
SES="ses_d47be6d36ffepTo1w0gEMG56tR"
PINS={
 "final-report-104.md":"614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9",
 "do-report-step23.md":"9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594",
 "verify_step23.py":"c54640dc82df4273c8f89ce2dc5ee97efddbf8f47a7b2c8d0e281beb678dd970",
 "collect_compat23.py":"d84bf3e20f69250ea1a81771ff709242fd94d21786552df36a6976b915142833",
 "open_status23.py":"6786a4fd6389a89a75c6461713ef22aee8fe24ae13b510935ff95b42cbf1aa0a",
 "logs/verify-step23.log":"c768f17f9d3290dadd099ae414b176b87fa9f95e3733f4402fe1c50983ac8d12",
 "logs/verify-step23-first-failed.log":"aae51526c7c71f50606433e155408e67bf4e75d9f8220cdd749aca827962360b",
 "logs/compat-step23.log":"9b54c44477a865e39c49f252a0967c3ed0c06ea54ac89585e6149106179bfddf",
 "logs/task-start-compat-step23.log":"07995a34680a02d4cdfc75e95ae20b110541e32145acf45cfab2da9455763eb5",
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
    if sha(PLAN)!="78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK packet — Step 23 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## PLAN Step 23 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Packet kind: Step 23 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 23): .pdca/issue-104-105/rv1/step23/.
- Counters (from status): N=23, r=1, n=1/3; contract rv1. Step 22 closed N=22/r=1/n=1/3 @{HEAD} preserved; outgoing Step 22 writer ses_d47cd6d4bffeOHvZNz1oTGDRJ9 idle/manual no live handles. Defect history: none for Step 23 (no prior CHECK/fix/recurrence); campaign history preserved.
- Form/scope: pdca-incremental campaign, Step 23 only, overlay none (documentary). ONE final #104 report: evidence-bound coroutine ABI/frame storage for unknown target (104-O4 on 104-O1..3) + explicit scoped GO/NO-GO with remaining work, blockers vs risks, person-day range with assumptions/exclusions, observed-vs-static separation (104-E5). No code/build changes, no new product runs, no provisioning. Acceptance of this report alone does NOT open #105; CHECK must separately judge (a) the report against 104-O4/104-E5 and (b) coverage of ALL original #104 requirements (separate full-#104 gate verdict); earlier accepted evidence counts where it covers an original criterion.
- DO claims to judge: (1) Unknown-target storage: caller passes only (seed, op, buf) + fn-pointer type; selected ramp does coro.alloc -> coro.size(own target) -> malloc -> coro.begin (40B small / 72B large, align 8, glibc malloc observed); indirect entry (callq *reg, runtime-selected ramp address verified Steps 17/18) keeps same signature, 1.000000 frame alloc/read and 40/72 requested B/read in all 8 matrix cells, resume already indirect via frame ResumeFn slot; matched within-target direct/indirect only. Caller-allocated/descriptor scheme, alignment >8, allocation-failure branch NOT tested — stated as residuals, not proven. (2) Timing: Step 18 hook-only (no file/libuv), pair medians 54-152ns (23/24 processes 54-97ns), timer floor 21ns quantum ~11ns; direct-vs-indirect median diffs 0-66ns (<=11 in 10/12, 2 non-overlapping p10-p90), O0>=O2 in 12/12 (0-55ns); NO causal attribution either way (fixed order, inter-process episodes) — report states this. (3) Stack Step 19: covered entry/resume/destroy table, entry=covered+UNKNOWN_malloc, destroy=covered+UNKNOWN_free (upper bounds unknown, never recorded as zero), observed peaks not worst case, persistent frame 40/72 align8 separate. (4) Real-read allocations Step 20 (O0/direct/small only, pooled 300): frame 1x40B/read; request/buffer/adapter/libuv/unattributed 0 within PLT interception coverage only; structural embedded storage (static Op 1704B/process, uv_fs_t 440B, buffer cap 64B, payload 20B not allocation) separated. (5) LOC Step 21: generator 267 / glue 858 whole accepted Step17 files; worker-pool caveat CORRECTED in report (unmeasured real-read time = neither measured zero nor proven nonzero; stronger Step21 phrasing superseded in report only, frozen Step21 artifact unchanged). (6) Sync baseline Step 22 separated: sync_kernel_batch C ABI ordinary-P/Invoke-suitable shape, native-only medians (n=4096: O0 11722 / O2 5872 ns/batch, 6000 pooled confirmed batches each); NO CLR loading/PInvoke timing/GC claimed; sync ABI != coroutine ABI. (7) Recommendation: GO scoped to next prototype/backend design in tested envelope; NO-GO production backend/convention; blockers B1-B5 vs risks R1-R8; integration estimate 39-76 person-days (row-sum table, assumptions/exclusions stated, estimate not measurement/deadline). (8) Coverage matrix maps every original #104 requirement to accepted evidence with genuine residuals marked (real immediate uv_fs_read rc<0 only injected, cancel race/late-cancel via generated coroutine, alloc failure, align>8, stack upper bounds, causal timing, full real-read time, static checker unimplemented) WITHOUT pre-judging CHECK met/unmet.
- Criteria sources: boundary PLAN inline above (104-O4, 104-E5). Full original #104 text: scout-issue-104.md / check-receipt-step1-ready.md refs above.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session {SES}. Independence is driver's to verify.
- Frozen candidate pins (sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - logs/verify-step23.log — 108/108 PASS (pins of accepted Steps 6/9/11-22 artifacts, report numbers vs observations: frame 40/72 align8, code-size table, spills, Step18 medians/floor, Step19 stack table + UNKNOWN segments, Step20 pooled 300 + structural sizes, Step21 LOC 267/858, Step22 medians 11722/5872 + example state/checksum, corrected Step21 wording, estimate row-sum 39-76, GO/NO-GO presence, sync/coroutine separation; no product reruns).
  - logs/verify-step23-first-failed.log — preserved first pass 106/108 (two wrong expectation strings in verifier itself; candidate unchanged).
  - logs/compat-step23.log, logs/task-start-compat-step23.log — backward-compatible PASS (vs HEAD status-only; cumulative from a35bd10c 22 commits, 964 delta paths all .pdca/).
  - final-report-104.md / do-report-step23.md — candidate report (ABI/storage, matched comparisons, stack, allocations, LOC/worker, lifetimes vs checker, sync separation, handoff, full coverage matrix, blockers/risks, estimate, residuals) and DO summary.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.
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
