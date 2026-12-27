#!/usr/bin/env python3
"""Evidence-only round 2 inspection (read-only, saved artifacts only):
dump IL body of Program.IlKernel from the preserved measured host.dll
with existing ilspycmd 9.1.0.7988 (DOTNET_ROLL_FORWARD=LatestMajor onto
installed runtime 10.0.12; tool targets net8.0). Binds DLL identity/hash
and build+timing provenance. No candidate rebuild, no timing rerun."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
LOGS=S41+"/logs"
DLL=S41+"/build/host-out/host.dll"
TOOL="/home/alex/.dotnet/tools/ilspycmd"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
env=dict(os.environ); env["DOTNET_ROLL_FORWARD"]="LatestMajor"
lines=[]
lines.append("round2 IL inspection of preserved measured host.dll (read-only)")
lines.append(f"dll={DLL}")
lines.append(f"dll_sha256={sha(DLL)} dll_size={os.path.getsize(DLL)}")
for rel in ["host/Program.cs","host/host.csproj","logs/build-host.log",
            "logs/host-timing-1.log","logs/control-timing-1.log","logs/host-verify.log",
            "logs/inspector-host.log","logs/analysis41.json","src/kernel.ll","build/kernel.o"]:
    lines.append(f"provenance {rel} sha256={sha(S41+'/'+rel)}")
def run(argv,label):
    r=subprocess.run(argv,cwd=WT,env=env,capture_output=True,text=True,timeout=300)
    lines.append(f"--- {label} argv={argv} exit={r.returncode} ---")
    lines.append(r.stdout)
    if r.stderr.strip(): lines.append("STDERR:\n"+r.stderr)
    return r
rv=run([TOOL,"--version"],"version")
ril=run([TOOL,"-il","-t","Program",DLL],"ilcode")
rcs=run([TOOL,"-t","Program",DLL],"decompiled-csharp")
out="\n".join(lines)+"\n"
open(LOGS+"/il-inspect-round2.log","w",encoding="utf-8").write(out)
# extract IlKernel IL section for stdout summary
il=ril.stdout
i=il.find("IlKernel")
print("version exit",rv.returncode,"il exit",ril.returncode,"cs exit",rcs.returncode)
print("log sha256",sha(LOGS+"/il-inspect-round2.log"))
print(il[max(0,i-200):i+3000] if i>=0 else "IlKernel NOT FOUND in IL output")
sys.exit(0 if rv.returncode==0 and ril.returncode==0 and i>=0 else 1)
