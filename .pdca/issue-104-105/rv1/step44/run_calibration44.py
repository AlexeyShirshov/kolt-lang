#!/usr/bin/env python3
"""Step 44 corrected glue calibration (v2): separate calibrator programs
(buffered deltas, no I/O in the pair loop). The flawed v1 calibration logs
(print inside the pair loop; managed median 4655ns) are preserved under
logs/first-failed/ and excluded. Timed host/control binaries unchanged."""
import hashlib, os, subprocess, sys, datetime
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S44=WT+"/.pdca/issue-104-105/rv1/step44"
LOGS=S44+"/logs"; BUILD=S44+"/build"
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
check("build-calibrator.log",["dotnet","build",S44+"/calibrator/calibrator.csproj","-c","Release","-o",BUILD+"/calibrator-out"])
check("build-calibrate-native.log",["gcc","-O2",S44+"/src/calibrate.c","-o",BUILD+"/calibrate"])
check("host-calibration-v2.log",["dotnet",BUILD+"/calibrator-out/calibrator.dll"],env={"DOTNET_TieredCompilation":"0"})
check("control-calibration-v2.log",[BUILD+"/calibrate"])
print("FAILURES:",fails)
sys.exit(1 if fails else 0)
