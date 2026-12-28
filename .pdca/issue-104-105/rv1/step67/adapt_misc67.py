#!/usr/bin/env python3
"""Adapt collect_compat67.py and copy_checkpoint_freeze67.py (copies of the
step66 scripts) to step67 by step-number replacement only."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S67=WT+"/.pdca/issue-104-105/rv1/step67"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
for rel, expect in [("collect_compat67.py","b10d8ce3538dfc3b26d45eeaf46d675552b3a2c9e675b7043c34bd53b2b831a6"),
                    ("copy_checkpoint_freeze67.py","536978c4dddc3dbd0617e0ba890c7fff2d2e23c30e3fd43cac568de390753ddd")]:
    p=S67+"/"+rel
    assert sha(p)==expect, (rel, sha(p))
    t=open(p,encoding="utf-8").read()
    t=t.replace("step66","step67").replace("Step 66","Step 67")
    open(p,"w",encoding="utf-8",newline="\n").write(t)
    print(f"{rel} adapted sha256={sha(p)}")
print("adapt_misc67 PASS")
