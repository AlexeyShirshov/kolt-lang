#!/usr/bin/env python3
"""Fix single-backslash-n escapes inside NEWBLOCK extra= strings of
adapt_runner32.py (they must be double-backslash in the generator so
the generated runner contains a \\n escape, not a raw newline)."""
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step32/adapt_runner32.py"
t=open(p,encoding="utf-8").read()
bs=chr(92)
for tail in ("cancelFlag=0", "query", "credit"):
    old=tail+bs+"n\")"
    new=tail+bs+bs+"n\")"
    n=t.count(old)
    print(tail, n)
    assert n>=1, tail
    t=t.replace(old,new)
open(p,"w",encoding="utf-8",newline="\n").write(t)
print("fixed")
