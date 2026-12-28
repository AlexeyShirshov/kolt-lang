#!/usr/bin/env python3
"""Preserve n=2 candidate snapshots before corrective fix 2 (n=3)."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
SNAP=STEP+"/n2-snapshots"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1<<20), b""): h.update(c)
    return h.hexdigest()
os.makedirs(SNAP,exist_ok=True)
FILES=[
 "observation-step39.md","do-report-step39.md",
 "check-packet-step39-pending-attestation-n2.md","check-receipt-step39-recheck-n2-ready.md",
 "check-report-step39-r1.md","check-report-step39-r2.md","check-report-step39-r3.md",
 "scout-step39-repeat-stale-token.md","repeat-stale-token-natural-reuse-round1.md",
 "compiler/kolt_repeat_native.py","bridge/bridge.c","host/Program.cs","host-sequential/Program.cs",
 "round1-probehost/Program.cs","build/librepeat.so","build/migrationawait.ll","build/migrationawait-lowered.ll",
 "logs/round1-n2/round1-n2-summary.log","logs/round1-n2/run-stale-query-seed7.log",
]
lines=[]
for rel in FILES:
    src=os.path.join(STEP,rel); dst=os.path.join(SNAP,rel.replace("/","__"))
    shutil.copyfile(src,dst)
    assert sha(src)==sha(dst), rel
    lines.append(f"{rel} -> n2-snapshots/{os.path.basename(dst)} sha256={sha(src)} identical=True")
src=WT+"/.pdca/status/issue-104-105.md"; dst=SNAP+"/status-n2-frozen.md"
shutil.copyfile(src,dst)
assert sha(src)=="a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7", sha(src)
lines.append(f"status -> n2-snapshots/status-n2-frozen.md sha256={sha(src)} identical=True")
with open(SNAP+"/manifest.log","w",encoding="utf-8") as fh:
    fh.write("# step39 n=2 snapshots preserved before corrective fix 2 (n=3)\n"+"\n".join(lines)+"\n")
print("preserve_n2_39 OK")
for ln in lines: print(ln)
print(f"manifest sha256={sha(SNAP+'/manifest.log')}")
