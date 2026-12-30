#!/usr/bin/env python3
import datetime, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step60"
LOG=STEP+"/logs/runner60-stdout.log"
os.makedirs(os.path.dirname(LOG), exist_ok=True)
argv=["python3", STEP+"/run_step60.py"]
start=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
p=subprocess.run(argv, cwd=WT, capture_output=True, text=True)
end=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
with open(LOG,"w",encoding="utf-8") as fh:
    fh.write(f"# runner60 wrapper recorded_utc_start={start} end={end}\n")
    fh.write(f"cwd={WT}\nargv={argv!r}\nexit={p.returncode}\n--- stdout ---\n{p.stdout}--- stderr ---\n{p.stderr}")
print(f"runner60 exit={p.returncode} log={LOG}")
print(p.stdout[-3000:])
print(p.stderr[-2000:], file=sys.stderr)
sys.exit(p.returncode)
