#!/usr/bin/env python3
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
p=WT+"/.pdca/status/issue-104-105.md"
t=open(p,encoding="utf-8").read()
out=[]
def around(label, needle, before=120, after=400):
    i=t.find(needle)
    out.append(f"=== {label} idx={i} count={t.count(needle)}")
    if i>=0:
        out.append(t[max(0,i-before):i+after].replace("\n","\\n"))
for label,needle in [
 ("phase-line","Phase: DO"),
 ("phase-act","Phase: ACT"),
 ("current27","Current step: 27"),
 ("step27steps","27 → basis"),
 ("planned27","(planned successor locator; overlay pdca-dotnet)\n"),
 ("overlay27","шаг 27 authorized NOT opened"),
 ("boundary27refresh","Step27-boundary refresh"),
 ("campaign-marker","## Campaign outcome"),
 ("checkpoint-head","Resume:"),
]:
    around(label,needle)
# print lines 18-34 lengths and first 500 chars each line number
lines=t.splitlines()
out.append(f"total_lines={len(lines)}")
for n in range(1,40):
    if n<=len(lines):
        out.append(f"L{n} len={len(lines[n-1])} :: {lines[n-1][:600]}")
log=WT+"/.pdca/issue-104-105/rv1/step27/logs/probe-status27.log"
os.makedirs(os.path.dirname(log),exist_ok=True)
open(log,"w",encoding="utf-8").write("\n".join(out)+"\n")
print(log)
