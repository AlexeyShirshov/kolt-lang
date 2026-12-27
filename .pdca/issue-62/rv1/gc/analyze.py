"""Recompute metrics from EventPipe CSV exports and captured probe buffers."""
import csv
import json
import math
from pathlib import Path
import re
import struct
from collections import defaultdict

ROOT = Path(__file__).resolve().parent / "attempts/1"


def rows(path):
    with path.open() as stream:
        return list(csv.reader(stream))


def stats(values):
    values.sort()
    if not values:
        return None
    return [values[math.ceil(len(values)*p)-1] for p in (.5, .99, 1)]


def summarize(d, n, impl):
    events = rows(d / "events.csv")
    markers = {int(tag): round(float(t)*1e6) for name, t, tag in events if name == "Anchor"}
    assert set(range(32)) <= markers.keys(), (d, markers)
    bounds = [(int(lo)-markers[int(tag)]-2, int(hi)-markers[int(tag)]+2)
              for tag, lo, hi in rows(d / "anchors.csv")]
    elo, ehi = max(x[0] for x in bounds), min(x[1] for x in bounds)
    assert elo <= ehi, (d, elo, ehi)
    brackets = [(int(lo)-int(c), int(hi)-int(c))
                for phase, lo, c, hi in rows(d / "clocks.csv")]
    clo, chi = max(x[0] for x in brackets), min(x[1] for x in brackets)
    assert len(brackets) == 128 and clo <= chi, (d, clo, chi)
    log = (d / "run.log").read_text()
    assert "frequency=1000000000;" in log and "allocated=0;" in log and log.endswith("exit=0\n"), d
    x, checksum, gen2 = re.search(r"x=(\d+); buffer=(\d+); allocated=0; gen2=(\d+)", log).groups()
    windows = []
    begin = None
    for name, t, tid in events:
        t = round(float(t)*1e6)
        if name == "GC/SuspendEEStop":
            assert begin is None, d
            begin = t
        if name == "GC/RestartEEStart":
            assert begin is not None and t >= begin, (d, begin, t)
            windows.append((begin+ehi+1, t+elo-1))
            begin = None
    assert begin is None, d
    if "-forced-" in d.name:
        assert windows and int(gen2) > 0, d
    batches = list(struct.iter_unpack("<" + "q"*(n//256+3), (d / "points.bin").read_bytes()))
    expected = min(150000, 134217728 // max(1,n))
    assert len(batches) == expected, (d, len(batches), expected)
    shift = (clo+chi)//2 if impl == "native" else 0
    t0, t1 = batches[0][0], batches[-1][1]
    windows = [(l,h) for l,h in windows if t0 < l < h < t1]
    gaps, duration, reentry = [], [], []
    hits = defaultdict(int)
    reentry_cross, completion_inside = [], []
    w = z = 0
    prev = None
    for start, end, *timestamps in batches:
        duration.append(end-start)
        if impl == "native":
            reentry.append(end-timestamps[-1]-shift)
            while z < len(windows) and windows[z][1] <= timestamps[-1]+chi:
                z += 1
            if z < len(windows) and timestamps[-1]+chi < windows[z][0] < end:
                reentry_cross.append(reentry[-1])
            if z < len(windows) and windows[z][0] < timestamps[-1]+clo and windows[z][1] < end:
                completion_inside.append(reentry[-1])
        for ts in timestamps[:-1]:
            t = ts+shift
            if prev is not None:
                assert t >= prev, (d, t, prev)
                gaps.append(t-prev)
            prev = t
            low, high = (ts+clo, ts+chi) if impl=="native" else (ts,ts)
            while w < len(windows) and windows[w][1] <= high:
                w += 1
            if w < len(windows) and windows[w][0] < low and high < windows[w][1]:
                hits[w] += 1
    seconds = (t1-t0)/1e9
    return dict(run=d.name, checksum=[x,checksum], batches=len(batches), gen2=int(gen2),
                first_ns=t0, last_ns=t1, event_offset_ns=[elo,ehi], native_offset_ns=[clo,chi],
                confirmed_windows=len(windows), windows_with_progress=len(hits),
                progress_points_in_windows=sum(hits.values()), probe_gaps_ns_p50_p99_max=stats(gaps),
                iterations_per_s=len(batches)*n/seconds,
                batch_ns_p50_p99_max=stats(duration), reentry_ns_p50_p99_max=stats(reentry),
                reentry_straddles_suspend=len(reentry_cross),
                completes_inside_resumes_after=len(completion_inside),
                inside_reentry_ns_p50_p99_max=stats(completion_inside),
                straddling_reentry_ns_p50_p99_max=stats(reentry_cross))


def main():
    data = []
    for rep in (1,2,3):
        for n in (0,256,4096,65536,1048576):
            checksums = set()
            for mode in ("control","forced"):
                m,c = (summarize(ROOT/f"r{rep}-{n}-{mode}-{impl}",n,impl)
                       for impl in ("managed","native"))
                for row in (m,c):
                    checksums.add(tuple(row["checksum"]))
                    row.update(rep=rep,n=n,mode=mode)
                c["batch_median_delta_native_minus_managed_ns"] = (
                    c["batch_ns_p50_p99_max"][0]-m["batch_ns_p50_p99_max"][0])
                data.extend((m,c))
            assert len(checksums) == 1, (rep,n,checksums)
    print(json.dumps(data,indent=2))


if __name__ == "__main__":
    main()
