#!/usr/bin/env python3
"""Step 44 analysis over SAVED raw timing logs (no reruns).
Algebra per batch (all terms ns per completed call, batch-timed over iters
calls per rep; timestamps are a pair per rep and cancel within each clock):
  kernel_term   = med(nativebatch) - med(nativeempty)     [same kernel.o,
                     direct call, no transition; empty same-TU-boundary call]
  gc_component  = med(pinvoke) - med(pinvsupp)             [diagnostic only]
  stub_component= med(pinvsupp) - med(mempty) - kernel_term
  headline      = med(pinvoke) - med(mempty) - kernel_term [ordinary
                     round-trip addition over a noinline managed call of
                     identical signature; stub/pinning/GC-transition lumped]
Intervals: conservative quartile differences [q1(A)-q3(B), q3(A)-q1(B)]
composed termwise; resolved iff headline interval excludes 0.
Writes logs/analysis44.json + logs/analysis44-summary.log; exit 0 iff
parsing/dominators/checkpoint invariants hold (verdict belongs to CHECK)."""
import csv, json, math, statistics, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S44 = WT / ".pdca/issue-104-105/rv1/step44"
LOGS = S44 / "logs"
BATCHES = [0, 16, 256]
ITERS = {0: 200000, 16: 50000, 256: 8000}
REPS = 61
RUNS_M = ["host-timing-1.log", "host-timing-2.log"]
RUNS_N = ["control-timing-1.log", "control-timing-2.log"]

def quantile(sorted_v, q):
    # linear interpolation, same definition used by verify44.py
    n = len(sorted_v)
    if n == 1:
        return float(sorted_v[0])
    pos = q * (n - 1)
    lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi:
        return float(sorted_v[lo])
    frac = pos - lo
    return float(sorted_v[lo]) * (1 - frac) + float(sorted_v[hi]) * frac

def stats(vals):
    v = sorted(vals)
    return {"n": len(v), "min": v[0], "q1": quantile(v, 0.25), "p50": quantile(v, 0.5),
            "q3": quantile(v, 0.75), "max": v[-1], "iqr": quantile(v, 0.75) - quantile(v, 0.25)}

def diff_interval(a, b):
    return [a["q1"] - b["q3"], a["q3"] - b["q1"]]

def parse_managed(name):
    p = LOGS / name
    lines = p.read_text().splitlines()
    hdr = [ln for ln in lines if ln.startswith("# Stopwatch.Frequency=")]
    assert hdr, name
    freq = int(hdr[0].split("Frequency=")[1].split()[0])
    body = [ln for ln in lines if ln and not ln.startswith("#") and not ln.startswith("argv=") \
            and not ln.startswith("cwd=") and not ln.startswith("utc_") and not ln.startswith("env_") \
            and not ln.startswith("exit=") and ln != "---"]
    assert body and body[0].startswith("path,"), body[:1]
    rows = []
    for r in csv.DictReader(body):
       rows.append(r)
    return freq, rows

def parse_native(name):
    p = LOGS / name
    lines = p.read_text().splitlines()
    body = [ln for ln in lines if ln and not ln.startswith("argv=") and not ln.startswith("cwd=")
            and not ln.startswith("utc_") and not ln.startswith("env_") and not ln.startswith("exit=")
            and ln != "---"]
    assert body and body[0].startswith("path,"), body[:1]
    return list(csv.DictReader(body))

def ns_managed(row, freq):
    return (int(row["t1"]) - int(row["t0"])) * (1e9 / freq) / int(row["iters"])

def ns_native(row):
    dsec = int(row["t1sec"]) - int(row["t0sec"])
    dnsec = int(row["t1nsec"]) - int(row["t0nsec"])
    return (dsec * 1_000_000_000 + dnsec) / int(row["iters"])

def model_verify():
    a = [(((i + 1) * 2654435761) & 0xFFFFFFFF) ^ 0x9E3779B9 for i in range(4096)]
    a = [(v & 0xFFFFFFFF) for v in a]
    x = 0x12345678
    for b in BATCHES:
        for _ in range(17):
            for i in range(b):
                j = i & 4095
                x = (((x ^ a[j]) * 1664525) + 1013904223) & 0xFFFFFFFF
                a[j] = x
    h = 1469598103934665603
    for v in a:
        h = ((h ^ v) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return {"x": x, "a0": a[0], "amid": a[2048], "alast": a[4095], "fnv": h}

def read_kv_line(text, prefix):
    for ln in text.splitlines():
        if ln.startswith(prefix):
            return {k: int(v) for k, v in (p.split("=") for p in ln[len(prefix):].split(",") if "=" in p)}
    return None

out = {"batches": BATCHES, "iters_per_rep": ITERS, "reps_per_run": REPS,
       "runs_managed": RUNS_M, "runs_native": RUNS_N}
problems = []

# --- calibration (measurement glue) ---
freq = None; managed_pairs = []
cal = (LOGS / "host-calibration-v2.log").read_text()
for ln in cal.splitlines():
    if ln.startswith("# Stopwatch.Frequency="):
        freq = int(ln.split("Frequency=")[1].split()[0])
    elif ln.strip().isdigit():
        managed_pairs.append(int(ln))
assert freq and len(managed_pairs) == 200000, (freq, len(managed_pairs))
managed_pair_ns = statistics.median(managed_pairs) * (1e9 / freq)
native_pairs = []
ncal = (LOGS / "control-calibration-v2.log").read_text()
for ln in ncal.splitlines():
    s = ln.strip()
    if s.lstrip("-").isdigit():
       native_pairs.append(int(s))
assert len(native_pairs) == 200000, len(native_pairs)
native_pair_ns = float(statistics.median(native_pairs))
out["calibration"] = {"stopwatch_frequency": freq, "managed_pair_median_ns": managed_pair_ns,
                      "managed_pair_n": len(managed_pairs),
                      "native_clock_pair_median_ns": native_pair_ns,
                      "native_pair_n": len(native_pairs)}

# --- verify equality vs python model ---
model = model_verify()
out["python_model"] = model
hv = (LOGS / "host-verify.log").read_text()
cv = (LOGS / "control-verify.log").read_text()
out["host_verify"] = {"pinvoke": read_kv_line(hv, "verify-pinvoke,") if "verify-pinvoke," in hv else None,
                      "pinvokeys": read_kv_line(hv, "verify-pinvokeys,"),
                      "managedempty_x": int(hv.split("verify-managedempty,x=")[1].splitlines()[0]) if "verify-managedempty,x=" in hv else None}
out["control_verify"] = {"nativebatch": read_kv_line(cv, "verify,"),
                         "nativeempty_x": int(cv.split("verify-empty,x=")[1].splitlines()[0]) if "verify-empty,x=" in cv else None}
for key in ("pinvoke", "pinvokeys"):
    if out["host_verify"][key] != model:
        problems.append(f"host {key} != model")
if out["control_verify"]["nativebatch"] != model:
    problems.append("control != model")
if out["host_verify"]["managedempty_x"] != 0x12345678 or out["control_verify"]["nativeempty_x"] != 0x12345678:
    problems.append("empty x changed")

# --- timing rows ---
managed = {}   # (run_idx, path, batch) -> rows
native = {}
for ri, name in enumerate(RUNS_M):
    f1, rows = parse_managed(name)
    assert f1 == freq
    for r in rows:
        managed.setdefault((ri, r["path"], int(r["batch"])), []).append(r)
for ri, name in enumerate(RUNS_N):
    for r in parse_native(name):
        native.setdefault((ri, r["path"], int(r["batch"])), []).append(r)

def collect(kind, path, batch, run_idx=None):
    src = managed if kind == "m" else native
    vals = []; rows = []
    idxs = [run_idx] if run_idx is not None else [0, 1]
    for ri in idxs:
        rr = src.get((ri, path, batch), [])
        rows.extend(rr)
        for r in rr:
            vals.append(ns_managed(r, freq) if kind == "m" else ns_native(r))
    return vals, rows

def checkpoint(row):
    return (int(row["x"]), int(row["a0"]), int(row["amid"]), int(row["alast"]))

cells = {}
for b in BATCHES:
    paths = {}
    for label, kind, path in [("pinvoke", "m", "pinvoke"), ("pinvsupp", "m", "pinvsupp"),
                              ("mempty", "m", "mempty"), ("nativebatch", "n", "nativebatch"),
                              ("nativeempty", "n", "nativeempty")]:
        vals, rows = collect(kind, path, b)
        paths[label] = {"stats": stats(vals), "rows": len(rows),
                        "iters_values": sorted({int(r["iters"]) for r in rows})}
        if len(rows) != REPS * 2 or paths[label]["iters_values"] != [ITERS[b]]:
            problems.append(f"{label} batch{b} rows/iters {len(rows)} {paths[label]['iters_values']}")
    P = {k: v["stats"] for k, v in paths.items()}
    kernel = P["nativebatch"]["p50"] - P["nativeempty"]["p50"]
    kernel_iv = diff_interval(P["nativebatch"], P["nativeempty"])
    gc_comp = P["pinvoke"]["p50"] - P["pinvsupp"]["p50"]
    gc_iv = diff_interval(P["pinvoke"], P["pinvsupp"])
    stub = P["pinvsupp"]["p50"] - P["mempty"]["p50"] - kernel
    stub_iv = [(P["pinvsupp"]["q1"] - P["mempty"]["q3"]) - kernel_iv[1],
               (P["pinvsupp"]["q3"] - P["mempty"]["q1"]) - kernel_iv[0]]
    headline = P["pinvoke"]["p50"] - P["mempty"]["p50"] - kernel
    headline_iv = [(P["pinvoke"]["q1"] - P["mempty"]["q3"]) - kernel_iv[1],
                   (P["pinvoke"]["q3"] - P["mempty"]["q1"]) - kernel_iv[0]]
    resolved = headline_iv[0] > 0 or headline_iv[1] < 0
    # per-run-pair headline point estimates (managed run k with native run k)
    per_run = []
    for ri in (0, 1):
        def med(kind, path):
            vals, _ = collect(kind, path, b, run_idx=ri)
            return statistics.median(vals)
        kterm = med("n", "nativebatch") - med("n", "nativeempty")
        per_run.append(med("m", "pinvoke") - med("m", "mempty") - kterm)
    crossings_pinv = sum(int(r["iters"]) for r in collect("m", "pinvoke", b)[1])
    cells[str(b)] = {
        "paths": paths, "kernel_term_ns": kernel, "kernel_interval_ns": kernel_iv,
        "gc_transition_component_diagnostic_ns": gc_comp, "gc_component_interval_ns": gc_iv,
        "stub_pinning_component_ns": stub, "stub_interval_ns": stub_iv,
        "headline_transition_ns_per_call": headline, "headline_interval_ns": headline_iv,
        "headline_resolved": resolved,
        "resolvability_limit_ns": (headline_iv[1] - headline_iv[0]) / 2.0,
        "per_run_headline_ns": per_run,
        "pinvoke_boundary_crossings_total": crossings_pinv,
        "glue_bound_ns_per_call": {"managed_pair_over_iters": managed_pair_ns / ITERS[b],
                                   "native_pair_over_iters": native_pair_ns / ITERS[b]},
    }
out["cells"] = cells

# checkpoint trajectory mismatch counts (recomputed from raw rows)
mism = {"pinv_vs_supp": 0, "pinv_vs_nativebatch_run0": 0, "pinv_vs_nativebatch_run1": 0}
def by_rep(src, path, batch, ri):
    d = {}
    for r in src.get((ri, path, batch), []):
        d[int(r["rep"])] = checkpoint(r)
    return d
for b in BATCHES:
    pm = by_rep(managed, "pinvoke", b, 0); ps = by_rep(managed, "pinvsupp", b, 0)
    pm2 = by_rep(managed, "pinvoke", b, 1); ps2 = by_rep(managed, "pinvsupp", b, 1)
    for rep in range(REPS):
        if pm.get(rep) != ps.get(rep) or pm2.get(rep) != ps2.get(rep):
            mism["pinv_vs_supp"] += 1
        for ri, pmr in ((0, pm), (1, pm2)):
            nb = by_rep(native, "nativebatch", b, ri)
            if pmr.get(rep) != nb.get(rep):
                mism[f"pinv_vs_nativebatch_run{ri}"] += 1
out["checkpoint_mismatches"] = mism
if any(mism.values()):
    problems.append(f"checkpoint mismatches {mism}")

# empty-path x constancy (both empty controls return x unchanged by construction;
# observed trajectory must stay at the reset seed after the discarded warmup)
empty_x_bad = 0
for b in BATCHES:
    for _, rows in [((k), v) for k, v in managed.items() if k[1] == "mempty" and k[2] == b]:
        empty_x_bad += sum(1 for r in rows if int(r["x"]) != 0x12345678)
    for (ri, path, bb), rows in native.items():
        if path == "nativeempty" and bb == b:
            empty_x_bad += sum(1 for r in rows if int(r["x"]) != 0x12345678)
out["empty_x_nonseed_rows"] = empty_x_bad
if empty_x_bad:
    problems.append(f"empty x non-seed rows {empty_x_bad}")

# allocation / ordinary GC activity over measured intervals (current thread)
alloc_nonzero = 0; gc_delta_rows = {0: 0, 1: 0, 2: 0}; managed_interval_rows = 0
for (ri, path, b), rows in managed.items():
    for r in rows:
        managed_interval_rows += 1
        if int(r["alloc1"]) - int(r["alloc0"]) != 0:
            alloc_nonzero += 1
        for g in (0, 1, 2):
            if int(r[f"gc{g}after"]) - int(r[f"gc{g}before"]) != 0:
                gc_delta_rows[g] += 1
out["allocation"] = {"managed_interval_rows": managed_interval_rows,
                     "alloc_nonzero_rows": alloc_nonzero,
                     "gc_delta_nonzero_rows_by_gen": gc_delta_rows,
                     "note": "current-thread counters only; native allocations are seen by IR/object inspection, not by this counter"}
out["problems"] = problems

summary = []
summary.append("STEP44 ANALYSIS (DO evidence; verdict belongs to CHECK)")
summary.append(f"calibration managed pair median={managed_pair_ns:.6f}ns n={len(managed_pairs)} freq={freq}; "
               f"native clock pair median={native_pair_ns:.3f}ns n={len(native_pairs)}")
summary.append(f"python_model={model} host_match={out['host_verify']['pinvoke']==model and out['host_verify']['pinvokeys']==model} "
               f"control_match={out['control_verify']['nativebatch']==model} empty_x_ok={out['host_verify']['managedempty_x']==0x12345678 and out['control_verify']['nativeempty_x']==0x12345678}")
for b in BATCHES:
    c = cells[str(b)]
    P = c["paths"]
    def m(label):
        s = P[label]["stats"]
        return f"{s['p50']:.3f}(IQR{s['iqr']:.3f},n={s['n']})"
    summary.append(
        f"batch={b} calls_per_rep={ITERS[b]} reps_per_run={REPS} runs=2 "
        f"pinv={m('pinvoke')} pinvsupp={m('pinvsupp')} mempty={m('mempty')} "
        f"natbatch={m('nativebatch')} natempty={m('nativeempty')} "
        f"kernel_term={c['kernel_term_ns']:.3f}ns {c['kernel_interval_ns']} "
        f"gc_component_diag={c['gc_transition_component_diagnostic_ns']:.3f}ns {c['gc_component_interval_ns']} "
        f"stub_component={c['stub_pinning_component_ns']:.3f}ns {c['stub_interval_ns']} "
        f"HEADLINE_transition={c['headline_transition_ns_per_call']:.3f}ns interval={c['headline_interval_ns']} "
        f"resolved={c['headline_resolved']} resolvability_limit={(c['headline_interval_ns'][1]-c['headline_interval_ns'][0])/2:.3f}ns "
        f"per_run={[round(v,3) for v in c['per_run_headline_ns']]} "
        f"pinvoke_crossings_total={c['pinvoke_boundary_crossings_total']} "
        f"glue_per_call_managed={c['glue_bound_ns_per_call']['managed_pair_over_iters']:.6f}ns "
        f"glue_per_call_native={c['glue_bound_ns_per_call']['native_pair_over_iters']:.6f}ns")
summary.append(f"checkpoint_mismatches={mism} empty_x_nonseed_rows={empty_x_bad}")
summary.append(f"allocation={out['allocation']}")
summary.append(f"problems={problems}")
(LOGS / "analysis44.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
(LOGS / "analysis44-summary.log").write_text("\n".join(summary) + "\n")
print("\n".join(summary))
sys.exit(1 if problems else 0)
