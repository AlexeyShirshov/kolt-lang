#!/usr/bin/env python3
"""B12 analyzer: final memory matrix (wrapper logs seq616-687), final
example (seq613), and pre-existing B7 GC/HeapStats trace evidence.

Reads only primary wrapper logs + manifest under the rv3 ledger.
Corrective note (CHECK round1, keys B12.3-hwm-monotonicity /
B12.4-approx-lower-bound): sampled maxima of the approximate
GetTotalMemory(false) estimator are reported as approximate sampled
maxima only — no one-sided error is proven, so they establish no
numeric lower bound for the true occupied-bytes maximum. Refreshed
PeakWorkingSet64/VmHWM readings are sampled process readings at their
read instants, not an exact monotone lifetime maximum (decrease
observed in raw seq618 logs; see wssnap_decrease_stats). Historical
raw field names (e.g. SERIES mem_observed_max_lowerbound) are kept
verbatim from the probe logs and do not by themselves establish any
bound. GC.GetGCMemoryInfo().Index identifies the returned snapshot in
the log line it appears on; no universal relationship between
CollectionCount deltas and returned Index deltas is assumed anywhere
in this analysis (both are reported as observed, per process).
Exit 3 iff structural discrepancies are found; exit 0 otherwise.
"""
import json, re, sys
from pathlib import Path


def _find_rv3():
    here = Path(__file__).resolve()
    for anc in [here, *here.parents]:
        for cand in (anc, anc / ".pdca/issues-110-111/rv3"):
            if (cand / "logs").is_dir() and (cand / "runs.jsonl").exists():
                return cand
    return here.parents[1]


RV3 = _find_rv3()
B12 = RV3 / "b12"
MANIFEST = RV3 / "runs.jsonl"

CELLS = [(4096, 1, "forced"), (4096, 1, "noforced"),
         (4096, 4, "forced"), (4096, 4, "noforced"),
         (8192, 1, "forced"), (8192, 1, "noforced"),
         (8192, 4, "forced"), (8192, 4, "noforced")]
VARIANTS = ["stock", "perwindow", "amortized"]
EXPECTED = {(rep, v, s, w, r) for rep in (1, 2, 3) for v in VARIANTS
            for (s, w, r) in CELLS}
RUN_RE = re.compile(r"^B12-N12-r1-n1-\d+-m-r([123])-(stock|perwindow|amortized)-(\d+)-w(\d+)-(forced|noforced)$")
RU_RE = re.compile(r"Maximum resident set size \(kbytes\): (\d+)")


def kv(line):
    out = {}
    for tok in line.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
    return out


def i(d, k, default=None):
    try:
        return int(d[k].replace(",", ""))
    except Exception:
        try:
            return int(d[k])
        except Exception:
            return default


def parse_log(path):
    text = path.read_text(errors="replace")
    env, series, snaps, wssnaps = {}, {}, [], []
    counts = {"ROUND": 0, "WORKER": 0, "WORKER_SERIES": 0, "ATTEMPT": 0}
    for line in text.splitlines():
        if line.startswith("ENV "):
            env = kv(line)
        elif line.startswith("SERIES "):
            series = kv(line)
        elif line.startswith("SNAP "):
            snaps.append(kv(line))
        elif line.startswith("WSSNAP "):
            wssnaps.append(kv(line))
        else:
            for pref in counts:
                if line.startswith(pref + " "):
                    counts[pref] += 1
    m = RU_RE.search(text)
    ru = int(m.group(1)) * 1024 if m else None
    return env, series, snaps, wssnaps, counts, ru, text


def main():
    discrepancies = []
    records = [json.loads(l) for l in MANIFEST.read_text().splitlines() if l.strip()]
    completed = {r["run_id"]: r for r in records
                 if r.get("state") == "COMPLETED" and r.get("run_id", "").startswith("B12-")}
    matrix = {}
    for run_id, rec in completed.items():
        m = RUN_RE.match(run_id)
        if not m:
            continue
        rep, variant, size, workers, regime = (int(m.group(1)), m.group(2),
                                               int(m.group(3)), int(m.group(4)), m.group(5))
        key = (rep, variant, size, workers, regime)
        if key in matrix:
            discrepancies.append(f"duplicate config rep={rep} {variant} {size} w{workers} {regime}: {run_id} vs {matrix[key]['run_id']}")
        log_rel = rec.get("log", "")
        log_path = RV3.parent.parent.parent / log_rel if False else None
        # log path in manifest is relative to worktree root; RV3 is
        # <root>/.pdca/issues-110-111/rv3, so root = RV3.parents[2]
        root = RV3.parents[2]
        log_path = root / log_rel
        entry = {"run_id": run_id, "seq": rec.get("seq"), "exit_status": rec.get("exit_status"),
                 "log": log_rel, "rep": rep, "variant": variant, "array_len": size,
                 "workers": workers, "regime": regime}
        matrix[key] = entry
        if rec.get("exit_status") != 0:
            discrepancies.append(f"run {run_id} seq={rec.get('seq')} exit_status={rec.get('exit_status')}")
        if not log_path.exists():
            discrepancies.append(f"missing log for {run_id}: {log_rel}")
            continue
        env, series, snaps, wssnaps, counts, ru, _text = parse_log(log_path)
        entry["env"] = env
        entry["line_counts"] = counts
        entry["ru_maxrss_bytes"] = ru
        entry["series"] = series
        workers_n = workers
        if i(series, "bad_total") != 0:
            discrepancies.append(f"{run_id} bad_total={series.get('bad_total')}")
        if counts["ROUND"] != 26 or counts["WORKER"] != workers_n * 26 or counts["WORKER_SERIES"] != workers_n:
            discrepancies.append(f"{run_id} line counts ROUND={counts['ROUND']}/26 WORKER={counts['WORKER']}/{workers_n*26} WORKER_SERIES={counts['WORKER_SERIES']}/{workers_n}")
        if i(series, "snaps_count") != len(snaps) or len(snaps) != 158:
            discrepancies.append(f"{run_id} snaps_count series={series.get('snaps_count')} parsed={len(snaps)} expected=158")
        if i(series, "wssnaps_count") != len(wssnaps) or len(wssnaps) != 22:
            discrepancies.append(f"{run_id} wssnaps_count series={series.get('wssnaps_count')} parsed={len(wssnaps)} expected=22")
        if env.get("pid") and series.get("pid") and env["pid"] != series["pid"]:
            discrepancies.append(f"{run_id} pid mismatch env={env.get('pid')} series={series.get('pid')}")
        label_counts = {}
        for s in snaps:
            label_counts[s.get("label")] = label_counts.get(s.get("label"), 0) + 1
        expected_labels = {"baseline": 1, "final": 1, "start": 26, "beforeentry": 26,
                           "afterentry": 26, "afterwindow": 26, "afterexit": 26, "afterpost": 26}
        if label_counts != expected_labels:
            discrepancies.append(f"{run_id} snap label counts {label_counts} != {expected_labels}")
        measured = [s for s in snaps if s.get("warmup") == "0"]
        if measured:
            best = max(measured, key=lambda s: i(s, "total_mem_false", -1))
            entry["snap_total_mem_max_measured"] = i(best, "total_mem_false")
            entry["snap_total_mem_max_at"] = {"label": best.get("label"), "cycle": i(best, "cycle"),
                                              "tick": i(best, "tick"), "gc_index_returned": i(best, "gc_index")}
            entry["max_heap_size_bytes_returned_measured"] = max(i(s, "heap_size_bytes", -1) for s in measured)
            entry["max_total_committed_returned_measured"] = max(i(s, "total_committed_bytes", -1) for s in measured)
            entry["distinct_gc_index_returned_measured"] = sorted({i(s, "gc_index") for s in measured})
            finals = [s for s in snaps if s.get("label") == "final"]
            if finals:
                f = finals[0]
                entry["final_returned_gc_index"] = i(f, "gc_index")
                entry["final_returned_gc_generation"] = i(f, "gc_generation")
                entry["final_returned_heap_size_bytes"] = i(f, "heap_size_bytes")
                entry["final_returned_total_committed_bytes"] = i(f, "total_committed_bytes")
                entry["final_total_mem_false"] = i(f, "total_mem_false")
        ws_final = [w for w in wssnaps if w.get("label") == "final"]
        if ws_final:
            w = ws_final[0]
            entry["peak_ws_final_refresh"] = i(w, "peak_ws_refresh")
            entry["ws_final_refresh"] = i(w, "ws_refresh")
            entry["vmhwm_final"] = i(w, "vmhwm_bytes")
            entry["vmrss_final"] = i(w, "vmrss_bytes")
            if entry["peak_ws_final_refresh"] is not None and entry["vmhwm_final"] is not None:
                entry["peak_minus_vmhwm"] = entry["peak_ws_final_refresh"] - entry["vmhwm_final"]
            if entry["peak_ws_final_refresh"] is not None and ru is not None:
                entry["peak_minus_ru_maxrss"] = entry["peak_ws_final_refresh"] - ru
        dec_peak = dec_hwm = 0
        dec_example = None
        for a, b in zip(wssnaps, wssnaps[1:]):
            if i(b, "peak_ws_refresh", 0) < i(a, "peak_ws_refresh", 0):
                dec_peak += 1
                if dec_example is None:
                    dec_example = {"from_label_cycle": f"{a.get('label')}/{a.get('cycle')}",
                                   "to_label_cycle": f"{b.get('label')}/{b.get('cycle')}",
                                   "peak_from": i(a, "peak_ws_refresh"), "peak_to": i(b, "peak_ws_refresh"),
                                   "vmhwm_from": i(a, "vmhwm_bytes"), "vmhwm_to": i(b, "vmhwm_bytes")}
            if i(b, "vmhwm_bytes", 0) < i(a, "vmhwm_bytes", 0):
                dec_hwm += 1
        entry["wssnap_peak_decrease_pairs"] = dec_peak
        entry["wssnap_vmhwm_decrease_pairs"] = dec_hwm
        entry["wssnap_first_decrease_example"] = dec_example
        entry["series_mem_observed_max_lowerbound"] = i(series, "mem_observed_max_lowerbound")
        entry["series_alloc_delta_measured"] = i(series, "alloc_delta_measured")

    missing = EXPECTED - set(matrix.keys())
    extra = set(matrix.keys()) - EXPECTED
    if missing:
        discrepancies.append(f"missing configs: {sorted(missing)}")
    if extra:
        discrepancies.append(f"extra configs: {sorted(extra)}")

    # Observed returned-snapshot behaviour in these processes only:
    # adjacent measured snapshot pairs, classified by query-time counts
    # and alloc movement vs thegc_index returned in each snapshot.
    pair_stats = {"pairs": 0, "counts_same_index_same_alloc_up": 0,
                  "counts_changed_index_same": 0, "counts_same_index_changed": 0}
    pair_examples = []
    for key in sorted(matrix.keys()):
        e = matrix[key]
        # re-parse only snaps measured sequence from stored log
        root = RV3.parents[2]
        log_path = root / e["log"]
        if not log_path.exists():
            continue
        _env, _series, snaps, _w, _c, _ru, _t = parse_log(log_path)
        meas = [s for s in snaps if s.get("warmup") == "0"]
        for a, b in zip(meas, meas[1:]):
            pair_stats["pairs"] += 1
            cs = (a.get("counts") == b.get("counts"))
            isame = (a.get("gc_index") == b.get("gc_index"))
            alloc_up = i(b, "alloc_approx", 0) > i(a, "alloc_approx", 0)
            if cs and isame and alloc_up:
                pair_stats["counts_same_index_same_alloc_up"] += 1
                if len(pair_examples) < 5:
                    pair_examples.append({"config": f"{e['variant']}/{e['array_len']}/w{e['workers']}/{e['regime']} rep{e['rep']}",
                                          "from": a.get("label"), "to": b.get("label"),
                                          "cycle_from": a.get("cycle"), "cycle_to": b.get("cycle"),
                                          "alloc_delta": i(b, "alloc_approx", 0) - i(a, "alloc_approx", 0),
                                          "total_mem_delta": i(b, "total_mem_false", 0) - i(a, "total_mem_false", 0),
                                          "gc_index_returned": a.get("gc_index")})
            if (not cs) and isame:
                pair_stats["counts_changed_index_same"] += 1
            if cs and (not isame):
                pair_stats["counts_same_index_changed"] += 1

    # Final example (seq613 by run_id pattern)
    example = {}
    for run_id, rec in completed.items():
        if "final-example" in run_id:
            root = RV3.parents[2]
            log_path = root / rec.get("log", "")
            if log_path.exists():
                text = log_path.read_text(errors="replace")
                m = RU_RE.search(text)
                example = {"run_id": run_id, "seq": rec.get("seq"),
                           "exit_status": rec.get("exit_status"), "log": rec.get("log"),
                           "ru_maxrss_bytes": int(m.group(1)) * 1024 if m else None}
                for line in text.splitlines():
                    if line.startswith("EXAMPLE_CHECK "):
                        example.setdefault("checks", []).append(kv(line))
                    elif line.startswith("EXAMPLE_PEAKWS "):
                        example["peakws"] = kv(line)
                    elif line.startswith("EXAMPLE_API "):
                        example["api_line"] = line
                    elif line.startswith("EXAMPLE_PRECISE "):
                        example["precise"] = kv(line)
                    elif line.startswith("EXAMPLE_LIVE "):
                        example["live"] = kv(line)
            break
    if not example:
        discrepancies.append("final example run not found")

    # Pre-existing B7 GC/HeapStats evidence (tried source, GC-boundary points)
    heapstats = {"files": 0, "events": 0}
    trace_dir = RV3 / "b7" / "trace"
    if trace_dir.is_dir():
        for p in sorted(trace_dir.glob("*-parsed.tsv")):
            n = 0
            for line in p.read_text(errors="replace").splitlines():
                if "\tGC/HeapStats\t" in line:
                    n += 1
            heapstats["files"] += 1
            heapstats["events"] += n
    else:
        heapstats["note"] = "b7/trace parsed TSV dir not present"
    heapstats["scope"] = "existing accepted B7 traced processes; GC/HeapStats at end of each GC (GC-boundary points only)"

    # Per-config aggregates across reps
    configs = {}
    for (rep, variant, size, workers, regime) in sorted(EXPECTED):
        reps = [matrix[(rep, variant, size, workers, regime)] for rep in (1, 2, 3)
                if (rep, variant, size, workers, regime) in matrix]
        def rng(field):
            vals = [r.get(field) for r in reps if r.get(field) is not None]
            return [min(vals), max(vals)] if vals else None
        configs[f"{variant}/{size}/w{workers}/{regime}"] = {
            "reps": reps,
            "alloc_delta_measured_range": rng("series_alloc_delta_measured"),
            "snap_total_mem_max_measured_range": rng("snap_total_mem_max_measured"),
            "series_mem_lb_range": rng("series_mem_observed_max_lowerbound"),
            "max_heap_size_returned_measured_range": rng("max_heap_size_bytes_returned_measured"),
            "peak_ws_final_range": rng("peak_ws_final_refresh"),
            "vmhwm_final_range": rng("vmhwm_final"),
            "ru_maxrss_range": rng("ru_maxrss_bytes"),
            "peak_minus_vmhwm_range": rng("peak_minus_vmhwm"),
            "peak_minus_ru_range": rng("peak_minus_ru_maxrss"),
            "final_gc_index_returned_per_rep": [r.get("final_returned_gc_index") for r in reps],
        }

    dec_totals = {"peak_decrease_pairs_total": sum(e.get("wssnap_peak_decrease_pairs", 0) for e in matrix.values()),
                  "vmhwm_decrease_pairs_total": sum(e.get("wssnap_vmhwm_decrease_pairs", 0) for e in matrix.values()),
                  "processes_with_peak_decrease": sum(1 for e in matrix.values() if e.get("wssnap_peak_decrease_pairs", 0) > 0),
                  "processes_with_vmhwm_decrease": sum(1 for e in matrix.values() if e.get("wssnap_vmhwm_decrease_pairs", 0) > 0),
                  "examples": [{"config": f"{e['variant']}/{e['array_len']}/w{e['workers']}/{e['regime']} rep{e['rep']} seq{e.get('seq')}",
                                **e["wssnap_first_decrease_example"]} for e in matrix.values() if e.get("wssnap_first_decrease_example")][:5]}
    result = {"discrepancies": discrepancies, "matrix_processes": len(matrix),
              "wssnap_decrease_stats": dec_totals,
              "historical_field_name_note": "series_mem_observed_max_lowerbound / series_mem_lb_range keep the B7 probe SERIES field name verbatim from raw logs; despite the name they are maxima of approximate GetTotalMemory(false) estimates and establish no lower bound for the true occupied-bytes maximum (corrective: B12.4-approx-lower-bound).",
              "seq_range": [min((e["seq"] for e in matrix.values() if e.get("seq") is not None), default=None),
                            max((e["seq"] for e in matrix.values() if e.get("seq") is not None), default=None)],
              "pair_stats_measured_adjacent": pair_stats, "pair_examples": pair_examples,
              "example": example, "b7_heapstats_evidence": heapstats, "configs": configs}
    (B12 / "analysis-b12.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")

    def fmt_range(r):
        return "n/a" if not r else f"{r[0]}..{r[1]}"

    md = ["# B12 analysis (generated by Analysis/analyze_b12.py)", "",
          f"Matrix processes: {len(matrix)} (seq {result['seq_range'][0]}-{result['seq_range'][1]}), "
          f"discrepancies: {len(discrepancies)}", "",
          "All byte values are exact per-process observations from wrapper logs. "
          "`snap_total_mem_max_measured` and the historical `series_mem_lb` field are maxima of "
          "approximate GetTotalMemory(false) estimates sampled at snapshot points: approximate sampled "
          "maxima only, NOT proven lower bounds for the true occupied-bytes maximum (no one-sided "
          "error is established), and never exact peaks. `PeakWS`/`VmHWM` entries are sampled process "
          "working-set readings at their read instants (final in-probe read is before join/print and "
          "termination; startup/warmup/shared pages included; not a managed peak, and not an exact "
          "monotone lifetime maximum — decreases between successive refreshed reads occur in these "
          "raw logs, see wssnap_decrease_stats).", ""]
    md.append("## Per configuration (3 reps; ranges are min..max across reps, bytes)")
    md.append("")
    md.append("| config | alloc_delta_measured | snap_total_mem_max_measured (approx sampled max) | series round-end approx sampled max (historical field name) | returned heap_size max (measured) | PeakWS final sampled reading | VmHWM final sampled reading | ru_maxrss at termination | PeakWS-VmHWM | final returned gc_index per rep |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for name in sorted(configs):
        c = configs[name]
        md.append(f"| {name} | {fmt_range(c['alloc_delta_measured_range'])} | {fmt_range(c['snap_total_mem_max_measured_range'])} | "
                  f"{fmt_range(c['series_mem_lb_range'])} | {fmt_range(c['max_heap_size_returned_measured_range'])} | "
                  f"{fmt_range(c['peak_ws_final_range'])} | {fmt_range(c['vmhwm_final_range'])} | {fmt_range(c['ru_maxrss_range'])} | "
                  f"{fmt_range(c['peak_minus_vmhwm_range'])} | {','.join(str(x) for x in c['final_gc_index_returned_per_rep'])} |")
    md.append("")
    md.append("## Adjacent measured snapshot pairs (observed in these processes only)")
    md.append("")
    md.append(f"- pairs: {pair_stats['pairs']}")
    md.append(f"- counts unchanged, returned gc_index unchanged, alloc_approx up: {pair_stats['counts_same_index_same_alloc_up']}")
    md.append(f"- counts changed, returned gc_index unchanged: {pair_stats['counts_changed_index_same']}")
    md.append(f"- counts unchanged, returned gc_index changed: {pair_stats['counts_same_index_changed']}")
    md.append("- `Index` identifies the returned snapshot; no universal counts-to-Index relationship is assumed.")
    for ex in pair_examples:
        md.append(f"- example {ex['config']} {ex['from']}->{ex['to']} cycles {ex['cycle_from']}->{ex['cycle_to']} alloc_delta={ex['alloc_delta']} total_mem_delta={ex['total_mem_delta']} returned_gc_index={ex['gc_index_returned']}")
    md.append("")
    md.append("## Successive WSSNAP readings (observed in these processes only)")
    md.append("")
    md.append(f"- refreshed PeakWS decrease pairs (adjacent WSSNAP reads, same process): {dec_totals['peak_decrease_pairs_total']} in {dec_totals['processes_with_peak_decrease']} processes")
    md.append(f"- VmHWM decrease pairs: {dec_totals['vmhwm_decrease_pairs_total']} in {dec_totals['processes_with_vmhwm_decrease']} processes")
    md.append("- A decrease between successive refreshed readings is the measured counterexample to treating either returned value as an exact monotone lifetime maximum in these processes; no cause is asserted.")
    for ex in dec_totals["examples"]:
        md.append(f"- example {ex['config']} {ex['from_label_cycle']}->{ex['to_label_cycle']} peak {ex['peak_from']}->{ex['peak_to']} vmhwm {ex['vmhwm_from']}->{ex['vmhwm_to']}")
    md.append("")
    md.append("## Final example")
    md.append("")
    md.append(f"- run: {example.get('run_id')} seq={example.get('seq')} exit={example.get('exit_status')} ru_maxrss_bytes={example.get('ru_maxrss_bytes')}")
    md.append(f"- precise: {example.get('precise')}")
    md.append(f"- peakws: {example.get('peakws')}")
    md.append(f"- api: {example.get('api_line')}")
    md.append("")
    md.append(f"B7 GC/HeapStats evidence: files={heapstats['files']} events={heapstats['events']} ({heapstats.get('scope','')})")
    md.append("")
    if discrepancies:
        md.append("## Discrepancies")
        for d in discrepancies:
            md.append(f"- {d}")
    (B12 / "analysis-b12.md").write_text("\n".join(md) + "\n")
    print(f"ANALYSIS_{'FAIL' if discrepancies else 'PASS'} discrepancies={len(discrepancies)} matrix={len(matrix)}")
    for d in discrepancies[:20]:
        print("DISCREPANCY", d)
    return 3 if discrepancies else 0


if __name__ == "__main__":
    raise SystemExit(main())
