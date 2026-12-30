#!/usr/bin/env python3
"""Assemble the Step 8 retrospective packet (ready) from exact sources.

Contains ONLY the complete `## Retrospective (mandatory, ACT)` section of
pdca/references/act.md verbatim + exact scope inputs (original task, cycle
scope, pinned phase reports, counters/defect history, evidence pointers).
No check.md candidate contract, no overlay sections, no verdict by this packet.
"""
import hashlib
import os
import sys

ACT_MD = "/home/alex/.agents/skills/pdca/references/act.md"
STEP8 = "/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step8"
OUT = os.path.join(STEP8, "retrospective-step8-ready.md")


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
        "plan": sha(os.path.join(root, "plan-step8-boundary.md")),
        "do": sha(os.path.join(STEP8, "do-report-step8.md")),
        "host": sha(os.path.join(STEP8, "src/host.cpp")),
        "verdict": sha(os.path.join(STEP8, "check-report-step8-accepted.md")),
        "indep": sha(os.path.join(STEP8, "check-independence-actual-runs-step8.md")),
        "ready": sha(os.path.join(STEP8, "check-receipt-step8-ready.md")),
        "packet": sha(os.path.join(STEP8, "check-packet-step8-pending-attestation.md")),
        "taskstart": sha(os.path.join(STEP8, "logs/task-start-compat-step8.log")),
        "asis": sha(os.path.join(STEP8, "logs/probe-asan-step8.log")),
    }
    parts = []
    parts.append("# Retrospective packet (ready) — Step 8, N=8/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 8 only; cycle N=8, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-HOST-LATE-CANCEL-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step8-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step8/; complete verbatim ref in check-receipt-step8-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner session per status §Checkpoint of the Step 7→8 boundary; ACT advance N=7→N=8 recorded by outgoing Step 7 writer before opening).
- DO result (pinned): `do-report-step8.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']}, successor of accepted Step 5 host preserving success/inject/async/cancel-accepted paths plus the new late-cancel scenario — real accepted uv_fs_read, managed 100 ms delay inside the open callback, real libuv refusal UV_EBUSY=-16 before the callback, single original-read success callback (20 bytes == fixture), buffer reuse only after callback+exactly-once cleanup; runs 001–003 all five scenarios green, ASan/UBSan 40/40, compat + task-start-compat PASS in the first packet; exploratory probes probe-blocking/probe-late-repeat preserved separately; no LLVM/production/normal-build changes, no worker-instant/coroutine/#105 claims).
- CHECK report (as returned, pinned verbatim): `check-report-step8-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=8/r=1/n=1/3 — 104-HOST-LATE-CANCEL-1..3 met, isolation/backward-compatible met, Git/checkpoint met; CHECK session ses_d48cc37c6ffeBtQLkf7RaO7wAs; no confirmed candidate defects; one non-blocking accounting observation: campaign header Phase field vs DO-freeze records, to be aligned at this ACT transition; route CHECK→ACT). Pending packet `check-packet-step8-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step8.md` sha256={refs['indep']} (DO ses_d48d1eebfffeMMTKOprwFCc9qr opencode-go/muse-ember-1.1#max 95 records vs CHECK ses_d48cc37c6ffeBtQLkf7RaO7wAs openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=8/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 8 defect history: none (no confirmed candidate defects); Steps 1-7 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=7 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 8 record, freeze sha256 701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9); logs `logs/run-run-00{{1,2,3}}-{{success,reject,async,cancel,late}}.log`, `logs/probe-asan-step8.log` sha256={refs['asis']}, `logs/compat-step8.log`, `logs/task-start-compat-step8.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step8.log`, `../logs/external-checkpoint-copy-freeze-step8.log`; receipts `check-receipt-step8-ready.md`.
- Acceptance scope/limits: accepted Step 8 covers only the one observed late-cancellation scenario in the isolated libuv host on Linux x86_64/libuv 1.43.0 (real refusal before callback delivery for the same request, single original-read outcome, retention through callback/cleanup, prior paths intact). The trace does not establish the worker I/O completion instant, static ownership guarantees, generated-coroutine resume/destroy, native handoff in either ordering, CLR/cross-thread races, measurements, the synchronous #62 baseline, the LLVM-dependent remainder of #104, or any of #105; all remain open.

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
