#!/usr/bin/env python3
"""Scaffold step67 from accepted step66 sources (compiler/bridge/samples/
fixtures/hosts byte-identical copies, inspector renamed to Step67), plus a
new fixture-cancelinline derived from fixture-cancel: identical declaration
metadata and CancellationTokenSource TrySetCanceled surface, TCS WITHOUT
RunContinuationsAsynchronously (so an ExecuteSynchronously continuation
registered on an already-canceled task runs inline on the registering
thread during ContinueWith). Host/runner/predicate/verifier adaptation
happens in separate adapt scripts. Excludes obj/build/logs/__pycache__."""
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S66=WT+"/.pdca/issue-104-105/rv1/step66"
S67=WT+"/.pdca/issue-104-105/rv1/step67"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def copy2(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    print(f"copy {os.path.relpath(src,WT)} -> {os.path.relpath(dst,WT)} sha256={sha(dst)} identical={sha(src)==sha(dst)}")
    assert sha(src)==sha(dst)
def copy(src_rel,dst_rel): copy2(os.path.join(S66,src_rel),os.path.join(S67,dst_rel))
def copytree(rel,dst_rel=None):
    dst_rel=dst_rel or rel
    for root,dirs,files in os.walk(os.path.join(S66,rel)):
        dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","build","logs")]
        for f in files:
            if f.endswith(".pyc"): continue
            full=os.path.join(root,f); r=os.path.relpath(full,os.path.join(S66,rel))
            copy2(full,os.path.join(S67,dst_rel,r))
copy("compiler/kolt_cancel_native.py","compiler/kolt_cancel_native.py")
copy("bridge/bridge.c","bridge/bridge.c")
copytree("samples")
copytree("fixture-completed")
copytree("fixture-pending")
copytree("fixture-fault")
copytree("fixture-cancel")
copytree("fixture-cancel","fixture-cancelinline")
copy("host/Program.cs","host/Program.cs")
copytree("host-completed")
copytree("host-fault")
copytree("host-cancel")
copy("inspector/Program.cs","inspector/Program.cs")
txt=open(os.path.join(S66,"inspector/Step66Inspector.csproj"),encoding="utf-8").read()
txt=txt.replace("Step66Inspector","Step67Inspector")
open(os.path.join(S67,"inspector/Step67Inspector.csproj"),"w",encoding="utf-8").write(txt)
print("inspector csproj renamed Step66Inspector->Step67Inspector")
copy("run_step66.py","run_step67.py")
copy("verify_step66.py","verify_step67.py")
copy("earlycancel_predicate66.py","inlinecancel_predicate67.py")
copy("collect_compat66.py","collect_compat67.py")
copy("copy_checkpoint_freeze66.py","copy_checkpoint_freeze67.py")
copy("build_packet66.py","build_packet67.py")
copy("freeze_status66.py","freeze_status67.py")
copy("verify_packet66.py","verify_packet67.py")
# --- fixture-cancelinline derivation (from the fixture-cancel copy) ---
pI=os.path.join(S67,"fixture-cancelinline/Reader.cs")
t=open(pI,encoding="utf-8").read()
def rep(old,new):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,1)
rep("Step 32 cancellation fixture:","Step 67 inline cancellation fixture (derived from the accepted step 32/66 fixture):")
rep("""    /// TaskCompletionSource&lt;int&gt; (RunContinuationsAsynchronously)
    /// plus a CancellationTokenSource whose token is registered to""",
    """    /// TaskCompletionSource&lt;int&gt; created WITHOUT
    /// RunContinuationsAsynchronously (step 67 inline ordering: an
    /// ExecuteSynchronously continuation registered on the already-
    /// canceled task runs inline on the registering thread during
    /// ContinueWith) plus a CancellationTokenSource whose token is
    /// registered to""")
rep("""            var tcs = new TaskCompletionSource<int>(
                TaskCreationOptions.RunContinuationsAsynchronously);""",
    """            var tcs = new TaskCompletionSource<int>();""")
rep("""            // observes Status=Canceled; the TCS's asynchronous
            // continuations still run on the thread pool afterwards.""",
    """            // observes Status=Canceled; with no continuation registered
            // yet (the host registration callback cancels BEFORE
            // ContinueWith), the ExecuteSynchronously continuation
            // registered immediately afterwards runs inline on this
            // same thread during the registration call.""")
open(pI,"w",encoding="utf-8",newline="\n").write(t)
print(f"fixture-cancelinline derived sha256={sha(pI)}")
body=open(pI,encoding="utf-8").read()
assert "new TaskCompletionSource<int>(\n" not in body and "new TaskCompletionSource<int>()" in body
assert "TrySetCanceled(cts.Token)" in open(pI,encoding="utf-8").read()
# --- host-cancelinline csproj (shared host/Program.cs + cancelinline fixture) ---
os.makedirs(os.path.join(S67,"host-cancelinline"),exist_ok=True)
csproj="""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <AssemblyName>CancelInlineHost</AssemblyName>
    <RootNamespace>PendingHost</RootNamespace>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <Deterministic>true</Deterministic>
    <DefineConstants>$(DefineConstants);PENDING_FIXTURE;CANCEL_FIXTURE</DefineConstants>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="../host/Program.cs" Link="Program.cs" />
    <ProjectReference Include="../fixture-cancelinline/InteropProbe.csproj" />
  </ItemGroup>
</Project>
"""
open(os.path.join(S67,"host-cancelinline/CancelInlineHost.csproj"),"w",encoding="utf-8",newline="\n").write(csproj)
print("host-cancelinline/CancelInlineHost.csproj written")
assert sha(os.path.join(S67,"compiler/kolt_cancel_native.py"))=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
assert sha(os.path.join(S67,"bridge/bridge.c"))=="0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101"
assert sha(os.path.join(S67,"host/Program.cs"))=="6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3"
assert sha(os.path.join(S67,"fixture-cancel/Reader.cs"))=="c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5"
print("scaffold done")
