#!/usr/bin/env python3
"""Assemble the Step 7 retrospective packet (ready) from exact sources.

Contains ONLY the complete `## Retrospective (mandatory, ACT)` section of
pdca/references/act.md verbatim + exact scope inputs (original task, cycle
scope, pinned phase reports, counters/defect history, evidence pointers).
No check.md candidate contract, no overlay sections, no verdict by this packet.
"""
import hashlib
import os
import sys

ACT_MD = "/home/alex/.agents/skills/pdca/references/act.md"
STEP7 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step7"
OUT = os.path.join(STEP7, "retrospective-step7-ready.md")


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
        "plan": sha(os.path.join(root, "plan-step7-boundary.md")),
        "do": sha(os.path.join(STEP7, "do-report-step7.md")),
        "sketch": sha(os.path.join(STEP7, "ir-text-sketch-104.md")),
        "verdict": sha(os.path.join(STEP7, "check-report-step7-accepted.md")),
        "indep": sha(os.path.join(STEP7, "check-independence-actual-runs-step7.md")),
        "ready": sha(os.path.join(STEP7, "check-receipt-step7-recheck-r2-ready.md")),
        "checkr1": sha(os.path.join(STEP7, "check-report-step7-r1.md")),
        "checkr2": sha(os.path.join(STEP7, "check-report-step7-r2.md")),
        "scout1": sha(os.path.join(STEP7, "step7-ir-sketch-semantic-observation.md")),
        "scout2": sha(os.path.join(STEP7, "step7-ir-sketch-semantic-observation-round2.md")),
        "binding1": sha(os.path.join(STEP7, "evidence-round1-step7.md")),
        "binding2": sha(os.path.join(STEP7, "evidence-round2-step7.md")),
        "taskstart": sha(os.path.join(STEP7, "logs/task-start-compat-step7.log")),
    }
    parts = []
    parts.append("# Retrospective packet (ready) — Step 7, N=7/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 7 only; cycle N=7, plan revision r=1, attempt n=1/3; overlay none; criteria 104-IR-TEXT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step7/; complete verbatim ref in check-receipt-step7-recheck-r2-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 6→7 boundary; ACT advance N=6→N=7 recorded by outgoing Step 6 writer before opening).
- DO result (pinned): `do-report-step7.md` sha256={refs['do']} (candidate: ir-text-sketch-104.md sha256={refs['sketch']}, the single documentary deliverable — annotated pre-lowering IR sketch bound to the accepted Step 6 ownership model; verify-sketch exit 0 with 6/6 cited sources, compat + task-start-compat PASS in the first packet; no product code/generated module/tests/build changes, no LLVM use/installation, no verifier/lowering/run claims).
- CHECK reports (as returned, pinned verbatim): first CHECK `check-report-step7-r1.md` sha256={refs['checkr1']} (`not accepted` at N=7/r=1/n=1/3 — 104-IR-TEXT-1..3 unverified evidence gap, isolation/Git met, no confirmed candidate defects; route CHECK→DO evidence-only round 1); recheck r2 `check-report-step7-r2.md` sha256={refs['checkr2']} (`not accepted`: 104-IR-TEXT-1 met, 104-IR-TEXT-3 met, 104-IR-TEXT-2 unverified on the single frame-memory-provider point; route CHECK→DO evidence-only round 2 for TEXT-2 only); final verdict `check-report-step7-accepted.md` sha256={refs['verdict']} (verdict `accepted`: 104-IR-TEXT-1..3 met, isolation/compat met, Git/checkpoint met; CHECK session ses_d48e2b761ffeuL4fh9sww5Fi03 for all rounds; no confirmed sketch defects; route CHECK→ACT). Round-1 scout observation (ses_d48e162e5ffeX1K2zkvuxOWC7g) pinned verbatim: `step7-ir-sketch-semantic-observation.md` sha256={refs['scout1']} (line-bound transition/%expected/model comparison; §Unconfirmed preserved: scout computed no hashes; no LLVM module/verifier/post-lowering IR/object/native trace; Q2/Q3/Q5/Q6 and concrete target LLVM version unconfirmed). Round-2 scout observation (same session) pinned verbatim: `step7-ir-sketch-semantic-observation-round2.md` sha256={refs['scout2']} (generator @malloc -> %mem -> coro.begin allocation linkage and coro.free linked release; sketch does not confirm lowering returns the original block or absence of elision; scout verified no SHA prefix). Executor identity bindings (pinned): `evidence-round1-step7.md` sha256={refs['binding1']}` and `evidence-round2-step7.md` sha256={refs['binding2']}` (executor independently computed the frozen sketch sha256 in each round and confirmed exact PLAN / accepted Step 6 model identities; candidate/counters unchanged).
- Independence (separate pinned record): `check-independence-actual-runs-step7.md` sha256={refs['indep']} (DO ses_d48e76e77ffeKCmWgmmHIDys5J muse-ember-1.1#max 105 records vs CHECK ses_d48e2b761ffeuL4fh9sww5Fi03 gpt-6.2-sol#high 15 records, scout gpt-6-luna#default 15 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=7/r=1/n=1/3 throughout (evidence-only rounds 1-2 spent no attempt); Step 7 defect history: none (no confirmed candidate defects in any CHECK round); Steps 1-6 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=6 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 7 record, evidence-round-2 sha256 fef58c5a72d80f1e33acc6263b227dbc80eb91014bb19e8448e258d4b96b1b6f); logs `logs/verify-sketch-step7.log`, `logs/compat-step7.log`, `logs/task-start-compat-step7.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step7.log`, `../logs/external-checkpoint-copy-freeze-step7.log`, `../logs/external-checkpoint-copy-evidence-round1-step7.log`, `../logs/external-checkpoint-copy-evidence-round2-step7.log`; receipts `check-receipt-step7-ready.md`, `check-receipt-step7-recheck-ready.md`, `check-receipt-step7-recheck-r2-ready.md`.
- Acceptance scope/limits: accepted Step 7 covers only the annotated textual pre-lowering IR sketch for the minimal suspend-read of #104 bound to the accepted Step 6 ownership model (frame allocation/free linkage, request/buffer lifetime, completion delivery, confirmed-yield boundary and single resume/destroy claim in both outcome orderings, documented LLVM properties vs sketch assumptions vs open verification questions). Generated-coroutine execution, actual frame allocation/spills after lowering, allocation elision, verifier acceptance, lowering output, native handoff in either ordering, measurements, synchronous #62 baseline, remainder of #104 and all of #105 were NOT checked and remain open.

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
