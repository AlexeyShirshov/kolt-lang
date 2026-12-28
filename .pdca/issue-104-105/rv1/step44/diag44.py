#!/usr/bin/env python3
"""Diagnostic (preserved): per-rep ns/call for batch0 paths, per run."""
import csv, statistics
from pathlib import Path
S44=Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step44")
for name in ["host-timing-1.log","host-timing-2.log"]:
    lines=(S44/"logs"/name).read_text().splitlines()
    body=[ln for ln in lines if ln.startswith("path,") or ln.startswith("pinv") or ln.startswith("mempty")]
    print("==",name)
    by={}
    for r in csv.DictReader(body):
        if r["batch"]=="0":
            by.setdefault(r["path"],[]).append((int(r["rep"]),(int(r["t1"])-int(r["t0"]))/int(r["iters"])))
    for path, vals in sorted(by.items()):
        vals.sort()
        allv=[v for _,v in vals]
        print(path, "median", round(statistics.median(allv),3),
              "first10", [round(v,2) for _,v in vals[:10]],
              "min", round(min(allv),3), "max", round(max(allv),3))
