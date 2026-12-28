#!/usr/bin/env python3
"""Fix second harness build failure: Expect message strings in retired
probes still interpolated {retiredAck}. Preserve second failed logs."""
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
EV = WT + "/.pdca/issue-104-105/rv1/step55/evidence-round1"
dst = EV + "/logs/first-failed2"
os.makedirs(dst, exist_ok=True)
for fn in ("build-host-before.log", "build-host-inline.log"):
    shutil.copyfile(EV + "/logs/" + fn, dst + "/" + fn)
hp = EV + "/host-handoff/Program.cs"
h = open(hp, encoding="utf-8").read()
n = h.count("{retiredAck}")
assert n == 2, n
h = h.replace("{retiredAck}", "{retiredAckOutcome}")
open(hp, "w", encoding="utf-8", newline="\n").write(h)
print("fixed retired Expect interpolations x2; second failed logs preserved")
