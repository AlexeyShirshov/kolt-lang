#!/usr/bin/env python3
"""Preserve n=1 snapshots BEFORE substantive corrective edits (n=2).
Copies candidate/report/evidence set into n1-snapshots/ with manifest.log
of sha256 identities. Also pins CHECK r1 + scout observation (copies)."""
import hashlib, os, shutil, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
SNAP=S41+"/n1-snapshots"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
files=[
 "observation-step41.md","do-report-step41.md",
 "check-packet-step41-pending-attestation.md","check-receipt-step41-ready.md",
 "logs/analysis41.json","logs/analysis41-summary.log","logs/verify-step41.log",
 "logs/host-timing-1.log","logs/control-timing-1.log","logs/control-timing-2.log",
 "logs/host-verify.log","logs/control-verify.log","logs/inspector-host.log",
 "src/kernel.ll","src/control.c","host/Program.cs","host/host.csproj",
 "inspector/Program.cs","run_step41.py","analyze41.py","verify_step41.py",
 "build/kernel.o","build/libsyncbase.so","build/control",
 "check-report-step41-r1.md","step41-kernel-equivalence-allocation-observation.md",
]
os.makedirs(SNAP,exist_ok=True)
lines=[]
for rel in files:
    src=os.path.join(S41,rel)
    assert os.path.isfile(src), rel
    dst=os.path.join(SNAP,rel.replace("/","__"))
    shutil.copy2(src,dst)
    assert sha(dst)==sha(src), rel
    lines.append(f"{sha(src)}  {rel} -> n1-snapshots/{rel.replace('/','__')}")
# frozen status pair snapshot (attested 451ae165...)
st=WT+"/.pdca/status/issue-104-105.md"
assert sha(st)=="451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0", sha(st)
shutil.copy2(st,SNAP+"/status-n1-frozen.md")
lines.append(f"{sha(st)}  STATUS -> n1-snapshots/status-n1-frozen.md")
ext="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
assert sha(ext)==sha(st)
man="\n".join(lines)+"\n"
open(SNAP+"/manifest.log","w",encoding="utf-8").write(man)
print(f"snapshots={len(lines)} manifest_sha256={sha(SNAP+'/manifest.log')}")
print(man)
