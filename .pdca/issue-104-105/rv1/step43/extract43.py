#!/usr/bin/env python3
import hashlib, json
from pathlib import Path
S43 = Path(__file__).resolve().parent
data = json.loads((S43 / "logs/analysis43.json").read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
out = []
for name, c in sorted(data["cells"].items()):
    out.append(f"cell {name}:")
    for k in ("runs","total_calls","stored_pairs","forced_calls_per_run","gen_deltas_per_run",
              "suspend_pairs_total","confirmed_in_pause_stored","edge_uncertain_stored",
              "distinct_pause_windows_with_confirmed_attempt","negative_delay_anomalies",
              "event_offset_width_ns_max","native_clock_width_ns_max","delay_interval_width_ns_max",
              "delay_confirmed_in_pause_ns","delay_edge_uncertain_ns","delay_outside_stored_ns",
              "delay_baseline_sample_ns","entry_minus_innerR_confirmed_ns","entry_minus_outerR_confirmed_ns"):
        out.append(f"  {k}={c.get(k)}")
out.append("per-run:")
for r in data["runs"]:
    out.append(f"  {r['run']}: total={r['total_calls']} stored={r['stored_pairs']} forcedCalls={r['forced_calls']} "
               f"gen={r['gen_deltas']} suspend={r['suspend_pairs_total']} conf={r['confirmed_in_pause']} "
               f"edge={r['edge_uncertain']} windows_with_attempt={r['distinct_pause_windows_with_confirmed_attempt']} "
               f"eventW={r['event_offset_width_ns']} clockW={r['native_clock_width_ns']} "
               f"offs=event{r['event_offset_ns']} clock{r['native_clock_offset_ns']}")
    out.append(f"    entry-R={r['entry_minus_innerR_confirmed_ns']}")
out.append("stampcost:")
for k, v in sorted(data["stampcost"].items()):
    out.append(f"  {k}={v}")
paths = ["samples/mixedsync.kolt","compiler/kolt_callback_native.py","bridge/bridge.c",
         "fixture/SyncProbe.cs","fixture/InteropProbe.csproj","host/Program.cs","host/CallbackHost.csproj",
         "inspector/Program.cs","inspector/Step43Inspector.csproj","run_step43.py","analyze43.py",
         "build/mixedsync.ll","build/libcallbacksync.so","build/generated/ManagedCaller.cs",
         "build/metadata-descriptor.json","build/mixedsync-capability.json",
         "logs/analysis43.json","logs/analysis43-summary.log","logs/host-verify.log",
         "logs/il-inspector-generated.log","logs/il-inspector-host.log",
         "logs/metadata-inspector-generated.log","logs/metadata-inspector-host.log",
         "logs/metadata-inspector-fixture.log","logs/generated-managed-source.log",
         "logs/unsupported-summary.log","logs/opt-verify-mixedsync.log","logs/artifact-manifest.log"]
out.append("hashes:")
for rel in paths:
    p = S43 / rel
    out.append(f"  {rel} sha256={sha(p) if p.is_file() else 'MISSING'} size={p.stat().st_size if p.is_file() else 'MISSING'}")
text = "\n".join(out) + "\n"
(S43 / "logs/extract43.log").write_text(text)
print(text)
