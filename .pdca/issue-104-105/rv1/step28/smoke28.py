#!/usr/bin/env python3
import os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S=WT+"/.pdca/issue-104-105/rv1/step28"
L=os.path.expanduser("~/.local/llvm-14")
BIN=L+"/usr/lib/llvm-14/bin"; LD=L+"/usr/lib/llvm-14/lib:"+L+"/usr/lib/x86_64-linux-gnu"
env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD; env["DOTNET_CLI_TELEMETRY_OPTOUT"]="1"; env["DOTNET_NOLOGO"]="1"
DOTNET=os.path.expanduser("~/.dotnet/dotnet")
def run(label, argv, timeout=300):
    p=subprocess.run(argv, cwd=WT, capture_output=True, text=True, env=env, timeout=timeout)
    print(f"[{label}] exit={p.returncode}")
    if p.stdout: print(p.stdout[-3000:])
    if p.stderr: print("ERR:", p.stderr[-3000:])
    return p.returncode, p.stdout, p.stderr
os.makedirs(S+"/build", exist_ok=True)
rc=run("build fixture-pending", [DOTNET,"build",S+"/fixture-pending/InteropProbe.csproj","-c","Release","-o",S+"/build/fixture-pending-out","-v","q","--nologo"])
rc=run("build fixture-completed", [DOTNET,"build",S+"/fixture-completed/InteropProbe.csproj","-c","Release","-o",S+"/build/fixture-completed-out","-v","q","--nologo"])
rc=run("build inspector", [DOTNET,"build",S+"/inspector/Step28Inspector.csproj","-c","Release","-o",S+"/build/inspector-out","-v","q","--nologo"])
rc,out,_=run("inspector completed", [S+"/build/inspector-out/Step28Inspector", S+"/build/fixture-completed-out/InteropProbe.dll"])
# descriptor from step27 if inspector output parsing needed later; reuse step27 descriptor for smoke compile
rc=run("compile canonical", ["python3", S+"/compiler/kolt_pending_native.py", S+"/samples/pendingawait.kolt", S+"/build/smoke.ll", "--metadata", WT+"/.pdca/issue-104-105/rv1/step27/build/metadata-descriptor.json", "--capability-report", S+"/build/smoke-capability.json"])
rc=run("lower", [BIN+"/opt","--enable-new-pm=0","-coro-early","-coro-split","-coro-elide","-coro-cleanup", S+"/build/smoke.ll","-S","-o",S+"/build/smoke-lowered.ll"])
rc=run("llc", [BIN+"/llc","-mtriple=x86_64-pc-linux-gnu","-filetype=obj","-O0",S+"/build/smoke-lowered.ll","-o",S+"/build/smoke.o"])
rc=run("link", ["/usr/bin/gcc","-O2","-std=c11","-Wall","-Wextra","-Werror","-shared","-fPIC",S+"/bridge/bridge.c",S+"/build/smoke.o","-o",S+"/build/libsmoke.so"])
rc=run("build host-pending", [DOTNET,"build",S+"/host-pending/PendingPendingHost.csproj","-c","Release","-o",S+"/build/host-pending-out","-v","q","--nologo"])
rc=run("build host-completed", [DOTNET,"build",S+"/host-completed/PendingCompletedHost.csproj","-c","Release","-o",S+"/build/host-completed-out","-v","q","--nologo"])
rc,out,_=run("RUN pending seed7", [S+"/build/host-pending-out/PendingPendingHost","pending",S+"/build/libsmoke.so","7"], timeout=60)
print("pending exit", rc)
rc,out,_=run("RUN fastcompleted seed7", [S+"/build/host-completed-out/PendingCompletedHost","fastcompleted",S+"/build/libsmoke.so","7"], timeout=60)
print("fastcompleted exit", rc)
rc,out,_=run("RUN obtain (pending host)", [S+"/build/host-pending-out/PendingPendingHost","obtain",S+"/build/libsmoke.so"], timeout=60)
print("obtain exit", rc)
sys.exit(0)
