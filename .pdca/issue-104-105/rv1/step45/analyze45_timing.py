#!/usr/bin/env python3
"""Step 45 timing (headline) analysis over SAVED raw logs (no reruns).
Per (mode,batch): ns per completed verified batch = rep interval / calls
per rep (batch = one kernel call; rep = calls_per_rep consecutive calls,
identical boundaries start-of-first-call to return-of-last-call for both
paths). Delta = med(pinvoke) - med(il); primary uncertainty bound is the
conservative quartile difference [q1(pinv)-q3(il), q3(pinv)-q1(il)]
(steps 41/44 method); resolved iff it excludes 0. Paired adjacent-rep
deltas are reported as a secondary, drift-cancelling statistic.
Windows per rep from the same traced processes (EventPipe anchors).
Writes logs/analysis45-timing.json + logs/analysis45-timing-summary.log."""
import csv, json, math, re, statistics, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S45 = WT / ".pdca/issue-104-105/rv1/step45"
LOGS = S45 / "logs"; RUNSA = S45 / "runsA"
BATCHES = [0, 16, 256, 4096, 16384, 65536]
ITERS = {0: 1000000, 16: 250000, 256: 40000, 4096: 2000, 16384: 500, 65536: 125}
REPS = 61
MODES = ["control", "forced"]
RUNIDX = [1, 2]

def quantile(sv, q):
    n = len(sv)
    if n == 1:
        return float(sv[0])
    pos = q * (n - 1); lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi:
        return float(sv[lo])
    fr = pos - lo
    return float(sv[lo]) * (1 - fr) + float(sv[hi]) * fr

def stats(vals):
    v = sorted(vals)
    return {"n": len(v), "min": v[0], "q1": quantile(v, .25), "p50": quantile(v, .5),
            "q3": quantile(v, .75), "max": v[-1], "iqr": quantile(v, .75) - quantile(v, .25)}

def sign_of(iv):
    return 1 if iv[0] > 0 else (-1 if iv[1] < 0 else 0)

def rows_csv(path):
    with path.open() as s:
        return [r for r in csv.reader(s) if r]

def parse_run(mode, ri):
    d = RUNSA / f"{mode}-run{ri}"
    text = (d / "run.log").read_text().splitlines()
    assert text[-1].startswith("exit=0"), (d, text[-1])
    hdr = [ln for ln in text if ln.startswith("# Stopwatch.Frequency=")]
    assert hdr, d
    freq = int(hdr[0].split("Frequency=")[1].split()[0])
    i0 = next(i for i, ln in enumerate(text) if ln.startswith("path,"))
    body = []
    for ln in text[i0:]:
        if ln.startswith("# summary"):
            break
        body.append(ln)
    rows = list(csv.DictReader(body))
    summ = [ln for ln in text if ln.startswith("# summary")]
    forced_total = int(summ[0].split("forcedCalls=")[1]) if summ else None
    # windows from events+anchors
    events = rows_csv(d / "events.csv")
    markers = {int(tag): round(float(t) * 1e6) for name, t, tag in events if name == "Anchor"}
    assert set(range(32)) <= markers.keys(), (d, sorted(markers))
    bounds = [(int(lo) - markers[int(tag)] - 2, int(hi) - markers[int(tag)] + 2)
              for tag, lo, hi in rows_csv(d / "anchors.csv")]
    assert len(bounds) == 32
    elo, ehi = max(x[0] for x in bounds), min(x[1] for x in bounds)
    assert elo <= ehi, (d, elo, ehi)
    windows = []; begin = None; pairs = 0; empty = 0
    for name, t, tid in events:
        t = round(float(t) * 1e6)
        if name == "GC/SuspendEEStop":
            assert begin is None, d
            begin = t
        elif name == "GC/RestartEEStart":
            assert begin is not None and t >= begin, (d, begin)
            pairs += 1
            L, R = begin + ehi, t + elo
            w = {"L": L, "R": R, "outerL": begin + elo, "outerR": t + ehi, "inner_dur": R - L}
            if L >= R:
                empty += 1
            else:
                windows.append(w)
            begin = None
    assert begin is None, d
    return freq, rows, {"dir": d.name, "forced_total_summary": forced_total,
                        "suspend_pairs": pairs, "windows_empty_after_mapping": empty,
                        "event_offset_ns": [elo, ehi], "event_offset_width_ns": ehi - elo,
                        "windows_inner": windows}

problems = []
out = {"batches": BATCHES, "calls_per_rep": {str(k): v for k, v in ITERS.items()}, "reps_per_run": REPS}

# calibration (glue)
cal = (LOGS / "calibration45.log").read_text().splitlines()
cfreq = None; pairs = []
for ln in cal:
    if ln.startswith("# Stopwatch.Frequency="):
        cfreq = int(ln.split("Frequency=")[1].split()[0])
    elif ln.strip().isdigit():
        pairs.append(int(ln))
assert cfreq and len(pairs) == 200000, (cfreq, len(pairs))
pair_median = statistics.median(pairs) * (1e9 / cfreq)
out["calibration"] = {"stopwatch_frequency": cfreq, "pair_median_ns": pair_median, "pair_n": len(pairs)}

# verify vs python model (timing subseries storage prep)
def model_timing():
    a = [(((i + 1) * 2654435761) & 0xFFFFFFFF) ^ 0x9E3779B9 for i in range(4096)]
    a = [v & 0xFFFFFFFF for v in a]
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

model = model_timing()
out["python_model_timing"] = model
ver_ok = True
for vn in ("timing-verify-1.log", "timing-verify-2.log"):
    txt = (LOGS / vn).read_text()
    got = {}
    for ln in txt.splitlines():
        m = re.match(r"verify-(il|pinvoke),x=(\d+),a0=(\d+),amid=(\d+),alast=(\d+),fnv=(\d+)", ln)
        if m:
            got[m.group(1)] = {"x": int(m.group(2)), "a0": int(m.group(3)), "amid": int(m.group(4)),
                               "alast": int(m.group(5)), "fnv": int(m.group(6))}
    if got.get("il") != model or got.get("pinvoke") != model:
        ver_ok = False
        problems.append(f"{vn} verify != model: {got}")
out["verify_timing_matches_model"] = ver_ok

cells = {}
for mode in MODES:
    cell = {"runs": {}, "batches": {}}
    allrows = []
    for ri in RUNIDX:
        freq, rows, winfo = parse_run(mode, ri)
        if freq != cfreq:
            problems.append(f"{mode} run{ri} freq {freq} != calibration {cfreq}")
        wins = winfo.pop("windows_inner")
        tmin = min(int(r["t0"]) for r in rows); tmax = max(int(r["t1"]) for r in rows)
        # per-rep window classification
        repcls = {"overlap_inner": 0, "uncertain_outer_only": 0, "no_window": 0}
        for r in rows:
            s, e = int(r["t0"]), int(r["t1"])
            if any(s < w["R"] and e > w["L"] for w in wins):
                repcls["overlap_inner"] += 1
            elif any(s < w["outerR"] and e > w["outerL"] for w in wins):
                repcls["uncertain_outer_only"] += 1
            else:
                repcls["no_window"] += 1
        wins_in_span = [w for w in wins if tmin < w["L"] and w["R"] < tmax]
        winfo.update({"measured_span_ns": tmax - tmin, "windows_inner_in_span": len(wins_in_span),
                      "window_inner_dur_ns": stats([w["inner_dur"] for w in wins_in_span]) if wins_in_span else None,
                      "rep_classification": repcls, "rows": len(rows)})
        cell["runs"][f"run{ri}"] = winfo
        allrows.append((ri, rows))
    # allocation/GC aggregates per mode
    alloc_nz = 0; gen_nz = {0: 0, 1: 0, 2: 0}; forced_delta_sum = 0; tot = 0
    for ri, rows in allrows:
        for r in rows:
            tot += 1
            if int(r["alloc1"]) - int(r["alloc0"]) != 0:
                alloc_nz += 1
            for g in (0, 1, 2):
                if int(r[f"gc{g}after"]) - int(r[f"gc{g}before"]) != 0:
                    gen_nz[g] += 1
            forced_delta_sum += int(r["forcedAfter"]) - int(r["forcedBefore"])
    cell["allocation_observation"] = {"interval_rows": tot, "alloc_nonzero_rows": alloc_nz,
                                      "gc_delta_nonzero_rows_by_gen": gen_nz,
                                      "forced_delta_sum_over_reps": forced_delta_sum,
                                      "note": "main-thread counters around each rep interval only; not a no-GC claim"}
    for b in BATCHES:
        paths = {}
        per_run = {}
        paired_all = []
        mism = 0
        for ri, rows in allrows:
            by = {}
            for r in rows:
                if int(r["batch"]) == b:
                    by.setdefault(r["path"], {})[int(r["rep"])] = r
            vals = {}
            for p in ("il", "pinvoke"):
                vv = [ (int(r["t1"]) - int(r["t0"])) * (1e9 / cfreq) / int(r["iters"])
                       for r in by.get(p, {}).values() ]
                vals[p] = vv
                if len(vv) != REPS:
                    problems.append(f"{mode} run{ri} batch{b} {p} rows={len(vv)} != {REPS}")
            iv = [vals["pinvoke"][k]["q1"] if False else None]
            st_il, st_pi = stats(vals["il"]), stats(vals["pinvoke"])
            iv_r = [st_pi["q1"] - st_il["q3"], st_pi["q3"] - st_il["q1"]]
            per_run[f"run{ri}"] = {"il": st_il, "pinvoke": st_pi,
                                   "delta_ns_per_batch": st_pi["p50"] - st_il["p50"],
                                   "delta_interval_ns": iv_r, "sign_primary": sign_of(iv_r)}
            reps_sorted = sorted(set(by.get("il", {})) & set(by.get("pinvoke", {})))
            pr = []
            for rep in reps_sorted:
                a = (int(by["pinvoke"][rep]["t1"]) - int(by["pinvoke"][rep]["t0"])) / int(by["pinvoke"][rep]["iters"])
                c = (int(by["il"][rep]["t1"]) - int(by["il"][rep]["t0"])) / int(by["il"][rep]["iters"])
                pr.append(a - c)
                cpa = (by["il"][rep]["x"], by["il"][rep]["a0"], by["il"][rep]["amid"], by["il"][rep]["alast"])
                cpb = (by["pinvoke"][rep]["x"], by["pinvoke"][rep]["a0"], by["pinvoke"][rep]["amid"], by["pinvoke"][rep]["alast"])
                if cpa != cpb:
                    mism += 1
            paired_all.extend(pr)
            paths[f"run{ri}_paired"] = {"n": len(pr), "stats": stats(pr) if pr else None}
        pool_il = per_run["run1"]["il"]; pool_pi = per_run["run1"]["pinvoke"]
        # pooled stats recomputed from raw values
        def pool(path):
            vv = []
            for ri, rows in allrows:
                for r in rows:
                    if int(r["batch"]) == b and r["path"] == path:
                        vv.append((int(r["t1"]) - int(r["t0"])) * (1e9 / cfreq) / int(r["iters"]))
            return vv
        vil, vpi = pool("il"), pool("pinvoke")
        s_il, s_pi = stats(vil), stats(vpi)
        delta = s_pi["p50"] - s_il["p50"]
        iv = [s_pi["q1"] - s_il["q3"], s_pi["q3"] - s_il["q1"]]
        pst = stats(paired_all) if paired_all else None
        piv = [pst["q1"], pst["q3"]] if pst else None
        cell["batches"][str(b)] = {
            "calls_per_rep": ITERS[b], "reps_pool": REPS * 2,
            "completed_batches_per_path": REPS * 2 * ITERS[b],
            "il": s_il, "pinvoke": s_pi,
            "delta_ns_per_batch": delta, "delta_interval_primary_ns": iv,
            "sign_primary": sign_of(iv), "resolved_primary": sign_of(iv) != 0,
            "resolvability_limit_ns": (iv[1] - iv[0]) / 2.0,
            "paired_delta": pst, "paired_interval_ns": piv,
            "paired_sign": sign_of(piv) if piv else None,
            "per_run": per_run, "checkpoint_mismatches_il_vs_pinvoke": mism,
            "glue_pair_ns_per_batch_bound": pair_median / ITERS[b],
        }
        if mism:
            problems.append(f"{mode} batch{b} checkpoint mismatches={mism}")
    # crossover determination (primary signs, measured sizes only)
    signs = {b: cell["batches"][str(b)]["sign_primary"] for b in BATCHES}
    adj = []
    for a, bb in zip(BATCHES, BATCHES[1:]):
        if signs[a] != 0 and signs[bb] != 0 and signs[a] != signs[bb]:
            adj.append([a, bb])
    pos = [b for b in BATCHES if signs[b] > 0]
    neg = [b for b in BATCHES if signs[b] < 0]
    cell["signs_primary"] = {str(k): v for k, v in signs.items()}
    cell["crossover_adjacent_brackets"] = adj
    cell["crossover_wide"] = {"resolved_positive_sizes": pos, "resolved_negative_sizes": neg}
    cells[mode] = cell
out["cells"] = cells
out["problems"] = problems

summary = ["STEP45 TIMING ANALYSIS (DO evidence; verdict belongs to CHECK)",
           f"calibration pair median={pair_median:.6f}ns n={len(pairs)} freq={cfreq}",
           f"verify_timing_matches_model={ver_ok} model={model}"]
for mode in MODES:
    c = cells[mode]
    summary.append(f"mode={mode} alloc_obs={c['allocation_observation']}")
    for rname, rinfo in sorted(c["runs"].items()):
        summary.append(f"  {rname}: pairs={rinfo['suspend_pairs']} empty={rinfo['windows_empty_after_mapping']} "
                       f"windows_in_span={rinfo['windows_inner_in_span']} dur={rinfo['window_inner_dur_ns']} "
                       f"width={rinfo['event_offset_width_ns']}ns repcls={rinfo['rep_classification']} "
                       f"forced_summary={rinfo['forced_total_summary']}")
    for b in BATCHES:
        bc = c["batches"][str(b)]
        summary.append(f"  batch={b} calls/rep={bc['calls_per_rep']} reps_pool={bc['reps_pool']} "
                       f"completed_per_path={bc['completed_batches_per_path']} "
                       f"il_p50={bc['il']['p50']:.3f}ns IQR={bc['il']['iqr']:.3f} "
                       f"pinv_p50={bc['pinvoke']['p50']:.3f}ns IQR={bc['pinvoke']['iqr']:.3f} "
                       f"DELTA={bc['delta_ns_per_batch']:.3f}ns interval={bc['delta_interval_primary_ns']} "
                       f"sign={bc['sign_primary']} resolved={bc['resolved_primary']} limit={bc['resolvability_limit_ns']:.3f}ns "
                       f"paired_med={bc['paired_delta']['p50']:.3f}ns paired_iv={bc['paired_interval_ns']} paired_sign={bc['paired_sign']} "
                       f"per_run_delta={[round(c['batches'][str(b)]['per_run'][k]['delta_ns_per_batch'],3) for k in ('run1','run2')]} "
                       f"ckpt_mism={bc['checkpoint_mismatches_il_vs_pinvoke']} glue_bound={bc['glue_pair_ns_per_batch_bound']:.6f}ns")
    summary.append(f"  signs_primary={c['signs_primary']} adjacent_brackets={c['crossover_adjacent_brackets']} wide={c['crossover_wide']}")
summary.append(f"problems={problems}")
(LOGS / "analysis45-timing.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
(LOGS / "analysis45-timing-summary.log").write_text("\n".join(summary) + "\n")
print("\n".join(summary))
sys.exit(1 if problems else 0)
