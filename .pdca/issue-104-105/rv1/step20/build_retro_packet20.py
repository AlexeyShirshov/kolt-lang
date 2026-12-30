#!/usr/bin/env python3
"""Assemble Step 20 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step20"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step20-ready.md")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    section=extract(open(ACT_MD,encoding="utf-8").read())
    R=lambda *a: sha(os.path.join(*a))
    refs={
      "plan":R(ROOT,"plan-step20-boundary.md"),
      "do":R(STEP,"do-report-step20.md"),
      "obs":R(STEP,"observation-step20.md"),
      "host":R(STEP,"src/host20.cpp"),
      "alloc":R(STEP,"src/alloctrace.c"),
      "post":R(ROOT,"step17","ir","post-lowering.ll"),
      "verdict":R(STEP,"check-report-step20-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step20.md"),
      "ready":R(STEP,"check-receipt-step20-ready.md"),
      "packet":R(STEP,"check-packet-step20-pending-attestation.md"),
      "taskstart":R(STEP,"logs/task-start-compat-step20.log"),
      "verify":R(STEP,"logs/verify-step20.log"),
      "run001":R(STEP,"logs/run-step20-run-001.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 20, N=20/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 20 only; cycle N=20, plan revision r=1, attempt n=1/3 (single attempt, accepted at first CHECK); overlay pdca-coder; criteria 104-READ-ALLOC-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step20-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step20-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=19→N=20 recorded by outgoing Step 19 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step20.md` sha256={refs['do']}; observation `observation-step20.md` sha256={refs['obs']}; host `src/host20.cpp` sha256={refs['host']} (direct/small successor to Step 17 host: static Op reused every iteration, marks-only tracing inside the window, no --wrap; interposer `src/alloctrace.c` sha256={refs['alloc']} intercepts PLT allocation entry points process-wide incl. libuv workers, caller0 from exact wrapper return address, caller1 backtrace trusted only for non-exe caller0); common input accepted Step17 post-lowering sha256={refs['post']}; O0 = opt default<O0> + llc -O0 per run, IR/object byte-identical to Step 17 canonical, executable/interposer byte-identical across runs (host20 38cf6490236554175e0bd553f1557209d61a71476418baa84c8758b41da9e7c1, alloctrace.so bf11ee54c1af02acdd9a5796dd6f77de24ec510e698781d56feac51b4d08fdc4); 3 runs seed=67 warmup=20 measured=100 confirmed successful reads each; runs 001–003 73/73 PASS each; verify 58/58; semantic probes 13/13 (worker positive control, wrong-seed expected-negative, no-preload unobservable); compat + task-start-compat PASS; pre-freeze tooling first failures preserved (interposer compile atomic type; backtrace caller0 indexing; backtrace skipping frameless ramp; probe KV parser), final candidate byte-identical across runs.
- CHECK report (as returned, pinned verbatim): `check-report-step20-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=20/r=1/n=1/3, ses_d47e38777ffeGEqidf5dXwKeoX — 104-READ-ALLOC-1 met, 104-READ-ALLOC-2 met, 104-READ-ALLOC-3 met; no confirmed candidate defects; route CHECK→ACT; accepted scope = Step 20 separated allocation report only, not all of #104).
- Independence (separate pinned record): `check-independence-actual-runs-step20.md` sha256={refs['indep']} (DO ses_d47ebe0bdffe3nyH6tkkxyjWyr opencode-go/muse-ember-1.1#max 85 records vs CHECK ses_d47e38777ffeGEqidf5dXwKeoX openai/gpt-6.2-sol#high 8 records; 0 errors, no alternate model/variant or failover in either session).
- Counters/defect history: N=20/r=1/n=1/3 unchanged (accepted at first CHECK; no corrective attempt, no recurrence, no escalation for this step); pre-freeze tooling first failures preserved as history, not product defects; Steps 1–19 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 20 record; freeze sha256 c692ecd52c84350dca8c30d69b82a3d31868c68ac91d0fae89e0eb3c20628e8b, cmp exit 0, 782570/782570 — superseding boundary pair 98ca691b…); packets/receipts `check-packet-step20-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step20-ready.md` sha256={refs['ready']}; logs `logs/run-step20-run-001.log` sha256={refs['run001']} (+002/003 and first-failed x3), `logs/verify-step20.log` sha256={refs['verify']}`, `logs/probe-semantics-step20.log` (+ first-failed), `logs/compat-step20.log`, `logs/task-start-compat-step20.log` sha256={refs['taskstart']}`; binary traces `build/run-001..003/trace.bin`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step20.log`, `../logs/external-checkpoint-copy-freeze-step20.log`.
- Acceptance scope/limits: accepted Step 20 covers only the separated allocation report in O0/direct/small (3 series x 100 successful measured reads after warmup): exactly 1 frame allocation and 40 requested bytes per successful read (frame free 1/read, caller ramp+32, phase entry_pre_submit); request/buffer/adapter/libuv internals and unattributed-in-windows = 0 allocations / 0 requested bytes WITHIN the interposed PLT coverage — explicitly not proof of absence outside interception (non-PLT glibc-internal/pthread/ld/mmap allocations, deeper libc intermediaries, rejected-branch allocations, and whole-process startup/open/close/threadpool-init allocations are unobserved or excluded by the declared per-read boundary, listed in the observation); request/buffer zeros additionally forced by embedded reused storage (static Op; nbufs=1 embedded bufs in libuv 1.43.0); worker pread tid not directly logged (bounded by zero worker-tid events + positive control + disassembly queue); total counted once (partition, no double-count). It does not establish full process cost, usable heap chunk/peak RSS, other configurations, parallel/error paths, handwritten LOC split, libuv worker-pool caveat text, ABI conclusions/GO-NO-GO, sync baseline #62, the full gate, or any of #105; #104 remains open. No commit for Step 20 exists yet (autocommit only after this retrospective closes ACT).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "# CHECK: evidence, criteria and verdict" not in text, "candidate-check contract must not be in retrospective packet"
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
