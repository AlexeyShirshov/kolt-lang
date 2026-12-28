#!/usr/bin/env python3
"""Step 29 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (coroutine pre-lowering) -> legacy LLVM 14 coroutine
lowering -> native object -> native bridge -> managed adapter ->
real pending CLR Task<int> awaited from generated code.

Every run gets its own log under step29/logs/ with argv/cwd/exit/stdout/
stderr and UTC start/end. Pinned user-local LLVM 14 tools invoked by
absolute path with LD_LIBRARY_PATH exactly as recorded in the plan.
Canonical pending runs must exit 0 printing 42 (seed 7 + result 35)
after yield acknowledgement, loop progress while pending, and exactly
one trampoline resume; fastcompleted and obtain controls exit 0;
unsupported samples exit 1 with no output file.

Exit 0 iff every required run behaved as above.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step29"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_migration_native.py"
BRIDGE = STEP + "/bridge/bridge.c"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"
LLC = LLVM_BIN + "/llc"
LLVM_CONFIG = LLVM_BIN + "/llvm-config"
LLVM_NM = LLVM_BIN + "/llvm-nm"
LLVM_OBJDUMP = LLVM_BIN + "/llvm-objdump"
GCC = "/usr/bin/gcc"
DOTNET = HOME + "/.dotnet/dotnet"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")
DESCRIPTOR = BUILD + "/metadata-descriptor.json"
CAPREPORT = BUILD + "/migrationawait-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
PENDING_HOST = BUILD + "/host-pending-out/MigrationPendingHost"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"
STEP28 = WT + "/.pdca/issue-104-105/rv1/step28"

os.makedirs(LOGS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_LLVM = dict(os.environ)
ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_DOTNET["LD_LIBRARY_PATH"] = LD_PATH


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
        rc, out, err = 124, (e.stdout or ""), (e.stderr or "") + "\nTIMEOUT\n"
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
    ("env-llvm-config-version.log", [LLVM_CONFIG, "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

# Preservation pins (hash-checked read-only): accepted Steps 24/25/26.
STEP26_PINS = {
    "compiler/kolt_task_native.py": "0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537",
    "observation-step26.md": "688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
    "fixture-pending/Reader.cs": "2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5",
    "host/Program.cs": "9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7",
    "bridge/bridge.c": "eb2b76bc80043ea6751779410f294550a98285d9d265007cfe075011549bcce9",
}
STEP25_PINS = {
    "compiler/kolt_native.py": "55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
    "observation-step25.md": "9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
    "samples/v1-compute.kolt": "c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626",
}
STEP24_PINS = {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
    "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
}

STEP27_PINS = {
    "compiler/kolt_fastawait_native.py": "b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
    "observation-step27.md": "eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3",
    "bridge/bridge.c": "33fabb91fc9c9c903a5a9117c6ca3439ead63c8cce735043a02e020811a0e920",
}
inv = os.path.join(LOGS, "env-tool-identity.log")
with open(inv, "w", encoding="utf-8") as fh:
    fh.write(f"# tool/source identity recorded_utc={now()}\n")
    fh.write(f"LD_LIBRARY_PATH_for_llvm_tools={LD_PATH}\n")
    fh.write("note: extracted LLVM tools run with the LD_LIBRARY_PATH above "
             "(rpath caveat from plan-step29-boundary.md); own binaries use "
             "the system toolchain.\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_CONFIG),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET), ("compiler", COMPILER),
                     ("bridge", BRIDGE)]:
        if os.path.isfile(p):
            fh.write(f"{label}={p}\n{label}_exists=True size={os.path.getsize(p)} "
                     f"sha256={sha(p)}\n")
        else:
            fh.write(f"{label}={p}\n{label}_exists=False\n")
            failures.append(f"missing-{label}")
    fh.write(f"plan_sha256={sha(WT + '/.pdca/issue-104-105/rv1/plan-step29-boundary.md')}\n")
    prov = WT + "/.pdca/issue-104-105/rv1/logs/provisioning-llvm14-userlocal.log"
    fh.write(f"provisioning_log_sha256={sha(prov) if os.path.isfile(prov) else 'MISSING'} "
             f"expected=99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070\n")
    for fn in sorted(os.listdir(SAMPLES)):
        p = os.path.join(SAMPLES, fn)
        fh.write(f"sample {fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
    STEP28_PINS = {
        "compiler/kolt_pending_native.py": "eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
        "observation-step28.md": "83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
        "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
        "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
        "host/Program.cs": "ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118",
        "bridge/bridge.c": "a15d862a461c13bf70b4fd12b9d03e83c3f2e94faa790b44a711f5d5c3027385",
        "build/libpendingawait.so": "067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e",
    }
    for label, base, pins in [("step28-pin", STEP28, STEP28_PINS),
                              ("step27-pin", STEP27, STEP27_PINS),
                              ("step26-pin", STEP26, STEP26_PINS),
                              ("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS)]:
        for rel, expected in pins.items():
            p = os.path.join(base, rel)
            actual = sha(p) if os.path.isfile(p) else "MISSING"
            ok = actual == expected
            fh.write(f"{label} {rel} sha256={actual} expected={expected} match={ok}\n")
            if not ok:
                failures.append(f"{label}-{rel}")
print("env-tool-identity.log: written")

# --- .NET builds: completed fixture, pending fixture, inspector, hosts ----
rc, _, _ = run([DOTNET, "build", STEP + "/fixture-completed/InteropProbe.csproj",
                "-c", "Release", "-o", BUILD + "/fixture-completed-out", "-v", "q", "--nologo"],
               "build-fixture-completed.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-fixture-completed")
FIXTURE_COMPLETED_DLL = BUILD + "/fixture-completed-out/InteropProbe.dll"
if not os.path.isfile(FIXTURE_COMPLETED_DLL):
    failures.append("fixture-completed-dll-missing")

rc, _, _ = run([DOTNET, "build", STEP + "/fixture-pending/InteropProbe.csproj",
                "-c", "Release", "-o", BUILD + "/fixture-pending-out", "-v", "q", "--nologo"],
               "build-fixture-pending.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-fixture-pending")
FIXTURE_PENDING_DLL = BUILD + "/fixture-pending-out/InteropProbe.dll"
if not os.path.isfile(FIXTURE_PENDING_DLL):
    failures.append("fixture-pending-dll-missing")

rc, _, _ = run([DOTNET, "build", STEP + "/inspector/Step29Inspector.csproj",
                "-c", "Release", "-o", BUILD + "/inspector-out", "-v", "q", "--nologo"],
               "build-inspector.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step29Inspector"


def resolve_blob(out):
    m = re.search(r"SignatureBlobHex=([0-9A-Fa-f]+)", out or "")
    if not m:
        return None
    blob = m.group(1).lower()
    coded = int(blob[8:10], 16)
    kind, row = coded & 3, coded >> 2
    refs = {}
    for rm in re.finditer(r"TypeRefRow=(\d+) Name=(\S+) Namespace=(\S+)", out or ""):
        refs[int(rm.group(1))] = (rm.group(2), rm.group(3))
    name, ns = refs.get(row, (None, None))
    return (blob, kind, row, name, ns, blob[12:14])


def inspect(dll, logname):
    if not (os.path.isfile(INSPECTOR_EXE) and os.path.isfile(dll)):
        failures.append(f"inspect-inputs-{logname}")
        return None
    rc, out, _ = run([INSPECTOR_EXE, dll], logname, timeout=120, env=ENV_DOTNET)
    if rc != 0:
        failures.append(logname)
    return resolve_blob(out)


resolved_completed = inspect(FIXTURE_COMPLETED_DLL, "metadata-inspector-completed.log")
resolved_pending = inspect(FIXTURE_PENDING_DLL, "metadata-inspector-pending.log")
step24_dll = STEP24 + "/fixture/out/InteropProbe.dll"
resolved_step24 = inspect(step24_dll, "metadata-inspector-step24.log")

blob_completed = resolved_completed[0] if resolved_completed else None
kind = resolved_completed[1] if resolved_completed else None
row = resolved_completed[2] if resolved_completed else None
ref_name = resolved_completed[3] if resolved_completed else None
ref_ns = resolved_completed[4] if resolved_completed else None
gen_arg = resolved_completed[5] if resolved_completed else None
descriptor = {
    "assemblyName": "InteropProbe",
    "type": "InteropProbe.Reader",
    "method": "ReadAsync",
    "isStatic": True,
    "genericParameterCount": 0,
    "signatureBlobHex": blob_completed,
    "returnCodedKind": kind,
    "returnTypeRefRow": row,
    "returnTypeRefName": ref_name,
    "returnTypeRefNamespace": ref_ns,
    "returnGenericArgElementType": gen_arg,
}
with open(DESCRIPTOR, "w", encoding="utf-8") as fh:
    json.dump(descriptor, fh, indent=2, sort_keys=True)
    fh.write("\n")
tampered = dict(descriptor)
if blob_completed:
    tampered["signatureBlobHex"] = blob_completed[:12] + "09" + blob_completed[14:]
    tampered["returnGenericArgElementType"] = "09"
with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
    json.dump(tampered, fh, indent=2, sort_keys=True)
    fh.write("\n")
print(f"metadata-descriptor.json written blob={blob_completed} resolved={resolved_completed}")


def _identity(r):
    return (r[1], r[3], r[4], r[5]) if r else None


with open(os.path.join(LOGS, "metadata-blob-compare.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# metadata blob compare recorded_utc={now()}\n")
    fh.write(f"completed_fixture_blob={resolved_completed}\n")
    fh.write(f"pending_fixture_blob={resolved_pending}\n")
    fh.write(f"step24_fixture_blob={resolved_step24}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local (TypeRef row may differ). "
             "Comparison of resolved identities follows.\n")
    fh.write(f"resolved_completed={_identity(resolved_completed)}\n")
    fh.write(f"resolved_pending={_identity(resolved_pending)}\n")
    fh.write(f"resolved_step24={_identity(resolved_step24)}\n")
    fh.write(f"all_resolved_equal={_identity(resolved_completed) == _identity(resolved_pending) == _identity(resolved_step24)}\n")
    fh.write(f"completed_dll_sha256={sha(FIXTURE_COMPLETED_DLL) if os.path.isfile(FIXTURE_COMPLETED_DLL) else 'MISSING'}\n")
    fh.write(f"pending_dll_sha256={sha(FIXTURE_PENDING_DLL) if os.path.isfile(FIXTURE_PENDING_DLL) else 'MISSING'}\n")
    fh.write(f"step24_dll_sha256={sha(step24_dll) if os.path.isfile(step24_dll) else 'MISSING'}\n")
EXPECTED_IDENTITY = (1, "Task`1", "System.Threading.Tasks", "08")
if (_identity(resolved_completed) != EXPECTED_IDENTITY
        or _identity(resolved_pending) != EXPECTED_IDENTITY
        or _identity(resolved_step24) != EXPECTED_IDENTITY):
    failures.append("metadata-resolved-identity-mismatch")

rc, _, _ = run([DOTNET, "build", STEP + "/host-completed/MigrationCompletedHost.csproj",
                "-c", "Release", "-o", BUILD + "/host-completed-out", "-v", "q", "--nologo"],
               "build-host-completed.log", timeout=300, env=ENV_DOTNET)
if rc != 0 or not os.path.isfile(COMPLETED_HOST):
    failures.append("build-host-completed")

rc, _, _ = run([DOTNET, "build", STEP + "/host-pending/MigrationPendingHost.csproj",
                "-c", "Release", "-o", BUILD + "/host-pending-out", "-v", "q", "--nologo"],
               "build-host-pending.log", timeout=300, env=ENV_DOTNET)
if rc != 0 or not os.path.isfile(PENDING_HOST):
    failures.append("build-host-pending")

def build_pend(src, ll, lowered, obj, lib, tag, metadata=DESCRIPTOR, capreport=None, timeout=120):
    ok = True
    argv = ["python3", COMPILER, src, ll]
    if metadata is not None:
        argv += ["--metadata", metadata]
    if capreport is not None:
        argv += ["--capability-report", capreport]
    rc, _, _ = run(argv, f"compile-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(ll):
        failures.append(f"compile-{tag}")
        return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
                   f"opt-verify-{tag}-pre.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"opt-verify-{tag}-pre")
        ok = False
    rc, _, _ = run([OPT, "--enable-new-pm=0", "-coro-early", "-coro-split",
                    "-coro-elide", "-coro-cleanup", ll, "-S", "-o", lowered],
                   f"opt-lower-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0 or not os.path.isfile(lowered):
        failures.append(f"opt-lower-{tag}")
        return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", lowered],
                   f"opt-verify-{tag}-lowered.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"opt-verify-{tag}-lowered")
        ok = False
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", lowered, "-o", obj], f"llc-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0 or not os.path.isfile(obj):
        failures.append(f"llc-{tag}")
        return False
    rc, _, _ = run([LLVM_NM, obj], f"nm-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"nm-{tag}")
        ok = False
    rc, _, _ = run([LLVM_OBJDUMP, "-d", obj], f"objdump-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-{tag}")
        ok = False
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    "-shared", "-fPIC", BRIDGE, obj, "-o", lib],
                   f"link-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(lib):
        failures.append(f"link-{tag}")
        return False
    rc, _, _ = run([LLVM_NM, "-D", lib], f"nm-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"nm-lib-{tag}")
        ok = False
    return ok

def result_line_of(out):
    for ln in (out or "").splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


# --- canonical migration build + runs -------------------------------------------
def pending_order_ok(out):
    marks = ["SUPERVISOR_START", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN",
             "HOST_YIELD_OBSERVED", "CORO_PROBE_BEFORE_OBSERVED", "HOST_YIELD_ACK",
             "LOOP_DISPATCH_EXECUTED item=1",
             "LOOP_PROGRESS iter=1", "LOOP_DISPATCH_EXECUTED item=2",
             "LOOP_PROGRESS iter=2", "LOOP_DISPATCH_EXECUTED item=3",
             "LOOP_PROGRESS iter=3",
             "HOST_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1", "CORO_PROBE_AFTER token=", "RESUME_TRACE stage=2",
             "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED", "CORO_PROBE_AFTER_OBSERVED",
             "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_DESTROY_CHILD", "HOST_TOKEN_RELEASE", "RESULT=", "SUPERVISOR_JOINED"]
    idx = [out.find(m) for m in marks]
    return all(i >= 0 for i in idx) and idx == sorted(idx)


def _field(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def migration_ok(out):
    """Same-frame A->B predicate over one run trace (no mode switching):
    CORO_PROBE_BEFORE inside the coroutine on A, CORO_PROBE_AFTER inside
    the same coroutine frame/token on distinct B, A alive at probe_after,
    afterTid == CLR continuation osTid, beforeTid == thread-A osTid."""
    lines = (out or "").splitlines()
    before = [ln for ln in lines if ln.startswith("CORO_PROBE_BEFORE ")]
    after = [ln for ln in lines if ln.startswith("CORO_PROBE_AFTER ")]
    if len(before) != 1 or len(after) != 1:
        return False
    b, a = before[0], after[0]
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    cont = next((ln for ln in lines if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    if _field(b, "token") != _field(a, "token"):
        return False
    if _field(b, "childframe") != _field(a, "childframe") or _field(b, "childframe") in (None, "0x0"):
        return False
    if _field(b, "seq") != "1" or _field(a, "seq") != "1":
        return False
    if _field(b, "tid") != _field(a_enter, "osTid") or _field(b, "tid") != _field(b, "a_tid"):
        return False
    if _field(a, "tid") == _field(b, "tid") or _field(a, "distinct") != "1":
        return False
    if _field(a, "a_alive") != "1" or _field(a, "a_tid") != _field(b, "tid"):
        return False
    if _field(a, "tid") != _field(cont, "osTid"):
        return False
    rl = result_line_of(out)
    return (_field(rl, "beforeTid") == _field(b, "tid")
            and _field(rl, "afterTid") == _field(a, "tid")
            and _field(rl, "aTid") == _field(b, "tid")
            and _field(rl, "probeBeforeSeq") == "1"
            and _field(rl, "probeAfterSeq") == "1"
            and _field(rl, "aAliveAtAfter") == "1"
            and _field(rl, "aAliveAtContinuationEnter") == "1")


def loop_progress_pending(out):
    lines = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_PROGRESS")]
    disp = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_DISPATCH_EXECUTED")]
    return (len(lines) == 3
            and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln
                    for ln in lines)
            and len(disp) == 3
            and all("taskState=Pending" in ln for ln in disp)
            and [ln.split()[1] for ln in disp] == ["item=1", "item=2", "item=3"])


LIB = BUILD + "/libmigrationawait.so"
pend_summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for i in (1, 2, 3):
        rc, out, _ = run([PENDING_HOST, "migration", LIB, "7"],
                         f"run-migration-{i:03d}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical migration run {i} of 3 seed=7 expected_result=42\n")
        rl = result_line_of(out)
        ok_order = pending_order_ok(out)
        ok_loop = loop_progress_pending(out)
        ok_mig = migration_ok(out)
        pend_summary.append((f"migration-seed7-run{i}", rc, rl, ok_order and ok_mig, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "loopDispatched=3" not in rl or not ok_order or not ok_loop or not ok_mig:
            failures.append(f"run-migration-{i:03d}")
    for label, seed, expected in [("seed0", "0", "result=35"), ("seed10", "10", "result=45")]:
        rc, out, _ = run([PENDING_HOST, "migration", LIB, seed],
                         f"run-migration-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical migration {label} seed={seed} expected {expected}\n")
        rl = result_line_of(out)
        ok_order = pending_order_ok(out)
        ok_loop = loop_progress_pending(out)
        ok_mig = migration_ok(out)
        pend_summary.append((f"migration-{label}", rc, rl, ok_order and ok_mig, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl or "loopDispatched=3" not in rl or not ok_order or not ok_loop or not ok_mig:
            failures.append(f"run-migration-{label}")
    rc, out, _ = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                     "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                     extra="completed fast-path control: same canonical lib, completed fixture, no registration/trampoline/probes, no migration credit\n")
    rl = result_line_of(out)
    pend_summary.append(("fastcompleted-seed7", rc, rl, "CORO_PROBE_BEFORE" not in out and "CORO_PROBE_AFTER" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "bridgeRegister=0" not in rl or "claim=0" not in rl or "CORO_PROBE" in out:
        failures.append("run-fastcompleted-001")
    rc, out, _ = run([PENDING_HOST, "obtain", LIB],
                     "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                     extra="Task-only obtain control in same module (pending fixture), no migration credit\n")
    rl = result_line_of(out)
    pend_summary.append(("obtain", rc, rl, "CORO_PROBE_BEFORE" not in out and "CORO_PROBE_AFTER" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "CORO_PROBE" in out:
        failures.append("run-obtain-001")

with open(os.path.join(LOGS, "migration-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical migration/fastcompleted/obtain runs recorded_utc={now()}\n")
    for label, rc, rl, ok_order, ok_loop in pend_summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\n")
    fh.write("note: migration order = supervisor start < thread-A enter < A-tid registered < generated call "
             "< CORO_PROBE_BEFORE (inside coroutine, A) < yield return/observed < yield ack < loop dispatch x3 "
             "(Pending) < gate completion < CLR continuation (B, A alive) < resume trace 1 < CORO_PROBE_AFTER "
             "(inside same frame/token, B, A alive) < traces 2/3 < resume observed < probe-after observed "
             "< trampoline reprobe (stage 9 refused) < destroys < token release < RESULT < supervisor joined. "
             "migration_ok predicate binds probe_before/after token+childframe+seqs+TIDs+A-alive. "
             "fastcompleted/obtain controls have NO CORO_PROBE lines and earn no migration credit.\n")
print("migration-summary.log: written")

# --- same-path body sensitivity ---------------------------------------------
SENS = STEP + "/sensitivity"
WORK = SENS + "/work"
PRES = SENS + "/preserved"
os.makedirs(WORK, exist_ok=True)
CALL_SRC = open(SAMPLES + "/migrationawait.kolt", encoding="utf-8").read()
NOCALL_SRC = ("fun readValue(seed: Int): Int {\n"
              "    return seed + 35\n"
              "}\n"
              "\n"
              "fun caller(seed: Int): Int {\n"
              "    return readValue(seed)\n"
              "}\n"
              "\n"
              "fun obtainTask(): OpaqueTask {\n"
              "    return 0\n"
              "}\n")


def sens_variant(name, source_text, mode):
    work_kolt = WORK + "/fast.kolt"
    with open(work_kolt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(source_text)
    ok = build_pend(work_kolt, WORK + "/fast.ll", WORK + "/fast-lowered.ll",
                    WORK + "/fast.o", WORK + "/libmigrationawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")
    if not ok:
        failures.append(f"sens-build-{name}")
        return None
    rc, out, _ = run([PENDING_HOST, mode, WORK + "/libmigrationawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\n")
    expected = "RESULT=OK " if mode == "migration" else "RESULT=OK_NO_CALL "
    if rc != 0 or expected not in (out + " "):
        failures.append(f"sens-run-{name}")
    dest = os.path.join(PRES, name)
    os.makedirs(dest, exist_ok=True)
    for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libmigrationawait.so", "fast-capability.json"):
        shutil.copyfile(os.path.join(WORK, fn), os.path.join(dest, fn))
    return out


sens_call_out = sens_variant("call", CALL_SRC, "migration")
sens_nocall_out = sens_variant("nocall", NOCALL_SRC, "nocall")

with open(os.path.join(LOGS, "sensitivity-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-path sensitivity summary recorded_utc={now()}\n")
    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libmigrationawait.so; host <mode> <work>/libmigrationawait.so 7 (same pending-fixture host binary both variants). "
             "Only the function bodies of work/fast.kolt differ (Reader call + await "
             "vs const 35 / return 0); signatures, paths, bridge and host binary identical.\n")

    def grab(text, key):
        line = result_line_of(text)
        m = re.search(rf"\b{key}=([^\s]+)", line)
        return m.group(1) if m else "?"
    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeRead={grab(sens_call_out, 'bridgeRead')} result={grab(sens_call_out, 'result')}\n")
    fh.write(f"nocall_variant invocations={grab(sens_nocall_out, 'invocations')} "
             f"bridgeRead={grab(sens_nocall_out, 'bridgeRead')} result={grab(sens_nocall_out, 'result')}\n")
    for name in ("call", "nocall"):
        for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libmigrationawait.so", "fast-capability.json"):
            p = os.path.join(PRES, name, fn)
            if os.path.isfile(p):
                fh.write(f"preserved/{name}/{fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
print("sensitivity-summary.log: written")

# --- preserved integer slice through the new compiler ------------------------
HOST_TEMPLATE = """#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
int32_t {symbol}({decl});
static int parse32(const char *s, int32_t *out) {{
  char *end = NULL;
  errno = 0;
  long v = strtol(s, &end, 10);
  if (errno || end == s || *end != '\\0' || v < INT32_MIN || v > INT32_MAX) return 0;
  *out = (int32_t)v;
  return 1;
}}
int main(int argc, char **argv) {{
  if (argc != {argc}) {{ fprintf(stderr, "usage: %s {usage}\\n", argv[0]); return 2; }}
  int32_t args[{arity}];
  for (int i = 0; i < {arity}; i++) {{
    if (!parse32(argv[1 + i], &args[i])) {{
      fprintf(stderr, "usage: %s {usage}\\n", argv[0]);
      return 2;
    }}
  }}
  printf("%" PRId32 "\\n", {symbol}({callargs}));
  return 0;
}}
"""


def int_host_source(symbol, arity):
    decl = ", ".join(["int32_t"] * arity)
    usage = " ".join(["<int32>"] * arity)
    callargs = ", ".join(f"args[{i}]" for i in range(arity))
    return HOST_TEMPLATE.format(symbol=symbol, decl=decl, arity=arity,
                                argc=arity + 1, usage=usage, callargs=callargs)


int_summary = []
for variant, expected in [("int-v1", {(7, 5): "19", (0, 0): "-7"}),
                          ("int-v2", {(7, 5): "51", (0, 0): "11"})]:
    src = f"{SAMPLES}/{variant}.kolt"
    ll = f"{BUILD}/{variant}.ll"
    obj = f"{BUILD}/{variant}.o"
    rc, _, _ = run(["python3", COMPILER, src, ll], f"compile-{variant}.log")
    if rc != 0 or not os.path.isfile(ll):
        failures.append(f"compile-{variant}")
        continue
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
                   f"opt-verify-{variant}.log", env=ENV_LLVM)
    if rc != 0:
        failures.append(f"opt-verify-{variant}")
    ll_lowered = f"{BUILD}/{variant}-lowered.ll"
    rc, _, _ = run([OPT, "--enable-new-pm=0", "-coro-early", "-coro-split",
                    "-coro-elide", "-coro-cleanup", ll, "-S", "-o", ll_lowered],
                   f"opt-lower-{variant}.log", env=ENV_LLVM)
    if rc != 0 or not os.path.isfile(ll_lowered):
        failures.append(f"opt-lower-{variant}")
        continue
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", ll_lowered, "-o", obj], f"llc-{variant}.log", env=ENV_LLVM)
    if rc != 0 or not os.path.isfile(obj):
        failures.append(f"llc-{variant}")
        continue
    rc, _, _ = run([LLVM_NM, obj], f"nm-{variant}.log", env=ENV_LLVM)
    if rc != 0:
        failures.append(f"nm-{variant}")
    ir_text = open(ll, encoding="utf-8").read()
    m = re.search(r"define i32 @([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)", ir_text)
    if not m:
        failures.append(f"hostgen-{variant}")
        continue
    symbol = m.group(1)
    arity = 0 if not m.group(2).strip() else len(m.group(2).split(","))
    host_c = f"{BUILD}/host-{variant}.c"
    with open(host_c, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(int_host_source(symbol, arity))
    exe = f"{BUILD}/native-{variant}"
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    host_c, obj, "-o", exe], f"link-{variant}.log")
    if rc != 0 or not os.path.isfile(exe):
        failures.append(f"link-{variant}")
        continue
    for idx, args in enumerate(sorted(expected), 1):
        rc, out, _ = run([exe] + [str(a) for a in args],
                         f"run-native-{variant}-{idx:02d}.log",
                         extra=f"variant={variant} args={list(args)}\n")
        result = out.strip()
        int_summary.append((variant, args, rc, result, expected[args]))
        if rc != 0 or result != expected[args]:
            failures.append(f"native-{variant}-{args}")

with open(os.path.join(LOGS, "int-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# integer slice (new compiler) recorded_utc={now()}\n")
    for variant, args, rc, result, exp in int_summary:
        fh.write(f"variant={variant} args={args} exit={rc} result={result!r} expected={exp!r} match={result == exp}\n")
print("int-summary.log: written")

# --- unsupported / binding failures ------------------------------------------
unsupported_summary = []
UNSUPPORTED = ["u-suspend", "u-task-as-int", "u-await-non-task",
               "u-unknown-call", "u-await-in-return", "u-other-member",
               "u-two-awaits", "u-suspending-call"]
for stem in UNSUPPORTED:
    src = f"{SAMPLES}/{stem}.kolt"
    out_ll = f"{BUILD}/{stem}.ll"
    if os.path.exists(out_ll):
        os.remove(out_ll)
    rc, out, err = run(["python3", COMPILER, src, out_ll, "--metadata", DESCRIPTOR],
                       f"compile-{stem}.log")
    exists_after = os.path.exists(out_ll)
    unsupported_summary.append((stem, rc, "unsupported" in err, exists_after,
                                err.strip().splitlines()[0] if err.strip() else ""))
    if rc == 0 or "unsupported" not in err or exists_after:
        failures.append(f"unsupported-{stem}")

for name, argv, expected_substr in [
    ("no-metadata", ["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                     BUILD + "/migrationawait-nometadata.ll"], "metadata descriptor"),
    ("tampered-metadata", ["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                           BUILD + "/migrationawait-tampered.ll",
                           "--metadata", BUILD + "/metadata-descriptor-TAMPERED.json"],
     "metadata descriptor mismatch"),
]:
    target = argv[3]
    if os.path.exists(target):
        os.remove(target)
    rc, out, err = run(argv, f"compile-{name}.log")
    exists_after = os.path.exists(target)
    unsupported_summary.append((name, rc, expected_substr in err, exists_after,
                                err.strip().splitlines()[0] if err.strip() else ""))
    if rc == 0 or expected_substr not in err or exists_after:
        failures.append(f"binding-failure-{name}")

with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# unsupported/binding rejection summary recorded_utc={now()}\n")
    for stem, rc, has_diag, exists_after, first in unsupported_summary:
        fh.write(f"sample={stem} exit={rc} diagnostic_ok={has_diag} "
                 f"output_exists_after={exists_after} detail={first}\n")
print("unsupported-summary.log: written")

# --- artifact manifest --------------------------------------------------------
man = os.path.join(LOGS, "artifact-manifest.log")
with open(man, "w", encoding="utf-8") as fh:
    fh.write(f"# artifact manifest recorded_utc={now()}\n")
    for label, p in [("fixture_completed_dll", FIXTURE_COMPLETED_DLL),
                     ("fixture_pending_dll", FIXTURE_PENDING_DLL),
                     ("descriptor", DESCRIPTOR)]:
        fh.write(f"{label} sha256={sha(p) if os.path.isfile(p) else 'MISSING'} "
                 f"size={os.path.getsize(p) if os.path.isfile(p) else 0}\n")
    fh.write(open(DESCRIPTOR, encoding="utf-8").read() if os.path.isfile(DESCRIPTOR) else "")
    if os.path.isfile(CAPREPORT):
        fh.write("--- capability report (canonical) ---\n")
        fh.write(open(CAPREPORT, encoding="utf-8").read())
    skip_dirs = ("fixture-completed-out", "fixture-pending-out",
                 "host-completed-out", "host-pending-out", "inspector-out")
    for root, _dirs, files in os.walk(BUILD):
        rel_root = os.path.relpath(root, BUILD)
        if rel_root.split(os.sep)[0] in skip_dirs:
            continue
        for fn in sorted(files):
            p = os.path.join(root, fn)
            fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
    for root, _dirs, files in os.walk(PRES):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
print("artifact-manifest.log: written")

if failures:
    print("runner FAILURES:", failures)
    sys.exit(1)
print("runner done; failures=[]")
sys.exit(0)
