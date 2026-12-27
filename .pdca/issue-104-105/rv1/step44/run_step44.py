#!/usr/bin/env python3
"""Step 44 build+run driver. Records argv/env/exit per action in logs/.
Native kernel: LLVM IR -> opt -O2 -> llc -O2 (pinned LLVM14,
LD_LIBRARY_PATH caveat recorded) -> kernel.o -> libsyncbase44.so (ordinary
P/Invoke + SuppressGCTransition diagnostic) and kernel.o + empty.o ->
native-only control. Managed host timing x2 + calibration, control timing
x2 + calibration. No provisioning/downloads/sudo/network."""
import hashlib, os, subprocess, sys, datetime, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S44=WT+"/.pdca/issue-104-105/rv1/step44"
LOGS=S44+"/logs"; BUILD=S44+"/build"
HOME=os.path.expanduser("~")
LV=HOME+"/.local/llvm-14/usr/lib/llvm-14/bin"
LLVM_LD=HOME+"/.local/llvm-14/usr/lib/llvm-14/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run(name, argv, env=None, timeout=900):
    e=dict(os.environ); e.update(env or {})
    path=os.path.join(LOGS,name)
    with open(path,"wb") as f:
        f.write((f"argv={argv!s}\ncwd={WT}\nutc_start={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\nenv_overrides={env or {}}\n---\n").encode())
        f.flush()
        r=subprocess.run(argv, cwd=WT, env=e, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
        f.write((f"---\nexit={r.returncode} utc_end={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n").encode())
    print(f"{name}: exit={r.returncode} sha={sha(path)}")
    return r.returncode
fails=[]
def check(name,*a,**k):
    rc=run(name,*a,**k)
    if rc!=0: fails.append((name,rc))
    return rc
os.makedirs(LOGS,exist_ok=True); os.makedirs(BUILD,exist_ok=True)
for nm,argv in [
 ("env-git.log",["git","rev-parse","HEAD"]),
 ("env-git-branch.log",["git","branch","--show-current"]),
 ("env-dotnet-info.log",["dotnet","--info"]),
 ("env-gcc-version.log",["gcc","--version"]),
 ("env-opt-version.log",[LV+"/opt","--version"]),
 ("env-llc-version.log",[LV+"/llc","--version"]),
 ("env-llvm-config-version.log",[LV+"/llvm-config","--version"]),
 ("env-python-version.log",["python3","--version"]),
 ("env-cpu.log",["bash","-c","grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"]),
]: check(nm,argv,env={"LD_LIBRARY_PATH":LLVM_LD})
check("build-opt.log",[LV+"/opt","-O2",S44+"/src/kernel.ll","-o",BUILD+"/kernel.opt.bc"],env={"LD_LIBRARY_PATH":LLVM_LD})
check("build-llc.log",[LV+"/llc","-O2","-relocation-model=pic","-filetype=obj",BUILD+"/kernel.opt.bc","-o",BUILD+"/kernel.o"],env={"LD_LIBRARY_PATH":LLVM_LD})
check("build-empty.log",["gcc","-O2","-c",S44+"/src/empty.c","-o",BUILD+"/empty.o"])
check("build-lib.log",["gcc","-shared",BUILD+"/kernel.o","-o",BUILD+"/libsyncbase44.so"])
check("build-control.log",["gcc","-O2",S44+"/src/control.c",BUILD+"/kernel.o",BUILD+"/empty.o","-o",BUILD+"/control"])
check("nm-kernel-undefined.log",["nm","-u",BUILD+"/kernel.o"])
check("nm-kernel-symbols.log",["nm",BUILD+"/kernel.o"])
check("nm-empty-symbols.log",["nm",BUILD+"/empty.o"])
check("ldd-control.log",["ldd",BUILD+"/control"])
check("build-host.log",["dotnet","build",S44+"/host/host.csproj","-c","Release","-o",BUILD+"/host-out"])
check("build-inspector.log",["dotnet","build",S44+"/inspector/inspector.csproj","-c","Release","-o",BUILD+"/inspector-out"])
HOSTDLL=BUILD+"/host-out/host.dll"
INSDLL=BUILD+"/inspector-out/inspector.dll"
shutil.copy(BUILD+"/libsyncbase44.so", BUILD+"/host-out/libsyncbase44.so")
check("inspector-host.log",["dotnet",INSDLL,HOSTDLL])
check("host-verify.log",["dotnet",HOSTDLL,"verify"],env={"DOTNET_TieredCompilation":"0","LD_LIBRARY_PATH":BUILD})
check("control-verify.log",[BUILD+"/control","verify"])
check("host-calibration.log",["dotnet",HOSTDLL,"calibration"],env={"DOTNET_TieredCompilation":"0","LD_LIBRARY_PATH":BUILD})
check("control-calibration.log",[BUILD+"/control","calibration"])
check("host-timing-1.log",["dotnet",HOSTDLL,"timing"],env={"DOTNET_TieredCompilation":"0","LD_LIBRARY_PATH":BUILD},timeout=1200)
check("host-timing-2.log",["dotnet",HOSTDLL,"timing"],env={"DOTNET_TieredCompilation":"0","LD_LIBRARY_PATH":BUILD},timeout=1200)
check("control-timing-1.log",[BUILD+"/control","timing"],timeout=1200)
check("control-timing-2.log",[BUILD+"/control","timing"],timeout=1200)
print("FAILURES:",fails)
sys.exit(1 if fails else 0)
