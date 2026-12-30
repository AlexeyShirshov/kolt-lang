#!/usr/bin/env python3
"""Assemble Step 41 CHECK packet n=2 (PENDING attestation, recheck):
header + candidate identity + evidence index + full check.md +
coder/dotnet overlays + frozen PLAN verbatim. End marker last line."""
import hashlib, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
OUT=S41+"/check-packet-step41-n2-pending-attestation.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
assert sha(PLAN)=="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
header=f"""# CHECK packet — Step 41 corrective n=2 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from
this pending packet. Sole writer Step 41: ses_d465775e2ffeTGLOODuGL709ev,
N=41/r=1/n=2/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step41-boundary.md sha256 {sha(PLAN)}.
CHECK r1 (not accepted, ses_d4652d135ffe7dQfk0611pVAvL): step41/check-report-step41-r1.md {sha(S41+'/check-report-step41-r1.md')} —
key step41-baseline-overhead-attribution (105-SYNC-BASE-2 unmet, first confirmed at n=1, no prior fix);
evidence-only round 1 step41-kernel-equivalence-allocation (scout ses_d4650f191ffesVc3DAwTGVrEpt):
step41/step41-kernel-equivalence-allocation-observation.md {sha(S41+'/step41-kernel-equivalence-allocation-observation.md')}.
n=1 snapshots preserved before edits: step41/n1-snapshots/manifest.log {sha(S41+'/n1-snapshots/manifest.log')}.

## Candidate identity (exact files CHECK must judge at n=2)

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
- verify_step41_n2.py {sha(S41+'/verify_step41_n2.py')}
- correct_report41_n2.py {sha(S41+'/correct_report41_n2.py')}
- corrective_open41_n2.py {sha(S41+'/corrective_open41_n2.py')}
- preserve_n1_41.py {sha(S41+'/preserve_n1_41.py')}
- logs/analysis41.json {sha(S41+'/logs/analysis41.json')}
- logs/analysis41-corrected-summary.log {sha(S41+'/logs/analysis41-corrected-summary.log')}
- logs/inspection-n2.log {sha(S41+'/logs/inspection-n2.log')}
- logs/verify-step41-n2.log {sha(S41+'/logs/verify-step41-n2.log')}
- logs/verify-step41.log {sha(S41+'/logs/verify-step41.log')}
- logs/analysis41-summary.log {sha(S41+'/logs/analysis41-summary.log')}
- check-report-step41-r1.md {sha(S41+'/check-report-step41-r1.md')}
- step41-kernel-equivalence-allocation-observation.md {sha(S41+'/step41-kernel-equivalence-allocation-observation.md')}
- n1-snapshots/manifest.log {sha(S41+'/n1-snapshots/manifest.log')}

## Evidence index

- logs/host-timing-1.log {sha(S41+'/logs/host-timing-1.log')} (248 rows, raw t0/t1/il+pinvoke; untouched)
- logs/control-timing-1.log {sha(S41+'/logs/control-timing-1.log')} (124 rows, native-only run 1; untouched)
- logs/control-timing-2.log {sha(S41+'/logs/control-timing-2.log')} (124 rows, native-only run 2; untouched)
- logs/host-verify.log / logs/control-verify.log (identical results; Python model in analysis41.json; untouched)
- logs/inspector-host.log {sha(S41+'/logs/inspector-host.log')} (ordinary P/Invoke metadata)
- logs/first-failed/ (preserved failed runs incl. verify-step41-n2-v1.log)
- logs/env-*.log (dotnet/gcc/opt/llc/llvm-config/python/cpu/git identities)
- logs/build-*.log (argv/env/exit per build, pinned LLVM14 absolute paths)

## Proving routes suggested for recheck (CHECK owns the verdict)

- Key step41-baseline-overhead-attribution: confirm observation now states batch0 +5.943 ns/call
  is the P/Invoke-path vs native-only-control median difference, residual includes P/Invoke plumbing
  and caller-loop differences inseparable in this comparison, not isolated CLR transition cost;
  batches 16/256/4096 remain INCONCLUSIVE; timing values/artifacts unchanged (hash pins).
- Evidence-only round 1 (105-SYNC-BASE-1): confirm bound observation + inspection log
  (hash recomputation, nm -u kernel.o empty, nm -D batch exported, no IR call) and exact allocation
  boundary wording (managed thread counters zero; native interval only batch call loop; no runtime
  native allocation counter/full native-path observation in preserved evidence).
- Denominators: confirm corrected summary labels (iters=calls per repeat 200000/50000/8000/300;
  n=31 managed reps, 62 native-only rows are repetition counts) and original analysis preserved.
- Compatibility: verify_step41_n2.py vs a35bd10c25993937e578e981adc92c2c908fc7a4 (confined to .pdca/).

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
