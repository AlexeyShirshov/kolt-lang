#!/usr/bin/env python3
"""Step 45 independent verifier over SAVED artifacts (no product reruns).
Recomputes timing medians/quartiles/Delta bounds, denominators, checkpoint
trajectories, alloc/GC counts, python models, calibration; classify window
pairing + batch-class counts per cell; stampcost medians; metadata/IL/IR
facts and prior pins. Writes logs/verify-step45.log; exit 0 iff all PASS."""
import bisect, csv, hashlib, json, math, re, statistics, struct, subprocess, sys
from pathlib import Path
from collections import defaultdict

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S45 = WT / ".pdca/issue-104-105/rv1/step45"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOGS = S45 / "logs"
LOG = LOGS / "verify-step45.log"
lines, fails = [], []
def ck(cond, label):
    lines.append(f"{'PASS' if cond else 'FAIL'} {label}")
    if not cond:
        fails.append(label)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def quantile(v, q):
    v = sorted(v); n = len(v)
    pos = q * (n - 1); lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    return float(v[lo]) if lo == hi else float(v[lo]) * (1 - (pos - lo)) + float(v[hi]) * (pos - lo)
def med(v):
    return quantile(v, .5)
def rows_csv(path):
    with path.open() as s:
        return [r for r in csv.reader(s) if r]

BATCHES = [0, 16, 256, 4096, 16384, 65536]
ITERS = {0: 1000000, 16: 250000, 256: 40000, 4096: 2000, 16384: 500, 65536: 125}
COUNTS = {0: 1000000, 16: 1000000, 256: 500000, 4096: 60000, 16384: 15000, 65536: 4000}

# ---- pins ----
ck(sha(RV1 / "plan-step45-boundary.md") == "236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2", "frozen PLAN step45 hash")
for rel, want in [("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged")

# ---- IR bodies ----
def noncomment(p):
    return [ln for ln in Path(p).read_text().splitlines() if not ln.startswith(";")]
ck(noncomment(S45 / "src/kernel.ll") == noncomment(RV1 / "step41/src/kernel.ll"),
   "timing kernel.ll non-comment body == accepted step41 kernel.ll")
ck(noncomment(S45 / "src/kernel-stamped.ll") == noncomment(RV1 / "step42/src/kernel.ll"),
   "stamped kernel.ll non-comment body == accepted step42 kernel.ll")
ir = (S45 / "src/kernel.ll").read_text()
body = ir[ir.index("define i32 @batch"):]
ck("call" not in body, "timing kernel @batch body has no call instructions")
nmu = (LOGS / "nm-kernel-undefined.log").read_text()
nm_body = nmu.split("---\n")[1].split("---\n")[0].strip()
ck(nm_body == "", f"timing kernel.o no undefined symbols: {nm_body!r}")
nmc = (LOGS / "nm-kernel-classify-undefined.log").read_text()
ck("stamp" in nmc and "malloc" not in nmc and "free" not in nmc.split("---")[1],
   "classify kernel.o undefined symbols are only stamp (no allocator)")

# ---- metadata / IL ----
def line_with(sub, text):
    return next((ln for ln in text.splitlines() if sub in ln), "")
insp_t = (LOGS / "inspector-timing-host.log").read_text()
ck("method=NativeBatch rva=0" in line_with("method=NativeBatch ", insp_t) and "pinvokeImplBit2000=True" in line_with("method=NativeBatch ", insp_t),
   "timing inspector: NativeBatch PInvokeImpl rva=0")
ck("attrs=[]" in line_with("method=NativeBatch ", insp_t) and "suppress-typeref-count=0" in insp_t,
   "timing inspector: no Suppress attribute / typeref anywhere in timing host")
refl_t = line_with("refl method=NativeBatch ", insp_t)
ck("DllImportAttribute" in refl_t and "SuppressGCTransitionAttribute" not in refl_t,
   "timing reflection: NativeBatch ordinary DllImport, no SuppressGCTransition")
ilk = line_with("refl method=IlKernel ", insp_t)
ck("pinvokeImplBit2000=False" in ilk and "implflags=0x8 " in ilk,
   "timing reflection: IlKernel managed NoInlining (0x8), not PInvoke")
insp_c = (LOGS / "inspector-classify-host.log").read_text()
ck("method=NativeBatch rva=0" in line_with("method=NativeBatch ", insp_c) and "suppress-typeref-count=0" in insp_c,
   "classify inspector: NativeBatch ordinary PInvoke, suppress-typeref-count=0")
il_t = (LOGS / "il-inspect-timing.log").read_text()
ck(il_t.count("call uint32 Program::IlKernel") >= 3 and il_t.count("call uint32 Program::NativeBatch") >= 3,
   f"timing IL: IlKernel calls={il_t.count('call uint32 Program::IlKernel')} NativeBatch calls={il_t.count('call uint32 Program::NativeBatch')} (one per loop, no inlining)")

# ---- timing recomputation ----
timing = json.loads((LOGS / "analysis45-timing.json").read_text())
def parse_A(mode, ri):
    text = (S45 / "runsA" / f"{mode}-run{ri}" / "run.log").read_text().splitlines()
    i0 = next(i for i, ln in enumerate(text) if ln.startswith("path,"))
    body = []
    for ln in text[i0:]:
        if ln.startswith("# summary"):
            break
        body.append(ln)
    return list(csv.DictReader(body)), text
cal_nums = [int(ln) for ln in (LOGS / "calibration45.log").read_text().splitlines() if ln.strip().isdigit()]
ck(len(cal_nums) == 200000 and statistics.median(cal_nums) == timing["calibration"]["pair_median_ns"],
   f"calibration pair median {statistics.median(cal_nums)}ns n=200000")
for mode in ("control", "forced"):
    arows = []
    for ri in (1, 2):
        rr, _ = parse_A(mode, ri)
        arows.append(rr)
    alloc_nz = 0; gen_nz = {0: 0, 1: 0, 2: 0}; tot = 0
    for rr in arows:
        for r in rr:
            tot += 1
            if int(r["alloc1"]) - int(r["alloc0"]) != 0:
                alloc_nz += 1
            for g in (0, 1, 2):
                if int(r[f"gc{g}after"]) - int(r[f"gc{g}before"]) != 0:
                    gen_nz[g] += 1
    ao = timing["cells"][mode]["allocation_observation"]
    ck(tot == 1464 and ao["interval_rows"] == 1464 and ao["alloc_nonzero_rows"] == alloc_nz
       and ao["gc_delta_nonzero_rows_by_gen"] == {str(k): v for k, v in gen_nz.items()} or
       ao["gc_delta_nonzero_rows_by_gen"] == gen_nz,
       f"{mode} alloc/gen recompute rows={tot} alloc_nz={alloc_nz} gen_nz={gen_nz}")
    for b in BATCHES:
        vals = {}
        ok = True; mism = 0
        for ri, rr in enumerate(arows):
            by = {}
            for r in rr:
                if int(r["batch"]) == b:
                    by.setdefault(r["path"], {})[int(r["rep"])] = r
            for p in ("il", "pinvoke"):
                vals.setdefault(p, []).extend((int(r["t1"]) - int(r["t0"])) / int(r["iters"]) for r in by.get(p, {}).values())
            for rep in range(61):
                a = by["il"].get(rep); c = by["pinvoke"].get(rep)
                if a is None or c is None:
                    ok = False; continue
                if (a["x"], a["a0"], a["amid"], a["alast"]) != (c["x"], c["a0"], c["amid"], c["alast"]):
                    mism += 1
        cell = timing["cells"][mode]["batches"][str(b)]
        sil, spi = cell["il"], cell["pinvoke"]
        ok = ok and len(vals["il"]) == 122 and len(vals["pinvoke"]) == 122 \
            and abs(med(vals["il"]) - sil["p50"]) < 1e-9 and abs(quantile(vals["il"], .25) - sil["q1"]) < 1e-9 \
            and abs(quantile(vals["il"], .75) - sil["q3"]) < 1e-9 \
            and abs(med(vals["pinvoke"]) - spi["p50"]) < 1e-9 and abs(quantile(vals["pinvoke"], .25) - spi["q1"]) < 1e-9 \
            and abs(quantile(vals["pinvoke"], .75) - spi["q3"]) < 1e-9 \
            and cell["completed_batches_per_path"] == 122 * ITERS[b] \
            and abs(cell["delta_ns_per_batch"] - (spi["p50"] - sil["p50"])) < 1e-9 \
            and abs(cell["delta_interval_primary_ns"][0] - (spi["q1"] - sil["q3"])) < 1e-9 \
            and abs(cell["delta_interval_primary_ns"][1] - (spi["q3"] - sil["q1"])) < 1e-9 \
            and cell["checkpoint_mismatches_il_vs_pinvoke"] == mism == 0
        ck(ok, f"{mode} batch{b} recomputed medians/quartiles/Delta/denominators/checkpoints (Delta={cell['delta_ns_per_batch']:.3f}ns iv={cell['delta_interval_primary_ns']} sign={cell['sign_primary']})")
# timing verify model
a = [(((i + 1) * 2654435761) & 0xFFFFFFFF) ^ 0x9E3779B9 for i in range(4096)]
a = [v & 0xFFFFFFFF for v in a]
x = 0x12345678
for b in BATCHES:
    for _ in range(17):
        for i in range(b):
            j = i & 4095
            x = (((x ^ a[j]) * 1664525) + 1013904223) & 0xFFFFFFFF
            a[j] = x
h = 1469598103934665603
for v in a:
    h = ((h ^ v) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
model_t = {"x": x, "a0": a[0], "amid": a[2048], "alast": a[4095], "fnv": h}
ck(timing["python_model_timing"] == model_t and timing["verify_timing_matches_model"],
   f"timing verify == python model {model_t}")

# ---- classify recomputation (independent streamlined) ----
cls = json.loads((LOGS / "analysis45-classify.json").read_text())
cell_counts = defaultdict(lambda: {"no_overlap": 0, "overlap": 0, "uncertain": 0, "confirmed": 0, "pairs": 0, "runs": 0})
for d in sorted((S45 / "runsB").iterdir()):
    if not d.is_dir():
        continue
    m = re.match(r"r(\d+)-(\d+)-(control|forced)-(managed|native)$", d.name)
    rep, n, mode, impl = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
    count = COUNTS[n]; stride = n // 256 + 1
    events = rows_csv(d / "events.csv")
    markers = {int(tag): round(float(t) * 1e6) for name, t, tag in events if name == "Anchor"}
    bounds = [(int(lo) - markers[int(tag)] - 2, int(hi) - markers[int(tag)] + 2) for tag, lo, hi in rows_csv(d / "anchors.csv")]
    elo, ehi = max(v[0] for v in bounds), min(v[1] for v in bounds)
    raw = (d / "points.bin").read_bytes()
    batches = list(struct.iter_unpack("<" + "q" * (stride + 2), raw))
    assert len(batches) == count, d
    starts = [bb[0] for bb in batches]; ends = [bb[1] for bb in batches]
    wins = []; begin = None
    for name, t, tid in events:
        t = round(float(t) * 1e6)
        if name == "GC/SuspendEEStop":
            begin = t
        elif name == "GC/RestartEEStart":
            wins.append((begin + elo, begin + ehi, t + elo, t + ehi))
            begin = None
    t0, t1 = starts[0], ends[-1]
    key = f"{n}-{mode}-{impl}"
    cell_counts[key]["runs"] += 1
    cell_counts[key]["pairs"] += len(wins)
    cell_counts[key]["confirmed"] += sum(1 for (oL, L, R, oR) in wins if L < R and t0 < L and R < t1)
    clsarr = [0] * count
    for (oL, L, R, oR) in wins:
        if L < R:
            i0 = bisect.bisect_right(ends, L)
            for bi in range(i0, count):
                if starts[bi] >= R:
                    break
                if starts[bi] < R and ends[bi] > L:
                    clsarr[bi] = 1
    for (oL, L, R, oR) in wins:
        i0 = bisect.bisect_right(ends, oL)
        for bi in range(i0, count):
            if starts[bi] >= oR:
                break
            if clsarr[bi] == 0 and starts[bi] < oR and ends[bi] > oL:
                clsarr[bi] = 2
    cell_counts[key]["no_overlap"] += clsarr.count(0)
    cell_counts[key]["overlap"] += clsarr.count(1)
    cell_counts[key]["uncertain"] += clsarr.count(2)
ok_all = True
for key, cc in sorted(cell_counts.items()):
    c = cls["cells"][key]
    ok = cc["runs"] == c["runs"] and cc["pairs"] == c["suspend_pairs_total"] \
        and cc["confirmed"] == c["confirmed_windows_in_measured"] \
        and cc["no_overlap"] == c["batch_classes_pooled"]["no_overlap"] \
        and cc["overlap"] == c["batch_classes_pooled"]["overlap"] \
        and cc["uncertain"] == c["batch_classes_pooled"]["uncertain"]
    ok_all = ok_all and ok
    if not ok:
        lines.append(f"FAIL classify cell {key} recomputed={dict(cc)} json_classes={c['batch_classes_pooled']} confirmed={c['confirmed_windows_in_measured']}")
        fails.append(f"classify cell {key}")
ck(ok_all, f"classify per-cell pairs/confirmed/batch-class counts recomputed over {sum(v['runs'] for v in cell_counts.values())} runs (uncertain total={sum(v['uncertain'] for v in cell_counts.values())})")
ck(cls["determinism_same_x_buffer_per_n"] and cls["verify_matches_python_model"],
   "classify determinism + verify==python model (analyze side)")
# stampcost recompute (medians)
sc_ok = True
for n in BATCHES[1:]:
    by = defaultdict(list); blocks = None
    for i in (1, 2, 3):
        for ln in (LOGS / f"stampcost-{n}-{i}.log").read_text().splitlines():
            if ln.startswith("# stampcost"):
                blocks = int(dict(p.split("=") for p in ln.split()[1:] if "=" in p)["blockBatches"])
            pp = ln.split(",")
            if len(pp) == 7 and pp[0] in ("managed", "native"):
                by[(pp[0], int(pp[1]))].append((int(pp[4]) - int(pp[3])) / blocks)
    for impl in ("managed", "native"):
        jc = cls["stampcost"][str(n)]["cells"][impl]
        sc_ok = sc_ok and abs(statistics.median(by[(impl, 1)]) - jc["stamped_ns_per_batch"]["p50"]) < 1e-9 \
            and abs(statistics.median(by[(impl, 0)]) - jc["unstamped_ns_per_batch"]["p50"]) < 1e-9
ck(sc_ok, "stampcost stamped/unstamped medians recomputed per size/impl")

# ---- git compat ----
def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout
rc1, out1 = git("diff", "--name-only", "HEAD")
paths1 = [ln for ln in out1.splitlines() if ln.strip()]
rc2, out2 = git("status", "--porcelain")
untracked_bad = [ln for ln in out2.splitlines() if ln.startswith("??") and ".pdca/" not in ln]
ck(rc1 == 0 and all(p.startswith(".pdca/") for p in paths1) and not untracked_bad,
   f"compat vs HEAD: tracked={len(paths1)} all .pdca/, untracked_outside={untracked_bad}")
rc3, out3 = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD")
non_pdca = [p for p in out3.splitlines() if p.strip() and not p.startswith(".pdca/")]
ck(rc3 == 0 and not non_pdca, "compat cumulative vs task-start a35bd10c: delta confined to .pdca/")

lines.append(f"SUMMARY timing_control_signs={ {b: timing['cells']['control']['batches'][str(b)]['sign_primary'] for b in BATCHES} } "
             f"timing_forced_signs={ {b: timing['cells']['forced']['batches'][str(b)]['sign_primary'] for b in BATCHES} }")
lines.append(f"RESULT={'PASS' if not fails else 'FAIL'} checks={len(lines)-1} fails={len(fails)}")
LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if fails else 0)
