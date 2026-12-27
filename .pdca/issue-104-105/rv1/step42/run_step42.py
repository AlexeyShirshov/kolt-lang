#!/usr/bin/env python3
"""Step 42 build+run driver. Records argv/env/exit per action in logs/
(and per traced run dir). Native kernel: handwritten LLVM IR with
in-kernel progress stamps -> pinned opt -O2 -> llc -O2 (LLVM14,
LD_LIBRARY_PATH caveat recorded) -> kernel.o + stamp.c (gcc) ->
libgcprog.so. Managed host runs verify/stampcost and the traced paired
series (dotnet-trace EventPipe, GC + GC-Probe-Clock providers).
5 reps x {managed,native} x {control,forced}, n=65536, count=2048.
No provisioning/downloads/sudo/network."""
import hashlib, os, subprocess, sys, datetime, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S42=WT+"/.pdca/issue-104-105/rv1/step42"
LOGS=S42+"/logs"; BUILD=S42+"/build"; RUNS=S42+"/runs"
HOME=os.path.expanduser("~")
LV=HOME+"/.local/llvm-14/usr/lib/llvm-14/bin"
LLVM_LD=HOME+"/.local/llvm-14/usr/lib/llvm-14/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
TRACE=HOME+"/.dotnet/tools/dotnet-trace"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run(name, argv, env=None, timeout=900, logpath=None):
    e=dict(os.environ); e.update(env or {})
    path=logpath or os.path.join(LOGS,name)
    with open(path,"wb") as f:
        f.write((f"argv={argv!s}\ncwd={WT}\nutc_start={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\nenv_overrides={env or {}}\n---\n").encode())
        f.flush()
        r=subprocess.run(argv, cwd=WT, env=e, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
        f.write(f"\nexit={r.returncode}\n".encode())
    print(f"{path}: exit={r.returncode} sha={sha(path)}")
    return r.returncode
fails=[]
def check(name,*a,**k):
    rc=run(name,*a,**k)
    if rc!=0: fails.append((name,rc))
    return rc
os.makedirs(LOGS,exist_ok=True); os.makedirs(BUILD,exist_ok=True); os.makedirs(RUNS,exist_ok=True)
for nm,argv in [
 ("env-git.log",["git","rev-parse","HEAD"]),
 ("env-git-branch.log",["git","branch","--show-current"]),
 ("env-dotnet-info.log",["dotnet","--info"]),
 ("env-gcc-version.log",["gcc","--version"]),
 ("env-trace-version.log",[TRACE,"--version"]),
 ("env-opt-version.log",[LV+"/opt","--version"]),
 ("env-llc-version.log",[LV+"/llc","--version"]),
 ("env-llvm-config-version.log",[LV+"/llvm-config","--version"]),
 ("env-python-version.log",["python3","--version"]),
 ("env-cpu.log",["bash","-c","grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"]),
]: check(nm,argv,env={"LD_LIBRARY_PATH":LLVM_LD})
# native build
check("build-opt.log",[LV+"/opt","-O2",S42+"/src/kernel.ll","-o",BUILD+"/kernel.opt.bc"],env={"LD_LIBRARY_PATH":LLVM_LD})
check("build-llc.log",[LV+"/llc","-O2","-relocation-model=pic","-filetype=obj",BUILD+"/kernel.opt.bc","-o",BUILD+"/kernel.o"],env={"LD_LIBRARY_PATH":LLVM_LD})
check("build-stamp.log",["gcc","-O2","-fPIC","-c",S42+"/src/stamp.c","-o",BUILD+"/stamp.o"])
check("build-lib.log",["gcc","-shared",BUILD+"/kernel.o",BUILD+"/stamp.o","-o",BUILD+"/libgcprog.so"])
# dotnet builds
check("build-host.log",["dotnet","build",S42+"/host/host.csproj","-c","Release","-o",BUILD+"/host-out"])
check("build-inspector.log",["dotnet","build",S42+"/inspector/inspector.csproj","-c","Release","-o",BUILD+"/inspector-out"])
HOSTDLL=BUILD+"/host-out/host.dll"
INSDLL=BUILD+"/inspector-out/inspector.dll"
shutil.copy(BUILD+"/libgcprog.so", BUILD+"/host-out/libgcprog.so")
HOSTENV={"DOTNET_TieredCompilation":"0","LD_LIBRARY_PATH":BUILD}
check("inspector-host.log",["dotnet",INSDLL,HOSTDLL])
check("il-inspect.log",[HOME+"/.dotnet/tools/ilspycmd","-il",HOSTDLL],env={"DOTNET_ROLL_FORWARD":"LatestMajor"})
check("host-verify.log",["dotnet",HOSTDLL,"verify"],env=HOSTENV)
for i in (1,2,3):
    check(f"stampcost-{i}.log",["dotnet",HOSTDLL,"stampcost"],env=HOSTENV,timeout=600)
# traced paired series
N=65536; COUNT=2048
for rep in (1,2,3,4,5):
    for mode in ("control","forced"):
        for impl in ("managed","native"):
            d=f"{RUNS}/r{rep}-{N}-{mode}-{impl}"
            os.makedirs(d,exist_ok=True)
            argv=[TRACE,"collect","--show-child-io","--rundown","false","--providers",
                  "Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4",
                  "-o",d+"/raw.nettrace","--","dotnet",HOSTDLL,"run",impl,mode,str(N),str(COUNT),d]
            rc=check(f"trace-r{rep}-{mode}-{impl}.log",argv,env=HOSTENV,timeout=600,logpath=d+"/run.log")
            check(f"decode-r{rep}-{mode}-{impl}.log",["dotnet",HOSTDLL,"decode",d+"/raw.nettrace",d+"/events.csv"],env=HOSTENV,timeout=600,logpath=d+"/decode.log")
print("FAILURES:",fails)
sys.exit(1 if fails else 0)
