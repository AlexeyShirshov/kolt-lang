#!/usr/bin/env python3
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step60/collect_compat60.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
t=open(P,encoding="utf-8").read()
t=t.replace("step59","step60").replace("Step 59","Step 60")
assert "/rv1/step60" in t and "compat-step60.log" in t and "task-start-compat-step60.log" in t
open(P,"w",encoding="utf-8").write(t)
print(f"adapted compat pre={pre} post={sha(P)}")
