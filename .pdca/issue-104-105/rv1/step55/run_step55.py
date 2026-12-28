#!/usr/bin/env python3
"""Step 55 runner: canonical controls (fastcompleted/after/obtain/fault/
cancel) plus two pending-Task outcome runs on the Step 55 two-channel
async ABI (kolt_async_outcome.py + accepted Step 39 bridge, byte-identical):
seed -2147483640 gate -7 -> payload -2147483647, and seed -2147483648
gate 0 -> payload -2147483648, each classified success only by the separate
outcome channel (0), with deferred ack (outcome 1/dummy 0) before the gate
and retired probes (outcome 2/dummy 0) after closure. Every run gets its
own log under logs/ with argv/cwd/exit/stdout/stderr and UTC start/end;
pinned user-local LLVM 14 by absolute path with recorded LD_LIBRARY_PATH.
Exit 0 iff all required runs behave as recorded."""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step55"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_async_outcome.py"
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
CAPREPORT = BUILD + "/async-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"
LIB = BUILD + "/libasyncoutcome.so"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP39 = WT + "/.pdca/issue-104-105/rv1/step39"
STEP52 = WT + "/.pdca/issue-104-105/rv1/step52"
STEP53 = WT + "/.pdca/issue-104-105/rv1/step53"
STEP54 = WT + "/.pdca/issue-104-105/rv1/step54"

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
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-llvm-config-version.log", [LLVM_BIN + "/llvm-config", "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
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

STEP39_PINS = {
    "compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    "bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    "observation-step39.md": "e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0",
    "host/Program.cs": "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
    "inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
}
STEP52_PINS = {
    "observation-step52.md": "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044",
}
STEP53_PINS = {
    "observation-step53.md": "495d4356c5c3ce8567b7f9d581be2a64019865f647346d225267ca28e35da5b5",
}
STEP54_PINS = {
    "observation-step54.md": "1cbdb2b0d112f51006033f20ce54aac2dd76ada22cee1649c0fe3d199f54eeff",
}
with open(os.path.join(LOGS, "predecessor-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# predecessor pins recorded_utc={now()}\n")
    for root, pins, label in [(STEP39, STEP39_PINS, "step39"), (STEP52, STEP52_PINS, "step52"),
                              (STEP53, STEP53_PINS, "step53"), (STEP54, STEP54_PINS, "step54")]:
        for rel, want in pins.items():
            p = os.path.join(root, rel)
            got = sha(p) if os.path.isfile(p) else "MISSING"
            ok = got == want
            fh.write(f"{label}/{rel} sha256={got} expected={want} match={ok}\n")
            if not ok:
                failures.append(f"{label}-pin-{rel}")
    fh.write("step55 bridge == step39 bridge (byte-identical copy, pinned above vs step39 and by step55 file hash in observation)\n")
    fh.write(f"step55/bridge/bridge.c sha256={sha(BRIDGE)} match_step39={sha(BRIDGE) == STEP39_PINS['bridge/bridge.c']}\n")
    if sha(BRIDGE) != STEP39_PINS["bridge/bridge.c"]:
        failures.append("step55-bridge-differs-from-step39")


def dotnet_build(proj, outdir, logname):
    return run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)[0]


FIXTURE_DLL = {}
for tag in ("completed", "pending", "cancel"):
    if dotnet_build(STEP + f"/fixture-{tag}/InteropProbe.csproj",
                    BUILD + f"/fixture-{tag}-out", f"build-fixture-{tag}.log") != 0:
        failures.append(f"build-fixture-{tag}")
    dll = BUILD + f"/fixture-{tag}-out/InteropProbe.dll"
    FIXTURE_DLL[tag] = dll
    if not os.path.isfile(dll):
        failures.append(f"fixture-{tag}-dll-missing")

if dotnet_build(STEP + "/inspector/Step55Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step55Inspector"


def resolve_blob(out):
    m = re.search(r"SignatureBlobHex=([0-9A-Fa-f]+)", out or "")
    if not m:
        return None
    blob = m.group(1).lower()
    coded = int(blob[8:10], 16)
    kind, row = coded & 3, coded >> 2
    refs = {}
    for rm in re.finditer(r"TypeRefRow=(\d+) Name=(\S+) Namespace=(\S+)", out or ""):
        refs[int(rm.group(1))] = (rm.group(2), rm.group(1))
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


resolved = {tag: inspect(FIXTURE_DLL[tag], f"metadata-inspector-{tag}.log")
            for tag in ("completed", "pending", "cancel")}
resolved_step24 = inspect(STEP24 + "/fixture/out/InteropProbe.dll",
                          "metadata-inspector-step24.log")
rc_ = resolved["completed"]
blob_completed = rc_[0] if rc_ else None
descriptor = {
    "assemblyName": "InteropProbe",
    "type": "InteropProbe.Reader",
    "method": "ReadAsync",
    "isStatic": True,
    "genericParameterCount": 0,
    "signatureBlobHex": blob_completed,
    "returnCodedKind": rc_[1] if rc_ else None,
    "returnTypeRefRow": rc_[2] if rc_ else None,
    "returnTypeRefName": rc_[3] if rc_ else None,
    "returnTypeRefNamespace": rc_[4] if rc_ else None,
    "returnGenericArgElementType": rc_[5] if rc_ else None,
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
print(f"metadata-descriptor.json written blob={blob_completed}")


def _identity(r):
    return (r[1], r[3], r[4], r[5]) if r else None


with open(os.path.join(LOGS, "metadata-blob-compare.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# metadata blob compare recorded_utc={now()}\n")
    for tag in ("completed", "pending", "cancel"):
        fh.write(f"{tag}_fixture_blob={resolved[tag]}\n")
    fh.write(f"step24_fixture_blob={resolved_step24}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local.\n")
    for tag in ("completed", "pending", "cancel"):
        fh.write(f"resolved_{tag}={_identity(resolved[tag])}\n")
    fh.write(f"resolved_step24={_identity(resolved_step24)}\n")
    all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)
                 for t in ("completed", "pending", "cancel"))
    fh.write(f"all_resolved_equal={all_eq}\n")
    for tag in ("completed", "pending", "cancel"):
        p = FIXTURE_DLL[tag]
        fh.write(f"{tag}_dll_sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"step24_dll_sha256={sha(STEP24 + '/fixture/out/InteropProbe.dll')}\n")
EXPECTED_IDENTITY = (1, "Task`1", "System.Threading.Tasks", "08")
if not all_eq or _identity(resolved_step24) != EXPECTED_IDENTITY:
    failures.append("metadata-resolved-identity-mismatch")

if dotnet_build(STEP + "/host-completed/MigrationCompletedHost.csproj",
                BUILD + "/host-completed-out", "build-host-completed.log") != 0 \
        or not os.path.isfile(COMPLETED_HOST):
    failures.append("build-host-completed")
if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")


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
    rc, _, _ = run([LLVM_OBJDUMP, "-d", obj], f"objdump-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-{tag}")
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    "-shared", "-fPIC", BRIDGE, obj, "-o", lib],
                   f"link-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(lib):
        failures.append(f"link-{tag}")
        return False
    rc, _, _ = run([LLVM_NM, "-D", lib], f"nm-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"nm-lib-{tag}")
    rc, _, _ = run([LLVM_OBJDUMP, "-d", lib], f"objdump-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-lib-{tag}")
    return ok


def result_line_of(out):
    for ln in (out or "").splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def order_of(out, *markers):
    idx = []
    for mk in markers:
        i = (out or "").find(mk)
        idx.append(i)
    return idx


def pending_common_problems(out, seed, gate):
    """Shared linkage checks for a pending after-mode run (outcome ABI)."""
    problems = []
    expected = seed + gate  # python ints unbounded; values here fit i32 by construction
    rl = result_line_of(out)
    ack_line = next((ln for ln in (out or "").splitlines() if ln.startswith("HOST_ACK_RETURN ")), "")
    if fld(ack_line, "ack_outcome") != "1" or fld(ack_line, "ack_payload") != "0" \
            or fld(ack_line, "acked") != "1" or fld(ack_line, "outcome") != "0" \
            or fld(ack_line, "claim") != "0":
        problems.append(f"ack line: {ack_line[:220]}")
    cont_line = next((ln for ln in (out or "").splitlines() if ln.startswith("CLR_CONTINUATION_AFTER_TRAMPOLINE ")), "")
    if fld(cont_line, "trampoline_result") != str(expected) or fld(cont_line, "trampoline_outcome") != "0":
        problems.append(f"continuation trampoline line payload/outcome: {cont_line[:220]} expected {expected}/0")
    if "TASK_RESULT_EXTRACT " in (out or ""):
        ex = next(ln for ln in out.splitlines() if ln.startswith("TASK_RESULT_EXTRACT "))
        if fld(ex, "result") != str(gate):
            problems.append(f"extract result != gate {gate}: {ex[:200]}")
    if f"RESUME_TRACE stage=2 " in (out or ""):
        st2 = next(ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=2 "))
        if fld(st2, "result") != str(expected):
            problems.append(f"stage2 result != expected {expected}: {st2[:240]}")
    else:
        problems.append("no RESUME_TRACE stage=2")
    if fld(rl, "result") != str(expected) or fld(rl, "seed") != str(seed) \
            or fld(rl, "gateValue") != str(gate) or fld(rl, "cont_outcome") != "0" \
            or fld(rl, "cont_payload") != str(expected) or fld(rl, "ack_outcome") != "1" \
            or fld(rl, "ack_payload") != "0" or fld(rl, "claim") != "1" \
            or fld(rl, "resume_count") != "1" or fld(rl, "destroys") != "2" \
            or fld(rl, "tokenRelease") != "1/0" \
            or fld(rl, "retiredResumeOutcome") != "2" or fld(rl, "retiredResume") != "0" \
            or fld(rl, "retiredAck") != "2" or fld(rl, "retiredAckPayload") != "0":
        problems.append(f"RESULT fields: {rl[:320]}")
    # ordering: yield ack (deferred) strictly before gate extract/continuation
    ia, ie, ic = order_of(out, "HOST_ACK_RETURN ", "TASK_RESULT_EXTRACT ", "CLR_CONTINUATION_ENTER ")
    if not (ia >= 0 and ic > ia and ie > ic):
        problems.append(f"ordering ack<continuation<extract idx={ia}/{ic}/{ie}")
    # exactly one continuation enter / after, one extract
    if (out or "").count("CLR_CONTINUATION_ENTER ") != 1 or (out or "").count("TASK_RESULT_EXTRACT ") != 1:
        problems.append("continuation/extract counts != 1")
    return problems


summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    summary.append((f"pre-ir-sha256={sha(BUILD + '/migrationawait.ll')}", 0, "recorded", True))
    summary.append((f"lowered-ir-sha256={sha(BUILD + '/migrationawait-lowered.ll')}", 0, "recorded", True))

    rc, out, err = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                       "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical completed fast path on step-55 two-channel ABI/bridge: already-completed Task, no suspension/registration, result 42 claim=0, retired probes outcome=2")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK " in (rl + " ") and "mode=fastcompleted" in rl
          and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
          and "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True" in out
          and "CORO_PROBE_BEFORE" not in out and "CLR_CONTINUATION_ENTER" not in out
          and "bridgeRegister=0" in out
          and fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredResume") == "0"
          and fld(rl, "retiredAck") == "2")
    summary.append(("fastcompleted-seed7", rc, rl, ok))
    if not ok:
        failures.append("run-fastcompleted-001")

    runs_after = [
        ("run-after-seed7.log", 7, 35),
        ("run-outcome-minus2147483647.log", -2147483640, -7),
        ("run-outcome-minus2147483648.log", -2147483648, 0),
    ]
    for logname, seed, gate in runs_after:
        extra = (f"step55 pending direct-resume: genuine suspension after confirmed yield+ack (ack outcome=1 dummy payload 0, "
                 f"no premature resume), gate CompletePending({gate}), direct CLR continuation -> native trampoline "
                 f"publishes payload {seed + gate} with outcome=0 (seed {seed} saved in frame), exactly one resume, "
                 f"post-closure retired probes outcome=2 dummy payload 0 with counters unchanged")
        argv = [CANCEL_HOST, "after", LIB, str(seed)] + ([] if gate == 35 else [str(gate)])
        rc, out, err = run(argv, logname, timeout=60, env=ENV_DOTNET, extra=extra)
        rl = result_line_of(out)
        problems = pending_common_problems(out, seed, gate)
        ok = (rc == 0 and rl.startswith("RESULT=OK ") and "mode=after" in rl
              and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
              and "CONTINUATION_REGISTERED" in out and "HOST_ACK_RETURN " in out
              and "CLR_CONTINUATION_ENTER" in out and "RESUME_TRACE stage=13" in out
              and not problems)
        summary.append((f"after-seed{seed}-gate{gate}", rc, rl + (f" problems={problems[:3]}" if problems else ""), ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:5]:
                print(f"  problem {logname}: {p}")

    for mode, logname, extra in [
        ("fault", "run-fault-seed7.log",
         "step55 fault control: ack deferred (outcome=1), FaultPending, resume segment fault branch publishes payload -987654321 with protocol outcome=0 and outcomeKind=2, no Task.Result access"),
        ("cancel", "run-cancel-seed7.log",
         "step55 cancel control: ack deferred (outcome=1), RequestCancelPending terminal Canceled, resume segment cancel branch publishes payload -987654322 with protocol outcome=0 and outcomeKind=3, no Task.Result access"),
    ]:
        rc, out, err = run([CANCEL_HOST, mode, LIB, "7"], logname, timeout=60, env=ENV_DOTNET, extra=extra)
        rl = result_line_of(out)
        expect_payload = "-987654321" if mode == "fault" else "-987654322"
        expect_kind = "2" if mode == "fault" else "3"
        ok = (rc == 0 and rl.startswith("RESULT=OK ") and f"mode={mode}" in rl
              and fld(rl, "result") == expect_payload and fld(rl, "outcomeKind") == expect_kind
              and fld(rl, "cont_outcome") == "0" and fld(rl, "cont_payload") == expect_payload
              and fld(rl, "ack_outcome") == "1" and fld(rl, "claim") == "1"
              and fld(rl, "retiredResumeOutcome") == "2"
              and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == "")
        summary.append((f"{mode}-seed7", rc, rl, ok))
        if not ok:
            failures.append(f"run-{logname}")

    rc, out, err = run([CANCEL_HOST, "obtain", LIB],
                       "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical Task-only obtain control on step-55 bridge/lib: read_async only")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK" in rl and "mode=obtain" in rl
          and "CHECK_FAIL" not in out and err == "")
    summary.append(("obtain", rc, rl, ok))
    if not ok:
        failures.append("run-obtain-001")

    with open(os.path.join(LOGS, "summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step55 canonical + outcome summary recorded_utc={now()}\n")
        for name, rc, rl, ok in summary:
            fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
        fh.write(f"libasyncoutcome_sha256={sha(LIB)}\n")
        fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
        fh.write(f"compiler_sha256={sha(COMPILER)}\n")
        fh.write(f"host_sha256={sha(STEP + '/host/Program.cs')}\n")

    probes = []
    for pth in (BUILD + "/migrationawait-tampered.ll", BUILD + "/migrationawait-nometadata.ll"):
        if os.path.isfile(pth):
            os.remove(pth)
    rc, out, err = run(["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                        BUILD + "/migrationawait-tampered.ll", "--metadata",
                        BUILD + "/metadata-descriptor-TAMPERED.json"],
                       "compile-tampered-metadata.log", timeout=60)
    probes.append(("tampered-descriptor", rc, "unsupported" in err or "mismatch" in err,
                   os.path.exists(BUILD + "/migrationawait-tampered.ll")))
    rc, out, err = run(["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                        BUILD + "/migrationawait-nometadata.ll"],
                       "compile-no-metadata.log", timeout=60)
    probes.append(("no-descriptor", rc, "unsupported" in err or "metadata" in err,
                   os.path.exists(BUILD + "/migrationawait-nometadata.ll")))
    with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step55 binding probes recorded_utc={now()}\n")
        for name, rc, has_diag, exists_after in probes:
            fh.write(f"{name} exit={rc} diag={has_diag} output_exists_after={exists_after}\n")
            if rc == 0 or not has_diag or exists_after:
                failures.append(f"probe-{name}")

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
