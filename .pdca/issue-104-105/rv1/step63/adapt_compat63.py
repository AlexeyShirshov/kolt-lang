#!/usr/bin/env python3
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step63/collect_compat63.py"
t=open(P,encoding="utf-8").read()
t=t.replace("step62","step63").replace("Step 61 compatibility","Step 63 compatibility")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted compat; size",os.path.getsize(P))
