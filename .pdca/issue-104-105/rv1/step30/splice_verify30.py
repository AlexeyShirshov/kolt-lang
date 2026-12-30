#!/usr/bin/env python3
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
V = WT + "/.pdca/issue-104-105/rv1/step30/verify_step30.py"
B = WT + "/.pdca/issue-104-105/rv1/step30/runs_block30.txt"
t = open(V, encoding="utf-8").read()
block = open(B, encoding="utf-8").read()
start_marker = "# 5. canonical migration runs"
end_marker = "# 6. obtain-only control"
i = t.find(start_marker)
j = t.find(end_marker)
assert i >= 0 and j > i, (i, j)
t = t[:i] + block + t[j:]
open(V, "w", encoding="utf-8").write(t)
print(f"spliced runs block chars={len(block)} new_size={len(t)}")
