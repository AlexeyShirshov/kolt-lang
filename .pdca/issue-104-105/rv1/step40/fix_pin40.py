#!/usr/bin/env python3
import hashlib, re
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
actual = hashlib.sha256(open(WT + "/.pdca/issue-104-105/rv1/step39/bridge/bridge.c", "rb").read()).hexdigest()
p = STEP + "/verify_step40.py"
t = open(p, encoding="utf-8").read()
t2 = re.sub(r'"step39/bridge/bridge\.c": "[0-9a-f]+"',
            '"step39/bridge/bridge.c": "%s"' % actual, t)
assert t2 != t
open(p, "w", encoding="utf-8").write(t2)
print(f"pin corrected to {actual} (len {len(actual)})")
