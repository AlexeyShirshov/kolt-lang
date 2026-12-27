#!/usr/bin/env python3
"""Diagnostic: for forced run r1, print top-delay calls with mapped
attempt interval and nearest pause windows (inner/outer)."""
import csv
from pathlib import Path
S43 = Path(__file__).resolve().parent
d = S43 / "runs/r1-forced"
def rows(p):
    with p.open() as s:
        return [r for r in csv.reader(s) if r]
events = rows(d / "events.csv")
markers = {int(tag): round(float(t) * 1e6) for name, t, tag in events if name == "Anchor"}
bounds = [(int(lo) - markers[int(tag)] - 2, int(hi) - markers[int(tag)] + 2)
          for tag, lo, hi in rows(d / "anchors.csv")]
elo, ehi = max(x[0] for x in bounds), min(x[1] for x in bounds)
brackets = [(int(lo) - int(c), int(hi) - int(c)) for phase, lo, c, hi in rows(d / "clocks.csv")]
clo, chi = max(x[0] for x in brackets), min(x[1] for x in brackets)
print(f"elo={elo} ehi={ehi} width={ehi-elo} clo={clo} chi={chi} width={chi-clo}")
windows = []
begin = None
for name, t, tid in events:
    t = round(float(t) * 1e6)
    if name == "GC/SuspendEEStop":
        begin = t
    elif name == "GC/RestartEEStart":
        windows.append((begin + elo, t + ehi, begin + ehi, t + elo))
        begin = None
for i, (oL, oR, L, R) in enumerate(windows):
    print(f"win{i}: outer=[{oL},{oR}] dur={oR-oL} inner=[{L},{R}] dur={R-L}")
calls = []
with (d / "calls.csv").open() as s:
    for row in csv.DictReader(s):
        calls.append((int(row["i"]), int(row["attempt_native_ns"]), int(row["entry_managed_ticks"])))
mid = (clo + chi) // 2
top = sorted(calls, key=lambda c: c[2] - (c[1] + mid), reverse=True)[:15]
for i, att, entry in top:
    alo, ahi = att + clo, att + chi
    rel = []
    for wi, (oL, oR, L, R) in enumerate(windows):
        if alo - 2000000 < oR and ahi + 2000000 > oL:
            rel.append(f"win{wi}: attLo-outerL={alo-oL} attHi-outerR={ahi-oR} attLo-L={alo-L} attHi-R={ahi-R} entry-R={entry-R} entry-outerR={entry-oR}")
    print(f"call i={i} delayPt={entry-(att+mid)} alo={alo} entry={entry} | " + ("; ".join(rel) if rel else "no window within 2ms"))
# distribution of delays > 1000ns
big = [c for c in calls if c[2] - (c[1] + mid) > 1000]
print(f"calls with delay>1000ns: {len(big)}; >100000ns: {sum(1 for c in calls if c[2]-(c[1]+mid)>100000)}")
span = calls[-1][2] - calls[0][1]
print(f"approx measured span ns (last entry - first attempt) = {span}")
