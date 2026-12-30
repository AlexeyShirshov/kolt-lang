#!/usr/bin/env python3
"""Scaffold step65 from accepted step32 sources (compiler/bridge/samples/
fixtures/hosts byte-identical copies, inspector renamed to Step65).
cancelmig reuses the accepted step32 cancel path (fixture-cancel TCS with
RunContinuationsAsynchronously + CancellationTokenSource registered
TrySetCanceled, code 32031) on the existing CancelHost binary; host/
runner/predicate/verifier adaptation happens in separate adapt scripts.
Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S32=WT+"/.pdca/issue-104-105/rv1/step32"
S65=WT+"/.pdca/issue-104-105/rv1/step65"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S32,src_rel),os.path.join(S65,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S32,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S32,rel))
            copy2(full,os.path.join(S65,dst_rel,r))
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
txt=open(os.path.join(S32,"inspector/Step32Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step32Inspector","Step65Inspector")
open(os.path.join(S65,"inspector/Step65Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step32Inspector->Step65Inspector")
copy("run_step32.py","run_step65.py")
copy("verify_step32.py","verify_step65.py")
copy("cancel_predicate32.py","cancelmig_predicate65.py")
copy("collect_compat32.py","collect_compat65.py")
print("scaffold done; asserts:")
assert sha(os.path.join(S65,"compiler/kolt_cancel_native.py"))=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
assert sha(os.path.join(S65,"bridge/bridge.c"))=="0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101"
assert sha(os.path.join(S65,"host/Program.cs"))=="057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9"
assert sha(os.path.join(S65,"fixture-cancel/Reader.cs"))=="c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5"
assert sha(os.path.join(S65,"fixture-fault/Reader.cs"))=="102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289"
print("scaffold asserts PASS")
