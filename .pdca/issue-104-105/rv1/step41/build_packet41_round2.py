#!/usr/bin/env python3
"""Assemble Step 41 evidence packet round 2 (PENDING attestation):
n=2 candidate identity (unchanged) + round-2 IL evidence + recheck pin.
Full check.md + coder/dotnet + frozen PLAN verbatim. End marker last."""
import hashlib, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
OUT=S41+"/check-packet-step41-n2r2-pending-attestation.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
assert sha(PLAN)=="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
ident=["observation-step41.md","do-report-step41.md","src/kernel.ll","src/control.c",
"host/Program.cs","host/host.csproj","inspector/Program.cs","run_step41.py","analyze41.py",
"verify_step41.py","verify_step41_n2.py","correct_report41_n2.py","corrective_open41_n2.py",
"preserve_n1_41.py","logs/analysis41.json","logs/analysis41-corrected-summary.log",
"logs/inspection-n2.log","logs/verify-step41-n2.log","logs/verify-step41.log",
"logs/analysis41-summary.log","check-report-step41-r1.md",
"step41-kernel-equivalence-allocation-observation.md","n1-snapshots/manifest.log",
"check-recheck-step41-n2.md","step41-kernel-equivalence-allocation-round2-observation.md",
"logs/il-inspect-round2.log","logs/verify-step41-round2.log","inspect_il41.py",
"verify_step41_round2.py","build/host-out/host.dll"]
idlines="\n".join(f"- {r} {sha(S41+'/'+r)}" for r in ident)
header=f"""# CHECK packet — Step 41 evidence round 2 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from
this pending packet. Evidence-only action `step41-kernel-equivalence-allocation` round 2;
candidate, measured artifacts, raw timing evidence and counters UNCHANGED at
N=41/r=1/n=2/3 (evidence round consumes no attempt; no timing/product reruns, no rebuild).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step41-boundary.md sha256 {sha(PLAN)}.
Recheck CHECK (ses_d4652d135ffe7dQfk0611pVAvL, not accepted at n=2/3: BASE-2 met, BASE-3 met,
BASE-1 unverified — IlKernel body not yet observed in measured host.dll):
step41/check-recheck-step41-n2.md {sha(S41+'/check-recheck-step41-n2.md')}.
Round 2 evidence: step41/step41-kernel-equivalence-allocation-round2-observation.md {sha(S41+'/step41-kernel-equivalence-allocation-round2-observation.md')};
logs/il-inspect-round2.log {sha(S41+'/logs/il-inspect-round2.log')}.

## Candidate identity (exact files; n=2 candidate unchanged, round-2 evidence added)

{idlines}

## Evidence index

- logs/host-timing-1.log {sha(S41+'/logs/host-timing-1.log')} (248 rows, untouched)
- logs/control-timing-1.log {sha(S41+'/logs/control-timing-1.log')} (124 rows, untouched)
- logs/control-timing-2.log {sha(S41+'/logs/control-timing-2.log')} (124 rows, untouched)
- logs/inspector-host.log {sha(S41+'/logs/inspector-host.log')} (ordinary P/Invoke metadata)
- logs/first-failed/ (preserved failed runs incl. verify-step41-round2-v1.log)
- logs/build-host.log (dotnet build provenance for measured host.dll)

## Proving routes suggested for recheck (CHECK owns the verdict)

- BASE-1 round 2: independently inspect the same preserved host.dll body (method RVA 0x2050)
  or audit logs/il-inspect-round2.log bindings (DLL sha256, provenance hashes, tool/version/exits);
  confirm loop ops + buffer update + pass/batch semantics match native IR; source alone is not the body.
- Confirm candidate/counters/raw evidence unchanged (hash pins above; n stays 2/3).
- BASE-2/BASE-3 were met at recheck n=2; judge only whether round-2 evidence closes BASE-1 gap
  without altering the frozen candidate.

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
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins={len(ident)}")
