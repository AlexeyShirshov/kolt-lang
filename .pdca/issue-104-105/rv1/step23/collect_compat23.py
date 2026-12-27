#!/usr/bin/env python3
"""Step 23 compat: tracked delta vs HEAD (status only) and cumulative delta
from task-start a35bd10c..HEAD (all paths under .pdca/). No product runs."""
import os, subprocess, sys, datetime
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step23"
TASKSTART="a35bd10c25993937e578e981adc92c2c908fc7a4"
def git(*a):
    p=subprocess.run(["git"]+list(a),cwd=WT,capture_output=True,text=True)
    return p.returncode,p.stdout,p.stderr
def main():
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_h,head,_=git("rev-parse","HEAD"); head=head.strip()
    rc_d,diff,_=git("diff","--name-only","HEAD"); names=[x for x in diff.splitlines() if x]
    rc_c,count,_=git("rev-list","--count",f"{TASKSTART}..HEAD"); count=count.strip()
    rc_n,delta,_=git("diff","--name-only",f"{TASKSTART}..HEAD"); paths=[x for x in delta.splitlines() if x]
    outside=[p for p in paths if not p.startswith(".pdca/")]
    rc_s,st,_=git("status","--short")
    ok_vs = (rc_h==0 and rc_d==0 and names==[".pdca/status/issue-104-105.md"])
    ok_cum = (rc_c==0 and rc_n==0 and not outside)
    os.makedirs(STEP+"/logs",exist_ok=True)
    with open(STEP+"/logs/compat-step23.log","w") as fh:
        fh.write("# compat-step23 (vs HEAD)\n")
        fh.write(f"utc={now} HEAD={head} exit={rc_h}\n")
        fh.write(f"git diff --name-only HEAD exit={rc_d} paths={names}\n")
        fh.write(f"git status --short:\n{st}\n")
        fh.write(f"RESULT={'PASS' if ok_vs else 'FAIL'}\n")
    with open(STEP+"/logs/task-start-compat-step23.log","w") as fh:
        fh.write("# task-start-compat-step23 (cumulative)\n")
        fh.write(f"utc={now} task_start={TASKSTART} HEAD={head}\n")
        fh.write(f"commits_since_task_start={count} (exit {rc_c})\n")
        fh.write(f"git diff --name-only {TASKSTART}..HEAD exit={rc_n} tracked_delta_paths={len(paths)} outside_pdca={outside}\n")
        fh.write(f"RESULT={'PASS' if ok_cum else 'FAIL'}\n")
    print(f"compat_vs_head={'PASS' if ok_vs else 'FAIL'} names={names}")
    print(f"task_start_compat={'PASS' if ok_cum else 'FAIL'} commits={count} delta_paths={len(paths)} outside={outside}")
    return 0 if (ok_vs and ok_cum) else 1
if __name__=="__main__": sys.exit(main())
