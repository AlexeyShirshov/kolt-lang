#!/usr/bin/env python3
"""Step 45 timing (headline) driver: unstamped LLVM kernel -> kernel.o ->
libsyncbase45.so; timing host (il vs ordinary P/Invoke, GC thread in both
modes, forced adds only GC.Collect) traced x2 runs x {control,forced} with
32 anchors; verify x2; calibrator; inspector; ilspycmd IL dump.
Records argv/env/exit per action in logs/ (and per traced run dir).
Usage: run_timing45.py [build|runs]  (default build+runs; runs skips done)."""
import hashlib, os, subprocess, sys, datetime, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S45 = WT + "/.pdca/issue-104-105/rv1/step45"
LOGS = S45 + "/logs"; BUILD = S45 + "/build"; RUNSA = S45 + "/runsA"
HOME = os.path.expanduser("~")
LV = HOME + "/.local/llvm-14/usr/lib/llvm-14/bin"
LLVM_LD = HOME + "/.local/llvm-14/usr/lib/llvm-14/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"
TRACE = HOME + "/.dotnet/tools/dotnet-trace"
PHASE = sys.argv[1] if len(sys.argv) > 1 else "all"

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def run(name, argv, env=None, timeout=900, logpath=None):
    e = dict(os.environ); e.update(env or {})
    path = logpath or os.path.join(LOGS, name)
    with open(path, "wb") as f:
        f.write((f"argv={argv!s}\ncwd={WT}\nutc_start={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\nenv_overrides={env or {}}\n---\n").encode())
        f.flush()
        r = subprocess.run(argv, cwd=WT, env=e, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
        f.write((f"---\nexit={r.returncode} utc_end={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n").encode())
    print(f"{path}: exit={r.returncode} sha={sha(path)}")
    return r.returncode

fails = []
def check(name, *a, **k):
    rc = run(name, *a, **k)
    if rc != 0:
        fails.append((name, rc))
    return rc

os.makedirs(LOGS, exist_ok=True); os.makedirs(BUILD, exist_ok=True); os.makedirs(RUNSA, exist_ok=True)
HOSTENV = {"DOTNET_TieredCompilation": "0", "LD_LIBRARY_PATH": BUILD}
if PHASE in ("all", "build"):
    for nm, argv in [
        ("env-git.log", ["git", "rev-parse", "HEAD"]),
        ("env-git-branch.log", ["git", "branch", "--show-current"]),
        ("env-dotnet-info.log", ["dotnet", "--info"]),
        ("env-gcc-version.log", ["gcc", "--version"]),
        ("env-trace-version.log", [TRACE, "--version"]),
        ("env-opt-version.log", [LV + "/opt", "--version"]),
        ("env-llc-version.log", [LV + "/llc", "--version"]),
        ("env-llvm-config-version.log", [LV + "/llvm-config", "--version"]),
        ("env-python-version.log", ["python3", "--version"]),
        ("env-cpu.log", ["bash", "-c", "grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"]),
    ]:
        check(nm, argv, env={"LD_LIBRARY_PATH": LLVM_LD})
    check("build-opt.log", [LV + "/opt", "-O2", S45 + "/src/kernel.ll", "-o", BUILD + "/kernel.opt.bc"], env={"LD_LIBRARY_PATH": LLVM_LD})
    check("build-llc.log", [LV + "/llc", "-O2", "-relocation-model=pic", "-filetype=obj", BUILD + "/kernel.opt.bc", "-o", BUILD + "/kernel.o"], env={"LD_LIBRARY_PATH": LLVM_LD})
    check("build-lib.log", ["gcc", "-shared", BUILD + "/kernel.o", "-o", BUILD + "/libsyncbase45.so"])
    check("nm-kernel-undefined.log", ["nm", "-u", BUILD + "/kernel.o"])
    check("nm-kernel-symbols.log", ["nm", BUILD + "/kernel.o"])
    check("ldd-libsyncbase45.log", ["ldd", BUILD + "/libsyncbase45.so"])
    check("build-timing-host.log", ["dotnet", "build", S45 + "/timing/timing.csproj", "-c", "Release", "-o", BUILD + "/timing-out"])
    check("build-inspector.log", ["dotnet", "build", S45 + "/inspector/inspector.csproj", "-c", "Release", "-o", BUILD + "/inspector-out"])
    check("build-calibrator.log", ["dotnet", "build", S45 + "/calibrator/calibrator.csproj", "-c", "Release", "-o", BUILD + "/calibrator-out"])
    HOSTDLL = BUILD + "/timing-out/timing.dll"
    INSDLL = BUILD + "/inspector-out/inspector.dll"
    CALDLL = BUILD + "/calibrator-out/calibrator.dll"
    shutil.copy(BUILD + "/libsyncbase45.so", BUILD + "/timing-out/libsyncbase45.so")
    check("inspector-timing-host.log", ["dotnet", INSDLL, HOSTDLL])
    check("il-inspect-timing.log", [HOME + "/.dotnet/tools/ilspycmd", "-il", HOSTDLL], env={"DOTNET_ROLL_FORWARD": "LatestMajor"})
    check("timing-verify-1.log", ["dotnet", HOSTDLL, "verify"], env=HOSTENV)
    check("timing-verify-2.log", ["dotnet", HOSTDLL, "verify"], env=HOSTENV)
    check("calibration45.log", ["dotnet", CALDLL], timeout=300)
if PHASE in ("all", "runs"):
    HOSTDLL = BUILD + "/timing-out/timing.dll"
    for runidx in (1, 2):
        for mode in ("control", "forced"):
            d = f"{RUNSA}/{mode}-run{runidx}"
            os.makedirs(d, exist_ok=True)
            if os.path.exists(d + "/events.csv") and open(d + "/run.log").read().rstrip().endswith("exit=0"):
                print(f"skip done {d}")
                continue
            argv = [TRACE, "collect", "--show-child-io", "--rundown", "false", "--providers",
                    "Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4",
                    "-o", d + "/raw.nettrace", "--", "dotnet", HOSTDLL, "timing", mode, d]
            check(f"traceA-{mode}-run{runidx}.log", argv, env=HOSTENV, timeout=600, logpath=d + "/run.log")
            check(f"decodeA-{mode}-run{runidx}.log", ["dotnet", HOSTDLL, "decode", d + "/raw.nettrace", d + "/events.csv"], env=HOSTENV, timeout=600, logpath=d + "/decode.log")
print("FAILURES:", fails)
sys.exit(1 if fails else 0)
