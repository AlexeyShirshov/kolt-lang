#!/usr/bin/env python3
import sys
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md"
s=open(P).read()
def show(label, needle, before=0, after=900):
    i=s.find(needle)
    print(f"=== {label} count={s.count(needle)} idx={i}")
    if i>=0:
        print(repr(s[max(0,i-before):i+after]))
    print()
show("steps15","15 → basis:",0,700)
show("current15","Current step: 15",0,300)
show("seed15tail","шаг 15 authorized NOT opened, successor locator .pdca/issue-104-105/rv1/step15/.",-200,300)
show("stopverdict","Step 15 authorized NOT opened)",0,200)
show("checkpoint15","Boundary-шаг15 (outgoing)",0,700)
show("external15","Step15-boundary",0,900)
show("boundary15decisions","Boundary шага 15 (outgoing writer шага 14)",0,900)
show("campaignoutcome","## Campaign outcome",0,300)
show("lastprogress","no Step 15 implementation/tests/commit/external write beyond designated boundary checkpoint copy this dispatch",0,300)
show("step14section","### Step 14\n",0,200)
print("lines=",s.count(chr(10)))
# print last 5 progress rows repr
rows=[l for l in s.splitlines() if " | " in l and l[:4] in ("2026",)]
for r in rows[-3:]:
    print("ROW:",repr(r[:500]))
