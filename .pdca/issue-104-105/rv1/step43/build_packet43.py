#!/usr/bin/env python3
"""Assemble Step 43 CHECK packet (PENDING attestation): header + candidate
identity + evidence index + full check.md + coder/dotnet overlays + frozen
PLAN verbatim. End marker last line. Read-back verified."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S43=WT+"/.pdca/issue-104-105/rv1/step43"
OUT=S43+"/check-packet-step43-pending-attestation.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step43-boundary.md"
assert sha(PLAN)=="aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7"
header=f"""# CHECK packet — Step 43 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 43: ses_d462f9d77ffeoZ7pZMCW7OhLrW,
N=43/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step43-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: ac952d08cd96c1a08131d425b37c953f54b37dad4f7d5172cb61f4714dd62aeb.

## Candidate identity (exact files CHECK must judge)

- observation-step43.md {sha(S43+'/observation-step43.md')}
- do-report-step43.md {sha(S43+'/do-report-step43.md')}
- samples/mixedsync.kolt {sha(S43+'/samples/mixedsync.kolt')}
- compiler/kolt_callback_native.py {sha(S43+'/compiler/kolt_callback_native.py')}
- bridge/bridge.c {sha(S43+'/bridge/bridge.c')}
- fixture/SyncProbe.cs {sha(S43+'/fixture/SyncProbe.cs')}
- fixture/InteropProbe.csproj {sha(S43+'/fixture/InteropProbe.csproj')}
- host/Program.cs {sha(S43+'/host/Program.cs')}
- host/CallbackHost.csproj {sha(S43+'/host/CallbackHost.csproj')}
- inspector/Program.cs {sha(S43+'/inspector/Program.cs')}
- inspector/Step43Inspector.csproj {sha(S43+'/inspector/Step43Inspector.csproj')}
- run_step43.py {sha(S43+'/run_step43.py')}
- analyze43.py {sha(S43+'/analyze43.py')}
- verify43.py {sha(S43+'/verify43.py')}
- collect_compat43.py {sha(S43+'/collect_compat43.py')}
- build/mixedsync.ll {sha(S43+'/build/mixedsync.ll')}
- build/libcallbacksync.so {sha(S43+'/build/libcallbacksync.so')}
- build/generated/ManagedCaller.cs {sha(S43+'/build/generated/ManagedCaller.cs')}
- build/metadata-descriptor.json {sha(S43+'/build/metadata-descriptor.json')}
- logs/analysis43.json {sha(S43+'/logs/analysis43.json')}
- logs/analysis43-summary.log {sha(S43+'/logs/analysis43-summary.log')}
- logs/verify-step43.log {sha(S43+'/logs/verify-step43.log')}
- logs/compat-step43.log {sha(S43+'/logs/compat-step43.log')}
- logs/task-start-compat-step43.log {sha(S43+'/logs/task-start-compat-step43.log')}

## Evidence index

- runs/r{{1..5}}-{{control,forced}}/ (10 cells: run.log wrapper with argv/exit+summary, decode.log, raw.nettrace, events.csv, anchors.csv, clocks.csv, calls.csv stored pairs; denominators totalCalls in summary lines)
- logs/host-verify.log {sha(S43+'/logs/host-verify.log')} (seed7=49, seed1000=6007, stages 1,10,11,2,3 x2)
- logs/stampcost-1..3.log (empty/Stopwatch/stamp ns per op medians)
- logs/il-inspector-generated.log {sha(S43+'/logs/il-inspector-generated.log')} + logs/metadata-inspector-generated.log {sha(S43+'/logs/metadata-inspector-generated.log')} (ordinary P/Invoke, no SuppressGCTransition)
- logs/il-inspector-host.log {sha(S43+'/logs/il-inspector-host.log')} (host invokes only generated caller; callback via generated setter; no kernel P/Invoke)
- logs/metadata-inspector-fixture.log {sha(S43+'/logs/metadata-inspector-fixture.log')} (Adjust blob 00010808)
- logs/generated-managed-source.log {sha(S43+'/logs/generated-managed-source.log')}
- logs/unsupported-summary.log {sha(S43+'/logs/unsupported-summary.log')} (8 expected-negative probes exit 1 no output)
- logs/first-failed-v1/, logs/first-failed-v2/, logs/first-failed-v3/, logs/first-failed/ (preserved failed measurement constructions with causes)
- logs/env-*.log, logs/build-*.log, logs/compile-*.log, logs/opt-verify-mixedsync.log, logs/prior-pins.log, logs/artifact-manifest.log (argv/env/exit identities, pinned LLVM14)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- CALLBACK-TIME-1: sample byte-identical to accepted Step 40 sample; successor compiler emits generated caller + kernel + stub from it; executed metadata (inspector logs) shows ordinary P/Invoke Cdecl without SuppressGCTransition and a real reverse-P/Invoke callback registered via the generated setter; stage order in host-verify; identical seed/result in both series; differences from #62 stated in observation §2.
- CALLBACK-TIME-2: recompute from runs/*/events.csv+anchors.csv+clocks.csv+calls.csv: guaranteed inner windows [SuspendEEStop+ehi, RestartEEStart+elo] (event width <=1577ns), whole attempt interval strictly inside required for confirmed (229 in 153 windows), edge-uncertain 16 counted separately, GC.Collect elapsed never a window; blocking confirmed by suspend pairs + gen deltas == forcedCalls; verify43.py independent recount 54/54.
- CALLBACK-TIME-3: delay = entry mark (first callback instruction) minus attempt mark (generated stub immediately before reverse call), ns per callback with confirmed entry: forced-confirmed p50 16847124 (n=229), control baseline sample p50 128 (n=58735 of 58648617, systematic sampling disclosed); clock width <=40ns, stampcost ~24ns/op reported; entry-after-restart dominance stated, not equated to remaining pause; control gen-0 observed only, not claimed GC-free.
- Compatibility: verify43.py + collect_compat43.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts=[header,
"===== pdca references/check.md =====\n"+rd("/home/alex/.agents/skills/pdca/references/check.md"),
"===== pdca-coder SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
"===== pdca-dotnet SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
"===== frozen PLAN step43 boundary (verbatim) =====\n"+rd(PLAN),
"<!-- end CHECK handoff -->"]
text="".join(p if p.endswith("\n") else p+"\n" for p in parts)
open(OUT,"w",encoding="utf-8").write(text)
disk=open(OUT,encoding="utf-8").read()
assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
