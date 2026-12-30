#!/usr/bin/env python3
"""Scaffold step60 from accepted step59 (n=2) sources (compiler/bridge/
samples/fixtures/hosts/inspector byte-identical copies; host/predicate/
runner/verify adaptation separate). Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S59=WT+"/.pdca/issue-104-105/rv1/step59"
S60=WT+"/.pdca/issue-104-105/rv1/step60"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy(src_rel, dst_rel):
    s=os.path.join(S59,src_rel); d=os.path.join(S60,dst_rel)
    os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copyfile(s,d)
    print(f"copy {src_rel} -> {dst_rel} sha256={sha(d)} identical={sha(s)==sha(d)}")
    assert sha(s)==sha(d)
def copytree(rel):
    for root,dirs,files in os.walk(os.path.join(S59,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,S59)
            copy(r,r)
copy("compiler/kolt_own_native.py","compiler/kolt_own_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
for d in ["samples","fixture-completed","fixture-pending","fixture-fault","fixture-cancel","fixture-race","host","host-completed","host-fault","host-cancel","host-race"]:
    copytree(d)
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S59,"inspector/Step59Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step59Inspector","Step60Inspector")
open(os.path.join(S60,"inspector/Step60Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step59Inspector->Step60Inspector")
copy("run_step59.py","run_step60.py")
copy("verify_step59.py","verify_step60.py")
copy("own_predicate59.py","own_predicate60.py")
copy("collect_compat59.py","collect_compat60.py")
assert sha(os.path.join(S60,"compiler/kolt_own_native.py"))=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
assert sha(os.path.join(S60,"bridge/bridge.c"))=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(os.path.join(S60,"host/Program.cs"))=="4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226"
print("scaffold done")
