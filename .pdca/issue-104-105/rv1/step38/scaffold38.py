#!/usr/bin/env python3
"""Scaffold step38 from pristine accepted step37 sources (compiler/bridge/
samples/fixtures/canonical host byte-identical copies; cost host separate)."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S37=WT+"/.pdca/issue-104-105/rv1/step37"
S38=WT+"/.pdca/issue-104-105/rv1/step38"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy(src_rel, dst_rel):
    s=os.path.join(S37,src_rel); d=os.path.join(S38,dst_rel)
    os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copyfile(s,d)
    print(f"copy {src_rel} -> {dst_rel} sha256={sha(d)} identical={sha(s)==sha(d)}")
    assert sha(s)==sha(d)
def copytree(rel):
    for root,dirs,files in os.walk(os.path.join(S37,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,S37)
            copy(r,r)
copy("compiler/kolt_multi_native.py","compiler/kolt_cost_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
for d in ["samples","fixture-completed","fixture-pending","fixture-cancel","host","host-completed","host-cancel"]:
    copytree(d)
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S37,"inspector/Step37Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step37Inspector","Step38Inspector")
open(os.path.join(S38,"inspector/Step38Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step37Inspector->Step38Inspector")
copy("collect_compat37.py","collect_compat38.py")
txt=open(os.path.join(S38,"collect_compat38.py"),encoding="utf-8").read()
txt=txt.replace("step37","step38").replace("Step 37","Step 38")
open(os.path.join(S38,"collect_compat38.py"),"w",encoding="utf-8").write(txt)
print("collect_compat38 adapted step37->step38")
print("scaffold done")
