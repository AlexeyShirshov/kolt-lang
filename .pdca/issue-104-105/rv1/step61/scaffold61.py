#!/usr/bin/env python3
"""Scaffold step61 from accepted step31 sources (compiler/bridge/samples/
fixtures/hosts/inspector byte-identical copies, except the fault host
project reference renamed to the new fixture-faultdiag directory).
Host/fixture/runner/predicate/verifier adaptation happens in separate
adapt scripts. Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S31=WT+"/.pdca/issue-104-105/rv1/step31"
S60=WT+"/.pdca/issue-104-105/rv1/step60"
S61=WT+"/.pdca/issue-104-105/rv1/step61"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S31,src_rel),os.path.join(S61,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S31,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S31,rel))
            copy2(full,os.path.join(S61,dst_rel,r))
copy("compiler/kolt_fault_native.py","compiler/kolt_fault_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
copytree("samples")
copytree("fixture-completed")
copytree("fixture-pending")
copytree("fixture-fault","fixture-faultdiag")
copy("host/Program.cs","host/Program.cs")
copytree("host-completed")
copytree("host-fault")
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S31,"inspector/Step31Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step31Inspector","Step61Inspector")
open(os.path.join(S61,"inspector/Step61Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step31Inspector->Step61Inspector")
txt=open(os.path.join(S61,"host-fault/FaultHost.csproj"),encoding="utf-8").read()
assert "../fixture-fault/InteropProbe.csproj" in txt
txt=txt.replace("../fixture-fault/InteropProbe.csproj","../fixture-faultdiag/InteropProbe.csproj")
open(os.path.join(S61,"host-fault/FaultHost.csproj"),"w",encoding="utf-8").write(txt)
print("host-fault csproj reference fixture-fault->fixture-faultdiag")
copy("run_step31.py","run_step61.py")
copy("verify_step31.py","verify_step61.py")
copy("fault_predicate31.py","diag_predicate61.py")
copy2(os.path.join(S60,"collect_compat60.py"),os.path.join(S61,"collect_compat61.py"))
copy2(os.path.join(S60,"copy_checkpoint_freeze60.py"),os.path.join(S61,"copy_checkpoint_freeze61.py"))
copy2(os.path.join(S60,"build_packet60.py"),os.path.join(S61,"build_packet61.py"))
assert sha(os.path.join(S61,"compiler/kolt_fault_native.py"))=="0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0"
assert sha(os.path.join(S61,"bridge/bridge.c"))=="e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5"
assert sha(os.path.join(S61,"host/Program.cs"))=="042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a"
assert sha(os.path.join(S61,"fixture-faultdiag/Reader.cs"))=="102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289"
print("scaffold done")
