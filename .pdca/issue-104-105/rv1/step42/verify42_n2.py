#!/usr/bin/env python3
"""Step 42 corrective n=2 verifier (saved artifacts only, no reruns of the
timing series): independently recomputes rigorous per-window iteration
bounds + no-mark adjacency proof from runs/*/points.bin+events+anchors+
clocks, cross-checks endpoint CSV, corrected numerics in observation/
do-report against machine outputs, kernel hashes unchanged, n=1 snapshots,
compat vs a35bd10. Exit 1 on any FAIL."""
import csv, hashlib, math, re, struct, subprocess, sys
from collections import defaultdict
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S42 = WT / ".pdca/issue-104-105/rv1/step42"
N, COUNT, STRIDE = 65536, 2048, 257
MARK_ITERS = [256 * (k + 1) for k in range(256)] + [N]
fails, npass = [], 0
def chk(cond, label):
    global npass
    if cond:
        npass += 1; print(f"PASS {label}")
    else:
        fails.append(label); print(f"FAIL {label}")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with open(p) as s: return [r for r in csv.reader(s) if r]
def git(*a): return subprocess.run(["git", *a], cwd=WT, capture_output=True, text=True).stdout
def median(v):
    v = sorted(v); return v[math.ceil(len(v) * .5) - 1] if v else None
def quantile(v, p):
    v = sorted(v); return v[max(0, math.ceil(len(v) * p) - 1)]

chk(git("rev-parse", "--show-toplevel").strip() == str(WT), "git top-level")
chk(git("rev-parse", "HEAD").strip() == "8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd", "git HEAD unchanged (no kernel/timing commit)")
chk(sha(S42 / "src/kernel.ll") == "a3759598f7343ffd6ff8571ee3a8de896d73cb19114381ad3a134896f72bee4a", "kernel.ll unchanged from n=1")
chk(sha(S42 / "src/stamp.c") == "949a56846a6b16a5511749259c47d36d4605372cd12f2156ae3a661ec8e04263", "stamp.c unchanged from n=1")
chk(sha(S42 / "host/Program.cs") == "587539bd521916fbb242981f861aa26d85222e7f5e1772d6b62a1e949ac5492d", "host Program.cs unchanged from n=1")
chk(sha(S42 / "logs/analysis42.json") == "ad39a6f196085ec565e19ce46d4b10df4e5cc6a74e463c62219b4f7c72dc6652", "original analysis42.json preserved unchanged")
chk(sha(S42 / "n1-snapshots/observation-step42.md") == "34ed7738b087af5310e87a2ad880751189c24bb002d1c867bf79d77e56e4edee", "n=1 observation snapshot preserved")
chk(sha(S42 / "n1-snapshots/manifest.log") == "2cdcff8625f0c18aebcad938ff1d1a888a8bf5bdd0036cde67891b7defcc06db", "n=1 snapshot manifest pin")
st = (WT / ".pdca/status/issue-104-105.md").read_text(encoding="utf-8")
for k in ("step42-no-mark-classification", "step42-iteration-bound-endpoints", "step42-report-numeric-consistency"):
    chk(k in st, f"status records key {k}")
chk("Attempt: 2/3" in st and "corrective DO at n=2 started" in st, "status attempt advanced to 2/3")
diffpaths = [l for l in git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4").splitlines() if l.strip()]
chk(diffpaths and all(p.startswith(".pdca/") for p in diffpaths), f"compat vs a35bd10 confined to .pdca/ ({len(diffpaths)} paths)")

def load(d):
    events = rows(d / "events.csv")
    markers = {int(e[2]): round(float(e[1]) * 1e6) for e in events if e[0] == "Anchor"}
    b = [(int(lo) - markers[int(t)] - 2, int(hi) - markers[int(t)] + 2) for t, lo, hi in rows(d / "anchors.csv")]
    elo, ehi = max(x[0] for x in b), min(x[1] for x in b)
    br = [(int(lo) - int(c), int(hi) - int(c)) for _p, lo, c, hi in rows(d / "clocks.csv")]
    clo, chi = max(x[0] for x in br), min(x[1] for x in br)
    batches = list(struct.iter_unpack("<" + "q" * (STRIDE + 2), (d / "points.bin").read_bytes()))
    t0, t1 = batches[0][0], batches[-1][1]
    wins, begin = [], None
    for nm, tt, _t in events:
        tt = round(float(tt) * 1e6)
        if nm == "GC/SuspendEEStop": begin = tt
        elif nm == "GC/RestartEEStart" and begin is not None:
            L, R = begin + ehi, tt + elo
            if L < R and t0 < L and R < t1: wins.append((L, R))
            begin = None
    impl = "native" if d.name.endswith("-native") else "managed"
    marks = [[(ts + clo, ts + chi) if impl == "native" else (ts, ts) for ts in stx] for _s, _e, *stx in batches]
    return d.name, impl, ("forced" if "-forced-" in d.name else "control"), elo, ehi, clo, chi, batches, marks, wins

runs = [load(d) for d in sorted((S42 / "runs").iterdir()) if d.is_dir()]
chk(len(runs) == 20, "20 saved traced runs present")
widths = {}
for name, impl, mode, elo, ehi, clo, chi, *_ in runs:
    widths.setdefault(f"{impl}-{mode}", []).append((ehi - elo, chi - clo))
expect_w = {"native-forced": (1449, 40), "managed-forced": (1440, 40), "native-control": (1440, 40), "managed-control": (1455, 40)}
for cell, (ew, cw) in sorted(expect_w.items()):
    chk(max(x[0] for x in widths[cell]) == ew and max(x[1] for x in widths[cell]) == cw, f"clock maxima {cell} event={ew} clock={cw} recomputed")

def rigorous_lb(batches, marks, L, R):
    total = 0
    for bi, (bs, be, *_s) in enumerate(batches):
        if not (be > L and bs < R): continue
        comp_r = N if be <= R else max([MARK_ITERS[k] for k, (lo, hi) in enumerate(marks[bi]) if hi < R], default=0)
        if bs >= L: comp_l = 0
        else:
            later = [MARK_ITERS[k] for k, (lo, hi) in enumerate(marks[bi]) if lo > L]
            comp_l = min(later) if later else N
        total += max(0, comp_r - comp_l)
    return total

nf_lbs, nf_wm, one_mark = [], [], []
mf_durs = []
for name, impl, mode, elo, ehi, clo, chi, batches, marks, wins in runs:
    if impl == "managed" and mode == "forced":
        mf_durs += [R - L for L, R in wins]
    if impl == "native" and mode == "forced":
        import bisect as _bis
        _flat = [(lo, hi) for bm in marks for (lo, hi) in bm]
        _los = [x[0] for x in _flat]; _his = [x[1] for x in _flat]
        for (L, R) in wins:
            strict_n = max(0, _bis.bisect_left(_his, R) - _bis.bisect_right(_los, L))
            lb = rigorous_lb(batches, marks, L, R)
            nf_lbs.append(lb)
            if strict_n >= 1: nf_wm.append(lb)
            if strict_n == 1: one_mark.append((name, lb))
chk(len(nf_lbs) == 444, f"native-forced windows recomputed 444 (got {len(nf_lbs)})")
chk(median(nf_lbs) == 27392, f"rigorous LB median all windows 27392 (got {median(nf_lbs)})")
chk(median(nf_wm) == 30208 and len(nf_wm) == 425, f"rigorous LB median with-marks 30208 over 425 (got {median(nf_wm)}/{len(nf_wm)})")
chk(len(one_mark) == 1 and one_mark[0][1] == 0, f"single one-mark window rigorous LB 0 (got {one_mark})")
chk(quantile(mf_durs, .5) == 472158 and quantile(mf_durs, .99) == 2799119 and min(mf_durs) == 347032 and max(mf_durs) == 37668839,
    f"managed-forced inner quantiles recomputed min={min(mf_durs)} p50={quantile(mf_durs,.5)} p99={quantile(mf_durs,.99)} max={max(mf_durs)}")

# endpoint CSV cross-check
epath = S42 / "logs/endpoint-proof-step42.csv"
erows = list(csv.DictReader(open(epath)))
chk(len(erows) == 444, f"endpoint CSV rows 444 (got {len(erows)})")
chk(sha(epath) == "7658750e1389222db5cc884c74b5f088ff0bd27fdc81a8d683b0aebe48dc17d9", "endpoint CSV sha pin")
nm = [r for r in erows if r["marks_strict_count"] == "0"]
chk(len(nm) == 19 and all(r["iterations_upper_bound"] == "0" for r in nm), "CSV: 19 no-mark windows all rigorous upper bound 0")
chk(all(":k256:" in r["prev_mark_hi_le_L"] for r in nm), "CSV: all 19 no-mark prev marks are final k256")
chk(all(r["next_batch_start"] != "-" and int(r["next_batch_start"]) >= int(r["R"]) for r in nm), "CSV: all 19 no-mark next batch starts >= R")
chk([r for r in erows if r["marks_strict_count"] == "1"][0]["lb_rigorous_n2"] == "0", "CSV: one-mark window rigorous LB 0")
chk(sorted(int(r["lb_rigorous_n2"]) for r in erows) == sorted(nf_lbs), "CSV rigorous LBs match independent recomputation (all 444)")

# report numerics present / corrected
obs = (S42 / "observation-step42.md").read_text(encoding="utf-8")
dor = (S42 / "do-report-step42.md").read_text(encoding="utf-8")
for needle in ("347032", "472158", "2799119", "1455", "27392", "30208", "+17.054", "+15.585"):
    chk(needle in obs, f"observation contains corrected {needle}")
for needle in ("27392", "30208", "1455", "+17.054", "+15.585", "endpoint-proof-step42.csv"):
    chk(needle in dor, f"do-report contains corrected {needle}")
chk("474960" not in obs.split("## Коррекция n=2")[0].split("managed forced |")[1].split("\n")[0], "observation managed table no longer lists outer p50 as inner")

# stampcost units recomputed
by = defaultdict(list)
for i in (1, 2, 3):
    for line in (S42 / f"logs/stampcost-{i}.log").read_text().splitlines():
        p = line.split(",")
        if len(p) == 7 and p[0] in ("managed", "native"):
            by[(p[0], int(p[1]))].append((int(p[4]) - int(p[3])) / (100 * N))
for impl, exp_mark in (("native", 17.054), ("managed", 15.585)):
    d = (median(by[(impl, 1)]) - median(by[(impl, 0)])) * 256
    chk(abs(d - exp_mark) < 0.01, f"stampcost per-mark delta {impl} recomputed {d:.3f} ns vs {exp_mark}")
chk(sha(S42 / "logs/analysis42-corrected-summary.log") == "eec853e8ff1bc776491a4199b8da0a90e0f4b67683aafc21853a7e6b740a2d44", "corrected summary sha pin")
chk(sha(S42 / "logs/endpoint-summary-step42.log") == "9379f4d5dbcb0ca94edb607f5a7f5c46608889b6354e5725122781594c617b51", "endpoint summary sha pin")
print(f"SUMMARY pass={npass} fail={len(fails)}")
for f in fails: print(f"FAILED: {f}")
sys.exit(1 if fails else 0)
