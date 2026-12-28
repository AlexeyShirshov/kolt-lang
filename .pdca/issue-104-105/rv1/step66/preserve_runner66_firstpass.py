#!/usr/bin/env python3
"""Preserve runner first-pass evidence verbatim (exit 1): credited
cancelbefore traces were RESULT=OK/process exit 0 but the runner's
order lists and the ack-first regression host gate observations
raced (continuation on B can extract+release before A prints the
gate status; gate-done prints race with continuation-enter prints).
Fixes are confined to host ack-first gate observation and helper
order lists (adapt_*66b.py); compiler/bridge/fixture and the
cancelbefore ordering are unchanged."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
LOGS=WT+"/.pdca/issue-104-105/rv1/step66/logs"
DST=LOGS+"/first-failed-runner"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
os.makedirs(DST,exist_ok=True)
names=["earlycancel-summary.log","regression-earlycancel-summary.log",
       "run-cancelbefore-001.log","run-cancelbefore-002.log","run-cancelbefore-seed0.log",
       "run-cancelmig-001.log","run-cancelmig-002.log","run-cancel-seed0.log",
       "run-faultreg-seed7.log","run-after-seed7.log",
       "regression-cancelbefore-001.log","regression-faultreg-seed7.log","regression-after-seed7.log"]
for n in names:
    src=os.path.join(LOGS,n); dst=os.path.join(DST,n)
    shutil.copyfile(src,dst)
    assert sha(src)==sha(dst)
    print(f"preserved {n} sha256={sha(dst)}")
summ=open(os.path.join(DST,"earlycancel-summary.log"),encoding="utf-8").read()
assert "run=cancelbefore-seed7-run1 exit=0" in summ
cb=open(os.path.join(DST,"run-cancelbefore-001.log"),encoding="utf-8").read()
assert "RESULT=OK mode=cancelbefore" in cb
print("preserve_runner66_firstpass PASS")
