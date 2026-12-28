#!/usr/bin/env python3
"""Step 30 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (coroutine pre-lowering with the single
synchronized claim protocol) -> legacy LLVM 14 coroutine lowering ->
native object -> native bridge -> managed adapter -> real CLR
Task<int> awaited from generated code.

Every run gets its own log under step30/logs/ with argv/cwd/exit/stdout/
stderr and UTC start/end. Pinned user-local LLVM 14 tools invoked by
absolute path with LD_LIBRARY_PATH exactly as recorded in the plan.
Pending runs exercise three controlled orderings: outcome after the
yield acknowledgement ("after", loop work while pending), outcome
before the acknowledgement ("before", completion claim deferred until
ack), and inline publication inside the still-unreturned registration
call ("inline"). Each must exit 0 with the same frame resumed exactly
once after the ack, seed+35 (42 for seed 7), a refused live reprobe,
and two retired-token refusals after release; fastcompleted and obtain
controls exit 0 without the claim protocol; the same-executable
handoff predicate receipts accept pending traces and reject controls;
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
STEP = WT + "/.pdca/issue-104-105/rv1/step30"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_handoff_native.py"
PREDICATE = STEP + "/handoff_predicate30.py"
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
CAPREPORT = BUILD + "/handoffawait-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
PENDING_HOST = BUILD + "/host-pending-out/MigrationPendingHost"
INLINE_HOST = BUILD + "/host-inline-out/HandoffInlineHost"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"
STEP28 = WT + "/.pdca/issue-104-105/rv1/step28"
STEP29 = WT + "/.pdca/issue-104-105/rv1/step29"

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
    fh.write(f"plan_sha256={sha(WT + '/.pdca/issue-104-105/rv1/plan-step30-boundary.md')}\n")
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
    STEP29_PINS = {
        "compiler/kolt_migration_native.py": "e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306",
        "observation-step29.md": "68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875",
        "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
        "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
        "host/Program.cs": "a204f24e839eaaefeb652c1c876f1b4867d2f69860ed7499b79942fa918eddb2",
        "bridge/bridge.c": "522e6f079d257287025990471302d14622cad7a44e6546fb745b420b0ba9bd9d",
        "build/libmigrationawait.so": "6593949f2df11e55b447c1b1658ecc922ddd6017b91e7018a15b36c295e4fa99",
    }
    for label, base, pins in [("step29-pin", STEP29, STEP29_PINS),
                              ("step28-pin", STEP28, STEP28_PINS),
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

rc, _, _ = run([DOTNET, "build", STEP + "/fixture-inline/InteropProbe.csproj",
                "-c", "Release", "-o", BUILD + "/fixture-inline-out", "-v", "q", "--nologo"],
               "build-fixture-inline.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-fixture-inline")
FIXTURE_INLINE_DLL = BUILD + "/fixture-inline-out/InteropProbe.dll"
if not os.path.isfile(FIXTURE_INLINE_DLL):
    failures.append("fixture-inline-dll-missing")

rc, _, _ = run([DOTNET, "build", STEP + "/inspector/Step30Inspector.csproj",
                "-c", "Release", "-o", BUILD + "/inspector-out", "-v", "q", "--nologo"],
               "build-inspector.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step30Inspector"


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
resolved_inline = inspect(FIXTURE_INLINE_DLL, "metadata-inspector-inline.log")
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
    fh.write(f"inline_fixture_blob={resolved_inline}\n")
    fh.write(f"step24_fixture_blob={resolved_step24}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local (TypeRef row may differ). "
             "Comparison of resolved identities follows.\n")
    fh.write(f"resolved_completed={_identity(resolved_completed)}\n")
    fh.write(f"resolved_pending={_identity(resolved_pending)}\n")
    fh.write(f"resolved_inline={_identity(resolved_inline)}\n")
    fh.write(f"resolved_step24={_identity(resolved_step24)}\n")
    fh.write(f"all_resolved_equal={_identity(resolved_completed) == _identity(resolved_pending) == _identity(resolved_inline) == _identity(resolved_step24)}\n")
    fh.write(f"completed_dll_sha256={sha(FIXTURE_COMPLETED_DLL) if os.path.isfile(FIXTURE_COMPLETED_DLL) else 'MISSING'}\n")
    fh.write(f"pending_dll_sha256={sha(FIXTURE_PENDING_DLL) if os.path.isfile(FIXTURE_PENDING_DLL) else 'MISSING'}\n")
    fh.write(f"step24_dll_sha256={sha(step24_dll) if os.path.isfile(step24_dll) else 'MISSING'}\n")
EXPECTED_IDENTITY = (1, "Task`1", "System.Threading.Tasks", "08")
if (_identity(resolved_completed) != EXPECTED_IDENTITY
        or _identity(resolved_pending) != EXPECTED_IDENTITY
        or _identity(resolved_inline) != EXPECTED_IDENTITY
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

rc, _, _ = run([DOTNET, "build", STEP + "/host-inline/HandoffInlineHost.csproj",
                "-c", "Release", "-o", BUILD + "/host-inline-out", "-v", "q", "--nologo"],
               "build-host-inline.log", timeout=300, env=ENV_DOTNET)
if rc != 0 or not os.path.isfile(INLINE_HOST):
    failures.append("build-host-inline")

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


# --- canonical handoff build + runs -------------------------------------------
def _ordered(out, marks):
    idx = [out.find(m) for m in marks]
    return all(i >= 0 for i in idx) and idx == sorted(idx)


def after_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=after", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_COMPLETING_GATE", "HOST_GATE_COMPLETED", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
        "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE",
        "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def before_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=before", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_COMPLETING_GATE_BEFORE_ACK", "HOST_GATE_COMPLETED_BEFORE_ACK",
        "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4",
        "CLR_CONTINUATION_DEFERRED", "HOST_DEFERRED_OBSERVED", "LOOP_PROGRESS_BEFORE_ACK",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def inline_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=inline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
        "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4", "CLR_CONTINUATION_DEFERRED",
        "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_DEFERRED_OBSERVED", "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ",
        "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
        "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE",
        "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def _field(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def loop_progress_pending(out):
    lines = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_PROGRESS")]
    disp = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_DISPATCH_EXECUTED")]
    return (len(lines) == 3
            and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln
                    for ln in lines)
            and len(disp) == 3
            and all("taskState=Pending" in ln for ln in disp)
            and [ln.split()[1] for ln in disp] == ["item=1", "item=2", "item=3"])


LIB = BUILD + "/libhandoffawait.so"
pend_summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for i in (1, 2, 3):
        rc, out, _ = run([PENDING_HOST, "after", LIB, "7"],
                         f"run-after-{i:03d}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical after-ack run {i} of 3 seed=7 expected_result=42 origin=1\n")
        rl = result_line_of(out)
        ok_order = after_order_ok(out)
        ok_loop = loop_progress_pending(out)
        pend_summary.append((f"after-seed7-run{i}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "origin=1" not in rl or "loopDispatched=3" not in rl or not ok_order or not ok_loop:
            failures.append(f"run-after-{i:03d}")
    for label, seed, expected in [("seed0", "0", "result=35"), ("seed10", "10", "result=45")]:
        rc, out, _ = run([PENDING_HOST, "after", LIB, seed],
                         f"run-after-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical after-ack {label} seed={seed} expected {expected}\n")
        rl = result_line_of(out)
        ok_order = after_order_ok(out)
        ok_loop = loop_progress_pending(out)
        pend_summary.append((f"after-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl or "origin=1" not in rl or "loopDispatched=3" not in rl or not ok_order or not ok_loop:
            failures.append(f"run-after-{label}")
    for i in (1, 2):
        rc, out, _ = run([PENDING_HOST, "before", LIB, "7"],
                         f"run-before-{i:03d}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical before-ack run {i} of 2 seed=7 expected_result=42 origin=2\n")
        rl = result_line_of(out)
        ok_order = before_order_ok(out)
        pend_summary.append((f"before-seed7-run{i}", rc, rl, ok_order, True))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "origin=2" not in rl or not ok_order:
            failures.append(f"run-before-{i:03d}")
    rc, out, _ = run([PENDING_HOST, "before", LIB, "0"],
                     "run-before-seed0.log", timeout=60, env=ENV_DOTNET,
                     extra="canonical before-ack seed0 expected result=35 origin=2\n")
    rl = result_line_of(out)
    ok_order = before_order_ok(out)
    pend_summary.append(("before-seed0", rc, rl, ok_order, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=35" not in rl or "origin=2" not in rl or not ok_order:
        failures.append("run-before-seed0")
    for i in (1, 2):
        rc, out, _ = run([INLINE_HOST, "inline", LIB, "7"],
                         f"run-inline-{i:03d}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical inline run {i} of 2 seed=7 expected_result=42 origin=2\n")
        rl = result_line_of(out)
        ok_order = inline_order_ok(out)
        pend_summary.append((f"inline-seed7-run{i}", rc, rl, ok_order, True))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "origin=2" not in rl or not ok_order:
            failures.append(f"run-inline-{i:03d}")
    rc, out, _ = run([INLINE_HOST, "inline", LIB, "10"],
                     "run-inline-seed10.log", timeout=60, env=ENV_DOTNET,
                     extra="canonical inline seed10 expected result=45 origin=2\n")
    rl = result_line_of(out)
    ok_order = inline_order_ok(out)
    pend_summary.append(("inline-seed10", rc, rl, ok_order, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=45" not in rl or "origin=2" not in rl or not ok_order:
        failures.append("run-inline-seed10")
    rc, out, _ = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                     "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                     extra="completed fast-path control: same canonical lib, completed fixture, no registration/claim/probes, retired probe refused\n")
    rl = result_line_of(out)
    pend_summary.append(("fastcompleted-seed7", rc, rl, "CORO_PROBE_BEFORE" not in out and "CORO_PROBE_AFTER" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "bridgeRegister=0" not in rl or "claim=0" not in rl or "CORO_PROBE" in out or "retiredResume=-2147483648" not in rl:
        failures.append("run-fastcompleted-001")
    rc, out, _ = run([PENDING_HOST, "obtain", LIB],
                     "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                     extra="Task-only obtain control in same module (pending fixture), no handoff credit\n")
    rl = result_line_of(out)
    pend_summary.append(("obtain", rc, rl, "CORO_PROBE_BEFORE" not in out and "CORO_PROBE_AFTER" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "CORO_PROBE" in out:
        failures.append("run-obtain-001")

with open(os.path.join(LOGS, "handoff-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical after/before/inline + fastcompleted/obtain runs recorded_utc={now()}\n")
    for label, rc, rl, ok_order, ok_loop in pend_summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\n")
    fh.write("note: after order = ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN < loop dispatch x3 "
             "(Pending) < gate < continuation < claim stage6 origin=1 < probe_after < stage2/3 < reprobe stage9 "
             "< destroys < token release < retired stage10 x2 < RESULT. before order = gate before ack < "
             "continuation < deferred stage4 < HOST_DEFERRED_OBSERVED < loop progress < HOST_YIELD_ACK < "
             "ack claim stage6 origin=2 < probe_after < ... same exactly-once/retired tail. inline order = "
             "query completed=False < bridge register enter < inline gate done < continuation enter same TID "
             "< deferred stage4 < register exit < probe_before < suspend/yield return < ack claim origin=2 < "
             "... tail. fastcompleted/obtain controls have NO CORO_PROBE lines and earn no handoff credit; "
             "no migration credit is claimed for any step-30 run (migration proof remains step 29).\n")
print("handoff-summary.log: written")

# --- same-executable handoff predicate receipts --------------------------------
regression_summary = []
for tag, mode, logname, expect_rc in [
    ("after-001", "after", "run-after-001.log", 0),
    ("after-seed0", "after", "run-after-seed0.log", 0),
    ("before-001", "before", "run-before-001.log", 0),
    ("before-seed0", "before", "run-before-seed0.log", 0),
    ("inline-001", "inline", "run-inline-001.log", 0),
    ("inline-seed10", "inline", "run-inline-seed10.log", 0),
    ("fastcompleted-001", "after", "run-fastcompleted-001.log", 1),
    ("obtain-001", "after", "run-obtain-001.log", 1),
]:
    rc, out, _ = run(["python3", PREDICATE, mode, LOGS + "/" + logname],
                     f"regression-{tag}.log", timeout=60,
                     extra=f"predicate mode={mode} trace={logname} expected_exit={expect_rc}\n")
    line = (out or "").strip().splitlines()[0] if (out or "").strip() else ""
    regression_summary.append((tag, mode, logname, rc, expect_rc, line))
    if rc != expect_rc:
        failures.append(f"predicate-{tag}")
with open(os.path.join(LOGS, "regression-handoff-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-executable handoff predicate receipts recorded_utc={now()}\n")
    for tag, mode, logname, rc, expect_rc, line in regression_summary:
        fh.write(f"case={tag} mode={mode} trace={logname} exit={rc} expected_exit={expect_rc} {line}\n")
    fh.write("note: pending traces accepted (exit 0) under their mode; fastcompleted/obtain controls "
             "rejected (exit 1) under the after mode, for missing probes/claim/orderings -- the fastcompleted "
             "trace prints result=42, so acceptance cannot be an artifact of the result value alone.\n")
print("regression-handoff-summary.log: written")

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
                    WORK + "/fast.o", WORK + "/libhandoffawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")
    if not ok:
        failures.append(f"sens-build-{name}")
        return None
    rc, out, _ = run([PENDING_HOST, mode, WORK + "/libhandoffawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\n")
    expected = "RESULT=OK " if mode == "after" else "RESULT=OK_NO_CALL "
    if rc != 0 or expected not in (out + " "):
        failures.append(f"sens-run-{name}")
    dest = os.path.join(PRES, name)
    os.makedirs(dest, exist_ok=True)
    for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libhandoffawait.so", "fast-capability.json"):
        shutil.copyfile(os.path.join(WORK, fn), os.path.join(dest, fn))
    return out


sens_call_out = sens_variant("call", CALL_SRC, "after")
sens_nocall_out = sens_variant("nocall", NOCALL_SRC, "nocall")

with open(os.path.join(LOGS, "sensitivity-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-path sensitivity summary recorded_utc={now()}\n")
    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libhandoffawait.so; host <mode> <work>/libhandoffawait.so 7 (same pending-fixture host binary both variants). "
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
        for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libhandoffawait.so", "fast-capability.json"):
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
                     ("fixture_inline_dll", FIXTURE_INLINE_DLL),
                     ("descriptor", DESCRIPTOR)]:
        fh.write(f"{label} sha256={sha(p) if os.path.isfile(p) else 'MISSING'} "
                 f"size={os.path.getsize(p) if os.path.isfile(p) else 0}\n")
    fh.write(open(DESCRIPTOR, encoding="utf-8").read() if os.path.isfile(DESCRIPTOR) else "")
    if os.path.isfile(CAPREPORT):
        fh.write("--- capability report (canonical) ---\n")
        fh.write(open(CAPREPORT, encoding="utf-8").read())
    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-inline-out",
                 "host-completed-out", "host-pending-out", "host-inline-out", "inspector-out")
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
