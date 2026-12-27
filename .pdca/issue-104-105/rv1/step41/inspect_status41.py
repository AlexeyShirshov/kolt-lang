#!/usr/bin/env python3
import sys
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
t=open(p,encoding="utf-8").read()
i=t.index("Current step:")
print(repr(t[i:i+2600]))
print("---phase-search---")
j=t.index("Phase:", i)
print(repr(t[j-40:j+400]))
for needle in ["шаг 41 authorized NOT opened;", "planned successor locator; overlay pdca-dotnet", "### Step 41", "## Campaign outcome"]:
    print(needle, "->", t.count(needle))
k=t.index("41 → basis:")
print(repr(t[k-20:k+1500]))
