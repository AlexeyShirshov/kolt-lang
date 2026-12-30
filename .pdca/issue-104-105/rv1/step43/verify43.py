#!/usr/bin/env python3
"""Step 43 independent verifier over SAVED artifacts (no product reruns).
Recomputes per-run classifications/delays with a brute-force window
search (independent of analyze43.py's early-break loop), compares
against logs/analysis43.json cells, checks executed-metadata strings,
source/IR artifacts, denominators and prior-artifact pins.
Writes logs/verify-step43.log; exit 0 iff all checks PASS."""
import csv, hashlib, json, re, sys
from pathlib import Path

WT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
S43 = WT / ".pdca/issue-104-105/rv1/step43"
RV1 = WT / ".pdca/issue-104-105/rv1"
LOG = S43 / "logs/verify-step43.log"
lines = []
fails = []
def ck(cond, label):
    lines.append(f"{'PASS' if cond else 'FAIL'} {label}")
    if not cond:
        fails.append(label)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with open(p) as s:
        return [r for r in csv.reader(s) if r]

# --- generated IR: attempt stamp immediately before reverse call ---
ir = (S43 / "build/mixedsync.ll").read_text()
ck("call i64 @stamp()" in ir, "IR declares/calls bridge stamp")
i_stamp = ir.find("%att = call i64 @stamp()")
i_call = ir.find("%r = call i32 %cb(i32 %arg)")
ck(0 < i_stamp < i_call, "IR stamp precedes reverse callback call")
seg = ir[i_stamp:i_call]
ck(seg.count("call") == 1 and "store i64 %att" in seg, "IR only stamp+store between stamp and call")
ck("@kolt_cb_attempts" in ir and "@kolt_cb_get_attempt" in ir, "IR per-slot attempt storage + getter")
ck("kolt_mixed_adjust_transition" in ir and "kolt_mixed_set_adjust_callback" in ir, "IR generated stub+setter present")
sample = (S43 / "samples/mixedsync.kolt").read_text()
ck("random" not in sample and sample.count("SyncProbe.Adjust") == 1, "sample has single Adjust adapter call")
ck(sha(S43 / "samples/mixedsync.kolt") == sha(RV1 / "step40/samples/mixedsync.kolt"),
   "sample byte-identical to accepted Step 40 sample")

# --- executed metadata / IL strings ---
gen_il = (S43 / "logs/il-inspector-generated.log").read_text()
ck("EntryPoint=kernel" in gen_il, "generated IL EntryPoint=kernel")
ck("CallConvCdecl" in gen_il, "generated IL CallConvCdecl")
ck("CallConvSuppressGCTransition" not in gen_il, "generated IL no SuppressGCTransition callconv")
ck("Native_kernel" in gen_il, "generated IL calls Native_kernel")
gen_meta = (S43 / "logs/metadata-inspector-generated.log").read_text()
ck("Method=managedCaller" in gen_meta and "PinvokeImpl" in gen_meta, "generated metadata PinvokeImpl managedCaller")
host_il = (S43 / "logs/il-inspector-host.log").read_text()
ck("MixedGenerated.ManagedCaller.managedCaller" in host_il, "host IL invokes generated caller")
ck("SyncProbe.Adjust" in host_il, "host IL callback calls SyncProbe.Adjust")
ck("Native_kernel" not in host_il and "kolt_mixed_set_adjust_callback" in host_il, "host has no kernel P/Invoke, registers callback via generated setter")
fx_meta = (S43 / "logs/metadata-inspector-fixture.log").read_text()
ck("SignatureBlobHex=00010808" in fx_meta, "fixture Adjust signature blob 00010808")
hv = (S43 / "logs/host-verify.log").read_text()
ck("verify seed=7 result=49" in hv and "verify seed=1000 result=6007" in hv, "host verify seeds")
ck("stages=1,10,11,2,3,1,10,11,2,3" in hv, "host verify stage order 1,10,11,2,3 x2")
unsup = (S43 / "logs/unsupported-summary.log").read_text()
ck(unsup.count("ok=True") == 8, "8 binding probes refused ok=True")
ck("opt-verify" not in unsup, "unsupported summary sanity")

# --- independent recomputation from raw traces ---
data = json.loads((S43 / "logs/analysis43.json").read_text())
tot = {"control": 0, "forced": 0}
conf_tot = {"control": 0, "forced": 0}
edge_tot = {"control": 0, "forced": 0}
def median(v):
    v = sorted(v)
    return v[(len(v) - 1) // 2] if v else None
conf_delays = []
base_delays = {"control": [], "forced": []}
for d in sorted(p for p in (S43 / "runs").iterdir() if p.is_dir()):
    mode = "forced" if d.name.endswith("-forced") else "control"
    events = rows(d / "events.csv")
    markers = {int(t): round(float(x) * 1e6) for x, t in [(r[1], r[2]) for r in events if r[0] == "Anchor"]}
    bnds = [(int(lo) - markers[int(t)] - 2, int(hi) - markers[int(t)] + 2) for t, lo, hi in rows(d / "anchors.csv")]
    elo = max(b[0] for b in bnds); ehi = min(b[1] for b in bnds)
    br = [(int(lo) - int(c), int(hi) - int(c)) for _, lo, c, hi in rows(d / "clocks.csv")]
    clo = max(b[0] for b in br); chi = min(b[1] for b in br)
    ck(elo <= ehi and clo <= chi, f"{d.name} clock/event brackets consistent widths event={ehi-elo} clock={chi-clo}")
    wins = []
    begin = None
    for name, t, tid in events:
        t = round(float(t) * 1e6)
        if name == "GC/SuspendEEStop":
            begin = t
        elif name == "GC/RestartEEStart":
            wins.append((begin + elo, t + ehi, begin + ehi, t + elo))
            begin = None
    mid = (clo + chi) // 2
    conf = 0; edge = 0
    with open(d / "calls.csv") as s:
        for row in csv.DictReader(s):
            att = int(row["attempt_native_ns"]); entry = int(row["entry_managed_ticks"])
            alo, ahi = att + clo, att + chi
            is_conf = any(L < alo and ahi < R for _, _, L, R in wins if L < R)
            is_edge = (not is_conf) and any(alo < oR and ahi > oL for oL, oR, _, _ in wins)
            dpt = entry - (att + mid)
            if is_conf:
                conf += 1; conf_delays.append(dpt)
            elif is_edge:
                edge += 1
            if dpt <= 2000:
                base_delays[mode].append(dpt)
    row = next(r for r in data["runs"] if r["run"] == d.name)
    ck(conf == row["confirmed_in_pause"] and edge == row["edge_uncertain"],
       f"{d.name} independent counts conf={conf} edge={edge} match analysis")
    tot[mode] += row["total_calls"]
    conf_tot[mode] += conf; edge_tot[mode] += edge
ck(conf_tot["forced"] == data["cells"]["forced"]["confirmed_in_pause_stored"] == 229,
   f"forced confirmed total {conf_tot['forced']} == 229")
ck(edge_tot["forced"] == data["cells"]["forced"]["edge_uncertain_stored"] == 16,
   f"forced edge total {edge_tot['forced']} == 16")
ck(conf_tot["control"] == 0 and edge_tot["control"] == 0, "control zero confirmed/edge")
ck(median(conf_delays) == data["cells"]["forced"]["delay_confirmed_in_pause_ns"]["p50"],
   f"forced confirmed median {median(conf_delays)} matches analysis p50")
for mode in ("control", "forced"):
    ck(median(base_delays[mode]) == data["cells"][mode]["delay_baseline_sample_ns"]["p50"],
       f"{mode} baseline sample median {median(base_delays[mode])} matches analysis")
ck(data["cells"]["forced"]["gen_deltas_per_run"] ==
   [[r["forced_calls"]] * 3 for r in data["runs"] if r["mode"] == "forced"],
   "forced gen deltas equal forcedCalls per run (blocking confirmed)")
ck(all(r["gen_deltas"] == [0, 0, 0] for r in data["runs"] if r["mode"] == "control"),
   "control gen deltas observed zero in spans")
runlogs_ok = True
for d in sorted(p for p in (S43 / "runs").iterdir() if p.is_dir()):
    txt = (d / "run.log").read_text()
    runlogs_ok = runlogs_ok and "exit=0" in txt and "summary mode=" in txt
ck(runlogs_ok, "all 10 run.log exit=0 with summary line")

# --- prior artifacts unchanged (recorded step40 pins) ---
ck(sha(RV1 / "step40/observation-step40.md") ==
   "18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1", "step40 observation unchanged")
ck(sha(RV1 / "plan-step43-boundary.md") ==
   "aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7", "frozen PLAN hash")
for rel, want in [("scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
                  ("scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54")]:
    ck(sha(RV1 / rel) == want, f"{rel} unchanged")

lines.append(f"SUMMARY forced_confirmed={conf_tot['forced']} forced_edge={edge_tot['forced']} control_confirmed={conf_tot['control']}")
lines.append(f"RESULT={'PASS' if not fails else 'FAIL'} checks={len(lines)} fails={len(fails)}")
LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if fails else 0)
