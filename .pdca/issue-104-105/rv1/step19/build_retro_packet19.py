#!/usr/bin/env python3
"""Assemble Step 19 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step19"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step19-ready.md")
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
      "plan":R(ROOT,"plan-step19-boundary.md"),
      "do":R(STEP,"do-report-step19.md"),
      "obs":R(STEP,"observation-step19.md"),
      "host":R(STEP,"src/host.cpp"),
      "post":R(ROOT,"step17","ir","post-lowering.ll"),
      "verdict":R(STEP,"check-report-step19-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step19.md"),
      "ready":R(STEP,"check-receipt-step19-ready.md"),
      "packet":R(STEP,"check-packet-step19-pending-attestation.md"),
      "taskstart":R(STEP,"logs/task-start-compat-step19.log"),
      "verify":R(STEP,"logs/verify-step19.log"),
      "run001":R(STEP,"logs/run-step19-run-001.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 19, N=19/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 19 only; cycle N=19, plan revision r=1, attempt n=1/3 (single attempt, accepted at first CHECK); overlay pdca-coder; criteria 104-STACK-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step19-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step19-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=18→N=19 recorded by outgoing Step 18 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step19.md` sha256={refs['do']}; observation `observation-step19.md` sha256={refs['obs']}; host `src/host.cpp` sha256={refs['host']} (synchronous main-thread successor to Step 18 hook host, no file/libuv in measured path: RSP baseline immediately before each phase call in main, fixed-point RSP sampler in __wrap_malloc/__wrap_free + adapter_* with sample_alloc=0 in exe, host -mno-red-zone, -Wl,--wrap,malloc/free; static frame_alloc chains parsed from the same exe objdump, no negative disp(%rsp) in chain functions); common input accepted Step17 post-lowering sha256={refs['post']}; O0/O2 = opt default + llc per run, objects/IR byte-identical to Step 17 canonical, executables byte-identical across runs (host-o0 0cbc6526ef1dba954e2729a23c07ebcb41504b6db02148aa9dbaa004f09b7f41, host-o2 42723b97f60de901ff919718d540ff3625f376ac74dc477866d43ae997a25a22); 24 cell executions seed=63 warmup=500 measured=2000 confirmed iterations each; runs 001–003 437/437 PASS each; verify 257/257; wrong-seed probe 18/18 expected-negative; compat + task-start-compat PASS; evidence-tooling first failures preserved with candidate unchanged (runner parser %r9 sample 433/437 first-failed x3; verifier helper-sample check 257/259 first-failed; compat pin typo first-failed).
- CHECK report (as returned, pinned verbatim): `check-report-step19-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=19/r=1/n=1/3, ses_d47f4ee81ffeDkVhrRLh42wHQK — 104-STACK-1 met, 104-STACK-2 met, 104-STACK-3 met; no confirmed candidate defects; route CHECK→ACT; accepted scope = Step 19 native-stack report only, not all of #104).
- Independence (separate pinned record): `check-independence-actual-runs-step19.md` sha256={refs['indep']} (DO ses_d47fd0cfdffe1kkEOxFOcoOW9v opencode-go/muse-ember-1.1#max 83 records vs CHECK ses_d47f4ee81ffeDkVhrRLh42wHQK openai/gpt-6.2-sol#high 12 records; 0 errors, no alternate model/variant or failover in either session).
- Counters/defect history: N=19/r=1/n=1/3 unchanged (accepted at first CHECK; no corrective attempt, no recurrence, no escalation for this step); evidence-tooling first failures preserved as history, not product defects; Steps 1–18 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 19 record; freeze sha256 6ef35be50a81666804a96243a30f9113e920f6d8957f810598e0643a9e215783, cmp exit 0, 746852/746852 — superseding boundary pair 11525daf…); packets/receipts `check-packet-step19-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step19-ready.md` sha256={refs['ready']}; logs `logs/run-step19-run-001.log` sha256={refs['run001']} (+002/003 and first-failed x3), `logs/verify-step19.log` sha256={refs['verify']} (+ first-failed), `logs/probe-wrongseed-step19.log`, `logs/compat-step19.log`, `logs/task-start-compat-step19.log` sha256={refs['taskstart']} (+ first-failed twins); checkpoint logs `../logs/external-checkpoint-copy-boundary-step19.log`, `../logs/external-checkpoint-copy-freeze-step19.log`.
- Acceptance scope/limits: accepted Step 19 covers only the native-stack report over all 8 cells (O0/O2 × direct/indirect × small/large, accepted Step 17 generated targets, hook completion after acknowledgement, no uv_fs_read/libuv worker wait): observed same-thread peaks relative to pre-phase-call RSP baseline — entry 72–104 B, resume 56–120 B, destroy 8–120 B (min=median=max per cell, 2000 measured + 500 warmup per run, zero observed spread) — equal to static chain depths to sampled-callee entry in the same exe artifacts; persistent heap frame 40/72 B alignment 8 reported separately, not stack. Internal malloc/free contributions and upper bounds explicitly NOT established (unknown, not zero); peaks are NOT worst cases; uncovered alternate branches and real-read (uv_fs_read/libuv) stack depths remain unmeasured as listed in the observation. It does not establish full per-read cost accounting, handwritten LOC/worker-pool assessment, ABI conclusions/integration recommendation, sync baseline #62, the full gate, or any of #105; #104 remains open. No commit for Step 19 exists yet (autocommit only after this retrospective closes ACT).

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
