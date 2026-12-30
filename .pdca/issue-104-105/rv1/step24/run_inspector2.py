#!/usr/bin/env python3
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step24"; LOGS=STEP+"/logs"; os.makedirs(LOGS,exist_ok=True)
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def run(argv,logname,timeout=300):
    start=now()
    try:
        p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,timeout=timeout); rc,out,err=p.returncode,p.stdout,p.stderr
    except Exception as e:
        rc,out,err=127,"",f"{type(e).__name__}: {e}\n"
    with open(os.path.join(LOGS,logname),"w",encoding="utf-8") as fh:
        fh.write(f"# run {logname}\nrecorded_utc_start={start}\nrecorded_utc_end={now()}\ncwd={WT}\nargv={argv!r}\nexit={rc}\n--- stdout ---\n{out}--- stderr ---\n{err}")
    print(f"{logname}: exit={rc}"); return rc
rc=run(["dotnet","build",STEP+"/inspector/Step24Inspector.csproj","-c","Release","-o",STEP+"/inspector/out","-v","q","--nologo"],"build-inspector2.log")
if rc!=0: sys.exit(1)
rc=run(["dotnet",STEP+"/inspector/out/Step24Inspector.dll",STEP+"/fixture/out/InteropProbe.dll"],"metadata-inspector2.log")
sys.exit(rc)
