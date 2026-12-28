#!/usr/bin/env python3
"""Adapt copied step61 bookkeeping scripts to step62 (paths/names only;
compat collector step61->step62, freeze checkpoint copy step61->step62)."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
for rel in ["collect_compat62.py","copy_checkpoint_freeze62.py"]:
    P=WT+"/.pdca/issue-104-105/rv1/step62/"+rel
    t=open(P,encoding="utf-8").read()
    assert "step61" in t or "Step 61" in t, rel
    t=t.replace("step61","step62").replace("Step 61","Step 62")
    assert "step62" in t
    open(P,"w",encoding="utf-8",newline="\n").write(t)
    print(rel, sha(P))
