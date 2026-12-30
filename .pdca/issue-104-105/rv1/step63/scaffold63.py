#!/usr/bin/env python3
"""Scaffold step63 from accepted step62 sources (compiler/bridge/samples/
fixtures/hosts byte-identical copies, inspector renamed to Step63), plus a
new fixture-faultinline derived from fixture-faultdiag: identical
declaration metadata and BadMessageException, TCS WITHOUT
RunContinuationsAsynchronously (so an ExecuteSynchronously continuation
registered on an already-faulted task runs inline on the registering
thread during ContinueWith), secondary Message text step63-specific.
Host/runner/predicate/verifier adaptation happens in separate adapt scripts.
Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S62=WT+"/.pdca/issue-104-105/rv1/step62"
S63=WT+"/.pdca/issue-104-105/rv1/step63"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S62,src_rel),os.path.join(S63,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S62,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S62,rel))
            copy2(full,os.path.join(S63,dst_rel,r))
copy("compiler/kolt_fault_native.py","compiler/kolt_fault_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
copytree("samples")
copytree("fixture-completed")
copytree("fixture-pending")
copytree("fixture-faultdiag")
copytree("fixture-faultdiag","fixture-faultinline")
copy("host/Program.cs","host/Program.cs")
copytree("host-completed")
copytree("host-fault")
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S62,"inspector/Step62Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step62Inspector","Step63Inspector")
open(os.path.join(S63,"inspector/Step63Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step62Inspector->Step63Inspector")
copy("run_step62.py","run_step63.py")
copy("verify_step62.py","verify_step63.py")
copy("earlyfault_predicate62.py","inlinefault_predicate63.py")
copy("collect_compat62.py","collect_compat63.py")
copy("copy_checkpoint_freeze62.py","copy_checkpoint_freeze63.py")
copy("build_packet62.py","build_packet63.py")
copy("freeze_status62.py","freeze_status63.py")
# --- fixture-faultinline derivation (from the faultdiag copy) ---
pI=os.path.join(S63,"fixture-faultinline/Reader.cs")
t=open(pI,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,1)
rep("second-exception-from-Message-getter-step61-diag","second-exception-from-Message-getter-step63-diag")
t=t.replace("second-exception-from-Message-getter-step61-diag","second-exception-from-Message-getter-step63-diag")
rep("""            var tcs = new TaskCompletionSource<int>(
                TaskCreationOptions.RunContinuationsAsynchronously);""",
    """            var tcs = new TaskCompletionSource<int>();""")
rep("Step 61 diagnostic exception (fixture control surface only):",
    "Step 63 inline diagnostic exception (fixture control surface only):")
rep("""        /// faults the held pending task exactly once with
        /// BadMessageException, whose Message getter throws on read.
        /// TrySetException transitions the same task to Faulted;
        /// continuations run asynchronously as above. The host's""",
    """        /// faults the held pending task exactly once with
        /// BadMessageException, whose Message getter throws on read.
        /// TrySetException transitions the same task to Faulted.
        /// This TCS is created WITHOUT RunContinuationsAsynchronously, so a
        /// continuation registered with ExecuteSynchronously on the
        /// already-faulted task runs inline on the registering thread
        /// during ContinueWith. The host's""")
open(pI,"w",encoding="utf-8",newline="\n").write(t)
print(f"fixture-faultinline derived sha256={sha(pI)}")
assert "RunContinuationsAsynchronously" not in open(pI,encoding="utf-8").read().split("ReadAsync()")[1].split("CompletePending")[0]
assert "second-exception-from-Message-getter-step63-diag" in t
# --- host-inline csproj (shared host/Program.cs + faultinline fixture) ---
os.makedirs(os.path.join(S63,"host-inline"),exist_ok=True)
csproj="""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <AssemblyName>FaultInlineHost</AssemblyName>
    <RootNamespace>PendingHost</RootNamespace>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <Deterministic>true</Deterministic>
    <DefineConstants>$(DefineConstants);PENDING_FIXTURE</DefineConstants>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="../host/Program.cs" Link="Program.cs" />
    <ProjectReference Include="../fixture-faultinline/InteropProbe.csproj" />
  </ItemGroup>
</Project>
"""
open(os.path.join(S63,"host-inline/FaultInlineHost.csproj"),"w",encoding="utf-8",newline="\n").write(csproj)
print("host-inline/FaultInlineHost.csproj written")
assert sha(os.path.join(S63,"compiler/kolt_fault_native.py"))=="0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0"
assert sha(os.path.join(S63,"bridge/bridge.c"))=="e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5"
assert sha(os.path.join(S63,"host/Program.cs"))=="cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214"
assert sha(os.path.join(S63,"fixture-faultdiag/Reader.cs"))=="92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a"
print("scaffold done")
