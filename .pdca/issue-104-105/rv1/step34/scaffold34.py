#!/usr/bin/env python3
"""Step34 scaffold: copy accepted step33 sources into step34 (excluding obj/build/logs/pycache)."""
import os, shutil, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S33=WT+"/.pdca/issue-104-105/rv1/step33"
S34=WT+"/.pdca/issue-104-105/rv1/step34"
def cp(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(dst, hashlib.sha256(open(dst,'rb').read()).hexdigest())
# compiler identical to step33/step32 (generated trampoline already
# refuses retired tokens before any dereference; step34 delta is the
# host teardown-before-completion lifecycle + separated retired data)
cp(S33+"/compiler/kolt_race_native.py", S34+"/compiler/kolt_late_native.py")
cp(S33+"/bridge/bridge.c", S34+"/bridge/bridge.c")
cp(S33+"/host/Program.cs", S34+"/host/Program.cs")
cp(S33+"/inspector/Program.cs", S34+"/inspector/Program.cs")
t=open(S33+"/inspector/Step33Inspector.csproj",encoding="utf-8").read().replace("Step33Inspector","Step34Inspector")
os.makedirs(S34+"/inspector",exist_ok=True)
open(S34+"/inspector/Step34Inspector.csproj","w",encoding="utf-8",newline="\n").write(t)
for fx in ("fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race"):
    for fn in ("Reader.cs","InteropProbe.csproj"):
        cp(f"{S33}/{fx}/{fn}", f"{S34}/{fx}/{fn}")
for h in ("host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","host-race/RaceHost.csproj"):
    cp(f"{S33}/{h}", f"{S34}/{h}")
for fn in sorted(os.listdir(S33+"/samples")):
    if fn.endswith(".kolt"):
        cp(S33+"/samples/"+fn, S34+"/samples/"+fn)
t=open(S33+"/collect_compat33.py",encoding="utf-8").read().replace("step33","step34").replace("Step 33","Step 34")
open(S34+"/collect_compat34.py","w",encoding="utf-8",newline="\n").write(t)
os.makedirs(S34+"/logs",exist_ok=True)
print("scaffold done")
