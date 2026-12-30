#!/usr/bin/env python3
"""Preserve verifier first-pass log verbatim (sole failure was the
preservation check itself before its snapshot existed, as in steps
32/63/64). Candidate traces/host/fixture/IR unchanged between
verifier passes."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/issue-104-105/rv1/step65/logs/verify-step65.log"
DST=WT+"/.pdca/issue-104-105/rv1/step65/logs/first-failed/verify-step65-firstpass.log"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
os.makedirs(os.path.dirname(DST),exist_ok=True)
shutil.copyfile(SRC,DST)
assert sha(SRC)==sha(DST)
txt=open(DST,encoding="utf-8").read()
assert "FAIL first-verifier-pass-preserved" in txt and "RESULT=FAIL 182/183" in txt, txt[-300:]
print(f"preserved {DST} sha256={sha(DST)}")
