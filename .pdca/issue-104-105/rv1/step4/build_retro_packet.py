#!/usr/bin/env python3
"""Assemble the Step 4 retrospective packet (ready) from exact sources.

Contains ONLY the complete `## Retrospective (mandatory, ACT)` section of
pdca/references/act.md verbatim + exact scope inputs (original task, cycle
scope, pinned phase reports, counters/defect history, evidence pointers).
No check.md contract, no overlay sections, no verdict by this packet.
"""
import hashlib
import os
import sys

ACT_MD = "/home/alex/.agents/skills/pdca/references/act.md"
STEP4 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step4"
OUT = os.path.join(STEP4, "retrospective-step4-ready.md")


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
    refs = {
        "plan": sha("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/plan-step4-boundary.md"),
        "do": sha(os.path.join(STEP4, "do-report-step4.md")),
        "host": sha(os.path.join(STEP4, "src/host.cpp")),
        "verdict1": sha(os.path.join(STEP4, "check-report-step4-r1.md")),
        "verdict": sha(os.path.join(STEP4, "check-report-step4-accepted.md")),
        "indep": sha(os.path.join(STEP4, "check-independence-actual-runs-step4.md")),
        "ready": sha(os.path.join(STEP4, "check-receipt-step4-ready.md")),
        "recheck_ready": sha(os.path.join(STEP4, "check-receipt-step4-recheck-ready.md")),
        "taskstart": sha(os.path.join(STEP4, "logs/task-start-compat-step4.log")),
    }
    parts = []
    parts.append("# Retrospective packet (ready) — Step 4, N=4/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 4 only; cycle N=4, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-ASYNC-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step4-boundary.md` sha256={refs['plan']} (complete verbatim ref in check-receipt-step4-ready.md sha256={refs['ready']}; recheck receipt sha256={refs['recheck_ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 3→4 boundary; ACT advance N=3→N=4 recorded by outgoing Step 3 writer before opening).
- DO result (pinned): `do-report-step4.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']}; runs 001 success/reject PASS + async runner-FAIL preserved, 002/003 success 23/23 + reject 24/24 + async 26/26 host exits 0/1/1 with async expected-negative FAIL_ASYNC_READ_ERROR, ASan probe 25/25, step-delta compat PASS; evidence-only round 1 task-start comparison PASS added later, candidate unchanged).
- CHECK reports (as returned, pinned verbatim): first CHECK `check-report-step4-r1.md` sha256={refs['verdict1']} (verdict not accepted: 104-HOST-ASYNC-1..3 met, §Existing-test compatibility unverified vs task-start, Git/security met; route CHECK→DO evidence-only `step4-task-start-compat` round 1); recheck (accepted) `check-report-step4-accepted.md` sha256={refs['verdict']} (verdict accepted at N=4/r=1/n=1/3: 104-HOST-ASYNC-1..3 met, §Existing-test compatibility met via task-start comparison, Git/checkpoint + §Security boundaries met; CHECK session ses_d4914575dffeGq0qlXS5STCp76; early runner failure run-001-async confirmed non-blocking, no candidate defects; route CHECK→ACT).
- Independence (separate pinned record): `check-independence-actual-runs-step4.md` sha256={refs['indep']} (DO ses_d491a214bffe5583CfDNL4dYDF muse-ember-1.1#max 137 records vs CHECK ses_d4914575dffeGq0qlXS5STCp76 gpt-6.2-sol#high 12 records incl. recheck; 0 errors, no failover/alternate variant).
- Counters/defect history: N=4/r=1/n=1/3 active throughout (evidence round spent no attempt); Step 4 defect history: none (no confirmed product defects; runner defects in run-001 were DO runner bugs fixed before freeze / in round-1 parser only, preserved as run-001 records, not candidate defects; the compat gap was an evidence gap, not a product defect); Steps 1–3 closed history preserved in status (N=1/r=1/n=3/3, N=2/r=1/n=1/3, N=3/r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 4 record); run logs `logs/run-step4-run-001-*.log` … `logs/run-step4-run-003-*.log`, `logs/probe-asan-step4.log`, `logs/compat-step4.log`, `logs/task-start-compat-step4.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step4.log`, `../logs/external-checkpoint-copy-freeze-step4.log`, `../logs/external-checkpoint-copy-evidence-step4.log`; receipts `check-receipt-step4-ready.md`, `check-receipt-step4-recheck-ready.md`.
- Acceptance scope/limits: accepted Step 4 covers only the isolated successor host's real async read error (accepted submit rc=0, one callback of the same request with UV_EISDIR -21 on the loop-owner thread), one terminal FAIL_ASYNC_READ_ERROR with no false success, request/buffer valid until last use with exactly-once cleanup and clean loop close, plus preserved success and immediate-rejection paths and backward compatibility vs the full task-start baseline. Cancellation, races, static ownership guarantees, LLVM lowering, generated-coroutine execution, full gate, remainder of #104 and all of #105 were NOT checked and remain open. No CHECK beyond the two pinned reports above ran for this cycle; no other phase report exists.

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
