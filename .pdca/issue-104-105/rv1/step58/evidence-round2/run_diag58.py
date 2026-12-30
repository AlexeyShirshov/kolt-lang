#!/usr/bin/env python3
"""Step 58 corrective diagnostic runner (round 2: same seed-41 scenario
re-run on the CORRECTED build; the n=1 negative baseline is preserved
unchanged in evidence-round1/ and step58/n1-snapshots/).

Runs ONE isolated diagnostic call on the UNCHANGED frozen candidate
generated adapter (UnifiedFaultGenerated.dll from the candidate build)
and native library (libunifiedfault.so), with only the callback BODY
substituted by the evidence-only DiagProbe.BadMessageAdjust whose
seed-41 exception overrides Message with a getter that throws a second
distinguishable ordinary exception when read. The already-proven
FormatException/InvalidOperationException candidate runs are NOT
repeated; no candidate artifact is rebuilt or modified (bindings are
hashed before/after and must be identical).

The runner does NOT prejudge the outcome: it preserves the exact
command, bindings, versions/target, full trace and factual exit
status (including signal termination). Marker counts in the summary
are factual observations for the evidence report, not a containment
claim and not a verdict. Exit 0 iff bindings unchanged, builds ok,
and the single diagnostic run executed (any factual exit status).
"""
import datetime
import hashlib
import os
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP58 = WT + "/.pdca/issue-104-105/rv1/step58"
EV = STEP58 + "/evidence-round2"
LOGS = EV + "/logs"
RUNS = EV + "/runs"
BUILD = EV + "/build"
CAND_BUILD = STEP58 + "/build"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")
DOTNET = HOME + "/.dotnet/dotnet"
DIAG_FIXTURE_PROJ = EV + "/diag/DiagProbe.csproj"
DIAG_HOST_PROJ = EV + "/host/UnifiedFaultDiagHost.csproj"
DIAG_HOST_EXE = BUILD + "/host-out/UnifiedFaultDiagHost"
DIAG_HOST_DLL = BUILD + "/host-out/UnifiedFaultDiagHost.dll"
CAND_GEN_DLL = CAND_BUILD + "/generated-out/UnifiedFaultGenerated.dll"
CAND_LIB = CAND_BUILD + "/libunifiedfault.so"
INSPECTOR_EXE = CAND_BUILD + "/inspector-out/Step58Inspector"

# Candidate artifacts whose hashes must be identical before and after.
BINDINGS = [
    CAND_BUILD + "/generated/ManagedCaller.cs",
    CAND_BUILD + "/generated/UnifiedFaultGenerated.csproj",
    CAND_GEN_DLL,
    CAND_LIB,
    CAND_BUILD + "/host-out/libunifiedfault.so",
    CAND_BUILD + "/unifiedfault.ll",
    CAND_BUILD + "/unifiedfault-capability.json",
    STEP58 + "/compiler/kolt_unifiedfault_native.py",
    STEP58 + "/fixture/SyncProbe.cs",
    STEP58 + "/host/Program.cs",
    STEP58 + "/bridge/bridge.c",
    STEP58 + "/samples/unifiedfaultsync.kolt",
    STEP58 + "/observation-step58.md",
    STEP58 + "/do-report-step58.md",
    STEP58 + "/check-packet-step58-pending-attestation.md",
    STEP58 + "/check-receipt-step58-ready.md",
    STEP58 + "/logs/verify-step58.log",
]

os.makedirs(LOGS, exist_ok=True)
os.makedirs(RUNS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_HOST = dict(ENV_DOTNET)
ENV_HOST["LD_LIBRARY_PATH"] = (CAND_BUILD + ":" + CAND_BUILD + "/host-out:"
                               + CAND_BUILD + "/generated-out:" + LD_PATH)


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


def write_bindings(path, label):
    rows = []
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"# {label} recorded_utc={now()}\n")
        for p in BINDINGS:
            rel = os.path.relpath(p, WT)
            h = sha(p) if os.path.isfile(p) else "MISSING"
            rows.append((rel, h))
            fh.write(f"{rel} sha256={h} size={os.path.getsize(p) if os.path.isfile(p) else 'MISSING'}\n")
    return rows


failures = []

for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-git-status.log", ["git", "status", "--porcelain", "--untracked-files=all"], None),
    ("env-python-version.log", ["python3", "--version"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-dotnet-info.log", [DOTNET, "--info"], ENV_DOTNET),
    ("env-uname.log", ["bash", "-c", "uname -a; uname -m; grep -m1 'model name' /proc/cpuinfo; nproc"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    # env-git-status may legitimately be nonzero-dirty (frozen status
    # modified-uncommitted); only informational commands gate nothing.
    if rc != 0 and not name.startswith("env-git-status"):
        failures.append(name)

before = write_bindings(LOGS + "/bindings-before.log", "candidate bindings BEFORE")
with open(LOGS + "/env-tool-identity.log", "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("dotnet", DOTNET),
                     ("candidate-generated-dll", CAND_GEN_DLL),
                     ("candidate-libunifiedfault.so", CAND_LIB),
                     ("candidate-inspector", INSPECTOR_EXE)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH(host runs)={ENV_HOST['LD_LIBRARY_PATH']}\n")
    fh.write("note: diagnostic host references the already-built frozen candidate UnifiedFaultGenerated.dll directly (HintPath, no candidate rebuild) and loads candidate libunifiedfault.so via LD_LIBRARY_PATH above; only the callback body is evidence-only DiagProbe code\n")
    fh.write("note: Context7 /dotnet/runtime and codegraph were consulted in the Step 58 DO dispatch before the candidate code; this evidence round adds no new/changed reverse-P/Invoke or exception-boundary API (same generated adapter/delegate/GCHandle pattern, only the callback body exception type differs)\n")


def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                    "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)
    return rc


if dotnet_build(DIAG_FIXTURE_PROJ, BUILD + "/diag-out", "build-diag-fixture.log") != 0 \
        or not os.path.isfile(BUILD + "/diag-out/DiagProbe.dll"):
    failures.append("build-diag-fixture")
if dotnet_build(DIAG_HOST_PROJ, BUILD + "/host-out", "build-diag-host.log") != 0 \
        or not os.path.isfile(DIAG_HOST_EXE):
    failures.append("build-diag-host")

diag_gen_copy = BUILD + "/host-out/UnifiedFaultGenerated.dll"
gen_copy_matches = (os.path.isfile(diag_gen_copy) and os.path.isfile(CAND_GEN_DLL)
                    and sha(diag_gen_copy) == sha(CAND_GEN_DLL))
print(f"diag host generated-dll copy matches candidate dll: {gen_copy_matches}")
if not gen_copy_matches:
    failures.append("diag-generated-dll-binding")

if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(DIAG_HOST_DLL):
    rc, out, _ = run([INSPECTOR_EXE, DIAG_HOST_DLL, "il"],
                     "il-inspector-diaghost.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "UnifiedFaultGenerated.ManagedCaller.managedCaller" not in out \
            or "GetFunctionPointerForDelegate" not in out:
        failures.append("inspect-diaghost-il")

diag_rc = None
diag_out = ""
diag_err = ""
if os.path.isfile(DIAG_HOST_EXE) and os.path.isfile(CAND_LIB):
    diag_rc, diag_out, diag_err = run(
        [DIAG_HOST_EXE, "41"], "run-diag-seed41-badmessage.log",
        timeout=60, env=ENV_HOST, subsir=RUNS,
        extra="step58 corrective round2 SINGLE diagnostic rerun of the SAME seed-41 scenario on the CORRECTED candidate adapter/library (protected Message read): seed=41 -> DiagProbe.BadMessageAdjust throws BadMessageException whose overridden Message getter throws System.InvalidOperationException (second-exception-from-Message-getter-step58-diag) when read; n=1 negative baseline preserved in evidence-round1/ and n1-snapshots/; outcome recorded factually by this trace and exit only)")
else:
    failures.append("diag-run-inputs-missing")

after = write_bindings(LOGS + "/bindings-after.log", "candidate bindings AFTER")
bindings_unchanged = (before == after)
if not bindings_unchanged:
    failures.append("candidate-bindings-changed")
print(f"candidate bindings unchanged: {bindings_unchanged}")

markers = [
    "DIAG_FIXTURE_ENTER ",
    "DIAG_FIXTURE_THROW ",
    "CALLBACK_ADAPTER_ENTER ",
    "CALLBACK_ADAPTER_CATCH ",
    "DIAG_MESSAGE_GETTER_ATTEMPT ",
    "NATIVE_TRACE callId=1 stage=12 ",
    "NATIVE_TRACE callId=1 stage=13 ",
    "LINK5_MANAGED_CALLER_ERROR_RETURN ",
    "DIAG_CALLER_FAULT_OBSERVED ",
    "DIAG_CALLER_UNEXPECTED_OBSERVED ",
    "LOADER_RETURN ",
    "RESULT=DIAG_COMPLETED ",
    "CALLBACK_CLEARED ",
    "HANDLE_RELEASED ",
]
with open(LOGS + "/diag-summary.log", "w", encoding="utf-8") as fh:
    fh.write(f"# step58 corrective diagnostic summary (round 2) recorded_utc={now()}\n")
    fh.write("action=step58-callback-fault-diagnostic corrective-round2 (same seed-41 scenario; n=1 negative preserved)\n")
    fh.write(f"diag_run_exit={diag_rc} (factual; negative means terminated by signal, -6=SIGABRT -11=SIGSEGV)\n")
    fh.write(f"diag_run_stderr_empty={diag_err == ''} diag_run_stderr_chars={len(diag_err)}\n")
    fh.write(f"candidate_bindings_unchanged={bindings_unchanged}\n")
    fh.write(f"diag_generated_dll_copy_matches_candidate={gen_copy_matches}\n")
    fh.write(f"candidate_generated_dll_sha256={sha(CAND_GEN_DLL) if os.path.isfile(CAND_GEN_DLL) else 'MISSING'}\n")
    fh.write(f"candidate_libunifiedfault_sha256={sha(CAND_LIB) if os.path.isfile(CAND_LIB) else 'MISSING'}\n")
    fh.write(f"candidate_managedcaller_cs_sha256={sha(CAND_BUILD + '/generated/ManagedCaller.cs')}\n")
    fh.write(f"diag_fixture_cs_sha256={sha(EV + '/diag/DiagProbe.cs')}\n")
    fh.write(f"diag_host_cs_sha256={sha(EV + '/host/Program.cs')}\n")
    fh.write("marker_counts (factual presence in diag stdout; no verdict here):\n")
    for mk in markers:
        fh.write(f"count[{mk.strip()}]={(diag_out or '').count(mk)}\n")
    fh.write("note: already-proven Format/InvalidOperation candidate runs were NOT repeated; exactly one diagnostic run (seed 41) was executed in this round\n")

print(f"failures={failures}")
print(f"diag_run_exit={diag_rc}")
sys.exit(0 if not failures else 1)
