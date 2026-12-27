#!/usr/bin/env python3
"""Step 40 runner: compile the actual mixedsync.kolt sample with the
isolated synchronous compiler, link the generated LLVM object with the
logging bridge, build the fixture/host/inspector, and run ONE
synchronous managed->native->managed->native->managed call per host
process (seed 7 and seed 1000). Each run gets its own log under logs/
with argv/cwd/exit/stdout/stderr and UTC start/end; pinned user-local
LLVM 14 by absolute path with the recorded LD_LIBRARY_PATH. Exit 0 iff
all required runs behave as recorded. Expected-negative runs (usage,
rejected sources) are recorded with their declared exit codes."""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_mixed_native.py"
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
CAPREPORT = BUILD + "/mixedsync-capability.json"
FIXTURE_DLL = BUILD + "/fixture-out/InteropProbe.dll"
HOST_EXE = BUILD + "/host-out/MixedHost"
INSPECTOR_EXE = BUILD + "/inspector-out/Step40Inspector"
LIB = BUILD + "/libmixedsync.so"
RV1 = WT + "/.pdca/issue-104-105/rv1"

os.makedirs(LOGS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_LLVM = dict(os.environ)
ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
# Host runs: the DllImport library name libmixedsync.so must resolve;
# BUILD (holding the library) and the host output copy are put on the
# loader path in addition to the LLVM path.
ENV_HOST = dict(ENV_DOTNET)
ENV_HOST["LD_LIBRARY_PATH"] = BUILD + ":" + BUILD + "/host-out:" + LD_PATH


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(argv, logname, cwd=WT, timeout=180, env=None, extra=""):
    log = os.path.join(LOGS, logname)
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

# --- environment inventory ---
for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-git-status.log", ["git", "status", "--porcelain", "--untracked-files=all"], None),
    ("env-python-version.log", ["python3", "--version"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-llvm-config-version.log", [LLVM_BIN + "/llvm-config", "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

# --- tool identity (pinned user-local LLVM 14 absolute paths) ---
with open(os.path.join(LOGS, "env-tool-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_BIN + "/llvm-config"),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH={LD_PATH}\n")
    fh.write("note: pinned user-local LLVM 14; extracted tools need LD_LIBRARY_PATH above; own binaries carry rpath where applicable\n")
    fh.write(f"code-graph-mcp CLI on PATH: {shutil.which('code-graph-mcp')}\n")
    fh.write("note: no production C# is touched by step40; C# symbol facts for the prototype are established "
             "semantically by the Step40Inspector (System.Reflection.Metadata + reflection IL tokens), "
             "not by text search alone\n")

STEP39_PINS = {
    "step39/observation-step39.md": "e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0",
    "step39/compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    "step39/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    "step39/host/Program.cs": "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
    "step39/build/librepeat.so": "b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987",
    "step39/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
    "step38/observation-step38.md": "bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18",
    "plan-step40-boundary.md": "a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
with open(os.path.join(LOGS, "step39-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# accepted-artifact pins recorded_utc={now()}\n")
    for rel, want in STEP39_PINS.items():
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
if dotnet_build(STEP + "/inspector-il/Step40Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0 \
        or not os.path.isfile(INSPECTOR_EXE):
    failures.append("build-inspector")
if dotnet_build(STEP + "/host/MixedHost.csproj",
                BUILD + "/host-out", "build-host.log") != 0 \
        or not os.path.isfile(HOST_EXE):
    failures.append("build-host")

# --- metadata binding: fixture Adjust descriptor from the actual DLL ---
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

# --- generated IL evidence for the managed caller (host DLL) ---
HOST_DLL = BUILD + "/host-out/MixedHost.dll"
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(HOST_DLL):
    rc, out, _ = run([INSPECTOR_EXE, HOST_DLL, "metadata"],
                     "metadata-inspector-host.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=NativeCaller" not in out:
        failures.append("inspect-host-metadata")
    rc2, out2, _ = run([INSPECTOR_EXE, HOST_DLL, "il"],
                       "il-inspector-host.log", timeout=120, env=ENV_DOTNET)
    if rc2 != 0 or "SyncProbe.Adjust" not in out2 \
            or ".NativeCaller" not in out2 \
            or "DllImportAttribute" not in out2 \
            or "CallConvSuppressGCTransition" in out2 \
            or "CallConvCdecl" not in out2:
        failures.append("inspect-host-il")

# --- semantic probes: rejected sources must fail exit 1 with no output ---
probe_cases = [
    ("u-await", SAMPLES + "/u-await.kolt", DESCRIPTOR),
    ("u-unknown-managed", SAMPLES + "/u-unknown-managed.kolt", DESCRIPTOR),
    ("u-no-import", SAMPLES + "/u-no-import.kolt", DESCRIPTOR),
    ("tampered-descriptor", SAMPLES + "/mixedsync.kolt",
     BUILD + "/metadata-descriptor-TAMPERED.json"),
    ("no-descriptor", SAMPLES + "/mixedsync.kolt", None),
]
probe_records = []
for tag, src, meta in probe_cases:
    out_ll = BUILD + f"/probe-{tag}.ll"
    if os.path.isfile(out_ll):
        os.remove(out_ll)
    argv = ["python3", COMPILER, src, out_ll]
    if meta is not None:
        argv += ["--metadata", meta]
    rc, out, err = run(argv, f"compile-probe-{tag}.log", timeout=60)
    ok = (rc == 1 and "unsupported" in err and not os.path.isfile(out_ll))
    probe_records.append((tag, rc, ok, os.path.isfile(out_ll)))
    if not ok:
        failures.append(f"probe-{tag}")
with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step40 binding/region probes recorded_utc={now()}\n")
    for tag, rc, ok, exists_after in probe_records:
        fh.write(f"{tag} exit={rc} ok={ok} output_exists_after={exists_after}\n")
    fh.write("note: tampered/no descriptor and out-of-region sources are expected-negative: "
             "required refusal is exit1+diagnostic+no output, not a green compile\n")

# --- compile the actual sample -> verify -> object -> link ---
LL = BUILD + "/mixedsync.ll"
OBJ = BUILD + "/mixedsync.o"
rc, _, _ = run(["python3", COMPILER, SAMPLES + "/mixedsync.kolt", LL,
                "--metadata", DESCRIPTOR,
                "--capability-report", CAPREPORT],
               "compile-mixedsync.log", timeout=120)
if rc != 0 or not os.path.isfile(LL):
    failures.append("compile-mixedsync")
else:
    for tag, argv, env in [
        ("opt-verify-mixedsync.log",
         [OPT, "-disable-output", "-passes=verify", LL], ENV_LLVM),
        ("llc-mixedsync.log",
         [LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-O0",
          LL, "-o", OBJ], ENV_LLVM),
        ("nm-mixedsync.log", [LLVM_NM, OBJ], ENV_LLVM),
        ("objdump-mixedsync.log", [LLVM_OBJDUMP, "-d", OBJ], ENV_LLVM),
        ("gcc-link-mixedsync.log",
         [GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
          "-shared", "-fPIC", BRIDGE, OBJ, "-o", LIB], None),
        ("nm-lib-mixedsync.log", [LLVM_NM, "-D", LIB], ENV_LLVM),
        ("objdump-lib-mixedsync.log", [LLVM_OBJDUMP, "-d", LIB], ENV_LLVM),
    ]:
        rc2, _, _ = run(argv, tag, timeout=180, env=env)
        if rc2 != 0 or (tag.startswith("llc") and not os.path.isfile(OBJ)) \
                or (tag.startswith("gcc") and not os.path.isfile(LIB)):
            failures.append(tag)
    # Place a copy next to the host executable as well (DllImport probing);
    # the runner also puts BUILD on LD_LIBRARY_PATH for host runs.
    if os.path.isfile(LIB):
        shutil.copyfile(LIB, BUILD + "/host-out/libmixedsync.so")
        print(f"copied libmixedsync.so to host-out sha256={sha(BUILD + '/host-out/libmixedsync.so')}")


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def check_mixed_run(out, seed):
    """Order + identity + value linkage of the five links in ONE call."""
    problems = []
    lines = (out or "").splitlines()

    def find(prefix):
        return [i for i, ln in enumerate(lines) if ln.startswith(prefix)]

    expected_mid = seed * 3 + 1
    expected = expected_mid * 2 + 5
    seq = [
        ("LINK1_MANAGED_CALLER_ENTER ", "link1"),
        ("NATIVE_TRACE callId=1 stage=4 ", "native-caller-enter"),
        ("NATIVE_TRACE callId=1 stage=1 ", "native-kernel-enter"),
        ("NATIVE_TRACE callId=1 stage=10 ", "transition-enter"),
        ("LINK3_MANAGED_CALLBACK_ENTER ", "link3-enter"),
        ("FIXTURE_ADJUST_ENTER ", "fixture-enter"),
        ("FIXTURE_ADJUST_RETURN ", "fixture-return"),
        ("LINK3_MANAGED_CALLBACK_RETURN ", "link3-return"),
        ("NATIVE_TRACE callId=1 stage=11 ", "transition-return"),
        ("NATIVE_TRACE callId=1 stage=2 ", "native-continuation"),
        ("NATIVE_TRACE callId=1 stage=3 ", "native-kernel-result"),
        ("NATIVE_TRACE callId=1 stage=5 ", "native-caller-result"),
        ("LINK5_MANAGED_CALLER_RETURN ", "link5-return"),
    ]
    idxs = []
    for prefix, label in seq:
        hits = find(prefix)
        if len(hits) != 1:
            problems.append(f"{label} count={len(hits)} expected=1")
            idxs.append(-1)
        else:
            idxs.append(hits[0])
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        problems.append(f"event order broken idxs={idxs}")
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append("host CHECK_FAIL/exception marker present")
    # Value linkage: seed -> callback arg -> mid -> final.
    def value_at(prefix, key):
        hits = [lines[i] for i in find(prefix)]
        return fld(hits[0], key) if hits else None

    if value_at("LINK1_MANAGED_CALLER_ENTER ", "seed") != str(seed):
        problems.append("link1 seed mismatch")
    if value_at("NATIVE_TRACE callId=1 stage=1 ", "value") != str(seed):
        problems.append("kernel-enter value != seed")
    if value_at("NATIVE_TRACE callId=1 stage=10 ", "value") != str(seed):
        problems.append("transition-enter value != seed")
    if value_at("LINK3_MANAGED_CALLBACK_ENTER ", "arg") != str(seed):
        problems.append("callback arg != seed")
    if value_at("LINK3_MANAGED_CALLBACK_RETURN ", "result") != str(expected_mid):
        problems.append("callback result != expectedMid")
    if value_at("NATIVE_TRACE callId=1 stage=11 ", "value") != str(expected_mid):
        problems.append("transition-return value != mid")
    if value_at("NATIVE_TRACE callId=1 stage=2 ", "value") != str(expected_mid):
        problems.append("native-continuation value != mid")
    if value_at("NATIVE_TRACE callId=1 stage=3 ", "value") != str(expected):
        problems.append("kernel-result value != expected final")
    if value_at("LINK5_MANAGED_CALLER_RETURN ", "result") != str(expected):
        problems.append("managed-caller return != expected final")
    # Single-process, single-call, single-thread linkage.
    pidset = set()
    tidset = set()
    for prefix, _label in seq:
        for i in find(prefix):
            if fld(lines[i], "pid"):
                pidset.add(fld(lines[i], "pid"))
            if fld(lines[i], "osTid"):
                tidset.add(fld(lines[i], "osTid"))
    if len(pidset) != 1:
        problems.append(f"pid set={pidset}")
    if len(tidset) != 1:
        problems.append(f"osTid set={tidset} (synchronous chain must stay on one OS thread)")
    begin = find("BRIDGE_BEGIN_CALL ")
    end = find("BRIDGE_END_CALL ")
    if len(begin) != 1 or len(end) != 1:
        problems.append(f"begin/end counts {len(begin)}/{len(end)}")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if fld(result_line, "result") != str(expected):
        problems.append(f"RESULT result mismatch: {result_line[:160]}")
    if fld(result_line, "callbackInvocations") != "1" \
            or fld(result_line, "fixtureInvocations") != "1" \
            or fld(result_line, "traceCalls") != "7":
        problems.append(f"RESULT counts mismatch: {result_line[:200]}")
    return problems


summary = []
if os.path.isfile(HOST_EXE) and os.path.isfile(LIB):
    for seed, logname in [(7, "run-mixed-seed7.log"),
                          (1000, "run-mixed-seed1000.log")]:
        expected_mid = seed * 3 + 1
        expected = expected_mid * 2 + 5
        rc, out, err = run([HOST_EXE, str(seed)], logname, timeout=60,
                           env=ENV_HOST,
                           extra=f"step40 single synchronous mixed call: LINK1 ordinary P/Invoke (SuppressGCTransition=false) caller(seed={seed}) -> generated native caller/kernel -> generated transition stub -> LINK3 reverse-P/Invoke managed callback arg={seed} -> fixture Adjust mid={expected_mid} -> LINK4 native continuation computes {expected_mid}*2+5={expected} -> LINK5 managed caller observes result={expected}; one process, one call, one OS thread")
        result_line = next((ln for ln in (out or "").splitlines()
                            if ln.startswith("RESULT=")), "")
        problems = check_mixed_run(out, seed)
        ok = (rc == 0 and result_line.startswith("RESULT=OK ")
              and err == "" and not problems)
        summary.append((f"mixed-seed{seed}", rc, result_line, ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:6]:
                print(f"  mixed problem {logname}: {p}")

    # Expected-negative usage runs (declared exit 2, not green passes).
    for argv, logname, label in [
        ([HOST_EXE], "run-usage-noargs.log", "no-args"),
        ([HOST_EXE, "notanint"], "run-usage-badseed.log", "bad-seed"),
    ]:
        rc, out, err = run(argv, logname, timeout=60, env=ENV_HOST,
                           extra=f"expected-negative usage ({label}): declared exit=2")
        ok = (rc == 2 and "usage:" in err)
        summary.append((f"usage-{label}", rc, f"exit={rc} expected=2", ok))
        if not ok:
            failures.append(f"run-{logname}")

with open(os.path.join(LOGS, "mixed-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step40 mixed-chain summary recorded_utc={now()}\n")
    for name, rc, rl, ok in summary:
        fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
    fh.write(f"libmixedsync_sha256={sha(LIB) if os.path.isfile(LIB) else 'MISSING'}\n")
    fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
    fh.write(f"compiler_sha256={sha(COMPILER)}\n")
    fh.write(f"sample_sha256={sha(SAMPLES + '/mixedsync.kolt')}\n")
    fh.write(f"host_sha256={sha(STEP + '/host/Program.cs')}\n")
    fh.write(f"host_dll_sha256={sha(HOST_DLL) if os.path.isfile(HOST_DLL) else 'MISSING'}\n")
    fh.write(f"fixture_sha256={sha(STEP + '/fixture/SyncProbe.cs')}\n")
    fh.write(f"mixedsync_ll_sha256={sha(LL) if os.path.isfile(LL) else 'MISSING'}\n")

# --- artifact manifest ---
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
