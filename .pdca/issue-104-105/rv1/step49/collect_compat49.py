#!/usr/bin/env python3
"""Step 49 compatibility collector (pdca-coder Existing-test compatibility).
Writes logs/compat-step49.log (vs HEAD) and logs/task-start-compat-step49.log
(cumulative vs task-start a35bd10c). Exit 0 iff backward-compatible PASS."""
import datetime, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step49"
LOGS = STEP + "/logs"
TASK_START = "a35bd10c25993937e578e981adc92c2c908fc7a4"

def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

ok_all = True
rc1, out1, err1 = git("diff", "--name-only", "HEAD")
rc2, out2, err2 = git("status", "--porcelain")
paths1 = [ln for ln in out1.splitlines() if ln.strip()]
with open(LOGS + "/compat-step49.log", "w", encoding="utf-8") as fh:
    fh.write(f"# compat step49 vs HEAD recorded_utc={now()}\n")
    fh.write(f"git diff --name-only HEAD exit={rc1}\n{out1}--- stderr ---\n{err1}")
    fh.write(f"git status --porcelain exit={rc2}\n{out2}--- stderr ---\n{err2}")
    fh.write(f"git status --porcelain --untracked-files=all exit={git('status', '--porcelain', '--untracked-files=all')[0]}\n")
    tracked_ok = all(p.startswith(".pdca/") for p in paths1)
    untracked_bad = [ln for ln in out2.splitlines() if ln.startswith("??") and ".pdca/" not in ln]
    fh.write(f"tracked_diff_count={len(paths1)} all_under_.pdca={tracked_ok} untracked_outside_.pdca={untracked_bad}\n")
    verdict = "PASS" if (rc1 == 0 and rc2 == 0 and tracked_ok and not untracked_bad) else "FAIL"
    fh.write(f"RESULT={verdict} (backward-compatible: no production/test/build tracked change; only status/step49 evidence)\n")
    ok_all = ok_all and verdict == "PASS"

rc, out, err = git("diff", "--name-only", TASK_START, "HEAD")
paths = [ln for ln in out.splitlines() if ln.strip()]
rcn, commits, _ = git("rev-list", "--count", f"{TASK_START}..HEAD")
with open(LOGS + "/task-start-compat-step49.log", "w", encoding="utf-8") as fh:
    fh.write(f"# task-start compat step49 recorded_utc={now()}\n")
    fh.write(f"git diff --name-only {TASK_START} HEAD exit={rc}\n")
    fh.write(f"commits_since_task_start={commits.strip()}\n")
    fh.write(f"tracked_delta_count={len(paths)}\n")
    non_pdca = [p for p in paths if not p.startswith(".pdca/")]
    fh.write(f"non_.pdca_paths={non_pdca}\n")
    verdict = "PASS" if (rc == 0 and len(non_pdca) == 0 and len(paths) > 0) else "FAIL"
    fh.write(f"RESULT={verdict} (cumulative tracked delta confined to .pdca/; no existing test/production change since task-start)\n")
    ok_all = ok_all and verdict == "PASS"
    fh.write("first_paths:\n" + "\n".join(paths[:3]) + "\nlast_paths:\n" + "\n".join(paths[-3:]) + "\n")

print("compat PASS" if ok_all else "compat FAIL")
sys.exit(0 if ok_all else 1)
