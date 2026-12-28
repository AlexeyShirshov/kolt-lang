#!/usr/bin/env python3
"""Rebuild inspector v2 (ImplMap authoritative P/Invoke binding) and rerun.
v1 log preserved at logs/first-failed/inspector-host-v1.log (CA enumeration
showed no DllImportAttribute row; ImplMap is the executed binding)."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run(name, argv):
    path=S41+"/logs/"+name
    with open(path,"wb") as f:
        f.write((f"argv={argv!s}\n---\n").encode()); f.flush()
        r=subprocess.run(argv,cwd=WT,stdout=f,stderr=subprocess.STDOUT,timeout=600)
    print(name,"exit=",r.returncode,"sha=",sha(path)); return r.returncode
rc1=run("build-inspector2.log",["dotnet","build",S41+"/inspector/inspector.csproj","-c","Release","-o",S41+"/build/inspector-out"])
rc2=run("inspector-host.log",["dotnet",S41+"/build/inspector-out/inspector.dll",S41+"/build/host-out/host.dll"])
sys.exit(0 if rc1==0 and rc2==0 else 1)
