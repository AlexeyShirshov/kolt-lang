#!/usr/bin/env python3
"""Preserve n=1 snapshots BEFORE substantive corrective edits (n=2).
Copies candidate/report/evidence set into n1-snapshots/ with manifest.log
of sha256 identities. Also pins CHECK r1 + scout observation."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S42=WT+"/.pdca/issue-104-105/rv1/step42"
SNAP=S42+"/n1-snapshots"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
files=[
 "observation-step42.md","do-report-step42.md",
 "check-packet-step42-pending-attestation.md","check-receipt-step42-ready.md",
 "logs/analysis42.json","logs/analysis42-summary.log","logs/verify-step42.log",
 "logs/host-verify.log","logs/inspector-host.log","logs/il-inspect.log",
 "logs/stampcost-1.log","logs/stampcost-2.log","logs/stampcost-3.log",
 "logs/external-checkpoint-copy-freeze-step42.log",
 "src/kernel.ll","src/stamp.c","host/Program.cs","host/host.csproj",
 "inspector/Program.cs","run_step42.py","analyze42.py","verify42.py",
 "build/kernel.o","build/libgcprog.so",
 "check-report-step42-r1.md","step42-iteration-bound-endpoints-observation.md",
]
os.makedirs(SNAP,exist_ok=True)
lines=[]
for rel in files:
    src=os.path.join(S42,rel)
    assert os.path.isfile(src), rel
    dst=os.path.join(SNAP,rel.replace("/","__"))
    shutil.copy2(src,dst)
    assert sha(dst)==sha(src), rel
    lines.append(f"{sha(src)}  {rel} -> n1-snapshots/{rel.replace('/','__')}")
st=WT+"/.pdca/status/issue-104-105.md"
assert sha(st)=="4da599addc6be0bf70ea2b4b7b0b0afbf9c5d85fd7fed64f125a5414c4926816", sha(st)
shutil.copy2(st,SNAP+"/status-n1-frozen.md")
lines.append(f"{sha(st)}  STATUS -> n1-snapshots/status-n1-frozen.md")
ext="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
assert sha(ext)==sha(st)
man="\n".join(lines)+"\n"
open(SNAP+"/manifest.log","w",encoding="utf-8").write(man)
print(f"snapshots={len(lines)} manifest_sha256={sha(SNAP+'/manifest.log')}")
print(man)
