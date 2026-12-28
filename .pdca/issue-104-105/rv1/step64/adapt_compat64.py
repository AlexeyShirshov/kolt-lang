#!/usr/bin/env python3
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step64/collect_compat64.py"
t=open(P,encoding="utf-8").read()
assert "step63" in t
t=t.replace("step63","step64").replace("Step 63 compatibility","Step 64 compatibility")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted compat; size",os.path.getsize(P))
