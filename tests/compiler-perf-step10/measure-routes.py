#!/usr/bin/env python3
"""Additive Linux Step10 compilation-cost comparison; see ROUTES.md."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time

from measure import (ROOT, TFM_MONIKER, WORKLOADS, clean_env, file_record,
                     locate_csc)


def write(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--refs-file", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--cold", type=int, default=5)
    parser.add_argument("--warmup", type=int, default=4)
    parser.add_argument("--warm", type=int, default=10)
    parser.add_argument("--stage0-java", type=Path,
                        help="JDK executable used for preparation (version probe only)")
    args = parser.parse_args()
    if min(args.cold, args.warmup, args.warm) < 1:
        parser.error("each count must be positive")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    env = clean_env()
    env["PATH"] = ":".join(p for p in env["PATH"].split(":") if p and not (Path(p) / "java").exists())
    dotnet = str(Path(shutil.which("dotnet")).resolve())
    time_tool = Path("/usr/bin/time")
    refs = args.refs_file.read_text().splitlines()
    if not refs or any(not p or not Path(p).is_absolute() for p in refs):
        raise ValueError("Expected a non-empty absolute reference list")
    refs_arg = ";".join(refs)
    tools = dict(adapter=ROOT / "build/semantic-core/Kolt.Semantic.dll",
                 bir2cir=ROOT / "build/bir2cir-bin/bir2cir.dll",
                 ilemit=ROOT / "build/ilemit-bin/ilemit.dll", csc=locate_csc())
    runtime = ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll"
    files = {args.refs_file, args.runner, runtime, *map(Path, refs), *tools.values(),
             Path(__file__), Path(dotnet), time_tool}
    for cfg in WORKLOADS.values():
        files.update(ROOT / cfg[key] for key in ("kolt_source", "cs_source"))
    for tool in [args.runner, *tools.values()]:
        files.update(p for p in tool.parent.iterdir() if p.suffix in (".dll", ".json"))
    identity = [file_record(p) for p in sorted(files)]
    setup = dict(start=utc(), cwd=os.getcwd(), env=env, uname=platform.uname()._asdict(),
                 affinity=sorted(os.sched_getaffinity(0)), loadavg=os.getloadavg(),
                 cpuinfo=Path("/proc/cpuinfo").read_text(),
                 meminfo=Path("/proc/meminfo").read_text(),
                 argv=sys.argv,
                 ref_count=len(refs), ordered_refs=refs, identity=identity)
    write(output / "environment.json", setup)

    def observed(tag, argv, tool_env=env):
        log = output / f"{tag}.log"
        started = utc()
        start = time.perf_counter_ns()
        with log.open("w") as f:
            result = subprocess.run(argv, stdout=f, stderr=subprocess.STDOUT, env=tool_env)
        wall = (time.perf_counter_ns() - start) / 1_000_000
        receipt = dict(id=tag, attempt=output.name, argv=argv, exit=result.returncode,
                       log=str(log), start=started, end=utc(), elapsed_ms=wall)
        write(output / f"{tag}.receipt.json", receipt)
        if result.returncode:
            raise RuntimeError(f"{tag} exit {result.returncode}: {log}")
        return receipt

    observed("dotnet-info", [dotnet, "--info"])
    if args.stage0_java:
        observed("stage0-java-version", [str(args.stage0_java.resolve()), "-version"])
    serial = 0

    def invoke(tag, cold, directory, stages, trace=False):
        nonlocal serial
        serial += 1
        spec = output / f"{tag}.spec.json"
        write(spec, dict(Cold=cold, Warmup=0 if cold or trace else args.warmup,
                         Iterations=1 if cold or trace else args.warm, WorkRoot=str(directory),
                         Stages=[dict(Name=n, Dll=str(d), Args=a) for n, d, a in stages]))
        argv = [dotnet, str(args.runner.resolve()), str(spec)]
        peak = output / f"{tag}.rss.txt"
        if cold:
            argv = [str(time_tool), "-f", "%M", "-o", str(peak), *argv]
        if trace:
            argv = ["/usr/bin/strace", "-f", "-e", "trace=execve,execveat", "-o",
                    str(output / f"{tag}.exec.log"), *argv]
        rec = observed(tag, argv)
        log = Path(rec["log"])
        rows = [json.loads(line[4:]) for line in log.read_text().splitlines()
                if line.startswith("OBS ")]
        if (len(rows) != (1 if cold or trace else args.warmup + args.warm)
                or len({row["pid"] for row in rows}) != 1
                or any(r["exit"] or len(r["records"]) != len(stages) for r in rows)):
            raise RuntimeError(f"Invalid or empty observations: {tag}")
        rec.update(counts=dict(iterations=len(rows), stages=sum(len(r["records"]) for r in rows)),
                   phase=[n for n, _, _ in stages], spec=str(spec))
        if cold:
            rec["peak_bytes"] = int(peak.read_text().strip()) * 1024
        write(output / f"{tag}.receipt.json", rec)
        return rows, rec

    def pipeline(workload, route):
        cfg = WORKLOADS[workload]
        name = cfg["kolt_asm"]
        bir = "{iterDir}/" + cfg["kolt_stem"] + ".bir.json"
        src = [str(ROOT / cfg["kolt_source"]), "--compile-refs", refs_arg]
        if route == "direct":
            pe = name + ".dll"
            stages = [("direct", tools["adapter"], src + ["--experimental-direct-pe", "{iterDir}/" + pe])]
        elif route == "legacy":
            pe = "app/" + name + ".dll"
            stages = [
                ("adapter", tools["adapter"], src + ["--emit-bir", bir]),
                ("bir2cir", tools["bir2cir"], ["{iterDir}/cir", "--compile-refs", refs_arg, bir]),
                ("ilemit", tools["ilemit"], ["{iterDir}/app", name, "--compile-refs", refs_arg,
                    "--runtime-refs", str(runtime), "--target-framework-moniker", TFM_MONIKER,
                    "{iterDir}/cir/*.cir.json"]),
            ]
        else:
            pe = cfg["cs_asm"] + ".dll"
            stages = [("csc", tools["csc"], ["/nologo", "/target:library", "/out:{iterDir}/" + pe,
                      "/nostdlib", "/optimize+", "/debug-",
                      *[f"/reference:{p}" for p in refs], str(ROOT / cfg["cs_source"])])]
        return pe, stages

    def validate(route, records, path, pid):
        with path.open("rb") as f:
            header = f.read(64)
            if header[:2] != b"MZ":
                raise ValueError(f"Missing DOS header: {path}")
            f.seek(int.from_bytes(header[60:64], "little"))
            if f.read(4) != b"PE\0\0":
                raise ValueError(f"Missing PE signature: {path}")
        if route == "direct":
            lines = [m["line"] for m in records[0]["markers"]]
            producer = next(l for l in lines if l.startswith("PROVENANCE "))
            consumer = next(l for l in lines if l.startswith("DIRECT_CONSUMER "))
            if (not all(f"process={pid} " in l for l in (producer, consumer))
                    or re.search(r"compilationObject=-?\d+", producer)[0] !=
                    re.search(r"compilationObject=-?\d+", consumer)[0]
                    or not any("outcome=emitted errors=0" in l for l in lines)
                    or not any(l.startswith("DIRECT_PE ") and f"process={pid} " in l
                               and all(flag + "=false" in l for flag in (
                                   "birConstructed", "cirConstructed", "serializedIr",
                                   "bir2cirInvoked", "ilemitInvoked", "legacyExecutableInvoked"))
                               for l in lines)
                    or list(path.parent.rglob("*.bir.json")) or list(path.parent.rglob("*.cir.json"))):
                raise RuntimeError(f"Direct route provenance or isolation mismatch: {path}")
        return file_record(path)

    def phases(records):
        result = {r["Name"]: r["elapsed_ms"] for r in records}
        first = records[0]
        if first["Name"] == "direct":
            def marker(prefix):
                return next(m["ms"] for m in first["markers"] if m["line"].startswith(prefix))
            bound = marker("PROVENANCE ")
            lowered = marker("DIRECT_FUNCTION ")
            emitted = marker("DIRECT_PE ")
            result.update(direct_to_bound=bound, direct_post_bound_to_lowered=lowered-bound,
                          direct_post_lowered_to_written=emitted-lowered)
        return result

    routes = ("direct", "legacy", "roslyn")
    samples = []

    def sample(workload, route, mode, tag, rows, receipts, pe):
        for row in rows:
            if not row["measured"]:
                continue
            artifact = validate(route, row["records"], Path(row["dir"]) / pe, row["pid"])
            elapsed = (sum(r["elapsed_ms"] for r in receipts) if mode == "cold" else row["elapsed_ms"])
            peak = (max(r["peak_bytes"] for r in receipts) if mode == "cold" else
                    row["memory"]["VmHWM"] if row["resetRss"] else None)
            attribution = phases(row["records"])
            if mode == "cold":
                attribution["outside_compiler_main"] = elapsed - sum(
                    r["elapsed_ms"] for r in row["records"])
            samples.append(dict(workload=workload, route=route, mode=mode, tag=tag,
                iteration=row["i"], elapsed_ms=elapsed, allocated_bytes=row["allocated_bytes"],
                peak_bytes=peak, phase_ms=attribution, output=artifact,
                receipts=[r["id"] for r in receipts]))
            write(output / "samples.json", samples)

    for w, workload in enumerate(WORKLOADS):
        for i in range(args.cold):
            for j in range(len(routes)):
                route = routes[(i + j + w) % len(routes)]
                tag = f"{workload}-{route}-cold-{i:02d}"
                pe, stages = pipeline(workload, route)
                directory = output / "work" / tag
                rows, receipts = [], []
                for stage in stages:
                    one, rec = invoke(f"{tag}-{stage[0]}", True, directory, [stage])
                    rows.extend(one)
                    receipts.append(rec)
                combined = {**rows[-1], "records": [r["records"][0] for r in rows],
                            "allocated_bytes": sum(r["allocated_bytes"] for r in rows)}
                sample(workload, route, "cold", tag, [combined], receipts, pe)
        for j in range(len(routes)):
            route = routes[(j+w) % len(routes)]
            tag = f"{workload}-{route}-warm"
            pe, stages = pipeline(workload, route)
            rows, rec = invoke(tag, False, output / "work" / tag, stages)
            for row in rows:
                validate(route, row["records"], Path(row["dir"]) / pe, row["pid"])
            sample(workload, route, "warm", tag, rows, [rec], pe)
        for route in routes:
            tag = f"{workload}-{route}-exec-probe"
            pe, stages = pipeline(workload, route)
            rows, _ = invoke(tag, False, output / "work" / tag, stages, trace=True)
            validate(route, rows[0]["records"], Path(rows[0]["dir"]) / pe, rows[0]["pid"])
            calls = [line for line in (output / f"{tag}.exec.log").read_text().splitlines()
                     if re.search(r"\bexecve(?:at)?\(", line)]
            if len(calls) != 1 or f'execve("{dotnet}"' not in calls[0]:
                raise ValueError(f"Unexpected compiler process delegation: {tag}")

    if [file_record(p) for p in sorted(files)] != identity:
        raise RuntimeError("An input changed during measurement")
    summarize(output, samples)
    write(output / "completion.json", dict(exit=0, iterations=len(samples), hosts=serial, end=utc()))


def summarize(output, samples):
    grouped = {}
    for row in samples:
        group = grouped.setdefault((row["workload"], row["mode"], row["route"]), {})
        for key, value in {**row["phase_ms"], **{k: row[k] for k in (
                "elapsed_ms", "allocated_bytes", "peak_bytes")}}.items():
            group.setdefault(key, []).append(value)
    summary = {"groups": {}, "comparisons": []}
    for key, group in grouped.items():
        summary["groups"]["/".join(key)] = {metric: dict(n=len(values), median=statistics.median(values),
            mad=statistics.median(abs(x-statistics.median(values)) for x in values),
            minimum=min(values), maximum=max(values)) for metric, values in group.items()
            if all(v is not None for v in values)}
    groups = summary["groups"]
    for workload, mode, route in grouped:
        if route != "direct":
            continue
        for control in ("legacy", "roslyn"):
            for metric in ("elapsed_ms", "allocated_bytes", "peak_bytes"):
                direct = groups[f"{workload}/{mode}/direct"].get(metric)
                baseline = groups.get(f"{workload}/{mode}/{control}", {}).get(metric)
                if direct and baseline:
                    d, b = direct["median"], baseline["median"]
                    summary["comparisons"].append(dict(workload=workload, mode=mode,
                        control=control, metric=metric, direct=d, baseline=b,
                        delta=d-b, delta_percent=100*(d-b)/b if b else None))
    write(output / "summary.json", summary)


if __name__ == "__main__":
    main()
