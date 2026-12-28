#!/usr/bin/env python3
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step66/adapt_runner66.py"
t=open(P,encoding="utf-8").read()
old="rep('''"+" "*14+'"no cancel, fault or handoff credit;'
new="rep('''"+" "*13+'"no cancel, fault or handoff credit;'
assert t.count(old)==1, t.count(old)
t=t.replace(old,new,1)
open(P,"w",encoding="utf-8").write(t)
print("fix_adapt_runner66 PASS")
