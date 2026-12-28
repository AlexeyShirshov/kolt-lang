#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
assert sha(P)=="ffdcb3bc1a4d66d1e46f6dd4c00c566c5b4e18762da57c66686366ba72f5a0ca", sha(P)
def rep(old,new):
    global t
    assert t.count(old)==1, (t.count(old), old[:120])
    t=t.replace(old,new,1)
rep("antecedentStatus=Canceled and TASK_CANCEL_EXTRACT below",
    "antecedentStatus=Canceled and the cancel-extract line below")
rep("antecedentStatus=Faulted and TASK_FAULT_EXTRACT below",
    "antecedentStatus=Faulted and the fault-extract line below")
open(P,"w",encoding="utf-8").write(t)
print("adapt_host66c PASS sha256="+sha(P))
