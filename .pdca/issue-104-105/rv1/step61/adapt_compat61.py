#!/usr/bin/env python3
"""Adapt collect_compat60 copy to step61 (paths/log names only)."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step61/collect_compat61.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
t=t.replace("step60","step61").replace("Step 60","Step 61")
assert "step60" not in t and "Step 60" not in t
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"compat adapted sha256={sha(P)}")
