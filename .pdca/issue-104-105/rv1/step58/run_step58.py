#!/usr/bin/env python3
"""Step 58 runner: successor of the accepted Step 57 runner on the same
separate-channel outcome ABI (codes 0/1/2, payload via out-parameters).
Compile the eligible identity sample ONCE with the Step 58 successor
compiler (eligibility 105-S4 unchanged; generated adapter has ONE common
catch (System.Exception) containment handler naming no fixture type),
build fixture/host/inspector once, inspect executed metadata/IL, then
run one synchronous mixed call per fresh process against that SAME build:
  - registered seed 7: ordinary success (payload 22, outcome 0);
  - registered seed -2147483648: payload -2147483647 as successful data
    at both boundaries with outcome 0 (success path preserved);
  - registered seed 29 TARGET A: fixture body actually entered through
    reverse P/Invoke throws System.FormatException
    (controlled-unified-fault-step58-format); the common generated
    handler converts it on the managed side to outcome 1 with dummy
    payload 0 BEFORE returning through the C ABI; native stages 12/13
    propagate code 1 (no success stages 11/2/3); generated caller throws
    exactly one MixedFaultException after native return; would-be 88
    not delivered;
  - registered seed 30 TARGET B: same build/host/lib, fixture throws
    System.InvalidOperationException
    (controlled-unified-fault-step58-invalidoperation); the SAME common
    handler converts it identically; would-be 91 not delivered;
  - missing seed 7 control: outcome 2, distinct from outcome 1.
Pinned LLVM 14 absolute paths, recorded LD_LIBRARY_PATH.
Exit 0 iff all required outcomes match."""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step58"
LOGS = STEP + "/logs"
RUNS = STEP + "/runs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_unifiedfault_native.py"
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
CAPREPORT = BUILD + "/unifiedfault-capability.json"
MANAGED_OUT = BUILD + "/generated"
FIXTURE_DLL = BUILD + "/fixture-out/InteropProbe.dll"
GENERATED_DLL = BUILD + "/generated-out/UnifiedFaultGenerated.dll"
HOST_EXE = BUILD + "/host-out/UnifiedFaultHost"
HOST_DLL = BUILD + "/host-out/UnifiedFaultHost.dll"
INSPECTOR_EXE = BUILD + "/inspector-out/Step58Inspector"
LIB = BUILD + "/libunifiedfault.so"
RV1 = WT + "/.pdca/issue-104-105/rv1"
OUTCOME_SUCCESS = 0
OUTCOME_CALLBACK_FAULT = 1
OUTCOME_MISSING_CALLBACK = 2

def wrap32(x):
    return ((x + (1 << 31)) % (1 << 32)) - (1 << 31)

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
    fh.write("note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts (csharp, FTS-only, no usable production symbols); "
             "new isolated prototype C# is not in the production index, so prototype symbol facts are "
             "established semantically by the Step58Inspector (System.Reflection.Metadata + reflection IL "
             "tokens), not by text search alone\n")
    fh.write("note: Context7 /dotnet/runtime consulted before code for reverse P/Invoke / Marshal.GetFunctionPointerForDelegate with a blittable delegate carrying an out int payload parameter (separate outcome channel; Step 58 generated adapter has one common catch (System.Exception) containment handler naming no fixture type, converting both exercised fixture exceptions on the same build before any return through the C ABI); GCHandle.Alloc/Free rooting and GC.KeepAlive as in accepted Steps 40/47/49/52/57\n")

PINS = {
    "plan-step58-boundary.md": "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step57/observation-step57.md": "e761db691e00d55515c8d165bb5b03d3eaf9c7f377c019918c72a3218d83f60f",
    "step57/compiler/kolt_otherfault_native.py": "c3705060ab8f1d18b5019f8555b229abe8527cd2449b9d169633709bb3510ce2",
    "step57/fixture/SyncProbe.cs": "b324fca2c84beddf2da6610c0afdfcacff0e5013945b1c8199a86fd00c4224bb",
    "step57/host/Program.cs": "6e21f10fc551115f12ab41835fda5629b1c0f1e0b8514570319279a15f937fe6",
    "step57/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
    "step57/samples/otherfaultsync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
    "step56/observation-step56.md": "16bdea24dd1eb65132417637957b528ed88bb0de31b7b3adbf03fa291a649e2a",
    "step52/observation-step52.md": "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044",
    "step52/compiler/kolt_outcome_native.py": "ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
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
step58_sample = SAMPLES + "/unifiedfaultsync.kolt"
with open(os.path.join(LOGS, "step58-sample-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step58 sample identity recorded_utc={now()}\n")
    fh.write(f"samples/unifiedfaultsync.kolt sha256={sha(step58_sample)}\n")
    fh.write(f"step57/samples/otherfaultsync.kolt sha256={PINS['step57/samples/otherfaultsync.kolt']}\n")
    fh.write(f"step58 sample byte-identical to step57 otherfaultsync sample: {open(step58_sample,'rb').read() == open(RV1 + '/step57/samples/otherfaultsync.kolt','rb').read()}\n")
    fh.write("note: identity kernel 'return mid', adapter statement/regions/forwarding unchanged; Step 58 changes the fixture to throw both exercised types on one build and the generated adapter to one common catch (System.Exception) handler naming no fixture type\n")
    fh.write(f"contains_identity_return={'return mid' in open(step58_sample, encoding='utf-8').read()}\n")


def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                    "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)
    return rc


if dotnet_build(STEP + "/fixture/InteropProbe.csproj",
                BUILD + "/fixture-out", "build-fixture.log") != 0 \
        or not os.path.isfile(FIXTURE_DLL):
    failures.append("build-fixture")
if dotnet_build(STEP + "/inspector/Step58Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0 \
        or not os.path.isfile(INSPECTOR_EXE):
    failures.append("build-inspector")

descriptor = None
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(FIXTURE_DLL):
    rc, out, _ = run([INSPECTOR_EXE, FIXTURE_DLL, "metadata"],
                     "metadata-inspector-fixture.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=Adjust" not in out or "Method=Triple" not in out:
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
    ("rejected-triple", SAMPLES + "/rejected-triple.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "operation=SyncProbe.Triple", "reason=no-applicable-adapter"],
     ["unsupported syntax"]),
    ("r-stringtype", SAMPLES + "/r-stringtype.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=non-Int-type-not-native-eligible"], []),
    ("r-unannotated", SAMPLES + "/r-unannotated.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=missing-or-unknown-region-marking"], []),
    ("r-managed-adjust", SAMPLES + "/r-managed-adjust.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=managed-region-adapter-call-forbidden"], []),
    ("r-adjust-nested", SAMPLES + "/r-adjust-nested.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=adapter-route-shape-not-whole-val"], []),
    ("r-unknown-call", SAMPLES + "/r-unknown-call.kolt", DESCRIPTOR,
     ["unsupported"], []),
    ("r-await", SAMPLES + "/r-await.kolt", DESCRIPTOR,
     ["unsupported"], []),
    ("tampered-descriptor", SAMPLES + "/unifiedfaultsync.kolt",
     BUILD + "/metadata-descriptor-TAMPERED.json", ["unsupported"], []),
    ("no-descriptor", SAMPLES + "/unifiedfaultsync.kolt", None, ["unsupported"], []),
]
probe_records = []
for tag, src, meta, markers, forbids in probe_cases:
    out_ll = BUILD + f"/probe-{tag}.ll"
    probe_managed = BUILD + f"/probe-managed-{tag}"
    probe_cap = BUILD + f"/probe-{tag}-capability.json"
    for p in (out_ll, probe_cap):
        if os.path.isfile(p):
            os.remove(p)
    if os.path.isdir(probe_managed):
        shutil.rmtree(probe_managed)
    argv = ["python3", COMPILER, src, out_ll]
    if meta is not None:
        argv += ["--metadata", meta]
    argv += ["--capability-report", probe_cap, "--managed-out", probe_managed]
    rc, out, err = run(argv, f"compile-probe-{tag}.log", timeout=60)
    managed_exists = os.path.isfile(os.path.join(probe_managed, "ManagedCaller.cs"))
    markers_ok = all(m in err for m in markers) and all(m not in err for m in forbids)
    ok = (rc == 1 and markers_ok and not os.path.isfile(out_ll)
          and not os.path.isfile(probe_cap) and not managed_exists)
    probe_records.append((tag, rc, ok, os.path.isfile(out_ll), os.path.isfile(probe_cap), managed_exists))
    if not ok:
        failures.append(f"probe-{tag}")
with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step58 eligibility/binding probes recorded_utc={now()}\n")
    for tag, rc, ok, exists_after, cap_after, managed_after in probe_records:
        fh.write(f"{tag} exit={rc} ok={ok} output_exists_after={exists_after} capability_exists_after={cap_after} managed_exists_after={managed_after}\n")
    fh.write("note: rejected-triple is the main eligibility variant: same @native shape as the\n"
             "accepted sample but SyncProbe.Triple has no authorized adapter; it must reach\n"
             "ELIGIBILITY_REJECT (not parser failure) and leave no IR/capability/generated output.\n"
             "Other probes are expected-negative exit1. Eligibility (compile-time) is distinct\n"
             "from the executed missing-callback refusal (runtime), which the runs below prove.\n")


LL = BUILD + "/unifiedfault.ll"
OBJ = BUILD + "/unifiedfault.o"
rc, _, _ = run(["python3", COMPILER, SAMPLES + "/unifiedfaultsync.kolt", LL,
                "--metadata", DESCRIPTOR,
                "--capability-report", CAPREPORT,
                "--managed-out", MANAGED_OUT],
               "compile-unifiedfaultsync.log", timeout=120)
GEN_CS = MANAGED_OUT + "/ManagedCaller.cs"
GEN_CSPROJ = MANAGED_OUT + "/UnifiedFaultGenerated.csproj"
if rc != 0 or not os.path.isfile(LL) or not os.path.isfile(GEN_CS) \
        or not os.path.isfile(GEN_CSPROJ):
    failures.append("compile-unifiedfaultsync")
else:
    with open(os.path.join(LOGS, "generated-managed-source.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# generated managed caller/adapter from Kolt sample recorded_utc={now()}\n")
        fh.write(f"compiler={COMPILER} sha256={sha(COMPILER)}\n")
        fh.write(f"sample={SAMPLES + '/unifiedfaultsync.kolt'} sha256={sha(SAMPLES + '/unifiedfaultsync.kolt')}\n")
        fh.write(f"ManagedCaller.cs sha256={sha(GEN_CS)} size={os.path.getsize(GEN_CS)}\n")
        fh.write(f"UnifiedFaultGenerated.csproj sha256={sha(GEN_CSPROJ)} size={os.path.getsize(GEN_CSPROJ)}\n")
        fh.write("--- ManagedCaller.cs ---\n" + open(GEN_CS, encoding="utf-8").read())
        fh.write("--- UnifiedFaultGenerated.csproj ---\n" + open(GEN_CSPROJ, encoding="utf-8").read())
    for tag, argv, env in [
        ("opt-verify-unifiedfault.log",
         [OPT, "-disable-output", "-passes=verify", LL], ENV_LLVM),
        ("llc-unifiedfault.log",
         [LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-O0",
          LL, "-o", OBJ], ENV_LLVM),
        ("nm-unifiedfault.log", [LLVM_NM, OBJ], ENV_LLVM),
        ("objdump-unifiedfault.log", [LLVM_OBJDUMP, "-d", OBJ], ENV_LLVM),
        ("gcc-link-unifiedfault.log",
         [GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
          "-shared", "-fPIC", BRIDGE, OBJ, "-o", LIB], None),
        ("nm-lib-unifiedfault.log", [LLVM_NM, "-D", LIB], ENV_LLVM),
        ("objdump-lib-unifiedfault.log", [LLVM_OBJDUMP, "-d", LIB], ENV_LLVM),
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
        shutil.copyfile(LIB, BUILD + "/host-out/libunifiedfault.so")
        os.makedirs(BUILD + "/generated-out", exist_ok=True)
        shutil.copyfile(LIB, BUILD + "/generated-out/libunifiedfault.so")
        print(f"copied libunifiedfault.so to host-out/generated-out sha256={sha(LIB)}")

if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(GENERATED_DLL):
    rc, out, _ = run([INSPECTOR_EXE, GENERATED_DLL, "metadata"],
                     "metadata-inspector-generated.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=managedCaller" not in out or "Method=ContainedAdjust" not in out \
            or "MixedFaultException" not in out or "MixedMissingCallbackException" not in out \
            or "AbiOutcome" not in out or "PinvokeImpl" not in out:
        failures.append("inspect-generated-metadata")
    rc2, out2, _ = run([INSPECTOR_EXE, GENERATED_DLL, "il"],
                       "il-inspector-generated.log", timeout=120, env=ENV_DOTNET)
    if rc2 != 0 or "EntryPoint=kernel" not in out2 \
            or "CallConvCdecl" not in out2 \
            or "CallConvSuppressGCTransition" in out2 \
            or "Native_kernel" not in out2 \
            or "ContainedAdjust" not in out2:
        failures.append("inspect-generated-il")

if dotnet_build(STEP + "/host/UnifiedFaultHost.csproj",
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
    if rc2 != 0 or "UnifiedFaultGenerated.ManagedCaller.managedCaller" not in out2 \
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


def check_registered_handle_history(lines, problems, label):
    idxs = check_sequence(lines, [
        ("HANDLE_ACQUIRED ", "handle-acquired"),
        ("CALLBACK_REGISTERED ", "callback-registered"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
    ], problems, label)
    if all(i >= 0 for i in idxs):
        acq, reg, clr, rel = idxs
        link1 = [i for i, ln in enumerate(lines) if ln.startswith("LINK1_MANAGED_CALLER_ENTER ")]
        if link1 and not (acq < link1[0] and reg < link1[0]):
            problems.append(f"{label}: handle/callback not acquired before native call")
        link5 = [i for i, ln in enumerate(lines) if ln.startswith("LINK5_MANAGED_CALLER")]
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


def check_single_thread(lines, prefixes, problems, label):
    pidset, tidset = set(), set()
    for prefix in prefixes:
        for ln in lines:
            if ln.startswith(prefix):
                if fld(ln, "pid"):
                    pidset.add(fld(ln, "pid"))
                if fld(ln, "osTid"):
                    tidset.add(fld(ln, "osTid"))
    if len(pidset) != 1:
        problems.append(f"{label}: pid set={pidset}")
    if len(tidset) != 1:
        problems.append(f"{label}: osTid set={tidset} (chain must stay on one OS thread)")


def check_success_run(out, seed):
    problems = []
    lines = (out or "").splitlines()
    mid = wrap32(seed * 3 + 1)
    expected = mid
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
    check_sequence(lines, seq, problems, f"success-seed{seed}")
    check_absent(lines, ["FIXTURE_ADJUST_THROW ", "CALLBACK_ADAPTER_CATCH ",
                         "NATIVE_TRACE callId=1 stage=12 ", "NATIVE_TRACE callId=1 stage=13 ",
                         "NATIVE_TRACE callId=1 stage=14 ", "NATIVE_TRACE callId=1 stage=15 ",
                         "LINK5_MANAGED_CALLER_ERROR_RETURN ", "LINK5_MANAGED_CALLER_MISSING_RETURN ",
                         "CALLER_FAILURE_OBSERVED ", "MISSING_CALLBACK_OBSERVED ",
                         "CALLBACK_NOT_REGISTERED ", "HANDLE_NOT_ACQUIRED "],
                 problems, f"success-seed{seed}")
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append(f"success-seed{seed}: CHECK_FAIL/Unhandled marker present")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    checks = [
        (val("FIXTURE_ADJUST_RETURN ", "result"), str(mid), "fixture result (callback payload)"),
        (val("CALLBACK_ADAPTER_RETURN ", "outcome"), "0", "adapter outcome success"),
        (val("CALLBACK_ADAPTER_RETURN ", "payload"), str(mid), "adapter payload"),
        (val("NATIVE_TRACE callId=1 stage=11 ", "value"), str(mid), "transition-ok payload (callback->native boundary)"),
        (val("NATIVE_TRACE callId=1 stage=2 ", "value"), str(mid), "continuation value"),
        (val("NATIVE_TRACE callId=1 stage=3 ", "value"), str(expected), "kernel result"),
        (val("LINK5_MANAGED_CALLER_RETURN ", "outcome"), "0", "link5 outcome success"),
        (val("LINK5_MANAGED_CALLER_RETURN ", "payload"), str(expected), "link5 payload (native->caller boundary)"),
        (val("LINK5_MANAGED_CALLER_RETURN ", "result"), str(expected), "link5 result"),
        (val("LOADER_RETURN ", "outcome"), "0", "loader outcome"),
        (val("LOADER_RETURN ", "payload"), str(expected), "loader payload (receiver-observed)"),
        (val("LOADER_RETURN ", "result"), str(expected), "loader result"),
        (val("CALLBACK_ADAPTER_ENTER ", "arg"), str(seed), "adapter arg"),
        (val("FIXTURE_ADJUST_ENTER ", "arg"), str(seed), "fixture arg"),
        (val("LOADER_ENTER ", "mode"), "registered", "loader mode"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"success-seed{seed}: {lab}={got} expected={want}")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=OK "):
        problems.append(f"success-seed{seed}: RESULT not OK: {result_line[:160]}")
    for key, want in [("mode", "registered"), ("seed", str(seed)), ("outcome", "0"),
                      ("payload", str(expected)), ("result", str(expected)),
                      ("adapterInvocations", "1"), ("fixtureAdjustInvocations", "1"),
                      ("fixtureTripleInvocations", "0"), ("missingObservations", "0"),
                      ("faultObservations", "0"), ("traceCalls", "5"),
                      ("handleAcquired", "1"), ("handleReleased", "1"),
                      ("callbackCleared", "1"), ("failures", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"success-seed{seed}: RESULT {key}={fld(result_line, key)} expected={want}")
    check_registered_handle_history(lines, problems, f"success-seed{seed}")
    return problems

def check_fault_run(out, seed, exctype, message, wouldbe):
    problems = []
    label = f"fault{seed}"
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
    check_sequence(lines, seq, problems, label)
    check_absent(lines, ["FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
                         "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
                         "NATIVE_TRACE callId=1 stage=3 ", "NATIVE_TRACE callId=1 stage=14 ",
                         "NATIVE_TRACE callId=1 stage=15 ",
                         "LINK5_MANAGED_CALLER_RETURN ", "LINK5_MANAGED_CALLER_MISSING_RETURN ",
                         "LOADER_RETURN ", "MISSING_CALLBACK_OBSERVED ", "CALLBACK_NOT_REGISTERED "],
                 problems, label)
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append(f"{label}: CHECK_FAIL/Unhandled marker present")
    other_type = "System.InvalidOperationException" if seed == 29 else "System.FormatException"
    other_msg = "controlled-unified-fault-step58-invalidoperation" if seed == 29 else "controlled-unified-fault-step58-format"
    if other_type in (out or "") or other_msg in (out or ""):
        problems.append(f"{label}: the OTHER fixture exception type/message present in this target run (not the same unified build entry)")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    checks = [
        (val("NATIVE_TRACE callId=1 stage=1 ", "value"), str(seed), "kernel-enter value"),
        (val("NATIVE_TRACE callId=1 stage=10 ", "value"), str(seed), "transition-enter value"),
        (val("CALLBACK_ADAPTER_ENTER ", "invocation"), "1", "adapter invocation"),
        (val("CALLBACK_ADAPTER_ENTER ", "arg"), str(seed), "adapter arg"),
        (val("FIXTURE_ADJUST_ENTER ", "invocation"), "1", "fixture invocation"),
        (val("FIXTURE_ADJUST_ENTER ", "arg"), str(seed), "fixture arg"),
        (val("FIXTURE_ADJUST_THROW ", "invocation"), "1", "throw invocation"),
        (val("FIXTURE_ADJUST_THROW ", "arg"), str(seed), "throw arg"),
        (val("FIXTURE_ADJUST_THROW ", "exceptionMessage"), message, "throw message"),
        (val("FIXTURE_ADJUST_THROW ", "exceptionType"), exctype, "throw exceptionType"),
        (val("CALLBACK_ADAPTER_CATCH ", "invocation"), "1", "catch invocation"),
        (val("CALLBACK_ADAPTER_CATCH ", "arg"), str(seed), "catch arg"),
        (val("CALLBACK_ADAPTER_CATCH ", "exceptionMessage"), message, "catch message"),
        (val("CALLBACK_ADAPTER_CATCH ", "exceptionType"), exctype, "catch exceptionType (= thrown type, same call)"),
        (val("CALLBACK_ADAPTER_CATCH ", "outcome"), "1", "catch outcome fault (separate channel)"),
        (val("CALLBACK_ADAPTER_CATCH ", "payload"), "0", "catch dummy payload"),
        (val("NATIVE_TRACE callId=1 stage=12 ", "value"), "0", "stub fault dummy payload"),
        (val("NATIVE_TRACE callId=1 stage=13 ", "value"), "0", "kernel fault dummy payload"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "outcome"), "1", "link5 outcome fault"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "payload"), "0", "link5 dummy payload"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "nativeReturned"), "true", "nativeReturned"),
        (val("CALLER_FAILURE_OBSERVED ", "count"), "1", "caller failure count"),
        (val("CALLER_FAILURE_OBSERVED ", "exceptionType"), "UnifiedFaultGenerated.MixedFaultException", "caller exception type"),
        (val("CALLER_FAILURE_OBSERVED ", "outcome"), "1", "caller outcome"),
        (val("CALLER_FAILURE_OBSERVED ", "code"), "1", "caller code"),
        (val("CALLER_FAILURE_OBSERVED ", "afterNativeReturn"), "true", "caller afterNativeReturn"),
        (val("LOADER_FAULT_RETURN ", "seed"), str(seed), "loader seed"),
        (val("LOADER_FAULT_RETURN ", "outcome"), "1", "loader outcome"),
        (val("LOADER_FAULT_RETURN ", "successResultWouldBe"), str(wouldbe), "would-be success result"),
        (val("LOADER_FAULT_RETURN ", "notDelivered"), "true", "notDelivered"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"{label}: {lab}={got} expected={want}")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=FAULT_CONTAINED "):
        problems.append(f"{label}: RESULT not FAULT_CONTAINED: {result_line[:200]}")
    for key, want in [("seed", str(seed)), ("outcome", "1"), ("payload", "0"), ("result", "0"), ("successResultWouldBe", str(wouldbe)),
                      ("adapterInvocations", "1"), ("fixtureAdjustInvocations", "1"),
                      ("fixtureTripleInvocations", "0"), ("missingObservations", "0"),
                      ("faultObservations", "1"), ("traceCalls", "4"),
                      ("handleAcquired", "1"), ("handleReleased", "1"),
                      ("callbackCleared", "1"), ("failures", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"{label}: RESULT {key}={fld(result_line, key)} expected={want}")
    check_single_thread(lines, [p for p, _l in seq], problems, label)
    check_registered_handle_history(lines, problems, label)
    return problems

def check_missing_run(out, seed):
    problems = []
    lines = (out or "").splitlines()
    would_be = wrap32(seed * 3 + 1)
    label = f"missing-seed{seed}"
    seq = [
        ("BRIDGE_BEGIN_CALL ", "bridge-begin"),
        ("CALLBACK_NOT_REGISTERED ", "callback-not-registered"),
        ("LOADER_ENTER ", "loader-enter"),
        ("LINK1_MANAGED_CALLER_ENTER ", "link1"),
        ("NATIVE_TRACE callId=1 stage=1 ", "kernel-enter"),
        ("NATIVE_TRACE callId=1 stage=10 ", "transition-enter"),
        ("NATIVE_TRACE callId=1 stage=14 ", "stub-missing-detected"),
        ("NATIVE_TRACE callId=1 stage=15 ", "kernel-missing-return"),
        ("LINK5_MANAGED_CALLER_MISSING_RETURN ", "link5-missing-return"),
        ("MISSING_CALLBACK_OBSERVED ", "missing-observed"),
        ("LOADER_MISSING_RETURN ", "loader-missing-return"),
        ("HANDLE_NOT_ACQUIRED ", "handle-not-acquired"),
        ("BRIDGE_END_CALL ", "bridge-end"),
        ("RESULT=", "result"),
    ]
    check_sequence(lines, seq, problems, label)
    check_absent(lines, ["HANDLE_ACQUIRED ", "CALLBACK_REGISTERED ", "CALLBACK_CLEARED ",
                         "HANDLE_RELEASED ", "CALLBACK_ADAPTER_ENTER ", "CALLBACK_ADAPTER_RETURN ",
                         "CALLBACK_ADAPTER_CATCH ", "FIXTURE_ADJUST_ENTER ", "FIXTURE_ADJUST_RETURN ",
                         "FIXTURE_ADJUST_THROW ", "FIXTURE_TRIPLE_ENTER ",
                         "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=12 ",
                         "NATIVE_TRACE callId=1 stage=13 ", "NATIVE_TRACE callId=1 stage=2 ",
                         "NATIVE_TRACE callId=1 stage=3 ",
                         "LINK5_MANAGED_CALLER_RETURN ", "LINK5_MANAGED_CALLER_ERROR_RETURN ",
                         "LOADER_RETURN ", "LOADER_FAULT_RETURN ", "CALLER_FAILURE_OBSERVED "],
                 problems, label)
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append(f"{label}: CHECK_FAIL/Unhandled marker present")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    checks = [
        (val("CALLBACK_NOT_REGISTERED ", "callId"), "1", "not-registered callId"),
        (val("CALLBACK_NOT_REGISTERED ", "seed"), str(seed), "not-registered seed"),
        (val("CALLBACK_NOT_REGISTERED ", "registration"), "absent", "registration absent"),
        (val("CALLBACK_NOT_REGISTERED ", "setterCalled"), "false", "setterCalled"),
        (val("CALLBACK_NOT_REGISTERED ", "handleAcquired"), "0", "not-registered handleAcquired"),
        (val("LOADER_ENTER ", "mode"), "missing", "loader mode"),
        (val("LINK1_MANAGED_CALLER_ENTER ", "seed"), str(seed), "link1 seed"),
        (val("NATIVE_TRACE callId=1 stage=1 ", "value"), str(seed), "kernel-enter value"),
        (val("NATIVE_TRACE callId=1 stage=10 ", "value"), str(seed), "transition-enter value"),
        (val("NATIVE_TRACE callId=1 stage=14 ", "value"), str(seed), "stub missing value=arg"),
        (val("NATIVE_TRACE callId=1 stage=14 ", "stageName"), "transition-missing-callback-detected", "stage14 name"),
        (val("NATIVE_TRACE callId=1 stage=15 ", "value"), "0", "kernel missing dummy payload"),
        (val("NATIVE_TRACE callId=1 stage=15 ", "stageName"), "kernel-missing-callback-return", "stage15 name"),
        (val("LINK5_MANAGED_CALLER_MISSING_RETURN ", "outcome"), "2", "link5 outcome missing"),
        (val("LINK5_MANAGED_CALLER_MISSING_RETURN ", "code"), "2", "link5 code missing"),
        (val("LINK5_MANAGED_CALLER_MISSING_RETURN ", "payload"), "0", "link5 dummy payload"),
        (val("LINK5_MANAGED_CALLER_MISSING_RETURN ", "nativeReturned"), "true", "nativeReturned"),
        (val("LINK5_MANAGED_CALLER_MISSING_RETURN ", "seed"), str(seed), "link5 seed"),
        (val("MISSING_CALLBACK_OBSERVED ", "count"), "1", "missing observed count"),
        (val("MISSING_CALLBACK_OBSERVED ", "exceptionType"), "UnifiedFaultGenerated.MixedMissingCallbackException", "missing exception type"),
        (val("MISSING_CALLBACK_OBSERVED ", "outcome"), "2", "missing outcome"),
        (val("MISSING_CALLBACK_OBSERVED ", "code"), "2", "missing code"),
        (val("MISSING_CALLBACK_OBSERVED ", "payload"), "0", "missing dummy payload"),
        (val("MISSING_CALLBACK_OBSERVED ", "afterNativeReturn"), "true", "afterNativeReturn"),
        (val("LOADER_MISSING_RETURN ", "outcome"), "2", "loader outcome"),
        (val("LOADER_MISSING_RETURN ", "successResultWouldBe"), str(would_be), "would-be success result"),
        (val("LOADER_MISSING_RETURN ", "notDelivered"), "true", "notDelivered"),
        (val("HANDLE_NOT_ACQUIRED ", "count"), "0", "handle-not-acquired count"),
        (val("HANDLE_NOT_ACQUIRED ", "handleAcquired"), "0", "handleAcquired"),
        (val("HANDLE_NOT_ACQUIRED ", "handleReleased"), "0", "handleReleased"),
        (val("HANDLE_NOT_ACQUIRED ", "beforeExit"), "true", "beforeExit"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"{label}: {lab}={got} expected={want}")
    check_single_thread(lines, [p for p, _l in seq], problems, label)
    for ln in lines:
        if "callId=" in ln and not ln.startswith("BRIDGE_END_CALL "):
            if fld(ln, "callId") != "1":
                problems.append(f"{label}: callId mismatch in {ln[:120]}")
    if len([ln for ln in lines if ln.startswith("MISSING_CALLBACK_OBSERVED ")]) != 1:
        problems.append(f"{label}: exactly one MISSING_CALLBACK_OBSERVED required")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=MISSING_CALLBACK_REFUSED "):
        problems.append(f"{label}: RESULT not MISSING_CALLBACK_REFUSED: {result_line[:200]}")
    for key, want in [("mode", "missing"), ("seed", str(seed)),
                      ("outcome", "2"), ("payload", "0"), ("result", "0"), ("successResultWouldBe", str(would_be)),
                      ("adapterInvocations", "0"), ("fixtureAdjustInvocations", "0"),
                      ("fixtureTripleInvocations", "0"), ("missingObservations", "1"),
                      ("faultObservations", "0"), ("traceCalls", "4"),
                      ("handleAcquired", "0"), ("handleReleased", "0"),
                      ("callbackCleared", "0"), ("failures", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"{label}: RESULT {key}={fld(result_line, key)} expected={want}")
    return problems

summary = []
if os.path.isfile(HOST_EXE) and os.path.isfile(LIB):
    # ordinary success control: seed 7 -> fixture 22 -> identity kernel -> 22
    rc, out, err = run([HOST_EXE, "registered", "7"], "run-registered-seed7.log",
                       timeout=60, env=ENV_HOST, subsir=RUNS,
                       extra="step58 registered ordinary success control: one synchronous call seed=7 -> fixture Adjust=22 (outcome 0, payload 22) -> identity kernel returns 22 -> generated caller outcome 0 payload 22; rooted callback handle acquired before and released once after")
    problems = check_success_run(out, 7)
    result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
    ok = (rc == 0 and result_line.startswith("RESULT=OK ") and err == "" and not problems)
    summary.append(("registered-seed7", rc, result_line, ok))
    if not ok:
        failures.append("run-run-registered-seed7.log")
        for p in problems[:10]:
            print(f"  success problem: {p}")

    # extreme payload -2147483647 (former fault sentinel) as successful data:
    # seed -2147483648 -> fixture wraps to -2147483647 -> both boundaries deliver it with outcome 0
    rc, out, err = run([HOST_EXE, "registered", "-2147483648"], "run-registered-seed-2147483648-extreme.log",
                       timeout=60, env=ENV_HOST, subsir=RUNS,
                       extra="step58 extreme payload -2147483647 at BOTH boundaries: seed=-2147483648 -> fixture Adjust wraps (seed*3+1 mod 2^32) to payload=-2147483647 -> CALLBACK_ADAPTER_RETURN outcome=0 payload=-2147483647 -> stub stage11 value=-2147483647 -> kernel stage2/3 -> LINK5 outcome=0 payload=-2147483647 -> LOADER_RETURN payload=-2147483647; the former fault sentinel value passes as ordinary successful data, proving no payload-value comparison")
    problems = check_success_run(out, -2147483648)
    result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
    ok = (rc == 0 and result_line.startswith("RESULT=OK ") and err == "" and not problems)
    summary.append(("registered-seed-2147483648-extreme", rc, result_line, ok))
    if not ok:
        failures.append("run-run-registered-seed-2147483648-extreme.log")
        for p in problems[:10]:
            print(f"  extreme-2147483647 problem: {p}")

    for seed, exctype, message, wouldbe, logname, tag in [
        (29, "System.FormatException", "controlled-unified-fault-step58-format", 88,
         "run-registered-seed29-unified-fault-format.log", "registered-seed29-unified-fault-format"),
        (30, "System.InvalidOperationException", "controlled-unified-fault-step58-invalidoperation", 91,
         "run-registered-seed30-unified-fault-invalidoperation.log", "registered-seed30-unified-fault-invalidoperation"),
    ]:
        rc, out, err = run([HOST_EXE, "registered", str(seed)], logname,
                           timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"step58 unified containment TARGET on the SAME single build as the other fault seed: seed={seed} -> fixture throws {exctype} {message} -> the one generated adapter common handler catch (System.Exception) converts it (managed side only, before returning through the C ABI, no fixture type-name matching) to outcome=1 payload dummy 0 -> stub stage12/kernel stage13 propagate code 1 without success continuation -> exactly one UnifiedFaultGenerated.MixedFaultException after native return; would-be {wouldbe} not delivered; no unwinding through C ABI")
        problems = check_fault_run(out, seed, exctype, message, wouldbe)
        result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
        ok = (rc == 0 and result_line.startswith("RESULT=FAULT_CONTAINED ") and err == "" and not problems)
        summary.append((tag, rc, result_line, ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:12]:
                print(f"  fault{seed} problem: {p}")

    for seed, logname, note in [
        (7, "run-missing-seed7.log", "would-be success 22 not delivered; outcome 2 (missing) is distinct from outcome 1 (unified-fault) on the same separate channel"),
    ]:
        would_be = wrap32(seed * 3 + 1)
        rc, out, err = run([HOST_EXE, "missing", str(seed)], logname,
                           timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"step58 missing-callback control on same outcome protocol: NO delegate/GCHandle/setter in host (fresh process, stub global null); generated caller still invoked -> LINK1/stage1/stage10 -> generated stub detects null BEFORE any call (stage14) and returns outcome=2 payload dummy 0 -> kernel stage15 stores code 2 -> generated caller LINK5 missing (outcome=2) + exactly one UnifiedFaultGenerated.MixedMissingCallbackException -> host observes once; no adapter/fixture body execution, no handle acquired or released; {note}")
        problems = check_missing_run(out, seed)
        result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
        ok = (rc == 0 and result_line.startswith("RESULT=MISSING_CALLBACK_REFUSED ") and err == "" and not problems)
        summary.append((f"missing-seed{seed}", rc, result_line, ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:12]:
                print(f"  missing problem seed{seed}: {p}")

    for argv, logname, label in [
        ([HOST_EXE], "run-usage-noargs.log", "no-args"),
        ([HOST_EXE, "registered"], "run-usage-noseed.log", "no-seed"),
        ([HOST_EXE, "bogusmode", "5"], "run-usage-badmode.log", "bad-mode"),
        ([HOST_EXE, "missing", "notanint"], "run-usage-badseed.log", "bad-seed"),
    ]:
        rc, out, err = run(argv, logname, timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"expected-negative usage ({label}): declared exit=2")
        okk = (rc == 2 and "usage:" in err)
        summary.append((f"usage-{label}", rc, f"exit={rc} expected=2", okk))
        if not okk:
            failures.append(f"run-{logname}")

with open(os.path.join(LOGS, "unifiedfault-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step58 outcome/registered/fault summary recorded_utc={now()}\n")
    for name, rc, rl, ok in summary:
        fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
    fh.write(f"libunifiedfault_sha256={sha(LIB) if os.path.isfile(LIB) else 'MISSING'}\n")
    fh.write(f"host_exe_sha256={sha(HOST_EXE) if os.path.isfile(HOST_EXE) else 'MISSING'}\n")
    fh.write("same_build_single_compile=true fault_seeds=29(System.FormatException),30(System.InvalidOperationException) common_handler=catch(System.Exception)\n")
    fh.write(f"unifiedfault_o_sha256={sha(OBJ) if os.path.isfile(OBJ) else 'MISSING'}\n")
    fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
    fh.write(f"compiler_sha256={sha(COMPILER)}\n")
    fh.write(f"sample_sha256={sha(SAMPLES + '/unifiedfaultsync.kolt')}\n")
    fh.write(f"host_sha256={sha(STEP + '/host/Program.cs')}\n")
    fh.write(f"host_dll_sha256={sha(HOST_DLL) if os.path.isfile(HOST_DLL) else 'MISSING'}\n")
    fh.write(f"generated_cs_sha256={sha(GEN_CS) if os.path.isfile(GEN_CS) else 'MISSING'}\n")
    fh.write(f"generated_csproj_sha256={sha(GEN_CSPROJ) if os.path.isfile(GEN_CSPROJ) else 'MISSING'}\n")
    fh.write(f"generated_dll_sha256={sha(GENERATED_DLL) if os.path.isfile(GENERATED_DLL) else 'MISSING'}\n")
    fh.write(f"fixture_sha256={sha(STEP + '/fixture/SyncProbe.cs')}\n")
    fh.write(f"unifiedfault_ll_sha256={sha(LL) if os.path.isfile(LL) else 'MISSING'}\n")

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
