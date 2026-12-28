#!/usr/bin/env python3
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step65/collect_compat65.py"
t=open(P,encoding="utf-8").read()
t=t.replace("/rv1/step32","/rv1/step65")
t=t.replace("compat-step32.log","compat-step65.log")
t=t.replace("task-start-compat-step32.log","task-start-compat-step65.log")
t=t.replace("# compat step32 vs HEAD","# compat step65 vs HEAD")
t=t.replace("# task-start compat step32","# task-start compat step65")
t=t.replace('"""Step 32 compatibility collector','"""Step 65 compatibility collector')
t=t.replace("only status/step32 evidence","only status/step65 evidence")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted compat65; size",os.path.getsize(P))
