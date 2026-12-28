#!/usr/bin/env python3
"""Step 47 runner: compile faultsync.kolt with the Step 47 successor
compiler (LLVM IR + generated FaultGenerated caller/adapter), build
fixture/host/inspector, inspect executed metadata/IL, then run one
synchronous mixed call per fresh process: success seeds 7 and 1000
(Step 40 path preserved) and fault seed 13 (fixture throws a
controlled InvalidOperationException; generated adapter catches it on
the managed side and returns ABI sentinel -2147483647; generated stub
and kernel take their fault branches; generated caller throws exactly
one MixedFaultException after native returns; host frees the rooted
delegate handle exactly once before exit). Pinned LLVM 14 absolute
paths, recorded LD_LIBRARY_PATH. Exit 0 iff all required outcomes
match; expected-negative runs recorded with declared exit codes."""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step47"
LOGS = STEP + "/logs"
RUNS = STEP + "/runs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_fault_native.py"
BRIDGE = STEP + "/bridge/bridge.c"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"
LLC = LLVM_BIN + "/llc"
LLVM_NM = LLVM_BIN + "/llvm-nm"
LLVM_OBJDUMP = LLVM_BIN + "/llvm-objdump"
GCC = "/usr/bin/gcc"
DOTNET = HOME + "/.dotnet/dotnet"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")
DESCRIPTOR = BUILD + "/metadata-descriptor.json"
CAPREPORT = BUILD + "/faultsync-capability.json"
MANAGED_OUT = BUILD + "/generated"
FIXTURE_DLL = BUILD + "/fixture-out/InteropProbe.dll"
GENERATED_DLL = BUILD + "/generated-out/FaultGenerated.dll"
HOST_EXE = BUILD + "/host-out/FaultHost"
HOST_DLL = BUILD + "/host-out/FaultHost.dll"
INSPECTOR_EXE = BUILD + "/inspector-out/Step47Inspector"
LIB = BUILD + "/libfaultsync.so"
RV1 = WT + "/.pdca/issue-104-105/rv1"
ABI_FAULT = -2147483647

os.makedirs(LOGS, exist_ok=True)
os.makedirs(RUNS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_LLVM = dict(os.environ)
ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_HOST = dict(ENV_DOTNET)
ENV_HOST["LD_LIBRARY_PATH"] = (BUILD + ":" + BUILD + "/host-out:"
                               + BUILD + "/generated-out:" + LD_PATH)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(argv, logname, cwd=WT, timeout=180, env=None, extra="", subsir=None):
    log = os.path.join(subsir or LOGS, logname)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    start = now()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, env=env)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except FileNotFoundError as e:
        rc, out, err = 127, "", f"FileNotFoundError: {e}\n"
    except subprocess.TimeoutExpired as e:
        eout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        eerr = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        rc, out, err = 124, eout, eerr + "\nTIMEOUT\n"
    end = now()
    with open(log, "w", encoding="utf-8") as fh:
        fh.write(f"# run {logname}\nrecorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={cwd}\nargv={argv!r}\n")
        if env is not None and "LD_LIBRARY_PATH" in env:
            fh.write(f"env_LD_LIBRARY_PATH={env['LD_LIBRARY_PATH']}\n")
        if extra:
            fh.write(extra if extra.endswith("\n") else extra + "\n")
        fh.write(f"exit={rc}\n--- stdout ---\n{out}")
        if not out.endswith("\n"):
            fh.write("\n")
        fh.write(f"--- stderr ---\n{err}")
        if err and not err.endswith("\n"):
            fh.write("\n")
    print(f"{logname}: exit={rc}")
    return rc, out, err


failures = []

for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-git-status.log", ["git", "status", "--porcelain", "--untracked-files=all"], None),
    ("env-python-version.log", ["python3", "--version"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-dotnet-info.log", [DOTNET, "--info"], ENV_DOTNET),
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-llvm-config-version.log", [LLVM_BIN + "/llvm-config", "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
    ("env-cpu.log", ["bash", "-c", "grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

with open(os.path.join(LOGS, "env-tool-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_BIN + "/llvm-config"),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH={LD_PATH}\n")
    fh.write("note: pinned user-local LLVM 14; extracted tools need LD_LIBRARY_PATH above; own binaries carry rpath where applicable\n")
    fh.write(f"code-graph-mcp CLI on PATH: {shutil.which('code-graph-mcp')}\n")
    fh.write("note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts; "
             "new isolated prototype C# is not in the production index, so prototype symbol facts are "
             "established semantically by the Step47Inspector (System.Reflection.Metadata + reflection IL "
             "tokens), not by text search alone\n")
    fh.write("note: Context7 /dotnet/runtime consulted before code for Marshal.GetFunctionPointerForDelegate, "
             "GCHandle.Alloc/Free rooting and GC.KeepAlive semantics\n")

PINS = {
    "plan-step47-boundary.md": "8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step40/observation-step40.md": "18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1",
    "step40/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step40/compiler/kolt_mixed_native2.py": "96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
    "step46/observation-step46.md": "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576",
    "step46/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
}
with open(os.path.join(LOGS, "accepted-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# accepted-artifact pins recorded_utc={now()}\n")
    for rel, want in PINS.items():
        p = os.path.join(RV1, rel)
        got = sha(p) if os.path.isfile(p) else "MISSING"
        ok = got == want
        fh.write(f"{rel} sha256={got} expected={want} match={ok}\n")
        if not ok:
            failures.append(f"pin-{rel}")


def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                    "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)
    return rc


if dotnet_build(STEP + "/fixture/InteropProbe.csproj",
                BUILD + "/fixture-out", "build-fixture.log") != 0 \
        or not os.path.isfile(FIXTURE_DLL):
    failures.append("build-fixture")
if dotnet_build(STEP + "/inspector/Step47Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0 \
        or not os.path.isfile(INSPECTOR_EXE):
    failures.append("build-inspector")

descriptor = None
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(FIXTURE_DLL):
    rc, out, _ = run([INSPECTOR_EXE, FIXTURE_DLL, "metadata"],
                     "metadata-inspector-fixture.log", timeout=120, env=ENV_DOTNET)
    if rc != 0:
        failures.append("inspect-fixture")
    blob_m = re.search(r"Method=\S*Adjust\b[^\n]*SignatureBlobHex=([0-9A-Fa-f]+)", out or "")
    params_m = re.search(r"Method=Adjust\b[^\n]*ParamCount=(\d+)", out or "")
    blob = blob_m.group(1).lower() if blob_m else None
    descriptor = {
        "assemblyName": "InteropProbe",
        "type": "InteropProbe.SyncProbe",
        "method": "Adjust",
        "isStatic": True,
        "genericParameterCount": 0,
        "parameterCount": int(params_m.group(1)) if params_m else None,
        "signatureBlobHex": blob,
    }
    with open(DESCRIPTOR, "w", encoding="utf-8") as fh:
        json.dump(descriptor, fh, indent=2, sort_keys=True)
        fh.write("\n")
    tampered = dict(descriptor)
    if blob:
        tampered["signatureBlobHex"] = blob[:-2] + "09"
    with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
        json.dump(tampered, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(f"metadata-descriptor.json blob={blob} params={descriptor['parameterCount']}")
    if blob != "00010808" or descriptor["parameterCount"] != 1:
        failures.append("fixture-Adjust-binding-mismatch")
else:
    failures.append("inspect-inputs-missing")

probe_cases = [
    ("u-await", SAMPLES + "/u-await.kolt", DESCRIPTOR),
    ("u-unannotated", SAMPLES + "/u-unannotated.kolt", DESCRIPTOR),
    ("u-managed-adjust", SAMPLES + "/u-managed-adjust.kolt", DESCRIPTOR),
    ("u-adjust-in-return", SAMPLES + "/u-adjust-in-return.kolt", DESCRIPTOR),
    ("u-managed-local", SAMPLES + "/u-managed-local.kolt", DESCRIPTOR),
    ("tampered-descriptor", SAMPLES + "/faultsync.kolt",
     BUILD + "/metadata-descriptor-TAMPERED.json"),
    ("no-descriptor", SAMPLES + "/faultsync.kolt", None),
]
probe_records = []
for tag, src, meta in probe_cases:
    out_ll = BUILD + f"/probe-{tag}.ll"
    probe_managed = BUILD + f"/probe-managed-{tag}"
    if os.path.isfile(out_ll):
        os.remove(out_ll)
    if os.path.isdir(probe_managed):
        shutil.rmtree(probe_managed)
    argv = ["python3", COMPILER, src, out_ll]
    if meta is not None:
        argv += ["--metadata", meta]
    argv += ["--managed-out", probe_managed]
    rc, out, err = run(argv, f"compile-probe-{tag}.log", timeout=60)
    managed_exists = os.path.isfile(os.path.join(probe_managed, "ManagedCaller.cs"))
    ok = (rc == 1 and "unsupported" in err and not os.path.isfile(out_ll)
          and not managed_exists)
    probe_records.append((tag, rc, ok, os.path.isfile(out_ll), managed_exists))
    if not ok:
        failures.append(f"probe-{tag}")
with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step47 binding/region probes recorded_utc={now()}\n")
    for tag, rc, ok, exists_after, managed_after in probe_records:
        fh.write(f"{tag} exit={rc} ok={ok} output_exists_after={exists_after} managed_exists_after={managed_after}\n")
    fh.write("note: tampered/no descriptor, out-of-region sources and Adjust nested in a return are "
             "expected-negative: required refusal is exit1+diagnostic+no IR and no generated managed source\n")

LL = BUILD + "/faultsync.ll"
OBJ = BUILD + "/faultsync.o"
rc, _, _ = run(["python3", COMPILER, SAMPLES + "/faultsync.kolt", LL,
                "--metadata", DESCRIPTOR,
                "--capability-report", CAPREPORT,
                "--managed-out", MANAGED_OUT],
               "compile-faultsync.log", timeout=120)
GEN_CS = MANAGED_OUT + "/ManagedCaller.cs"
GEN_CSPROJ = MANAGED_OUT + "/FaultGenerated.csproj"
if rc != 0 or not os.path.isfile(LL) or not os.path.isfile(GEN_CS) \
        or not os.path.isfile(GEN_CSPROJ):
    failures.append("compile-faultsync")
else:
    with open(os.path.join(LOGS, "generated-managed-source.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# generated managed caller/adapter from Kolt sample recorded_utc={now()}\n")
        fh.write(f"compiler={COMPILER} sha256={sha(COMPILER)}\n")
        fh.write(f"sample={SAMPLES + '/faultsync.kolt'} sha256={sha(SAMPLES + '/faultsync.kolt')}\n")
        fh.write(f"ManagedCaller.cs sha256={sha(GEN_CS)} size={os.path.getsize(GEN_CS)}\n")
        fh.write(f"FaultGenerated.csproj sha256={sha(GEN_CSPROJ)} size={os.path.getsize(GEN_CSPROJ)}\n")
        fh.write("--- ManagedCaller.cs ---\n" + open(GEN_CS, encoding="utf-8").read())
        fh.write("--- FaultGenerated.csproj ---\n" + open(GEN_CSPROJ, encoding="utf-8").read())
    for tag, argv, env in [
        ("opt-verify-faultsync.log",
         [OPT, "-disable-output", "-passes=verify", LL], ENV_LLVM),
        ("llc-faultsync.log",
         [LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-O0",
          LL, "-o", OBJ], ENV_LLVM),
        ("nm-faultsync.log", [LLVM_NM, OBJ], ENV_LLVM),
        ("objdump-faultsync.log", [LLVM_OBJDUMP, "-d", OBJ], ENV_LLVM),
        ("gcc-link-faultsync.log",
         [GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
          "-shared", "-fPIC", BRIDGE, OBJ, "-o", LIB], None),
        ("nm-lib-faultsync.log", [LLVM_NM, "-D", LIB], ENV_LLVM),
        ("objdump-lib-faultsync.log", [LLVM_OBJDUMP, "-d", LIB], ENV_LLVM),
    ]:
        rc2, _, _ = run(argv, tag, timeout=180, env=env)
        if rc2 != 0 or (tag.startswith("llc") and not os.path.isfile(OBJ)) \
                or (tag.startswith("gcc") and not os.path.isfile(LIB)):
            failures.append(tag)
    if dotnet_build(GEN_CSPROJ, BUILD + "/generated-out", "build-generated.log") != 0 \
            or not os.path.isfile(GENERATED_DLL):
        failures.append("build-generated")
    if os.path.isfile(LIB):
        os.makedirs(BUILD + "/host-out", exist_ok=True)
        shutil.copyfile(LIB, BUILD + "/host-out/libfaultsync.so")
        os.makedirs(BUILD + "/generated-out", exist_ok=True)
        shutil.copyfile(LIB, BUILD + "/generated-out/libfaultsync.so")
        print(f"copied libfaultsync.so to host-out/generated-out sha256={sha(LIB)}")

if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(GENERATED_DLL):
    rc, out, _ = run([INSPECTOR_EXE, GENERATED_DLL, "metadata"],
                     "metadata-inspector-generated.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=managedCaller" not in out or "Method=ContainedAdjust" not in out \
            or "MixedFaultException" not in out or "PinvokeImpl" not in out:
        failures.append("inspect-generated-metadata")
    rc2, out2, _ = run([INSPECTOR_EXE, GENERATED_DLL, "il"],
                       "il-inspector-generated.log", timeout=120, env=ENV_DOTNET)
    if rc2 != 0 or "EntryPoint=kernel" not in out2 \
            or "CallConvCdecl" not in out2 \
            or "CallConvSuppressGCTransition" in out2 \
            or "Native_kernel" not in out2 \
            or "MixedFaultException" not in out2 \
            or "ContainedAdjust" not in out2:
        failures.append("inspect-generated-il")

if dotnet_build(STEP + "/host/FaultHost.csproj",
                BUILD + "/host-out", "build-host.log") != 0 \
        or not os.path.isfile(HOST_EXE):
    failures.append("build-host")
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(HOST_DLL):
    rc, out, _ = run([INSPECTOR_EXE, HOST_DLL, "metadata"],
                     "metadata-inspector-host.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=Main" not in out:
        failures.append("inspect-host-metadata")
    rc2, out2, _ = run([INSPECTOR_EXE, HOST_DLL, "il"],
                       "il-inspector-host.log", timeout=120, env=ENV_DOTNET)
    if rc2 != 0 or "FaultGenerated.ManagedCaller.managedCaller" not in out2 \
            or "GetFunctionPointerForDelegate" not in out2 \
            or "GCHandle.Alloc" not in out2 \
            or "GCHandle.Free" not in out2 \
            or "Native_kernel" in out2 \
            or "EntryPoint=kernel;" in out2:
        failures.append("inspect-host-il")


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def check_sequence(lines, seq, problems, label):
    idxs = []
    for prefix, lab in seq:
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(hits) != 1:
            problems.append(f"{label}: {lab} count={len(hits)} expected=1")
            idxs.append(-1)
        else:
            idxs.append(hits[0])
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        problems.append(f"{label}: event order broken idxs={idxs}")
    return idxs


def check_absent(lines, prefixes, problems, label):
    for prefix in prefixes:
        hits = [ln for ln in lines if ln.startswith(prefix)]
        if hits:
            problems.append(f"{label}: forbidden event present {prefix!r} count={len(hits)}")


def check_handle_history(lines, problems, label):
    seq = [
        ("HANDLE_ACQUIRED ", "handle-acquired"),
        ("CALLBACK_REGISTERED ", "callback-registered"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
    ]
    idxs = check_sequence(lines, seq, problems, label)
    if all(i >= 0 for i in idxs):
        acq, reg, clr, rel = idxs
        link1 = [i for i, ln in enumerate(lines) if ln.startswith("LINK1_MANAGED_CALLER_ENTER ")]
        if link1 and not (acq < link1[0] and reg < link1[0]):
            problems.append(f"{label}: handle/callback not acquired before native call")
        link5 = [i for i, ln in enumerate(lines)
                 if ln.startswith("LINK5_MANAGED_CALLER") ]
        result_i = [i for i, ln in enumerate(lines) if ln.startswith("RESULT=")]
        if link5 and not (clr > link5[0] and rel > link5[0]):
            problems.append(f"{label}: release not after last generated-caller return")
        if result_i and not (rel < result_i[0]):
            problems.append(f"{label}: handle not released before final RESULT (process exit)")
    for prefix, key, want in [("HANDLE_ACQUIRED ", "count", "1"),
                              ("CALLBACK_CLEARED ", "count", "1"),
                              ("HANDLE_RELEASED ", "releaseCount", "1")]:
        hits = [ln for ln in lines if ln.startswith(prefix)]
        if hits and fld(hits[0], key) != want:
            problems.append(f"{label}: {prefix.strip()} {key}={fld(hits[0], key)} expected={want}")
    rel = [ln for ln in lines if ln.startswith("HANDLE_RELEASED ")]
    if rel and fld(rel[0], "beforeExit") != "true":
        problems.append(f"{label}: HANDLE_RELEASED beforeExit != true")


def check_success_run(out, seed):
    problems = []
    lines = (out or "").splitlines()
    mid = seed * 3 + 1
    expected = mid * 2 + 5
    seq = [
        ("HANDLE_ACQUIRED ", "handle-acquired"),
        ("CALLBACK_REGISTERED ", "callback-registered"),
        ("BRIDGE_BEGIN_CALL ", "bridge-begin"),
        ("LOADER_ENTER ", "loader-enter"),
        ("LINK1_MANAGED_CALLER_ENTER ", "link1"),
        ("NATIVE_TRACE callId=1 stage=1 ", "kernel-enter"),
        ("NATIVE_TRACE callId=1 stage=10 ", "transition-enter"),
        ("CALLBACK_ADAPTER_ENTER ", "adapter-enter"),
        ("FIXTURE_ADJUST_ENTER ", "fixture-enter"),
        ("FIXTURE_ADJUST_RETURN ", "fixture-return"),
        ("CALLBACK_ADAPTER_RETURN ", "adapter-return"),
        ("NATIVE_TRACE callId=1 stage=11 ", "transition-ok"),
        ("NATIVE_TRACE callId=1 stage=2 ", "kernel-continuation"),
        ("NATIVE_TRACE callId=1 stage=3 ", "kernel-result"),
        ("LINK5_MANAGED_CALLER_RETURN ", "link5-return"),
        ("LOADER_RETURN ", "loader-return"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
        ("BRIDGE_END_CALL ", "bridge-end"),
        ("RESULT=", "result"),
    ]
    check_sequence(lines, seq, problems, f"seed{seed}")
    check_absent(lines, ["FIXTURE_ADJUST_THROW ", "CALLBACK_ADAPTER_CATCH ",
                         "NATIVE_TRACE callId=1 stage=12 ", "NATIVE_TRACE callId=1 stage=13 ",
                         "LINK5_MANAGED_CALLER_ERROR_RETURN ", "CALLER_FAILURE_OBSERVED "],
                 problems, f"seed{seed}")
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append(f"seed{seed}: CHECK_FAIL/Unhandled marker present")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    checks = [
        (val("FIXTURE_ADJUST_RETURN ", "result"), str(mid), "fixture result"),
        (val("NATIVE_TRACE callId=1 stage=2 ", "value"), str(mid), "continuation value"),
        (val("NATIVE_TRACE callId=1 stage=3 ", "value"), str(expected), "kernel result"),
        (val("LINK5_MANAGED_CALLER_RETURN ", "result"), str(expected), "link5 result"),
        (val("LOADER_RETURN ", "result"), str(expected), "loader result"),
        (val("CALLBACK_ADAPTER_ENTER ", "arg"), str(seed), "adapter arg"),
        (val("FIXTURE_ADJUST_ENTER ", "arg"), str(seed), "fixture arg"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"seed{seed}: {lab}={got} expected={want}")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=OK "):
        problems.append(f"seed{seed}: RESULT not OK: {result_line[:160]}")
    for key, want in [("result", str(expected)), ("adapterInvocations", "1"),
                      ("fixtureInvocations", "1"), ("traceCalls", "5"),
                      ("handleAcquired", "1"), ("handleReleased", "1"),
                      ("callbackCleared", "1"), ("callerFailureObservations", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"seed{seed}: RESULT {key}={fld(result_line, key)} expected={want}")
    check_handle_history(lines, problems, f"seed{seed}")
    return problems


def check_fault_run(out):
    problems = []
    lines = (out or "").splitlines()
    seq = [
        ("HANDLE_ACQUIRED ", "handle-acquired"),
        ("CALLBACK_REGISTERED ", "callback-registered"),
        ("BRIDGE_BEGIN_CALL ", "bridge-begin"),
        ("LOADER_ENTER ", "loader-enter"),
        ("LINK1_MANAGED_CALLER_ENTER ", "link1"),
        ("NATIVE_TRACE callId=1 stage=1 ", "kernel-enter"),
        ("NATIVE_TRACE callId=1 stage=10 ", "transition-enter"),
        ("CALLBACK_ADAPTER_ENTER ", "adapter-enter"),
        ("FIXTURE_ADJUST_ENTER ", "fixture-enter"),
        ("FIXTURE_ADJUST_THROW ", "fixture-throw"),
        ("CALLBACK_ADAPTER_CATCH ", "adapter-catch"),
        ("NATIVE_TRACE callId=1 stage=12 ", "stub-fault-detected"),
        ("NATIVE_TRACE callId=1 stage=13 ", "kernel-fault-return"),
        ("LINK5_MANAGED_CALLER_ERROR_RETURN ", "link5-error-return"),
        ("CALLER_FAILURE_OBSERVED ", "caller-failure"),
        ("LOADER_FAULT_RETURN ", "loader-fault-return"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
        ("BRIDGE_END_CALL ", "bridge-end"),
        ("RESULT=", "result"),
    ]
    check_sequence(lines, seq, problems, "fault13")
    check_absent(lines, ["FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
                         "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
                         "NATIVE_TRACE callId=1 stage=3 ", "LINK5_MANAGED_CALLER_RETURN ",
                         "LOADER_RETURN "],
                 problems, "fault13")
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or "") or "FAILURE_OBSERVED count=2" in (out or ""):
        problems.append("fault13: CHECK_FAIL/Unhandled/duplicate-failure marker present")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    checks = [
        (val("NATIVE_TRACE callId=1 stage=1 ", "value"), "13", "kernel-enter value"),
        (val("NATIVE_TRACE callId=1 stage=10 ", "value"), "13", "transition-enter value"),
        (val("CALLBACK_ADAPTER_ENTER ", "invocation"), "1", "adapter invocation"),
        (val("CALLBACK_ADAPTER_ENTER ", "arg"), "13", "adapter arg"),
        (val("FIXTURE_ADJUST_ENTER ", "invocation"), "1", "fixture invocation"),
        (val("FIXTURE_ADJUST_THROW ", "invocation"), "1", "throw invocation"),
        (val("FIXTURE_ADJUST_THROW ", "exceptionType"), "System.InvalidOperationException", "throw type"),
        (val("FIXTURE_ADJUST_THROW ", "exceptionMessage"), "controlled-fault-step47", "throw message"),
        (val("CALLBACK_ADAPTER_CATCH ", "invocation"), "1", "catch invocation"),
        (val("CALLBACK_ADAPTER_CATCH ", "exceptionType"), "System.InvalidOperationException", "catch type"),
        (val("CALLBACK_ADAPTER_CATCH ", "exceptionMessage"), "controlled-fault-step47", "catch message"),
        (val("CALLBACK_ADAPTER_CATCH ", "abiError"), str(ABI_FAULT), "catch abiError"),
        (val("NATIVE_TRACE callId=1 stage=12 ", "value"), str(ABI_FAULT), "stub fault value"),
        (val("NATIVE_TRACE callId=1 stage=13 ", "value"), str(ABI_FAULT), "kernel fault value"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "abiCode"), str(ABI_FAULT), "link5 abiCode"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "nativeReturned"), "true", "nativeReturned"),
        (val("CALLER_FAILURE_OBSERVED ", "count"), "1", "caller failure count"),
        (val("CALLER_FAILURE_OBSERVED ", "exceptionType"), "FaultGenerated.MixedFaultException", "caller exception type"),
        (val("CALLER_FAILURE_OBSERVED ", "code"), str(ABI_FAULT), "caller code"),
        (val("LOADER_FAULT_RETURN ", "abiCode"), str(ABI_FAULT), "loader abiCode"),
        (val("LOADER_FAULT_RETURN ", "successResultWouldBe"), "85", "would-be success result"),
        (val("LOADER_FAULT_RETURN ", "notDelivered"), "true", "notDelivered"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"fault13: {lab}={got} expected={want}")
    throws = [ln for ln in lines if ln.startswith("FIXTURE_ADJUST_THROW ")]
    catches = [ln for ln in lines if ln.startswith("CALLBACK_ADAPTER_CATCH ")]
    failures_obs = [ln for ln in lines if ln.startswith("CALLER_FAILURE_OBSERVED ")]
    if len(throws) != 1 or len(catches) != 1 or len(failures_obs) != 1:
        problems.append(f"fault13: throw/catch/failure counts {len(throws)}/{len(catches)}/{len(failures_obs)} expected 1/1/1")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=FAULT_CONTAINED "):
        problems.append(f"fault13: RESULT not FAULT_CONTAINED: {result_line[:200]}")
    for key, want in [("result", str(ABI_FAULT)), ("adapterInvocations", "1"),
                      ("fixtureInvocations", "1"), ("traceCalls", "4"),
                      ("handleAcquired", "1"), ("handleReleased", "1"),
                      ("callbackCleared", "1"), ("callerFailureObservations", "1"),
                      ("failures", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"fault13: RESULT {key}={fld(result_line, key)} expected={want}")
    pidset = set()
    tidset = set()
    for prefix, _lab in seq:
        for ln in lines:
            if ln.startswith(prefix):
                if fld(ln, "pid"):
                    pidset.add(fld(ln, "pid"))
                if fld(ln, "osTid"):
                    tidset.add(fld(ln, "osTid"))
    if len(pidset) != 1:
        problems.append(f"fault13: pid set={pidset}")
    if len(tidset) != 1:
        problems.append(f"fault13: osTid set={tidset} (chain must stay on one OS thread)")
    check_handle_history(lines, problems, "fault13")
    return problems


summary = []
if os.path.isfile(HOST_EXE) and os.path.isfile(LIB):
    for seed, logname in [(7, "run-success-seed7.log"), (1000, "run-success-seed1000.log")]:
        mid = seed * 3 + 1
        expected = mid * 2 + 5
        rc, out, err = run([HOST_EXE, str(seed)], logname, timeout=60, env=ENV_HOST,
                           subsir=RUNS,
                           extra=f"step47 preserved Step 40 success path: one synchronous call seed={seed} arg->{mid}->result {expected}; rooted callback handle acquired before and released once after")
        problems = check_success_run(out, seed)
        result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
        ok = (rc == 0 and result_line.startswith("RESULT=OK ") and err == "" and not problems)
        summary.append((f"success-seed{seed}", rc, result_line, ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:10]:
                print(f"  success problem {logname}: {p}")

    rc, out, err = run([HOST_EXE, "13"], "run-fault-seed13.log", timeout=60, env=ENV_HOST,
                       subsir=RUNS,
                       extra="step47 designed fault path: seed=13 -> native kernel-enter/transition-enter -> generated adapter ENTER -> fixture ENTER+THROW InvalidOperationException controlled-fault-step47 -> generated adapter CATCH returns ABI sentinel -2147483647 (no unwinding through C ABI) -> native stub stage12/kernel stage13 fault return without success arithmetic -> generated caller LINK5 error + exactly one MixedFaultException -> host observes once -> callback cleared + rooted handle freed exactly once before exit; host exit 0 denotes scenario checks pass, not that the call succeeded")
    problems = check_fault_run(out)
    result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
    ok = (rc == 0 and result_line.startswith("RESULT=FAULT_CONTAINED ") and err == "" and not problems)
    summary.append(("fault-seed13", rc, result_line, ok))
    if not ok:
        failures.append("run-run-fault-seed13.log")
        for p in problems[:12]:
            print(f"  fault problem: {p}")

    for argv, logname, label in [
        ([HOST_EXE], "run-usage-noargs.log", "no-args"),
        ([HOST_EXE, "notanint"], "run-usage-badseed.log", "bad-seed"),
    ]:
        rc, out, err = run(argv, logname, timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"expected-negative usage ({label}): declared exit=2")
        okk = (rc == 2 and "usage:" in err)
        summary.append((f"usage-{label}", rc, f"exit={rc} expected=2", okk))
        if not okk:
            failures.append(f"run-{logname}")

with open(os.path.join(LOGS, "mixed-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step47 mixed/fault summary recorded_utc={now()}\n")
    for name, rc, rl, ok in summary:
        fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
    fh.write(f"libfaultsync_sha256={sha(LIB) if os.path.isfile(LIB) else 'MISSING'}\n")
    fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
    fh.write(f"compiler_sha256={sha(COMPILER)}\n")
    fh.write(f"sample_sha256={sha(SAMPLES + '/faultsync.kolt')}\n")
    fh.write(f"host_sha256={sha(STEP + '/host/Program.cs')}\n")
    fh.write(f"host_dll_sha256={sha(HOST_DLL) if os.path.isfile(HOST_DLL) else 'MISSING'}\n")
    fh.write(f"generated_cs_sha256={sha(GEN_CS) if os.path.isfile(GEN_CS) else 'MISSING'}\n")
    fh.write(f"generated_csproj_sha256={sha(GEN_CSPROJ) if os.path.isfile(GEN_CSPROJ) else 'MISSING'}\n")
    fh.write(f"generated_dll_sha256={sha(GENERATED_DLL) if os.path.isfile(GENERATED_DLL) else 'MISSING'}\n")
    fh.write(f"fixture_sha256={sha(STEP + '/fixture/SyncProbe.cs')}\n")
    fh.write(f"faultsync_ll_sha256={sha(LL) if os.path.isfile(LL) else 'MISSING'}\n")

with open(os.path.join(LOGS, "artifact-manifest.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# artifact manifest recorded_utc={now()}\n")
    for root, dirs, files in os.walk(BUILD):
        dirs.sort()
        for fn in sorted(files):
            p = os.path.join(root, fn)
            if "/obj/" in p:
                continue
            try:
                fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
            except OSError as e:
                fh.write(f"{os.path.relpath(p, STEP)} ERROR {e}\n")

print(f"failures={failures}")
sys.exit(0 if not failures else 1)
