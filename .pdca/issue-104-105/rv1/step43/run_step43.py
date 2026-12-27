#!/usr/bin/env python3
"""Step 43 build+run driver. Same Kolt-generated chain as accepted
Step 40 (compiler successor kolt_callback_native.py: generated stub
stamps the attempt immediately before the reverse callback; generated
managed caller quiet) executed in paired trapped series: 5 reps x
{control,forced} x 1000ms phases with 32 worker threads (seed 7,
expected 49), dotnet-trace
EventPipe (GC + GC-Probe-Clock), anchors/clocks calibration as in
Step 42. Records argv/env/exit per action in logs/ (and per-run
run.log/decode.log). Pinned LLVM14 absolute paths + recorded
LD_LIBRARY_PATH. No provisioning/downloads/sudo/network."""
import datetime, hashlib, json, os, re, shutil, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step43"
LOGS = STEP + "/logs"; BUILD = STEP + "/build"; RUNS = STEP + "/runs"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_callback_native.py"
BRIDGE = STEP + "/bridge/bridge.c"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"; LLC = LLVM_BIN + "/llc"
LLVM_NM = LLVM_BIN + "/llvm-nm"; LLVM_OBJDUMP = LLVM_BIN + "/llvm-objdump"
GCC = "/usr/bin/gcc"
DOTNET = HOME + "/.dotnet/dotnet"
TRACE = HOME + "/.dotnet/tools/dotnet-trace"
LD_PATH = LLVM14 + "/usr/lib/llvm-14/lib:" + LLVM14 + "/usr/lib/x86_64-linux-gnu"
DESCRIPTOR = BUILD + "/metadata-descriptor.json"
CAPREPORT = BUILD + "/mixedsync-capability.json"
MANAGED_OUT = BUILD + "/generated"
FIXTURE_DLL = BUILD + "/fixture-out/InteropProbe.dll"
GENERATED_DLL = BUILD + "/generated-out/MixedGenerated.dll"
HOST_DLL = BUILD + "/host-out/CallbackHost.dll"
INSPECTOR_EXE = BUILD + "/inspector-out/Step43Inspector"
LIB = BUILD + "/libcallbacksync.so"
RV1 = WT + "/.pdca/issue-104-105/rv1"
PHASE_MS = 1000

os.makedirs(LOGS, exist_ok=True); os.makedirs(BUILD, exist_ok=True); os.makedirs(RUNS, exist_ok=True)
ENV_LLVM = dict(os.environ); ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ); ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"; ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_HOST = dict(ENV_DOTNET); ENV_HOST["DOTNET_TieredCompilation"] = "0"; ENV_HOST["LD_LIBRARY_PATH"] = BUILD

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def run(argv, logpath, cwd=WT, timeout=600, env=None, extra=""):
    start = now()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except FileNotFoundError as e:
        rc, out, err = 127, "", f"FileNotFoundError: {e}\n"
    except subprocess.TimeoutExpired as e:
        eout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        eerr = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        rc, out, err = 124, eout, eerr + "\nTIMEOUT\n"
    end = now()
    with open(logpath, "w", encoding="utf-8") as fh:
        fh.write(f"# run {os.path.basename(logpath)}\nrecorded_utc_start={start}\nrecorded_utc_end={end}\n")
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
        fh.write(f"exit={rc}\n")
    print(f"{os.path.basename(logpath)}: exit={rc}")
    return rc, out, err

def L(name): return os.path.join(LOGS, name)
failures = []

for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-python-version.log", ["python3", "--version"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-dotnet-info.log", [DOTNET, "--info"], ENV_DOTNET),
    ("env-gcc-version.log", [GCC, "--version"], None),
    ("env-trace-version.log", [TRACE, "--version"], ENV_DOTNET),
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-cpu.log", ["bash", "-c", "grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"], None),
]:
    rc, _, _ = run(argv, L(name), env=env)
    if rc != 0: failures.append(name)

with open(L("env-tool-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_BIN + "/llvm-config"),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP), ("gcc", GCC),
                     ("dotnet", DOTNET), ("dotnet-trace", TRACE)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH={LD_PATH}\n")
    fh.write("note: pinned user-local LLVM 14; extracted opt/llc need LD_LIBRARY_PATH above; own binaries carry rpath where applicable\n")
    fh.write(f"code-graph-mcp CLI on PATH: {shutil.which('code-graph-mcp')}\n")
    fh.write("note: codegraph CLI absent (recorded in Step 40/41/42 env logs too); no production C# touched; "
             "prototype C# facts established semantically by the Step43Inspector (verbatim Step 40 inspector) "
             "plus compiler/IL reading\n")

PINS = [
    "step40/observation-step40.md", "step40/compiler/kolt_mixed_native2.py",
    "step40/samples/mixedsync.kolt", "step41/observation-step41.md",
    "step42/observation-step42.md", "plan-step43-boundary.md",
    "check-receipt-step1-ready.md", "scout-issue-104.md", "scout-issue-105.md",
]
with open(L("prior-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# prior accepted artifact identities recorded_utc={now()} (record-only; "
             "git-cleanliness vs HEAD e1cf6e62 is asserted by compat in verify43.py)\n")
    for rel in PINS:
        p = os.path.join(RV1, rel)
        fh.write(f"{rel} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")

def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir, "--nologo", "-v", "q"],
                   L(logname), timeout=600, env=ENV_DOTNET)
    return rc

if dotnet_build(STEP + "/fixture/InteropProbe.csproj", BUILD + "/fixture-out", "build-fixture.log") != 0 \
        or not os.path.isfile(FIXTURE_DLL):
    failures.append("build-fixture")
if dotnet_build(STEP + "/inspector/Step43Inspector.csproj", BUILD + "/inspector-out", "build-inspector.log") != 0 \
        or not os.path.isfile(INSPECTOR_EXE):
    failures.append("build-inspector")

descriptor = None
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(FIXTURE_DLL):
    rc, out, _ = run([INSPECTOR_EXE, FIXTURE_DLL, "metadata"], L("metadata-inspector-fixture.log"), timeout=120, env=ENV_DOTNET)
    if rc != 0: failures.append("inspect-fixture")
    blob_m = re.search(r"Method=\S*Adjust\b[^\n]*SignatureBlobHex=([0-9A-Fa-f]+)", out or "")
    params_m = re.search(r"Method=Adjust\b[^\n]*ParamCount=(\d+)", out or "")
    blob = blob_m.group(1).lower() if blob_m else None
    descriptor = {"assemblyName": "InteropProbe", "type": "InteropProbe.SyncProbe", "method": "Adjust",
                  "isStatic": True, "genericParameterCount": 0,
                  "parameterCount": int(params_m.group(1)) if params_m else None, "signatureBlobHex": blob}
    with open(DESCRIPTOR, "w", encoding="utf-8") as fh:
        json.dump(descriptor, fh, indent=2, sort_keys=True); fh.write("\n")
    tampered = dict(descriptor)
    if blob: tampered["signatureBlobHex"] = blob[:-2] + "09"
    with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
        json.dump(tampered, fh, indent=2, sort_keys=True); fh.write("\n")
    print(f"metadata-descriptor.json blob={blob} params={descriptor['parameterCount']}")
    if blob != "00010808" or descriptor["parameterCount"] != 1:
        failures.append("fixture-Adjust-binding-mismatch")
else:
    failures.append("inspect-inputs-missing")

probe_cases = [
    ("u-await", SAMPLES + "/u-await.kolt", DESCRIPTOR),
    ("u-unknown-managed", SAMPLES + "/u-unknown-managed.kolt", DESCRIPTOR),
    ("u-no-import", SAMPLES + "/u-no-import.kolt", DESCRIPTOR),
    ("u-unannotated", SAMPLES + "/u-unannotated.kolt", DESCRIPTOR),
    ("u-managed-adjust", SAMPLES + "/u-managed-adjust.kolt", DESCRIPTOR),
    ("u-managed-nontail", SAMPLES + "/u-managed-nontail.kolt", DESCRIPTOR),
    ("tampered-descriptor", SAMPLES + "/mixedsync.kolt", BUILD + "/metadata-descriptor-TAMPERED.json"),
    ("no-descriptor", SAMPLES + "/mixedsync.kolt", None),
]
probe_records = []
for tag, src, meta in probe_cases:
    out_ll = BUILD + f"/probe-{tag}.ll"; probe_managed = BUILD + f"/probe-managed-{tag}"
    if os.path.isfile(out_ll): os.remove(out_ll)
    if os.path.isdir(probe_managed): shutil.rmtree(probe_managed)
    argv = ["python3", COMPILER, src, out_ll]
    if meta is not None: argv += ["--metadata", meta]
    argv += ["--managed-out", probe_managed]
    rc, out, err = run(argv, L(f"compile-probe-{tag}.log"), timeout=60)
    managed_exists = os.path.isfile(os.path.join(probe_managed, "ManagedCaller.cs"))
    ok = (rc == 1 and "unsupported" in err and not os.path.isfile(out_ll) and not managed_exists)
    probe_records.append((tag, rc, ok, os.path.isfile(out_ll), managed_exists))
    if not ok: failures.append(f"probe-{tag}")
with open(L("unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step43 binding/region probes recorded_utc={now()}\n")
    for tag, rc, ok, e1, e2 in probe_records:
        fh.write(f"{tag} exit={rc} ok={ok} output_exists_after={e1} managed_exists_after={e2}\n")
    fh.write("note: expected-negative: required refusal is exit1+diagnostic+no IR and no generated managed source\n")

LL = BUILD + "/mixedsync.ll"; OBJ = BUILD + "/mixedsync.o"
rc, _, _ = run(["python3", COMPILER, SAMPLES + "/mixedsync.kolt", LL, "--metadata", DESCRIPTOR,
                "--capability-report", CAPREPORT, "--managed-out", MANAGED_OUT],
               L("compile-mixedsync.log"), timeout=120)
GEN_CS = MANAGED_OUT + "/ManagedCaller.cs"; GEN_CSPROJ = MANAGED_OUT + "/MixedGenerated.csproj"
if rc != 0 or not os.path.isfile(LL) or not os.path.isfile(GEN_CS) or not os.path.isfile(GEN_CSPROJ):
    failures.append("compile-mixedsync")
else:
    with open(L("generated-managed-source.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# generated managed caller from Kolt sample recorded_utc={now()}\n")
        fh.write(f"compiler={COMPILER} sha256={sha(COMPILER)}\n")
        fh.write(f"sample={SAMPLES + '/mixedsync.kolt'} sha256={sha(SAMPLES + '/mixedsync.kolt')}\n")
        fh.write(f"ManagedCaller.cs sha256={sha(GEN_CS)} size={os.path.getsize(GEN_CS)}\n")
        fh.write("--- ManagedCaller.cs ---\n" + open(GEN_CS, encoding="utf-8").read())
    for tag, argv, env in [
        ("opt-verify-mixedsync.log", [OPT, "-disable-output", "-passes=verify", LL], ENV_LLVM),
        ("llc-mixedsync.log", [LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-O0", LL, "-o", OBJ], ENV_LLVM),
        ("nm-mixedsync.log", [LLVM_NM, OBJ], ENV_LLVM),
        ("objdump-mixedsync.log", [LLVM_OBJDUMP, "-d", OBJ], ENV_LLVM),
        ("gcc-link-mixedsync.log", [GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", "-pthread", BRIDGE, OBJ, "-o", LIB], None),
        ("nm-lib-mixedsync.log", [LLVM_NM, "-D", LIB], ENV_LLVM),
        ("objdump-lib-mixedsync.log", [LLVM_OBJDUMP, "-d", LIB], ENV_LLVM),
    ]:
        rc2, _, _ = run(argv, L(tag), timeout=300, env=env)
        if rc2 != 0 or (tag.startswith("llc") and not os.path.isfile(OBJ)) \
                or (tag.startswith("gcc") and not os.path.isfile(LIB)):
            failures.append(tag)
    if dotnet_build(GEN_CSPROJ, BUILD + "/generated-out", "build-generated.log") != 0 \
            or not os.path.isfile(GENERATED_DLL):
        failures.append("build-generated")
    if os.path.isfile(LIB):
        os.makedirs(BUILD + "/host-out", exist_ok=True); os.makedirs(BUILD + "/generated-out", exist_ok=True)
        shutil.copyfile(LIB, BUILD + "/host-out/libcallbacksync.so")
        shutil.copyfile(LIB, BUILD + "/generated-out/libcallbacksync.so")
        print(f"copied libcallbacksync.so sha256={sha(LIB)}")

if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(GENERATED_DLL):
    rc, out, _ = run([INSPECTOR_EXE, GENERATED_DLL, "metadata"], L("metadata-inspector-generated.log"), timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=managedCaller" not in out or "PinvokeImpl" not in out:
        failures.append("inspect-generated-metadata")
    rc2, out2, _ = run([INSPECTOR_EXE, GENERATED_DLL, "il"], L("il-inspector-generated.log"), timeout=120, env=ENV_DOTNET)
    if rc2 != 0 or "EntryPoint=kernel" not in out2 or "CallConvCdecl" not in out2 \
            or "CallConvSuppressGCTransition" in out2 or "Native_kernel" not in out2:
        failures.append("inspect-generated-il")

if dotnet_build(STEP + "/host/CallbackHost.csproj", BUILD + "/host-out", "build-host.log") != 0 \
        or not os.path.isfile(HOST_DLL):
    failures.append("build-host")
if os.path.isfile(LIB) and os.path.isfile(HOST_DLL):
    shutil.copyfile(LIB, BUILD + "/host-out/libcallbacksync.so")
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(HOST_DLL):
    rc, out, _ = run([INSPECTOR_EXE, HOST_DLL, "metadata"], L("metadata-inspector-host.log"), timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=Main" not in out:
        failures.append("inspect-host-metadata")
    rc2, out2, _ = run([INSPECTOR_EXE, HOST_DLL, "il"], L("il-inspector-host.log"), timeout=120, env=ENV_DOTNET)
    if rc2 != 0 or "MixedGenerated.ManagedCaller.managedCaller" not in out2 \
            or "Native_kernel" in out2 or "EntryPoint=kernel" in out2 \
            or "SyncProbe.Adjust" not in out2:
        failures.append("inspect-host-il")

if os.path.isfile(HOST_DLL):
    rc, out, _ = run(["dotnet", HOST_DLL, "verify"], L("host-verify.log"), timeout=120, env=ENV_HOST)
    if rc != 0 or "verify seed=7 result=49" not in out or "verify seed=1000 result=6007" not in out \
            or "stages=1,10,11,2,3,1,10,11,2,3" not in out:
        failures.append("host-verify")
    for i in (1, 2, 3):
        rc, _, _ = run(["dotnet", HOST_DLL, "stampcost"], L(f"stampcost-{i}.log"), timeout=600, env=ENV_HOST)
        if rc != 0: failures.append(f"stampcost-{i}")

# Traced paired series: 5 reps x {control,forced} x COUNT calls.
for rep in (1, 2, 3, 4, 5):
    for mode in ("control", "forced"):
        d = f"{RUNS}/r{rep}-{mode}"
        os.makedirs(d, exist_ok=True)
        argv = [TRACE, "collect", "--show-child-io", "--rundown", "false", "--providers",
                "Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4",
                "-o", d + "/raw.nettrace", "--", "dotnet", HOST_DLL, "run", mode, str(PHASE_MS), d]
        rc, out, _ = run(argv, d + "/run.log", timeout=900, env=ENV_HOST,
                         extra=f"step43 traced run rep={rep} mode={mode} phaseMs={PHASE_MS} workers=16 seed=7 expected_result=49")
        if rc != 0 or "summary mode=" not in out:
            failures.append(f"trace-r{rep}-{mode}")
        rc2, _, _ = run(["dotnet", HOST_DLL, "decode", d + "/raw.nettrace", d + "/events.csv"],
                        d + "/decode.log", timeout=600, env=ENV_HOST)
        if rc2 != 0: failures.append(f"decode-r{rep}-{mode}")

with open(L("artifact-manifest.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# artifact manifest recorded_utc={now()}\n")
    for root, dirs, files in os.walk(BUILD):
        dirs.sort()
        for fn in sorted(files):
            p = os.path.join(root, fn)
            if "/obj/" in p or "/bin/" in p: continue
            try:
                fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
            except OSError as e:
                fh.write(f"{os.path.relpath(p, STEP)} ERROR {e}\n")

print(f"FAILURES: {failures}")
sys.exit(1 if failures else 0)
