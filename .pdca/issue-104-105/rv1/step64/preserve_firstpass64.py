#!/usr/bin/env python3
"""Preserve verifier first-pass log verbatim (sole failure was the
preservation check itself before its snapshot existed, as in step 63).
Candidate traces/host/fixture/IR unchanged between verifier passes."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/issue-104-105/rv1/step64/logs/verify-step64.log"
DST=WT+"/.pdca/issue-104-105/rv1/step64/logs/first-failed/verify-step64-firstpass.log"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
os.makedirs(os.path.dirname(DST),exist_ok=True)
shutil.copyfile(SRC,DST)
assert sha(SRC)==sha(DST)
txt=open(DST,encoding="utf-8").read()
assert "FAIL first-verifier-pass-preserved" in txt and "RESULT=FAIL 223/224" in txt, txt[-300:]
print(f"preserved {DST} sha256={sha(DST)}")
