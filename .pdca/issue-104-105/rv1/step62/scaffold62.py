#!/usr/bin/env python3
"""Scaffold step62 from accepted step61 sources (compiler/bridge/samples/
fixtures/hosts byte-identical copies, inspector renamed to Step62).
Host/runner/predicate/verifier adaptation happens in separate adapt scripts.
Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S61=WT+"/.pdca/issue-104-105/rv1/step61"
S62=WT+"/.pdca/issue-104-105/rv1/step62"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S61,src_rel),os.path.join(S62,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S61,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S61,rel))
            copy2(full,os.path.join(S62,dst_rel,r))
copy("compiler/kolt_fault_native.py","compiler/kolt_fault_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
copytree("samples")
copytree("fixture-completed")
copytree("fixture-pending")
copytree("fixture-faultdiag")
copy("host/Program.cs","host/Program.cs")
copytree("host-completed")
copytree("host-fault")
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S61,"inspector/Step61Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step61Inspector","Step62Inspector")
open(os.path.join(S62,"inspector/Step62Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step61Inspector->Step62Inspector")
copy("run_step61.py","run_step62.py")
copy("verify_step61.py","verify_step62.py")
copy("diag_predicate61.py","earlyfault_predicate62.py")
copy("collect_compat61.py","collect_compat62.py")
copy("copy_checkpoint_freeze61.py","copy_checkpoint_freeze62.py")
copy("build_packet61.py","build_packet62.py")
# make_ready62.py is intentionally NOT scaffolded: like step61 it is created
# after primary attestation of the freeze pair (post-packet packaging).
copy("freeze_status61.py","freeze_status62.py")
assert sha(os.path.join(S62,"compiler/kolt_fault_native.py"))=="0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0"
assert sha(os.path.join(S62,"bridge/bridge.c"))=="e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5"
assert sha(os.path.join(S62,"host/Program.cs"))=="76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d"
assert sha(os.path.join(S62,"fixture-faultdiag/Reader.cs"))=="92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a"
print("scaffold done")
