#!/usr/bin/env python3
"""Assemble the Step 3 retrospective packet (ready) from exact sources.

Contains ONLY the complete `## Retrospective (mandatory, ACT)` section of
pdca/references/act.md verbatim + exact scope inputs (original task, cycle
scope, pinned phase reports, counters/defect history, evidence pointers).
No check.md contract, no overlay sections, no verdict by this packet.
"""
import hashlib
import os
import sys

ACT_MD = "/home/alex/.agents/skills/pdca/references/act.md"
STEP3 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step3"
OUT = os.path.join(STEP3, "retrospective-step3-ready.md")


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
        "plan": sha("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/plan-step3-boundary.md"),
        "do": sha(os.path.join(STEP3, "do-report-step3.md")),
        "host": sha(os.path.join(STEP3, "src/host.cpp")),
        "verdict": sha(os.path.join(STEP3, "check-report-step3-accepted.md")),
        "indep": sha(os.path.join(STEP3, "check-independence-actual-runs-step3.md")),
        "ready": sha(os.path.join(STEP3, "check-receipt-step3-ready.md")),
    }
    parts = []
    parts.append("# Retrospective packet (ready) — Step 3, N=3/r=1/n=1/3\n")
    parts.append(section)
    parts.append("""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-105.md` (see receipt).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 3 only; cycle N=3, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-REJECT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step3-boundary.md` (complete verbatim ref in check-receipt-step3-ready.md).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 2→3 boundary).
- DO result (pinned): `do-report-step3.md` (candidate: src/host.cpp; runs 001 success PASS + reject runner-FAIL preserved, 002/003 success 22/22 + reject 23/23 host exit 1 expected-negative, ASan probe 19/19, compat PASS).
- CHECK report (as returned, pinned verbatim): accepted CHECK `check-report-step3-accepted.md` (verdict accepted, 104-HOST-REJECT-1..3 + PLAN constraints + §Security boundaries met; CHECK session ses_d4922fe1bffefodDyWp7gx3LSO; non-blocking finding: early runner failure run-001-reject confirmed, no candidate defects).
- Independence (separate pinned record): `check-independence-actual-runs-step3.md` (DO ses_d492759e1ffeSeVm8iRgxTrSDr muse-ember-1.1#max 67 records vs CHECK ses_d4922fe1bffefodDyWp7gx3LSO gpt-6.2-sol#high 6 records; 0 errors, no failover).
- Counters/defect history: N=3/r=1/n=1/3 active; Step 3 defect history: none (no confirmed product defects; runner parser failure in run-001 was a DO runner bug fixed before freeze, preserved as run-001-reject, not a candidate defect); Step 1 closed N=1/r=1/n=3/3 and Step 2 closed N=2/r=1/n=1/3 history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 3 record); run logs `logs/run-step3-run-001-*.log` … `logs/run-step3-run-003-*.log`, `logs/probe-asan-step3.log`, `logs/compat-step3.log`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step3.log`, `../logs/external-checkpoint-copy-freeze-step3.log`; ready receipt `check-receipt-step3-ready.md`.
- Acceptance scope/limits: accepted Step 3 covers only the deterministic immediate uv_fs_read submission rejection via fault injection in the isolated successor host (injected status distinguished from real libuv return), no callback/wait with clean loop close, exactly-once cleanup on the tested path, success path preserved. Real libuv error return, async callback failure, cancellation, races, static ownership guarantees, LLVM lowering, full gate, full #104 and all #105 were NOT checked and remain remainder. No CHECK beyond the accepted one listed ran; no other phase report exists.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    # fix scout-105 literal name (kept exact below by replacement)
    text = "".join(parts)
    text = text.replace("scout-105.md` (see receipt)", "scout-issue-105.md` (see receipt)")
    text = text.replace("`do-report-step3.md` (candidate:", f"`do-report-step3.md` sha256={refs['do']} (candidate:")
    text = text.replace("src/host.cpp;", f"src/host.cpp sha256={refs['host']};")
    text = text.replace("`check-report-step3-accepted.md` (verdict accepted,",
                        f"`check-report-step3-accepted.md` sha256={refs['verdict']} (verdict accepted,")
    text = text.replace("`check-independence-actual-runs-step3.md` (DO",
                        f"`check-independence-actual-runs-step3.md` sha256={refs['indep']} (DO")
    text = text.replace("`plan-step3-boundary.md` (complete verbatim ref in check-receipt-step3-ready.md).",
                        f"`plan-step3-boundary.md` sha256={refs['plan']} (complete verbatim ref in check-receipt-step3-ready.md sha256={refs['ready']}).")
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
