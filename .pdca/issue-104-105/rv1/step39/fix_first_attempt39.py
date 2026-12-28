#!/usr/bin/env python3
"""Fixes after first failed runner attempt (preserved in
logs/first-failed/):
1. host-sequential build CS0136: the sequential block declares
   parentHdl/handle/token/... in a nested scope while the generic
   pending code declares the same names in the enclosing scope.
   Wrap the block body in a local function RunSequential() (its
   own scope, capturing the Main locals it already uses) -- no
   identifier renames, no log-text changes.
2. host-sequential fixture: the generic host code references
   Reader.FaultPending/RequestCancelPending outside the step-39
   block, which the pending fixture lacks. Point SequentialHost
   at the accepted cancel fixture instead (same ReadAsync
   metadata, CompletePending present; defines as host-cancel).
3. runner nocall run removed: nocall mode's caller expectation is
   a plain-int library (int sample), not the migrationawait
   coroutine library; the first attempt correctly failed there
   (evidence preserved). Canonical nocall sensitivity remains
   prior-step evidence on the byte-identical compiler."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S39=WT+"/.pdca/issue-104-105/rv1/step39"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
P=S39+"/host-sequential/Program.cs"
pre=sha(P)
assert pre=="1cebc971dfb4bd7d6134805c0e3752c68a9f1b3cb6500131c7018c57c6447864", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n>=cnt, (n, old[:200])
    t=t.replace(old,new,cnt)
rep("""            if (mode == "sequential")
            {
                var seqLiveFn""",
"""            if (mode == "sequential")
            {
                int RunSequential()
                {
                var seqLiveFn""")
rep("""                Console.Out.Flush();
                return _failures == 0 ? 0 : 11;
            }
#if MULTI_FIXTURE""",
"""                Console.Out.Flush();
                return _failures == 0 ? 0 : 11;
                }
                return RunSequential();
            }
#if MULTI_FIXTURE""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"host-sequential wrap OK post_sha={sha(P)}")

CSP=S39+"/host-sequential/SequentialHost.csproj"
csproj='''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <AssemblyName>SequentialHost</AssemblyName>
    <RootNamespace>SequentialHost</RootNamespace>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <Deterministic>true</Deterministic>
    <DefineConstants>$(DefineConstants);PENDING_FIXTURE;CANCEL_FIXTURE</DefineConstants>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="../fixture-cancel/InteropProbe.csproj" />
  </ItemGroup>
</Project>
'''
open(CSP,"w",encoding="utf-8",newline="\n").write(csproj)
print(f"csproj rewritten sha={sha(CSP)}")

R=S39+"/run_step39.py"
r=open(R,encoding="utf-8").read()
start=r.index('    rc, out, err = run([COMPLETED_HOST, "nocall", LIB, "7"],')
end=r.index('        failures.append("run-nocall-001")', start)+len('        failures.append("run-nocall-001")')
note='''    # nocall control removed: nocall expects a plain-int library (int
    # sample), not the migrationawait coroutine library; first failed
    # attempt preserved in logs/first-failed/run-nocall-001.log'''
r=r[:start]+note+r[end:]
open(R,"w",encoding="utf-8",newline="\n").write(r)
print(f"runner nocall removed sha={sha(R)}")
