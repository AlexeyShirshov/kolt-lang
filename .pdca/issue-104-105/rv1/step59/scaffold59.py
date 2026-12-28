#!/usr/bin/env python3
"""Scaffold step59 from pristine accepted step36 sources (bridge/compiler/
samples/fixtures/hosts byte-identical copies; host/predicate/runner/verify
adaptation separate). Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S36=WT+"/.pdca/issue-104-105/rv1/step36"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy(src_rel, dst_rel):
    s=os.path.join(S36,src_rel); d=os.path.join(S59,dst_rel)
    os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copyfile(s,d)
    print(f"copy {src_rel} -> {dst_rel} sha256={sha(d)} identical={sha(s)==sha(d)}")
    assert sha(s)==sha(d)
def copytree(rel):
    for root,dirs,files in os.walk(os.path.join(S36,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,S36)
            copy(r,r)
copy("compiler/kolt_own_native.py","compiler/kolt_own_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
for d in ["samples","fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race","host","host-completed","host-fault","host-cancel","host-race"]:
    copytree(d)
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S36,"inspector/Step36Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step36Inspector","Step59Inspector")
open(os.path.join(S59,"inspector/Step59Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step36Inspector->Step59Inspector")
copy("run_step36.py","run_step59.py")
copy("verify_step36.py","verify_step59.py")
copy("own_predicate36.py","own_predicate59.py")
copy("collect_compat36.py","collect_compat59.py")
print("scaffold done")
