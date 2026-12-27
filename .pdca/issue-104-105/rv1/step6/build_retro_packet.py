#!/usr/bin/env python3
"""Assemble the Step 6 retrospective packet (ready) from exact sources.

Contains ONLY the complete `## Retrospective (mandatory, ACT)` section of
pdca/references/act.md verbatim + exact scope inputs (original task, cycle
scope, pinned phase reports, counters/defect history, evidence pointers).
No check.md contract, no overlay sections, no verdict by this packet.
"""
import hashlib
import os
import sys

ACT_MD = "/home/alex/.agents/skills/pdca/references/act.md"
STEP6 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step6"
OUT = os.path.join(STEP6, "retrospective-step6-ready.md")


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
    section = extract_retrospective(open(ACT_MD, encoding="utf-8").read())
    root = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
    refs = {
        "plan": sha(os.path.join(root, "plan-step6-boundary.md")),
        "do": sha(os.path.join(STEP6, "do-report-step6.md")),
        "model": sha(os.path.join(STEP6, "ownership-model-104.md")),
        "verdict": sha(os.path.join(STEP6, "check-report-step6-accepted.md")),
        "indep": sha(os.path.join(STEP6, "check-independence-actual-runs-step6.md")),
        "ready": sha(os.path.join(STEP6, "check-receipt-step6-recheck-ready.md")),
        "checkr1": sha(os.path.join(STEP6, "check-report-step6-r1.md")),
        "scout": sha(os.path.join(STEP6, "step6-ownership-model-semantic-observation.md")),
        "binding": sha(os.path.join(STEP6, "evidence-round1-step6.md")),
        "taskstart": sha(os.path.join(STEP6, "logs/task-start-compat-step6.log")),
    }
    parts = []
    parts.append("# Retrospective packet (ready) — Step 6, N=6/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 6 only; cycle N=6, plan revision r=1, attempt n=1/3; overlay none; criteria 104-OWN-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step6-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step6/; complete verbatim ref in check-receipt-step6-recheck-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 5→6 boundary; ACT advance N=5→N=6 recorded by outgoing Step 5 writer before opening).
- DO result (pinned): `do-report-step6.md` sha256={refs['do']} (candidate: ownership-model-104.md sha256={refs['model']}, the single documentary deliverable; verify-model exit 0 with 12/12 cited sources, compat + task-start-compat PASS in the first packet; no product code/IR/tests/build changes, no LLVM use).
- CHECK reports (as returned, pinned verbatim): first CHECK `check-report-step6-r1.md` sha256={refs['checkr1']} (`not accepted` at N=6/r=1/n=1/3 — 104-OWN-1..3 unverified evidence gap, isolation/Git met, no confirmed candidate defects; route CHECK→DO evidence-only round 1); recheck verdict `check-report-step6-accepted.md` sha256={refs['verdict']} (verdict `accepted`: 104-OWN-1..3 met, isolation/compat met, Git/checkpoint met; CHECK session ses_d48f42921ffeATbPGJcNr3xB59 for both rounds; no confirmed model defects; route CHECK→ACT). Round-1 scout observation (ses_d48f31fdcffeUrGTKJxKjKgh3v) pinned verbatim: `step6-ownership-model-semantic-observation.md` sha256={refs['scout']} (line-bound confirmation of OWN-1/2/3 against the model and accepted Steps 2-5 reports; its §Unconfirmed limits preserved: scout did not compute the model hash, did not read Steps 3-5 host sources/traces directly, and did not confirm the PLAN). Executor identity binding (pinned): `evidence-round1-step6.md` sha256={refs['binding']} (executor independently computed the frozen model sha256 and confirmed the exact PLAN in the parent rv1/ directory; candidate/counters unchanged).
- Independence (separate pinned record): `check-independence-actual-runs-step6.md` sha256={refs['indep']} (DO ses_d48f82518ffem8jgvzxOTiEjit muse-ember-1.1#max 82 records vs CHECK ses_d48f42921ffeATbPGJcNr3xB59 gpt-6.2-sol#high 10 records, scout gpt-6-luna#default 7 records; 0 errors, no failover/alternate variant).
- Counters/defect history: N=6/r=1/n=1/3 throughout (evidence-only round 1 spent no attempt); Step 6 defect history: none (no confirmed candidate defects in either CHECK round); Steps 1-5 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=5 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 6 record, evidence-round-1 sha256 e4cca0c0bba51952079259e30d83b1f7403eb836649301004a56b2a2751874db); logs `logs/verify-model-step6.log`, `logs/compat-step6.log`, `logs/task-start-compat-step6.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step6.log`, `../logs/external-checkpoint-copy-freeze-step6.log`, `../logs/external-checkpoint-copy-evidence-round1-step6.log`; receipts `check-receipt-step6-ready.md`, `check-receipt-step6-recheck-ready.md`.
- Acceptance scope/limits: accepted Step 6 covers only the documentary ownership model for frame/request/buffer of the future generated #104 coroutine, bound to accepted Steps 2-5 host evidence (success; injected immediate rejection; async UV_EISDIR error; queued-not-started cancellation with UV_ECANCELED and buffer reuse only after callback+cleanup). Executable generated-coroutine lifting/lowering, native handoff runs in both orderings, cancel races and refused/already-executing cancellation, real immediate uv_fs_read rejection, static ownership guarantees, full gate, remainder of #104 and all of #105 were NOT checked and remain open.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text = "".join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
