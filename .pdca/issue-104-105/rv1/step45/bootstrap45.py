#!/usr/bin/env python3
"""Step 45 secondary sensitivity: seeded bootstrap CIs (deterministic,
seed 20261228, 20000 resamples) for pooled and paired median Delta per
(mode,batch) from SAVED timing rows. NOT the primary sign criterion
(primary = conservative quartile-difference bound, steps 41/44 precedent);
reported so CHECK can see sampling uncertainty of the medians themselves.
Writes logs/bootstrap45.log + logs/bootstrap45.json."""
import csv, json, random, statistics, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S45 = WT / ".pdca/issue-104-105/rv1/step45"
LOGS = S45 / "logs"; RUNSA = S45 / "runsA"
BATCHES = [0, 16, 256, 4096, 16384, 65536]
MODES = ["control", "forced"]
SEED = 20261228; NBOOT = 20000

def parse(mode, ri):
    text = (RUNSA / f"{mode}-run{ri}" / "run.log").read_text().splitlines()
    i0 = next(i for i, ln in enumerate(text) if ln.startswith("path,"))
    body = []
    for ln in text[i0:]:
        if ln.startswith("# summary"):
            break
        body.append(ln)
    return list(csv.DictReader(body))

rng = random.Random(SEED)
out = {"seed": SEED, "resamples": NBOOT, "cells": {}}
lines = [f"STEP45 BOOTSTRAP SENSITIVITY seed={SEED} resamples={NBOOT} (secondary; primary bound is quartile-difference)"]
for mode in MODES:
    rows = []
    for ri in (1, 2):
        rows.extend(parse(mode, ri))
    for b in BATCHES:
        il = [(int(r["t1"]) - int(r["t0"])) / int(r["iters"]) for r in rows if int(r["batch"]) == b and r["path"] == "il"]
        pi = [(int(r["t1"]) - int(r["t0"])) / int(r["iters"]) for r in rows if int(r["batch"]) == b and r["path"] == "pinvoke"]
        # paired by (run via order stability) - rows are run1 block then run2 block; rep key + occurrence index
        paired = []
        seen = {}
        by = {}
        for idx, r in enumerate(rows):
            if int(r["batch"]) != b:
                continue
            runidx = 0 if idx < 732 else 1
            by.setdefault((runidx, int(r["rep"])), {})[r["path"]] = (int(r["t1"]) - int(r["t0"])) / int(r["iters"])
        for k, v in by.items():
            if "il" in v and "pinvoke" in v:
                paired.append(v["pinvoke"] - v["il"])
        def boot_ci(getstat):
            vals = []
            for _ in range(NBOOT):
                vals.append(getstat())
            vals.sort()
            return [vals[int(0.025 * NBOOT)], vals[int(0.975 * NBOOT) - 1]]
        ci_pool = boot_ci(lambda: statistics.median(rng.choices(pi, k=len(pi))) - statistics.median(rng.choices(il, k=len(il))))
        ci_pair = boot_ci(lambda: statistics.median(rng.choices(paired, k=len(paired))))
        cell = {"pooled_delta_median": statistics.median(pi) - statistics.median(il),
                "pooled_median_diff_boot95": ci_pool,
                "paired_delta_median": statistics.median(paired),
                "paired_median_boot95": ci_pair,
                "n_il": len(il), "n_pinv": len(pi), "n_paired": len(paired)}
        out["cells"][f"{mode}-batch{b}"] = cell
        lines.append(f"{mode} batch={b}: pooled_med_delta={cell['pooled_delta_median']:.3f}ns boot95={ci_pool} "
                     f"paired_med_delta={cell['paired_delta_median']:.3f}ns boot95={ci_pair} "
                     f"n_pool={len(il)}/{len(pi)} n_paired={len(paired)}")
(LOGS / "bootstrap45.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
(LOGS / "bootstrap45.log").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0)
