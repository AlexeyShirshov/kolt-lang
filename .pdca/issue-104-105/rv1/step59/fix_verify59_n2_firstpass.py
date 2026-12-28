#!/usr/bin/env python3
"""Verifier-only fix after preserved n2 first pass (325/327, log in
logs/first-failed/verify-step59-n2-firstpass.log sha256 058f22c4...):
the new handle-after-both-attempts check expected deferred=True while
the host prints deferred=true (lowercase literal it also uses in the
runner). Align expectation; candidate unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/verify_step59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="f5d8c6f62df27fe95511cf66a1c0bd603b3d07d3a95044161ce0d3fb0acb1e63", pre
t=open(P,encoding="utf-8").read()
old='fld(deferred, "deferred") == "True"'
assert t.count(old)==1, t.count(old)
t=t.replace(old,'fld(deferred, "deferred") == "true"')
open(P,"w",encoding="utf-8").write(t)
print(f"fixed verifier n2 pre={pre} post={sha(P)}")
