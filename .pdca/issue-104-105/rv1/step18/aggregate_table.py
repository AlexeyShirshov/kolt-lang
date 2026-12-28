#!/usr/bin/env python3
"""Aggregate medians from run logs header stats (read-only)."""
import os, re
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step18"
for rid in ("001","002","003"):
    txt=open(f"{STEP}/logs/run-step18-run-{rid}.log").read()
    hdr=re.findall(r"^  (entry_ns|resume_ns|pair_ns) n=(\d+) min=(-?\d+) p10=([-\d.]+) median=([-\d.]+) p90=([-\d.]+) p99=([-\d.]+) max=(-?\d+) mean=([-\d.]+) stdev=([-\d.]+)", txt, re.M)
    cells=re.findall(r"^cell variant=(\w+) mode=(\w+) target=(\w+)", txt, re.M)
    print(f"run-{rid} cells={len(cells)} hdr_metric_rows={len(hdr)}")
    for i,(vn,mode,t) in enumerate(cells):
        e=hdr[i*3]; r=hdr[i*3+1]; p=hdr[i*3+2]
        print(f"  {vn} {mode:8s} {t:5s} entry_med={e[4]} resume_med={r[4]} pair_med={p[4]} pair_p10={p[3]} pair_p90={p[5]} pair_mean={p[8]} entry_mean={e[8]} resume_mean={r[8]}")
cal=[]
for rid in ("001","002","003"):
    txt=open(f"{STEP}/logs/run-step18-run-{rid}.log").read()
    cal+=re.findall(r"calib=\{[^}]*'median_ns': '(\d+)'", txt)
print("calib medians:", sorted(set(cal)), "count", len(cal))
# value quantum: collect distinct entry_ns values in run-001 measured
txt=open(f"{STEP}/logs/run-step18-run-001.log").read()
vals=sorted(set(int(x) for x in re.findall(r"entry_ns=(\d+)", txt)))
print("distinct entry_ns run001 (incl warmup):", vals[:40], "... total", len(vals))
