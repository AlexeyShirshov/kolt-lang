#!/usr/bin/env python3
"""Assemble Step 41 CHECK packet (PENDING attestation): header + candidate
identity + evidence index + full check.md + coder/dotnet overlays + frozen
PLAN verbatim. End marker last line. Read-back verified."""
import hashlib, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
OUT=S41+"/check-packet-step41-pending-attestation.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
assert sha(PLAN)=="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
header=f"""# CHECK packet — Step 41 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 41: ses_d465775e2ffeTGLOODuGL709ev,
N=41/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step41-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: f5c9d41b5effcf7b922150f6080afc9f171f0e797a750dfae6a1d2ad021c4eaa.

## Candidate identity (exact files CHECK must judge)

- observation-step41.md {sha(S41+'/observation-step41.md')}
- do-report-step41.md {sha(S41+'/do-report-step41.md')}
- src/kernel.ll {sha(S41+'/src/kernel.ll')}
- src/control.c {sha(S41+'/src/control.c')}
- host/Program.cs {sha(S41+'/host/Program.cs')}
- host/host.csproj {sha(S41+'/host/host.csproj')}
- inspector/Program.cs {sha(S41+'/inspector/Program.cs')}
- run_step41.py {sha(S41+'/run_step41.py')}
- analyze41.py {sha(S41+'/analyze41.py')}
- verify_step41.py {sha(S41+'/verify_step41.py')}
- logs/analysis41.json {sha(S41+'/logs/analysis41.json')}
- logs/verify-step41.log {sha(S41+'/logs/verify-step41.log')}

## Evidence index

- logs/host-timing-1.log {sha(S41+'/logs/host-timing-1.log')} (248 rows, raw t0/t1/il+pinvoke)
- logs/control-timing-1.log {sha(S41+'/logs/control-timing-1.log')} (124 rows, native-only run 1)
- logs/control-timing-2.log {sha(S41+'/logs/control-timing-2.log')} (124 rows, native-only run 2)
- logs/host-verify.log / logs/control-verify.log (identical results; Python model in analysis41.json)
- logs/inspector-host.log {sha(S41+'/logs/inspector-host.log')} (ordinary P/Invoke metadata)
- logs/analysis41-summary.log {sha(S41+'/logs/analysis41-summary.log')}
- logs/first-failed/ (preserved failed runs: opaque-ptr opt, inspector v1/v2)
- logs/env-*.log (dotnet/gcc/opt/llc/llvm-config/python/cpu/git identities)
- logs/build-*.log (argv/env/exit per build, pinned LLVM14 absolute paths)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- SYNC-BASE-1: rerun or audit run_step41.py builds; confirm IL/native kernels identical
  workload+results (verify logs + Python model), allocation deltas 0 in measured
  intervals (analysis41.json), inspector metadata ordinary P/Invoke.
- SYNC-BASE-2: recompute per-batch pinvoke-nativeonly from raw rows; confirm IL-native
  not used as transition; check inconclusive marking where interval covers zero.
- SYNC-BASE-3: audit denominators (completed calls/rep), exclusions (warmup/setup/verify
  outside intervals), spread/resolvability, forced-GC absence wording.
- Compatibility: verify_step41.py compat vs a35bd10c25993937e578e981adc92c2c908fc7a4
  (diff confined to .pdca/); baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts=[header,
"===== pdca references/check.md =====\n"+rd("/home/alex/.agents/skills/pdca/references/check.md"),
"===== pdca-coder SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
"===== pdca-dotnet SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
"===== frozen PLAN step41 boundary (verbatim) =====\n"+rd(PLAN),
"<!-- end CHECK handoff -->"]
text="".join(p if p.endswith("\n") else p+"\n" for p in parts)
open(OUT,"w",encoding="utf-8").write(text)
disk=open(OUT,encoding="utf-8").read()
assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
