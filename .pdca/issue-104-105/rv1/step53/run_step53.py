#!/usr/bin/env python3
"""Step 53 lend-outcome driver: Kolt sample -> experimental compiler (LLVM IR +
generated managed C#) -> opt verify/llc -> guard+kernel_trace+kernel shared lib ->
generated/host/inspector builds -> metadata+IL inspection -> host runs x2
+ usage negative + 4 unsupported probes. Records argv/env/exit per action
in logs/. Exit 0 iff every expected outcome matches (failures=[])."""
import datetime, hashlib, os, shutil, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S53 = WT + "/.pdca/issue-104-105/rv1/step53"
LOGS = S53 + "/logs"; BUILD = S53 + "/build"; RUNS = S53 + "/runs"
HOME = os.path.expanduser("~")
LV = HOME + "/.local/llvm-14/usr/lib/llvm-14/bin"
LLVM_LD = HOME + "/.local/llvm-14/usr/lib/llvm-14/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def run(name, argv, env=None, timeout=900, logpath=None):
    e = dict(os.environ); e.update(env or {})
    path = logpath or os.path.join(LOGS, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write((f"argv={argv!s}\ncwd={WT}\nutc_start={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\nenv_overrides={env or {}}\n---\n").encode())
        f.flush()
        r = subprocess.run(argv, cwd=WT, env=e, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
        f.write((f"---\nexit={r.returncode} utc_end={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n").encode())
    print(f"{path}: exit={r.returncode} sha={sha(path)}")
    return r.returncode

fails = []
def check(name, *a, expect=0, **k):
    rc = run(name, *a, **k)
    if rc != expect:
        fails.append((name, rc, expect))
    return rc

os.makedirs(LOGS, exist_ok=True); os.makedirs(BUILD, exist_ok=True); os.makedirs(RUNS, exist_ok=True)
HOSTENV = {"DOTNET_TieredCompilation": "0", "LD_LIBRARY_PATH": BUILD + "/host-out"}

for nm, argv in [
    ("env-git.log", ["git", "rev-parse", "HEAD"]),
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"]),
    ("env-git-branch.log", ["git", "branch", "--show-current"]),
    ("env-git-status.log", ["git", "status", "--porcelain=v1"]),
    ("env-dotnet-info.log", ["dotnet", "--info"]),
    ("env-dotnet-version.log", ["dotnet", "--version"]),
    ("env-gcc-version.log", ["gcc", "--version"]),
    ("env-opt-version.log", [LV + "/opt", "--version"]),
    ("env-llc-version.log", [LV + "/llc", "--version"]),
    ("env-llvm-config-version.log", [LV + "/llvm-config", "--version"]),
    ("env-python-version.log", ["python3", "--version"]),
    ("env-cpu.log", ["bash", "-c", "grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"]),
]:
    check(nm, argv, env={"LD_LIBRARY_PATH": LLVM_LD})

# Compiler: main sample (outputs IR + generated C# under build/).
check("build-compiler.log", ["python3", S53 + "/compiler/kolt_lend_outcome.py", S53 + "/samples/lendoutcome.kolt", BUILD])
# Unsupported probes: expect exit 1 and no outputs in probe dir.
for probe in ["u-await", "u-unannotated", "u-managed-local", "u-arg-mismatch"]:
    outdir = BUILD + "/probe-" + probe
    rc = check(f"probe-{probe}.log", ["python3", S53 + "/compiler/kolt_lend_outcome.py",
                                      S53 + "/samples/" + probe + ".kolt", outdir], expect=1)
    if rc == 1 and os.path.exists(outdir):
        leftovers = [p for p in os.listdir(outdir)]
        if leftovers:
            fails.append((f"probe-{probe}-leftovers", leftovers, []))
            print(f"probe {probe} leftovers: {leftovers}")

check("build-opt-verify.log", [LV + "/opt", "-passes=verify", BUILD + "/lendbuf.ll", "-o", "/dev/null"], env={"LD_LIBRARY_PATH": LLVM_LD})
check("build-opt.log", [LV + "/opt", "-O2", BUILD + "/lendbuf.ll", "-o", BUILD + "/lendbuf.opt.bc"], env={"LD_LIBRARY_PATH": LLVM_LD})
check("build-llc.log", [LV + "/llc", "-O2", "-relocation-model=pic", "-filetype=obj", BUILD + "/lendbuf.opt.bc", "-o", BUILD + "/kernel.o"], env={"LD_LIBRARY_PATH": LLVM_LD})
check("build-guard.log", ["gcc", "-O2", "-fPIC", "-c", S53 + "/guard/lendguard.c", "-o", BUILD + "/lendguard.o"])
check("build-kernel-trace.log", ["gcc", "-O2", "-fPIC", "-c", S53 + "/guard/kernel_trace.c", "-o", BUILD + "/kernel_trace.o"])
check("nm-kernel-undefined.log", ["nm", "-u", BUILD + "/kernel.o"])
check("nm-kernel-symbols.log", ["nm", BUILD + "/kernel.o"])
check("build-generated.log", ["dotnet", "build", BUILD + "/generated/LendGenerated.csproj", "-c", "Release", "-o", BUILD + "/generated-out"])
check("build-host.log", ["dotnet", "build", S53 + "/host/LendOutcomeHost.csproj", "-c", "Release", "-o", BUILD + "/host-out"])
check("build-inspector.log", ["dotnet", "build", S53 + "/inspector/inspector.csproj", "-c", "Release", "-o", BUILD + "/inspector-out"])
# Link final shared library now that host-out exists (kernel+guard+trace, same objects).
check("build-liblendbuf.log", ["gcc", "-shared", BUILD + "/kernel.o", BUILD + "/lendguard.o", BUILD + "/kernel_trace.o", "-o", BUILD + "/liblendbuf.so"])
shutil.copy(BUILD + "/liblendbuf.so", BUILD + "/host-out/liblendbuf.so")
check("nm-liblendbuf-symbols.log", ["nm", "-D", BUILD + "/liblendbuf.so"])
check("ldd-liblendbuf.log", ["ldd", BUILD + "/liblendbuf.so"])
GEN_DLL = BUILD + "/generated-out/LendGenerated.dll"
HOST_DLL = BUILD + "/host-out/LendOutcomeHost.dll"
INS_DLL = BUILD + "/inspector-out/inspector.dll"
check("inspector-generated.log", ["dotnet", INS_DLL, GEN_DLL])
check("inspector-host.log", ["dotnet", INS_DLL, HOST_DLL])
check("il-inspect-generated.log", [HOME + "/.dotnet/tools/ilspycmd", "-il", GEN_DLL], env={"DOTNET_ROLL_FORWARD": "LatestMajor"})
check("il-inspect-host.log", [HOME + "/.dotnet/tools/ilspycmd", "-il", HOST_DLL], env={"DOTNET_ROLL_FORWARD": "LatestMajor"})
check("generated-source.log", ["bash", "-c", f"cat {BUILD}/generated/LendGenerated.cs; echo ---capability---; cat {BUILD}/lendbuf-capability.json"])

for idx in (1, 2):
    check(f"run{idx}.log", ["dotnet", HOST_DLL], env=HOSTENV, logpath=RUNS + f"/run{idx}.log")
check("run-usage.log", ["dotnet", HOST_DLL, "bogus"], env=HOSTENV, logpath=RUNS + "/run-usage.log", expect=2)

print("FAILURES:", fails)
sys.exit(1 if fails else 0)
