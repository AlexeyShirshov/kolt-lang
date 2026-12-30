#!/usr/bin/env python3
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
t=open(WT+"/.pdca/status/issue-104-105.md",encoding="utf-8").read()
for key in ["105-FAULT-MIGRATION-1..4", "credited: pending (authorized NOT opened; критерии 105-FAULT-MIGRATION", "64 → basis: accepted Step 63", "шаг 64 — один воспроизводимый"]:
    i=t.find(key)
    print(f"--- {key!r} count={t.count(key)} idx={i}")
    if i>=0:
        print(t[max(0,i-400):i+900].replace("\n","\\n"))
        print()
