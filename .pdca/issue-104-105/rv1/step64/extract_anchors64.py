#!/usr/bin/env python3
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
t=open(WT+"/.pdca/status/issue-104-105.md",encoding="utf-8").read()
for key in ["credited: pending (opened N=63", "Current step: 64", "шаг 64 authorized NOT opened;", "Phase: DO   Cycle: 63", "→ evidence: .pdca/issue-104-105/rv1/step64/", "Step 63 closed N=63/r=1/n=1/3", "### Step 63\n", "## Campaign outcome"]:
    i=t.find(key)
    print(f"--- {key!r} count={t.count(key)} idx={i}")
    if i>=0:
        print(t[max(0,i-60):i+700].replace("\n","\\n")[:760])
print("size", os.path.getsize(WT+"/.pdca/status/issue-104-105.md"))
print("has step64 heading", "### Step 64\n" in t)
