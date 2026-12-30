#!/usr/bin/env python3
"""Step 44 independent verifier over SAVED artifacts (no product reruns).
Recomputes medians/quartiles, denominators, checkpoint trajectories,
allocation/GC counts, python model and calibrations from raw logs;
checks executed metadata (inspector v2), IR/object facts and prior pins.
Writes logs/verify-step44.log; exit 0 iff all checks PASS."""
import csv, hashlib, json, math, statistics, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S44 = WT / ".pdca/issue-104-105/rv1/step44"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOG = S44 / "logs/verify-step44.log"
lines, fails = [], []
def ck(cond, label):
    lines.append(f"{'PASS' if cond else 'FAIL'} {label}")
    if not cond: fails.append(label)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# --- prior artifacts / frozen plan pins ---
ck(sha(RV1 / "plan-step44-boundary.md") ==
   "05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839", "frozen PLAN step44 hash")
for rel, want in [("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged")

# --- kernel IR identity with accepted Step 41 (non-comment lines) ---
def noncomment(p):
    return [ln for ln in Path(p).read_text().splitlines() if not ln.startswith(";")]
ck(noncomment(S44 / "src/kernel.ll") == noncomment(RV1 / "step41/src/kernel.ll"),
   "kernel.ll non-comment body identical to accepted step41 kernel.ll")
ir = (S44 / "src/kernel.ll").read_text()
body = ir[ir.index("define i32 @batch"):]
ck(" call " not in body and "call i32" not in body, "kernel @batch body has no call instructions")
nmu = (S44 / "logs/nm-kernel-undefined.log").read_text()
nm_body = nmu.split("---\n")[1].split("---\n")[0].strip()
ck(nm_body == "", f"kernel.o has no undefined symbols (allocator calls absent): {nm_body!r}")
ck(" T empty_batch" in (S44 / "logs/nm-empty-symbols.log").read_text(), "empty.o exports T empty_batch")

# --- host source: ordinary vs diagnostic-suppress declarations ---
src = (S44 / "host/Program.cs").read_text()
i_ord = src.index("private static extern uint NativeBatch(")
i_sup = src.index("private static extern uint NativeBatchSuppress(")
ck("SuppressGCTransition" not in src[max(0, i_ord - 300):i_ord], "NativeBatch declaration has no SuppressGCTransition in preceding 300 chars")
ck("[SuppressGCTransition]" in src[max(0, i_sup - 300):i_sup], "NativeBatchSuppress diagnostic preceded by [SuppressGCTransition]")
ck(src.count("NativeBatchSuppress") >= 3 and src.count("NativeBatch(pinvBuf") >= 3, "both paths actually called in host")

# --- executed metadata (inspector v2) ---
insp = (S44 / "logs/inspector-host-v2.log").read_text()
def line_with(sub, text=insp):
    return next((ln for ln in text.splitlines() if sub in ln), "")
ck("method=NativeBatch rva=0" in line_with("method=NativeBatch ") and "pinvokeImplBit2000=True" in line_with("method=NativeBatch "),
   "inspector: NativeBatch PInvokeImpl rva=0")
ck("attrs=[]" in line_with("method=NativeBatch "), "inspector: NativeBatch metadata attrs empty (no Suppress attribute)")
refl_ord = line_with("refl method=NativeBatch ")
ck("DllImportAttribute" in refl_ord and "SuppressGCTransitionAttribute" not in refl_ord,
   "reflection: NativeBatch DllImport without SuppressGCTransition")
ck("SuppressGCTransitionAttribute" in line_with("refl method=NativeBatchSuppress "),
   "reflection: only diagnostic NativeBatchSuppress carries SuppressGCTransition")
me = line_with("refl method=ManagedEmpty ")
ck("pinvokeImplBit2000=False" in me and "implflags=0x8 " in me,
   "reflection: ManagedEmpty non-PInvoke, MethodImplFlags NoInlining (0x8)")

# --- independent recomputation from raw logs ---
data = json.loads((S44 / "logs/analysis44.json").read_text())
def quantile(v, q):
    v = sorted(v); n = len(v)
    pos = q * (n - 1); lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    return float(v[lo]) if lo == hi else float(v[lo]) * (1 - (pos - lo)) + float(v[hi]) * (pos - lo)
def med(v): return quantile(v, 0.5)

def parse(name, kind):
    ls = (S44 / "logs" / name).read_text().splitlines()
    body = [ln for ln in ls if ln.startswith("path,") or (kind == "m" and (ln.startswith("pinvoke,") or ln.startswith("pinvsupp,") or ln.startswith("mempty,")))
            or (kind == "n" and (ln.startswith("nativebatch,") or ln.startswith("nativeempty,")))]
    return list(csv.DictReader(body))

managed, native = {}, {}
for ri, name in enumerate(["host-timing-1.log", "host-timing-2.log"]):
    for r in parse(name, "m"):
        managed.setdefault((ri, r["path"], int(r["batch"])), []).append(r)
for ri, name in enumerate(["control-timing-1.log", "control-timing-2.log"]):
    for r in parse(name, "n"):
        native.setdefault((ri, r["path"], int(r["batch"])), []).append(r)

def vals(kind, path, b):
    srcd = managed if kind == "m" else native
    out = []
    for ri in (0, 1):
        for r in srcd.get((ri, path, b), []):
            if kind == "m":
                out.append((int(r["t1"]) - int(r["t0"])) / int(r["iters"]))
            else:
                out.append(((int(r["t1sec"]) - int(r["t0sec"])) * 1_000_000_000
                            + int(r["t1nsec"]) - int(r["t0nsec"])) / int(r["iters"]))
    return out

ITERS = {0: 200000, 16: 50000, 256: 8000}
for b in (0, 16, 256):
    cell = data["cells"][str(b)]
    P = {}
    ok = True
    for label, kind, path in [("pinvoke", "m", "pinvoke"), ("pinvsupp", "m", "pinvsupp"),
                              ("mempty", "m", "mempty"), ("nativebatch", "n", "nativebatch"),
                              ("nativeempty", "n", "nativeempty")]:
        v = vals(kind, path, b)
        P[label] = v
        st = cell["paths"][label]["stats"]
        ok = ok and len(v) == 122 and st["n"] == 122 \
            and abs(med(v) - st["p50"]) < 1e-9 and abs(quantile(v, .25) - st["q1"]) < 1e-9 \
            and abs(quantile(v, .75) - st["q3"]) < 1e-9
    ck(ok, f"batch{b} recomputed medians/quartiles match analysis (n=122 per path)")
    kernel = med(P["nativebatch"]) - med(P["nativeempty"])
    headline = med(P["pinvoke"]) - med(P["mempty"]) - kernel
    ck(abs(kernel - cell["kernel_term_ns"]) < 1e-9 and abs(headline - cell["headline_transition_ns_per_call"]) < 1e-9,
       f"batch{b} kernel/headline recompute {headline:.3f}ns")
    ck(cell["pinvoke_boundary_crossings_total"] == 122 * ITERS[b],
       f"batch{b} pinvoke crossings {cell['pinvoke_boundary_crossings_total']} == 122*{ITERS[b]}")
    # denominators per run
    den_ok = all(len(managed.get((ri, p, b), [])) == 61 for ri in (0, 1) for p in ("pinvoke", "pinvsupp", "mempty")) \
         and all(len(native.get((ri, p, b), [])) == 61 for ri in (0, 1) for p in ("nativebatch", "nativeempty"))
    ck(den_ok, f"batch{b} denominators 61 reps x 2 runs x 5 paths")

# checkpoint trajectories
def cp(r): return (r["x"], r["a0"], r["amid"], r["alast"])
mism = 0
for b in (0, 16, 256):
    for ri in (0, 1):
        pm = {int(r["rep"]): cp(r) for r in managed[(ri, "pinvoke", b)]}
        ps = {int(r["rep"]): cp(r) for r in managed[(ri, "pinvsupp", b)]}
        nb = {int(r["rep"]): cp(r) for r in native[(ri, "nativebatch", b)]}
        mism += sum(1 for rep in range(61) if pm.get(rep) != ps.get(rep) or pm.get(rep) != nb.get(rep))
ck(mism == 0 and data["checkpoint_mismatches"] == {"pinv_vs_supp": 0, "pinv_vs_nativebatch_run0": 0, "pinv_vs_nativebatch_run1": 0},
   f"checkpoint trajectories identical pinv/supp/nativebatch mismatches={mism}")
empty_bad = sum(1 for (ri, p, b), rows in managed.items() if p == "mempty" for r in rows if int(r["x"]) != 0x12345678) \
          + sum(1 for (ri, p, b), rows in native.items() if p == "nativeempty" for r in rows if int(r["x"]) != 0x12345678)
ck(empty_bad == 0 and data["empty_x_nonseed_rows"] == 0, "empty controls return x unchanged (all rows seed)")

# allocation / GC observed counts
alloc_nz = 0; gc_rows = {0: 0, 1: 0, 2: 0}; tot_rows = 0
for rows in managed.values():
    for r in rows:
        tot_rows += 1
        if int(r["alloc1"]) - int(r["alloc0"]) != 0: alloc_nz += 1
        for g in (0, 1, 2):
            if int(r[f"gc{g}after"]) - int(r[f"gc{g}before"]) != 0: gc_rows[g] += 1
ck(tot_rows == 1098 and alloc_nz == 0 and gc_rows == {0: 0, 1: 0, 2: 0},
   f"managed intervals rows={tot_rows} alloc_nonzero={alloc_nz} gc_delta_rows={gc_rows}")

# python model vs verify logs
a = [((((i + 1) * 2654435761) & 0xFFFFFFFF) ^ 0x9E3779B9) & 0xFFFFFFFF for i in range(4096)]
x = 0x12345678
for b in (0, 16, 256):
    for _ in range(17):
        for i in range(b):
            j = i & 4095
            x = (((x ^ a[j]) * 1664525) + 1013904223) & 0xFFFFFFFF
            a[j] = x
h = 1469598103934665603
for v in a: h = ((h ^ v) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
model = {"x": x, "a0": a[0], "amid": a[2048], "alast": a[4095], "fnv": h}
ck(data["host_verify"]["pinvoke"] == model and data["host_verify"]["pinvokeys"] == model
   and data["control_verify"]["nativebatch"] == model, f"verify paths == python model {model}")

# calibrations v2 recompute + flawed v1 documented
def nums(p):
    return [int(ln) for ln in Path(p).read_text().splitlines() if ln.strip().lstrip("-").isdigit()]
mp = nums(S44 / "logs/host-calibration-v2.log")
npv = nums(S44 / "logs/control-calibration-v2.log")
ck(len(mp) == 200000 and statistics.median(mp) == data["calibration"]["managed_pair_median_ns"],
   f"managed v2 pair median {statistics.median(mp)}ns n={len(mp)}")
ck(len(npv) == 200000 and float(statistics.median(npv)) == data["calibration"]["native_clock_pair_median_ns"],
   f"native v2 pair median {statistics.median(npv)}ns n={len(npv)}")
flaw = nums(S44 / "logs/first-failed/host-calibration-flawed-print-in-loop.log")
ck(len(flaw) >= 199000 and statistics.median(flaw[:200000]) > 1000,
   f"flawed v1 managed calibration preserved (median {statistics.median(flaw[:200000])} ticks, print-in-loop, excluded)")

lines.append(f"SUMMARY headline_b0={data['cells']['0']['headline_transition_ns_per_call']:.3f}ns "
             f"interval={data['cells']['0']['headline_interval_ns']} resolved={data['cells']['0']['headline_resolved']}")
lines.append(f"RESULT={'PASS' if not fails else 'FAIL'} checks={len(lines)-1} fails={len(fails)}")
LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if fails else 0)
