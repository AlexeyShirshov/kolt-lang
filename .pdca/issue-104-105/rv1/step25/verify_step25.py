#!/usr/bin/env python3
"""Step 25 verifier (independent recomputation).

Does NOT import the prototype compiler.  Expected native results are
recomputed by a small independent line-based evaluator over the actual
.kolt sources (values are wrapped to i32 after each statement; the
recorded argument sets are far from overflow).  Checks bind the run
logs, the generated IR, the native results, the unsupported
rejections, toolchain identity and both compatibility deltas to the
actual candidate files and to observation-step25.md.
Writes logs/verify-step25.log; exit 0 iff all checks pass.
"""
import datetime
import hashlib
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step25"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(p):
    return open(p, encoding="utf-8").read()


def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def log_parts(name):
    text = read(os.path.join(LOGS, name))
    m_exit = re.search(r"^exit=(\d+)$", text, re.M)
    m_out = re.search(r"--- stdout ---\n(.*?)\n--- stderr ---", text, re.S)
    m_err = re.search(r"--- stderr ---\n(.*)", text, re.S)
    return (int(m_exit.group(1)) if m_exit else None,
            m_out.group(1) if m_out else "",
            m_err.group(1) if m_err else "")


def wrap32(x):
    return ((x + 2**31) % 2**32) - 2**31


EXPR_OK = re.compile(r"^[A-Za-z0-9_ \+\-\*\(\)]+$")


def evaluate_kolt(path, args):
    """Independent evaluator: fun header + val/return lines."""
    lines = [ln.strip() for ln in read(path).splitlines() if ln.strip()]
    m = re.match(r"fun (\w+)\(([^)]*)\): Int \{$", lines[0])
    assert m, lines[0]
    params = [p.split(":")[0].strip() for p in m.group(2).split(",") if p.strip()]
    assert len(params) == len(args), (params, args)
    env = dict(zip(params, args))
    result = None
    for ln in lines[1:]:
        if ln == "}":
            break
        mv = re.match(r"(?:val|var) (\w+) = (.+)$", ln)
        mr = re.match(r"return (.+)$", ln)
        if mv:
            assert EXPR_OK.match(mv.group(2)), mv.group(2)
            expr = mv.group(2)
            env[mv.group(1)] = wrap32(eval(expr, {"__builtins__": {}}, dict(env)))
        elif mr:
            assert EXPR_OK.match(mr.group(1)), mr.group(1)
            result = wrap32(eval(mr.group(1), {"__builtins__": {}}, dict(env)))
        else:
            raise AssertionError(f"independent evaluator: line {ln!r}")
    assert result is not None
    return result


obs = read(STEP + "/observation-step25.md")
compiler_src = read(STEP + "/compiler/kolt_native.py")

# --- report-level requirements ---
check("governing clause verbatim in observation",
      "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics." in obs)
for cid in ["105-SRC-NATIVE-1", "105-SRC-NATIVE-2", "105-SRC-NATIVE-3"]:
    check(f"observation mentions {cid}", cid in obs)
check("observation excludes Task/suspension/CLR from this step",
      "Task, suspension/await, CLR interop" in obs and "out of this step" in obs)
check("observation records LD_LIBRARY_PATH caveat",
      "LD_LIBRARY_PATH=/home/alex/.local/llvm-14/usr/lib/llvm-14/lib:/home/alex/.local/llvm-14/usr/lib/x86_64-linux-gnu" in obs)
check("observation records Context7 use with version caveat",
      "Context7 was consulted" in obs and "14 not confirmed" in obs)
check("compiler contains no sample names (no fixture keying)",
      all(s not in compiler_src for s in ["v1-compute", "v2-compute", "v3-compute", "u-suspend", "u-task"]))
check("compiler contains no hard-coded expected native results as literals",
      not re.search(r"(?<![0-9])(19|51|40|818|1082)(?![0-9])", compiler_src))

# --- sample/compiler/plan identity in observation (recomputed) ---
for rel in ["samples/v1-compute.kolt", "samples/v2-compute.kolt", "samples/v3-compute.kolt",
            "samples/u-suspend.kolt", "samples/u-task-return.kolt", "samples/u-await-member.kolt",
            "samples/u-string.kolt", "samples/u-unknown-name.kolt",
            "compiler/kolt_native.py", "run_step25.py"]:
    h = sha(os.path.join(STEP, rel))
    check(f"sha256 in observation: {rel}", h in obs, h[:12])
check("plan sha in observation",
      sha(WT + "/.pdca/issue-104-105/rv1/plan-step25-boundary.md") ==
      "39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352"
      and "39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352" in obs)

# --- toolchain identity / versions from logs ---
for logname, token in [("env-opt-version.log", "14.0.0"), ("env-llc-version.log", "14.0.0"),
                       ("env-llvm-config-version.log", "14.0.0"), ("env-gcc-version.log", "11.4.0")]:
    rc, out, _ = log_parts(logname)
    check(f"{logname} exit0 + version {token}", rc == 0 and token in out)
identity = read(LOGS + "/env-tool-identity.log")
for tool, path in [("opt", os.path.expanduser("~/.local/llvm-14/usr/lib/llvm-14/bin/opt")),
                   ("llc", os.path.expanduser("~/.local/llvm-14/usr/lib/llvm-14/bin/llc")),
                   ("llvm-config", os.path.expanduser("~/.local/llvm-14/usr/lib/llvm-14/bin/llvm-config")),
                   ("gcc", "/usr/bin/gcc"),
                   ("compiler", STEP + "/compiler/kolt_native.py")]:
    h = sha(path)
    check(f"tool identity {tool} sha recomputed+in observation", f"{tool}_exists=True" in identity and h in identity and h in obs, h[:12])

# --- per-variant chain logs + IR content ---
ir_by_variant = {}
for v in ["v1", "v2", "v3"]:
    for stage in [f"compile-{v}.log", f"opt-verify-{v}.log", f"llc-{v}.log",
                  f"nm-{v}.log", f"objdump-{v}.log", f"link-{v}.log"]:
        rc, _, _ = log_parts(stage)
        check(f"{stage} exit0", rc == 0, f"exit={rc}")
    ir_text = read(f"{BUILD}/{v}.ll")
    ir_by_variant[v] = ir_text
    check(f"{v} IR target triple", 'target triple = "x86_64-pc-linux-gnu"' in ir_text)
    check(f"{v} IR signature", "define i32 @compute(i32 %a, i32 %b) {" in ir_text)
    rc, out, _ = log_parts(f"nm-{v}.log")
    check(f"{v} nm shows T compute", "T compute" in out)
    rc, out, _ = log_parts(f"objdump-{v}.log")
    check(f"{v} objdump disassembles compute", "<compute>:" in out)
    artifact_line = f"build/{v}.ll"
    check(f"{v} IR sha in observation", sha(f"{BUILD}/{v}.ll") in obs)
    host = read(f"{BUILD}/host-{v}.c")
    check(f"{v} host generated from IR signature", "int32_t compute(int32_t, int32_t);" in host and "compute(args[0], args[1])" in host)

check("v1 IR computation mul3/sub7", "%v1 = mul i32 %a, 3" in ir_by_variant["v1"] and "sub i32 %v2, 7" in ir_by_variant["v1"])
check("v2 IR computation mul5/add11", "%v1 = mul i32 %a, 5" in ir_by_variant["v2"] and "add i32 %v2, 11" in ir_by_variant["v2"])
check("v3 IR two-local computation", "%v1 = mul i32 %b, 2" in ir_by_variant["v3"] and "%v3 = sub i32 %v2, %a" in ir_by_variant["v3"] and "%v4 = mul i32 %v3, 4" in ir_by_variant["v3"])
check("v1 IR != v2 IR (body edit changes generated computation)", ir_by_variant["v1"] != ir_by_variant["v2"])
check("v1/v2 signatures identical textually",
      re.search(r"define i32 @compute.*", ir_by_variant["v1"]).group(0) ==
      re.search(r"define i32 @compute.*", ir_by_variant["v2"]).group(0))

# source bodies actually differ only in the body (same header line)
sig_v1 = read(STEP + "/samples/v1-compute.kolt").splitlines()[0]
sig_v2 = read(STEP + "/samples/v2-compute.kolt").splitlines()[0]
check("v1/v2 source signature lines identical", sig_v1 == sig_v2, sig_v1)
check("v1/v2 source bodies differ", read(STEP + "/samples/v1-compute.kolt") != read(STEP + "/samples/v2-compute.kolt"))

# --- native results vs independent evaluation ---
ARGSETS = {"v1": [(7, 5), (0, 0), (-3, 4), (10, -2), (123, 456)],
           "v2": [(7, 5), (0, 0), (-3, 4), (10, -2), (123, 456)],
           "v3": [(7, 5), (-3, 4), (10, -2)]}
results = {}
for v, argsets in ARGSETS.items():
    src = f"{STEP}/samples/{v}-compute.kolt"
    for idx, args in enumerate(argsets, 1):
        logname = f"run-native-{v}-{idx:02d}.log"
        rc, out, err = log_parts(logname)
        got = out.strip()
        want = evaluate_kolt(src, list(args))
        results.setdefault(v, []).append((args, got))
        check(f"native {logname} exit0 result==independent-eval args={args}",
              rc == 0 and got == str(want), f"got={got!r} want={want}")
        check(f"native {logname} result in observation", f"`{got}`" in obs)

for (a1, r1), (a2, r2) in zip(results["v1"], results["v2"]):
    assert a1 == a2
    check(f"controlled body edit changes result at args={a1}", r1 != r2, f"v1={r1} v2={r2}")
v1_results = [r for _, r in results["v1"]]
check("v1 runtime args change result (5 distinct)", len(set(v1_results)) == 5, str(v1_results))

rc, out, err = log_parts("run-native-v1-noargs.log")
check("no-args probe recorded exit2 usage (expected-negative, not success)", rc == 2 and "usage:" in err, f"exit={rc}")
rc_total = sum(1 for v in ARGSETS.values() for _ in v)
check("13 native runs selected and executed (non-vacuous)", rc_total == 13 and len(results["v1"]) + len(results["v2"]) + len(results["v3"]) == 13)

# --- unsupported rejections ---
for stem in ["u-suspend", "u-task-return", "u-await-member", "u-string", "u-unknown-name"]:
    rc, out, err = log_parts(f"compile-{stem}.log")
    check(f"unsupported {stem}: exit1 + unsupported diagnostic + no output",
          rc == 1 and "unsupported" in err and not os.path.exists(f"{BUILD}/{stem}.ll"),
          f"exit={rc}")
    check(f"unsupported {stem} in observation", stem in obs)
check("unsupported summary 5 rows", len(re.findall(r"^sample=", read(LOGS + "/unsupported-summary.log"), re.M)) == 5)

# --- artifacts manifest consistency for .ll/.o ---
manifest = read(LOGS + "/artifact-manifest.log")
for v in ["v1", "v2", "v3"]:
    for ext in ["ll", "o"]:
        p = f"{BUILD}/{v}.{ext}"
        check(f"manifest {v}.{ext} sha", f"build/{v}.{ext} sha256={sha(p)}" in manifest, sha(p)[:12])

# --- compatibility: per-step and cumulative ---
rc, out, _ = git("diff", "--name-only", "HEAD")
paths = [ln for ln in out.splitlines() if ln.strip()]
check("per-step tracked diff vs HEAD confined to .pdca/", rc == 0 and all(p.startswith(".pdca/") for p in paths), f"count={len(paths)} {paths}")
rc, out, _ = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD")
paths = [ln for ln in out.splitlines() if ln.strip()]
check("cumulative tracked delta since task-start confined to .pdca/",
      rc == 0 and len(paths) > 0 and all(p.startswith(".pdca/") for p in paths), f"count={len(paths)}")
rc, out, _ = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD", "--",
                 "src/compiler", "src/kolt-runtime", "tests")
check("no production/compiler/test tracked delta since task-start", rc == 0 and out.strip() == "", out.strip()[:120])
for logname in ["compat-step25.log", "task-start-compat-step25.log"]:
    check(f"{logname} RESULT=PASS", "RESULT=PASS" in read(LOGS + "/" + logname))

passed = sum(1 for _, ok, _ in CHECKS if ok)
verdict = "PASS" if passed == len(CHECKS) else "FAIL"
ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
with open(LOGS + "/verify-step25.log", "w", encoding="utf-8") as fh:
    fh.write(f"# verify step25 recorded_utc={ts}\n")
    fh.write("# independent evaluator: line-based .kolt evaluation in this file (no compiler import)\n")
    for name, ok, detail in CHECKS:
        fh.write(f"{'PASS' if ok else 'FAIL'} {name} {detail}\n")
    fh.write(f"TOTAL {passed}/{len(CHECKS)} {verdict}\n")
print(f"TOTAL {passed}/{len(CHECKS)} {verdict}")
sys.exit(0 if verdict == "PASS" else 1)
