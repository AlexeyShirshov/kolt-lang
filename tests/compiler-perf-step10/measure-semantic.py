#!/usr/bin/env python3
"""P3 comparable semantic-work measurement for the issue-61 step-10 baseline.

Bounded operation (identical intent on both sides), measured warm in-process:
  read source + identical compile-reference list, parse, bind the source to a
  semantic model. NO BIR/CIL emission, NO backend, NO DLL output.

  Kolt side: existing semantic CLI form `Kolt.Semantic <src.kolt>
  --compile-refs <refs>` WITHOUT --emit-bir (parse via the #59 frontend +
  binding to selected declarations over the references + bound-model dump to
  a discarded writer). Invoked through the existing InProcessRunner host.
  Bound-call count is taken from one non-measured direct CLI run per workload.

  Roslyn side: `semantic-runner` performing ParseText + CSharpCompilation.Create
  over the identical references + GetSemanticModel + GetOperation on EVERY
  expression + GetSymbolInfo on every invocation + GetDeclaredSymbol on every
  method + GetDiagnostics error check. No Emit call is made.

This is a separate measure from P1/P2 in measure.py, which measure FULL
compilation (P2 ratios there are warm full-compile ratios, not semantic).
Ratios here are only for the P3 operation as defined above; recorded
asymmetries (Kolt model-dump formatting included; Roslyn binder covers the
full C# language while the Kolt core is a bounded slice) are stated in the
generated report. Fails nonzero on any invocation failure or count mismatch.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TFM = "net10.0"

WORKLOADS = {
    "fib": {
        "kolt_source": "tests/semantic-core/fixtures/positive/fib.kolt",
        "cs_source": "tests/compiler-perf-step10/cases/Fib.cs",
    },
    "sumSquares": {
        "kolt_source": "tests/semantic-core/fixtures/positive/sum-squares.kolt",
        "cs_source": "tests/compiler-perf-step10/cases/SumSquares.cs",
    },
}
CALL_PREFIXES = ("CALL ", "KOTLIN_CALL ", "STDLIB_CALL ", "METADATA_CALL ",
                 "ARRAY_NEW ", "ARRAY_GET ", "ARRAY_LEN ", "ARRAY_SET ")


def sha256(p):
    h = hashlib.sha256()
    h.update(Path(p).read_bytes())
    return h.hexdigest()


def file_record(p):
    p = Path(p)
    return {"path": str(p), "bytes": p.stat().st_size, "sha256": sha256(p)}


def stats(values):
    vals = sorted(values)
    if not vals:
        return {"n": 0}
    out = {"n": len(vals), "min": vals[0], "max": vals[-1],
           "median": statistics.median(vals), "mean": statistics.fmean(vals)}
    if len(vals) >= 2:
        out["stdev"] = statistics.stdev(vals)
        q1, _q2, q3 = statistics.quantiles(vals, n=4, method="inclusive")
        out["q1"], out["q3"] = q1, q3
        out["iqr"] = q3 - q1
        out["iqr_pct_of_median"] = (100.0 * (q3 - q1) / out["median"]) if out["median"] else None
    return out


def ratio_block(kolt_stats, roslyn_stats):
    if kolt_stats.get("n", 0) == 0 or roslyn_stats.get("n", 0) == 0:
        return {"ratio_of_medians": None}
    med_k, med_r = kolt_stats["median"], roslyn_stats["median"]
    block = {"ratio_of_medians": med_k / med_r if med_r else None}
    if "q1" in kolt_stats and "q1" in roslyn_stats and roslyn_stats["q3"] and roslyn_stats["q1"]:
        block["quartile_ratio_interval"] = [kolt_stats["q1"] / roslyn_stats["q3"],
                                            kolt_stats["q3"] / roslyn_stats["q1"]]
    return block


def fmt(v):
    return f"{v:,.1f}" if isinstance(v, float) else str(v)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refs-file", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--results-md")
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--iterations", type=int, default=25)
    ap.add_argument("--runner-dll", default=str(ROOT / "build/compiler-perf-step10-runner/InProcessRunner.dll"))
    ap.add_argument("--semantic-runner-dll", default=str(ROOT / "build/compiler-perf-step10-semantic-runner/SemanticRunner.dll"))
    ap.add_argument("--semantic-dll", default=str(ROOT / "build/semantic-core/Kolt.Semantic.dll"))
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    spec_dir = out_dir / "p3-specs"
    work_dir = out_dir / "p3-work"
    spec_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    refs_path = Path(args.refs_file)
    if not refs_path.is_absolute():
        refs_path = (ROOT / refs_path)
    refs = [l.strip() for l in refs_path.read_text().splitlines() if l.strip()]
    refs_arg = ";".join(refs)
    for p in (args.runner_dll, args.semantic_runner_dll, args.semantic_dll):
        if not Path(p).is_file():
            raise SystemExit(f"prerequisite missing (run prepare.sh): {p}")
    dotnet = shutil.which("dotnet") or "dotnet"
    sdk_ver = subprocess.run([dotnet, "--version"], capture_output=True, text=True).stdout.strip()
    sdk_root = Path(shutil.which("dotnet")).resolve().parent / "sdk" / sdk_ver / "Roslyn" / "bincore"

    env = dict(os.environ)
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"

    result = {"protocol": {"warmup": args.warmup, "iterations": args.iterations,
                           "metric": "warm in-process elapsed ms + allocated bytes (GC totals)"},
              "workloads": {}}
    iter_re = re.compile(r"stage=(\S+) elapsed_ms=([\d.]+) allocated_bytes=(\d+) exit=(\d+)")
    ros_re = re.compile(r"elapsed_ms=([\d.]+) allocated_bytes=(\d+) expressions=(\d+) bound=(\d+) typed=(\d+) "
                        r"invocations=(\d+) inv_resolved=(\d+) declared=(\d+) errors=(\d+) exit=(\d+)")

    for workload, cfg in WORKLOADS.items():
        entry = {}
        # --- Kolt side: semantic-only CLI (no --emit-bir) via InProcessRunner
        spec = {"warmup": args.warmup, "iterations": args.iterations,
                "workRoot": str(work_dir / workload / "kolt"),
                "stages": [{"name": "kolt-semantic", "dll": str(Path(args.semantic_dll)),
                            "args": [str(ROOT / cfg["kolt_source"]), "--compile-refs", refs_arg]}]}
        spec_path = spec_dir / f"{workload}-kolt.json"
        spec_path.write_text(json.dumps(spec))
        log_path = spec_dir / f"{workload}-kolt.log"
        print(f"P3 {workload} kolt: warmup={args.warmup} iterations={args.iterations} -> {log_path}", flush=True)
        with open(log_path, "w") as lf:
            proc = subprocess.run([dotnet, str(args.runner_dll), str(spec_path)],
                                  stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT), timeout=1800)
        if proc.returncode != 0:
            raise RuntimeError(f"P3 kolt runner {workload} exit {proc.returncode} (see {log_path})")
        iterations = []
        for line in log_path.read_text().splitlines():
            if line.startswith("ITER kind=iter"):
                m = iter_re.search(line)
                if not m or m.group(1) != "kolt-semantic" or int(m.group(4)) != 0:
                    raise RuntimeError(f"P3 kolt {workload} bad ITER line: {line} (see {log_path})")
                iterations.append({"elapsed_ms": float(m.group(2)), "allocated_bytes": int(m.group(3)), "exit": 0})
        if len(iterations) != args.iterations:
            raise RuntimeError(f"P3 kolt {workload}: measured {len(iterations)} != expected {args.iterations}")
        # bound-call count from one non-measured direct CLI run (model dump)
        dump = subprocess.run([dotnet, str(args.semantic_dll), str(ROOT / cfg["kolt_source"]),
                               "--compile-refs", refs_arg],
                              capture_output=True, text=True, env=env, cwd=str(ROOT), timeout=600)
        dump_path = spec_dir / f"{workload}-kolt-modeldump.log"
        dump_path.write_text(dump.stdout + dump.stderr)
        if dump.returncode != 0 or "RESULT bound=true" not in dump.stdout:
            raise RuntimeError(f"P3 kolt model-dump {workload} exit {dump.returncode} (see {dump_path})")
        bound_calls = sum(1 for l in dump.stdout.splitlines() if l.startswith(CALL_PREFIXES))
        entry["kolt"] = {"iterations": iterations,
                         "elapsed_ms": stats([i["elapsed_ms"] for i in iterations]),
                         "allocated_bytes": stats([i["allocated_bytes"] for i in iterations]),
                         "bound_calls": bound_calls}
        print(f"P3 done {workload} kolt bound_calls={bound_calls}", flush=True)

        # --- Roslyn side: parse + bind, no emit (SemanticRunner)
        rlog_path = spec_dir / f"{workload}-roslyn.log"
        print(f"P3 {workload} roslyn: warmup={args.warmup} iterations={args.iterations} -> {rlog_path}", flush=True)
        with open(rlog_path, "w") as lf:
            proc = subprocess.run([dotnet, str(args.semantic_runner_dll), str(refs_path),
                                   str(ROOT / cfg["cs_source"]), str(args.warmup), str(args.iterations)],
                                  stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT), timeout=1800)
        if proc.returncode != 0:
            raise RuntimeError(f"P3 roslyn runner {workload} exit {proc.returncode} (see {rlog_path})")
        riterations = []
        host_line = None
        counts = None
        for line in rlog_path.read_text().splitlines():
            if line.startswith("HOST"):
                host_line = line
            if line.startswith("ITER kind=iter"):
                m = ros_re.search(line)
                if not m or int(m.group(10)) != 0 or int(m.group(9)) != 0:
                    raise RuntimeError(f"P3 roslyn {workload} bad ITER line: {line} (see {rlog_path})")
                rec = {"elapsed_ms": float(m.group(1)), "allocated_bytes": int(m.group(2)),
                       "expressions": int(m.group(3)), "bound": int(m.group(4)), "typed": int(m.group(5)),
                       "invocations": int(m.group(6)), "inv_resolved": int(m.group(7)),
                       "declared": int(m.group(8)), "errors": 0, "exit": 0}
                riterations.append(rec)
                c = {k: rec[k] for k in ("expressions", "bound", "typed", "invocations", "inv_resolved", "declared")}
                if counts is None:
                    counts = c
                elif counts != c:
                    raise RuntimeError(f"P3 roslyn {workload} unstable operation counts: {counts} vs {c}")
        if len(riterations) != args.iterations:
            raise RuntimeError(f"P3 roslyn {workload}: measured {len(riterations)} != expected {args.iterations}")
        entry["roslyn"] = {"iterations": riterations, "host_line": host_line, "counts": counts,
                           "elapsed_ms": stats([i["elapsed_ms"] for i in riterations]),
                           "allocated_bytes": stats([i["allocated_bytes"] for i in riterations])}
        entry["ratios"] = {
            "semantic_elapsed": ratio_block(entry["kolt"]["elapsed_ms"], entry["roslyn"]["elapsed_ms"]),
            "allocated": ratio_block(entry["kolt"]["allocated_bytes"], entry["roslyn"]["allocated_bytes"]),
        }
        result["workloads"][workload] = entry
        print(f"P3 done {workload} roslyn counts={counts}", flush=True)

    identity = {
        "dotnet_sdk": sdk_ver,
        "refs": {"count": len(refs), "sha256": sha256(refs_path)},
        "tools": {
            "semantic": file_record(args.semantic_dll),
            "inprocess_runner": file_record(args.runner_dll),
            "semantic_runner": file_record(args.semantic_runner_dll),
            "roslyn_csharp": file_record(sdk_root / "Microsoft.CodeAnalysis.CSharp.dll"),
            "roslyn_common": file_record(sdk_root / "Microsoft.CodeAnalysis.dll"),
        },
        "runtimeconfigs": {
            "Kolt.Semantic": file_record(str(Path(args.semantic_dll).with_suffix(".runtimeconfig.json"))),
            "SemanticRunner": file_record(str(Path(args.semantic_runner_dll).with_suffix(".runtimeconfig.json"))),
        },
    }
    result["identity"] = identity
    (out_dir / "semantic-results.json").write_text(json.dumps(result, indent=1))
    print(f"wrote {out_dir / 'semantic-results.json'}", flush=True)

    if args.results_md:
        lines = []
        lines.append("# Step-10 comparable semantic-work baseline (P3) — RESULTS (generated by measure-semantic.py)")
        lines.append("")
        lines.append("Direct measurement of comparable SEMANTIC work (parse + bind, no emission) for the")
        lines.append("accepted Fib/sumSquares pairs. This is separate from RESULTS.md (P1 process-level and")
        lines.append("P2 warm in-process FULL compilation). P3 ratios below are only for the operation defined")
        lines.append("here. This is NOT a generated-program measurement (A-09) and NOT a #46 re-evaluation.")
        lines.append("")
        lines.append("## Pinned identity")
        lines.append("")
        import datetime
        lines.append(f"- measured_at_utc: `{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}`")
        lines.append(f"- dotnet_sdk (`dotnet --version`): `{sdk_ver}`")
        lines.append(f"- compile refs: count={len(refs)}, file sha256 `{identity['refs']['sha256']}`")
        for name, rec in identity["tools"].items():
            lines.append(f"- {name}: `{rec['sha256']}` ({rec['bytes']} B)")
        for wl, entry in result["workloads"].items():
            lines.append("")
            lines.append(f"## Workload: {wl}")
            lines.append("")
            lines.append(f"- semantic elapsed (ms): Kolt median {fmt(entry['kolt']['elapsed_ms']['median'])} "
                         f"(n={entry['kolt']['elapsed_ms']['n']}, IQR {fmt(entry['kolt']['elapsed_ms']['iqr'])}), "
                         f"Roslyn median {fmt(entry['roslyn']['elapsed_ms']['median'])} "
                         f"(n={entry['roslyn']['elapsed_ms']['n']}, IQR {fmt(entry['roslyn']['elapsed_ms']['iqr'])}); "
                         f"ratio of medians {entry['ratios']['semantic_elapsed']['ratio_of_medians']:.3f}, "
                         f"quartile-ratio interval {entry['ratios']['semantic_elapsed'].get('quartile_ratio_interval')}")
            lines.append(f"- allocated bytes: Kolt median {fmt(entry['kolt']['allocated_bytes']['median'])}, "
                         f"Roslyn median {fmt(entry['roslyn']['allocated_bytes']['median'])}; "
                         f"ratio of medians {entry['ratios']['allocated']['ratio_of_medians']:.3f}, "
                         f"quartile-ratio interval {entry['ratios']['allocated'].get('quartile_ratio_interval')}")
            lines.append(f"- bound work counts: Kolt bound calls (model dump: CALL/KOTLIN_CALL/STDLIB_CALL/"
                         f"METADATA_CALL/ARRAY_* lines) = {entry['kolt']['bound_calls']}; "
                         f"Roslyn counts per iteration {entry['roslyn']['counts']}; host: `{entry['roslyn']['host_line']}`")
        lines.append("")
        lines.append("## Bounds and asymmetries (read before using the ratios)")
        lines.append("")
        lines.append("- Kolt operation: `Kolt.Semantic <src.kolt> --compile-refs <refs>` WITHOUT `--emit-bir`")
        lines.append("  (parse via #59 AST + binding over the identical 170-reference list + bound-model dump")
        lines.append("  to a discarded writer). No BIR serialization, no bir2cir, no ilemit, no DLL.")
        lines.append("- Roslyn operation: ParseText + CSharpCompilation.Create over the identical references +")
        lines.append("  GetSemanticModel + GetOperation on every expression + GetSymbolInfo on every invocation +")
        lines.append("  GetDeclaredSymbol on every method + GetDiagnostics error check (errors must be 0). No Emit.")
        lines.append("- Asymmetries, not normalized away: the Kolt segment includes formatting the bound-model")
        lines.append("  dump (its only output surface); the Roslyn binder covers full C# semantics while the Kolt")
        lines.append("  core is a bounded slice. Invocation counts can be 0 where a workload binds no invocation")
        lines.append("  expressions (sumSquares C#); expression/bound counts above are the recorded coverage.")
        lines.append("- Warm in-process only (warmup excluded); cold semantic work not measured. Uncertainty is")
        lines.append("  the IQR of repetitions; quartile-ratio intervals are descriptive spreads, not CIs.")
        lines.append("- Effective runtime per host is pinned separately in the step evidence")
        lines.append("  (regather/effective-runtime.log): every measured host selects Microsoft.NETCore.App")
        lines.append("  10.0.12 on this machine (runtimeconfig 10.0.0 + default minor roll-forward, and host")
        lines.append("  traces/probe). Full per-iteration data: semantic-results.json next to this file in the")
        lines.append("  evidence out-dir.")
        Path(args.results_md).write_text("\n".join(lines) + "\n")
        print(f"wrote {args.results_md}", flush=True)
    print("MEASURE_SEMANTIC_DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
