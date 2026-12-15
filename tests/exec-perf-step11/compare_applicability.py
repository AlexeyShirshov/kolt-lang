#!/usr/bin/env python3
"""Step 17 applicability check for the accepted Step 11 execution measurements.

Compares, per workload (fib, sumSquares) and per path (stage1, legacy, csharp),
the workload-method IL body of the artifacts that were actually measured in
Step 11 (``.pdca/issue-61/rv1/step-11/prepared``, measurement R04) with the
artifacts rebuilt from the current product (Step 17 ``prepared``), plus the
material execution conditions that are checkable from this worktree:

* normalized IL bodies (see ``normalize_body`` — the normalization strips only
  raw IL offsets (branch targets become instruction indices, preserving the
  control-flow graph), comments and whitespace. Opcode sequence, instruction
  byte lengths, operand values (constants, local indices, resolved call
  targets, types), code size, maxstack and the locals list (slot order and
  types) are all preserved, so no execution-relevant difference is hidden);
* workload source inputs (git blob identity between the measurement revision
  and the current revision; the record-only Step 10 C# cases by pinned hash);
* backend/toolchain source identity (bir2cir, ilemit, koltc, scripts/kolt.sh);
* the exact compile-reference list file used for preparation;
* companion files beside each artifact dll.

Equal program output is never used as the equivalence criterion: final
artifacts are additionally run through ``measure.py --equivalence-only`` in
the Step 17 evidence, but the applicability decision rests on the normalized
IL bodies and the conditions above. IL dumps are inspection outside any
timing bound (same ilspycmd invocation shape as measure.py).
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MEASUREMENT_REV_DEFAULT = "6f1ca9ab2fa1ccca0ba3ce4de8b45d55b5b4e303"

CELLS = [
    ("fib", "stage1", "FibKt", "fib", "stage1-fib/app/FibProgram.dll"),
    ("fib", "legacy", "FibKt", "fib", "legacy-fib/LegacyFib.dll"),
    ("fib", "csharp", "CompilerPerfStep10.Fib", "FibValue", "csharp-fib/FibCSharp.dll"),
    ("sumSquares", "stage1", "SumSquaresKt", "sumSquares", "stage1-sum-squares/app/SumSquaresProgram.dll"),
    ("sumSquares", "legacy", "SumSquaresKt", "sumSquares", "legacy-sumSquares/LegacySumSquares.dll"),
    ("sumSquares", "csharp", "CompilerPerfStep10.SumSquares", "SumSquaresValue", "csharp-sumSquares/SumSquaresCSharp.dll"),
]

TRACKED_SOURCES = [
    "tests/semantic-core/fixtures/positive/fib.kolt",
    "tests/semantic-core/fixtures/positive/sum-squares.kolt",
]
BACKEND_AREAS = [
    "src/compiler/bir2cir",
    "src/compiler/ilemit",
    "src/compiler/koltc",
    "scripts/kolt.sh",
]
# Record-only Step 10 C# inputs: pinned hashes from the Step 11 RESULTS table.
STEP10_CS = {
    "tests/compiler-perf-step10/cases/Fib.cs": "23e1a023a5f206becb06c07f741494d85d36c8adf1a0fd6ee56ffac963f0101c",
    "tests/compiler-perf-step10/cases/SumSquares.cs": "e2e9a44cdb7e4c64abf7fd39bdb346586a3760a25728a02e20edf273de6af6fb",
}


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git_out(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=str(ROOT))
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def normalize_body(dump_text: str, type_name: str, method_name: str):
    """Normalized workload-method body: see module docstring for what is kept/stripped."""
    lines = dump_text.splitlines()
    end_idx = None
    for i, ln in enumerate(lines):
        if f"// end of method {type_name}::{method_name}" in ln or ln.rstrip().endswith(f"::{method_name}"):
            end_idx = i
            break
    if end_idx is None:
        raise ValueError(f"method end not found for {type_name}::{method_name}")
    start_idx = None
    for i in range(end_idx, -1, -1):
        if lines[i].strip().startswith(".method "):
            start_idx = i
            break
    if start_idx is None:
        raise ValueError(f"method start not found for {type_name}::{method_name}")
    seg = lines[start_idx:end_idx + 1]
    seg_text = "\n".join(seg)
    m = re.search(r"// Code size: (\d+)", seg_text)
    code_size = int(m.group(1)) if m else None
    m = re.search(r"\.maxstack\s+(\d+)", seg_text)
    maxstack = int(m.group(1)) if m else None
    locals_list = []
    lm = re.search(r"\.locals init \(\n(.*?)\n\t\t\)", seg_text, re.S)
    if lm:
        for ln in lm.group(1).splitlines():
            s = re.sub(r"^\[\d+\]\s*", "", ln.strip())
            if s:
                locals_list.append(s)
    sig_lines = []
    for ln in seg:
        sig_lines.append(ln.strip())
        if "cil managed" in ln:
            break
    sig = re.sub(r"\s+", " ", " ".join(sig_lines))
    sig = sig.replace(".method public static ", "").replace(" cil managed", "").strip()
    instrs = []
    for ln in seg:
        m = re.match(r"\s*IL_([0-9a-fA-F]+):\s+(\S+)(?:\s+(.*\S))?\s*$", ln)
        if m:
            instrs.append((int(m.group(1), 16), m.group(2), (m.group(3) or "").strip()))
    if not instrs or code_size is None:
        raise ValueError(f"no instructions/code size for {type_name}::{method_name}")
    off_to_idx = {off: i for i, (off, _, _) in enumerate(instrs)}
    out = [f"sig={sig}",
           f"codesize={code_size} maxstack={maxstack} locals={locals_list}"]
    for i, (off, op, operand) in enumerate(instrs):
        nxt = instrs[i + 1][0] if i + 1 < len(instrs) else code_size
        norm_operand = re.sub(
            r"IL_([0-9a-fA-F]+)",
            lambda mm: f"->#{off_to_idx.get(int(mm.group(1), 16), '?' + mm.group(1))}",
            operand)
        out.append(f"{i}: {op} {norm_operand} len={nxt - off}".rstrip())
    text = "\n".join(out) + "\n"
    meta = {"code_size": code_size, "maxstack": maxstack, "locals": locals_list,
            "signature": sig, "instruction_count": len(instrs)}
    return text, hashlib.sha256(text.encode()).hexdigest(), meta


def dump_il(ilspycmd, dll: Path, type_name: str, out_path: Path, env):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    argv = [ilspycmd, "-il", "-t", type_name, str(dll)]
    proc = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=300, cwd=str(ROOT))
    out_path.write_text(proc.stdout + ("\nSTDERR:\n" + proc.stderr if proc.stderr else ""))
    if proc.returncode != 0:
        raise RuntimeError(f"ilspycmd {dll} exit {proc.returncode} (see {out_path})")
    return proc.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--old-artifacts", type=Path, required=True,
                    help="directory with the actually measured Step 11 artifacts (prepared/)")
    ap.add_argument("--new-artifacts", type=Path, required=True,
                    help="directory with artifacts rebuilt from the current product (prepared/)")
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--old-rev", default=MEASUREMENT_REV_DEFAULT,
                    help="revision whose stage-1 artifacts were measured in Step 11")
    ap.add_argument("--new-rev", default="HEAD")
    args = ap.parse_args()

    ilspycmd = shutil.which("ilspycmd")
    if not ilspycmd:
        raise SystemExit("ilspycmd not on PATH (inspection tool, outside timing)")
    env = {k: v for k, v in os.environ.items() if not k.startswith("DOTNET_")}
    dotnet_bin = shutil.which("dotnet")
    if dotnet_bin:
        env["DOTNET_ROOT"] = str(Path(dotnet_bin).resolve().parent)
    env["DOTNET_ROLL_FORWARD"] = "LatestMajor"
    ver = subprocess.run([ilspycmd, "--version"], capture_output=True, text=True, env=env, cwd=str(ROOT))
    version_lines = (ver.stdout + ver.stderr).strip().splitlines()[:2]

    norm_dir = args.out_json.parent / "normalized"
    cells = {}
    all_equal = True
    for workload, path, type_name, method, rel in CELLS:
        key = f"{workload}/{path}"
        old_dll = args.old_artifacts / rel
        new_dll = args.new_artifacts / rel
        for label, dll in (("old", old_dll), ("new", new_dll)):
            if not dll.is_file():
                raise SystemExit(f"missing artifact {dll} (run prepare.sh first)")
        old_dump = dump_il(ilspycmd, old_dll, type_name,
                           args.out_json.parent / "il-old" / f"{workload}-{path}.il.txt", env)
        new_dump = dump_il(ilspycmd, new_dll, type_name,
                           args.out_json.parent / "il-new" / f"{workload}-{path}.il.txt", env)
        old_text, old_sha, old_meta = normalize_body(old_dump, type_name, method)
        new_text, new_sha, new_meta = normalize_body(new_dump, type_name, method)
        equal = old_text == new_text
        all_equal = all_equal and equal
        (norm_dir).mkdir(parents=True, exist_ok=True)
        if equal:
            (norm_dir / f"{workload}-{path}.txt").write_text(new_text)
        else:
            (norm_dir / f"{workload}-{path}-old.txt").write_text(old_text)
            (norm_dir / f"{workload}-{path}-new.txt").write_text(new_text)
        cells[key] = {
            "old_dll": str(old_dll), "old_dll_sha256": sha256_of(old_dll),
            "new_dll": str(new_dll), "new_dll_sha256": sha256_of(new_dll),
            "normalized_equal": equal,
            "normalized_sha256_old": old_sha, "normalized_sha256_new": new_sha,
            "old": old_meta, "new": new_meta,
        }
        print(f"CELL {key} normalized_equal={equal} sha={old_sha[:16]} codesize={old_meta['code_size']}", flush=True)

    conditions = {}
    # Tracked workload sources: same git blob at measurement and current revision.
    for p in TRACKED_SOURCES:
        _, a, _ = git_out("rev-parse", f"{args.old_rev}:{p}")
        _, b, _ = git_out("rev-parse", f"{args.new_rev}:{p}")
        conditions[f"source:{p}"] = {"old_blob": a, "new_blob": b, "equal": a == b and bool(a)}
    # Backend/toolchain areas unchanged between the revisions.
    for area in BACKEND_AREAS:
        _, d, _ = git_out("diff", "--name-only", f"{args.old_rev}..{args.new_rev}", "--", area)
        conditions[f"backend:{area}"] = {"changed_files": [x for x in d.splitlines() if x], "equal": d == ""}
    # Record-only Step 10 C# cases by pinned hash (untracked at both revisions).
    for p, pref in STEP10_CS.items():
        fp = ROOT / p
        conditions[f"step10:{p}"] = {"sha256": sha256_of(fp) if fp.is_file() else None,
                                     "matches_step11_results": bool(fp.is_file()) and sha256_of(fp) == pref}
    # Exact compile-reference list file used by prepare.sh.
    old_refs = args.old_artifacts / "compile-refs.txt"
    new_refs = args.new_artifacts / "compile-refs.txt"
    if old_refs.is_file() and new_refs.is_file():
        conditions["compile_refs"] = {
            "old_sha256": sha256_of(old_refs), "new_sha256": sha256_of(new_refs),
            "equal": old_refs.read_bytes() == new_refs.read_bytes(),
            "count": len(new_refs.read_text().splitlines()),
        }
    # Companion files beside each artifact dll.
    for workload, path, _t, _m, rel in CELLS:
        old_dir = (args.old_artifacts / rel).parent
        new_dir = (args.new_artifacts / rel).parent
        conditions[f"companion:{workload}/{path}"] = {
            "old": sorted(os.listdir(old_dir)), "new": sorted(os.listdir(new_dir)),
            "equal": sorted(os.listdir(old_dir)) == sorted(os.listdir(new_dir)),
        }
    cond_ok = all(
        (v.get("equal", False) if "equal" in v else v.get("matches_step11_results", False))
        for v in conditions.values())
    print(f"CONDITIONS all_ok={cond_ok}", flush=True)
    for k, v in conditions.items():
        print(f"COND {k} {v}", flush=True)

    _, head, _ = git_out("rev-parse", "HEAD")
    data = {
        "schema": "exec-perf-step17-applicability/v1",
        "old_rev": args.old_rev, "new_rev": args.new_rev, "head": head,
        "il_tool": {"path": ilspycmd, "version_lines": version_lines},
        "normalization": ("branch targets IL offset -> instruction index; comments/whitespace stripped; "
                          "opcode sequence, instruction byte lengths, operands (constants, local indices, "
                          "resolved call targets, types), code size, maxstack, locals (slot order/types) and "
                          "signature preserved"),
        "cells": cells,
        "conditions": conditions,
        "all_normalized_equal": all_equal,
        "conditions_ok": cond_ok,
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
    print(f"APPLICABILITY_JSON {args.out_json} sha256={sha256_of(args.out_json)}")
    print("ALL_EQUAL" if (all_equal and cond_ok) else "DIFFERENCES_FOUND")
    return 0 if (all_equal and cond_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
