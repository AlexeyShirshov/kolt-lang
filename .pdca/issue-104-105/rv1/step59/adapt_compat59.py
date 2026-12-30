#!/usr/bin/env python3
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/collect_compat59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="757fdeeddad6ce9dacdd87747a0c6308d9448896e4c83bcd2f45ce6ae3492690", pre
t=open(P,encoding="utf-8").read()
for old,new in [("Step 36","Step 59"),("step36","step59"),("compat-step36","compat-step59"),("task-start-compat-step36","task-start-compat-step59"),("/rv1/step36","/rv1/step59")]:
    t=t.replace(old,new)
open(P,"w",encoding="utf-8").write(t)
print(f"adapted compat pre={pre} post={sha(P)}")
