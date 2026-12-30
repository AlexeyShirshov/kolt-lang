#!/usr/bin/env python3
"""Assemble the Step 5 retrospective packet (ready) from exact sources.

Contains ONLY the complete `## Retrospective (mandatory, ACT)` section of
pdca/references/act.md verbatim + exact scope inputs (original task, cycle
scope, pinned phase reports, counters/defect history, evidence pointers).
No check.md contract, no overlay sections, no verdict by this packet.
"""
import hashlib
import os
import sys

ACT_MD = "/home/alex/.agents/skills/pdca/references/act.md"
STEP5 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step5"
OUT = os.path.join(STEP5, "retrospective-step5-ready.md")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def extract_retrospective(text):
    lines = text.splitlines(keepends=True)
    start = next(i for i, ln in enumerate(lines)
                 if ln.startswith("## Retrospective (mandatory, ACT)"))
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## "):
            end = j
            break
    return "".join(lines[start:end]).rstrip() + "\n"


def main():
    section = extract_retrospective(open(ACT_MD).read())
    root = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
    refs = {
        "plan": sha(os.path.join(root, "plan-step5-boundary.md")),
        "do": sha(os.path.join(STEP5, "do-report-step5.md")),
        "host": sha(os.path.join(STEP5, "src/host.cpp")),
        "verdict": sha(os.path.join(STEP5, "check-report-step5-accepted.md")),
        "indep": sha(os.path.join(STEP5, "check-independence-actual-runs-step5.md")),
        "ready": sha(os.path.join(STEP5, "check-receipt-step5-ready.md")),
        "taskstart": sha(os.path.join(STEP5, "logs/task-start-compat-step5.log")),
    }
    parts = []
    parts.append("# Retrospective packet (ready) — Step 5, N=5/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 5 only; cycle N=5, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-CANCEL-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step5-boundary.md` sha256={refs['plan']} (complete verbatim ref in check-receipt-step5-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 4→5 boundary; ACT advance N=4→N=5 recorded by outgoing Step 4 writer before opening).
- DO result (pinned): `do-report-step5.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']}; runs 001/002/003 success 23/23 + reject 24/24 + async 26/26 + cancel 27/27, host exits 0/1/1/1 with cancel expected-negative FAIL_READ_CANCELLED via UV_ECANCELED callback, ASan probe 33/33, step-delta compat PASS and cumulative task-start compat PASS both in the first packet; no failed runs).
- CHECK report (as returned, pinned verbatim): `check-report-step5-accepted.md` sha256={refs['verdict']} (verdict accepted at N=5/r=1/n=1/3: 104-HOST-CANCEL-1..3 met, compatibility vs task-start met, Git/checkpoint met; CHECK session ses_d4901ab67ffe4u49hIaM602pAq; no confirmed candidate defects; route CHECK→ACT). No earlier CHECK round for this cycle ran.
- Independence (separate pinned record): `check-independence-actual-runs-step5.md` sha256={refs['indep']} (DO ses_d49081426ffeOluOIJOJEYE5sc muse-ember-1.1#max 113 records vs CHECK ses_d4901ab67ffe4u49hIaM602pAq gpt-6.2-sol#high 6 records; 0 errors, no failover/alternate variant).
- Counters/defect history: N=5/r=1/n=1/3 throughout; Step 5 defect history: none (no confirmed product defects and no failed runs; two SOURCE_OBS anchor selections in run-001 were corrected in the runner before run-002 with host.cpp unchanged — preserved run-001 record carries the earlier anchors); Steps 1–4 closed history preserved in status (N=1/r=1/n=3/3, N=2/r=1/n=1/3, N=3/r=1/n=1/3, N=4/r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 5 record, freeze sha256 c4d21ca99b0f4861343889bf034ae499ecf17316e948b3da3397be45eb51a45b); run logs `logs/run-step5-run-001-*.log` … `logs/run-step5-run-003-*.log`, `logs/probe-asan-step5.log`, `logs/compat-step5.log`, `logs/task-start-compat-step5.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step5.log`, `../logs/external-checkpoint-copy-freeze-step5.log`; receipt `check-receipt-step5-ready.md`.
- Acceptance scope/limits: accepted Step 5 covers only the isolated successor host's real cancellation of an already accepted uv_fs_read in the controlled queued-not-started scenario (pool size 1, blocking uv_queue_work blocker observed started before submission, submit rc=0, uv_cancel rc=0 accepted, one terminal callback of the same request with UV_ECANCELED -125 on the loop-owner thread), one terminal FAIL_READ_CANCELLED with no false success, request/buffer valid until actual completion with buffer reuse only after callback+cleanup, exactly-once cleanup and clean loop close, plus preserved success, immediate-rejection and async-error paths and backward compatibility vs the full task-start baseline. Cancel-vs-completion races, already-executing cancellation, static ownership guarantees, LLVM lowering, generated-coroutine execution, full gate, remainder of #104 and all of #105 were NOT checked and remain open. No CHECK beyond the one pinned accepted report above ran for this cycle; no other phase report exists.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text = "".join(parts)
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
