#!/usr/bin/env python3
"""Fix round1 harness first build failure: HOST_RETIRED_PROBE log lines
still referenced retiredAck (renamed retiredAckOutcome). Preserve the
failed build logs under logs/first-failed/ first. Harness-only change."""
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
EV = WT + "/.pdca/issue-104-105/rv1/step55/evidence-round1"
dst = EV + "/logs/first-failed"
os.makedirs(dst, exist_ok=True)
for fn in ("build-host-before.log", "build-host-inline.log"):
    shutil.copyfile(EV + "/logs/" + fn, dst + "/" + fn)
hp = EV + "/host-handoff/Program.cs"
h = open(hp, encoding="utf-8").read()
old = '$"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} ack_result={retiredAck} " +'
new = '$"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} resume_outcome={retiredResumeOutcome} ack_result={retiredAckOutcome} ack_payload={retiredAckPayload} " +'
n = h.count(old)
assert n == 2, n
h = h.replace(old, new)
open(hp, "w", encoding="utf-8", newline="\n").write(h)
print("fixed retired probe log lines x2; first-failed build logs preserved")
