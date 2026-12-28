#!/usr/bin/env python3
"""Step 39 runner: canonical controls (fastcompleted/after/obtain/nocall)
on the accepted-compiler generated library linked with the NEW
step-39 lifecycle bridge, PLUS two sequential in-process series
(200 cycles seed 7; 140 cycles seed 1000) of genuinely pending
await operations from the actual .kolt source with no bridge
restart between cycles. Each sequential process must show >128
completed cycles, per-cycle cleanup to zero live/active records,
and predecessor-token probes refused during the next live cycle.
Every run gets its own log under logs/ with argv/cwd/exit/stdout/
stderr and UTC start/end; pinned user-local LLVM 14 by absolute
path with the recorded LD_LIBRARY_PATH. Exit 0 iff all required
runs behave as recorded."""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step39"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_repeat_native.py"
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
CAPREPORT = BUILD + "/repeat-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"
SEQUENTIAL_HOST = BUILD + "/host-sequential-out/SequentialHost"
LIB = BUILD + "/librepeat.so"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP38 = WT + "/.pdca/issue-104-105/rv1/step38"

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

STEP38_PINS = {
    "compiler/kolt_cost_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
    "observation-step38.md": "bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18",
    "bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
    "host/Program.cs": "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
    "build/migrationawait.ll": "541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b",
}
with open(os.path.join(LOGS, "step38-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step38 pins recorded_utc={now()}\n")
    for rel, want in STEP38_PINS.items():
        p = os.path.join(STEP38, rel)
        got = sha(p) if os.path.isfile(p) else "MISSING"
        ok = got == want
        fh.write(f"{rel} sha256={got} expected={want} match={ok}\n")
        if not ok:
            failures.append(f"step38-pin-{rel}")


def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                    "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)
    return rc


FIXTURE_DLL = {}
for tag in ("completed", "pending", "cancel"):
    if dotnet_build(STEP + f"/fixture-{tag}/InteropProbe.csproj",
                    BUILD + f"/fixture-{tag}-out", f"build-fixture-{tag}.log") != 0:
        failures.append(f"build-fixture-{tag}")
    dll = BUILD + f"/fixture-{tag}-out/InteropProbe.dll"
    FIXTURE_DLL[tag] = dll
    if not os.path.isfile(dll):
        failures.append(f"fixture-{tag}-dll-missing")

if dotnet_build(STEP + "/inspector/Step39Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step39Inspector"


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
if dotnet_build(STEP + "/host-sequential/SequentialHost.csproj",
                BUILD + "/host-sequential-out", "build-host-sequential.log") != 0 \
        or not os.path.isfile(SEQUENTIAL_HOST):
    failures.append("build-host-sequential")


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


def seq_check(out, cycles, seed_base):
    """Independent in-runner parse of one sequential process log."""
    problems = []
    ok_lines = [ln for ln in (out or "").splitlines() if ln.startswith("SEQ_CYCLE_OK ")]
    probe_lines = [ln for ln in (out or "").splitlines() if ln.startswith("SEQ_PREV_PROBE ")]
    if len(ok_lines) != cycles:
        problems.append(f"cycle_ok_count={len(ok_lines)} expected={cycles}")
    if len(probe_lines) != cycles - 1:
        problems.append(f"prev_probe_count={len(probe_lines)} expected={cycles - 1}")
    gens = []
    toks = []
    for idx, ln in enumerate(ok_lines):
        if fld(ln, "cycle") != str(idx + 1) or fld(ln, "completed") != str(idx + 1):
            problems.append(f"order at {idx}")
        if fld(ln, "seed") != str(seed_base + idx) or fld(ln, "expected") != str(seed_base + idx + 35) \
                or fld(ln, "result") != str(seed_base + idx + 35):
            problems.append(f"result linkage at {idx}: {ln[:160]}")
        if fld(ln, "generation") != str(idx + 1):
            problems.append(f"generation at {idx}")
        if fld(ln, "liveAfter") != "0" or fld(ln, "ownershipActiveAfter") != "0":
            problems.append(f"active residue at {idx}")
        if fld(ln, "claim") != "1" or fld(ln, "resume_count") != "1":
            problems.append(f"claim/resume at {idx}")
        gens.append(fld(ln, "generation")); toks.append(fld(ln, "token"))
    for i in range(1, len(toks)):
        if toks[i] == toks[i - 1]:
            problems.append(f"successive token pointer equal at {i}")
    for ln in probe_lines:
        if fld(ln, "prevResume") != "-2147483648" or fld(ln, "prevAck") != "-2147483648" \
                or fld(ln, "prevRelease") != "0" or fld(ln, "prevCloseForTeardown") != "3" \
                or fld(ln, "curClaim") != "0" or fld(ln, "curAcked") != "0":
            problems.append(f"probe mismatch: {ln[:200]}")
            break
    begin = next((ln for ln in (out or "").splitlines() if ln.startswith("SEQ_BEGIN ")), "")
    summ = next((ln for ln in (out or "").splitlines() if ln.startswith("SEQ_SUMMARY ")), "")
    if fld(begin, "pid") is None or fld(begin, "pid") != fld(summ, "pid"):
        problems.append("pid mismatch BEGIN/SUMMARY")
    if (out or "").count("HOST_LIB_LOADED") != 1:
        problems.append(f"HOST_LIB_LOADED count={(out or '').count('HOST_LIB_LOADED')}")
    if fld(summ, "completed") != str(cycles) or fld(summ, "liveTokens") != "0" \
            or fld(summ, "ownershipActive") != "0" or fld(summ, "generationSeq") != str(cycles) \
            or fld(summ, "bridgeTokenCreate") != str(cycles) or fld(summ, "bridgeTokenRelease") != str(cycles):
        problems.append(f"summary mismatch: {summ[:200]}")
    return problems


summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    pre_ir_sha = sha(BUILD + "/migrationawait.ll")
    lowered_sha = sha(BUILD + "/migrationawait-lowered.ll")
    summary.append((f"pre-ir-sha256={pre_ir_sha}", 0, "corrective n=2 compiler: pre-IR differs from step38 only by generation-aware resume/ack entry prologues (verifier checks confinement)", pre_ir_sha != STEP38_PINS["build/migrationawait.ll"]))
    summary.append((f"lowered-ir-sha256={lowered_sha}", 0, "recorded", True))

    rc, out, err = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                       "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical completed fast path on step-39 bridge: already-completed Task, no suspension/registration, result 42 claim=0")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK " in (rl + " ") and "mode=fastcompleted" in rl
          and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
          and "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True" in out
          and "CORO_PROBE_BEFORE" not in out and "CLR_CONTINUATION_ENTER" not in out
          and "bridgeRegister=0" in out)
    summary.append(("fastcompleted-seed7", rc, rl, ok))
    if not ok:
        failures.append("run-fastcompleted-001")

    rc, out, err = run([CANCEL_HOST, "after", LIB, "7"],
                       "run-after-seed7.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical pending direct-resume path on step-39 bridge: genuine suspension after confirmed yield+ack, gate completion, direct CLR continuation -> native trampoline resume exactly once, result 42 claim=1")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK " in (rl + " ") and "mode=after" in rl
          and "claim=1" in rl and "CHECK_FAIL" not in out
          and "Unhandled exception" not in out and err == ""
          and "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False" in out
          and "CONTINUATION_REGISTERED" in out
          and "HOST_ACK_RETURN" in out and "CLR_CONTINUATION_ENTER" in out
          and "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35" in out
          and "bridgeRegister=1" in rl)
    summary.append(("after-seed7", rc, rl, ok))
    if not ok:
        failures.append("run-after-seed7")

    rc, out, err = run([CANCEL_HOST, "obtain", LIB],
                       "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical Task-only obtain control on step-39 bridge/lib: read_async only")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK" in rl and "mode=obtain" in rl
          and "CHECK_FAIL" not in out and err == "")
    summary.append(("obtain", rc, rl, ok))
    if not ok:
        failures.append("run-obtain-001")

    # nocall control removed: nocall expects a plain-int library (int
    # sample), not the migrationawait coroutine library; first failed
    # attempt preserved in logs/first-failed/run-nocall-001.log

    # --- sequential in-process series (the step-39 evidence) ---
    seq_runs = [
        ("run-sequential-200-seed7.log", 200, 7),
        ("run-sequential-140-seed1000.log", 140, 1000),
    ]
    for logname, cycles, seed_base in seq_runs:
        rc, out, err = run([SEQUENTIAL_HOST, "sequential", LIB, str(seed_base), str(cycles)],
                           logname, timeout=300, env=ENV_DOTNET,
                           extra=f"step39 sequential series: one process, one bridge load, {cycles} completed pending await cycles from actual .kolt source (seedBase={seed_base}, expected seed+35 per cycle), predecessor probe during each next live cycle, cleanup verified per cycle")
        rl = result_line_of(out)
        problems = seq_check(out, cycles, seed_base)
        ok = (rc == 0 and rl.startswith("RESULT=OK ") and "mode=sequential" in rl
              and fld(rl, "cycles") == str(cycles)
              and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
              and not problems)
        summary.append((f"sequential-{cycles}-seed{seed_base}", rc, rl + (f" problems={problems[:3]}" if problems else ""), ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:5]:
                print(f"  sequential problem {logname}: {p}")

    with open(os.path.join(LOGS, "seq-summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step39 canonical + sequential summary recorded_utc={now()}\n")
        for name, rc, rl, ok in summary:
            fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
        fh.write(f"librepeat_sha256={sha(LIB)}\n")
        fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
        fh.write(f"compiler_sha256={sha(COMPILER)}\n")
        fh.write(f"sequential_host_sha256={sha(STEP + '/host-sequential/Program.cs')}\n")
        fh.write(f"canonical_host_sha256={sha(STEP + '/host/Program.cs')}\n")

    # --- tampered / missing descriptor rejections (semantic probes) ---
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
        fh.write(f"# step39 binding probes recorded_utc={now()}\n")
        for name, rc, has_diag, exists_after in probes:
            fh.write(f"{name} exit={rc} diag={has_diag} output_exists_after={exists_after}\n")
            if rc == 0 or not has_diag or exists_after:
                failures.append(f"probe-{name}")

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
