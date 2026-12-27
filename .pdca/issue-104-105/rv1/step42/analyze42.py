#!/usr/bin/env python3
"""Step 42 analysis: recompute pause-window/native-progress metrics from
raw events.csv/anchors.csv/clocks.csv/points.bin/run.log per traced run.

Window definition (conservative, as in issue-62): a confirmed managed pause
is GC/SuspendEEStop -> GC/RestartEEStart mapped onto the managed
Stopwatch timeline via the 32 anchor brackets; the guaranteed inner window
is [begin+ehi, restart+elo] (intersection offsets), nonempty only if it has
positive length. A native progress mark counts only if its whole clock-
calibration interval [ts+clo, ts+chi] lies strictly inside that inner
window; a managed mark counts only if its exact timestamp lies strictly
inside. Iterations-per-pause is reported as a rigorous lower bound per
window (see segment arithmetic in code), never as an exact count.
Control comparability: the measured timeline of each control run is
partitioned into consecutive intervals of length D = median guaranteed
inner duration of forced-native windows; probes per such interval are
counted with point estimates on the same timeline/plumbing."""
import csv, json, math, re, struct
from pathlib import Path
from collections import defaultdict

S42 = Path(__file__).resolve().parent
RUNS = S42 / "runs"
N = 65536
COUNT = 2048
STRIDE = N // 256 + 1  # 257 marks per batch (256..65536 step256 + final)
MARK_ITERS = [256 * k for k in range(1, N // 256 + 1)] + [N]

def rows(path):
    with path.open() as s:
        return [r for r in csv.reader(s) if r]

def stats(values):
    if not values:
        return None
    v = sorted(values)
    def q(p):
        return v[max(0, math.ceil(len(v) * p) - 1)]
    return {"n": len(v), "min": v[0], "p50": q(.5), "p99": q(.99), "max": v[-1], "sum": sum(v)}

def summarize(d):
    impl = "native" if d.name.endswith("-native") else "managed"
    mode = "forced" if "-forced-" in d.name else "control"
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
    assert log.rstrip().endswith("exit=0"), d
    m = re.search(r"x=(\d+); buffer=(\d+); allocated=(\d+); gen0=(\d+)->(\d+); gen1=(\d+)->(\d+); gen2=(\d+)->(\d+); forcedCalls=(\d+)", log)
    assert m, d
    x, buf, alloc, g0b, g0a, g1b, g1a, g2b, g2a, forced_calls = [int(v) for v in m.groups()]
    raw = (d / "points.bin").read_bytes()
    batches = list(struct.iter_unpack("<" + "q" * (STRIDE + 2), raw))
    assert len(batches) == COUNT, (d, len(batches))
    t0, t1 = batches[0][0], batches[-1][1]
    shift = (clo + chi) // 2 if impl == "native" else 0
    # Build per-batch mark intervals (lo,hi) on managed timeline.
    batch_marks = []
    for start, end, *stamps in batches:
        assert len(stamps) == STRIDE
        assert all(stamps[i] <= stamps[i + 1] for i in range(len(stamps) - 1)), d
        if impl == "native":
            batch_marks.append([(ts + clo, ts + chi) for ts in stamps])
        else:
            batch_marks.append([(ts, ts) for ts in stamps])
    # Pair suspend/restart events into guaranteed inner windows.
    windows = []
    begin = None
    n_pairs = 0
    n_empty = 0
    for name, t, tid in events:
        t = round(float(t) * 1e6)
        if name == "GC/SuspendEEStop":
            assert begin is None, d
            begin = t
        elif name == "GC/RestartEEStart":
            assert begin is not None and t >= begin, (d, begin, t)
            n_pairs += 1
            L, R = begin + ehi, t + elo
            if L < R:
                windows.append({"L": L, "R": R, "raw_begin": begin, "raw_restart": t,
                                "inner_dur": R - L, "outer_dur": (t + ehi) - (begin + elo)})
            else:
                n_empty += 1
            begin = None
    assert begin is None, d
    inside = [w for w in windows if t0 < w["L"] and w["R"] < t1]
    excluded_overlap = [w for w in windows if w["L"] < t1 and w["R"] > t0 and w not in inside]
    for w in inside:
        L, R = w["L"], w["R"]
        probes = 0
        lower = 0
        for bi, (start, end, *_) in enumerate(batches):
            marks = batch_marks[bi]
            inside_marks = [k for k, (lo, hi) in enumerate(marks) if L < lo and hi < R]
            if not inside_marks and not (start < R and end > L):
                continue
            probes += len(inside_marks)
            if not inside_marks:
                continue
            # completed-by-R lower bound (iterations guaranteed done by R)
            if end <= R:
                comp_r = N
            else:
                comp_r = max([MARK_ITERS[k] for k, (lo, hi) in enumerate(marks) if hi < R], default=0)
            # completed-by-L upper bound (iterations possibly done by L)
            if start >= L:
                comp_l = 0
            else:
                later = [MARK_ITERS[k] for k, (lo, hi) in enumerate(marks) if lo > L]
                comp_l = (min(later) - 1) if later else N
            lower += max(0, comp_r - comp_l)
        w["probes_inside"] = probes
        w["iterations_lower_bound"] = lower
    # Probe gaps within batches (point estimates), for resolution context.
    gaps = []
    for marks in batch_marks:
        pts = [(lo + hi) // 2 for lo, hi in marks]
        gaps += [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
    return {
        "run": d.name, "impl": impl, "mode": mode,
        "x": x, "buffer": buf, "allocated_main_thread": alloc,
        "gen_deltas": [g0a - g0b, g1a - g1b, g2a - g2b],
        "forced_calls": forced_calls,
        "event_offset_ns": [elo, ehi], "event_offset_width_ns": ehi - elo,
        "native_clock_offset_ns": [clo, chi], "native_clock_width_ns": chi - clo,
        "suspend_pairs_total": n_pairs, "windows_empty_after_mapping": n_empty,
        "confirmed_windows_in_measured": len(inside),
        "windows_excluded_overlap": len(excluded_overlap),
        "windows_with_progress": sum(1 for w in inside if w["probes_inside"] > 0),
        "probes_in_windows": sum(w["probes_inside"] for w in inside),
        "window_inner_dur_ns": stats([w["inner_dur"] for w in inside]),
        "window_outer_dur_ns": stats([w["outer_dur"] for w in inside]),
        "iterations_lower_bound_per_window": stats([w["iterations_lower_bound"] for w in inside]),
        "iterations_lower_bound_per_window_with_progress": stats(
            [w["iterations_lower_bound"] for w in inside if w["probes_inside"] > 0]),
        "probe_gap_ns": stats(gaps),
        "measured_span_ns": t1 - t0,
        "iterations_per_s_overall": COUNT * N * 1e9 / (t1 - t0),
        "windows": [{"L": w["L"], "R": w["R"], "inner_dur_ns": w["inner_dur"],
                     "outer_dur_ns": w["outer_dur"], "probes_inside": w["probes_inside"],
                     "iterations_lower_bound": w["iterations_lower_bound"]} for w in inside],
        "_batch_marks_point": [[(lo + hi) // 2 for lo, hi in marks] for marks in batch_marks] if False else None,
        "_t0": t0, "_t1": t1,
        "_marks_point_all": sorted((lo + hi) // 2 for marks in batch_marks for lo, hi in marks),
    }

def comparable_intervals(run_row, D):
    """Partition [t0,t1] into consecutive length-D intervals; count point-
    estimate probes per interval."""
    t0, t1, pts = run_row["_t0"], run_row["_t1"], run_row["_marks_point_all"]
    counts = []
    lo = t0
    import bisect
    while lo + D <= t1:
        hi = lo + D
        counts.append(bisect.bisect_left(pts, hi) - bisect.bisect_left(pts, lo))
        lo = hi
    return counts

def model_verify():
    out = {}
    for n in (256, 4096, 65536):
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

def stampcost():
    by = defaultdict(list)
    allrows = []
    for i in (1, 2, 3):
        text = (S42 / f"logs/stampcost-{i}.log").read_text().splitlines()
        for line in text:
            parts = line.split(",")
            if len(parts) == 7 and parts[0] in ("managed", "native"):
                impl, stamped, rep, t0, t1, x, buf = parts
                ns_per_iter = (int(t1) - int(t0)) / (100 * N)
                by[(impl, int(stamped))].append(ns_per_iter)
                allrows.append({"impl": impl, "stamped": int(stamped), "rep": int(rep),
                                "ns_per_iter": ns_per_iter, "x": int(x), "buffer": int(buf)})
    res = {}
    for k, v in sorted(by.items()):
        res[f"{k[0]}-{'stamped' if k[1] else 'unstamped'}"] = {"n_blocks": len(v), "ns_per_iter": stats([round(x, 6) for x in v])}
    impact = {}
    for impl in ("managed", "native"):
        s = res[f"{impl}-stamped"]["ns_per_iter"]["p50"]
        u = res[f"{impl}-unstamped"]["ns_per_iter"]["p50"]
        impact[impl] = {"median_ns_per_iter_stamped": s, "median_ns_per_iter_unstamped": u,
                        "delta_ns_per_iter": round(s - u, 6),
                        "ratio_stamped_over_unstamped": round(s / u, 6) if u else None}
    return {"cells": res, "impact": impact, "rows": allrows}

def main():
    run_rows = []
    for d in sorted(RUNS.iterdir()):
        if d.is_dir():
            run_rows.append(summarize(d))
    assert len(run_rows) == 20, len(run_rows)
    checksums = {(r["x"], r["buffer"]) for r in run_rows}
    fn_durs = [w["inner_dur_ns"] for r in run_rows if r["impl"] == "native" and r["mode"] == "forced" for w in r["windows"]]
    D = sorted(fn_durs)[math.ceil(len(fn_durs) * .5) - 1] if fn_durs else None
    cells = {}
    for impl in ("managed", "native"):
        for mode in ("control", "forced"):
            rs = [r for r in run_rows if r["impl"] == impl and r["mode"] == mode]
            wins = [w for r in rs for w in r["windows"]]
            comp_counts = []
            for r in rs:
                comp_counts += comparable_intervals(r, D) if D else []
            cells[f"{impl}-{mode}"] = {
                "runs": len(rs),
                "checksum_x_buffer": sorted({(r["x"], r["buffer"]) for r in rs}),
                "allocated_main_thread_per_run": [r["allocated_main_thread"] for r in rs],
                "gen_deltas_per_run": [r["gen_deltas"] for r in rs],
                "forced_calls_per_run": [r["forced_calls"] for r in rs],
                "event_offset_width_ns_max": max(r["event_offset_width_ns"] for r in rs),
                "native_clock_width_ns_max": max(r["native_clock_width_ns"] for r in rs),
                "suspend_pairs_total": sum(r["suspend_pairs_total"] for r in rs),
                "windows_empty_after_mapping": sum(r["windows_empty_after_mapping"] for r in rs),
                "windows_excluded_overlap": sum(r["windows_excluded_overlap"] for r in rs),
                "confirmed_windows": len(wins),
                "windows_with_progress": sum(1 for w in wins if w["probes_inside"] > 0),
                "probes_in_windows": sum(w["probes_inside"] for w in wins),
                "window_inner_dur_ns": stats([w["inner_dur_ns"] for w in wins]),
                "window_outer_dur_ns": stats([w["outer_dur_ns"] for w in wins]),
                "iterations_lower_bound_per_window": stats([w["iterations_lower_bound"] for w in wins]),
                "iterations_lower_bound_per_window_with_progress": stats(
                    [w["iterations_lower_bound"] for w in wins if w["probes_inside"] > 0]),
                "comparable_interval_length_ns": D,
                "probes_per_comparable_interval": stats(comp_counts),
                "iterations_per_s_overall": stats([round(r["iterations_per_s_overall"]) for r in rs]),
            }
    # verify-mode Python model comparison
    vlog = (S42 / "logs/host-verify.log").read_text()
    model = model_verify()
    verify_ok = True
    for line in vlog.splitlines():
        m = re.match(r"verify,(managed|native|native-unstamped),n=(\d+),x=(\d+),buffer=(\d+),marks=(\d+),expectedMarksPerCall=(\d+)", line)
        if m:
            exp = model[m.group(2)]
            if int(m.group(3)) != exp["x"] or int(m.group(4)) != exp["buffer"]:
                verify_ok = False
    for r in run_rows:
        r.pop("_batch_marks_point", None)
        r.pop("_marks_point_all", None)
    # Per-window arrays stay in the JSON (evidence granularity); only the
    # bulky all-marks point list is dropped.
    data = {
        "n": N, "count_per_run": COUNT, "stride_marks_per_batch": STRIDE,
        "runs": [{k: v for k, v in r.items() if not k.startswith("_")} for r in run_rows],
        "cells": {k: {kk: ([list(t) for t in vv] if kk == "checksum_x_buffer" else vv) for kk, vv in v.items()} for k, v in cells.items()},
        "all_runs_same_checksum": len(checksums) == 1,
        "checksums": [list(c) for c in checksums],
        "forced_native_median_inner_dur_ns_D": D,
        "verify_python_model": model, "verify_matches_python_model": verify_ok,
        "stampcost": stampcost(),
    }
    out = S42 / "logs/analysis42.json"
    out.write_text(json.dumps(data, indent=2) + "\n")
    lines = []
    lines.append(f"n={N} count={COUNT} runs={len(run_rows)} all_runs_same_checksum={len(checksums)==1} checksums={sorted(checksums)}")
    lines.append(f"verify_matches_python_model={verify_ok}")
    lines.append(f"D_median_forced_native_inner_dur_ns={D}")
    for name, c in sorted(cells.items()):
        lines.append(
            f"cell {name}: runs={c['runs']} windows={c['confirmed_windows']} with_progress={c['windows_with_progress']} "
            f"probes_in_windows={c['probes_in_windows']} empty={c['windows_empty_after_mapping']} excluded_overlap={c['windows_excluded_overlap']} "
            f"inner_dur={c['window_inner_dur_ns']} iterLB={c['iterations_lower_bound_per_window']} "
            f"iterLB_with_progress={c['iterations_lower_bound_per_window_with_progress']} "
            f"comparable_probes={c['probes_per_comparable_interval']} gen_deltas={c['gen_deltas_per_run']} forcedCalls={c['forced_calls_per_run']}")
    for impl, imp in sorted(data["stampcost"]["impact"].items()):
        lines.append(f"stampcost {impl}: stamped={imp['median_ns_per_iter_stamped']} unstamped={imp['median_ns_per_iter_unstamped']} delta={imp['delta_ns_per_iter']} ratio={imp['ratio_stamped_over_unstamped']}")
    (S42 / "logs/analysis42-summary.log").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {out}")

if __name__ == "__main__":
    main()
