#!/usr/bin/env python3
"""Step 45 classification driver: stamped LLVM kernel (step42 body) ->
kernel_classify.o + stamp.c -> libgcprog45.so; classify host (step42
adapted) verify/stampcost x3 per size; traced per-batch runs:
forced sizes x {managed,native} x 3 reps; control sizes x {managed,native}
x 2 reps. Run run_timing45.py build first (env logs + inspector build).
Usage: run_classify45.py [all|build|forced|control|stampcost] (runs skip done)."""
import hashlib, os, subprocess, sys, datetime, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S45 = WT + "/.pdca/issue-104-105/rv1/step45"
LOGS = S45 + "/logs"; BUILD = S45 + "/build"; RUNSB = S45 + "/runsB"
HOME = os.path.expanduser("~")
LV = HOME + "/.local/llvm-14/usr/lib/llvm-14/bin"
LLVM_LD = HOME + "/.local/llvm-14/usr/lib/llvm-14/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"
TRACE = HOME + "/.dotnet/tools/dotnet-trace"
PHASE = sys.argv[1] if len(sys.argv) > 1 else "all"
COUNTS = {0: 1000000, 16: 1000000, 256: 500000, 4096: 60000, 16384: 15000, 65536: 4000}
SIZES = [0, 16, 256, 4096, 16384, 65536]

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

os.makedirs(LOGS, exist_ok=True); os.makedirs(BUILD, exist_ok=True); os.makedirs(RUNSB, exist_ok=True)
HOSTENV = {"DOTNET_TieredCompilation": "0", "LD_LIBRARY_PATH": BUILD}
HOSTDLL = BUILD + "/classify-out/classify.dll"
if PHASE in ("all", "build"):
    check("build-opt-stamped.log", [LV + "/opt", "-O2", S45 + "/src/kernel-stamped.ll", "-o", BUILD + "/kernel-stamped.opt.bc"], env={"LD_LIBRARY_PATH": LLVM_LD})
    check("build-llc-stamped.log", [LV + "/llc", "-O2", "-relocation-model=pic", "-filetype=obj", BUILD + "/kernel-stamped.opt.bc", "-o", BUILD + "/kernel_classify.o"], env={"LD_LIBRARY_PATH": LLVM_LD})
    check("build-stamp.log", ["gcc", "-O2", "-fPIC", "-c", S45 + "/src/stamp.c", "-o", BUILD + "/stamp.o"])
    check("build-lib-stamped.log", ["gcc", "-shared", BUILD + "/kernel_classify.o", BUILD + "/stamp.o", "-o", BUILD + "/libgcprog45.so"])
    check("nm-kernel-classify-undefined.log", ["nm", "-u", BUILD + "/kernel_classify.o"])
    check("nm-kernel-classify-symbols.log", ["nm", BUILD + "/kernel_classify.o"])
    check("build-classify-host.log", ["dotnet", "build", S45 + "/classify/classify.csproj", "-c", "Release", "-o", BUILD + "/classify-out"])
    shutil.copy(BUILD + "/libgcprog45.so", BUILD + "/classify-out/libgcprog45.so")
    INSDLL = BUILD + "/inspector-out/inspector.dll"
    check("inspector-classify-host.log", ["dotnet", INSDLL, HOSTDLL])
    check("il-inspect-classify.log", [HOME + "/.dotnet/tools/ilspycmd", "-il", HOSTDLL], env={"DOTNET_ROLL_FORWARD": "LatestMajor"})
    check("classify-verify-1.log", ["dotnet", HOSTDLL, "verify"], env=HOSTENV)
    check("classify-verify-2.log", ["dotnet", HOSTDLL, "verify"], env=HOSTENV)
    for n in SIZES[1:]:
        for i in (1, 2, 3):
            check(f"stampcost-{n}-{i}.log", ["dotnet", HOSTDLL, "stampcost", str(n)], env=HOSTENV, timeout=600)

def traced(mode, reps):
    for rep in range(1, reps + 1):
        for n in SIZES:
            for impl in ("managed", "native"):
                d = f"{RUNSB}/r{rep}-{n}-{mode}-{impl}"
                os.makedirs(d, exist_ok=True)
                if os.path.exists(d + "/events.csv") and os.path.exists(d + "/points.bin") and open(d + "/run.log").read().rstrip().endswith("exit=0"):
                    print(f"skip done {d}")
                    continue
                argv = [TRACE, "collect", "--show-child-io", "--rundown", "false", "--providers",
                        "Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4",
                        "-o", d + "/raw.nettrace", "--", "dotnet", HOSTDLL, "run", impl, mode, str(n), str(COUNTS[n]), d]
                check(f"traceB-r{rep}-{n}-{mode}-{impl}.log", argv, env=HOSTENV, timeout=600, logpath=d + "/run.log")
                check(f"decodeB-r{rep}-{n}-{mode}-{impl}.log", ["dotnet", HOSTDLL, "decode", d + "/raw.nettrace", d + "/events.csv"], env=HOSTENV, timeout=600, logpath=d + "/decode.log")

if PHASE in ("all", "forced"):
    traced("forced", 3)
if PHASE in ("all", "control"):
    traced("control", 2)
print("FAILURES:", fails)
sys.exit(1 if fails else 0)
