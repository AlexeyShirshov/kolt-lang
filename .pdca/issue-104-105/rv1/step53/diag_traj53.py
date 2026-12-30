#!/usr/bin/env python3
import re
from pathlib import Path
S53 = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step53")
def norm_addr(s):
    return re.sub(r"0x[0-9A-Fa-f]+", "0xADDR", s)
def traj(t):
    out = []
    for ln in t.splitlines():
        if ln.startswith(("argv=", "utc_", "env_overrides", "RUN pid=")):
            continue
        out.append(norm_addr(ln))
    return out
t1 = traj((S53 / "runs/run1.log").read_text(encoding="utf-8"))
t2 = traj((S53 / "runs/run2.log").read_text(encoding="utf-8"))
print("len1", len(t1), "len2", len(t2))
for i, (a, b) in enumerate(zip(t1, t2)):
    if a != b:
        print("DIFF line", i)
        print(" run1:", a)
        print(" run2:", b)
if len(t1) != len(t2):
    print("extra1:", t1[len(t2):])
    print("extra2:", t2[len(t1):])
