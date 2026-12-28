#!/usr/bin/env python3
"""Debug check of uncertain-class logic on one saved run (r1-0-forced-native):
counts batch intervals intersecting the outer-but-not-inner edge band of the
first windows by a direct scan. Writes logs/diag-classify45.log."""
import csv, struct
from pathlib import Path
WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
d = WT / ".pdca/issue-104-105/rv1/step45/runsB/r1-0-forced-native"
LOG = WT / ".pdca/issue-104-105/rv1/step45/logs/diag-classify45.log"
def rows(p):
    with p.open() as s:
        return [r for r in csv.reader(s) if r]
events = rows(d / "events.csv")
markers = {int(tag): round(float(t) * 1e6) for name, t, tag in events if name == "Anchor"}
bounds = [(int(lo) - markers[int(tag)] - 2, int(hi) - markers[int(tag)] + 2) for tag, lo, hi in rows(d / "anchors.csv")]
elo, ehi = max(x[0] for x in bounds), min(x[1] for x in bounds)
lines = [f"run=r1-0-forced-native elo={elo} ehi={ehi} width={ehi - elo}"]
raw = (d / "points.bin").read_bytes()
batches = list(struct.iter_unpack("<qqq", raw))
lines.append(f"batches={len(batches)} first_start={batches[0][0]} last_end={batches[-1][1]}")
begin = None; wins = []
for name, t, tid in events:
    t = round(float(t) * 1e6)
    if name == "GC/SuspendEEStop":
        begin = t
    elif name == "GC/RestartEEStart":
        wins.append((begin + elo, begin + ehi, t + elo, t + ehi))
        begin = None
lines.append(f"windows_total={len(wins)}")
for wi, (oL, L, R, oR) in enumerate(wins[:5]):
    band = [(s, e) for s, e, _ in batches if s < L and e > oL and not (s < R and e > L)]
    inner = [(s, e) for s, e, _ in batches if s < R and e > L]
    lines.append(f"win{wi} outerL={oL} L={L} R={R} outerR={oR} inner_dur={R-L} band_only_batches={len(band)} inner_batches={len(inner)}")
    lines.append(f"  band_sample={band[:3]} inner_sample={inner[:3]}")
# global direct count of uncertain batches over all windows
unc = 0; ovl = 0
starts = [b[0] for b in batches]; ends = [b[1] for b in batches]
import bisect
for (oL, L, R, oR) in wins:
    i0 = bisect.bisect_right(ends, oL)
    for bi in range(i0, len(batches)):
        if starts[bi] >= oR:
            break
        if starts[bi] < R and ends[bi] > L:
            ovl += 1
        elif starts[bi] < oR and ends[bi] > oL:
            unc += 1
lines.append(f"direct_scan_all_windows counted_overlap_batch_window_pairs={ovl} band_only_batch_window_pairs={unc}")
LOG.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
