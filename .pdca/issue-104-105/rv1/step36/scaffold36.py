#!/usr/bin/env python3
"""Scaffold step36 from pristine accepted step35 sources (bridge/compiler/
samples/fixtures/hosts byte-identical copies; host/compiler/bridge
ownership adaptation separate). Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S35=WT+"/.pdca/issue-104-105/rv1/step35"
S36=WT+"/.pdca/issue-104-105/rv1/step36"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy(src_rel, dst_rel):
    s=os.path.join(S35,src_rel); d=os.path.join(S36,dst_rel)
    os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copyfile(s,d)
    print(f"copy {src_rel} -> {dst_rel} sha256={sha(d)} identical={sha(s)==sha(d)}")
    assert sha(s)==sha(d)
def copytree(rel):
    for root,dirs,files in os.walk(os.path.join(S35,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,S35)
            copy(r,r)
copy("compiler/kolt_gc_native.py","compiler/kolt_own_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
for d in ["samples","fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race","host","host-completed","host-fault","host-cancel","host-race"]:
    copytree(d)
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S35,"inspector/Step35Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step35Inspector","Step36Inspector")
open(os.path.join(S36,"inspector/Step36Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step35Inspector->Step36Inspector")
copy("run_step35.py","run_step36.py")
copy("verify_step35.py","verify_step36.py")
copy("gc_predicate35.py","own_predicate36.py")
copy("collect_compat35.py","collect_compat36.py")
print("scaffold done")
