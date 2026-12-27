#!/usr/bin/env python3
"""Preserve n=1 candidate snapshots before corrective n=2 edits."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
SNAP=STEP+"/n1-snapshots"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1<<20), b""): h.update(c)
    return h.hexdigest()
os.makedirs(SNAP,exist_ok=True)
FILES=[
 "observation-step40.md","do-report-step40.md","native-region-boundary.md",
 "check-packet-step40-pending-attestation.md","check-receipt-step40-ready.md",
 "compiler/kolt_mixed_native.py","bridge/bridge.c","fixture/SyncProbe.cs","host/Program.cs",
 "inspector-il/Program.cs","samples/mixedsync.kolt","run_step40.py","verify_step40.py",
 "build/mixedsync.ll","build/libmixedsync.so","build/host-out/MixedHost.dll",
 "build/fixture-out/InteropProbe.dll",
]
lines=[]
for rel in FILES:
    src=os.path.join(STEP,rel); dst=os.path.join(SNAP,rel.replace("/","__"))
    shutil.copyfile(src,dst)
    same=sha(src)==sha(dst)
    lines.append(f"{rel} -> n1-snapshots/{os.path.basename(dst)} sha256={sha(src)} identical={same}")
    assert same, rel
src=WT+"/.pdca/status/issue-104-105.md"; dst=SNAP+"/status-n1-frozen.md"
shutil.copyfile(src,dst)
lines.append(f"status -> n1-snapshots/status-n1-frozen.md sha256={sha(src)} identical={sha(src)==sha(dst)}")
assert sha(src)=="10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643", sha(src)
# comparable n=1 regression traces (managed caller in handwritten host)
for rel in ["logs/run-mixed-seed7.log","logs/run-mixed-seed1000.log","logs/il-inspector-host.log","logs/mixed-summary.log"]:
    src=os.path.join(STEP,rel); dst=os.path.join(SNAP,rel.replace("/","__"))
    shutil.copyfile(src,dst)
    lines.append(f"{rel} -> n1-snapshots/{os.path.basename(dst)} sha256={sha(src)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst), rel
with open(SNAP+"/manifest.log","w",encoding="utf-8") as fh:
    fh.write("# step40 n=1 snapshots preserved before corrective n=2\n"+"\n".join(lines)+"\n")
print("preserve_n1_40 OK")
for ln in lines: print(ln)
print(f"manifest sha256={sha(SNAP+'/manifest.log')}")
