#!/usr/bin/env python3
"""Step31 scaffold: copy accepted step30 sources into step31 (excluding obj/build/logs/pycache)."""
import os, shutil, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S30=WT+"/.pdca/issue-104-105/rv1/step30"
S31=WT+"/.pdca/issue-104-105/rv1/step31"
def cp(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(dst, hashlib.sha256(open(dst,'rb').read()).hexdigest())
cp(S30+"/compiler/kolt_handoff_native.py", S31+"/compiler/kolt_fault_native.py")
cp(S30+"/bridge/bridge.c", S31+"/bridge/bridge.c")
cp(S30+"/host/Program.cs", S31+"/host/Program.cs")
cp(S30+"/inspector/Program.cs", S31+"/inspector/Program.cs")
# inspector csproj renamed
t=open(S30+"/inspector/Step30Inspector.csproj",encoding="utf-8").read().replace("Step30Inspector","Step31Inspector").replace("Step30Inspector","Step31Inspector")
os.makedirs(S31+"/inspector",exist_ok=True)
open(S31+"/inspector/Step31Inspector.csproj","w",encoding="utf-8",newline="\n").write(t)
# fixtures
for fx in ("fixture-completed","fixture-pending"):
    for fn in ("Reader.cs","InteropProbe.csproj"):
        cp(f"{S30}/{fx}/{fn}", f"{S31}/{fx}/{fn}")
# fixture-fault = pending copy (Reader.cs edited next)
for fn in ("Reader.cs","InteropProbe.csproj"):
    cp(f"{S30}/fixture-pending/{fn}", f"{S31}/fixture-fault/{fn}")
# hosts csproj
cp(S30+"/host-completed/MigrationCompletedHost.csproj", S31+"/host-completed/MigrationCompletedHost.csproj")
t=open(S30+"/host-pending/MigrationPendingHost.csproj",encoding="utf-8").read()
t=t.replace("MigrationPendingHost","FaultHost").replace("../fixture-pending/InteropProbe.csproj","../fixture-fault/InteropProbe.csproj")
os.makedirs(S31+"/host-fault",exist_ok=True)
open(S31+"/host-fault/FaultHost.csproj","w",encoding="utf-8",newline="\n").write(t)
# samples all .kolt
for fn in sorted(os.listdir(S30+"/samples")):
    if fn.endswith(".kolt"):
        cp(S30+"/samples/"+fn, S31+"/samples/"+fn)
# compat collector adapted
t=open(S30+"/collect_compat30.py",encoding="utf-8").read().replace("step30","step31")
open(S31+"/collect_compat31.py","w",encoding="utf-8",newline="\n").write(t)
print("scaffold done")
