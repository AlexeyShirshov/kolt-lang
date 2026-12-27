#!/usr/bin/env python3
"""B11 analyzer: joint EventPipe trace (probe markers + GC events, one rel_ms
timeline per process) classified by the frozen rules in freeze-b11.md R1-R7.
No clock fitting: probe and GC timestamps come from the same trace.
Exit 3 iff structural discrepancies (coverage/stdout/planned-schedule) found;
temporal-attribution outcomes (inside/boundary/unassociated) are findings, not
discrepancies, and are reported as measured.
"""
import json, re, sys
from pathlib import Path

def _find_rv3():
    # Works from the evidence location (.pdca/.../rv3/b11/) and from the
    # tracked shipped location (docs/kolt/experiments/.../Analysis/):
    # walk ancestors looking for an rv3 directory with the wrapper ledger.
    here = Path(__file__).resolve()
    for anc in [here, *here.parents]:
        for cand in (anc, anc / ".pdca/issues-110-111/rv3"):
            if (cand / "logs").is_dir() and (cand / "runs.jsonl").exists():
                return cand
    return here.parents[1]


ROOT = _find_rv3()  # rv3/
CASES = {
    "stock": {
        "trace_log": ROOT / "logs/485__b11-n11-r1-n1-485-trace-stock-t1__20261227T154335Z540.log",
        "parse_log": ROOT / "logs/487__b11-n11-r1-n1-487-parse-stock-t1__20261227T154339Z976.log",
    },
    "region": {
        "trace_log": ROOT / "logs/486__b11-n11-r1-n1-486-trace-region-t1__20261227T154338Z829.log",
        "parse_log": ROOT / "logs/488__b11-n11-r1-n1-488-parse-region-t1__20261227T154343Z149.log",
    },
}
PHASES = ["entry", "window", "exit", "live", "post"]
OUTCOME = {0: "skipped-stock", 1: "started/ended", 2: "returned-false/not-called", 3: "threw"}


def parse_stdout(path):
    env, cycles, series = {}, {}, {}
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("ENV "):
            for tok in line.split():
                if "=" in tok:
                    k, v = tok.split("=", 1)
                    env[k] = v
        elif line.startswith("CYCLE "):
            kv = dict(t.split("=", 1) for t in line.split() if "=" in t)
            if "cycle" in kv:
                cycles[int(kv["cycle"])] = kv
        elif line.startswith("SERIES "):
            series = dict(t.split("=", 1) for t in line.split() if "=" in t)
    return env, cycles, series


def parse_tsv(path):
    events = []
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("TOTAL_EVENTS") or line.startswith("[wrapper") or line.startswith("ETLX"):
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        try:
            idx, rel = int(parts[0]), float(parts[1])
        except ValueError:
            continue
        payload = {}
        if len(parts) >= 5:
            for piece in parts[4].split(";"):
                if "=" in piece:
                    k, v = piece.split("=", 1)
                    payload[k] = v
        events.append({"idx": idx, "t": rel, "provider": parts[2], "name": parts[3], "payload": payload})
    return events


def phase_of(t, intervals):
    """intervals: list of (phase,cycle,begin,end). Returns (label,detail)."""
    hits = []
    for ph, cyc, b, e in intervals:
        if b < t < e:
            hits.append(("inside", ph, cyc))
        elif t == b or t == e:
            hits.append(("boundary", ph, cyc))
    if len(hits) == 1 and hits[0][0] == "inside":
        return f"inside:{hits[0][1]}:cycle{hits[0][2]}"
    if hits:
        return "boundary:" + ",".join(f"{s}:{p}:cycle{c}" for s, p, c in hits)
    return "outside-all-intervals"


def analyze(variant, spec):
    disc = []
    env, cycles, series = parse_stdout(spec["trace_log"])
    events = parse_tsv(spec["parse_log"])
    markers = [e for e in events if e["provider"] == "Kolt.Issue111.Phase"]
    gc = [e for e in events if e["name"].startswith("GC/")]

    def named(name):
        return [e for e in markers if e["name"] == name]

    def payload_int(e, key):
        try:
            return int(float(e["payload"].get(key, "nan")))
        except (TypeError, ValueError):
            return None

    coverage = {}
    for name in ["ProcessBegin", "ProcessEnd", "CycleBegin", "EntryBegin", "EntryEnd",
                 "WindowBegin", "WindowEnd", "ExitBegin", "ExitEnd", "PostBegin", "PostEnd", "CycleEnd"]:
        coverage[name] = len(named(name))
    coverage["LiveBegin"] = len(named("LiveBegin"))
    coverage["LiveEnd"] = len(named("LiveEnd"))
    expect = {"ProcessBegin": 1, "ProcessEnd": 1, "CycleBegin": 20, "EntryBegin": 20, "EntryEnd": 20,
              "WindowBegin": 20, "WindowEnd": 20, "ExitBegin": 20, "ExitEnd": 20, "PostBegin": 20,
              "PostEnd": 20, "CycleEnd": 20, "LiveBegin": 1, "LiveEnd": 1}
    for k, v in expect.items():
        if coverage[k] != v:
            disc.append(f"{variant}: marker {k} count {coverage[k]} != {v}")

    # pid / variant correlation: ProcessBegin payload vs ENV pid
    pb = named("ProcessBegin")
    pid_match = None
    if pb:
        pid_match = (payload_int(pb[0], "pid") is not None
                     and str(payload_int(pb[0], "pid")) == env.get("pid"))
        if env.get("pid") is not None and not pid_match:
            disc.append(f"{variant}: ProcessBegin pid mismatch vs ENV")
    variant_code = payload_int(pb[0], "variantCode") if pb else None

    # per-cycle intervals from markers
    def by_cycle(name):
        out = {}
        for e in named(name):
            c = payload_int(e, "cycle")
            if c is not None:
                out.setdefault(c, []).append(e)
        return out

    intervals = []  # (phase, cycle, begin_t, end_t, begin_idx, end_idx)
    begin_t_by_cycle = {}
    for ph, bname, ename in [("entry", "EntryBegin", "EntryEnd"), ("window", "WindowBegin", "WindowEnd"),
                             ("exit", "ExitBegin", "ExitEnd"), ("post", "PostBegin", "PostEnd"),
                             ("live", "LiveBegin", "LiveEnd")]:
        bmap, emap = by_cycle(bname), by_cycle(ename)
        for cyc in sorted(set(bmap) | set(emap)):
            if len(bmap.get(cyc, [])) != 1 or len(emap.get(cyc, [])) != 1:
                disc.append(f"{variant}: {ph} cycle{cyc} marker pairing b={len(bmap.get(cyc,[]))} e={len(emap.get(cyc,[]))}")
                continue
            intervals.append((ph, cyc, bmap[cyc][0]["t"], emap[cyc][0]["t"], bmap[cyc][0]["idx"], emap[cyc][0]["idx"]))
            if ph == "entry":
                begin_t_by_cycle[cyc] = bmap[cyc][0]["t"]
    intervals.sort(key=lambda x: x[2])

    # analytic window
    cb = by_cycle("CycleBegin")
    win_lo = cb[1][0]["t"] if len(cb.get(1, [])) == 1 else None
    pe = by_cycle("PostEnd")
    win_hi = pe[20][0]["t"] if len(pe.get(20, [])) == 1 else None
    before = [e for e in events if win_lo is not None and e["t"] < win_lo]
    after = [e for e in events if win_hi is not None and e["t"] > win_hi]
    in_window = [e for e in events if win_lo is not None and win_hi is not None and win_lo <= e["t"] <= win_hi]

    # outcome codes vs stdout
    entry_outcomes, exit_outcomes = {}, {}
    for e in named("EntryEnd"):
        entry_outcomes[payload_int(e, "cycle")] = payload_int(e, "outcomeCode")
    for e in named("ExitEnd"):
        exit_outcomes[payload_int(e, "cycle")] = payload_int(e, "outcomeCode")
    for cyc, kv in cycles.items():
        want_e = 0 if kv.get("entry") == "skipped-stock" else (1 if kv.get("entry") == "started" else 2 if kv.get("entry") == "returned-false" else 3)
        want_x = 0 if kv.get("exit") == "skipped-stock" else (1 if kv.get("exit") == "ended" else 2 if kv.get("exit") == "not-called-not-started" else 3)
        if entry_outcomes.get(cyc) != want_e:
            disc.append(f"{variant}: cycle{cyc} EntryEnd code {entry_outcomes.get(cyc)} != stdout {kv.get('entry')}")
        if exit_outcomes.get(cyc) != want_x:
            disc.append(f"{variant}: cycle{cyc} ExitEnd code {exit_outcomes.get(cyc)} != stdout {kv.get('exit')}")
        if kv.get("scalar") != "4097" or kv.get("scalarB") != "4109":
            disc.append(f"{variant}: cycle{cyc} scalars {kv.get('scalar')}/{kv.get('scalarB')}")
    if len(cycles) != 20:
        disc.append(f"{variant}: stdout CYCLE count {len(cycles)} != 20")

    # segment count deltas from stdout (B11.1 observation, separate from trace)
    def counts(kv, key):
        return tuple(int(x) for x in kv[key].split(","))

    seg = {"p0_live": [0, 0, 0], "entry": [0, 0, 0], "window_post_to_winB": [0, 0, 0], "exit": [0, 0, 0], "post": [0, 0, 0]}
    for kv in cycles.values():
        d = [counts(kv, "cafterp0")[i] - counts(kv, "cstart")[i] for i in range(3)]
        for i in range(3): seg["p0_live"][i] += d[i]
        d = [counts(kv, "cafterentry")[i] - counts(kv, "cafterp0")[i] for i in range(3)]
        for i in range(3): seg["entry"][i] += d[i]
        d = [counts(kv, "cafterexit")[i] - counts(kv, "winB")[i] for i in range(3)]
        for i in range(3): seg["exit"][i] += d[i]
        d = [counts(kv, "cafterpost")[i] - counts(kv, "cafterexit")[i] for i in range(3)]
        for i in range(3): seg["post"][i] += d[i]

    # GC Starts/Stops/Triggered classification
    starts = [e for e in gc if e["name"] == "GC/Start"]
    stops = [e for e in gc if e["name"] == "GC/Stop"]
    triggers = [e for e in gc if e["name"] == "GC/Triggered"]
    stop_counts = {payload_int(e, "Count") for e in stops}
    broken_pairs = [e["idx"] for e in starts if payload_int(e, "Count") not in stop_counts]

    start_rows = []
    planned_inside = {"post": 0, "live": 0}
    entry_inside_starts = []
    lower_unplanned = []
    for s in starts:
        label = phase_of(s["t"], [(p, c, b, en) for p, c, b, en, _, _ in intervals]) if win_lo is not None and win_lo <= s["t"] <= win_hi else "outside-analytic-window"
        row = {"idx": s["idx"], "t": s["t"], "Count": payload_int(s, "Count"), "Depth": s["payload"].get("Depth"),
               "Type": s["payload"].get("Type"), "Reason": s["payload"].get("Reason"), "phase": label}
        start_rows.append(row)
        if label == "inside:post" or label.startswith("inside:post:"):
            planned_inside["post"] += 1
        elif label.startswith("inside:live:"):
            planned_inside["live"] += 1
        elif label.startswith("inside:entry:"):
            entry_inside_starts.append(row)
        if (s["payload"].get("Depth") == "2" and s["payload"].get("Type") == "NonConcurrentGC"
                and win_lo is not None and win_lo <= s["t"] <= win_hi
                and not label.startswith("inside:post") and not label.startswith("inside:live")
                and not label.startswith("inside:entry")):
            lower_unplanned.append(row)
    if planned_inside["post"] != 20:
        disc.append(f"{variant}: GC/Start inside POST intervals = {planned_inside['post']} != 20 (planned schedule not confirmed in trace)")
    if planned_inside["live"] != 1:
        disc.append(f"{variant}: GC/Start inside LIVE interval = {planned_inside['live']} != 1")

    # Triggered association (R4, corrective): an association to a Start is
    # confirmed ONLY by a Count match (both payloads carry Count and it is
    # equal). Sequence adjacency / order alone never establishes identity.
    # GC/Triggered payloads in these traces carry no Count, so every
    # association stays unconfirmed; the next Start in sequence is reported
    # as an order observation only. Temporal phase membership (label) is
    # independent and remains verified by the common rel_ms timeline.
    trig_rows = []
    start_idxs = sorted(s["idx"] for s in starts)
    starts_by_idx = {s["idx"]: s for s in starts}
    starts_by_count = {}
    for s in starts:
        c = payload_int(s, "Count")
        if c is not None:
            starts_by_count.setdefault(c, []).append(s["idx"])
    for tr in triggers:
        nxt = None
        for si in start_idxs:
            if si > tr["idx"]:
                nxt = starts_by_idx[si]
                break
        tc = payload_int(tr, "Count")
        assoc_idx = None
        assoc_status = "unconfirmed-no-trigger-count" if tc is None else "unconfirmed-no-count-match"
        if tc is not None and len(starts_by_count.get(tc, [])) == 1:
            assoc_idx = starts_by_count[tc][0]
            assoc_status = "confirmed-count-match"
        label = phase_of(tr["t"], [(p, c, b, en) for p, c, b, en, _, _ in intervals]) if win_lo is not None and win_lo <= tr["t"] <= win_hi else "outside-analytic-window"
        trig_rows.append({"idx": tr["idx"], "t": tr["t"], "Count": tc,
                          "Reason": tr["payload"].get("Reason"),
                          "association_status": assoc_status,
                          "association_start_idx": assoc_idx,
                          "sequence_next_start_idx_order_only": nxt["idx"] if nxt else None,
                          "phase": label})
    unassociated = [r for r in trig_rows if r["association_start_idx"] is None and win_lo is not None and win_lo <= r["t"] <= win_hi]
    unassociated_entry = [r for r in unassociated if r["phase"].startswith("inside:entry:")]
    # Entry episodes without any Start inside the same entry interval:
    # verified absence of Start in that interval, independent of association.
    entry_start_phases = {r["phase"] for r in entry_inside_starts}
    entry_triggers_without_start = [r for r in trig_rows if r["phase"].startswith("inside:entry:") and r["phase"] not in entry_start_phases]

    lost_events = [e for e in events if "lost" in e["name"].lower() or "lost" in e["provider"].lower()]

    return {
        "variant": variant,
        "env_version": env.get("version"), "env_pid": env.get("pid"), "pid_match": pid_match,
        "variant_code": variant_code,
        "marker_coverage": coverage,
        "analytic_window_ms": [win_lo, win_hi],
        "events_total": len(events), "events_before_window": len(before), "events_after_window": len(after),
        "events_in_window": len(in_window),
        "stdout_cycles": len(cycles), "series_counts": series.get("counts"),
        "series_entry_started": series.get("entry_started"), "series_exit_ended": series.get("exit_ended"),
        "segment_count_deltas_summed": seg,
        "gc_start_total_in_trace": len(starts), "gc_stop_total": len(stops), "gc_triggered_total": len(triggers),
        "broken_start_stop_pairs_idx": broken_pairs,
        "planned_starts_inside": planned_inside,
        "entry_inside_starts": entry_inside_starts,
        "starts": start_rows,
        "triggers": trig_rows,
        "trigger_phase_summary": {lab: sum(1 for r in trig_rows if r["phase"] == lab) for lab in sorted({r["phase"] for r in trig_rows})},
        "unassociated_triggers_in_window": len(unassociated),
        "unassociated_triggers_inside_entry": len(unassociated_entry),
        "entry_triggers_without_start_in_interval": len(entry_triggers_without_start),
        "confirmed_associations": sum(1 for r in trig_rows if r["association_start_idx"] is not None),
        "lower_confirmed_unplanned_full_blocking": len(lower_unplanned),
        "lower_rows": lower_unplanned,
        "candidate_upper": None,
        "upper_established": False,
        "upper_reason": "no defensible upper bound: Triggered->Start identity is unconfirmed (no Count in Triggered payloads); counting triggers as separate collections could double-count planned episodes only if a Triggered and a following Start belong to the same collection, which is not established here; and coverage of collections that would emit neither Start nor Triggered (or be lost) is not proven by this trace",
        "lost_indicator_events": len(lost_events),
        "interval_count": len(intervals),
        "discrepancies": disc,
    }


def main():
    out = {}
    all_disc = []
    for variant, spec in CASES.items():
        r = analyze(variant, spec)
        out[variant] = r
        all_disc += r["discrepancies"]
    out["_discrepancies"] = all_disc
    out["_discrepancy_count"] = len(all_disc)
    (ROOT / "b11/analysis-b11.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")

    lines = ["# B11 analysis — совместная трасса (без вердикта)", ""]
    for variant, r in out.items():
        if variant.startswith("_"):
            continue
        lines += [
            f"## {variant}",
            f"- ENV version={r['env_version']} pid={r['env_pid']} pid_match={r['pid_match']} variantCode={r['variant_code']}",
            f"- markers: {r['marker_coverage']}",
            f"- analytic window ms: {r['analytic_window_ms']}; events total={r['events_total']} before={r['events_before_window']} after={r['events_after_window']} lost_indicators={r['lost_indicator_events']}",
            f"- stdout cycles={r['stdout_cycles']} SERIES counts={r['series_counts']} entry_started={r['series_entry_started']} exit_ended={r['series_exit_ended']}",
            f"- segment deltas summed: {r['segment_count_deltas_summed']}",
            f"- GC/Start={r['gc_start_total_in_trace']} GC/Stop={r['gc_stop_total']} GC/Triggered={r['gc_triggered_total']} broken_pairs={r['broken_start_stop_pairs_idx']}",
            f"- planned Starts inside POST={r['planned_starts_inside']['post']}/20 LIVE={r['planned_starts_inside']['live']}/1",
            f"- Starts strictly inside entry intervals: {len(r['entry_inside_starts'])}",
            f"- unassociated Triggered in window (no Count-match association): {r['unassociated_triggers_in_window']} (inside entry: {r['unassociated_triggers_inside_entry']}); entry triggers without any Start in the same entry interval: {r['entry_triggers_without_start_in_interval']}; confirmed associations: {r['confirmed_associations']}; trigger phases: {r['trigger_phase_summary']}",
            f"- lower confirmed unplanned full-blocking GC: {r['lower_confirmed_unplanned_full_blocking']}",
            f"- upper bound: candidate={r['candidate_upper']} upper_established={r['upper_established']} — {r['upper_reason']}",
            f"- Start phase labels: " + ", ".join(f"idx{row['idx']}/Count{row['Count']}={row['phase']}" for row in r["starts"]),
            "",
        ]
    lines.append(f"discrepancies={len(all_disc)}")
    for d in all_disc:
        lines.append(f"- {d}")
    (ROOT / "b11/analysis-b11.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 3 if all_disc else 0


if __name__ == "__main__":
    raise SystemExit(main())
