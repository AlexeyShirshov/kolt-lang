#!/usr/bin/env python3
"""Step32 scaffold: copy accepted step31 sources into step32 (excluding obj/build/logs/pycache)."""
import os, shutil, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S31=WT+"/.pdca/issue-104-105/rv1/step31"
S32=WT+"/.pdca/issue-104-105/rv1/step32"
def cp(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(dst, hashlib.sha256(open(dst,'rb').read()).hexdigest())
cp(S31+"/compiler/kolt_fault_native.py", S32+"/compiler/kolt_cancel_native.py")
cp(S31+"/bridge/bridge.c", S32+"/bridge/bridge.c")
cp(S31+"/host/Program.cs", S32+"/host/Program.cs")
cp(S31+"/inspector/Program.cs", S32+"/inspector/Program.cs")
t=open(S31+"/inspector/Step31Inspector.csproj",encoding="utf-8").read().replace("Step31Inspector","Step32Inspector")
os.makedirs(S32+"/inspector",exist_ok=True)
open(S32+"/inspector/Step32Inspector.csproj","w",encoding="utf-8",newline="\n").write(t)
for fx in ("fixture-completed","fixture-pending","fixture-fault"):
    for fn in ("Reader.cs","InteropProbe.csproj"):
        cp(f"{S31}/{fx}/{fn}", f"{S32}/{fx}/{fn}")
# fixture-cancel = pending copy (Reader.cs edited next: CTS-bound cancellation)
for fn in ("Reader.cs","InteropProbe.csproj"):
    cp(f"{S31}/fixture-pending/{fn}", f"{S32}/fixture-cancel/{fn}")
cp(S31+"/host-completed/MigrationCompletedHost.csproj", S32+"/host-completed/MigrationCompletedHost.csproj")
cp(S31+"/host-fault/FaultHost.csproj", S32+"/host-fault/FaultHost.csproj")
# host-cancel csproj from host-fault: rename assembly/exe and point at fixture-cancel
t=open(S31+"/host-fault/FaultHost.csproj",encoding="utf-8").read()
t=t.replace("FaultHost","CancelHost").replace("../fixture-fault/InteropProbe.csproj","../fixture-cancel/InteropProbe.csproj")
os.makedirs(S32+"/host-cancel",exist_ok=True)
open(S32+"/host-cancel/CancelHost.csproj","w",encoding="utf-8",newline="\n").write(t)
for fn in sorted(os.listdir(S31+"/samples")):
    if fn.endswith(".kolt"):
        cp(S31+"/samples/"+fn, S32+"/samples/"+fn)
t=open(S31+"/collect_compat31.py",encoding="utf-8").read().replace("step31","step32").replace("Step 30 compatibility","Step 32 compatibility")
open(S32+"/collect_compat32.py","w",encoding="utf-8",newline="\n").write(t)
print("scaffold done")
