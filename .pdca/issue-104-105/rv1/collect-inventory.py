#!/usr/bin/env python3
"""Step 1 evidence collector (B1 git facts + B2 host inventory + issue snapshots).

Writes logs under this evidence root. Read-only against the product tree:
only git queries, host probes and `gh issue view` reads. Prints a summary
with exit codes; full output lives in the log files.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
LOGS = EV / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
HEAD = "a35bd10c25993937e578e981adc92c2c908fc7a4"
OLD_BASE = "fee47e6fc"
PINNED = "59b86dbd58f874d09c4a078c67df2c9f80fd0441"


def run(cmd, timeout=120):
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as exc:  # noqa: BLE001 - evidence collector records the failure verbatim
        return -1, f"{type(exc).__name__}: {exc}\n"


summary = []

# --- B1: git facts -----------------------------------------------------------
b1 = LOGS / "b1-git.log"
parts = []
for label, cmd in [
    ("toplevel", ["git", "rev-parse", "--show-toplevel"]),
    ("branch", ["git", "branch", "--show-current"]),
    ("HEAD", ["git", "rev-parse", "HEAD"]),
    ("HEAD-short-log", ["git", "log", "--oneline", "-3"]),
    ("status-porcelain-b", ["git", "status", "--porcelain=v1", "-b"]),
    ("upstream", ["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"]),
    ("upstream-head", ["git", "rev-parse", "@{upstream}"]),
    (f"delta-log {OLD_BASE}..{HEAD}", ["git", "log", "--oneline", f"{OLD_BASE}..{HEAD}"]),
    (f"delta-stat {OLD_BASE}..{HEAD}", ["git", "diff", "--stat", f"{OLD_BASE}..{HEAD}"]),
    (f"delta-names {OLD_BASE}..{HEAD}", ["git", "diff", "--name-only", f"{OLD_BASE}..{HEAD}"]),
    ("worktrees", ["git", "worktree", "list", "--porcelain"]),
]:
    rc, out = run(cmd)
    parts.append(f"## {label}\n$ {' '.join(cmd)}\nexit={rc}\n{out}")
    summary.append(f"b1 {label}: exit={rc}")
b1.write_text("\n".join(parts))
print(b1.read_text()[:2000])

# --- B2: host inventory ------------------------------------------------------
b2 = LOGS / "b2-inventory.log"
parts = []
tools = ["gcc", "g++", "cc", "c++", "clang", "clang++", "cmake", "ninja", "make",
         "python3", "dotnet", "java", "llvm-config", "llvm-config-14", "opt", "llc", "lli"]
probe_lines = []
for t in tools:
    probe_lines.append(f"{t}: {shutil.which(t) or 'MISSING'}")
parts.append("## PATH tools (shutil.which)\n" + "\n".join(probe_lines))
for label, cmd in [
    ("uname", ["uname", "-a"]),
    ("os-release-5", ["head", "-n", "5", "/etc/os-release"]),
    ("g++ --version", ["g++", "--version"]),
    ("gcc --version", ["gcc", "--version"]),
    ("cmake --version", ["cmake", "--version"]),
    ("dotnet --info", ["dotnet", "--info"]),
    ("ls /usr/lib/llvm-14", ["ls", "-lR", "/usr/lib/llvm-14"]),
    ("ls /usr/lib/llvm*", ["ls", "-d", "/usr/lib/llvm-14"]),
    ("test IRBuilder.h", ["test", "-f", "/usr/lib/llvm-14/include/llvm/IR/IRBuilder.h"]),
    ("test libLLVM", ["test", "-f", "/usr/lib/llvm-14/lib/libLLVM.so"]),
    ("ls uv headers/lib", ["ls", "-l", "/usr/include/uv.h",
                            "/usr/lib/x86_64-linux-gnu/libuv.so",
                            "/usr/lib/x86_64-linux-gnu/libuv_a.a"]),
    ("uv version grep", ["grep", "-E", "UV_VERSION_(MAJOR|MINOR|PATCH)", "/usr/include/uv/version.h"]),
    ("ls /usr/lib/jvm", ["ls", "/usr/lib/jvm"]),
    ("java -version", ["java", "-version"]),
    ("dpkg llvm/clang/libuv", ["dpkg", "-l"]),
]:
    rc, out = run(cmd)
    if label == "dpkg llvm/clang/libuv":
        out = "".join(l for l in out.splitlines(True)
                      if any(k in l for k in ("llvm", "clang", "libuv", "libc++")))
        rc_note = "filtered to llvm/clang/libuv/libc++ lines"
        parts.append(f"## {label} ({rc_note})\n$ {' '.join(cmd)}\nexit={rc}\n{out}")
    else:
        parts.append(f"## {label}\n$ {' '.join(cmd)}\nexit={rc}\n{out}")
    summary.append(f"b2 {label}: exit={rc}")
b2.write_text("\n".join(parts))

# --- ADR/guide pinned-commit diff --------------------------------------------
adr = LOGS / "b2-adr-pinned-diff.log"
rc1, out1 = run(["git", "diff", "--stat", f"{PINNED}..{HEAD}", "--",
                 "docs/kolt/adr/0004-async-interop.md", "docs/guide/async.md"])
rc2, out2 = run(["git", "cat-file", "-t", PINNED])
adr.write_text(
    f"## pinned commit type\n$ git cat-file -t {PINNED}\nexit={rc2}\n{out2}\n"
    f"## diff --stat {PINNED}..{HEAD} (ADR 0004 + guide/async)\n"
    f"$ git diff --stat {PINNED}..{HEAD} -- docs/kolt/adr/0004-async-interop.md docs/guide/async.md\n"
    f"exit={rc1}\n{out1 if out1.strip() else '(empty: files unchanged between pinned commit and HEAD)'}\n")
summary.append(f"adr-diff: exit={rc1}")

# --- Issue snapshots via gh (read-only) --------------------------------------
for num in (104, 105):
    rc, out = run(["gh", "issue", "view", str(num), "--json",
                   "number,title,state,body,url"], timeout=60)
    dest = LOGS / f"issue-{num}.json"
    dest.write_text(out)
    ok = "?"
    try:
        data = json.loads(out)
        ok = f"number={data.get('number')} state={data.get('state')} body_chars={len(data.get('body') or '')}"
    except Exception as exc:  # noqa: BLE001
        ok = f"parse-error {exc}"
    summary.append(f"issue {num}: exit={rc} {ok}")
    print(f"issue {num}: exit={rc} {ok}")

print("\n".join(summary))
sys.exit(0 if all("exit=0" in s or "MISSING" not in s for s in summary) else 1)
