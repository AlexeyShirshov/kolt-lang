#!/usr/bin/env python3
"""Step 38 runner: accepted completed fast path (canonical mode=fastcompleted)
and accepted pending direct-resume path (canonical mode=after) on one
generated library from the actual .kolt source with the byte-identical
step37 compiler/bridge, PLUS a quiet repeated-operation cost host on the
SAME library measuring, per confirmed successful operation through
cleanup: process-wide precise managed allocation delta (GC total
allocated bytes), rooted-handle creations, bridge ABI callback counts,
managed->native entry counts (generated path vs host protocol), and
continuation thread coverage. Obtain-only series on both fixtures with
the same quiet host are the comparable baselines for the added await
contribution. Every run gets its own log under logs/ with argv/cwd/exit/
stdout/stderr and UTC start/end; pinned user-local LLVM 14 by absolute
path with the recorded LD_LIBRARY_PATH. Exit 0 iff all required runs
behave as recorded in the log extras."""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step38"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_cost_native.py"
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
CAPREPORT = BUILD + "/costawait-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"
COST_COMPLETED_HOST = BUILD + "/host-cost-completed-out/CostCompletedHost"
COST_PENDING_HOST = BUILD + "/host-cost-pending-out/CostPendingHost"
LIB = BUILD + "/libcostawait.so"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP37 = WT + "/.pdca/issue-104-105/rv1/step37"
PROCESSES_PER_MODE = 200
COST_DIR = "cost-runs"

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
    ("env-llvm-config-version.log", [LLVM_CONFIG, "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

# --- tool identity (pinned user-local LLVM 14 absolute paths) ---
with open(os.path.join(LOGS, "env-tool-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_CONFIG),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH={LD_PATH}\n")
    fh.write("note: pinned user-local LLVM 14; extracted tools need LD_LIBRARY_PATH above; own binaries carry rpath where applicable\n")

STEP37_PINS = {
    "compiler/kolt_multi_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
    "observation-step37.md": "eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40",
    "bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
    "host/Program.cs": "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
with open(os.path.join(LOGS, "step37-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step37 pins recorded_utc={now()}\n")
    for rel, want in STEP37_PINS.items():
        got = sha(os.path.join(STEP37, rel))
        ok = got == want
        fh.write(f"{rel} sha256={got} expected={want} match={ok}\n")
        if not ok:
            failures.append(f"step37-pin-{rel}")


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

if dotnet_build(STEP + "/inspector/Step38Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step38Inspector"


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
if dotnet_build(STEP + "/host-cost-completed/CostCompletedHost.csproj",
                BUILD + "/host-cost-completed-out", "build-host-cost-completed.log") != 0 \
        or not os.path.isfile(COST_COMPLETED_HOST):
    failures.append("build-host-cost-completed")
if dotnet_build(STEP + "/host-cost-pending/CostPendingHost.csproj",
                BUILD + "/host-cost-pending-out", "build-host-cost-pending.log") != 0 \
        or not os.path.isfile(COST_PENDING_HOST):
    failures.append("build-host-cost-pending")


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
    rc, _, _ = run([LLVM_OBJDUMP, "-d", lib], f"objdump-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-lib-{tag}")
        ok = False
    return ok


def result_line_of(out):
    for ln in (out or "").splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    # --- canonical single-operation controls on the same library ---
    rc, out, err = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                       "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical completed fast path (accepted step28+/step37 mode=fastcompleted): already-completed Task, no suspension, no registration/claim; expected RESULT=OK result via bridges 1/1/1/1")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK " in (rl + " ") and "mode=fastcompleted" in rl
          and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
          and "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True" in out
          and "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35" in out
          and "CORO_PROBE_BEFORE" not in out and "CLR_CONTINUATION_ENTER" not in out
          and "bridgeRegister=0" in out)
    summary.append(("fastcompleted-seed7", rc, rl, ok))
    if not ok:
        failures.append("run-fastcompleted-001")

    rc, out, err = run([CANCEL_HOST, "after", LIB, "7"],
                       "run-after-seed7.log", timeout=60, env=ENV_DOTNET,
                       extra="canonical pending direct-resume path (accepted mode=after): genuine suspension after confirmed yield+ack, gate completion, direct CLR continuation -> native trampoline resume exactly once; expected RESULT=OK result=42 claim=1")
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
                       extra="canonical Task-only obtain control in same module (cancel fixture): read_async only, bridges 1/0/0/0/0/0, host internal release exactly once")
    rl = result_line_of(out)
    ok = (rc == 0 and "RESULT=OK" in rl and "mode=obtain" in rl
          and "CHECK_FAIL" not in out and err == "")
    summary.append(("obtain", rc, rl, ok))
    if not ok:
        failures.append("run-obtain-001")

    # --- quiet single-operation-per-process cost series on the same library ---
    # Accepted bridge envelope: one token cycle per process (step28 limit;
    # first in-process loop attempt preserved in logs/first-failed-loop/).
    cost_dir = os.path.join(LOGS, COST_DIR)
    os.makedirs(cost_dir, exist_ok=True)
    series = [
        ("await-completed", COST_COMPLETED_HOST,
         "completed fixture: generated caller over already-completed Task<int> (Task.FromResult(35)); no suspension/registration; seed=7 result 42; 30 obtain warmups + direct callback warmups before snapshot, excluded"),
        ("await-pending", COST_PENDING_HOST,
         "pending fixture (TCS gate): generated caller suspends genuinely on loop-owner A, ack, gate completes 35, direct CLR continuation->native trampoline resume on pool thread; seed=7 result 42; warmup as above, excluded"),
        ("obtain-completed", COST_COMPLETED_HOST,
         "obtain-only baseline, completed fixture: generated obtainTask + host-internal release; comparable obtaining segment"),
        ("obtain-pending", COST_PENDING_HOST,
         "obtain-only baseline, pending fixture: generated obtainTask (still pending) + host-internal release; comparable obtaining segment"),
    ]
    cost_rows = {}
    for mode, host, extra in series:
        vals = []
        confirmed = 0
        mode_failures = []
        for i in range(PROCESSES_PER_MODE):
            logname = f"cost-{mode}-{i:03d}.log"
            rc, out, err = run([host, mode, LIB, "7"], logname, timeout=120, env=ENV_DOTNET,
                               extra=f"cost single-op process {i} mode={mode} seed=7 expected RESULT=OK confirmed=1 ({extra})")
            # move log into cost-runs subdir (keep argv/evidence identical)
            src_log = os.path.join(LOGS, logname)
            dst_log = os.path.join(cost_dir, logname)
            if os.path.isfile(src_log):
                with open(src_log, encoding="utf-8") as fh:
                    content = fh.read()
                with open(dst_log, "w", encoding="utf-8") as fh:
                    fh.write(content)
                os.remove(src_log)
            rl = result_line_of(out)
            sl = next((ln for ln in (out or "").splitlines() if ln.startswith("SERIES ")), "")
            gv = fld(sl, "gcDeltaBytes")
            ok = (rc == 0 and rl.startswith("RESULT=OK ") and err == ""
                  and fld(sl, "confirmed") == "1" and fld(sl, "liveRootsEnd") == "0"
                  and fld(sl, "warmupConfirmed") == "30" and gv is not None
                  and "CHECK_FAIL" not in out and "Unhandled exception" not in out)
            if ok:
                confirmed += 1
                vals.append(int(gv))
            else:
                mode_failures.append((i, rc, rl))
        vals_sorted = sorted(vals)
        cost_rows[mode] = vals
        summary.append((f"cost-{mode}", 0 if confirmed == PROCESSES_PER_MODE else 1,
                        f"confirmed={confirmed}/{PROCESSES_PER_MODE} gcMin={vals_sorted[0] if vals else '-'} gcMedian={vals_sorted[len(vals_sorted)//2] if vals else '-'} gcMax={vals_sorted[-1] if vals else '-'}", confirmed == PROCESSES_PER_MODE))
        if confirmed != PROCESSES_PER_MODE:
            failures.append(f"cost-{mode}")
            for i, rc, rl in mode_failures[:5]:
                print(f"  cost failure mode={mode} i={i} exit={rc} {rl}")

    with open(os.path.join(LOGS, "cost-summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step38 canonical + cost summary recorded_utc={now()}\n")
        fh.write(f"processesPerMode={PROCESSES_PER_MODE} warmupObtainsPerProcess=30 (excluded by snapshot)\n")
        for name, rc, rl, ok in summary:
            fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
        fh.write("note: per-process logs under logs/cost-runs/; denominators are confirmed successful single operations after warmup; startup/compile excluded by in-process snapshot\n")
        for mode, vals in cost_rows.items():
            if vals:
                sv = sorted(vals)
                fh.write(f"costvals mode={mode} n={len(vals)} min={sv[0]} median={sv[len(sv)//2]} max={sv[-1]} mean={sum(sv)/len(sv):.3f} distinct={len(set(sv))}\n")

    # --- tampered / missing descriptor rejections (semantic probes) ---
    probes = []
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
        fh.write(f"# step38 binding probes recorded_utc={now()}\n")
        for name, rc, has_diag, exists_after in probes:
            fh.write(f"{name} exit={rc} diag={has_diag} output_exists_after={exists_after}\n")
            if rc == 0 or exists_after:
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
