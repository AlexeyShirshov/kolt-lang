#!/usr/bin/env python3
"""Scaffold step66 from accepted step65 sources (compiler/bridge/samples/
fixtures/hosts byte-identical copies, inspector renamed to Step66).
early-cancel reuses the accepted step32/65 cancel path (compiler
kolt_cancel_native.py, bridge.c, fixture-cancel TCS with
RunContinuationsAsynchronously + CancellationTokenSource registered
TrySetCanceled, code 32031) unchanged; only the host gains a new
cancelbefore mode (adapt_host66.py), mirroring the accepted step62
faultbefore ordering on the fault path."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S65=WT+"/.pdca/issue-104-105/rv1/step65"
S66=WT+"/.pdca/issue-104-105/rv1/step66"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S65,src_rel),os.path.join(S66,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S65,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S65,rel))
            copy2(full,os.path.join(S66,dst_rel,r))
copy("compiler/kolt_cancel_native.py","compiler/kolt_cancel_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
copytree("samples")
copytree("fixture-completed")
copytree("fixture-pending")
copytree("fixture-fault")
copytree("fixture-cancel")
copy("host/Program.cs","host/Program.cs")
copytree("host-completed")
copytree("host-fault")
copytree("host-cancel")
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S65,"inspector/Step65Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step65Inspector","Step66Inspector")
open(os.path.join(S66,"inspector/Step66Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step65Inspector->Step66Inspector")
copy("run_step65.py","run_step66.py")
copy("verify_step65.py","verify_step66.py")
copy("cancelmig_predicate65.py","earlycancel_predicate66.py")
copy("collect_compat65.py","collect_compat66.py")
print("scaffold done; asserts:")
assert sha(os.path.join(S66,"compiler/kolt_cancel_native.py"))=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
assert sha(os.path.join(S66,"bridge/bridge.c"))=="0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101"
assert sha(os.path.join(S66,"host/Program.cs"))=="205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded"
assert sha(os.path.join(S66,"fixture-cancel/Reader.cs"))=="c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5"
assert sha(os.path.join(S66,"fixture-fault/Reader.cs"))=="102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289"
print("scaffold asserts PASS")
