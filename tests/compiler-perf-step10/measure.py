#!/usr/bin/env python3
"""Measurement harness for the issue-61 step-10 Kolt/Roslyn compiler-cost baseline.

Two protocols, identical metric definitions on both sides of each pair:

P1 (process level): fresh subprocess per compiler invocation, wrapped in
    `/usr/bin/time -v` (+ `timeout`). Elapsed wall time is measured by the harness
    (monotonic perf_counter around the subprocess); peak process memory is the
    Maximum resident set size reported by /usr/bin/time, converted KB -> bytes.
    Kolt chain = adapter (Kolt.Semantic) -> bir2cir -> ilemit, run sequentially;
    chain elapsed = sum of stage elapsed, chain peak = max stage peak.
    Roslyn chain = one direct csc.dll invocation (no MSBuild orchestration).
    "Cold" = first chain invocation per (compiler, workload) in this measurement
    session (single sample; OS page caches are as left by preparation - dropping
    caches needs privileges unavailable here). "Warm" = repeated fresh-process
    chains after cold; reported as median with quartiles.

P2 (in-process semantic work): the InProcessRunner host loads each tool assembly
    into its own AssemblyLoadContext and invokes entry points repeatedly in one
    process (warmup iterations excluded by construction). Per invocation it records
    Main wall time (Stopwatch) and managed allocated bytes
    (GC.GetTotalAllocatedBytes(true) delta after a forced blocking GC).
    Kolt total = adapter + bir2cir + ilemit segments of one pipeline iteration;
    Roslyn total = one csc Main invocation. Segment values are reported as values
    only; ratios are computed only for whole-compile totals (P1 chain, P2 total),
    never for unequal segments.

Excluded from all measurement bounds: restore, MSBuild/Gradle orchestration,
stage-0 toolchain builds (see prepare.sh), and execution of generated programs.
This harness never runs the produced assemblies.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

WORKLOADS = {
    "fib": {
        "kolt_source": "tests/semantic-core/fixtures/positive/fib.kolt",
        "kolt_stem": "fib",
        "kolt_asm": "FibProgram",
        "cs_source": "tests/compiler-perf-step10/cases/Fib.cs",
        "cs_asm": "FibRoslyn",
        "kolt_method": "fibmath-less single-file fib (step-05 fixture)",
        "cs_method": "CompilerPerfStep10.Fib.FibValue",
        "equiv_note": "identical branch condition (n < 2) and identical recursive calls fib(n-1)+fib(n-2); only language-level names differ",
    },
    "sumSquares": {
        "kolt_source": "tests/semantic-core/fixtures/positive/sum-squares.kolt",
        "kolt_stem": "sum-squares",
        "kolt_asm": "SumSquaresProgram",
        "cs_source": "tests/compiler-perf-step10/cases/SumSquares.cs",
        "cs_asm": "SumSquaresRoslyn",
        "kolt_method": "single-file sumSquares with IntArray (step-06 fixture)",
        "cs_method": "CompilerPerfStep10.SumSquares.SumSquaresValue",
        "equiv_note": "Kolt IntArray size/index <-> C# int[] Length/index; identical allocation, i*i writes, reads and summation order",
    },
}

TFM_MONIKER = ".NETCoreApp,Version=v10.0"
TIMEOUT_S = 300


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_record(path: Path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": sha256_of(path)}


def clean_env():
    dotnet_bin = shutil.which("dotnet")
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": os.environ.get("HOME", ""),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_NOLOGO": "1",
    }
    if dotnet_bin:
        # ~/.dotnet/dotnet -> DOTNET_ROOT=~/.dotnet
        env["DOTNET_ROOT"] = str(Path(dotnet_bin).resolve().parent)
    if "LANG" in os.environ:
        env["LANG"] = os.environ["LANG"]
    return env


def locate_csc() -> Path:
    dotnet_bin = Path(shutil.which("dotnet")).resolve()
    sdk_root = dotnet_bin.parent / "sdk"
    ver = subprocess.run([str(dotnet_bin), "--version"], capture_output=True, text=True,
                         env=clean_env(), timeout=120).stdout.strip()
    cand = sdk_root / ver / "Roslyn" / "bincore" / "csc.dll"
    if cand.is_file():
        return cand
    found = sorted(sdk_root.glob("*/Roslyn/bincore/csc.dll"))
    if not found:
        raise SystemExit(f"csc.dll not found under {sdk_root} (dotnet --version={ver!r})")
    return found[-1]


def run_timed(argv, tag, raw_dir: Path, env):
    """Run one subprocess under /usr/bin/time -v; return elapsed/peak/exit."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_path = raw_dir / f"{tag}.stdout.log"
    err_path = raw_dir / f"{tag}.time.log"
    full = ["/usr/bin/time", "-v", "timeout", str(TIMEOUT_S)] + argv
    start = time.perf_counter()
    with open(out_path, "wb") as out_f, open(err_path, "wb") as err_f:
        proc = subprocess.run(full, stdout=out_f, stderr=err_f, env=env, cwd=str(ROOT))
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    err_text = err_path.read_text(errors="replace")
    m = re.search(r"Maximum resident set size \(kbytes\): (\d+)", err_text)
    peak_bytes = int(m.group(1)) * 1024 if m else None
    return {
        "argv": [a if len(a) < 300 else a[:120] + f"...<refs arg {len(a)} chars>..." for a in argv],
        "exit": proc.returncode,
        "elapsed_ms": round(elapsed_ms, 3),
        "peak_bytes": peak_bytes,
        "stdout_log": str(out_path),
        "time_log": str(err_path),
    }


def kolt_chain(workload, iter_dir: Path, tools, refs_arg, runtime_ref, raw_dir, tag, env):
    cfg = WORKLOADS[workload]
    iter_dir.mkdir(parents=True, exist_ok=True)
    bir = iter_dir / f"{cfg['kolt_stem']}.bir.json"
    stages = []
    stages.append(("adapter", run_timed(
        ["dotnet", str(tools["semantic"]), str(ROOT / cfg["kolt_source"]),
         "--compile-refs", refs_arg, "--emit-bir", str(bir)],
        f"{tag}-adapter", raw_dir, env)))
    stages.append(("bir2cir", run_timed(
        ["dotnet", str(tools["bir2cir"]), str(iter_dir / "cir"),
         "--compile-refs", refs_arg, str(bir)],
        f"{tag}-bir2cir", raw_dir, env)))
    cir_files = sorted((iter_dir / "cir").glob("*.cir.json")) if (iter_dir / "cir").is_dir() else []
    stages.append(("ilemit", run_timed(
        ["dotnet", str(tools["ilemit"]), str(iter_dir / "app"), cfg["kolt_asm"],
         "--compile-refs", refs_arg, "--runtime-refs", runtime_ref,
         "--target-framework-moniker", TFM_MONIKER] + [str(p) for p in cir_files],
        f"{tag}-ilemit", raw_dir, env)))
    for name, s in stages:
        if s["exit"] != 0:
            raise RuntimeError(f"Kolt chain {tag} stage {name} exit {s['exit']} (see {s['stdout_log']}/{s['time_log']})")
    artifact = iter_dir / "app" / f"{cfg['kolt_asm']}.dll"
    return {"stages": dict(stages),
            "total_elapsed_ms": round(sum(s["elapsed_ms"] for _, s in stages), 3),
            "total_peak_bytes": max(s["peak_bytes"] for _, s in stages),
            "artifact": file_record(artifact) if artifact.is_file() else None}


def roslyn_chain(workload, iter_dir: Path, csc: Path, refs, raw_dir, tag, env):
    cfg = WORKLOADS[workload]
    iter_dir.mkdir(parents=True, exist_ok=True)
    artifact = iter_dir / f"{cfg['cs_asm']}.dll"
    argv = ["dotnet", str(csc), "/nologo", "/target:library",
            f"/out:{artifact}", "/nostdlib", "/optimize+", "/debug-"]
    argv += [f"/reference:{r}" for r in refs]
    argv += [str(ROOT / cfg["cs_source"])]
    s = run_timed(argv, tag, raw_dir, env)
    if s["exit"] != 0:
        raise RuntimeError(f"Roslyn chain {tag} exit {s['exit']} (see {s['stdout_log']}/{s['time_log']})")
    return {"stages": {"csc": s},
            "total_elapsed_ms": s["elapsed_ms"],
            "total_peak_bytes": s["peak_bytes"],
            "artifact": file_record(artifact) if artifact.is_file() else None}


def stats(values):
    vals = sorted(values)
    if not vals:
        return {"n": 0}
    out = {"n": len(vals), "min": vals[0], "max": vals[-1],
           "median": statistics.median(vals),
           "mean": statistics.fmean(vals)}
    if len(vals) >= 2:
        out["stdev"] = statistics.stdev(vals)
        q1, _q2, q3 = statistics.quantiles(vals, n=4, method="inclusive")
        out["q1"] = q1
        out["q3"] = q3
        out["iqr"] = q3 - q1
        out["iqr_pct_of_median"] = (100.0 * (q3 - q1) / out["median"]) if out["median"] else None
    return out


def ratio_block(kolt_stats, roslyn_stats):
    """Ratio of medians + descriptive quartile-ratio interval (not a CI)."""
    if kolt_stats.get("n", 0) == 0 or roslyn_stats.get("n", 0) == 0:
        return {"ratio_of_medians": None}
    med_k, med_r = kolt_stats["median"], roslyn_stats["median"]
    block = {"ratio_of_medians": med_k / med_r if med_r else None}
    if "q1" in kolt_stats and "q1" in roslyn_stats and roslyn_stats["q3"]:
        block["quartile_ratio_interval"] = [kolt_stats["q1"] / roslyn_stats["q3"],
                                            kolt_stats["q3"] / roslyn_stats["q1"]] if roslyn_stats["q1"] else None
    return block


def run_p1(args, tools, csc, refs, refs_arg, runtime_ref, env, out_dir):
    raw_dir = out_dir / "p1-raw"
    work_dir = out_dir / "p1-work"
    result = {}
    print("P1 cold (first fresh-process chain per pair), then warm repetitions", flush=True)
    for workload in WORKLOADS:
        result[workload] = {}
        # cold first, per compiler
        cold_k = kolt_chain(workload, work_dir / workload / "kolt" / "cold-00", tools, refs_arg, runtime_ref,
                            raw_dir, f"{workload}-kolt-cold", env)
        print(f"P1 cold {workload} kolt total_ms={cold_k['total_elapsed_ms']} peak={cold_k['total_peak_bytes']}", flush=True)
        cold_r = roslyn_chain(workload, work_dir / workload / "roslyn" / "cold-00", csc, refs,
                              raw_dir, f"{workload}-roslyn-cold", env)
        print(f"P1 cold {workload} roslyn total_ms={cold_r['total_elapsed_ms']} peak={cold_r['total_peak_bytes']}", flush=True)
        reps_k, reps_r = [], []
        for rep in range(args.warm_reps):
            order = ["kolt", "roslyn"] if rep % 2 == 0 else ["roslyn", "kolt"]
            for side in order:
                tag = f"{workload}-{side}-warm-{rep:02d}"
                if side == "kolt":
                    r = kolt_chain(workload, work_dir / workload / side / f"warm-{rep:02d}", tools, refs_arg,
                                   runtime_ref, raw_dir, tag, env)
                    reps_k.append(r)
                else:
                    r = roslyn_chain(workload, work_dir / workload / side / f"warm-{rep:02d}", csc, refs,
                                    raw_dir, tag, env)
                    reps_r.append(r)
                print(f"P1 {tag} total_ms={r['total_elapsed_ms']} peak={r['total_peak_bytes']}", flush=True)
        def summarize(reps):
            stage_stats = {}
            stage_names = reps[0]["stages"].keys()
            for st in stage_names:
                stage_stats[st] = {
                    "elapsed_ms": stats([r["stages"][st]["elapsed_ms"] for r in reps]),
                    "peak_bytes": stats([r["stages"][st]["peak_bytes"] for r in reps]),
                }
            return {
                "reps": [{"total_elapsed_ms": r["total_elapsed_ms"], "total_peak_bytes": r["total_peak_bytes"],
                          "stages": {k: {"elapsed_ms": v["elapsed_ms"], "peak_bytes": v["peak_bytes"], "exit": v["exit"]}
                                     for k, v in r["stages"].items()}} for r in reps],
                "total_elapsed_ms": stats([r["total_elapsed_ms"] for r in reps]),
                "total_peak_bytes": stats([r["total_peak_bytes"] for r in reps]),
                "stages": stage_stats,
                "representative_artifact": reps[0]["artifact"],
            }
        result[workload]["kolt"] = {"cold": cold_k, "warm": summarize(reps_k)}
        result[workload]["roslyn"] = {"cold": cold_r, "warm": summarize(reps_r)}
        result[workload]["ratios"] = {
            "cold_elapsed": (cold_k["total_elapsed_ms"] / cold_r["total_elapsed_ms"]) if cold_r["total_elapsed_ms"] else None,
            "cold_peak": (cold_k["total_peak_bytes"] / cold_r["total_peak_bytes"]) if cold_r["total_peak_bytes"] else None,
            "warm_elapsed": ratio_block(result[workload]["kolt"]["warm"]["total_elapsed_ms"],
                                        result[workload]["roslyn"]["warm"]["total_elapsed_ms"]),
            "warm_peak": ratio_block(result[workload]["kolt"]["warm"]["total_peak_bytes"],
                                     result[workload]["roslyn"]["warm"]["total_peak_bytes"]),
        }
        print(f"P1 done {workload}", flush=True)
    return result


def run_p2(args, tools, csc, refs, refs_arg, runtime_ref, env, out_dir):
    spec_dir = out_dir / "p2-specs"
    spec_dir.mkdir(parents=True, exist_ok=True)
    result = {}
    iter_re = re.compile(r"stage=(\S+) elapsed_ms=([\d.]+) allocated_bytes=(\d+) exit=(\d+)")
    for workload, cfg in WORKLOADS.items():
        result[workload] = {}
        specs = {
            "kolt": {"warmup": args.p2_warmup, "iterations": args.p2_iterations,
                     "workRoot": str(out_dir / "p2-work" / workload / "kolt"),
                     "stages": [
                         {"name": "adapter", "dll": str(tools["semantic"]),
                          "args": [str(ROOT / cfg["kolt_source"]), "--compile-refs", refs_arg,
                                   "--emit-bir", "{iterDir}/" + cfg["kolt_stem"] + ".bir.json"]},
                         {"name": "bir2cir", "dll": str(tools["bir2cir"]),
                          "args": ["{iterDir}/cir", "--compile-refs", refs_arg,
                                   "{iterDir}/" + cfg["kolt_stem"] + ".bir.json"]},
                         {"name": "ilemit", "dll": str(tools["ilemit"]),
                          "args": ["{iterDir}/app", cfg["kolt_asm"], "--compile-refs", refs_arg,
                                   "--runtime-refs", runtime_ref, "--target-framework-moniker", TFM_MONIKER,
                                   "{iterDir}/cir/*.cir.json"]},
                     ]},
            "roslyn": {"warmup": args.p2_warmup, "iterations": args.p2_iterations,
                       "workRoot": str(out_dir / "p2-work" / workload / "roslyn"),
                       "stages": [
                           {"name": "csc", "dll": str(csc),
                            "args": ["/nologo", "/target:library", "/out:{iterDir}/" + cfg["cs_asm"] + ".dll",
                                     "/nostdlib", "/optimize+", "/debug-"]
                                  + [f"/reference:{r}" for r in refs]
                                  + [str(ROOT / cfg["cs_source"])]},
                       ]},
        }
        for side, spec in specs.items():
            spec_path = spec_dir / f"{workload}-{side}.json"
            spec_path.write_text(json.dumps(spec))
            log_path = spec_dir / f"{workload}-{side}.log"
            print(f"P2 {workload} {side}: warmup={spec['warmup']} iterations={spec['iterations']} -> {log_path}", flush=True)
            with open(log_path, "w") as lf:
                proc = subprocess.run(["dotnet", str(args.runner_dll), str(spec_path)],
                                      stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT),
                                      timeout=1800)
            if proc.returncode != 0:
                raise RuntimeError(f"P2 runner {workload}/{side} exit {proc.returncode} (see {log_path})")
            iterations = []
            stage_names = [s["name"] for s in spec["stages"]]
            for line in log_path.read_text().splitlines():
                if line.startswith("ITER kind=iter"):
                    segs = {m.group(1): {"elapsed_ms": float(m.group(2)),
                                         "allocated_bytes": int(m.group(3)), "exit": int(m.group(4))}
                            for m in iter_re.finditer(line)}
                    if set(segs) != set(stage_names) or any(v["exit"] != 0 for v in segs.values()):
                        raise RuntimeError(f"P2 {workload}/{side} bad ITER line: {line} (see {log_path})")
                    iterations.append({
                        "stages": segs,
                        "total_elapsed_ms": round(sum(v["elapsed_ms"] for v in segs.values()), 3),
                        "total_allocated_bytes": sum(v["allocated_bytes"] for v in segs.values()),
                    })
            if len(iterations) != args.p2_iterations:
                raise RuntimeError(f"P2 {workload}/{side}: measured {len(iterations)} != expected {args.p2_iterations}")
            stage_stats = {st: {"elapsed_ms": stats([it["stages"][st]["elapsed_ms"] for it in iterations]),
                                "allocated_bytes": stats([it["stages"][st]["allocated_bytes"] for it in iterations])}
                           for st in stage_names}
            result[workload][side] = {
                "iterations": iterations,
                "total_elapsed_ms": stats([it["total_elapsed_ms"] for it in iterations]),
                "total_allocated_bytes": stats([it["total_allocated_bytes"] for it in iterations]),
                "stages": stage_stats,
                "runner_log": str(log_path), "spec": str(spec_path),
            }
            print(f"P2 done {workload} {side}", flush=True)
        result[workload]["ratios"] = {
            "semantic_elapsed_total": ratio_block(result[workload]["kolt"]["total_elapsed_ms"],
                                                  result[workload]["roslyn"]["total_elapsed_ms"]),
            "allocated_total": ratio_block(result[workload]["kolt"]["total_allocated_bytes"],
                                           result[workload]["roslyn"]["total_allocated_bytes"]),
        }
    return result


def fmt_num(x, nd=1):
    if x is None:
        return "n/a"
    if isinstance(x, int):
        return f"{x:,}"
    if float(x).is_integer():
        return f"{int(x):,}"
    return f"{x:,.{nd}f}"


def fmt_stats_line(s):
    if not s or s.get("n", 0) == 0:
        return "n/a"
    base = f"median {fmt_num(s['median'])} (n={s['n']}, min {fmt_num(s['min'])}, max {fmt_num(s['max'])})"
    if "iqr_pct_of_median" in s:
        base += f", IQR {fmt_num(s.get('iqr', 0))} ({fmt_num(s['iqr_pct_of_median'])}% of median)"
    return base


def write_results_md(path: Path, data):
    lines = []
    lines.append("# Step-10 compiler-cost baseline — RESULTS (generated by measure.py)")
    lines.append("")
    lines.append("Initial reproducible Kolt/Roslyn COMPILER-cost baseline (A-03). This is NOT a")
    lines.append("generated-program performance measurement (A-09 is separate) and NOT a #46 gate")
    lines.append("re-evaluation. Ratios below are descriptive measurements for this machine/session,")
    lines.append("not pass/fail thresholds for #61.")
    lines.append("")
    envd = data["environment"]
    ident = data["identity"]
    lines.append("## Pinned identity")
    lines.append("")
    lines.append(f"- measured_at_utc: `{envd['measured_at_utc']}`")
    lines.append(f"- dotnet_sdk (`dotnet --version`): `{envd['dotnet_version']}`")
    lines.append(f"- machine: `{envd['machine']}`; cpus: {envd['cpu_count']}; uname: `{envd['uname']}`")
    lines.append(f"- compile refs: count={ident['compile_refs']['count']}, file sha256 `{ident['compile_refs']['sha256']}`")
    lines.append(f"- Kolt.Semantic.dll: `{ident['tools']['semantic']['sha256']}` ({ident['tools']['semantic']['bytes']} B)")
    lines.append(f"- bir2cir.dll: `{ident['tools']['bir2cir']['sha256']}` ({ident['tools']['bir2cir']['bytes']} B)")
    lines.append(f"- ilemit.dll: `{ident['tools']['ilemit']['sha256']}` ({ident['tools']['ilemit']['bytes']} B)")
    lines.append(f"- csc.dll: `{ident['csc']['sha256']}` ({ident['csc']['bytes']} B)")
    lines.append(f"- ilemit --runtime-refs file: `{ident['runtime_ref']['sha256']}` ({ident['runtime_ref']['bytes']} B)")
    lines.append("- settings: Roslyn `/optimize+ /debug-` (Release-equivalent), `/nostdlib`, identical")
    lines.append("  /reference list (the compile-refs file above) for both compilers and workloads;")
    lines.append("  Kolt stage-1 tools expose no optimize/debug setting (ilemit called exactly as in")
    lines.append("  the accepted stage-1 gate, `--target-framework-moniker .NETCoreApp,Version=v10.0`).")
    lines.append("")
    lines.append("Metric definitions (identical bounds per pair side):")
    lines.append("- P1 elapsed: wall time of fresh compiler subprocess(es) (Kolt: sum of adapter+bir2cir+ilemit;")
    lines.append("  Roslyn: single csc process). P1 peak: max Maximum-resident-set-size over the chain's")
    lines.append("  sequential processes (GNU time, KB converted to bytes). Cold = first fresh-process chain")
    lines.append("  per pair in this session (n=1; OS caches as left by preparation). Warm = repeated fresh-")
    lines.append("  process chains, median + quartiles.")
    lines.append("- P2 full compilation, warm in-process elapsed/allocated: Main invocations via InProcessRunner")
    lines.append("  (warmup excluded; allocated = GC.GetTotalAllocatedBytes delta). Kolt P2 total = sum of")
    lines.append("  adapter+bir2cir+ilemit segments; Roslyn P2 total = one csc Main invocation. Both sides")
    lines.append("  are FULL compilation here, not semantic work (see Qualifications and RESULTS-SEMANTIC.md).")
    lines.append("- Ratios are Kolt/Roslyn for whole-compile totals only (P1 chain total, P2 total).")
    lines.append("  Per-stage values are reported without ratios (segments do unequal work).")
    lines.append("")
    for workload, cfg in WORKLOADS.items():
        p1 = data["p1"][workload]
        p2 = data["p2"][workload]
        lines.append(f"## Workload: {workload}")
        lines.append("")
        lines.append(f"- Kolt source: `{cfg['kolt_source']}` ({cfg['kolt_method']})")
        lines.append(f"- C# source: `{cfg['cs_source']}` ({cfg['cs_method']}) — same algorithm/control flow;")
        lines.append(f"  equivalence: {cfg['equiv_note']}.")
        lines.append("")
        lines.append("### P1 process level (elapsed ms; peak bytes)")
        lines.append("")
        lines.append(f"- cold elapsed: Kolt {fmt_num(p1['kolt']['cold']['total_elapsed_ms'])} ms, "
                     f"Roslyn {fmt_num(p1['roslyn']['cold']['total_elapsed_ms'])} ms, "
                     f"ratio {fmt_num(p1['ratios']['cold_elapsed'], 3)} (n=1 each, no dispersion)")
        lines.append(f"- cold peak: Kolt {fmt_num(p1['kolt']['cold']['total_peak_bytes'])} B, "
                     f"Roslyn {fmt_num(p1['roslyn']['cold']['total_peak_bytes'])} B, "
                     f"ratio {fmt_num(p1['ratios']['cold_peak'], 3)}")
        for metric, key in (("warm elapsed", "warm_elapsed"), ("warm peak", "warm_peak")):
            field = "total_elapsed_ms" if "elapsed" in metric else "total_peak_bytes"
            ks = p1["kolt"]["warm"][field]
            rs = p1["roslyn"]["warm"][field]
            rat = p1["ratios"][key]
            lines.append(f"- {metric}: Kolt {fmt_stats_line(ks)}; Roslyn {fmt_stats_line(rs)}; "
                         f"ratio of medians {fmt_num(rat.get('ratio_of_medians'), 3)}"
                         + (f", quartile-ratio interval "
                            f"[{fmt_num(rat['quartile_ratio_interval'][0], 3)}, {fmt_num(rat['quartile_ratio_interval'][1], 3)}]"
                            if rat.get("quartile_ratio_interval") else ""))
        lines.append("- P1 warm per-stage elapsed medians (values only, no ratios):")
        for side in ("kolt", "roslyn"):
            for st, sst in p1[side]["warm"]["stages"].items():
                lines.append(f"  - {side}/{st}: elapsed {fmt_stats_line(sst['elapsed_ms'])}; "
                             f"peak {fmt_stats_line(sst['peak_bytes'])}")
        lines.append("")
        lines.append("### P2 full compilation, warm in-process (elapsed ms; allocated bytes)")
        lines.append("")
        for field, key, label in (("total_elapsed_ms", "semantic_elapsed_total", "full-compile elapsed total"),
                                  ("total_allocated_bytes", "allocated_total", "allocated total")):
            ks = p2["kolt"][field]
            rs = p2["roslyn"][field]
            rat = p2["ratios"][key]
            lines.append(f"- {label}: Kolt {fmt_stats_line(ks)}; Roslyn {fmt_stats_line(rs)}; "
                         f"ratio of medians {fmt_num(rat.get('ratio_of_medians'), 3)}"
                         + (f", quartile-ratio interval "
                            f"[{fmt_num(rat['quartile_ratio_interval'][0], 3)}, {fmt_num(rat['quartile_ratio_interval'][1], 3)}]"
                            if rat.get("quartile_ratio_interval") else ""))
        lines.append("- P2 per-stage medians (values only, no ratios; bir2cir has no Roslyn counterpart stage):")
        for side in ("kolt", "roslyn"):
            for st, sst in p2[side]["stages"].items():
                lines.append(f"  - {side}/{st}: elapsed {fmt_stats_line(sst['elapsed_ms'])}; "
                             f"allocated {fmt_stats_line(sst['allocated_bytes'])}")
        lines.append("- artifacts (representative warm P1 rep 0): "
                     f"Kolt `{p1['kolt']['warm']['representative_artifact']['sha256']}` "
                     f"({p1['kolt']['warm']['representative_artifact']['bytes']} B); "
                     f"Roslyn `{p1['roslyn']['warm']['representative_artifact']['sha256']}` "
                     f"({p1['roslyn']['warm']['representative_artifact']['bytes']} B)")
        lines.append("")
    lines.append("## Qualifications (effective runtime; control execution; semantic measure)")
    lines.append("")
    lines.append("- Effective runtime: each host's adjacent runtimeconfig requests Microsoft.NETCore.App")
    lines.append("  10.0.0 (csc: 10.0.12 with rollForward Major) under default minor roll-forward; the")
    lines.append("  effective runtime selected on the measurement machine must be proven per host")
    lines.append("  (host-trace/probe evidence in the step evidence — for the frozen baseline run")
    lines.append("  every host selected 10.0.12; installed-but-unselected runtimes such as 11.0.0 do")
    lines.append("  not participate). The emitted DLLs' target framework alone does not prove it.")
    lines.append("- Correctness execution of the produced DLLs (55/285) is a non-measured equivalence")
    lines.append("  control outside every measured interval above; generated-program execution cost")
    lines.append("  (A-09) is not measured here.")
    lines.append("- Comparable semantic work (parse + bind, no emission) is measured separately in")
    lines.append("  RESULTS-SEMANTIC.md (P3). The P2 ratios above are warm full-compilation ratios,")
    lines.append("  not semantic-work ratios.")
    lines.append("")
    lines.append("## Incomparable / unsupported (no ratios presented)")
    lines.append("")
    lines.append("- Edit/query and incremental reuse: Kolt stage 1 exposes no edit/query capability;")
    lines.append("  Roslyn workspace reuse is a different capability shape. Not measured, no ratio.")
    lines.append("- True cold-cache compile: dropping OS page caches needs privileges unavailable in")
    lines.append("  this session (uid 1000, /proc/sys/vm/drop_caches denied, dev log S10-D02). 'Cold' above")
    lines.append("  is operationally the first fresh process after preparation.")
    lines.append("- MSBuild/`dotnet build` end-to-end (restore + orchestration) and stage-0 toolchain")
    lines.append("  builds: excluded by the step brief on both sides.")
    lines.append("- Debug-configuration pair: Roslyn /debug+ exists, but Kolt stage-1 tools expose no")
    lines.append("  debug/optimize setting; only the Release-equivalent pair above is compared.")
    lines.append("- Multi-file, separate-compilation and cross-module workloads (steps 07-09 shapes):")
    lines.append("  outside this candidate set; no ratios.")
    lines.append("- Generated-program execution cost (A-09): not measured here by design.")
    lines.append("")
    lines.append("## Limits and uncertainty")
    lines.append("")
    lines.append("- Single machine (WSL2), single session; warm dispersions are quartiles of the recorded")
    lines.append("  repetitions, cold values are single samples. Quartile-ratio intervals are descriptive")
    lines.append("  spreads, not confidence intervals.")
    lines.append("- Kolt compile invocations include the existing stage-1 behaviours measured as-is:")
    lines.append("  the semantic adapter prints the bound model to stdout and serializes BIR JSON;")
    lines.append("  bir2cir materializes the full reference-metadata universe from the identical")
    lines.append("  compile-refs list on every invocation (dominant segment); ilemit emits from CIR JSON.")
    lines.append("  Roslyn csc lazily reads metadata and emits the DLL in one pass. These structural")
    lines.append("  differences are part of the measured whole-compile totals, not normalized away.")
    lines.append("- P2 allocated bytes are warm in-process values (JIT/static-init excluded via warmup);")
    lines.append("  cold allocated bytes were not measured on either side.")
    lines.append("- Full raw data: results.json written by the same run into the measurement out-dir")
    lines.append("  (per-repetition stage elapsed/peak/exit, per-iteration P2 segments, identity hashes).")
    lines.append("  It is NOT shipped inside this harness directory: the frozen baseline's raw JSON is")
    lines.append("  retained in the step evidence (measurement/results.json). Re-running measure.py")
    lines.append("  (after prepare.sh) regenerates both files with fresh measurements; there is no")
    lines.append("  JSON-replay mode — rendering from saved data through this generator reproduces")
    lines.append("  the numbers from that data, which is not a fresh measurement.")
    lines.append("")
    path.write_text("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs-file", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--runner-dll", default=str(ROOT / "build/compiler-perf-step10-runner/InProcessRunner.dll"))
    ap.add_argument("--warm-reps", type=int, default=15)
    ap.add_argument("--p2-warmup", type=int, default=3)
    ap.add_argument("--p2-iterations", type=int, default=25)
    ap.add_argument("--skip-p1", action="store_true")
    ap.add_argument("--skip-p2", action="store_true")
    ap.add_argument("--results-md", default="")
    args = ap.parse_args()
    args.runner_dll = Path(args.runner_dll)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    refs_file = Path(args.refs_file)
    refs = [ln.strip() for ln in refs_file.read_text().splitlines() if ln.strip()]
    refs_arg = ";".join(refs)
    tools = {
        "semantic": ROOT / "build/semantic-core/Kolt.Semantic.dll",
        "bir2cir": ROOT / "build/bir2cir-bin/bir2cir.dll",
        "ilemit": ROOT / "build/ilemit-bin/ilemit.dll",
    }
    runtime_ref = str(ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll")
    for key, p in list(tools.items()) + [("runner", args.runner_dll), ("runtime_ref", Path(runtime_ref))]:
        if not p.is_file():
            raise SystemExit(f"prerequisite missing: {key}={p} (run prepare.sh first)")
    csc = locate_csc()
    env = clean_env()
    dotnet_info = subprocess.run(["dotnet", "--info"], capture_output=True, text=True, env=env, timeout=120)
    data = {
        "environment": {
            "measured_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "dotnet_version": subprocess.run(["dotnet", "--version"], capture_output=True, text=True, env=env, timeout=120).stdout.strip(),
            "dotnet_info": dotnet_info.stdout + dotnet_info.stderr,
            "machine": platform.node(),
            "cpu_count": os.cpu_count(),
            "uname": " ".join(platform.uname()),
            "loadavg_at_start": list(os.getloadavg()),
        },
        "identity": {
            "tools": {k: file_record(p) for k, p in tools.items()},
            "csc": file_record(csc),
            "runner": file_record(args.runner_dll),
            "runtime_ref": file_record(Path(runtime_ref)),
            "compile_refs": {"count": len(refs), **file_record(refs_file)},
            "sources": {w: {"kolt": file_record(ROOT / c["kolt_source"]),
                            "cs": file_record(ROOT / c["cs_source"])}
                        for w, c in WORKLOADS.items()},
        },
        "protocol": {"warm_reps_p1": args.warm_reps, "p2_warmup": args.p2_warmup,
                     "p2_iterations": args.p2_iterations, "tfm_moniker": TFM_MONIKER,
                     "timeout_s_per_subprocess": TIMEOUT_S},
        "p1": {}, "p2": {},
    }
    print(f"refs count={len(refs)} csc={csc}", flush=True)
    if not args.skip_p1:
        data["p1"] = run_p1(args, tools, csc, refs, refs_arg, runtime_ref, env, out_dir)
    if not args.skip_p2:
        data["p2"] = run_p2(args, tools, csc, refs, refs_arg, runtime_ref, env, out_dir)
    json_path = out_dir / "results.json"
    json_path.write_text(json.dumps(data, indent=1, sort_keys=True))
    print(f"wrote {json_path}", flush=True)
    if args.results_md:
        write_results_md(Path(args.results_md), data)
        print(f"wrote {args.results_md}", flush=True)
    print("MEASURE_DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
