#!/usr/bin/env python3
"""Assemble Step 42 corrective n=2 CHECK packet (PENDING attestation):
header + candidate identity + evidence index + full check.md +
coder/dotnet overlays + frozen PLAN verbatim. End marker last line.
Read-back verified."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S42=WT+"/.pdca/issue-104-105/rv1/step42"
OUT=S42+"/check-packet-step42-n2-pending-attestation.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step42-boundary.md"
assert sha(PLAN)=="928d3f0ca77eaf76c87c7d5062d837918dab96d7af1abfd397d14b7a9ac3ff74"
header=f"""# CHECK packet — Step 42 corrective n=2 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the corrective freeze checkpoint pair by primary.
Ready recheck receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 42: ses_d4644cb92ffebeKsKrXOtnm6v2,
N=42/r=1/n=2/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step42-boundary.md sha256 {sha(PLAN)}.
CHECK r1 not accepted at n=1 (check-report-step42-r1.md {sha(S42+'/check-report-step42-r1.md')}); corrective scope: keys step42-no-mark-classification, step42-iteration-bound-endpoints (evidence round 1, step42-iteration-bound-endpoints-observation.md {sha(S42+'/step42-iteration-bound-endpoints-observation.md')}), step42-report-numeric-consistency. n=1 snapshots preserved (n1-snapshots/manifest.log {sha(S42+'/n1-snapshots/manifest.log')}).
Boundary pair opened against: bf1c63d58d796f902950cce7dd72739bd6ff478ddd2a12d10e6a1a770f7b4177; n=1 freeze pair corrected against: 4da599addc6be0bf70ea2b4b7b0b0afbf9c5d85fd7fed64f125a5414c4926816.

## Candidate identity (exact files CHECK must judge)

- observation-step42.md {sha(S42+'/observation-step42.md')}
- do-report-step42.md {sha(S42+'/do-report-step42.md')}
- src/kernel.ll {sha(S42+'/src/kernel.ll')}
- src/stamp.c {sha(S42+'/src/stamp.c')}
- host/Program.cs {sha(S42+'/host/Program.cs')}
- host/host.csproj {sha(S42+'/host/host.csproj')}
- inspector/Program.cs {sha(S42+'/inspector/Program.cs')}
- run_step42.py {sha(S42+'/run_step42.py')}
- analyze42.py {sha(S42+'/analyze42.py')}
- verify42.py {sha(S42+'/verify42.py')}
- analyze42_n2.py {sha(S42+'/analyze42_n2.py')}
- verify42_n2.py {sha(S42+'/verify42_n2.py')}
- logs/analysis42.json {sha(S42+'/logs/analysis42.json')}
- logs/verify-step42.log {sha(S42+'/logs/verify-step42.log')}
- logs/endpoint-proof-step42.csv {sha(S42+'/logs/endpoint-proof-step42.csv')}
- logs/endpoint-summary-step42.log {sha(S42+'/logs/endpoint-summary-step42.log')}
- logs/analysis42-corrected-summary.log {sha(S42+'/logs/analysis42-corrected-summary.log')}
- logs/verify-step42-n2.log {sha(S42+'/logs/verify-step42-n2.log')}
- check-report-step42-r1.md {sha(S42+'/check-report-step42-r1.md')}
- step42-iteration-bound-endpoints-observation.md {sha(S42+'/step42-iteration-bound-endpoints-observation.md')}

## Evidence index

- runs/r{{1..5}}-65536-{{control,forced}}-{{managed,native}}/ (20 cells: run.log wrapper with argv/exit+summary line, decode.log, raw.nettrace, events.csv, anchors.csv, clocks.csv, points.bin 2048 batches x 259 int64)
- logs/host-timing-equivalent: logs/host-verify.log {sha(S42+'/logs/host-verify.log')} (managed=native=native-unstamped, n=256/4096/65536)
- logs/stampcost-1..3.log (instrumentation impact, stamped vs unstamped blocks)
- logs/inspector-host.log {sha(S42+'/logs/inspector-host.log')} (ordinary P/Invoke metadata, suppress-typeref-count=0)
- logs/il-inspect.log {sha(S42+'/logs/il-inspect.log')} (ManagedKernel body in measured host.dll)
- logs/analysis42-summary.log {sha(S42+'/logs/analysis42-summary.log')} (original n=1, preserved)
- logs/endpoint-run-n2.log {sha(S42+'/logs/endpoint-run-n2.log')} (analyze42_n2.py exit 0 on saved traces)
- n1-snapshots/manifest.log {sha(S42+'/n1-snapshots/manifest.log')} (n=1 candidate/report/evidence preserved pre-edit)
- logs/first-failed-smoke.log, logs/first-failed-verify42-v1.log, logs/first-failed-verify42-v2.log (preserved failed attempts)
- logs/env-*.log (dotnet/gcc/trace/opt/llc/llvm-config/python/cpu/git identities), logs/build-*.log (argv/env/exit per build, pinned LLVM14)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- GC-PROGRESS-1: audit/rebuild kernels via run_step42.py logs; confirm IL body in the
  measured host.dll (il-inspect.log), LLVM IR body, identical verify results vs Python
  model, in-kernel marks in both kernels, ordinary P/Invoke metadata (inspector), and
  the stated differences from #62 methodology in observation-step42.md.
- GC-PROGRESS-2: recompute from raw runs/*/events.csv+anchors.csv+clocks.csv+points.bin:
  guaranteed inner windows [SuspendEEStop+ehi, RestartEEStart+elo] (per-cell event
  widths native-forced <=1449ns, overall <=1455ns / native-clock <=40ns), strict-inside
  mark counting, forced blocking confirmed by Gen2 deltas + forcedCalls (not GC call
  elapsed time); managed-forced 0 marks as negative control. (Met at n=1; recheck only
  if the corrective recomputation disturbs it.)
- GC-PROGRESS-3 (corrective focus): audit logs/endpoint-proof-step42.csv against raw
  points.bin for every affected window — 19 no-mark windows with rigorous upper bound
  0 inside the inner window (adjacent final mark k256 before L, next batch start >= R),
  the single one-mark window with rigorous LB 0 (counted-mark evidence only), and the
  corrected rigorous median LB 27392 (stamp-gap/final-mark semantics); check corrected
  numerics (managed-forced inner p50 472158ns, per-cell clock maxima, stampcost
  per-mark units native +17.054 / managed +15.585 ns); control comparable intervals and
  natural-collection wording as at n=1.
- Compatibility: verify42_n2.py compat vs a35bd10c25993937e578e981adc92c2c908fc7a4
  (diff confined to .pdca/); baseline make verify-frontend exit 0 32 passed at task start.
  Kernels/timing artifacts unchanged from n=1 by hash (verify42_n2 checks).

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts=[header,
"===== pdca references/check.md =====\n"+rd("/home/alex/.agents/skills/pdca/references/check.md"),
"===== pdca-coder SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
"===== pdca-dotnet SKILL.md =====\n"+rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
"===== frozen PLAN step42 boundary (verbatim) =====\n"+rd(PLAN),
"<!-- end CHECK handoff -->"]
text="".join(p if p.endswith("\n") else p+"\n" for p in parts)
open(OUT,"w",encoding="utf-8").write(text)
disk=open(OUT,encoding="utf-8").read()
assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
