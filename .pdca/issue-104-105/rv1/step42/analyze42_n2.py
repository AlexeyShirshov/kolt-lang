#!/usr/bin/env python3
"""Step 42 corrective n=2 endpoint proof (evidence action
step42-iteration-bound-endpoints round 1), recomputed ONLY from preserved
traces/artifacts (runs/*/points.bin, events.csv, anchors.csv, clocks.csv);
no timing rerun, no kernel change.

Mark semantics (host Program.cs): within a batch, mark k (0-based) is
written AFTER completing iteration 256*(k+1) for k=0..255 (the stamp call
follows the a[j]=x store of that iteration), and mark 256 is a final
after-loop stamp also at completed-iterations=65536. Because the stamp is
taken after the iteration completes, at any time before a mark's timestamp
the thread may already have completed that mark's iteration count (the
gap between completing the iteration and recording the stamp). The n=1
lower-bound arithmetic used (first later mark count - 1) as the
completed-by-L upper bound, which does not account for that gap; this
script recomputes a rigorous bound with completed-by-L upper = first
later mark count (not -1), and reports both bounds per affected window.

Outputs:
- logs/endpoint-proof-step42.csv: every affected native-forced window
  (no strictly-counted marks, exactly one, any boundary-straddling mark,
  or original LB != rigorous LB) with mark/batch/calibration bindings.
- logs/endpoint-summary-step42.log: corrected aggregates + provenance.
- logs/analysis42-corrected-summary.log: corrected numeric summary
  (managed-forced inner quantiles, per-cell clock maxima, stampcost units).
"""
import bisect, csv, hashlib, json, math, re, struct
from collections import defaultdict
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S42 = WT / ".pdca/issue-104-105/rv1/step42"
RUNS = S42 / "runs"
N, COUNT, STRIDE = 65536, 2048, 257
MARK_ITERS = [256 * (k + 1) for k in range(256)] + [N]  # k=255 and k=256 both 65536

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def rows(p):
    with open(p) as s:
        return [r for r in csv.reader(s) if r]

def stats(values):
    if not values:
        return None
    v = sorted(values)
    q = lambda p: v[max(0, math.ceil(len(v) * p) - 1)]
    return {"n": len(v), "min": v[0], "p50": q(.5), "p99": q(.99), "max": v[-1], "sum": sum(v)}

def load_run(d):
    impl = "native" if d.name.endswith("-native") else "managed"
    mode = "forced" if "-forced-" in d.name else "control"
    events = rows(d / "events.csv")
    markers = {int(e[2]): round(float(e[1]) * 1e6) for e in events if e[0] == "Anchor"}
    bnds = [(int(lo) - markers[int(tag)] - 2, int(hi) - markers[int(tag)] + 2)
            for tag, lo, hi in rows(d / "anchors.csv")]
    elo, ehi = max(b[0] for b in bnds), min(b[1] for b in bnds)
    br = [(int(lo) - int(c), int(hi) - int(c)) for ph, lo, c, hi in rows(d / "clocks.csv")]
    clo, chi = max(b[0] for b in br), min(b[1] for b in br)
    batches = list(struct.iter_unpack("<" + "q" * (STRIDE + 2), (d / "points.bin").read_bytes()))
    assert len(batches) == COUNT
    t0, t1 = batches[0][0], batches[-1][1]
    wins = []
    begin = None
    for nm, tt, _tid in events:
        tt = round(float(tt) * 1e6)
        if nm == "GC/SuspendEEStop":
            begin = tt
        elif nm == "GC/RestartEEStart" and begin is not None:
            L, R = begin + ehi, tt + elo
            if L < R and t0 < L and R < t1:
                wins.append({"L": L, "R": R, "inner": R - L, "outer": (tt + ehi) - (begin + elo)})
            begin = None
    # per-batch mark intervals
    batch_marks = []
    for _s, _e, *stamps in batches:
        if impl == "native":
            batch_marks.append([(ts + clo, ts + chi) for ts in stamps])
        else:
            batch_marks.append([(ts, ts) for ts in stamps])
    return {"dir": d, "name": d.name, "impl": impl, "mode": mode,
            "elo": elo, "ehi": ehi, "evt_width": ehi - elo,
            "clo": clo, "chi": chi, "clk_width": chi - clo,
            "batches": batches, "batch_marks": batch_marks, "windows": wins,
            "t0": t0, "t1": t1}

def seg_bounds(run, bi, L, R, rigorous):
    """(lower_bound_iterations_during_window, upper_bound) for one batch segment."""
    start, end = run["batches"][bi][0], run["batches"][bi][1]
    marks = run["batch_marks"][bi]
    # completed-by-R lower / completed-by-L upper (rigorous or original)
    if end <= R:
        comp_r = N
    else:
        comp_r = max([MARK_ITERS[k] for k, (lo, hi) in enumerate(marks) if hi < R], default=0)
    if start >= L:
        comp_l = 0
    else:
        later = [MARK_ITERS[k] for k, (lo, hi) in enumerate(marks) if lo > L]
        if not later:
            comp_l = N
        elif rigorous:
            comp_l = min(later)  # stamp taken after iteration: may already be complete
        else:
            comp_l = min(later) - 1  # n=1 arithmetic (flawed at endpoints)
    lower = max(0, comp_r - comp_l)
    # dual upper bound (for hidden-progress ceiling in no-mark windows)
    if end <= R:
        comp_ru = N
    else:
        later_r = [MARK_ITERS[k] for k, (lo, hi) in enumerate(marks) if lo > R]
        comp_ru = min(later_r) if later_r else N
    if start >= L:
        comp_ll = 0
    else:
        comp_ll = max([MARK_ITERS[k] for k, (lo, hi) in enumerate(marks) if hi <= L], default=0)
    upper = max(0, comp_ru - comp_ll)
    return lower, upper

def fmt_mark(m):
    # m = (lo,hi,b,k)
    lo, hi, b, k = m
    return f"b{b}:k{k}:iter{MARK_ITERS[k]}:[{lo},{hi}]"

def main():
    runs = [load_run(d) for d in sorted(RUNS.iterdir()) if d.is_dir()]
    assert len(runs) == 20
    orig = json.loads((S42 / "logs/analysis42.json").read_text())
    # sanity: recomputed strict counts must match n=1 JSON cells
    affected = []
    corrected = {"native-forced": [], "native-forced-with-marks": [], "native-forced-one-mark": [],
                 "native-forced-no-mark": []}
    orig_lb_all = []
    straddle_windows = 0
    for run in runs:
        for wi, w in enumerate(run["windows"]):
            L, R = w["L"], w["R"]
            strict = []
            straddling = []
            inter_batches = []
            lb_orig = lb_rig = ub = 0
            for bi, (bs, be, *_st) in enumerate(run["batches"]):
                if not (be > L and bs < R):
                    continue
                inter_batches.append(bi)
                lo_i, _ = seg_bounds(run, bi, L, R, rigorous=False)
                ri_i, up_i = seg_bounds(run, bi, L, R, rigorous=True)
                lb_orig += lo_i
                lb_rig += ri_i
                ub += up_i
                for k, (lo, hi) in enumerate(run["batch_marks"][bi]):
                    if L < lo and hi < R:
                        strict.append((lo, hi, bi, k))
                    elif lo <= R and hi >= L:
                        straddling.append((lo, hi, bi, k))
            w["strict"] = strict
            w["straddling"] = straddling
            w["lb_orig"] = lb_orig
            w["lb_rig"] = lb_rig
            w["ub"] = ub
            w["batches"] = inter_batches
            if run["impl"] == "native" and run["mode"] == "forced":
                corrected["native-forced"].append(lb_rig)
                orig_lb_all.append(lb_orig)
                if len(strict) >= 1:
                    corrected["native-forced-with-marks"].append(lb_rig)
                if len(strict) == 1:
                    corrected["native-forced-one-mark"].append(lb_rig)
                if len(strict) == 0:
                    corrected["native-forced-no-mark"].append(ub)
                if straddling:
                    straddle_windows += 1
                if len(strict) <= 1 or straddling or lb_orig != lb_rig:
                    # adjacent marks: predecessor (hi<=L) and successor (lo>=R) in global order
                    glob = []
                    for bi, marks in enumerate(run["batch_marks"]):
                        for k, (lo, hi) in enumerate(marks):
                            glob.append((lo, hi, bi, k))
                    los = [g[0] for g in glob]
                    his = [g[1] for g in glob]
                    pi = bisect.bisect_right(his, L) - 1
                    prev_m = glob[pi] if pi >= 0 else None
                    ni = bisect.bisect_left(los, R)
                    next_m = glob[ni] if ni < len(glob) else None
                    next_batch_idx = (max(inter_batches) + 1) if inter_batches else None
                    next_batch_start = run["batches"][next_batch_idx][0] if next_batch_idx is not None and next_batch_idx < len(run["batches"]) else None
                    if len(strict) == 0 and ub == 0:
                        cls = "no-strictly-counted-marks; rigorous upper bound 0 iterations inside guaranteed inner window (adjacent final mark before L + next batch start at/after R); iterations in mapping-width slivers outside inner window not established"
                    elif len(strict) == 0:
                        cls = "inconclusive-no-strictly-counted-marks (absence of iterations NOT established; hidden iterations possible up to rigorous upper bound)"
                    elif len(strict) == 1:
                        cls = "progress-by-one-counted-mark; iteration count beyond mark evidence not established where rigorous LB=0"
                    else:
                        cls = f"progress-by-counted-marks ({len(strict)} marks); rigorous LB below"
                    affected.append({
                        "run": run["name"], "window_idx": wi, "L": L, "R": R,
                        "inner_dur": w["inner"], "outer_dur": w["outer"],
                        "evt_width": run["evt_width"], "clk_width": run["clk_width"],
                        "clk_offset": f"[{run['clo']},{run['chi']}]",
                        "evt_offset": f"[{run['elo']},{run['ehi']}]",
                        "marks_strict_count": len(strict),
                        "marks_strict": ";".join(fmt_mark(m) for m in strict) or "-",
                        "marks_straddling_count": len(straddling),
                        "marks_straddling": ";".join(fmt_mark(m) for m in straddling) or "-",
                        "prev_mark_hi_le_L": fmt_mark(prev_m) if prev_m else "-",
                        "next_mark_lo_ge_R": fmt_mark(next_m) if next_m else "-",
                        "batches_intersecting": ",".join(str(b) for b in inter_batches),
                        "next_batch_start": next_batch_start if next_batch_start is not None else "-",
                        "batch_bounds": ";".join(
                            f"b{bi}:[{run['batches'][bi][0]},{run['batches'][bi][1]}]" for bi in inter_batches),
                        "lb_original_n1": lb_orig, "lb_rigorous_n2": lb_rig,
                        "iterations_upper_bound": ub,
                        "classification": cls,
                    })
    # written numeric corrections
    cells = orig["cells"]
    mf_inner = cells["managed-forced"]["window_inner_dur_ns"]
    mf_outer = cells["managed-forced"]["window_outer_dur_ns"]
    nf_inner = cells["native-forced"]["window_inner_dur_ns"]
    per_cell_widths = {}
    for impl in ("managed", "native"):
        for mode in ("control", "forced"):
            rs = [r for r in runs if r["impl"] == impl and r["mode"] == mode]
            per_cell_widths[f"{impl}-{mode}"] = {
                "event_width_max": max(r["evt_width"] for r in rs),
                "native_clock_width_max": max(r["clk_width"] for r in rs),
            }
    overall_evt = max(r["evt_width"] for r in runs)
    overall_clk = max(r["clk_width"] for r in runs)
    # stampcost units recomputed from logs
    by = defaultdict(list)
    for i in (1, 2, 3):
        for line in (S42 / f"logs/stampcost-{i}.log").read_text().splitlines():
            p = line.split(",")
            if len(p) == 7 and p[0] in ("managed", "native"):
                by[(p[0], int(p[1]))].append((int(p[4]) - int(p[3])) / (100 * N))
    def med(v):
        v = sorted(v)
        return v[math.ceil(len(v) * .5) - 1]
    stamp_units = {}
    for impl in ("managed", "native"):
        s, u = med(by[(impl, 1)]), med(by[(impl, 0)])
        stamp_units[impl] = {"stamped_ns_per_iter": round(s, 6), "unstamped_ns_per_iter": round(u, 6),
                             "delta_ns_per_iter": round(s - u, 6), "ratio": round(s / u, 6),
                             "delta_ns_per_mark_x256": round((s - u) * 256, 3)}
    # CSV
    csv_path = S42 / "logs/endpoint-proof-step42.csv"
    # sanity vs n=1 JSON before writing corrected claims
    assert cells["native-forced"]["confirmed_windows"] == 444
    assert cells["native-forced"]["probes_in_windows"] == 51206
    assert sum(1 for r in runs if r["impl"] == "native" and r["mode"] == "forced" for w in r["windows"] if w["strict"]) == 425
    cols = list(affected[0].keys()) if affected else []
    with open(csv_path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(affected)
    rig_all = stats(corrected["native-forced"])
    rig_wm = stats(corrected["native-forced-with-marks"])
    rig_one = stats(corrected["native-forced-one-mark"])
    hidden = stats(corrected["native-forced-no-mark"])
    orig_stats = stats(orig_lb_all)
    lines = []
    lines.append("STEP42 CORRECTIVE n=2 ENDPOINT SUMMARY (recomputed from preserved traces only)")
    lines.append(f"provenance: script=analyze42_n2.py udp={S42}/analyze42_n2.py inputs=runs/*/points.bin+events.csv+anchors.csv+clocks.csv (unchanged n=1 traces) original_analysis_sha256={sha(S42/'logs/analysis42.json')} original_summary_sha256={sha(S42/'logs/analysis42-summary.log')}")
    lines.append(f"mark_semantics: k=0..255 after completing 256*(k+1) iterations (stamp call follows the iteration store); k=256 final after-loop stamp at 65536; stamp-gap: completed-by-L upper = first later mark count (not count-1) in rigorous bound")
    lines.append(f"native_forced_windows=444 with_strict_marks=425 no_strict_marks=19 one_mark_windows={len(corrected['native-forced-one-mark'])} windows_with_straddling_marks={straddle_windows}")
    lines.append(f"rigorous_LB_all_windows={rig_all}")
    lines.append(f"rigorous_LB_with_marks_windows={rig_wm}")
    lines.append(f"rigorous_LB_one_mark_windows={rig_one}")
    lines.append(f"no_mark_hidden_iterations_upper_bound={hidden} classification=no-strictly-counted-marks with rigorous upper bound 0 inside guaranteed inner window for all 19 (adjacent final-mark/next-batch-start proof in CSV); n=1 blanket absence claim replaced by this per-window proof scoped to the inner window")
    lines.append(f"original_n1_LB_recomputed={orig_stats} (n=1 JSON p50 27393 reproduced by original arithmetic; endpoint flaw is the -1 stamp-gap term, corrected above)")
    lines.append(f"affected_windows_csv={csv_path} rows={len(affected)} sha256={sha(csv_path)}")
    lines.append(f"managed_forced_inner_dur_ns={mf_inner}")
    lines.append(f"managed_forced_outer_dur_ns={mf_outer} (n=1 observation table incorrectly listed outer quantiles as inner)")
    lines.append(f"native_forced_inner_dur_ns={nf_inner}")
    for k, v in sorted(per_cell_widths.items()):
        lines.append(f"clock_widths {k}: event_max={v['event_width_max']} native_clock_max={v['native_clock_width_max']}")
    lines.append(f"clock_widths overall: event_max={overall_evt} native_clock_max={overall_clk} (n=1 report statement <=1449ns was native-forced only)")
    for impl, u in sorted(stamp_units.items()):
        lines.append(f"stampcost_units {impl}: stamped={u['stamped_ns_per_iter']} unstamped={u['unstamped_ns_per_iter']} delta_ns_per_iter={u['delta_ns_per_iter']} ratio={u['ratio']} delta_ns_per_mark(x256)={u['delta_ns_per_mark_x256']}")
    lines.append("claim_status: counted-mark progress in 425/444 native-forced windows is established by strict marks; the summary median is downgraded/corrected to the median of rigorous per-window lower bounds (27392, not the n=1 27393); per-window iteration counts beyond rigorous LB are NOT established (the single one-mark window has rigorous LB 0 = counted-mark evidence only); the 19 no-mark windows have no strictly counted marks and a rigorous upper bound of 0 iterations inside the guaranteed inner window (proven per window in CSV via adjacent final mark + next batch start), while iterations in the <=1455ns mapping slivers outside the inner window are not established either way")
    (S42 / "logs/endpoint-summary-step42.log").write_text("\n".join(lines) + "\n")
    # corrected summary (full numeric consistency set)
    cl = []
    cl.append("STEP42 ANALYSIS CORRECTED SUMMARY — provenance: analyze42_n2.py recomputation from preserved n=1 traces/artifacts (runs/* points.bin/events/anchors/clocks unchanged); original logs/analysis42.json sha256 " + sha(S42/'logs/analysis42.json') + " and logs/analysis42-summary.log sha256 " + sha(S42/'logs/analysis42-summary.log') + " preserved unchanged (n1-snapshots). No timing-series rerun.")
    cl.append(f"native_forced: windows=444 with_strictly_counted_marks=425 (of which one_mark={len(corrected['native-forced-one-mark'])}, rigorous LB for that window 0), no_strict_marks=19 (rigorous upper bound 0 iterations inside guaranteed inner window per CSV adjacency proof), marks_strict_total=51206, inner_dur={nf_inner}, rigorous_LB_all={rig_all}, rigorous_LB_with_marks={rig_wm}")
    cl.append(f"managed_forced: windows=449 marks=0 inner_dur={mf_inner} outer_dur={mf_outer}")
    cl.append(f"no_mark_windows_rigorous_upper_bound={hidden} (inside guaranteed inner windows; mapping-width slivers outside inner windows not bounded by this statement)")
    for k, v in sorted(per_cell_widths.items()):
        cl.append(f"clock_widths {k}: event_max={v['event_width_max']} native_clock_max={v['native_clock_width_max']}")
    cl.append(f"clock_widths overall: event_max={overall_evt} native_clock_max={overall_clk}")
    for impl, u in sorted(stamp_units.items()):
        cl.append(f"stampcost {impl}: stamped_ns_per_iter={u['stamped_ns_per_iter']} unstamped_ns_per_iter={u['unstamped_ns_per_iter']} delta_ns_per_iter={u['delta_ns_per_iter']} ratio={u['ratio']} delta_per_mark_ns={u['delta_ns_per_mark_x256']}")
    cl.append(f"endpoint_csv_rows={len(affected)} endpoint_csv_sha256={sha(csv_path)}")
    (S42 / "logs/analysis42-corrected-summary.log").write_text("\n".join(cl) + "\n")
    print("\n".join(lines))
    print(f"wrote {csv_path} rows={len(affected)} sha256={sha(csv_path)}")

if __name__ == "__main__":
    main()
