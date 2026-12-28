#!/usr/bin/env python3
"""Scaffold step64 from accepted step63 sources (compiler/bridge/samples/
fixtures/hosts byte-identical copies, inspector renamed to Step64).
No new fixture: faultmig reuses the accepted plain-fault path (fixture-
faultdiag underlying FaultPending() with RunContinuationsAsynchronously,
31031) on the existing FaultHost binary; host/runner/predicate/verifier
adaptation happens in separate adapt scripts.
Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S63=WT+"/.pdca/issue-104-105/rv1/step63"
S64=WT+"/.pdca/issue-104-105/rv1/step64"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S63,src_rel),os.path.join(S64,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S63,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S63,rel))
            copy2(full,os.path.join(S64,dst_rel,r))
copy("compiler/kolt_fault_native.py","compiler/kolt_fault_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
copytree("samples")
copytree("fixture-completed")
copytree("fixture-pending")
copytree("fixture-faultdiag")
copytree("fixture-faultinline")
copy("host/Program.cs","host/Program.cs")
copytree("host-completed")
copytree("host-fault")
copytree("host-inline")
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S63,"inspector/Step63Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step63Inspector","Step64Inspector")
open(os.path.join(S64,"inspector/Step64Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step63Inspector->Step64Inspector")
copy("run_step63.py","run_step64.py")
copy("verify_step63.py","verify_step64.py")
copy("inlinefault_predicate63.py","faultmig_predicate64.py")
copy("collect_compat63.py","collect_compat64.py")
copy("copy_checkpoint_freeze63.py","copy_checkpoint_freeze64.py")
copy("build_packet63.py","build_packet64.py")
copy("freeze_status63.py","freeze_status64.py")
assert sha(os.path.join(S64,"compiler/kolt_fault_native.py"))=="0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0"
assert sha(os.path.join(S64,"bridge/bridge.c"))=="e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5"
assert sha(os.path.join(S64,"host/Program.cs"))=="50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac"
assert sha(os.path.join(S64,"fixture-faultdiag/Reader.cs"))=="92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a"
assert sha(os.path.join(S64,"fixture-faultinline/Reader.cs"))=="bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd"
print("scaffold done")
