#!/usr/bin/env python3
"""Step 55 evidence-only round 1 runner: two targeted preservation runs
(step55-handoff-before-preservation, step55-handoff-inline-preservation)
of the Step 30 orderings against the UNCHANGED Step 55 candidate library
(build/libasyncoutcome.so, hash-pinned before use) via an evidence-only
harness adapted solely to the two-channel ABI + 9-callback registration.
Candidate sources/library are not modified and not rebuilt. Logs under
evidence-round1/logs/ with argv/cwd/exit/stdout/stderr and UTC times."""
import datetime
import hashlib
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step55"
EV = STEP + "/evidence-round1"
LOGS = EV + "/logs"
BUILD = EV + "/build"
LIB = STEP + "/build/libasyncoutcome.so"
LIB_SHA = "c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a"
COMPILER_SHA = "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf"
HOME = os.path.expanduser("~")
DOTNET = HOME + "/.dotnet/dotnet"
LLVM14 = HOME + "/.local/llvm-14"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")

os.makedirs(LOGS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)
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


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def result_line_of(out):
    for ln in (out or "").splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


failures = []
for name, argv, env in [
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-python-version.log", ["python3", "--version"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

# candidate binding: library/compiler hashes pinned and re-verified before runs
lib_sha = sha(LIB)
comp_sha = sha(STEP + "/compiler/kolt_async_outcome.py")
with open(os.path.join(LOGS, "candidate-binding.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# candidate binding recorded_utc={now()}\n")
    fh.write(f"lib={LIB}\nlib_sha256={lib_sha} expected={LIB_SHA} match={lib_sha == LIB_SHA}\n")
    fh.write(f"compiler={STEP}/compiler/kolt_async_outcome.py sha256={comp_sha} expected={COMPILER_SHA} match={comp_sha == COMPILER_SHA}\n")
    fh.write("note: evidence-only harness runs against this unchanged library; candidate sources/library not rebuilt or modified\n")
if lib_sha != LIB_SHA:
    failures.append("lib-hash-mismatch")
if comp_sha != COMPILER_SHA:
    failures.append("compiler-hash-mismatch")


def dotnet_build(proj, outdir, logname):
    return run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)[0]


BEFORE_HOST = BUILD + "/host-before-out/HandoffBeforeHost"
INLINE_HOST = BUILD + "/host-inline-out/HandoffInlineHost"
if dotnet_build(EV + "/host-before/HandoffBeforeHost.csproj",
                BUILD + "/host-before-out", "build-host-before.log") != 0 or not os.path.isfile(BEFORE_HOST):
    failures.append("build-host-before")
if dotnet_build(EV + "/host-inline/HandoffInlineHost.csproj",
                BUILD + "/host-inline-out", "build-host-inline.log") != 0 or not os.path.isfile(INLINE_HOST):
    failures.append("build-host-inline")

summary = []
target_runs = [
    ("before", BEFORE_HOST, "run-step55-handoff-before-preservation.log",
     "step55-handoff-before-preservation: outcome publication (gate CompletePending(35)) BEFORE yield ack on unchanged Step 55 lib; continuation defers (stage=4, outcome=1 dummy) with resume held, then ack claims exactly once (origin=2) and resumes same frame with saved seed -> payload 42 outcome=0; exactly-once cleanup; retired probes outcome=2"),
    ("inline", INLINE_HOST, "run-step55-handoff-inline-preservation.log",
     "step55-handoff-inline-preservation: gate completed inside the still-unreturned registration callback on thread A (inline fixture without RunContinuationsAsynchronously); ExecuteSynchronously continuation runs inline during registration, publishes outcome and defers (stage=4) before coro.suspend, then after genuine suspension ack claims exactly once (origin=2) -> payload 42 outcome=0; exactly-once cleanup; retired probes outcome=2"),
]
for mode, host, logname, extra in target_runs:
    rc, out, err = run([host, mode, LIB, "7"], logname, timeout=60, env=ENV_DOTNET, extra=extra)
    rl = result_line_of(out)
    problems = []
    if fld(rl, "result") != "42" or fld(rl, "seed") != "7":
        problems.append(f"result/seed: {rl[:200]}")
    if fld(rl, "claim") != "1" or fld(rl, "resume_count") != "1" or fld(rl, "origin") != "2":
        problems.append(f"claim/resume/origin: claim={fld(rl,'claim')} resume={fld(rl,'resume_count')} origin={fld(rl,'origin')}")
    if fld(rl, "destroys") != "2" or fld(rl, "tokenRelease") != "1/0":
        problems.append("destroys/tokenRelease")
    if fld(rl, "retiredResumeOutcome") != "2" or fld(rl, "retiredResume") != "0" or fld(rl, "retiredAck") != "2":
        problems.append("retired outcomes")
    if fld(rl, "ack_outcome") != "0" or fld(rl, "ack_payload") != "42":
        problems.append(f"ack outcome/payload: {fld(rl,'ack_outcome')}/{fld(rl,'ack_payload')}")
    if fld(rl, "cont_outcome") != "1" or fld(rl, "cont_payload") != "0":
        problems.append(f"continuation outcome/payload (deferred): {fld(rl,'cont_outcome')}/{fld(rl,'cont_payload')}")
    if "RESUME_TRACE stage=4 " not in out:
        problems.append("no stage=4 deferred-completion trace")
    if "RESUME_TRACE stage=5 " in out:
        problems.append("unexpected stage=5 deferred-ack trace")
    if (out or "").count("CLR_CONTINUATION_ENTER ") != 1:
        problems.append("continuation enter count != 1")
    if (out or "").count("TASK_RESULT_EXTRACT ") != 1:
        problems.append("extract count != 1")
    ex = next((ln for ln in out.splitlines() if ln.startswith("TASK_RESULT_EXTRACT ")), "")
    if fld(ex, "result") != "35":
        problems.append(f"extract != 35: {ex[:160]}")
    if mode == "inline":
        if "REGISTER_INLINE_GATE_BEFORE " not in out or "REGISTER_INLINE_GATE_DONE " not in out:
            problems.append("inline gate markers missing")
        ia = out.find("REGISTER_INLINE_GATE_BEFORE ")
        ir = out.find("CONTINUATION_REGISTERED ")
        ic = out.find("CLR_CONTINUATION_ENTER ")
        if not (0 <= ia < ic < ir):
            problems.append(f"inline ordering gate<continuation<registered idx={ia}/{ic}/{ir}")
        if "outcome=1" not in out.split("HOST_YIELD_OBSERVED")[1].splitlines()[0] if "HOST_YIELD_OBSERVED" in out else True:
            pass
    if mode == "before":
        ig = out.find("HOST_GATE_COMPLETED_BEFORE_ACK ")
        ia = out.find("HOST_ACK_RETURN ")
        if not (0 <= ig < ia):
            problems.append(f"before ordering gate<ack idx={ig}/{ia}")
        idf = out.find("HOST_DEFERRED_OBSERVED ")
        ist2 = out.find("RESUME_TRACE stage=2 ")
        if not (0 <= idf < ist2):
            problems.append("deferred observed before stage=2 resume")
    ok = (rc == 0 and rl.startswith("RESULT=OK ") and f"mode={mode}" in rl
          and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
          and not problems)
    summary.append((f"handoff-{mode}-preservation", rc, rl + (f" problems={problems[:3]}" if problems else ""), ok))
    if not ok:
        failures.append(f"run-{logname}")
        for p in problems[:5]:
            print(f"  problem {logname}: {p}")

# candidate unchanged after runs
lib_sha_after = sha(LIB)
with open(os.path.join(LOGS, "candidate-binding-after.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# candidate binding after runs recorded_utc={now()}\n")
    fh.write(f"lib_sha256_after={lib_sha_after} expected={LIB_SHA} match={lib_sha_after == LIB_SHA}\n")
if lib_sha_after != LIB_SHA:
    failures.append("lib-hash-changed-after-runs")

with open(os.path.join(LOGS, "summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step55 evidence round1 summary recorded_utc={now()}\n")
    for name, rc, rl, ok in summary:
        fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
    fh.write(f"lib_sha256={LIB_SHA}\n")

print(f"failures={failures}")
sys.exit(0 if not failures else 1)
