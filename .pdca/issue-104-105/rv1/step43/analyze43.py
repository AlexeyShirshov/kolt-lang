#!/usr/bin/env python3
"""Step 43 analysis (v3 worker design): recompute callback-entry
delays and pause classification from raw calls.csv/events.csv/
anchors.csv/clocks.csv per traced run (anchor/clock/window
methodology adapted from accepted Step 42).

Storage design of the host: workers store a pair iff worker-local
delay (entry-attempt, uncalibrated; calibrated offset width per run
is reported) exceeds 2000ns, plus a systematic 1-in-997 sample of
all other calls; totalCalls (denominator) and storedPairs are taken
from the run summary and fixtureDelta==totalCalls is asserted, so
sampling never hides calls: baseline delay distribution below is
the stored sample subset, confirmed-in-pause delays are captured
in full (pause-scale delays exceed the 2000ns storage threshold by
orders of magnitude). Timeline/mapping: guaranteed inner window
[begin+ehi, restart+elo], outer [begin+elo, restart+ehi] from
SuspendEEStop/RestartEEStart pairs via 32 anchor brackets; attempt
interval [att+clo, att+chi] via clock brackets. CONFIRMED inside a
pause iff the whole attempt interval lies strictly inside a
guaranteed inner window; edge-uncertain (overlaps an outer window
but not strictly inside any inner) counted separately. GC.Collect
call elapsed time is never used as a pause window."""
import csv, json, math, re
from pathlib import Path
from collections import defaultdict

S43 = Path(__file__).resolve().parent
RUNS = S43 / "runs"

def rows(path):
    with path.open() as s:
        return [r for r in csv.reader(s) if r]

def stats(values):
    if not values:
        return None
    v = sorted(values)
    def q(p):
        return v[max(0, math.ceil(len(v) * p) - 1)]
    return {"n": len(v), "min": v[0], "p50": q(.5), "p99": q(.99), "max": v[-1],
            "mean": round(sum(v) / len(v), 3)}

def summarize(d):
    mode = "forced" if d.name.endswith("-forced") else "control"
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
    assert "exit=0" in log, d
    m = re.search(r"summary mode=(control|forced); workers=(\d+); phaseMs=(\d+); "
                  r"totalCalls=(\d+); storedPairs=(\d+); callbackEntries=(\d+); "
                  r"fixtureDelta=(\d+); resultFails=(\d+); "
                  r"gen0=(\d+)->(\d+); gen1=(\d+)->(\d+); gen2=(\d+)->(\d+); "
                  r"forcedCalls=(\d+); traceCount=(\d+); frequency=(\d+)", log)
    assert m, d
    (_mode, workers, phase_ms, total, stored, cb_entries, fixture_delta, fails,
     g0b, g0a, g1b, g1a, g2b, g2a, forced_calls, trace_count, freq) = m.groups()
    total, stored = int(total), int(stored)
    assert int(freq) == 1000000000, (d, freq)
    assert int(fails) == 0 and int(fixture_delta) == total and int(cb_entries) == total, (d, fails, fixture_delta, cb_entries, total)
    calls = []
    with (d / "calls.csv").open() as s:
        for row in csv.DictReader(s):
            calls.append((int(row["worker"]), int(row["attempt_native_ns"]),
                          int(row["entry_managed_ticks"]), int(row["result"]), int(row["seq"])))
    assert len(calls) == stored, (d, len(calls), stored)
    assert all(c[3] == 49 for c in calls), d
    assert all(c[2] != 0 for c in calls), d
    by_worker = defaultdict(list)
    for c in calls:
        by_worker[c[0]].append(c[4])
    assert all(all(x[seq] < x[seq + 1] for seq in range(len(x) - 1)) for x in by_worker.values()), d
    windows = []
    begin = None
    n_pairs = 0
    for name, t, tid in events:
        t = round(float(t) * 1e6)
        if name == "GC/SuspendEEStop":
            assert begin is None, (d, name)
            begin = t
        elif name == "GC/RestartEEStart":
            assert begin is not None and t >= begin, (d, begin, t)
            n_pairs += 1
            L, R = begin + ehi, t + elo
            windows.append({"outerL": begin + elo, "outerR": t + ehi, "L": L, "R": R})
            begin = None
    assert begin is None, d
    mid = (clo + chi) // 2
    per_call = []
    anomalies = 0
    for wkr, att, entry, res, seq in calls:
        alo, ahi, apt = att + clo, att + chi, att + mid
        delay_pt = entry - apt
        if delay_pt < 0:
            anomalies += 1
        confirmed_win = None
        edge = False
        for wi, w in enumerate(windows):
            if w["L"] < w["R"] and w["L"] < alo and ahi < w["R"]:
                confirmed_win = wi
                break
            if alo < w["outerR"] and ahi > w["outerL"]:
                edge = True
        rec = {"worker": wkr, "attempt_native_ns": att, "entry": entry,
               "delay_pt_ns": delay_pt, "delay_lo_ns": entry - ahi,
               "delay_hi_ns": entry - alo,
               "confirmed_window": confirmed_win,
               "edge_uncertain": edge and confirmed_win is None}
        if confirmed_win is not None:
            w = windows[confirmed_win]
            rec["entry_minus_innerR_ns"] = entry - w["R"]
            rec["entry_minus_outerR_ns"] = entry - w["outerR"]
            rec["attempt_minus_innerL_ns"] = alo - w["L"]
            rec["attempt_hi_minus_innerR_ns"] = ahi - w["R"]
        per_call.append(rec)
    conf = [c for c in per_call if c["confirmed_window"] is not None]
    edge = [c for c in per_call if c["edge_uncertain"]]
    outside = [c for c in per_call if c["confirmed_window"] is None and not c["edge_uncertain"]]
    baseline = [c for c in per_call if c["delay_pt_ns"] <= 2000]
    return {
        "run": d.name, "mode": mode, "workers": int(workers), "phase_ms": int(phase_ms),
        "total_calls": total, "stored_pairs": stored,
        "gen_deltas": [int(g0a) - int(g0b), int(g1a) - int(g1b), int(g2a) - int(g2b)],
        "forced_calls": int(forced_calls),
        "event_offset_ns": [elo, ehi], "event_offset_width_ns": ehi - elo,
        "native_clock_offset_ns": [clo, chi], "native_clock_width_ns": chi - clo,
        "suspend_pairs_total": n_pairs,
        "negative_delay_anomalies": anomalies,
        "confirmed_in_pause": len(conf), "edge_uncertain": len(edge),
        "distinct_pause_windows_with_confirmed_attempt": len({c["confirmed_window"] for c in conf}),
        "delay_stored_ns": stats([c["delay_pt_ns"] for c in per_call]),
        "delay_confirmed_in_pause_ns": stats([c["delay_pt_ns"] for c in conf]) if conf else None,
        "delay_edge_uncertain_ns": stats([c["delay_pt_ns"] for c in edge]) if edge else None,
        "delay_outside_ns": stats([c["delay_pt_ns"] for c in outside]),
        "delay_baseline_sample_ns": stats([c["delay_pt_ns"] for c in baseline]),
        "entry_minus_innerR_confirmed_ns": stats([c["entry_minus_innerR_ns"] for c in conf]) if conf else None,
        "entry_minus_outerR_confirmed_ns": stats([c["entry_minus_outerR_ns"] for c in conf]) if conf else None,
        "per_call": per_call,
    }

def stampcost():
    by = defaultdict(list)
    for i in (1, 2, 3):
        text = (S43 / f"logs/stampcost-{i}.log").read_text().splitlines()
        for line in text:
            parts = line.split(",")
            if len(parts) == 5 and parts[0] in ("empty", "stopwatch", "stamp"):
                kind, rep, t0, t1, sink = parts
                by[kind].append((int(t1) - int(t0)) / 2000000)
    return {k: {"n_reps": len(v), "ns_per_op": stats([round(x, 6) for x in v])} for k, v in sorted(by.items())}

def main():
    run_rows = []
    for d in sorted(RUNS.iterdir()):
        if d.is_dir():
            run_rows.append(summarize(d))
    assert len(run_rows) == 10, len(run_rows)
    cells = {}
    for mode in ("control", "forced"):
        rs = [r for r in run_rows if r["mode"] == mode]
        stored = [c for r in rs for c in r["per_call"]]
        conf = [c for c in stored if c["confirmed_window"] is not None]
        edge = [c for c in stored if c["edge_uncertain"]]
        outside = [c for c in stored if c["confirmed_window"] is None and not c["edge_uncertain"]]
        baseline = [c for c in stored if c["delay_pt_ns"] <= 2000]
        cells[mode] = {
            "runs": len(rs),
            "total_calls": sum(r["total_calls"] for r in rs),
            "stored_pairs": sum(r["stored_pairs"] for r in rs),
            "gen_deltas_per_run": [r["gen_deltas"] for r in rs],
            "forced_calls_per_run": [r["forced_calls"] for r in rs],
            "event_offset_width_ns_max": max(r["event_offset_width_ns"] for r in rs),
            "native_clock_width_ns_max": max(r["native_clock_width_ns"] for r in rs),
            "suspend_pairs_total": sum(r["suspend_pairs_total"] for r in rs),
            "confirmed_in_pause_stored": len(conf),
            "edge_uncertain_stored": len(edge),
            "distinct_pause_windows_with_confirmed_attempt": sum(
                r["distinct_pause_windows_with_confirmed_attempt"] for r in rs),
            "negative_delay_anomalies": sum(r["negative_delay_anomalies"] for r in rs),
            "delay_confirmed_in_pause_ns": stats([c["delay_pt_ns"] for c in conf]) if conf else None,
            "delay_edge_uncertain_ns": stats([c["delay_pt_ns"] for c in edge]) if edge else None,
            "delay_outside_stored_ns": stats([c["delay_pt_ns"] for c in outside]),
            "delay_baseline_sample_ns": stats([c["delay_pt_ns"] for c in baseline]),
            "delay_stored_ns": stats([c["delay_pt_ns"] for c in stored]),
            "entry_minus_innerR_confirmed_ns": stats([c["entry_minus_innerR_ns"] for c in conf]) if conf else None,
            "entry_minus_outerR_confirmed_ns": stats([c["entry_minus_outerR_ns"] for c in conf]) if conf else None,
            "delay_interval_width_ns_max": max(r["native_clock_width_ns"] for r in rs),
        }
        for r in rs:
            r.pop("per_call", None)
    sc = stampcost()
    data = {"runs": run_rows, "cells": cells, "stampcost": sc,
            "storage_rule": "pair stored iff worker-local entry-attempt > 2000ns or systematic 1-in-997; totalCalls denominator asserted via fixtureDelta",
            "verify_log_note": "host-verify.log checked by runner (seed7=49, seed1000=6007, stages 1,10,11,2,3 x2)"}
    out = S43 / "logs/analysis43.json"
    out.write_text(json.dumps(data, indent=2) + "\n")
    lines = [f"runs={len(run_rows)}"]
    for mode, c in sorted(cells.items()):
        lines.append(
            f"cell {mode}: runs={c['runs']} totalCalls={c['total_calls']} stored={c['stored_pairs']} "
            f"forcedCalls={c['forced_calls_per_run']} gen_deltas={c['gen_deltas_per_run']} "
            f"suspend_pairs={c['suspend_pairs_total']} confirmed_in_pause={c['confirmed_in_pause_stored']} "
            f"windows_with_attempt={c['distinct_pause_windows_with_confirmed_attempt']} edge={c['edge_uncertain_stored']} "
            f"anomalies={c['negative_delay_anomalies']} event_width_max={c['event_offset_width_ns_max']} "
            f"clock_width_max={c['native_clock_width_ns_max']}")
        lines.append(f"  delay_confirmed_in_pause={c['delay_confirmed_in_pause_ns']}")
        lines.append(f"  delay_edge={c['delay_edge_uncertain_ns']}")
        lines.append(f"  delay_outside_stored={c['delay_outside_stored_ns']}")
        lines.append(f"  delay_baseline_sample={c['delay_baseline_sample_ns']}")
        lines.append(f"  delay_stored={c['delay_stored_ns']}")
    for kind, v in sorted(sc.items()):
        lines.append(f"stampcost {kind}: {v}")
    (S43 / "logs/analysis43-summary.log").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {out}")

if __name__ == "__main__":
    main()
