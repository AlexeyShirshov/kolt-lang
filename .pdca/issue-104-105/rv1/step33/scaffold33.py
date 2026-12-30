#!/usr/bin/env python3
"""Step33 scaffold: copy accepted step32 sources into step33 (excluding obj/build/logs/pycache)."""
import os, shutil, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S32=WT+"/.pdca/issue-104-105/rv1/step32"
S33=WT+"/.pdca/issue-104-105/rv1/step33"
def cp(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(dst, hashlib.sha256(open(dst,'rb').read()).hexdigest())
# compiler identical to step32 (generated resume segment already branches
# canceled/faulted/success; step33 delta is fixture/host race orchestration)
cp(S32+"/compiler/kolt_cancel_native.py", S33+"/compiler/kolt_race_native.py")
cp(S32+"/bridge/bridge.c", S33+"/bridge/bridge.c")
cp(S32+"/host/Program.cs", S33+"/host/Program.cs")
cp(S32+"/inspector/Program.cs", S33+"/inspector/Program.cs")
t=open(S32+"/inspector/Step32Inspector.csproj",encoding="utf-8").read().replace("Step32Inspector","Step33Inspector")
os.makedirs(S33+"/inspector",exist_ok=True)
open(S33+"/inspector/Step33Inspector.csproj","w",encoding="utf-8",newline="\n").write(t)
for fx in ("fixture-completed","fixture-pending","fixture-fault","fixture-cancel"):
    for fn in ("Reader.cs","InteropProbe.csproj"):
        cp(f"{S32}/{fx}/{fn}", f"{S33}/{fx}/{fn}")
# fixture-race starts as fixture-cancel copy (Reader.cs edited next: gated race surface)
for fn in ("Reader.cs","InteropProbe.csproj"):
    cp(f"{S32}/fixture-cancel/{fn}", f"{S33}/fixture-race/{fn}")
for h in ("host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj"):
    cp(f"{S32}/{h}", f"{S33}/{h}")
# host-race csproj from host-cancel: rename assembly/exe, point at fixture-race, define RACE_FIXTURE
t=open(S32+"/host-cancel/CancelHost.csproj",encoding="utf-8").read()
t=t.replace("CancelHost","RaceHost").replace("../fixture-cancel/InteropProbe.csproj","../fixture-race/InteropProbe.csproj").replace("CANCEL_FIXTURE","RACE_FIXTURE")
os.makedirs(S33+"/host-race",exist_ok=True)
open(S33+"/host-race/RaceHost.csproj","w",encoding="utf-8",newline="\n").write(t)
for fn in sorted(os.listdir(S32+"/samples")):
    if fn.endswith(".kolt"):
        cp(S32+"/samples/"+fn, S33+"/samples/"+fn)
t=open(S32+"/collect_compat32.py",encoding="utf-8").read().replace("step32","step33").replace("Step 32 compatibility","Step 33 compatibility")
open(S33+"/collect_compat33.py","w",encoding="utf-8",newline="\n").write(t)
os.makedirs(S33+"/logs",exist_ok=True)
print("scaffold done")
