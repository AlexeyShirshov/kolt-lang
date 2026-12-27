#!/usr/bin/env python3
"""Preserve n=1 candidate snapshots before corrective n=2 edits."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
SNAP=STEP+"/n1-snapshots"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1<<20), b""): h.update(c)
    return h.hexdigest()
os.makedirs(SNAP,exist_ok=True)
FILES=[
 "observation-step39.md","do-report-step39.md",
 "check-packet-step39-pending-attestation.md","check-receipt-step39-ready.md",
 "check-receipt-step39-recheck-ready.md","check-report-step39-r1.md","check-report-step39-r2.md",
 "scout-step39-repeat-stale-token.md","repeat-stale-token-natural-reuse-round1.md",
 "compiler/kolt_repeat_native.py","bridge/bridge.c","host/Program.cs","host-sequential/Program.cs",
 "build/librepeat.so","build/migrationawait.ll","build/migrationawait-lowered.ll",
]
lines=[]
for rel in FILES:
    src=os.path.join(STEP,rel); dst=os.path.join(SNAP,rel.replace("/","__"))
    shutil.copyfile(src,dst)
    same=sha(src)==sha(dst)
    lines.append(f"{rel} -> n1-snapshots/{os.path.basename(dst)} sha256={sha(src)} identical={same}")
    assert same, rel
# status snapshot (round-1 frozen attested pair content at preservation time)
src=WT+"/.pdca/status/issue-104-105.md"; dst=SNAP+"/status-n1-frozen.md"
shutil.copyfile(src,dst)
lines.append(f"status -> n1-snapshots/status-n1-frozen.md sha256={sha(src)} identical={sha(src)==sha(dst)}")
assert sha(src)=="af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78"
with open(SNAP+"/manifest.log","w",encoding="utf-8") as fh:
    fh.write("# step39 n=1 snapshots preserved before corrective n=2\n"+"\n".join(lines)+"\n")
print("preserve_n1_39 OK")
for ln in lines: print(ln)
print(f"manifest sha256={sha(SNAP+'/manifest.log')}")
