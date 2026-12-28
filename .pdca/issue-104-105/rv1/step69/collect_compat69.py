#!/usr/bin/env python3
"""Step 69 compat collector (backward-compatible):
- per-step: working-tree delta vs HEAD bdb5f420d (accepted Step 68)
  confined to .pdca/ ;
- cumulative: delta task-start a35bd10c..HEAD plus working tree
  confined to .pdca/ (no production/test/build-contract changes).
Writes logs/compat-step69.log and logs/task-start-compat-step69.log."""
import datetime, os, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step69"
LOGS = STEP + "/logs"
TASK_START = "a35bd10c25993937e578e981adc92c2c908fc7a4"
HEAD = "bdb5f420d051372527ac1b06c25d3a796aef533f"

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, [ln for ln in p.stdout.splitlines() if ln.strip()]

os.makedirs(LOGS, exist_ok=True)
failures = []

rc_head, _ = git("rev-parse", "HEAD")
_, head_out = git("rev-parse", "HEAD")
head_now = head_out[0] if head_out else "?"
if head_now != HEAD:
    failures.append(f"HEAD={head_now} expected {HEAD}")

_, working = git("diff", "--name-only", HEAD)
_, untracked = git("ls-files", "--others", "--exclude-standard")
working_all = sorted(set(working) | set(untracked))
outside_working = [p for p in working_all if not p.startswith(".pdca/")]
if outside_working:
    failures.append(f"working delta outside .pdca/: {outside_working[:5]}")

_, committed = git("diff", "--name-only", TASK_START, HEAD)
_, cum_working = git("diff", "--name-only", TASK_START)
cum_all = sorted(set(committed) | set(cum_working) | set(untracked))
outside_cum = [p for p in cum_all if not p.startswith(".pdca/")]
if outside_cum:
    failures.append(f"cumulative delta outside .pdca/: {outside_cum[:5]}")

with open(os.path.join(LOGS, "compat-step69.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step69 per-step compat recorded_utc={now()}\n")
    fh.write(f"HEAD={head_now} expected={HEAD}\n")
    fh.write(f"working_vs_HEAD_paths={len(working_all)} (modified={len(working)} untracked={len(untracked)})\n")
    fh.write(f"outside_pdca={outside_working}\n")
    for p in working_all:
        fh.write(f"  {p}\n")
    fh.write(f"RESULT={'PASS' if not outside_working and not failures else 'FAIL'}\n")

with open(os.path.join(LOGS, "task-start-compat-step69.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step69 cumulative task-start compat recorded_utc={now()}\n")
    fh.write(f"task_start={TASK_START} HEAD={head_now}\n")
    fh.write(f"committed_a35_to_HEAD_paths={len(committed)}\n")
    fh.write(f"cumulative_incl_working_paths={len(cum_all)}\n")
    fh.write(f"outside_pdca={outside_cum}\n")
    fh.write("note: baseline make verify-frontend at task start exit 0, 32 passed (not full gate); no production/test/build-contract paths in delta\n")
    fh.write(f"RESULT={'PASS' if not outside_cum and not failures else 'FAIL'}\n")

print(f"working_paths={len(working_all)} outside={outside_working[:3]} cumulative_paths={len(cum_all)} outside_cum={outside_cum[:3]}")
print(f"failures={failures}")
sys.exit(1 if failures else 0)
