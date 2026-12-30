#!/usr/bin/env python3
"""Predicate-only fix after preserved runner n2 attempt 1 (exit 1 only on
gc-own-resume predicate receipts): host prints deferred=true (lowercase
literal) while the new predicate check expected True. Align expectation
to the printed token; candidate protocol/traces unchanged in kind."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/own_predicate59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="7fd17b9a3a983533a4e6760833110499fba383d161a130e6824e06a41ade2d7e", pre
t=open(P,encoding="utf-8").read()
old='or fld(deferred, "deferred") != "True"'
assert t.count(old)==1
t=t.replace(old,'or fld(deferred, "deferred") != "true"')
open(P,"w",encoding="utf-8").write(t)
print(f"fixed predicate n2 pre={pre} post={sha(P)}")
