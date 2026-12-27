#!/usr/bin/env python3
"""Step 39 scaffold: copy accepted Step 38 candidate sources (excluding
build/obj/logs) into step39/, renaming only the per-step compiler and
inspector files. Prints sha256 for every copied file and asserts the
copies that must be byte-identical to Step 38 at scaffold time.
Bridge and sequential-host lifecycle patches are separate scripts."""
import hashlib, os, shutil, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S38=WT+"/.pdca/issue-104-105/rv1/step38"
S39=WT+"/.pdca/issue-104-105/rv1/step39"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1<<20), b""): h.update(c)
    return h.hexdigest()
COPIES=[
 ("compiler/kolt_cost_native.py","compiler/kolt_repeat_native.py"),
 ("bridge/bridge.c","bridge/bridge.c"),
 ("host/Program.cs","host/Program.cs"),
 ("host/Program.cs","host-sequential/Program.cs"),
 ("host-completed/MigrationCompletedHost.csproj","host-completed/MigrationCompletedHost.csproj"),
 ("host-cancel/CancelHost.csproj","host-cancel/CancelHost.csproj"),
 ("fixture-completed/Reader.cs","fixture-completed/Reader.cs"),
 ("fixture-completed/InteropProbe.csproj","fixture-completed/InteropProbe.csproj"),
 ("fixture-pending/Reader.cs","fixture-pending/Reader.cs"),
 ("fixture-pending/InteropProbe.csproj","fixture-pending/InteropProbe.csproj"),
 ("fixture-cancel/Reader.cs","fixture-cancel/Reader.cs"),
 ("fixture-cancel/InteropProbe.csproj","fixture-cancel/InteropProbe.csproj"),
 ("inspector/Program.cs","inspector/Program.cs"),
 ("inspector/Step38Inspector.csproj","inspector/Step39Inspector.csproj"),
]
for fn in sorted(os.listdir(S38+"/samples")):
    COPIES.append((f"samples/{fn}",f"samples/{fn}"))
SEQ_CSPROJ='''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <AssemblyName>SequentialHost</AssemblyName>
    <RootNamespace>SequentialHost</RootNamespace>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <Deterministic>true</Deterministic>
    <DefineConstants>$(DefineConstants);PENDING_FIXTURE</DefineConstants>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="../fixture-pending/InteropProbe.csproj" />
  </ItemGroup>
</Project>
'''
for src_rel,dst_rel in COPIES:
    src=os.path.join(S38,src_rel); dst=os.path.join(S39,dst_rel)
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copyfile(src,dst)
    # inspector csproj: per-step assembly rename (text only, recorded here)
    if dst_rel=="inspector/Step39Inspector.csproj":
        txt=open(dst,encoding="utf-8").read().replace("Step38Inspector","Step39Inspector")
        open(dst,"w",encoding="utf-8",newline="\n").write(txt)
    print(f"copy {src_rel} -> {dst_rel} sha256_src={sha(src)} sha256_dst={sha(dst)} identical={sha(src)==sha(dst)}")
with open(S39+"/host-sequential/SequentialHost.csproj","w",encoding="utf-8",newline="\n") as fh:
    fh.write(SEQ_CSPROJ)
print(f"write host-sequential/SequentialHost.csproj sha256={sha(S39+'/host-sequential/SequentialHost.csproj')}")
# byte-identity assertions for files not patched by later step-39 scripts
for rel in ["compiler/kolt_repeat_native.py","host/Program.cs","fixture-completed/Reader.cs","fixture-pending/Reader.cs","fixture-cancel/Reader.cs","samples/migrationawait.kolt"]:
    dst=S39+"/"+rel
    src_rel={"compiler/kolt_repeat_native.py":"compiler/kolt_cost_native.py"}.get(rel,rel)
    assert sha(dst)==sha(S38+"/"+src_rel), rel
print("scaffold39 OK")
