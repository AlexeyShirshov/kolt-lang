#!/usr/bin/env python3
"""Build observation-step25.md from step25 logs/artifacts (transcription).

Reads run logs, summaries, IR, samples and tool identity; writes the
observation with full sha256 pins and the actual recorded results.
No recomputation of expected results happens here (that is the
independent verifier's job); values come from the saved logs verbatim.
"""
import difflib
import hashlib
import os
import re

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step25"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
HOME = os.path.expanduser("~")
LLVM_BIN = HOME + "/.local/llvm-14/usr/lib/llvm-14/bin"
LD_PATH = (HOME + "/.local/llvm-14/usr/lib/llvm-14/lib:"
           + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(p):
    return open(p, encoding="utf-8").read()


def log_stdout(name):
    text = read(os.path.join(LOGS, name))
    m = re.search(r"--- stdout ---\n(.*?)\n--- stderr ---", text, re.S)
    return (m.group(1).strip() if m else "").splitlines()


def version_line(logname):
    lines = [ln for ln in log_stdout(logname) if ln.strip()]
    return lines[0] if lines else "(no stdout)"


# inputs
samples = {}
for stem in ["v1-compute", "v2-compute", "v3-compute",
             "u-suspend", "u-task-return", "u-await-member",
             "u-string", "u-unknown-name"]:
    p = f"{STEP}/samples/{stem}.kolt"
    samples[stem] = (sha(p), read(p).rstrip("\n"))

compiler = STEP + "/compiler/kolt_native.py"
native_rows = []
for ln in read(LOGS + "/native-summary.log").splitlines():
    m = re.match(r"variant=(\S+) args=(.*?) exit=(\d+) result='(.*)' log=(\S+)", ln)
    if m:
        native_rows.append(m.groups())

unsupported_rows = []
for ln in read(LOGS + "/unsupported-summary.log").splitlines():
    m = re.match(r"sample=(\S+) exit=(\d+) diagnostic_unsupported=(\S+) output_exists_after=(\S+) detail=(.*)", ln)
    if m:
        unsupported_rows.append(m.groups())

ir = {v: read(f"{BUILD}/{v}.ll").rstrip("\n") for v in ["v1", "v2", "v3"]}
artifacts = {}
for line in read(LOGS + "/artifact-manifest.log").splitlines():
    m = re.match(r"(\S+) sha256=(\S+) size=(\d+)", line)
    if m:
        artifacts[m.group(1)] = (m.group(2), m.group(3))

diff12 = "\n".join(difflib.unified_diff(
    ir["v1"].splitlines(), ir["v2"].splitlines(),
    fromfile="v1.ll", tofile="v2.ll", lineterm=""))

identity = read(LOGS + "/env-tool-identity.log")
tool_hash = {}
for label in ["opt", "llc", "llvm-config", "llvm-nm", "llvm-objdump", "gcc", "compiler"]:
    m = re.search(rf"^{label}=.*\n{label}_exists=True size=(\d+) sha256=(\S+)", identity, re.M)
    tool_hash[label] = (m.group(1), m.group(2)) if m else ("?", "?")

compat = read(LOGS + "/compat-step25.log")
taskcompat = read(LOGS + "/task-start-compat-step25.log")
delta_count = re.search(r"tracked_delta_count=(\d+)", taskcompat).group(1)
commits_since = re.search(r"commits_since_task_start=(\S+)", taskcompat).group(1)

out = []
out.append("# Observation — Step 25: first executable synchronous Kolt → native slice (#105)\n")
out.append("Step 25 DO evidence (candidate frozen pending primary attestation + independent CHECK; "
           "this observation makes no verdict). Criteria: `105-SRC-NATIVE-1`, `105-SRC-NATIVE-2`, `105-SRC-NATIVE-3` "
           "from `plan-step25-boundary.md` (sha256 "
           f"{sha(WT + '/.pdca/issue-104-105/rv1/plan-step25-boundary.md')}).\n")
out.append("Governing clause (verbatim): “Do not introduce a second production ownership "
           "implementation in FIR or require arbitrary Kotlin compatibility for newly "
           "specified Kolt semantics.”\n")

out.append("## Supported subset and explicit boundary\n")
out.append("""The isolated prototype `compiler/kolt_native.py` (sha256 """
             f"{sha(compiler)}) accepts exactly this subset and nothing else:\n")
out.append("""- one declaration: `fun NAME(p1: Int, ..., pk: Int): Int { ... }` with 1..8 parameters, every parameter and the result typed `Int`;
- body statements: zero or more `val`/`var` locals `val x = EXPR`, then exactly one final `return EXPR`;
- expressions: decimal i32 literals (0..2147483647), parameters and earlier locals, parentheses, unary `+`/`-`, binary `+` `-` `*` with `*` binding tighter;
- semantics: LLVM `i32` wrapping `add`/`sub`/`mul` (no `nsw`/`nuw`).

Everything outside the subset is rejected with `error: unsupported ...` on stderr, exit 1, and **no output file**:
`suspend`, `Task<...>`/any non-`Int` type, generics, member access (including `.await`), calls, imports,
strings/other literals, unknown or later names, duplicate/shadowing names, statements after `return`,
multiple declarations, control flow. Task, suspension/await, CLR interop and the full
`Reader.ReadAsync()` sample are **out of this step** and are not claimed.
""")

out.append("## Toolchain (pinned user-local LLVM 14, no install/download/sudo)\n")
out.append(f"- opt: `{LLVM_BIN}/opt` — {version_line('env-opt-version.log')} (sha256 {tool_hash['opt'][1]}, size {tool_hash['opt'][0]})\n")
out.append(f"- llc: `{LLVM_BIN}/llc` — {version_line('env-llc-version.log')} (sha256 {tool_hash['llc'][1]}, size {tool_hash['llc'][0]})\n")
out.append(f"- llvm-config: `{LLVM_BIN}/llvm-config` — {version_line('env-llvm-config-version.log')} (sha256 {tool_hash['llvm-config'][1]}, size {tool_hash['llvm-config'][0]})\n")
out.append(f"- llvm-nm: `{LLVM_BIN}/llvm-nm` (sha256 {tool_hash['llvm-nm'][1]}, size {tool_hash['llvm-nm'][0]}); llvm-objdump: `{LLVM_BIN}/llvm-objdump` (sha256 {tool_hash['llvm-objdump'][1]}, size {tool_hash['llvm-objdump'][0]})\n")
out.append(f"- gcc (host link only): `/usr/bin/gcc` — {version_line('env-gcc-version.log')} (sha256 {tool_hash['gcc'][1]}, size {tool_hash['gcc'][0]})\n")
out.append(f"- LLVM tools run with `LD_LIBRARY_PATH={LD_PATH}` (recorded in every LLVM-tool log); own host binaries are linked by the system gcc and need no LLVM rpath. Target triple: `x86_64-pc-linux-gnu` (in-IR and llc `-mtriple`). "
           "Context7 was consulted for LLVM LangRef/llc syntax before writing the emitter (its version note — current docs, 14 not confirmed by the service — is superseded by the pinned `--version` logs above).\n")

out.append("## Actual .kolt sources (105-SRC-NATIVE-1 input)\n")
for stem in ["v1-compute", "v2-compute", "v3-compute"]:
    h, text = samples[stem]
    out.append(f"### samples/{stem}.kolt (sha256 {h})\n\n```kolt\n{text}\n```\n")
out.append("v1 and v2 have the identical signature and name; only the body differs "
           "(`a * 3 + b; return t - 7` → `a * 5 + b; return t + 11`). "
           "v3 is a generality probe with two locals and different structure.\n")

out.append("## Generated LLVM IR (105-SRC-NATIVE-1/2)\n")
for v in ["v1", "v2", "v3"]:
    art = artifacts.get(f"build/{v}.ll", ("?", "?"))
    out.append(f"### build/{v}.ll (sha256 {art[0]}, size {art[1]})\n\n```llvm\n{ir[v]}\n```\n")
out.append("Controlled body edit — unified diff v1.ll → v2.ll:\n\n```diff\n" + diff12 + "\n```\n")
out.append("The signature line is identical; the computation changes (`mul i32 %a, 3` + `sub i32 %v2, 7` "
           "become `mul i32 %a, 5` + `add i32 %v2, 11`). The compiler contains no sample names or "
           "per-fixture bodies: it is a general recursive-descent emitter over the subset above.\n")

out.append("## Native execution with runtime arguments (105-SRC-NATIVE-1/2)\n")
out.append("Chain per variant (each step logged with argv/exit under `logs/`): "
           "`kolt_native.py` → `opt -disable-output -passes=verify` → "
           "`llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -O0` → `llvm-nm`/`llvm-objdump -d` → "
           "generated C host (symbol/arity parsed from the IR `define`) linked with `/usr/bin/gcc -O2` → "
           "native runs with argv integers. `nm` logs show `T compute`; the no-argument probe is an "
           "expected-negative usage exit 2, recorded separately and not counted as a success.\n")
out.append("| variant | args | exit | native result | log |\n|---|---|---|---|---|\n")
for variant, args, rc, result, logn in native_rows:
    out.append(f"| {variant} | {args} | {rc} | `{result}` | logs/{logn} |\n")
out.append("\nAt the same arguments the body edit changes the result "
           "(e.g. `(7, 5)`: v1 `19` vs v2 `51`; `(0, 0)`: v1 `-7` vs v2 `11`), "
           "and changing only the runtime arguments changes each variant's result — "
           "the computation is bound to the source body and to the call arguments, "
           "not to a ready-made kernel selected by fixture name.\n")

out.append("## Unsupported constructs rejected (105-SRC-NATIVE-3)\n")
out.append("| sample | compiler exit | `unsupported` diagnostic | output .ll created | detail |\n|---|---|---|---|---|\n")
for stem, rc, diag, exists_after, detail in unsupported_rows:
    out.append(f"| samples/{stem}.kolt (sha256 {samples[stem][0]}) | {rc} | {diag} | {exists_after} | {detail} |\n")
out.append("\nNo silent stub: every rejected sample exits 1 before any output is written "
           "(the emitter writes only after a full successful parse/check).\n")

out.append("## Artifact provenance\n")
out.append("| artifact | sha256 | size |\n|---|---|---|\n")
for rel in sorted(artifacts):
    if rel.endswith((".ll", ".o")) or "/host-" in rel:
        h, sz = artifacts[rel]
        out.append(f"| {rel} | {h} | {sz} |\n")
out.append(f"| compiler/kolt_native.py | {sha(compiler)} | {os.path.getsize(compiler)} |\n")
out.append(f"| run_step25.py | {sha(STEP + '/run_step25.py')} | {os.path.getsize(STEP + '/run_step25.py')} |\n")
out.append("Native executables `build/native-v{1,2,3}` are in `logs/artifact-manifest.log` "
           "(gcc-linked; rebuilt by the recipe below, not separately pinned here).\n")

out.append("## Compatibility (backward-compatible)\n")
out.append(f"- Per-step vs HEAD: `logs/compat-step25.log` RESULT="
           f"{re.search(r'RESULT=(PASS|FAIL)', compat).group(1)} (tracked diff vs HEAD confined to `.pdca/`; only the cycle status file).\n")
out.append(f"- Cumulative vs task-start `a35bd10c25993937e578e981adc92c2c908fc7a4`: `logs/task-start-compat-step25.log` RESULT="
           f"{re.search(r'RESULT=(PASS|FAIL)', taskcompat).group(1)} ({commits_since} commits, {delta_count} tracked paths, all under `.pdca/`).\n")
out.append("No production compiler/frontend/backend/stdlib, normal build, existing test, or accepted #104/#105 "
           "artifact was changed; baseline frontend lane (`make verify-frontend`, exit 0, 32 passed at task-start) "
           "is untouched by this isolated experiment and is not re-claimed as a new gate by this step.\n")

out.append("## Reproduction recipe\n")
out.append(f"""From the worktree `/home/alex/sources/kolt-lang-worktrees/issue-104-105` (pinned tools absolute; `L={HOME}/.local/llvm-14/usr/lib/llvm-14`):

```
export LD_LIBRARY_PATH={LD_PATH}
python3 .pdca/issue-104-105/rv1/step25/run_step25.py        # exit 0; rebuilds build/ and all logs/
```
Equivalently, per variant `v1` (same shape for `v2`, `v3`):

```
python3 $STEP/compiler/kolt_native.py $STEP/samples/v1-compute.kolt $STEP/build/v1.ll
$LLVM_BIN/opt -disable-output -passes=verify $STEP/build/v1.ll
$LLVM_BIN/llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -O0 $STEP/build/v1.ll -o $STEP/build/v1.o
$LLVM_BIN/llvm-nm $STEP/build/v1.o                            # expect: T compute
/usr/bin/gcc -O2 -std=c11 -Wall -Wextra -Werror $STEP/build/host-v1.c $STEP/build/v1.o -o $STEP/build/native-v1
$STEP/build/native-v1 7 5                                     # expect: 19 (v2: 51; v3: 40)
```
with `$STEP=/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25` and
`$LLVM_BIN={LLVM_BIN}`. Unsupported samples reproduce the exit-1 `unsupported` diagnostics in
`logs/compile-u-*.log`. The full machine-checked recomputation is `verify_step25.py` (independent
evaluator; writes `logs/verify-step25.log`).
""")

out.append("## Limits and non-claims\n")
out.append("""- This is an isolated prototype route, **not** the production parser/binder or stage-0 `koltc`, and not
  a production frontend/backend/stdlib change (the plan expressly allows DO to choose the route).
- Only the synchronous integer subset above is supported; Task/suspension/await, CLR interop, generics,
  member access, calls, control flow and the real `Reader.ReadAsync()` sample remain open requirements of
  #105 (all original `105-T/P/M/E/D/S` preserved, including direct CLR completion, fast/pending paths,
  both handoff orders, same-coroutine cross-thread resume `7 + 35 = 42`, races and the mixed synchronous
  prototype). This step does not accept or credit any of them.
- Arithmetic is i32 wrapping; argument sets used here stay far from overflow, and nodes wrap independently
  in the independent verifier's recomputation.
- The C host is generated from the emitted IR signature (symbol/arity) per variant; it performs no
  computation itself beyond argument parsing and printing the native call's result.
- No commit is made before independent CHECK acceptance; no push/PR/fetch/tracking/publication.
""")

text = "".join(out)
assert "105-SRC-NATIVE-1" in text and "105-SRC-NATIVE-2" in text and "105-SRC-NATIVE-3" in text
open(STEP + "/observation-step25.md", "w", encoding="utf-8", newline="\n").write(text)
print(f"wrote observation-step25.md bytes={len(text.encode())} sha256={sha(STEP + '/observation-step25.md')}")
