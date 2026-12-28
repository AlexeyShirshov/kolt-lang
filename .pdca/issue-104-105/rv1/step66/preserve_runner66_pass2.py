#!/usr/bin/env python3
"""Preserve runner second-pass evidence (exit 1): cancelbefore passed;
ack-first regressions failed only because the new host gate messages
contained the substrings TASK_CANCEL_EXTRACT / TASK_FAULT_EXTRACT,
which the predicate/runner count as extract lines. Fix: reword those
two messages (adapt_host66c.py); no protocol change."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
LOGS=WT+"/.pdca/issue-104-105/rv1/step66/logs"
DST=LOGS+"/first-failed-runner-pass2"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
os.makedirs(DST,exist_ok=True)
for n in ["earlycancel-summary.log","regression-cancelmig-001.log","run-cancelmig-001.log","run-faultreg-seed7.log"]:
    src=os.path.join(LOGS,n); dst=os.path.join(DST,n)
    shutil.copyfile(src,dst); assert sha(src)==sha(dst)
    print(f"preserved {n} sha256={sha(dst)}")
tr=open(os.path.join(DST,"run-cancelmig-001.log"),encoding="utf-8").read()
assert "TASK_CANCEL_EXTRACT below" in tr and "RESULT=OK mode=cancelmig" in tr
print("preserve_runner66_pass2 PASS")
