"""Measure the emitted artifacts of an existing Step 10 route run, not compilation."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess


def read_json(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compilation_run", type=Path)
    parser.add_argument("runner", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    src, runner, out = (p.resolve() for p in (args.compilation_run, args.runner, args.output))
    out.mkdir(parents=True, exist_ok=False)
    dotnet = Path(shutil.which("dotnet")).resolve()
    source_env = read_json(src / "environment.json")
    samples = read_json(src / "samples.json")
    routes = ("direct", "legacy", "roslyn")
    cases = {
        "fib": (("FibKt", "fib"), ("CompilerPerfStep10.Fib", "FibValue"), 25, 75025, 128),
        "sumSquares": (("SumSquaresKt", "sumSquares"), ("CompilerPerfStep10.SumSquares", "SumSquaresValue"),
                       1000, 332833500, 20000),
    }
    env = {k: os.environ[k] for k in ("HOME", "PATH") if k in os.environ}
    env.update(LANG="C.UTF-8", DOTNET_ROOT=str(dotnet.parent), DOTNET_TieredCompilation="0")
    runtimeconfig = runner.with_suffix(".runtimeconfig.json")
    fixed = {str(p): sha(p) for p in (Path(__file__), runner, runtimeconfig, runner.with_suffix(".deps.json"), dotnet)}
    (out / "environment.json").write_text(json.dumps(dict(
        argv=os.sys.argv, cwd=os.getcwd(), env=env, uname=tuple(os.uname()),
        affinity=sorted(os.sched_getaffinity(0)), fixed=fixed,
        cpu=next(x for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),
        compiler_samples=dict(path=str(src / "samples.json"), sha256=sha(src / "samples.json")),
        compilation_environment=dict(path=str(src / "environment.json"), sha256=sha(src / "environment.json")),
        runtimeconfig=read_json(runtimeconfig)), indent=2))
    selected = {}
    for workload in cases:
        for route in routes:
            matches = [r for r in samples if r["workload"] == workload and r["route"] == route
                       and r["mode"] == "cold" and r["iteration"] == 0 and r["tag"].endswith("-00")]
            require(len(matches) == 1, f"expected one representative PE for {workload}/{route}")
            row = matches[0]
            bindings = []
            for name in row["receipts"]:
                path = src / (name + ".receipt.json")
                receipt = read_json(path)
                require(receipt["exit"] == 0, f"nonzero preparation: {path}")
                spec = Path(receipt["spec"])
                args0 = read_json(spec)["Stages"][0]["Args"]
                if "--compile-refs" in args0:
                    refs = args0[args0.index("--compile-refs") + 1].split(";")
                    require(refs == source_env["ordered_refs"], f"reference mismatch: {spec}")
                bindings.append(dict(receipt=str(path), sha256=sha(path), spec=str(spec), spec_sha256=sha(spec)))
            selected[workload, route] = (row["output"], bindings)
    summary = {}
    with (out / "runs.jsonl").open("x") as ledger:
        for workload, (kolt, cs, value, expected, calls) in cases.items():
            for round_no in range(12):
                for route in routes[round_no % 3:] + routes[:round_no % 3]:
                    artifact, producers = selected[workload, route]
                    pe = Path(artifact["path"])
                    require(sha(pe) == artifact["sha256"] and pe.stat().st_size == artifact["bytes"],
                            f"PE identity changed: {pe}")
                    typ, method = cs if route == "roslyn" else kolt
                    warmup = 32 if workload == "fib" else 2000
                    argv = [str(dotnet), str(runner), "--dll", str(pe), "--type", typ, "--method", method,
                            "--input", str(value), "--warmup-calls", str(warmup), "--calls", str(calls)]
                    log = out / f"{workload}-{round_no:02}-{route}.log"
                    start = datetime.now(timezone.utc).isoformat()
                    load = os.getloadavg()
                    with log.open("x") as f:
                        rc = subprocess.run(argv, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
                        f.flush()
                        os.fsync(f.fileno())
                    end = datetime.now(timezone.utc).isoformat()
                    fields = dict(re.findall(r"(\w+)=([^\s]+)", log.read_text()))
                    required = dict(input=value, result_each=expected, warmup_calls=warmup,
                                    warmup_checksum=expected*warmup, calls=calls, checksum=expected*calls)
                    valid = rc == 0 and all(fields.get(k) == str(v) for k, v in required.items())
                    record = dict(workload=workload, route=route, round=round_no, measured=round_no != 0,
                                  argv=argv, start=start, end=end, load=load, exit=rc, valid=valid,
                                  log=str(log), log_sha256=sha(log), fields=fields, expected=required,
                                  artifact=artifact, producers=producers, pe_after=sha(pe))
                    ledger.write(json.dumps(record) + "\n")
                    ledger.flush()
                    os.fsync(ledger.fileno())
                    require(valid and record["pe_after"] == artifact["sha256"], f"invalid execution: {log}")
                    if round_no:
                        elapsed = 1000 * int(fields["elapsed_ticks"]) / int(fields["stopwatch_frequency"])
                        alloc = int(fields["alloc_bytes"])
                        require(elapsed > 0 and alloc >= 0, f"invalid measurement: {log}")
                        summary.setdefault(workload + "/" + route, []).append((elapsed, alloc))
    require(len({r["fields"]["runtime_version"] for r in map(json.loads, (out / "runs.jsonl").read_text().splitlines())}) == 1,
            "runtime version drift")
    require(all(sha(Path(p)) == h for p, h in fixed.items()), "host identity changed")
    result = {key: dict(n=len(rows), ms=[min(t), statistics.median(t), max(t)],
                        bytes=[min(a), statistics.median(a), max(a)])
              for key, rows in summary.items() for t, a in [zip(*rows)]}
    require(len(result) == 6 and all(x["n"] == 11 for x in result.values()), "incomplete runtime matrix")
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print("72 completed checksum-verified runs: 66 measured, 6 discarded process warmups")


if __name__ == "__main__":
    main()
