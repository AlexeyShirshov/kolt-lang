#!/usr/bin/env python3
"""Step 44 inspector v2 (inspector-only change: reflection prints
MethodImplementationFlags, so ManagedEmpty NoInlining is observable).
Timed host.dll unchanged; v1 inspector log preserved."""
import hashlib, os, subprocess, sys, datetime
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S44=WT+"/.pdca/issue-104-105/rv1/step44"
LOGS=S44+"/logs"; BUILD=S44+"/build"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run(name, argv):
    path=os.path.join(LOGS,name)
    with open(path,"wb") as f:
        f.write((f"argv={argv!s}\ncwd={WT}\nutc_start={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n---\n").encode())
        f.flush()
        r=subprocess.run(argv, cwd=WT, stdout=f, stderr=subprocess.STDOUT, timeout=900)
        f.write((f"---\nexit={r.returncode} utc_end={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n").encode())
    print(f"{name}: exit={r.returncode} sha={sha(path)}")
    return r.returncode
fails=[]
for name,argv in [
 ("build-inspector-v2.log",["dotnet","build",S44+"/inspector/inspector.csproj","-c","Release","-o",BUILD+"/inspector-out"]),
 ("inspector-host-v2.log",["dotnet",BUILD+"/inspector-out/inspector.dll",BUILD+"/host-out/host.dll"]),
]:
    rc=run(name,argv)
    if rc!=0: fails.append((name,rc))
print("FAILURES:",fails)
sys.exit(1 if fails else 0)
