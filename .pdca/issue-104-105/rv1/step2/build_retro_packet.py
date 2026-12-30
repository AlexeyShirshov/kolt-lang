#!/usr/bin/env python3
"""Assemble Step 2 retrospective-ready packet: complete act.md
§Retrospective verbatim (extracted heading-to-heading) + exact scope
inputs only. No candidate check.md, no overlay. Packaging only."""
import hashlib
import os
import sys

STEP2 = os.path.dirname(os.path.abspath(__file__))
ACT = "/home/alex/.agents/skills/pdca/references/act.md"
OUT = os.path.join(STEP2, "retrospective-step2-ready.md")


def sha(rel):
    return hashlib.sha256(open(os.path.join(STEP2, rel), "rb").read()).hexdigest()


def extract(text):
    lines = text.splitlines(keepends=True)
    start = next(i for i, l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## Status file"))
    return "".join(lines[start:end]).rstrip() + "\n"


def main():
    retro = extract(open(ACT).read())
    inputs = f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (§TASK..§REPORT BACK, §0 byte-identity result).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 2 only; cycle N=2, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step2-boundary.md` sha256 3087f845f5f05cb178b69ad0397809b4aa3ca44207b987ca66c95c10844f41a1 (complete verbatim in check-receipt-step2-ready.md §Frozen PLAN).
- PLAN report (as returned, pinned): boundary PLAN above (planner session ses_d495c549affeIGzUPdT19y8OjG per status §Checkpoint).
- DO result (pinned): `do-report-step2.md` sha256={sha('do-report-step2.md')} (candidate: src/host.cpp sha256={sha('src/host.cpp')}; runs 001 failed-build preserved, 002/003 exit 0 18/18, compat PASS).
- CHECK reports (as returned, pinned verbatim): first CHECK `check-report-step2-r1.md` sha256={sha('check-report-step2-r1.md')} (not accepted; HOST-3 + §Security unverified, evidence-only route); observations gather round 1 `step2-observations-round1.md` sha256={sha('step2-observations-round1.md')} (scout ses_d493307deffek9iOewSAGo1i7K); accepted CHECK `check-report-step2-accepted.md` sha256={sha('check-report-step2-accepted.md')} (verdict accepted, all rows met; same CHECK session ses_d49344c6affejAKnJrbm9D4UJ9).
- Independence (separate pinned record): `check-independence-actual-runs-step2.md` sha256={sha('check-independence-actual-runs-step2.md')} (DO muse-ember-1.1#max 97 records vs CHECK gpt-6.2-sol#high 12 records vs scout gpt-6-luna#default 13; 0 errors, no failover).
- Counters/defect history: N=2/r=1/n=1/3 active; Step 2 defect history: none (no confirmed product defects in either CHECK); Step 1 closed N=1/r=1/n=3/3 history preserved in status (not re-judged here). Recovery event: missed ACT-boundary N advance appended before first CHECK (`recovery-transport-step2.md` sha256={sha('recovery-transport-step2.md')}); evidence-only correction, no attempt spent.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 2 record); run logs `logs/run-step2-run-001.log` … `logs/run-step2-run-003.log`, `logs/compat-step2.log`; checkpoint logs `../logs/external-checkpoint-copy-*.log`.
- Acceptance scope/limits: accepted Step 2 covers only the isolated libuv host success path (async read, lifetimes, exactly-once cleanup, input bound in the tested scenario). Errors/cancellation/races, static ownership guarantees, LLVM lowering, full gate, full #104 and all #105 were NOT checked and remain remainder. No CHECK beyond those listed ran; no other phase report exists.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
"""
    text = "# Retrospective packet (ready) — Step 2, N=2/r=1/n=1/3\n\n" + retro + "\n" + inputs
    with open(OUT, "w") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
