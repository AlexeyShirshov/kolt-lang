#!/usr/bin/env python3
"""Generated-program execution measurement for the issue-61 step-11 A-09 kernel.

Three compiler paths generate equivalent Fib / sumSquares library artifacts:
  * stage1  — new Kolt stage 1 (semantic core -> --emit-bir -> bir2cir -> ilemit)
              on the tracked tests/semantic-core/fixtures/positive/*.kolt fixtures;
  * legacy  — optimized legacy path at this HEAD (scripts/kolt.sh:
              koltc/Kotlin IR -> BIR -> bir2cir -> ilemit, default settings,
              the #46 invocation shape) on cases-legacy/*.kt;
  * csharp  — direct csc.dll /optimize+ /debug- on the Step 10 C# case sources
              (read-only reference inputs; never modified/copied by this harness).

Timing protocol (identical host for every cell):
  ExecRunner (tests/exec-perf-step11/exec-runner) loads the artifact in its own
  AssemblyLoadContext, binds the static (int)->int workload method once to a
  Func<int,int> delegate, runs untimed warmup calls, then times a fixed number
  of calls with a Stopwatch while snapshotting GC.GetTotalAllocatedBytes(true)
  around exactly that loop. Compilation, preparation, process startup, JIT/
  tiering warmup and driver orchestration are outside the timed interval.
  One timed block = one fresh runner process. Protocol per cell: 1 warmup
  process (discarded, raw log retained) + N timed processes, cells interleaved
  round-robin with rotating start order so drift is shared across paths.

Equivalence: a separate single-call run per cell at input 10 must reproduce
the accepted results fib(10)=55 / sumSquares(10)=285 before any timing counts.

IL inspection (outside timing) uses ilspycmd -il on each workload method;
instruction counts are parsed from that output and published with the numbers,
so allocation/codegen conclusions rest on IL + execution, not output equality.

Generation: RESULTS.md is produced only by write_results_md() below from the
results JSON (fresh measurement, or --render-from-json replay of a saved JSON;
rendering is not a re-measurement and is labelled as such when invoked).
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
TFM_MONIKER = ".NETCoreApp,Version=v10.0"
TIMEOUT_S = 600

PATHS = ["stage1", "legacy", "csharp"]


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
    # Pin recorded defaults: no tiering/PGO/ReadyToRun/GC overrides may leak in.
    for k in list(env):
        if k.startswith("DOTNET_") and k not in ("DOTNET_CLI_TELEMETRY_OPTOUT", "DOTNET_NOLOGO", "DOTNET_ROOT"):
            del env[k]
    if extra:
        env.update(extra)
    return env


def run_capture(argv, env, timeout=300):
    proc = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=timeout, cwd=str(ROOT))
    return {"argv": argv, "exit": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}


def stats(values):
    vals = sorted(values)
    if not vals:
        return {"n": 0}
    out = {"n": len(vals), "min": vals[0], "max": vals[-1],
           "median": statistics.median(vals), "mean": statistics.fmean(vals)}
    if len(vals) >= 2:
        out["stdev"] = statistics.stdev(vals)
        q1, _q2, q3 = statistics.quantiles(vals, n=4, method="inclusive")
        out["q1"] = q1
        out["q3"] = q3
        out["iqr"] = q3 - q1
        out["iqr_pct_of_median"] = (100.0 * (q3 - q1) / out["median"]) if out["median"] else None
    return out


def ratio_block(num_stats, den_stats):
    """Ratio of medians + descriptive quartile-ratio interval (not a CI).

    A ratio is never invented at a zero baseline: if the denominator median
    is zero (or absent) the ratio is None and callers publish absolutes.
    """
    if num_stats.get("n", 0) == 0 or den_stats.get("n", 0) == 0:
        return {"ratio_of_medians": None, "note": "missing cell"}
    med_n, med_d = num_stats["median"], den_stats["median"]
    if med_d == 0:
        return {"ratio_of_medians": None, "note": "zero baseline median; absolute values only"}
    block = {"ratio_of_medians": med_n / med_d}
    if "q1" in num_stats and "q1" in den_stats and den_stats["q3"] and den_stats["q1"]:
        block["quartile_ratio_interval"] = [num_stats["q1"] / den_stats["q3"],
                                            num_stats["q3"] / den_stats["q1"]]
    return block


def cell_spec(artifacts: Path, workload: str, path: str):
    if workload == "fib":
        if path == "stage1":
            return {"dll": artifacts / "stage1-fib/app/FibProgram.dll", "type": "FibKt", "method": "fib"}
        if path == "legacy":
            return {"dll": artifacts / "legacy-fib/LegacyFib.dll", "type": "FibKt", "method": "fib"}
        return {"dll": artifacts / "csharp-fib/FibCSharp.dll",
                "type": "CompilerPerfStep10.Fib", "method": "FibValue"}
    if path == "stage1":
        return {"dll": artifacts / "stage1-sum-squares/app/SumSquaresProgram.dll",
                "type": "SumSquaresKt", "method": "sumSquares"}
    if path == "legacy":
        return {"dll": artifacts / "legacy-sumSquares/LegacySumSquares.dll",
                "type": "SumSquaresKt", "method": "sumSquares"}
    return {"dll": artifacts / "csharp-sumSquares/SumSquaresCSharp.dll",
            "type": "CompilerPerfStep10.SumSquares", "method": "SumSquaresValue"}


def resolve_dirs(artifacts: Path, workload: str, path: str):
    dirs = []
    spec = cell_spec(artifacts, workload, path)
    dirs.append(str(spec["dll"].parent))
    stdlib_rt = ROOT / "build/clr-stdlib-rt/dll"
    if stdlib_rt.is_dir():
        dirs.append(str(stdlib_rt))
    return dirs


KV_RE = re.compile(r"^([a-z_]+)=(.*)$")


def parse_runner_output(text):
    fields = {}
    for line in text.splitlines():
        if line.startswith("EXECRUNNER "):
            fields["execrunner_line"] = line
        if line.startswith("framework="):
            fields.setdefault("framework", line[len("framework="):].strip())
            continue
        for m in re.finditer(r"([a-z_]+)=(\S+)", line):
            fields.setdefault(m.group(1), m.group(2))
    return fields


def run_block(args, workload, path, tag, timed_input, calls, warmup_calls, raw_dir, env):
    spec = cell_spec(args.artifacts, workload, path)
    argv = ["dotnet", str(args.runner_dll),
            "--dll", str(spec["dll"]), "--type", spec["type"], "--method", spec["method"],
            "--input", str(timed_input), "--warmup-calls", str(warmup_calls), "--calls", str(calls)]
    for d in resolve_dirs(args.artifacts, workload, path):
        argv += ["--resolve-dir", d]
    raw_dir.mkdir(parents=True, exist_ok=True)
    log_path = raw_dir / f"{tag}.log"
    loadavg = Path("/proc/loadavg").read_text().strip() if Path("/proc/loadavg").exists() else "n/a"
    start = time.perf_counter()
    with open(log_path, "w") as lf:
        lf.write(f"RUN_ID={tag}\nASSIGNED_BEFORE_RUN log={log_path}\nARGV: {' '.join(argv)}\nloadavg_before={loadavg}\n")
        lf.flush()
        proc = subprocess.run(argv, stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT),
                              timeout=TIMEOUT_S)
    wall_ms = round((time.perf_counter() - start) * 1000.0, 3)
    text = log_path.read_text(errors="replace")
    fields = parse_runner_output(text)
    rec = {"tag": tag, "path": path, "workload": workload, "exit": proc.returncode,
           "wall_ms_process_info_only": wall_ms, "loadavg_before": loadavg,
           "argv": argv, "log": str(log_path), "fields": fields}
    for key in ("elapsed_ms", "alloc_bytes", "calls", "checksum", "expected", "result_each", "input"):
        if key in fields:
            rec[key] = fields[key]
    if proc.returncode != 0:
        raise RuntimeError(f"runner block {tag} exit {proc.returncode} (see {log_path})")
    for key in ("elapsed_ms", "alloc_bytes", "checksum", "expected", "result_each"):
        if key not in fields:
            raise RuntimeError(f"runner block {tag} missing {key} in output (see {log_path})")
    rec["elapsed_ms"] = float(fields["elapsed_ms"])
    rec["alloc_bytes"] = int(fields["alloc_bytes"])
    rec["checksum_ok"] = fields["checksum"] == fields["expected"]
    if not rec["checksum_ok"]:
        raise RuntimeError(f"runner block {tag} checksum mismatch (see {log_path})")
    return rec


def il_inspection(args, artifacts: Path, il_dir: Path, env):
    ilspycmd = shutil.which("ilspycmd")
    if not ilspycmd:
        raise RuntimeError("ilspycmd not on PATH (inspection tool, outside timing)")
    ver = run_capture([ilspycmd, "--version"], {**env, "DOTNET_ROLL_FORWARD": "LatestMajor"})
    # ilspycmd --version prints tool/decompiler versions to stdout/stderr combined in one line pair.
    version_text = (ver["stdout"] + ver["stderr"]).strip().splitlines()
    il_dir.mkdir(parents=True, exist_ok=True)
    result = {"tool": ilspycmd, "version_lines": version_text[:2],
              "roll_forward": "LatestMajor (host has runtimes 10.0.12/11.0.0 only; tool targets net8)",
              "cells": {}}
    count_keys = ["newarr", "box", "unbox", "unbox.any", "call", "callvirt", "stelem.i4",
                  "ldelem.i4", "ldlen", "ret", "ldloc", "stloc"]
    for workload in ("fib", "sumSquares"):
        result["cells"][workload] = {}
        for path in PATHS:
            spec = cell_spec(artifacts, workload, path)
            out_path = il_dir / f"{workload}-{path}.il.txt"
            argv = [ilspycmd, "-il", "-t", spec["type"], str(spec["dll"])]
            proc = subprocess.run(argv, capture_output=True, text=True,
                                  env={**env, "DOTNET_ROLL_FORWARD": "LatestMajor"},
                                  timeout=300, cwd=str(ROOT))
            out_path.write_text(proc.stdout + ("\nSTDERR:\n" + proc.stderr if proc.stderr else ""))
            if proc.returncode != 0:
                raise RuntimeError(f"ilspycmd {workload}/{path} exit {proc.returncode} (see {out_path})")
            body = proc.stdout
            counts = {}
            for k in count_keys:
                counts[k] = len(re.findall(r"(?<![A-Za-z0-9_.])" + re.escape(k) + r"(?![A-Za-z0-9_.])", body))
            # Method-scoped counts: instruction lines (IL_xxxx:) inside the ".method"
            # chunk whose "// end of method" marker names the workload method.
            method_counts = {k: 0 for k in count_keys}
            code_size = None
            for chunk in body.split("\n\t.method "):
                if f"end of method" not in chunk:
                    continue
                end_line = chunk.split("// end of method", 1)[1].splitlines()[0] if "// end of method" in chunk else ""
                if spec["method"] not in end_line:
                    continue
                il_lines = [ln for ln in chunk.splitlines() if re.search(r"IL_[0-9a-f]+:", ln)]
                for k in count_keys:
                    method_counts[k] = sum(1 for ln in il_lines
                                           if re.search(r"(?<![A-Za-z0-9_.])" + re.escape(k) + r"(?![A-Za-z0-9_.])", ln))
                m = re.search(r"// Code size: (\d+)", chunk)
                if m:
                    code_size = int(m.group(1))
                break
            result["cells"][workload][path] = {
                "dll": str(spec["dll"]), "type": spec["type"], "method": spec["method"],
                "il_file": str(out_path), "il_sha256": sha256_of(out_path),
                "instruction_counts_in_type_dump": counts,
                "method_instruction_counts": method_counts,
                "method_code_size_bytes": code_size,
                "il_bytes": out_path.stat().st_size,
            }
    return result


def summarize_blocks(blocks, calls):
    elapsed = [b["elapsed_ms"] for b in blocks]
    alloc = [b["alloc_bytes"] for b in blocks]
    e = stats(elapsed)
    a = stats(alloc)
    return {
        "blocks": blocks,
        "elapsed_ms": e,
        "alloc_bytes": a,
        "elapsed_ms_per_call_median": (e["median"] / calls) if e.get("n") else None,
        "alloc_bytes_per_call_median": (a["median"] / calls) if a.get("n") else None,
    }


def fmt(x, nd=3):
    if x is None:
        return "n/a"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def write_results_md(data):
    L = []
    L.append("# Step 11 — generated-program execution (A-09 kernel): stage 1 vs legacy (#46) vs C#")
    L.append("")
    L.append("Generated by `tests/exec-perf-step11/measure.py` (`write_results_md`) from the "
             "results JSON recorded for the measurement run. Compilation, preparation, "
             "bootstrap and orchestration are outside every timing bound; compiler costs "
             "are not measured here (see the accepted Step 10 RECORD-ONLY compiler-cost "
             "baseline, referenced as data only — its 12 paths under "
             "`tests/compiler-perf-step10/` are unchanged, uncommitted and outside this "
             "candidate/commit). A finding here is decision-relevant knowledge, not an "
             "A-09 PASS; the #46 gate (≤ 1.00 per workload on its own five workloads) is "
             "not re-evaluated or re-thresholded by this step.")
    L.append("")
    L.append("## Environment (pinned)")
    env = data["environment"]
    L.append(f"- dotnet SDK: `{env['dotnet_version']}`; SDKs: `{env['dotnet_sdks']}`")
    L.append(f"- runtimes listed: `{env['runtimes']}`")
    L.append(f"- effective framework per runner block: `{env['effective_framework']}` "
             "(identical host process config for all paths; printed by every block)")
    L.append(f"- OS/kernel: `{env['uname']}`; CPU: `{env['cpu']}`; CPUs: `{env['nproc']}`")
    L.append(f"- runner runtimeconfig: net10.0, no tiering/PGO/ReadyToRun properties; "
             f"driver env strips DOTNET_* overrides (defaults on both stacks)")
    L.append(f"- load average during blocks: `{env['loadavg_range']}`")
    L.append(f"- csc: `{env['csc']}` (`/optimize+ /debug- /nostdlib`, identical compile-refs)")
    L.append(f"- Java (compile-time only, toolchain build): `{env['java']}`")
    L.append("")
    L.append("## Artifacts and sources (bound to this measurement)")
    L.append("| path | type.method | bytes | sha256 |")
    L.append("|---|---|---|---|")
    for w in ("fib", "sumSquares"):
        for p in PATHS:
            c = data["artifacts"][w][p]
            L.append(f"| `{c.get('dll', c['path'])}` | `{c['type']}.{c['method']}` | {c['bytes']} | `{c['sha256']}` |")
    L.append("")
    L.append("| source input | bytes | sha256 |")
    L.append("|---|---|---|")
    for s in data["sources"]:
        L.append(f"| `{s['path']}` | {s['bytes']} | `{s['sha256']}` |")
    L.append("")
    L.append(f"- compile-refs ({data['compile_refs']['count']} entries): `{data['compile_refs']['sha256']}`")
    L.append(f"- tools: " + "; ".join(f"`{t['path']}` sha256 `{t['sha256']}`" for t in data["tools"]))
    L.append("")
    L.append("## Equivalence (single call, input 10, before timing)")
    L.append("| workload | stage1 | legacy | csharp | expected |")
    L.append("|---|---|---|---|---|")
    for w, exp in (("fib", 55), ("sumSquares", 285)):
        row = data["equivalence"][w]
        L.append(f"| {w} | {row['stage1']['result_each']} | {row['legacy']['result_each']} | "
                 f"{row['csharp']['result_each']} | {exp} |")
    L.append("")
    L.append("## Timing protocol (equal work)")
    proto = data["protocol"]
    L.append(f"- fib timed unit: one call `fib({proto['fib']['timed_input']})` "
             f"(result {proto['fib']['timed_expected']}); block = {proto['fib']['timed_calls']} calls; "
             f"warmup = {proto['fib']['warmup_calls']} calls per process (+1 discarded warmup process per cell).")
    L.append(f"- sumSquares timed unit: one call `sumSquares({proto['sumSquares']['timed_input']})` "
             f"(result {proto['sumSquares']['timed_expected']}); block = {proto['sumSquares']['timed_calls']} calls; "
             f"warmup = {proto['sumSquares']['warmup_calls']} calls per process (+1 discarded warmup process per cell).")
    L.append(f"- timed repetitions per cell: {proto['timed_blocks']} fresh processes, round-robin interleaved "
             f"across paths with rotating start order; warmup processes: {proto['warmup_processes']} per cell.")
    L.append("- elapsed = in-host Stopwatch around the call loop only; alloc = "
             "`GC.GetTotalAllocatedBytes(true)` delta around exactly the same loop after a forced GC. "
             "Per-unit values = block median / calls in block (same calls for every path).")
    L.append("")
    for w in ("fib", "sumSquares"):
        L.append(f"## {w} — measured execution")
        L.append("")
        L.append("| path | n blocks | elapsed ms median [q1;q3] (min–max) | ms/call median | "
                 "alloc bytes median [q1;q3] (min–max) | bytes/call median |")
        L.append("|---|---|---|---|---|---|")
        cells = data["timing"][w]["cells"]
        for p in PATHS:
            c = cells[p]
            e, a = c["elapsed_ms"], c["alloc_bytes"]
            L.append(f"| {p} | {e['n']} | {fmt(e['median'])} [{fmt(e.get('q1'))};{fmt(e.get('q3'))}] "
                     f"({fmt(e['min'])}–{fmt(e['max'])}) | {fmt(c['elapsed_ms_per_call_median'], 6)} | "
                     f"{fmt(a['median'], 0)} [{fmt(a.get('q1'), 0)};{fmt(a.get('q3'), 0)}] "
                     f"({fmt(a['min'], 0)}–{fmt(a['max'], 0)}) | {fmt(c['alloc_bytes_per_call_median'], 3)} |")
        L.append("")
        L.append("Ratios are stage1 ÷ baseline (medians; quartile-ratio interval is a descriptive "
                 "spread of the recorded repetitions, not a confidence interval). Allocation "
                 "ratios at a zero baseline median are never invented — absolutes are published.")
        L.append("")
        L.append("| metric | stage1/legacy | stage1/csharp |")
        L.append("|---|---|---|")
        r = data["timing"][w]["ratios"]
        def rcell(b):
            if b.get("ratio_of_medians") is None:
                return f"n/a ({b.get('note','')})"
            s = fmt(b["ratio_of_medians"])
            if "quartile_ratio_interval" in b:
                s += f" [{fmt(b['quartile_ratio_interval'][0])};{fmt(b['quartile_ratio_interval'][1])}]"
            return s
        L.append(f"| elapsed | {rcell(r['elapsed_vs_legacy'])} | {rcell(r['elapsed_vs_csharp'])} |")
        L.append(f"| allocated bytes | {rcell(r['alloc_vs_legacy'])} | {rcell(r['alloc_vs_csharp'])} |")
        L.append("")
    L.append("## IL observations (outside timing; workload-method counts)")
    L.append("")
    L.append("| workload | path | method code bytes | newarr | box | unbox.any | call | callvirt | stelem.i4 | ldelem.i4 | ldlen | ret |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for w in ("fib", "sumSquares"):
        for p in PATHS:
            cell = data["il"][w][p]
            c = cell.get("method_instruction_counts") or cell["instruction_counts_in_type_dump"]
            L.append(f"| {w} | {p} | {cell.get('method_code_size_bytes')} | {c['newarr']} | {c['box']} | {c['unbox.any']} | {c['call']} | "
                     f"{c['callvirt']} | {c['stelem.i4']} | {c['ldelem.i4']} | {c['ldlen']} | {c['ret']} |")
    L.append("")
    L.append("Counts are over the workload method's own instruction lines (method-scoped; "
             "type-dump counts including attribute constructors are retained in the JSON). "
             "Full IL dumps are persisted with the measurement evidence (paths/hashes in the JSON); "
             "counts above are parsed from those dumps by the generator.")
    L.append("")
    L.append("## Conclusions bounded by the observations above")
    L.append("")
    for w in ("fib", "sumSquares"):
        cells = data["timing"][w]["cells"]
        ilc = {p: (data["il"][w][p].get("method_instruction_counts") or data["il"][w][p]["instruction_counts_in_type_dump"]) for p in PATHS}
        ilsz = {p: data["il"][w][p].get("method_code_size_bytes") for p in PATHS}
        s_alloc = cells["stage1"]["alloc_bytes_per_call_median"]
        l_alloc = cells["legacy"]["alloc_bytes_per_call_median"]
        c_alloc = cells["csharp"]["alloc_bytes_per_call_median"]
        s_el = cells["stage1"]["elapsed_ms_per_call_median"]
        L.append(f"- {w}: stage1 alloc/call = {fmt(s_alloc,3)} B (legacy {fmt(l_alloc,3)} B, "
                 f"csharp {fmt(c_alloc,3)} B); stage1 elapsed/call median = {fmt(s_el,6)} ms "
                 f"(legacy {fmt(cells['legacy']['elapsed_ms_per_call_median'],6)} ms, "
                 f"csharp {fmt(cells['csharp']['elapsed_ms_per_call_median'],6)} ms). "
                 f"Workload-method IL: code bytes stage1={ilsz['stage1']} legacy={ilsz['legacy']} csharp={ilsz['csharp']}; "
                 f"stage1 newarr={ilc['stage1']['newarr']} "
                 f"box={ilc['stage1']['box']} call={ilc['stage1']['call']}; "
                 f"legacy newarr={ilc['legacy']['newarr']} box={ilc['legacy']['box']} call={ilc['legacy']['call']}; "
                 f"csharp newarr={ilc['csharp']['newarr']} box={ilc['csharp']['box']} call={ilc['csharp']['call']}.")
        if ilc["stage1"] == ilc["legacy"] and ilsz["stage1"] == ilsz["legacy"]:
            L.append(f"  - IL identity: stage1 and legacy workload-method instruction counts and code size "
                     f"({ilsz['stage1']} B) are identical for {w} in this measurement; therefore any "
                     f"stage1-vs-legacy execution difference observed above is not attributable to a "
                     f"workload-method IL difference on this kernel (JIT/host noise bound by the spread), "
                     f"and any allocation difference would have to arise outside the method body — "
                     f"none is hidden: see the per-call absolutes.")
        else:
            L.append(f"  - IL stage1-vs-legacy counts/code size differ for {w} "
                     f"(stage1 {ilsz['stage1']} B vs legacy {ilsz['legacy']} B); execution differences "
                     f"must be read together with this codegen difference, not from output equality.")
        block_allocs = {p: cells[p]["alloc_bytes"]["median"] for p in PATHS}
        if len(set(block_allocs.values())) == 1:
            mins = {p: cells[p]["alloc_bytes"]["min"] for p in PATHS}
            if ilc["stage1"]["newarr"] == 0 and ilc["legacy"]["newarr"] == 0 and ilc["csharp"]["newarr"] == 0:
                detail = (f"As the workload methods contain no allocation op, this block allocation "
                          f"is identical host-interval overhead, not workload allocation.")
            else:
                detail = (f"For {w} this is dominated by the workload's own allocation op(s) "
                          f"(one int[1000] per call = 4024 B/call) plus identical host-interval overhead.")
            L.append(f"  - Block allocation medians and quartiles are identical on all paths "
                     f"({fmt(list(block_allocs.values())[0],0)} B/block; per-cell min–max in the table "
                     f"above: {mins}); therefore the path-to-path allocation difference on this "
                     f"kernel is zero at the median/quartile level, and any per-call quotient "
                     f"includes the identical host-interval overhead of the timed loop. {detail}")
        for base, key in (("legacy", "elapsed_vs_legacy"), ("csharp", "elapsed_vs_csharp")):
            iv = data["timing"][w]["ratios"][key].get("quartile_ratio_interval")
            if iv and iv[0] <= 1.0 <= iv[1]:
                L.append(f"  - Elapsed stage1/{base} quartile-ratio interval [{fmt(iv[0])};{fmt(iv[1])}] "
                         f"spans 1.00: no elapsed-time regression (or advantage) is established "
                         f"for {w} vs {base} within this spread; the median ratio is published "
                         f"without claiming equality.")
        # Allocation difference statement, grounded in both numbers and IL counts.
        for base in ("legacy", "csharp"):
            b_alloc = cells[base]["alloc_bytes_per_call_median"]
            if s_alloc is None or b_alloc is None:
                continue
            if s_alloc == b_alloc:
                L.append(f"  - vs {base}: allocated bytes per call are equal "
                         f"({fmt(s_alloc,3)} B), consistent with the IL allocation-op counts above "
                         f"for this kernel; no allocation regression is observed on {w} within this bound. "
                         f"Elapsed-time equality is NOT claimed from output equality — see the ratio table "
                         f"and its quartile spread; any remaining elapsed difference stays open for A-09 "
                         f"unless the spread/IL jointly attribute it.")
            elif b_alloc == 0:
                L.append(f"  - vs {base}: baseline allocates 0 B/call and stage1 allocates "
                         f"{fmt(s_alloc,3)} B/call (absolute difference published; no ratio invented). "
                         f"This is an execution-observed allocation difference in generated code, "
                         f"to be read with the IL counts above; it remains OPEN for A-09 as a "
                         f"confirmed difference (avoidable only if the IL locus identifies a "
                         f"removable allocation op on the equal-work path).")
            else:
                ratio = s_alloc / b_alloc if b_alloc else None
                L.append(f"  - vs {base}: stage1 allocates {fmt(s_alloc,3)} B/call vs baseline "
                         f"{fmt(b_alloc,3)} B/call (ratio {fmt(ratio)}); the difference is deterministic "
                         f"across blocks (see alloc quartiles) and must be read with the IL counts above. "
                         f"Remains OPEN for A-09 until the IL locus is shown removable or inherent.")
    L.append("")
    L.append("## Limits")
    L.append(f"- One machine, one pinned environment above; warm processes only (caches/JIT as left "
             f"by warmup by protocol). Quartile intervals are spreads, not confidence intervals. "
             f"Load average recorded per block ranged {data['environment'].get('loadavg_range','n/a')} "
             f"during the timed blocks (machine shared with other sessions; interleaving + medians "
             f"are the mitigation, and the elapsed spreads are published untrimmed).")
    L.append("- Kernel scope only: Fib and sumSquares at the pinned inputs. No claim about the "
             "rest of the matrix, the five #46 workloads, or whole-goal A-09.")
    L.append("- The typed-delegate host is identical for all paths; any identical host-interval "
             "allocation inside the timed loop (e.g. the 592 B fib blocks, whose workload methods "
             "contain no allocation op) is part of every cell equally and is not subtracted out — "
             "path-to-path differences are unaffected, absolute per-call quotients include it.")
    L.append("- C# case sources are Step 10 RECORD-ONLY reference inputs (hashes in the sources "
             "table; paths under `tests/compiler-perf-step10/cases/`), referenced read-only and "
             "not copied into or committed with this step.")
    L.append("- ilspycmd is an inspection tool outside timing (roll-forward recorded in JSON); "
             "counts are over the dumped type text as published.")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts", type=Path, required=True)
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--results-md", type=Path, default=None)
    ap.add_argument("--runner-dll", type=Path, default=ROOT / "build/exec-perf-step11-runner/ExecRunner.dll")
    ap.add_argument("--raw-dir", type=Path, default=None)
    ap.add_argument("--il-dir", type=Path, default=None)
    ap.add_argument("--fib-input", type=int, default=25)
    ap.add_argument("--fib-calls", type=int, default=500)
    ap.add_argument("--fib-warmup-calls", type=int, default=100)
    ap.add_argument("--sum-input", type=int, default=1000)
    ap.add_argument("--sum-calls", type=int, default=50000)
    ap.add_argument("--sum-warmup-calls", type=int, default=4000)
    ap.add_argument("--timed-blocks", type=int, default=11)
    ap.add_argument("--warmup-processes", type=int, default=1)
    ap.add_argument("--equivalence-only", action="store_true")
    ap.add_argument("--render-from-json", type=Path, default=None,
                    help="re-render RESULTS.md from a saved results JSON (data-only, not a measurement)")
    args = ap.parse_args()

    if args.render_from_json:
        data = json.loads(Path(args.render_from_json).read_text())
        out = args.results_md or (HERE / "RESULTS.md")
        out.write_text(write_results_md(data))
        print(f"RENDERED from {args.render_from_json} -> {out} sha256={sha256_of(out)}")
        return 0

    env = clean_env()
    artifacts = args.artifacts
    raw_dir = args.raw_dir or (args.out_json.parent / "raw")
    il_dir = args.il_dir or (args.out_json.parent / "il")

    dotnet_version = run_capture(["dotnet", "--version"], env)["stdout"].strip()
    runtimes = run_capture(["dotnet", "--list-runtimes"], env)["stdout"].strip().replace("\n", "; ")
    sdks = run_capture(["dotnet", "--list-sdks"], env)["stdout"].strip().replace("\n", "; ")
    sdk_root = Path(shutil.which("dotnet")).resolve().parent / "sdk" / dotnet_version
    csc = sdk_root / "Roslyn/bincore/csc.dll"
    java_text = ""
    java_bin = shutil.which("java")
    if not java_bin:
        for cand in (os.environ.get("JAVA_HOME", "") + "/bin/java",
                     str(Path.home() / ".local/share/jdk-25-dl/bin/java"),
                     str(Path.home() / ".local/share/jdk-21/bin/java")):
            if cand and Path(cand).is_file():
                java_bin = cand
                break
    if java_bin:
        jp = run_capture([java_bin, "-version"], env)
        java_text = ((jp["stdout"] + jp["stderr"]).strip().splitlines() or [""])[0]
    cpu = ""
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text().splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break

    refs_file = artifacts / "compile-refs.txt"
    refs = [l for l in refs_file.read_text().splitlines() if l.strip()]
    tools = [file_record(ROOT / "build/semantic-core/Kolt.Semantic.dll"),
             file_record(ROOT / "build/bir2cir-bin/bir2cir.dll"),
             file_record(ROOT / "build/ilemit-bin/ilemit.dll"),
             file_record(args.runner_dll), file_record(csc)]
    sources = [file_record(ROOT / "tests/semantic-core/fixtures/positive/fib.kolt"),
               file_record(ROOT / "tests/semantic-core/fixtures/positive/sum-squares.kolt"),
               file_record(HERE / "cases-legacy/Fib.kt"),
               file_record(HERE / "cases-legacy/SumSquares.kt"),
               file_record(ROOT / "tests/compiler-perf-step10/cases/Fib.cs"),
               file_record(ROOT / "tests/compiler-perf-step10/cases/SumSquares.cs"),
               file_record(HERE / "exec-runner/Program.cs")]

    art_records = {}
    for w in ("fib", "sumSquares"):
        art_records[w] = {}
        for p in PATHS:
            spec = cell_spec(artifacts, w, p)
            if not spec["dll"].is_file():
                raise SystemExit(f"missing artifact {spec['dll']} (run prepare.sh first)")
            rec = file_record(spec["dll"])
            rec.update({"type": spec["type"], "method": spec["method"]})
            art_records[w][p] = rec

    workloads_cfg = {
        "fib": {"equiv_input": 10, "equiv_expected": 55, "timed_input": args.fib_input,
                "timed_expected": None, "timed_calls": args.fib_calls, "warmup_calls": args.fib_warmup_calls},
        "sumSquares": {"equiv_input": 10, "equiv_expected": 285, "timed_input": args.sum_input,
                       "timed_expected": None, "timed_calls": args.sum_calls, "warmup_calls": args.sum_warmup_calls},
    }

    print("== equivalence (single call input=10 per cell) ==", flush=True)
    equivalence = {}
    for w, cfg in workloads_cfg.items():
        equivalence[w] = {}
        for p in PATHS:
            rec = run_block(args, w, p, f"{w}-{p}-equiv", cfg["equiv_input"], 1, 0, raw_dir, env)
            if rec["result_each"] != str(cfg["equiv_expected"]):
                raise RuntimeError(f"equivalence {w}/{p}: result {rec['result_each']} != {cfg['equiv_expected']}")
            equivalence[w][p] = rec
            print(f"EQUIV {w} {p} result={rec['result_each']} exit=0", flush=True)

    il = il_inspection(args, artifacts, il_dir, env)
    print("== IL inspection done ==", flush=True)

    # Timed expected results computed from the equivalence-verified stage1 artifact
    # via the same runner during the first warmup process (recorded, cross-checked
    # against every timed block's result_each by the driver below).
    timing = {}
    loadavgs = []
    if not args.equivalence_only:
        for w, cfg in workloads_cfg.items():
            cells_blocks = {p: [] for p in PATHS}
            cells_warm = {p: [] for p in PATHS}
            expected_each = None
            total_rounds = args.warmup_processes + args.timed_blocks
            for rnd in range(total_rounds):
                order = PATHS[rnd % 3:] + PATHS[:rnd % 3]  # rotating start path
                for p in order:
                    kind = "warmupproc" if rnd < args.warmup_processes else f"timed{rnd - args.warmup_processes:02d}"
                    tag = f"{w}-{p}-{kind}"
                    rec = run_block(args, w, p, tag, cfg["timed_input"], cfg["timed_calls"],
                                    cfg["warmup_calls"], raw_dir, env)
                    loadavgs.append(rec["loadavg_before"])
                    if expected_each is None:
                        expected_each = int(rec["result_each"])
                        cfg["timed_expected"] = expected_each
                    elif int(rec["result_each"]) != expected_each:
                        raise RuntimeError(f"{w}/{p} result_each {rec['result_each']} != cross-path {expected_each}")
                    print(f"TIMED {tag} elapsed_ms={rec['elapsed_ms']} alloc={rec['alloc_bytes']} exit=0", flush=True)
                    if rnd < args.warmup_processes:
                        cells_warm[p].append(rec)
                    else:
                        cells_blocks[p].append(rec)
            cells = {}
            for p in PATHS:
                if len(cells_blocks[p]) != args.timed_blocks:
                    raise RuntimeError(f"{w}/{p}: timed blocks {len(cells_blocks[p])} != {args.timed_blocks}")
                cells[p] = summarize_blocks(cells_blocks[p], cfg["timed_calls"])
                cells[p]["warmup_process"] = cells_warm[p]
            timing[w] = {
                "cells": cells,
                "ratios": {
                    "elapsed_vs_legacy": ratio_block(cells["stage1"]["elapsed_ms"], cells["legacy"]["elapsed_ms"]),
                    "elapsed_vs_csharp": ratio_block(cells["stage1"]["elapsed_ms"], cells["csharp"]["elapsed_ms"]),
                    "alloc_vs_legacy": ratio_block(cells["stage1"]["alloc_bytes"], cells["legacy"]["alloc_bytes"]),
                    "alloc_vs_csharp": ratio_block(cells["stage1"]["alloc_bytes"], cells["csharp"]["alloc_bytes"]),
                },
            }

    frameworks = set()
    for w in equivalence:
        for p in equivalence[w]:
            f = equivalence[w][p]["fields"].get("framework")
            if f:
                frameworks.add(f)
    for w in timing:
        for p in timing[w]["cells"]:
            for b in timing[w]["cells"][p]["blocks"]:
                f = b["fields"].get("framework")
                if f:
                    frameworks.add(f)
    if len(frameworks) != 1:
        raise RuntimeError(f"effective framework not uniform: {frameworks}")

    def load_range(vals):
        try:
            nums = [float(v.split()[0]) for v in vals if v and v != "n/a"]
            return f"{min(nums)}-{max(nums)}" if nums else "n/a"
        except Exception:
            return "n/a"

    data = {
        "schema": "exec-perf-step11/v1",
        "protocol": {
            "fib": workloads_cfg["fib"], "sumSquares": workloads_cfg["sumSquares"],
            "timed_blocks": args.timed_blocks, "warmup_processes": args.warmup_processes,
            "timer": "Stopwatch around delegate call loop in ExecRunner; alloc = GC.GetTotalAllocatedBytes(true) delta around same loop",
            "excluded": "compilation, preparation, process startup, JIT/tiering warmup calls, driver orchestration",
        },
        "environment": {
            "dotnet_version": dotnet_version, "dotnet_sdks": sdks, "runtimes": runtimes,
            "effective_framework": sorted(frameworks)[0] if frameworks else "n/a",
            "uname": platform.platform(), "cpu": cpu, "nproc": os.cpu_count(),
            "loadavg_range": load_range(loadavgs), "csc": str(csc), "java": java_text,
        },
        "artifacts": art_records, "sources": sources, "tools": tools,
        "compile_refs": {"count": len(refs), "sha256": sha256_of(refs_file)},
        "equivalence": equivalence, "il": il["cells"], "il_tool": {k: il[k] for k in ("tool", "version_lines", "roll_forward")},
        "timing": timing,
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(data, indent=1, sort_keys=True))
    print(f"RESULTS_JSON {args.out_json} sha256={sha256_of(args.out_json)}", flush=True)
    if args.results_md and timing:
        args.results_md.write_text(write_results_md(data))
        print(f"RESULTS_MD {args.results_md} sha256={sha256_of(args.results_md)}", flush=True)
    print("MEASURE_DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
