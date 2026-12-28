#!/usr/bin/env python3
"""Runner-only fix: correct ordering is ack < CLR_CONTINUATION_ENTER <
TASK_RESULT_EXTRACT (the extract callback runs inside the trampoline the
continuation entered). Preserve the failed-assertion run logs first.
Candidate (compiler/host/bridge) unchanged."""
import os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"
dst = S55 + "/logs/first-failed-runner-order"
os.makedirs(dst, exist_ok=True)
for fn in ("run-after-seed7.log", "run-outcome-minus2147483647.log", "run-outcome-minus2147483648.log"):
    shutil.copyfile(S55 + "/logs/" + fn, dst + "/" + fn)
rp = S55 + "/run_step55.py"
r = open(rp, encoding="utf-8").read()
old = """    ia, ie, ic = order_of(out, "HOST_ACK_RETURN ", "TASK_RESULT_EXTRACT ", "CLR_CONTINUATION_ENTER ")
    if not (ia >= 0 and ie > ia and ic > ie):
        problems.append(f"ordering ack/extract/continuation idx={ia}/{ie}/{ic}")"""
new = """    ia, ie, ic = order_of(out, "HOST_ACK_RETURN ", "TASK_RESULT_EXTRACT ", "CLR_CONTINUATION_ENTER ")
    if not (ia >= 0 and ic > ia and ie > ic):
        problems.append(f"ordering ack<continuation<extract idx={ia}/{ic}/{ie}")"""
assert r.count(old) == 1
r = r.replace(old, new)
open(rp, "w", encoding="utf-8", newline="\n").write(r)
print("runner ordering fixed; failed-assertion logs preserved")
