#!/usr/bin/env python3
"""Step 42 independent verifier: recomputes window/probe/comparable-interval
and stampcost metrics from raw run artifacts (fresh code, no import of
analyze42), checks metadata/IL evidence, equivalence vs a Python model,
driver exit records, compat vs task-start a35bd10, and prior-artifact hashes.
Prints PASS/FAIL per check; exit 1 if any FAIL."""
import csv, hashlib, json, math, re, struct, subprocess, sys
from pathlib import Path
from collections import defaultdict

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S42 = WT / ".pdca/issue-104-105/rv1/step42"
N, COUNT, STRIDE = 65536, 2048, 257
fails = []
npass = 0
def chk(cond, label):
    global npass
    if cond:
        npass += 1
        print(f"PASS {label}")
    else:
        fails.append(label)
        print(f"FAIL {label}")
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with open(p) as s:
        return [r for r in csv.reader(s) if r]
def median(v):
    v = sorted(v)
    return v[max(0, math.ceil(len(v) * .5) - 1)] if v else None
def git(*a):
    return subprocess.run(["git", *a], cwd=WT, capture_output=True, text=True).stdout

chk(git("rev-parse","--show-toplevel").strip() == str(WT), "git top-level")
chk(git("branch","--show-current").strip() == "experiment/104-105-native-async", "git branch")
chk(git("rev-parse","HEAD").strip() == "8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd", "git HEAD step41-closed")
chk(sha(S42/"../plan-step42-boundary.md") == "928d3f0ca77eaf76c87c7d5062d837918dab96d7af1abfd397d14b7a9ac3ff74", "plan42 sha256")
chk(sha(WT/".pdca/issue-104-105/rv1/step41/observation-step41.md") == "023a8646beb3aa92d1878d3da39a2724128146cd3df83a91a4c0c797636afc0b", "step41 observation unchanged")
for f in ("check-receipt-step1-ready.md", "scout-issue-104.md", "scout-issue-105.md"):
    chk((S42.parent/f).exists(), f"immutable original present {f}")
st = (WT/".pdca/status/issue-104-105.md").read_text(encoding="utf-8")
chk("### Step 42\n" in st and "N=42/r=1/n=1" in st and "105-GC-PROGRESS-1" in st, "status Step42 open record")
diffpaths = [l for l in git("diff","--name-only","a35bd10c25993937e578e981adc92c2c908fc7a4").splitlines() if l.strip()]
chk(diffpaths and all(p.startswith(".pdca/") for p in diffpaths), f"compat vs a35bd10 confined to .pdca/ ({len(diffpaths)} paths)")
porc = [l for l in git("status","--porcelain=v1").splitlines() if l.strip()]
chk(all(".pdca/" in l for l in porc), f"working tree confined to .pdca/ ({len(porc)} lines)")

# driver exit records
logfiles = sorted((S42/"logs").glob("*.log")) + sorted((S42/"runs").glob("*/*.log"))
exitless = []
for p in logfiles:
    if p.name.startswith("first-failed") or p.name in ("codegraph-attempt.log", "analysis42-summary.log", "analysis42-run.log", "verify-step42.log", "external-checkpoint-copy-freeze-step42.log"):
        continue
    txt = p.read_text(errors="replace")
    if not re.search(r"^exit=0\s*$", txt, re.M):
        exitless.append(str(p.relative_to(S42)))
chk(not exitless, f"all driver/run logs exit=0 (checked {len(logfiles)} files; nonconforming: {exitless[:4]})")
rundirs = sorted([d for d in (S42/"runs").iterdir() if d.is_dir()])
chk(len(rundirs) == 20, f"20 traced run dirs ({len(rundirs)})")
for d in rundirs:
    chk((d/"points.bin").stat().st_size == COUNT*(STRIDE+2)*8, f"points.bin size {d.name}")
    chk((d/"raw.nettrace").stat().st_size > 0, f"raw.nettrace nonempty {d.name}")
    chk("Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4" in (d/"run.log").read_text(), f"trace providers argv {d.name}")

# metadata + IL body evidence on the measured host.dll
insp = (S42/"logs/inspector-host.log").read_text()
chk("method=NativeBatch rva=0" in insp and "pinvokeImplBit2000=True" in insp.split("method=NativeBatch")[1].splitlines()[0], "inspector NativeBatch PInvokeImpl bit")
chk("suppress-typeref-count=0" in insp, "inspector suppress typeref count 0")
chk("method=ManagedKernel rva=0" not in insp, "inspector ManagedKernel is managed (rva!=0)")
il = (S42/"logs/il-inspect.log").read_text()
seg = il.split("ManagedKernel")[1].split("end of method Program::ManagedKernel")[0] if "ManagedKernel" in il else ""
chk("GetTimestamp" in seg and "1664525" in seg and "1013904223" in seg, "IL body ManagedKernel: recurrence constants + GetTimestamp marks")
chk((S42/"build/libgcprog.so").exists(), "libgcprog.so built artifact present")
chk("14.0.0" in (S42/"logs/env-opt-version.log").read_text(), "pinned LLVM opt 14 recorded")
chk("10.0.401" in (S42/"logs/env-dotnet-info.log").read_text(), "dotnet SDK 10.0.401 recorded")

# equivalence vs independent Python model
def model(n):
    a = [(j+17) & 0xFFFFFFFF for j in range(4096)]
    x = 1
    for _ in range(3):
        for i in range(n):
            j = i & 4095
            x = ((x ^ a[j]) * 1664525 + 1013904223) & 0xFFFFFFFF
            a[j] = x
    h = 0
    for v in a:
        h = (h*31 + v) & 0xFFFFFFFFFFFFFFFF
    return x, h
vok = True
seen = 0
for line in (S42/"logs/host-verify.log").read_text().splitlines():
    m = re.match(r"verify,(managed|native|native-unstamped),n=(\d+),x=(\d+),buffer=(\d+),marks=(\d+),expectedMarksPerCall=(\d+)", line)
    if m:
        seen += 1
        ex, eb = model(int(m.group(2)))
        if int(m.group(3)) != ex or int(m.group(4)) != eb:
            vok = False
        if m.group(1) != "native-unstamped" and int(m.group(5)) != int(m.group(6)):
            vok = False
chk(seen == 9 and vok, f"verify equivalence vs Python model (9 rows, seen={seen})")

# independent window/probe recomputation
def recompute(d):
    impl = "native" if d.name.endswith("-native") else "managed"
    events = rows(d/"events.csv")
    markers = {int(e[2]): round(float(e[1])*1e6) for e in events if e[0] == "Anchor"}
    bnds = [(int(lo)-markers[int(tag)]-2, int(hi)-markers[int(tag)]+2) for tag, lo, hi in rows(d/"anchors.csv")]
    elo, ehi = max(b[0] for b in bnds), min(b[1] for b in bnds)
    br = [(int(lo)-int(c), int(hi)-int(c)) for ph, lo, c, hi in rows(d/"clocks.csv")]
    clo, chi = max(b[0] for b in br), min(b[1] for b in br)
    batches = list(struct.iter_unpack("<"+"q"*(STRIDE+2), (d/"points.bin").read_bytes()))
    t0, t1 = batches[0][0], batches[-1][1]
    wins = []
    begin = None
    for nm, tt, _tid in events:
        tt = round(float(tt)*1e6)
        if nm == "GC/SuspendEEStop":
            begin = tt
        elif nm == "GC/RestartEEStart" and begin is not None:
            L, R = begin+ehi, tt+elo
            if L < R and t0 < L and R < t1:
                wins.append((L, R))
            begin = None
    probes = 0
    wp = 0
    for L, R in wins:
        c = 0
        for s0, e0, *stamps in batches:
            for ts in stamps:
                lo, hi = (ts+clo, ts+chi) if impl == "native" else (ts, ts)
                if L < lo and hi < R:
                    c += 1
        probes += c
        wp += 1 if c > 0 else 0
    m = re.search(r"x=(\d+); buffer=(\d+); allocated=(\d+); gen0=\d+->(\d+); gen1=\d+->(\d+); gen2=\d+->(\d+); forcedCalls=(\d+)",
                  (d/"run.log").read_text())
    return {"impl": impl, "mode": "forced" if "-forced-" in d.name else "control",
            "windows": len(wins), "with_progress": wp, "probes": probes,
            "evt_width": ehi-elo, "clk_width": chi-clo,
            "dur_p50": median([R-L for L, R in wins]),
            "x": int(m.group(1)), "buffer": int(m.group(2)), "alloc": int(m.group(3)),
            "gen_deltas": None, "forced_calls": int(m.group(7)),
            "gen2_after": int(m.group(6)), "t0": t0, "t1": t1,
            "marks_point": sorted((ts + ((clo+chi)//2 if impl=="native" else 0)) for _s, _e, *st in batches for ts in st)}
recs = [recompute(d) for d in rundirs]
analysis = json.loads((S42/"logs/analysis42.json").read_text()) if (S42/"logs/analysis42.json").exists() else None
chk(analysis is not None, "analysis42.json present")
cells = {}
for r in recs:
    cells.setdefault(f"{r['impl']}-{r['mode']}", []).append(r)
expect = {"native-forced": (444, 425, 51206), "managed-forced": (449, 0, 0),
          "native-control": (0, 0, 0), "managed-control": (0, 0, 0)}
for name, rs in sorted(cells.items()):
    tw = sum(r["windows"] for r in rs); twp = sum(r["with_progress"] for r in rs); tp = sum(r["probes"] for r in rs)
    ew, ewp, ep = expect[name]
    chk((tw, twp, tp) == (ew, ewp, ep), f"recomputed cell {name}: windows/with_progress/probes = {(tw,twp,tp)} expected {(ew,ewp,ep)}")
    if analysis:
        ac = analysis["cells"][name]
        chk(ac["confirmed_windows"] == tw and ac["windows_with_progress"] == twp and ac["probes_in_windows"] == tp,
            f"analysis42.json matches recomputation {name}")
    chk(max(r["evt_width"] for r in rs) <= 5000, f"{name} event-mapping width <=5us (max {max(r['evt_width'] for r in rs)} ns)")
    chk(max(r["clk_width"] for r in rs) <= 200, f"{name} native-clock width <=200ns (max {max(r['clk_width'] for r in rs)} ns)")
    chk(all(r["alloc"] == 0 for r in rs), f"{name} main-thread allocated delta 0 in all runs")
    if "forced" in name:
        chk(all(r["forced_calls"] > 0 for r in rs), f"{name} forced GC calls >0 every run")
    else:
        chk(all(r["forced_calls"] == 0 for r in rs), f"{name} forced calls ==0 (no-forced-GC control)")
chk(len({(r["x"], r["buffer"]) for r in recs}) == 1, "all 20 runs identical final x/buffer")
chk(analysis and analysis["forced_native_median_inner_dur_ns_D"] == 493454, "D (median forced-native inner duration) == 493454 ns")
D = 493454
import bisect
for name in ("native-control", "managed-control"):
    counts = []
    for r in cells[name]:
        lo = r["t0"]
        while lo + D <= r["t1"]:
            counts.append(bisect.bisect_left(r["marks_point"], lo+D) - bisect.bisect_left(r["marks_point"], lo))
            lo += D
    med = median(counts)
    ac = analysis["cells"][name]["probes_per_comparable_interval"]["p50"] if analysis else None
    chk(med == ac and med and med > 1000, f"comparable intervals {name}: recomputed probes/interval p50={med} vs analysis {ac}")
# stampcost recomputation
by = defaultdict(list); sc_xb = set()
for i in (1, 2, 3):
    for line in (S42/f"logs/stampcost-{i}.log").read_text().splitlines():
        p = line.split(",")
        if len(p) == 7 and p[0] in ("managed", "native"):
            by[(p[0], int(p[1]))].append((int(p[4])-int(p[3]))/(100*N))
            sc_xb.add((p[5], p[6]))
chk(len(sc_xb) == 1, "stampcost all rows identical final x/buffer after identical reset")
for impl in ("managed", "native"):
    s = median(by[(impl, 1)]); u = median(by[(impl, 0)])
    imp = analysis["stampcost"]["impact"][impl] if analysis else {}
    chk(abs(s - imp.get("median_ns_per_iter_stamped", -1)) < 1e-6 and abs(u - imp.get("median_ns_per_iter_unstamped", -1)) < 1e-6,
        f"stampcost medians recomputed {impl}: stamped={s:.6f} unstamped={u:.6f}")
print(f"SUMMARY pass={npass} fail={len(fails)}")
for f in fails:
    print(f"FAILED: {f}")
sys.exit(1 if fails else 0)
