#!/usr/bin/env python3
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
t=open(p,encoding="utf-8").read()
for marker in ["36 → basis:", "Current step: 36", "шаг 36 authorized NOT opened", "Step 36 authorized NOT opened", "### Step 35\n", "## Campaign outcome", "Cycle: 35"]:
    i=t.find(marker)
    print(f"\n=== marker {marker!r} idx={i} count={t.count(marker)} ===")
    if i>=0:
        print(t[max(0,i-200):i+1800])
