#!/usr/bin/env python3
import re
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
t=open(p,encoding="utf-8").read()
for pat in ["Current step: 43","credited: pending (opened N=42","→ evidence: .pdca/issue-104-105/rv1/step42/","шаг 43 authorized NOT opened","Cycle: 42   Plan revision: r1   Attempt: 2/3","42 → basis: accepted Step 41","### Step 42"]:
    idxs=[m.start() for m in re.finditer(re.escape(pat), t)]
    print(pat, "count=", len(idxs))
    for i in idxs[:2]:
        print("  ...", t[max(0,i-120):i+300].replace("\n"," ")[:430])
print("ends_with_newline=", t.endswith("\n"))
print("has_step43_section=", "### Step 43\n" in t)
