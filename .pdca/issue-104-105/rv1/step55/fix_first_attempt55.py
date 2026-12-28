#!/usr/bin/env python3
"""Fix first failed attempt: fastcompleted HOST_RETIRED_PROBE log still
referenced retiredAck (renamed to retiredAckOutcome by transform55)."""
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"
hp = S55 + "/host/Program.cs"
# preserve first failed runner logs
dst = S55 + "/logs/first-failed"
os.makedirs(dst, exist_ok=True)
for fn in ("build-host-completed.log", "build-host-cancel.log"):
    src = S55 + "/logs/" + fn
    if os.path.isfile(src):
        shutil.copyfile(src, dst + "/" + fn)
h = open(hp, encoding="utf-8").read()
old = '$"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} ack_result={retiredAck} " +'
new = '$"HOST_RETIRED_PROBE token={Ptr(token)} resume_result={retiredResume} resume_outcome={retiredResumeOutcome} ack_result={retiredAckOutcome} ack_payload={retiredAckPayload} " +'
n = h.count(old)
assert n == 1, n
h = h.replace(old, new)
open(hp, "w", encoding="utf-8", newline="\n").write(h)
print("fixed fastcompleted retired probe log; first-failed logs preserved")
