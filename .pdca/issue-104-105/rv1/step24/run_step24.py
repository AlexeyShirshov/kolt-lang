#!/usr/bin/env python3
"""Step 24 diagnostic runner: inventory, fixture/inspector builds, frontend runs.
Writes one log per run under step24/logs/ with argv/cwd/exit/stdout/stderr."""
import datetime, hashlib, os, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step24"
LOGS = STEP + "/logs"
os.makedirs(LOGS, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def run(argv, logname, cwd=WT, timeout=300):
    log = os.path.join(LOGS, logname)
    start = now()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except FileNotFoundError as e:
        rc, out, err = 127, "", f"FileNotFoundError: {e}\n"
    except subprocess.TimeoutExpired as e:
        rc, out, err = 124, (e.stdout or ""), (e.stderr or "") + "\nTIMEOUT\n"
    end = now()
    with open(log, "w", encoding="utf-8") as fh:
        fh.write(f"# run {logname}\nrecorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={cwd}\nargv={argv!r}\nexit={rc}\n--- stdout ---\n{out}")
        if not out.endswith("\n"):
            fh.write("\n")
        fh.write(f"--- stderr ---\n{err}")
        if err and not err.endswith("\n"):
            fh.write("\n")
    print(f"{logname}: exit={rc}")
    return rc

fail = 0
# 1 inventory: git identity
for name, argv in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"]),
    ("env-git-branch.log", ["git", "branch", "--show-current"]),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"]),
    ("env-git-status.log", ["git", "status", "--porcelain"]),
    ("env-dotnet-version.log", ["dotnet", "--version"]),
    ("env-java-version.log", ["java", "-version"]),
    ("env-frontend-source-delta.log", ["git", "diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD", "--", "src/compiler/frontend", "src/compiler/frontend-cli", "src/compiler/semantic-core"]),
]:
    rc = run(argv, name)
    if name == "env-java-version.log":
        pass  # relevant environment observation; recorded, not a runner failure

# compiler identities appended to an inventory log
inv = os.path.join(LOGS, "env-compiler-identity.log")
fe_dll = WT + "/src/compiler/frontend-cli/bin/Release/net10.0/kolt-frontend.dll"
sem_dll = WT + "/build/semantic-core/Kolt.Semantic.dll"
with open(inv, "w", encoding="utf-8") as fh:
    fh.write(f"# compiler identity inventory recorded_utc={now()}\n")
    for label, p in [("frontend_cli_dll", fe_dll), ("semantic_core_dll", sem_dll)]:
        if os.path.exists(p):
            st = os.stat(p)
            fh.write(f"{label}={p}\n{label}_exists=True size={st.st_size} mtime_utc={datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).isoformat()} sha256={sha(p)}\n")
        else:
            fh.write(f"{label}={p}\n{label}_exists=False\n")
    # test -s equivalent record for semantic dll
    fh.write(f"semantic_core_dll_test_s_exit={0 if os.path.isfile(sem_dll) and os.path.getsize(sem_dll) > 0 else 1}\n")
    # plan + samples hashes
    for rel in [".pdca/issue-104-105/rv1/plan-step24-boundary.md"]:
        fh.write(f"sha256 {rel} = {sha(WT + '/' + rel)}\n")
print("env-compiler-identity.log: exit=0")

# 2 fixture build (isolated under step24)
rc = run(["dotnet", "build", STEP + "/fixture/InteropProbe.csproj", "-c", "Release",
          "-o", STEP + "/fixture/out", "-v", "q", "--nologo"], "build-fixture.log")
fixture_dll = STEP + "/fixture/out/InteropProbe.dll"
if rc == 0 and os.path.isfile(fixture_dll):
    print(f"fixture dll sha256={sha(fixture_dll)} size={os.path.getsize(fixture_dll)}")
else:
    fail += 1

# 3 inspector build + metadata run
rc = run(["dotnet", "build", STEP + "/inspector/Step24Inspector.csproj", "-c", "Release",
          "-o", STEP + "/inspector/out", "-v", "q", "--nologo"], "build-inspector.log")
inspector_dll = STEP + "/inspector/out/Step24Inspector.dll"
if rc == 0 and os.path.isfile(inspector_dll):
    rc2 = run(["dotnet", inspector_dll, fixture_dll], "metadata-inspector.log")
    if rc2 != 0:
        fail += 1
else:
    fail += 1
    with open(os.path.join(LOGS, "metadata-inspector.log"), "w") as fh:
        fh.write("inspector build failed or dll missing; not run\n")

# 4 frontend runs per sample: parse, parse --dump-ast, check
samples = ["a-obtain-task", "b-await-seed", "b2-await-member", "c-direct-caller",
           "d-generic-task-type", "e-suspend-modifier", "p-proposed-syntax"]
summary = []
for stem in samples:
    src = f"{STEP}/samples/{stem}.kolt"
    for mode, argv, logname in [
        ("parse", ["dotnet", fe_dll, "parse", src], f"run-frontend-parse-{stem}.log"),
        ("ast", ["dotnet", fe_dll, "parse", "--dump-ast", src], f"run-frontend-ast-{stem}.log"),
        ("check", ["dotnet", fe_dll, "check", src], f"run-frontend-check-{stem}.log"),
    ]:
        rc = run(argv, logname, timeout=120)
        summary.append((stem, mode, rc))
with open(os.path.join(LOGS, "frontend-summary.log"), "w") as fh:
    fh.write(f"# frontend run summary recorded_utc={now()}\nfrontend_dll={fe_dll}\nfrontend_dll_sha256={sha(fe_dll) if os.path.exists(fe_dll) else 'MISSING'}\n")
    for stem, mode, rc in summary:
        fh.write(f"sample={stem} mode={mode} exit={rc} log=logs/run-frontend-{mode}-{stem}.log\n")
print("runner done; failures(build/metadata)=" + str(fail))
sys.exit(1 if fail else 0)
