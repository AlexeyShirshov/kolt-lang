#!/usr/bin/env python3
"""Preserve step67 verifier first pass verbatim."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S67=WT+"/.pdca/issue-104-105/rv1/step67"
src=S67+"/logs/verify-step67.log"
dst=S67+"/logs/first-failed/verify-step67-firstpass.log"
os.makedirs(os.path.dirname(dst),exist_ok=True)
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
shutil.copyfile(src,dst)
print(f"preserved first verifier pass sha256={sha(dst)} size={os.path.getsize(dst)}")
assert sha(src)==sha(dst)
