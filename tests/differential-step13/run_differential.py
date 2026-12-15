#!/usr/bin/env python3
"""Differential harness for issue-61 step 13 (S-13.1): stage 1 vs JVM oracle.

For comparable inputs in intentionally shared semantics (Fib and sumSquares
byte-identical sources), the new stage-1 path and the existing JVM frontend
(koltc via scripts/kolt.sh, used only as a separate oracle) must give the
same observable result through one identical ExecRunner host.

Primary assertion (mode=all): pairwise equality stage1 == legacy per
(input, workload). Matching a constant or C# alone is NOT the proof; the
accepted anchors Fib(10)=55 / sumSquares(10)=285 are checked secondarily
for both paths and labelled as anchors, never as the differential proof.

Negative control (mode=pair): comparing stage1 fib(10) against legacy
sumSquares(10) must come out unequal (exit 1), proving the comparison
distinguishes results instead of vacuously passing.

RESULTS.md is generated only by write_results_md() below from the recorded
JSON of an --mode all run. Timing fields printed by ExecRunner (elapsed /
alloc) are recorded per block but are not judged here: this harness makes
no timing, Roslyn or #46 claim.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TIMEOUT_S = 120

WORKLOADS = {
    "fib": {"type": "FibKt", "method": "fib", "inputs": [0, 1, 2, 10, 15, 20],
            "stage1": "stage1-fib/app/FibProgram.dll", "legacy": "legacy-fib/LegacyFib.dll"},
    "sumSquares": {"type": "SumSquaresKt", "method": "sumSquares", "inputs": [0, 1, 3, 10, 20, 100],
                   "stage1": "stage1-sum-squares/app/SumSquaresProgram.dll",
                   "legacy": "legacy-sumSquares/LegacySumSquares.dll"},
}
ANCHORS = {("fib", 10): 55, ("sumSquares", 10): 285}


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_record(path: Path):
    p = Path(path)
    return {"path": str(p), "bytes": p.stat().st_size, "sha256": sha256_of(p)}


def clean_env(extra=None):
    env = {}
    for k in ("PATH", "HOME", "LANG", "LC_ALL"):
        if k in os.environ:
            env[k] = os.environ[k]
    dotnet_bin = shutil.which("dotnet")
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    env["DOTNET_NOLOGO"] = "1"
    if dotnet_bin:
        env["DOTNET_ROOT"] = str(Path(dotnet_bin).resolve().parent)
    for k in list(env):
        if k.startswith("DOTNET_") and k not in ("DOTNET_CLI_TELEMETRY_OPTOUT", "DOTNET_NOLOGO", "DOTNET_ROOT"):
            del env[k]
    if extra:
        env.update(extra)
    return env


def parse_runner_output(text):
    fields = {}
    for line in text.splitlines():
        if line.startswith("EXECRUNNER "):
            fields["execrunner_line"] = line
        if line.startswith("framework="):
            fields.setdefault("framework", line[len("framework="):].strip())
            continue
        for m in re.finditer(r"(input|result_each|calls|checksum|expected|framework|runtime_version|elapsed_ms|alloc_bytes)=(\S+)", line):
            fields.setdefault(m.group(1), m.group(2))
    return fields


def run_one(args, workload, path_key, inp, env):
    spec = WORKLOADS[workload]
    dll = args.artifacts / spec[path_key]
    tag = f"{workload}-{path_key}-in{inp}"
    argv = ["dotnet", str(args.runner_dll),
            "--dll", str(dll), "--type", spec["type"], "--method", spec["method"],
            "--input", str(inp), "--warmup-calls", "0", "--calls", "1"]
    dirs = [str(dll.parent)]
    stdlib_rt = ROOT / "build/clr-stdlib-rt/dll"
    if stdlib_rt.is_dir():
        dirs.append(str(stdlib_rt))
    for d in dirs:
        argv += ["--resolve-dir", d]
    args.raw_dir.mkdir(parents=True, exist_ok=True)
    log_path = args.raw_dir / f"{tag}.log"
    if log_path.exists():
        raise RuntimeError(f"raw log already exists (never overwrite): {log_path}")
    start = time.perf_counter()
    with open(log_path, "w") as lf:
        lf.write(f"RUN_ID={tag}\nASSIGNED_BEFORE_RUN log={log_path}\nARGV: {' '.join(argv)}\n")
        lf.flush()
        proc = subprocess.run(argv, stdout=lf, stderr=subprocess.STDOUT, env=env,
                              cwd=str(ROOT), timeout=TIMEOUT_S)
    wall_ms = round((time.perf_counter() - start) * 1000.0, 3)
    text = log_path.read_text(errors="replace")
    fields = parse_runner_output(text)
    rec = {"tag": tag, "path": path_key, "workload": workload, "input": inp,
           "exit": proc.returncode, "wall_ms_process_info_only": wall_ms,
           "argv": argv, "log": str(log_path), "fields": fields}
    if proc.returncode != 0 or "result_each" not in fields:
        rec["error"] = f"runner exit {proc.returncode} or missing result_each (see {log_path})"
        return rec
    rec["result"] = int(fields["result_each"])
    return rec


def resolve_cell(spec):
    path_key, _, workload = spec.partition(":")
    if path_key not in ("stage1", "legacy") or workload not in WORKLOADS:
        raise argparse.ArgumentTypeError(f"bad cell {spec!r}; expected stage1|legacy:fib|sumSquares")
    return path_key, workload


def write_results_md(data, out_path: Path):
    lines = []
    lines.append("# Step 13 — differential check (A-07 kernel): stage 1 vs JVM frontend")
    lines.append("")
    lines.append("Generated by `tests/differential-step13/run_differential.py` (`write_results_md`) "
                 "from the recorded JSON of the differential run. The JVM frontend (koltc) is a "
                 "separate oracle only — not part of stage 1 and not a fallback. No timing, Roslyn "
                 "or #46 claim is made here; Step 10 paths are not used or touched by this harness.")
    lines.append("")
    lines.append("## Environment (pinned)")
    env = data["environment"]
    lines.append(f"- dotnet SDK: `{env.get('dotnet_version')}`; java (stage-0/JVM-oracle segments only): `{env.get('java_version')}`")
    lines.append(f"- effective framework per runner block: `{env.get('frameworks')}`")
    lines.append(f"- artifacts out: `{env.get('artifacts')}`")
    lines.append("")
    lines.append("## Sources and artifacts (bound to this run)")
    lines.append("| item | bytes | sha256 |")
    lines.append("|---|---|---|")
    for item in data["inputs"]:
        lines.append(f"| `{item['path']}` | {item['bytes']} | `{item['sha256']}` |")
    lines.append(f"- compile-refs: `{data['compile_refs']}`")
    lines.append("")
    lines.append("## Pairwise differential results (primary assertion: stage1 == legacy)")
    lines.append("| workload | input | stage1 | legacy (JVM oracle) | equal |")
    lines.append("|---|---:|---:|---:|:---:|")
    for row in data["rows"]:
        lines.append(f"| {row['workload']} | {row['input']} | {row['stage1']} | {row['legacy']} | {row['equal']} |")
    lines.append("")
    lines.append("## Anchors (secondary sanity only — not the differential proof)")
    for text in data["anchors"]:
        lines.append(f"- {text}")
    lines.append("")
    lines.append("## Negative control")
    lines.append("Comparing stage1 fib(10) against legacy sumSquares(10) (55 vs 285) is run separately "
                 "with `--mode pair`; it must exit 1 with MISMATCH, proving the comparison distinguishes results.")
    lines.append("")
    lines.append("## Limits")
    lines.append("- Kernel scope only: Fib and sumSquares at the listed comparable (non-negative) inputs in "
                 "intentionally shared semantics (byte-identical sources). No claim for the rest of the matrix, "
                 "step-12 constructs, Roslyn performance, execution timing or the #46 gate.")
    lines.append("- One identical ExecRunner host observes both artifacts; elapsed/alloc fields in raw logs are "
                 "recorded but not judged by this harness.")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--artifacts", required=True, type=Path)
    ap.add_argument("--runner-dll", required=True, type=Path)
    ap.add_argument("--raw-dir", required=True, type=Path)
    ap.add_argument("--mode", choices=["all", "pair"], default="all")
    ap.add_argument("--left", type=resolve_cell, help="pair mode: e.g. stage1:fib")
    ap.add_argument("--right", type=resolve_cell, help="pair mode: e.g. legacy:sumSquares")
    ap.add_argument("--input", type=int, default=10)
    ap.add_argument("--json-out")
    ap.add_argument("--results-md")
    ap.add_argument("--java-version", default="recorded in prepare log")
    args = ap.parse_args(argv)
    args.artifacts = args.artifacts.resolve()
    args.runner_dll = args.runner_dll.resolve()
    env = clean_env()

    if args.mode == "pair":
        if not args.left or not args.right:
            ap.error("--mode pair requires --left and --right")
        a = run_one(args, args.left[1], args.left[0], args.input, env)
        b = run_one(args, args.right[1], args.right[0], args.input, env)
        for rec in (a, b):
            print(f"CELL {rec['tag']} exit={rec['exit']} result={rec.get('result')} log={rec['log']}")
        if "result" not in a or "result" not in b:
            print("ERROR: missing result"); return 2
        if a["result"] == b["result"]:
            print(f"MATCH left={a['result']} right={b['result']} input={args.input}")
            return 0
        print(f"MISMATCH left={a['result']} right={b['result']} input={args.input}")
        return 1

    # mode=all
    missing = [str(args.artifacts / WORKLOADS[w][p]) for w in WORKLOADS for p in ("stage1", "legacy")
               if not (args.artifacts / WORKLOADS[w][p]).is_file()]
    if missing or not args.runner_dll.is_file():
        print(f"ERROR missing artifacts/runner: {missing} runner={args.runner_dll}", file=sys.stderr)
        return 2

    rows = []
    results = {}
    frameworks = set()
    all_ok = True
    for workload, spec in WORKLOADS.items():
        for inp in spec["inputs"]:
            cells = {}
            for path_key in ("stage1", "legacy"):
                rec = run_one(args, workload, path_key, inp, env)
                print(f"CELL {rec['tag']} exit={rec['exit']} result={rec.get('result')} log={rec['log']}")
                if "result" not in rec:
                    print(f"ERROR {rec.get('error')}", file=sys.stderr)
                    all_ok = False
                    cells[path_key] = None
                else:
                    cells[path_key] = rec["result"]
                    frameworks.add(rec["fields"].get("framework", "?"))
            equal = cells.get("stage1") is not None and cells.get("stage1") == cells.get("legacy")
            all_ok = all_ok and equal
            rows.append({"workload": workload, "input": inp, "stage1": cells.get("stage1"),
                         "legacy": cells.get("legacy"), "equal": equal})
            results[(workload, inp)] = cells

    anchors = []
    for (workload, inp), expected in sorted(ANCHORS.items()):
        cells = results.get((workload, inp), {})
        for path_key in ("stage1", "legacy"):
            ok = cells.get(path_key) == expected
            anchors.append(f"{workload}({inp}) {path_key}={cells.get(path_key)} expected={expected} anchor_ok={ok}")
            all_ok = all_ok and ok

    inputs = []
    source_pairs = [
        (ROOT / "tests/semantic-core/fixtures/positive/fib.kolt", WORKLOADS["fib"]),
        (ROOT / "tests/semantic-core/fixtures/positive/sum-squares.kolt", WORKLOADS["sumSquares"]),
    ]
    for src, spec in source_pairs:
        inputs.append(file_record(src))
        for path_key in ("stage1", "legacy"):
            inputs.append(file_record(args.artifacts / spec[path_key]))
    refs_file = args.artifacts / "compile-refs.txt"
    refs_hash = sha256_of(refs_file) if refs_file.is_file() else "missing"
    dotnet_ver = subprocess.run(["dotnet", "--version"], capture_output=True, text=True, env=env).stdout.strip()

    data = {"schema": "differential-step13-v1", "rows": rows, "anchors": anchors,
            "pairwise_all_equal": all(r["equal"] for r in rows),
            "inputs": inputs, "compile_refs": refs_hash,
            "environment": {"dotnet_version": dotnet_ver, "java_version": args.java_version,
                            "frameworks": sorted(frameworks), "artifacts": str(args.artifacts)}}
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.results_md:
        write_results_md(data, Path(args.results_md))
    print(f"PAIRWISE_ALL_EQUAL={data['pairwise_all_equal']}")
    for a in anchors:
        print(f"ANCHOR {a}")
    print("DIFFERENTIAL_ALL_PASS=" + str(all_ok))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
