#!/usr/bin/env python3
"""Scaffold step35 from pristine accepted step34 sources (bridge/compiler/
samples/fixtures/hosts byte-identical copies; host adaptation separate).
Excludes obj/build/logs/__pycache__ from copies."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S34=WT+"/.pdca/issue-104-105/rv1/step34"
S35=WT+"/.pdca/issue-104-105/rv1/step35"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy(src_rel, dst_rel):
    s=os.path.join(S34,src_rel); d=os.path.join(S35,dst_rel)
    os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copyfile(s,d)
    print(f"copy {src_rel} -> {dst_rel} sha256={sha(d)} identical={sha(s)==sha(d)}")
    assert sha(s)==sha(d)
def copytree(rel):
    for root,dirs,files in os.walk(os.path.join(S34,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,S34)
            copy(r,r)
copy("compiler/kolt_late_native.py","compiler/kolt_gc_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
for d in ["samples","fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race","host","host-completed","host-fault","host-cancel","host-race"]:
    copytree(d)
# inspector: Program.cs identical, csproj renamed 34->35
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S34,"inspector/Step34Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step34Inspector","Step35Inspector")
open(os.path.join(S35,"inspector/Step35Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step34Inspector->Step35Inspector")
# runner / verifier / predicate pristine copies as adaptation bases
copy("run_step34.py","run_step35.py")
copy("verify_step34.py","verify_step35.py")
copy("late_predicate34.py","gc_predicate35.py")
copy("collect_compat34.py","collect_compat35.py")
print("scaffold done")
