#!/usr/bin/env python3
"""Step 45 classification analysis over SAVED traced runs (no reruns).
Per traced run (step42 machinery): GC/SuspendEEStop->GC/RestartEEStart
pairs mapped onto the managed Stopwatch timeline via 32 anchors; inner
window [begin+ehi, restart+elo], outer [begin+elo, restart+ehi]. Native
progress marks use clock-calibration intervals [ts+clo, ts+chi]; managed
marks are exact timestamps. Per-batch classification by batch interval
[start,end] (managed stamps around the single call):
  overlap   - interval intersects some nonempty inner window
  uncertain - no inner intersection, but intersects some outer window
  no_overlap- intersects no outer window
Progress: stamps strictly inside inner windows counted per batch/window.
Writes logs/analysis45-classify.json + logs/analysis45-classify-summary.log."""
import bisect, csv, json, math, re, struct, sys
from pathlib import Path
from collections import defaultdict

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S45 = WT / ".pdca/issue-104-105/rv1/step45"
LOGS = S45 / "logs"; RUNSB = S45 / "runsB"
SIZES = [0, 16, 256, 4096, 16384, 65536]
COUNTS = {0: 1000000, 16: 1000000, 256: 500000, 4096: 60000, 16384: 15000, 65536: 4000}

def rows(path):
    with path.open() as s:
        return [r for r in csv.reader(s) if r]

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
    if not vals:
        return None
    v = sorted(vals)
    return {"n": len(v), "min": v[0], "q1": quantile(v, .25), "p50": quantile(v, .5),
            "q3": quantile(v, .75), "max": v[-1], "iqr": quantile(v, .75) - quantile(v, .25)}

def sign_of(iv):
    if iv is None:
        return None
    return 1 if iv[0] > 0 else (-1 if iv[1] < 0 else 0)

def summarize(d):
    m = re.match(r"r(\d+)-(\d+)-(control|forced)-(managed|native)$", d.name)
    assert m, d.name
    rep, n, mode, impl = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
    count = COUNTS[n]; stride = n // 256 + 1
    events = rows(d / "events.csv")
    markers = {int(tag): round(float(t) * 1e6) for name, t, tag in events if name == "Anchor"}
    assert set(range(32)) <= markers.keys(), (d, sorted(markers))
    bounds = [(int(lo) - markers[int(tag)] - 2, int(hi) - markers[int(tag)] + 2)
              for tag, lo, hi in rows(d / "anchors.csv")]
    assert len(bounds) == 32
    elo, ehi = max(x[0] for x in bounds), min(x[1] for x in bounds)
    assert elo <= ehi, (d, elo, ehi)
    brackets = [(int(lo) - int(c), int(hi) - int(c)) for phase, lo, c, hi in rows(d / "clocks.csv")]
    assert len(brackets) == 128, (d, len(brackets))
    clo, chi = max(x[0] for x in brackets), min(x[1] for x in brackets)
    assert clo <= chi, (d, clo, chi)
    log = (d / "run.log").read_text()
    assert "\nexit=0 " in log or log.rstrip().endswith("exit=0"), d
    mm = re.search(r"x=(\d+); buffer=(\d+); allocated=(\d+); gen0=(\d+)->(\d+); gen1=(\d+)->(\d+); gen2=(\d+)->(\d+); forcedCalls=(\d+)", log)
    assert mm, d
    x, buf, alloc, g0b, g0a, g1b, g1a, g2b, g2a, fcalls = [int(v) for v in mm.groups()]
    raw = (d / "points.bin").read_bytes()
    batches = list(struct.iter_unpack("<" + "q" * (stride + 2), raw))
    assert len(batches) == count, (d, len(batches), count)
    starts = [b[0] for b in batches]; ends = [b[1] for b in batches]
    durs = [e - s for s, e in zip(starts, ends)]
    marks = []
    for start, end, *stamps in batches:
        assert len(stamps) == stride
        assert all(stamps[i] <= stamps[i + 1] for i in range(len(stamps) - 1)), d
        if impl == "native":
            marks.append([(ts + clo, ts + chi) for ts in stamps])
        else:
            marks.append([(ts, ts) for ts in stamps])
    # windows
    pairs = []
    begin = None; npairs = 0; nempty = 0
    for name, t, tid in events:
        t = round(float(t) * 1e6)
        if name == "GC/SuspendEEStop":
            assert begin is None, d
            begin = t
        elif name == "GC/RestartEEStart":
            assert begin is not None and t >= begin, (d, begin)
            npairs += 1
            L, R = begin + ehi, t + elo
            w = {"L": L, "R": R, "outerL": begin + elo, "outerR": t + ehi,
                 "inner_dur": R - L, "outer_dur": (t + ehi) - (begin + elo), "probes_inside": 0}
            if L >= R:
                nempty += 1
            pairs.append(w)
            begin = None
    assert begin is None, d
    t0, t1 = starts[0], ends[-1]
    inner = [w for w in pairs if w["inner_dur"] > 0]
    cls = [0] * count  # 0 no_overlap, 1 overlap, 2 uncertain
    stamps_in = [0] * count
    windows_with_progress = 0
    probes_total = 0
    # inner windows: classify overlapping batches + count strictly-inside stamps
    for w in inner:
        L, R = w["L"], w["R"]
        i0 = bisect.bisect_right(ends, L)
        probes = 0
        for bi in range(i0, count):
            if starts[bi] >= R:
                break
            if starts[bi] < R and ends[bi] > L:
                cls[bi] = 1
                c = sum(1 for lo, hi in marks[bi] if L < lo and hi < R)
                stamps_in[bi] += c
                probes += c
        w["probes_inside"] = probes
        if t0 < L and R < t1:
            probes_total += probes
            if probes > 0:
                windows_with_progress += 1
    # outer windows: uncertain where not already overlap
    for w in pairs:
        oL, oR = w["outerL"], w["outerR"]
        i0 = bisect.bisect_right(ends, oL)
        for bi in range(i0, count):
            if starts[bi] >= oR:
                break
            if cls[bi] == 0 and starts[bi] < oR and ends[bi] > oL:
                cls[bi] = 2
    counts = {"no_overlap": cls.count(0), "overlap": cls.count(1), "uncertain": cls.count(2)}
    dur_by = {0: [], 1: [], 2: []}
    for bi, c in enumerate(cls):
        dur_by[c].append(durs[bi])
    confirmed_in = [w for w in inner if t0 < w["L"] and w["R"] < t1]
    gaps = []
    for mk in marks:
        pts = [(lo + hi) // 2 for lo, hi in mk]
        gaps += [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
    return {
        "run": d.name, "rep": rep, "n": n, "mode": mode, "impl": impl,
        "x": x, "buffer": buf, "allocated_main_thread": alloc,
        "gen_deltas": [g0a - g0b, g1a - g1b, g2a - g2b], "forced_calls": fcalls,
        "event_offset_ns": [elo, ehi], "event_offset_width_ns": ehi - elo,
        "native_clock_offset_ns": [clo, chi], "native_clock_width_ns": chi - clo,
        "suspend_pairs_total": npairs, "windows_empty_after_mapping": nempty,
        "confirmed_windows_in_measured": len(confirmed_in),
        "windows_with_progress_in_measured": windows_with_progress,
        "probes_in_inner_windows": probes_total,
        "window_inner_dur_ns": stats([w["inner_dur"] for w in confirmed_in]),
        "window_outer_dur_ns": stats([w["outer_dur"] for w in confirmed_in]),
        "batch_classes": counts,
        "batch_duration_ns_by_class": {"no_overlap": stats(dur_by[0]), "overlap": stats(dur_by[1]), "uncertain": stats(dur_by[2])},
        "batches_with_stamp_strictly_inside": sum(1 for c in stamps_in if c > 0),
        "probe_gap_ns": stats(gaps),
        "measured_span_ns": t1 - t0,
        "median_batch_ns_overall": stats(durs)["p50"],
        "_dur_by_class": dur_by,
        "_windows": [{"L": w["L"], "R": w["R"], "inner_dur_ns": w["inner_dur"], "probes_inside": w["probes_inside"]} for w in confirmed_in],
    }

def model_verify_classify():
    out = {}
    for n in SIZES:
        a = [(j + 17) & 0xFFFFFFFF for j in range(4096)]
        x = 1
        for _ in range(3):
            for i in range(n):
                j = i & 4095
                x = ((x ^ a[j]) * 1664525 + 1013904223) & 0xFFFFFFFF
                a[j] = x
        h = 0
        for v in a:
            h = (h * 31 + v) & 0xFFFFFFFFFFFFFFFF
        out[str(n)] = {"x": x, "buffer": h}
    return out

def stampcost_parse():
    res = {}
    for n in SIZES[1:]:
        by = defaultdict(list); blocks = None
        for i in (1, 2, 3):
            lines = (LOGS / f"stampcost-{n}-{i}.log").read_text().splitlines()
            for ln in lines:
                if ln.startswith("# stampcost"):
                    parts = dict(p.split("=") for p in ln.split()[1:] if "=" in p)
                    blocks = int(parts["blockBatches"])
                pp = ln.split(",")
                if len(pp) == 7 and pp[0] in ("managed", "native"):
                    impl, stamped, rep, t0, t1, x, buf = pp
                    by[(impl, int(stamped))].append((int(t1) - int(t0)) / blocks)
        cell = {}
        for impl in ("managed", "native"):
            s = stats(by[(impl, 1)]); u = stats(by[(impl, 0)])
            cell[impl] = {
                "blocks_per_variant": s["n"] if s else 0,
                "stamped_ns_per_batch": s, "unstamped_ns_per_batch": u,
                "delta_ns_per_batch": round(s["p50"] - u["p50"], 3) if s and u else None,
                "delta_ns_per_iter": round((s["p50"] - u["p50"]) / n, 6) if s and u else None,
                "ratio_stamped_over_unstamped": round(s["p50"] / u["p50"], 6) if s and u and u["p50"] else None,
            }
        res[str(n)] = {"block_batches": blocks, "iters_per_block": blocks * n if blocks else None, "cells": cell}
    return res

def main():
    run_rows = []
    for d in sorted(RUNSB.iterdir()):
        if d.is_dir():
            run_rows.append(summarize(d))
    problems = []
    expected = 6 * 2 * 3 + 6 * 2 * 2
    if len(run_rows) != expected:
        problems.append(f"run count {len(run_rows)} != {expected}")
    # determinism: same (n,count) -> same final x/buffer across impl/mode/reps
    by_n = defaultdict(set)
    for r in run_rows:
        by_n[r["n"]].add((r["x"], r["buffer"]))
    det_ok = all(len(v) == 1 for v in by_n.values())
    if not det_ok:
        problems.append(f"final x/buffer not unique per n: {dict(by_n)}")
    # verify-mode vs python model
    model = model_verify_classify()
    ver_ok = True
    for vn in ("classify-verify-1.log", "classify-verify-2.log"):
        txt = (LOGS / vn).read_text()
        seen = 0
        for ln in txt.splitlines():
            m = re.match(r"verify,(managed|native|native-unstamped),n=(\d+),x=(\d+),buffer=(\d+),marks=(\d+),expectedMarksPerCall=(\d+)", ln)
            if m:
                seen += 1
                name, n, x, buf, marks, expm = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6))
                if model[str(n)]["x"] != x or model[str(n)]["buffer"] != buf:
                    ver_ok = False; problems.append(f"{vn} {ln} != model {model[str(n)]}")
                if name != "native-unstamped" and marks != expm:
                    ver_ok = False; problems.append(f"{vn} {ln} marks != expected")
                if expm != n // 256 + 1:
                    ver_ok = False; problems.append(f"{vn} {ln} expected stride mismatch")
        if seen != 18:
            ver_ok = False; problems.append(f"{vn} verify lines {seen} != 18")
    cells = {}
    for n in SIZES:
        for mode in ("control", "forced"):
            for impl in ("managed", "native"):
                rs = [r for r in run_rows if r["n"] == n and r["mode"] == mode and r["impl"] == impl]
                pooled = {0: [], 1: [], 2: []}
                for r in rs:
                    for c in (0, 1, 2):
                        pooled[c].extend(r["_dur_by_class"][c])
                cells[f"{n}-{mode}-{impl}"] = {
                    "runs": len(rs),
                    "suspend_pairs_total": sum(r["suspend_pairs_total"] for r in rs),
                    "windows_empty_after_mapping": sum(r["windows_empty_after_mapping"] for r in rs),
                    "confirmed_windows_in_measured": sum(r["confirmed_windows_in_measured"] for r in rs),
                    "windows_with_progress_in_measured": sum(r["windows_with_progress_in_measured"] for r in rs),
                    "probes_in_inner_windows": sum(r["probes_in_inner_windows"] for r in rs),
                    "batches_with_stamp_strictly_inside": sum(r["batches_with_stamp_strictly_inside"] for r in rs),
                    "batch_classes_pooled": {k: sum(r["batch_classes"][k] for r in rs) for k in ("no_overlap", "overlap", "uncertain")},
                    "batch_duration_ns_by_class": {"no_overlap": stats(pooled[0]), "overlap": stats(pooled[1]), "uncertain": stats(pooled[2])},
                    "window_inner_dur_ns": stats([w["inner_dur_ns"] for r in rs for w in r["_windows"]]),
                    "event_offset_width_ns_max": max(r["event_offset_width_ns"] for r in rs),
                    "native_clock_width_ns_max": max(r["native_clock_width_ns"] for r in rs),
                    "gen_deltas_per_run": [r["gen_deltas"] for r in rs],
                    "forced_calls_per_run": [r["forced_calls"] for r in rs],
                    "allocated_main_thread_per_run": [r["allocated_main_thread"] for r in rs],
                    "checksum_x_buffer": sorted({(r["x"], r["buffer"]) for r in rs}),
                }
    deltas = {}
    for n in SIZES:
        for mode in ("control", "forced"):
            for clsname, cidx in (("no_overlap", 0), ("overlap", 1), ("uncertain", 2)):
                mg = cells[f"{n}-{mode}-managed"]["batch_duration_ns_by_class"][clsname]
                nt = cells[f"{n}-{mode}-native"]["batch_duration_ns_by_class"][clsname]
                if mg and nt:
                    iv = [nt["q1"] - mg["q3"], nt["q3"] - mg["q1"]]
                    deltas[f"{n}-{mode}-{clsname}"] = {
                        "delta_ns_per_batch_descriptive": nt["p50"] - mg["p50"],
                        "delta_interval_quartile_ns": iv, "sign": sign_of(iv),
                        "n_managed_batches": mg["n"], "n_native_batches": nt["n"],
                        "note": "stamped per-batch subseries B descriptive delta; not the headline timing delta"}
                else:
                    deltas[f"{n}-{mode}-{clsname}"] = {"delta_ns_per_batch_descriptive": None, "sign": None,
                                                       "n_managed_batches": mg["n"] if mg else 0,
                                                       "n_native_batches": nt["n"] if nt else 0}
    sc = stampcost_parse()
    runs_out = []
    for r in run_rows:
        rr = {k: v for k, v in r.items() if not k.startswith("_")}
        rr["checksum_x_buffer"] = [list(rr.pop("checksum_x_buffer"))] if "checksum_x_buffer" in rr else None
        runs_out.append(rr)
    data = {"sizes": SIZES, "counts_per_run": {str(k): v for k, v in COUNTS.items()},
            "runs": runs_out, "cells": cells, "class_deltas_descriptive": deltas,
            "determinism_same_x_buffer_per_n": det_ok,
            "x_buffer_per_n": {str(k): [list(t) for t in sorted(v)] for k, v in by_n.items()},
            "verify_matches_python_model": ver_ok, "python_model_classify": model,
            "stampcost": sc, "problems": problems}
    (LOGS / "analysis45-classify.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
    lines = ["STEP45 CLASSIFY ANALYSIS (DO evidence; verdict belongs to CHECK)",
             f"runs={len(run_rows)} determinism={det_ok} x_buffer_per_n={ {k: sorted(v) for k, v in by_n.items()} }",
             f"verify_matches_python_model={ver_ok}"]
    for key in sorted(cells, key=lambda s: (int(s.split('-')[0]), s)):
        c = cells[key]
        lines.append(f"cell {key}: runs={c['runs']} pairs={c['suspend_pairs_total']} empty={c['windows_empty_after_mapping']} "
                     f"confirmed={c['confirmed_windows_in_measured']} with_progress={c['windows_with_progress_in_measured']} "
                     f"probes={c['probes_in_inner_windows']} batches_with_stamp={c['batches_with_stamp_strictly_inside']} "
                     f"classes={c['batch_classes_pooled']} widths(ev={c['event_offset_width_ns_max']},clk={c['native_clock_width_ns_max']}) "
                     f"gen={c['gen_deltas_per_run']} forced={c['forced_calls_per_run']} alloc={c['allocated_main_thread_per_run']}")
        for clsname in ("no_overlap", "overlap", "uncertain"):
            st = c["batch_duration_ns_by_class"][clsname]
            if st:
                lines.append(f"  {clsname}: n={st['n']} p50={st['p50']:.1f}ns q1={st['q1']:.1f} q3={st['q3']:.1f} min={st['min']} max={st['max']}")
    for key in sorted(deltas, key=lambda s: (int(s.split('-')[0]), s)):
        dd = deltas[key]
        lines.append(f"deltaB {key}: delta={dd['delta_ns_per_batch_descriptive']} interval={dd.get('delta_interval_quartile_ns')} sign={dd['sign']} n_mgd={dd['n_managed_batches']} n_nat={dd['n_native_batches']}")
    for n in SIZES[1:]:
        for impl in ("managed", "native"):
            cc = sc[str(n)]["cells"][impl]
            lines.append(f"stampcost n={n} {impl}: stamped_p50={cc['stamped_ns_per_batch']['p50']:.3f}ns/batch unstamped_p50={cc['unstamped_ns_per_batch']['p50']:.3f} delta={cc['delta_ns_per_batch']}ns/batch ({cc['delta_ns_per_iter']}ns/iter) ratio={cc['ratio_stamped_over_unstamped']}")
    lines.append(f"problems={problems}")
    (LOGS / "analysis45-classify-summary.log").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
