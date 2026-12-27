#!/usr/bin/env python3
"""Step 44 evidence round 1 (finding step44-batch0-caller-loop-attribution):
READ-ONLY inspection of preserved artifacts. No timing/product reruns, no
rebuild of the frozen candidate, no status/candidate writes.
- IL of saved build/host-out/host.dll via ilspycmd -il (roll-forward env)
- objdump disassembly of saved build/control main + nm symbols
- packet pin re-verification (candidate identity lines in frozen packet)
- freeze pair cmp/sha/size; PLAN sha
- denominators + batch0 empty/kernel/headline recomputation from raw logs
Writes logs under step44/logs/callerloop-*; exit 0 iff pins/denominators/
recomputation all hold."""
import csv, datetime, hashlib, json, math, os, re, statistics, subprocess, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S44 = WT / ".pdca/issue-104-105/rv1/step44"
LOGS = S44 / "logs"
STATUS = WT / ".pdca/status/issue-104-105.md"
EXT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

problems = []
def run_log(name, argv, env=None):
    e = dict(os.environ); e.update(env or {})
    path = LOGS / name
    with open(path, "wb") as f:
        f.write((f"argv={argv!s}\ncwd={WT}\nutc_start={now()}\nenv_overrides={env or {}}\n---\n").encode())
        f.flush()
        r = subprocess.run(argv, cwd=WT, env=e, stdout=f, stderr=subprocess.STDOUT, timeout=600)
        f.write((f"---\nexit={r.returncode} utc_end={now()}\n").encode())
    print(f"{name}: exit={r.returncode} sha={sha(path)}")
    if r.returncode != 0:
        problems.append(f"{name} exit {r.returncode}")
    return r.returncode

HOSTDLL = S44 / "build/host-out/host.dll"
CONTROL = S44 / "build/control"
run_log("callerloop-ilspy-host-il.log",
        ["ilspycmd", "-il", "-t", "Program", str(HOSTDLL)],
        env={"DOTNET_ROLL_FORWARD": "LatestMajor"})
run_log("callerloop-objdump-control-main.log",
        ["objdump", "-d", "-M", "intel", "--disassemble=main", str(CONTROL)])
run_log("callerloop-nm-control.log", ["nm", str(CONTROL)])

il = (LOGS / "callerloop-ilspy-host-il.log").read_text(encoding="utf-8", errors="replace")
od = (LOGS / "callerloop-objdump-control-main.log").read_text(encoding="utf-8", errors="replace")
for needle in ("NativeBatch", "ManagedEmpty"):
    if needle not in il:
        problems.append(f"IL missing {needle}")
for needle in ("<batch>", "<empty_batch>"):
    if needle not in od:
        problems.append(f"objdump main missing call target {needle}")

# --- freeze pair + plan + packet pins ---
pair_sha = sha(STATUS)
if pair_sha != "d4c91bdf09703f3bf582c90708b95d88e104e9152c24823630c2fd220e6257fc":
    problems.append(f"status sha {pair_sha}")
if sha(EXT) != pair_sha:
    problems.append("external sha mismatch")
cmp_rc = subprocess.run(["cmp", str(STATUS), str(EXT)]).returncode
if cmp_rc != 0:
    problems.append(f"cmp exit {cmp_rc}")
PLAN_SHA = "05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839"
if sha(WT / ".pdca/issue-104-105/rv1/plan-step44-boundary.md") != PLAN_SHA:
    problems.append("PLAN sha mismatch")
packet = (S44 / "check-packet-step44-pending-attestation.md").read_text()
pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
pin_bad = []
for rel, expected in pins:
    p = S44 / rel
    if not p.is_file() or sha(p) != expected:
        pin_bad.append(rel)
if pin_bad:
    problems.append(f"packet pin mismatches {pin_bad}")

# --- denominators + batch0 recomputation from raw logs ---
def parse(name, kind):
    ls = (LOGS / name).read_text().splitlines()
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
den_ok = all(len(managed.get((ri, p, b), [])) == 61 for ri in (0, 1) for b in (0, 16, 256) for p in ("pinvoke", "pinvsupp", "mempty")) \
     and all(len(native.get((ri, p, b), [])) == 61 for ri in (0, 1) for b in (0, 16, 256) for p in ("nativebatch", "nativeempty"))
if not den_ok:
    problems.append("denominators not 61x2 per path/batch")

def quantile(v, q):
    v = sorted(v); n = len(v)
    pos = q * (n - 1); lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    return float(v[lo]) if lo == hi else float(v[lo]) * (1 - (pos - lo)) + float(v[hi]) * (pos - lo)
def stat(vals):
    return {"n": len(vals), "q1": quantile(vals, .25), "p50": quantile(vals, .5), "q3": quantile(vals, .75),
            "iqr": quantile(vals, .75) - quantile(vals, .25)}
def vals(kind, path, b):
    srcd = managed if kind == "m" else native
    out = []
    for ri in (0, 1):
        for r in srcd.get((ri, path, b), []):
            if kind == "m":
                out.append((int(r["t1"]) - int(r["t0"])) / int(r["iters"]))
            else:
                out.append(((int(r["t1sec"]) - int(r["t0sec"])) * 1_000_000_000 + int(r["t1nsec"]) - int(r["t0nsec"])) / int(r["iters"]))
    return out

data = json.loads((LOGS / "analysis44.json").read_text())
extra = {}
for b in (0, 16, 256):
    P = {label: stat(vals(kind, path, b)) for label, kind, path in
         [("pinvoke", "m", "pinvoke"), ("mempty", "m", "mempty"), ("nativebatch", "n", "nativebatch"), ("nativeempty", "n", "nativeempty")]}
    cell = data["cells"][str(b)]
    kernel = P["nativebatch"]["p50"] - P["nativeempty"]["p50"]
    headline = P["pinvoke"]["p50"] - P["mempty"]["p50"] - kernel
    if abs(kernel - cell["kernel_term_ns"]) > 1e-9 or abs(headline - cell["headline_transition_ns_per_call"]) > 1e-9:
        problems.append(f"batch{b} recompute mismatch")
    # cross-environment empty parity: (mempty - nativeempty) median diff + conservative quartile interval
    extra[str(b)] = {
        "mempty_minus_nativeempty_median_ns": P["mempty"]["p50"] - P["nativeempty"]["p50"],
        "mempty_minus_nativeempty_quartile_interval_ns": [P["mempty"]["q1"] - P["nativeempty"]["q3"],
                                                          P["mempty"]["q3"] - P["nativeempty"]["q1"]],
        "kernel_interval_ns": cell["kernel_interval_ns"],
        "headline_interval_ns": cell["headline_interval_ns"],
        "pinvoke_crossings": cell["pinvoke_boundary_crossings_total"],
    }

summary = [
    "CALLERLOOP INSPECTION (evidence round 1, read-only; verdict belongs to CHECK)",
    f"freeze_pair_sha={pair_sha} cmp_exit={cmp_rc} sizes={os.path.getsize(STATUS)}/{os.path.getsize(EXT)}",
    f"plan_sha_ok={PLAN_SHA} packet_pins_parsed={len(pins)} packet_pin_mismatches={pin_bad}",
    f"denominators_61x2_all_paths={den_ok}",
    f"ilspy_log_sha={sha(LOGS/'callerloop-ilspy-host-il.log')} objdump_log_sha={sha(LOGS/'callerloop-objdump-control-main.log')} nm_log_sha={sha(LOGS/'callerloop-nm-control.log')}",
    f"host_dll_sha={sha(HOSTDLL)} control_bin_sha={sha(CONTROL)}",
    "batch0_extra=" + json.dumps(extra["0"], sort_keys=True),
    "all_batches_extra=" + json.dumps(extra, sort_keys=True),
    f"problems={problems}",
]
(LOGS / "callerloop-inspection-summary.log").write_text("\n".join(summary) + "\n")
print("\n".join(summary))
sys.exit(1 if problems else 0)
