#!/usr/bin/env python3
"""Step 25 evidence-only round 1: action `step25-body-only-same-path`.

Bounded proving action requested by CHECK r1 (ses_d477a064dffedrK3qbAR6ODGyK):
on the UNCHANGED frozen candidate, in ONE isolated temporary work area,
run the identical compile/verify/assemble/link/native chain twice with
the identical input path, output paths, argv, signature and arguments
(7, 5), changing ONLY the function body lines inside that same temporary
input file between the two runs.  No other checks are rerun; no candidate
file, status or counter is touched by this script.

Work area (identical paths for both variants):
  step25/round1/work/compute.kolt  (temporary input, edited in place)
  step25/round1/work/compute.ll    (temporary IR output, overwritten)
  step25/round1/work/compute.o, work/host.c, work/native-compute
Preserved per-variant snapshots: step25/round1/preserved/v{1,2}/...
Every run is logged under step25/logs/round1-bodyonly-<variant>-*.log
with argv/cwd/exit/stdout/stderr and UTC.  Holds (exit 2, no runs made)
if any frozen-candidate pin mismatches before the runs.
"""
import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step25"
LOGS = STEP + "/logs"
ROUND1 = STEP + "/round1"
WORK = ROUND1 + "/work"
PRESERVED = ROUND1 + "/preserved"
COMPILER = STEP + "/compiler/kolt_native.py"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"
LLC = LLVM_BIN + "/llc"
LLVM_NM = LLVM_BIN + "/llvm-nm"
GCC = "/usr/bin/gcc"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")
ENV_LLVM = dict(os.environ)
ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH

IN_KOLT = WORK + "/compute.kolt"
OUT_LL = WORK + "/compute.ll"
OUT_O = WORK + "/compute.o"
HOST_C = WORK + "/host.c"
EXE = WORK + "/native-compute"

HARD_PINS = {
    "observation-step25.md": "9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
    "do-report-step25.md": "783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea",
    "check-packet-step25-pending-attestation.md": "7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832",
    "check-receipt-step25-ready.md": "aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f",
    "compiler/kolt_native.py": "55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
    "samples/v1-compute.kolt": "c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626",
    "samples/v2-compute.kolt": "5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95",
    "build/v1.ll": "76fb9f1363767a6e736862b9237b138461ca112dd2ce6be9986a7cb0f5de4450",
    "build/v2.ll": "bf2f7bca83c992ef36d5a233c1becb891eaabe0ca5fff344a8bac786c8aa4b24",
    "logs/verify-step25.log": "08d2bd9d09ba09cdb33ca3ce783c58eb018958f3fb53c6a7dcc3b4e18ba45baa",
}
PAIR_SHA = "b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def hold(msg):
    print(f"HOLD: {msg}", file=sys.stderr)
    return 2


def run(argv, logname, env=None, extra=""):
    log = os.path.join(LOGS, logname)
    start = now()
    try:
        p = subprocess.run(argv, cwd=WT, capture_output=True, text=True,
                           timeout=120, env=env)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except FileNotFoundError as e:
        rc, out, err = 127, "", f"FileNotFoundError: {e}\n"
    except subprocess.TimeoutExpired as e:
        rc, out, err = 124, (e.stdout or ""), (e.stderr or "") + "\nTIMEOUT\n"
    end = now()
    with open(log, "w", encoding="utf-8") as fh:
        fh.write(f"# run {logname}\nrecorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={WT}\nargv={argv!r}\n")
        if env is not None:
            fh.write(f"env_LD_LIBRARY_PATH={env.get('LD_LIBRARY_PATH', '')}\n")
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
{ifline}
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


def host_source(symbol, arity):
    decl = ", ".join(["int32_t"] * arity)
    usage = " ".join(["<int32>"] * arity)
    callargs = ", ".join(f"args[{i}]" for i in range(arity))
    ifline = f'  if (argc != {arity + 1}) {{ fprintf(stderr, "usage: %s {usage}\\n", argv[0]); return 2; }}'
    return HOST_TEMPLATE.format(symbol=symbol, decl=decl, arity=arity,
                                usage=usage, callargs=callargs, ifline=ifline)


def main():
    # ---- precondition: frozen candidate / receipts identity (hold on mismatch)
    errs = []
    for rel, want in HARD_PINS.items():
        p = os.path.join(STEP, rel)
        if not os.path.exists(p) or sha(p) != want:
            errs.append(f"pin {rel}")
    for p in [WT + "/.pdca/status/issue-104-105.md",
              "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"]:
        if sha(p) != PAIR_SHA:
            errs.append(f"checkpoint pair {p}")
    cmp_rc = subprocess.run(
        ["cmp", WT + "/.pdca/status/issue-104-105.md",
         "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"],
        capture_output=True, text=True).returncode
    if cmp_rc != 0:
        errs.append(f"cmp exit {cmp_rc}")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT,
                          capture_output=True, text=True).stdout.strip()
    if head != "b013c37a8661c2b0eda5a68e78336282531a1d40":
        errs.append(f"HEAD {head}")
    check_report = STEP + "/check-report-step25-r1.md"
    if not os.path.isfile(check_report):
        errs.append("check-report-step25-r1.md missing")
    if errs:
        return hold(f"candidate/receipt identity mismatch: {errs}")
    check_sha = sha(check_report)

    v1_text = open(STEP + "/samples/v1-compute.kolt", encoding="utf-8").read()
    v2_text = open(STEP + "/samples/v2-compute.kolt", encoding="utf-8").read()
    v1_lines, v2_lines = v1_text.splitlines(), v2_text.splitlines()
    assert v1_lines[0] == v2_lines[0] and v1_lines[3] == v2_lines[3]

    # ---- fresh isolated temporary work area
    if os.path.isdir(ROUND1):
        shutil.rmtree(ROUND1)
    os.makedirs(WORK)
    os.makedirs(PRESERVED + "/v1")
    os.makedirs(PRESERVED + "/v2")
    os.makedirs(LOGS, exist_ok=True)

    failures = []
    results = {}
    ir_hashes = {}
    input_hashes = {}
    host_hash_before = None

    def chain(label):
        """Compile-stage argv/paths, identical for both labels (log names differ)."""
        extra = (f"action=step25-body-only-same-path round=1 variant={label} "
                 f"work_input={IN_KOLT} work_output={OUT_LL}\n")
        steps = [
            ("compile", ["python3", COMPILER, IN_KOLT, OUT_LL], None),
            ("opt-verify", [OPT, "-disable-output", "-passes=verify", OUT_LL], ENV_LLVM),
            ("llc", [LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                     "-O0", OUT_LL, "-o", OUT_O], ENV_LLVM),
            ("nm", [LLVM_NM, OUT_O], ENV_LLVM),
        ]
        for stage, argv, env in steps:
            rc, _o, _e = run(argv, f"round1-bodyonly-{label}-{stage}.log",
                             env=env, extra=extra)
            if rc != 0:
                failures.append(f"{label}-{stage} exit={rc}")
                return False
        return True

    def link_run(label):
        """Link+native argv/paths, identical for both labels (log names differ)."""
        extra = (f"action=step25-body-only-same-path round=1 variant={label} "
                 f"work_input={IN_KOLT} work_output={OUT_LL}\n")
        rc, _o, _e = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                          HOST_C, OUT_O, "-o", EXE],
                         f"round1-bodyonly-{label}-link.log", extra=extra)
        if rc != 0:
            failures.append(f"{label}-link exit={rc}")
            return None
        rc, out, _e = run([EXE, "7", "5"], f"round1-bodyonly-{label}-native-7-5.log",
                          extra=extra + "args=[7, 5]\n")
        if rc != 0:
            failures.append(f"{label}-native exit={rc}")
            return None
        return out.strip()

    # ---- variant 1: body A in the temporary input at the fixed path
    with open(IN_KOLT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(v1_text)
    input_hashes["v1"] = sha(IN_KOLT)
    if chain("v1"):
        # host generated once from the v1 IR signature, then reused unchanged for v2
        ir_text = open(OUT_LL, encoding="utf-8").read()
        m = re.search(r"define i32 @([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)", ir_text)
        assert m, ir_text
        symbol = m.group(1)
        arity = 0 if not m.group(2).strip() else len(m.group(2).split(","))
        with open(HOST_C, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(host_source(symbol, arity))
        host_hash_before = sha(HOST_C)
        got = link_run("v1")
        if got is not None:
            results["v1"] = got
    ir_hashes["v1"] = sha(OUT_LL) if os.path.exists(OUT_LL) else "MISSING"
    for srcp, dstname in [(IN_KOLT, "compute.kolt"), (OUT_LL, "compute.ll"),
                          (OUT_O, "compute.o"), (HOST_C, "host.c")]:
        if os.path.exists(srcp):
            shutil.copyfile(srcp, f"{PRESERVED}/v1/{dstname}")
    if os.path.exists(EXE):
        shutil.copyfile(EXE, f"{PRESERVED}/v1/native-compute")

    # ---- edit ONLY the body lines of the same temporary input file
    lines = open(IN_KOLT, encoding="utf-8").read().splitlines()
    assert lines[0] == v1_lines[0]
    lines[1], lines[2] = v2_lines[1], v2_lines[2]
    assert lines[0] == v1_lines[0] and lines[3] == v1_lines[3]
    with open(IN_KOLT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    input_hashes["v2"] = sha(IN_KOLT)

    if chain("v2"):
        assert sha(HOST_C) == host_hash_before, "host.c changed between variants"
        got = link_run("v2")
        if got is not None:
            results["v2"] = got
    ir_hashes["v2"] = sha(OUT_LL) if os.path.exists(OUT_LL) else "MISSING"
    host_hash_after = sha(HOST_C) if os.path.exists(HOST_C) else "MISSING"
    for srcp, dstname in [(IN_KOLT, "compute.kolt"), (OUT_LL, "compute.ll"),
                          (OUT_O, "compute.o"), (HOST_C, "host.c")]:
        if os.path.exists(srcp):
            shutil.copyfile(srcp, f"{PRESERVED}/v2/{dstname}")
    if os.path.exists(EXE):
        shutil.copyfile(EXE, f"{PRESERVED}/v2/native-compute")

    # ---- manifest of preserved artifacts + round1 logs (hashes as on disk)
    man_path = LOGS + "/round1-artifact-manifest.log"
    with open(man_path, "w", encoding="utf-8") as fh:
        fh.write(f"# round1 artifact manifest recorded_utc={now()}\n")
        for root, _dirs, files in os.walk(ROUND1):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
        for fn in sorted(os.listdir(LOGS)):
            if fn.startswith("round1-bodyonly-"):
                p = os.path.join(LOGS, fn)
                fh.write(f"logs/{fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
    man_sha = sha(man_path)

    # ---- evidence file (raw outputs transcribed from this run's logs)
    def log_exit_result(label, stage):
        text = open(f"{LOGS}/round1-bodyonly-{label}-{stage}.log", encoding="utf-8").read()
        rc = re.search(r"^exit=(\d+)$", text, re.M).group(1)
        out = re.search(r"--- stdout ---\n(.*?)\n--- stderr ---", text, re.S).group(1).strip()
        return rc, out

    import difflib
    ir1 = open(f"{PRESERVED}/v1/compute.ll", encoding="utf-8").read().splitlines() if os.path.exists(f"{PRESERVED}/v1/compute.ll") else []
    ir2 = open(f"{PRESERVED}/v2/compute.ll", encoding="utf-8").read().splitlines() if os.path.exists(f"{PRESERVED}/v2/compute.ll") else []
    diff = "\n".join(difflib.unified_diff(ir1, ir2, fromfile="v1/compute.ll (same work path)",
                                          tofile="v2/compute.ll (same work path)", lineterm=""))
    inp1 = open(f"{PRESERVED}/v1/compute.kolt", encoding="utf-8").read() if os.path.exists(f"{PRESERVED}/v1/compute.kolt") else ""
    inp2 = open(f"{PRESERVED}/v2/compute.kolt", encoding="utf-8").read() if os.path.exists(f"{PRESERVED}/v2/compute.kolt") else ""
    indiff = "\n".join(difflib.unified_diff(inp1.splitlines(), inp2.splitlines(),
                                            fromfile="work/compute.kolt before edit",
                                            tofile="work/compute.kolt after body-only edit", lineterm=""))

    ev = []
    ev.append("# Evidence round 1 — `step25-body-only-same-path` (105-SRC-NATIVE-2)\n")
    ev.append(f"Evidence-only round 1 for CHECK r1 (source `{STEP}/check-report-step25-r1.md` sha256 {check_sha}, "
              f"CHECK session ses_d477a064dffedrK3qbAR6ODGyK, verdict `not accepted` at N=25/r=1/n=1/3). "
              "Frozen candidate unchanged (pins verified before the runs; see manifest and §Identity); "
              "counters unchanged; no other checks rerun; this file makes no verdict — recheck judges.\n")
    ev.append("## Identity verified before runs (hold on mismatch)\n")
    ev.append(f"- checkpoint pair (status == external): sha256 {PAIR_SHA} both copies, cmp exit 0 (recomputed).\n")
    ev.append(f"- ready receipt `check-receipt-step25-ready.md` sha256 {HARD_PINS['check-receipt-step25-ready.md']}; "
              f"pending packet sha256 {HARD_PINS['check-packet-step25-pending-attestation.md']}; frozen candidate observation/do-report/compiler/samples/IR/verify-log pins all matched HARD_PINS in `evidence_round1_25.py` before any run.\n")
    ev.append(f"- HEAD b013c37a8661c2b0eda5a68e78336282531a1d40 (recomputed).\n")
    ev.append("\n## Bounded proving action (same paths, only the body edited)\n")
    ev.append(f"""Isolated temporary work area `{ROUND1}/work/`; the identical input path `{IN_KOLT}`, output paths
`{OUT_LL}`, `{OUT_O}`, `{HOST_C}`, `{EXE}`, the identical argv at every stage, the identical signature
`fun compute(a: Int, b: Int): Int {{` and the identical native arguments `(7, 5)` were used for both
variants. Between the variants ONLY lines 2-3 (the function body) of that same temporary input file were
edited in place; the signature line and closing brace are byte-identical. Per-stage logs:
`logs/round1-bodyonly-{{v1,v2}}-{{compile,opt-verify,llc,nm,link,native-7-5}}.log` (argv/cwd/exit/stdout/stderr/UTC each;
LLVM-tool logs record `LD_LIBRARY_PATH={LD_PATH}`).

Input diff (temporary `compute.kolt`, before → after body-only edit):

```diff
{indiff}
```

Input sha256 before edit `{input_hashes.get('v1')}` (= frozen `samples/v1-compute.kolt`), after edit
`{input_hashes.get('v2')}` (= frozen `samples/v2-compute.kolt`): the edited content equals the frozen
samples, but in the original runs the two samples were compiled via *different* input AND output paths,
whereas here the path set is literally identical.
""")
    ev.append("## Raw results of this round\n")
    ev.append("| variant | compile | opt-verify | llc | nm | link | native (7, 5) stdout | work IR sha256 (preserved) |\n|---|---|---|---|---|---|---|---|\n")
    for label in ["v1", "v2"]:
        row = []
        for stage in ["compile", "opt-verify", "llc", "nm", "link"]:
            try:
                rc, _o = log_exit_result(label, stage)
            except Exception:
                rc = "?"
            row.append(rc)
        try:
            _rc, res = log_exit_result(label, "native-7-5")
        except Exception:
            res = "?"
        ev.append(f"| {label} | {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | `{res}` | {ir_hashes.get(label)} |\n")
    ev.append(f"\nHost file `{HOST_C}` generated once from the v1 IR signature and reused unchanged for v2: "
              f"sha256 before v2 run `{host_hash_before}`, after `{host_hash_after}` (identical file, never regenerated between variants).\n")
    ev.append("\nIR diff (preserved `compute.ll` at the same work path, v1 → v2):\n\n```diff\n" + diff + "\n```\n")
    ev.append("## Preserved artifacts\n")
    ev.append(f"Per-variant snapshots under `round1/preserved/v{{1,2}}/` (`compute.kolt`, `compute.ll`, `compute.o`, `host.c`, `native-compute`); "
              f"full hash/size manifest: `logs/round1-artifact-manifest.log` sha256 {man_sha}. "
              "Native executables are rebuilt copies from this round's link steps at the fixed work path.\n")
    ev.append("\n## Limits\n")
    ev.append("Only the bounded action above was run (compile/opt/llc/nm/link/native at (7, 5) per variant in the temporary area); "
              "no other step-25 checks were rerun, no candidate/product/status content was changed by the runs (status bookkeeping for this "
              "evidence round is recorded separately by the sole writer), and Task/suspension/CLR interop remain out of scope as reported by CHECK.\n")
    ev_text = "".join(ev)
    ev_path = STEP + "/step25-body-only-same-path-round1.md"
    with open(ev_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ev_text)
    print(f"evidence={ev_path} sha256={sha(ev_path)} manifest_sha256={man_sha}")
    print(f"inputs v1={input_hashes.get('v1')} v2={input_hashes.get('v2')}")
    print(f"ir v1={ir_hashes.get('v1')} v2={ir_hashes.get('v2')}")
    print(f"results v1={results.get('v1')!r} v2={results.get('v2')!r}")
    print(f"host before={host_hash_before} after={host_hash_after}")
    if failures:
        print("FAILURES:", failures)
        return 1
    if results.get("v1") == results.get("v2") or ir_hashes.get("v1") == ir_hashes.get("v2"):
        print("FAIL: IR or result did not change across the body-only edit")
        return 1
    print("round1 done; failures=[]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
