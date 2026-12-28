#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/collect_compat66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="a5cd599b0439d1a40d87ba99613256c51318d527be905578bfa295a2000826af", sha(P)
t=open(P,encoding="utf-8").read()
t=t.replace("step65","step66").replace("Step 65","Step 66")
open(P,"w",encoding="utf-8").write(t)
print("adapt_compat66 PASS sha256="+sha(P))
