#!/usr/bin/env python3
"""Assemble Step 44 evidence-round-1 recheck packet (PENDING attestation).
Candidate pins are re-emitted from the frozen pending packet (recomputed
hashes must match); body (complete check.md + pdca-coder + pdca-dotnet +
frozen PLAN verbatim) is taken verbatim from the frozen packet after its
check.md marker. End marker last line. Read-back verified."""
import hashlib, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S44=WT+"/.pdca/issue-104-105/rv1/step44"
OUT=S44+"/check-packet-step44-round1-pending-attestation.md"
PENDING=S44+"/check-packet-step44-pending-attestation.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def rd(p): return open(p,encoding="utf-8").read()
assert sha(PENDING)=="a766e39b85696162f475ec670eea4445815f1bcd8c852138d6179297f1ccbfd7"
packet=rd(PENDING)
pins=re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
assert len(pins)>=12, len(pins)
for rel, expected in pins:
    assert sha(S44+"/"+rel)==expected, rel
marker="===== pdca references/check.md ====="
assert marker in packet
body=marker+packet.split(marker,1)[1]
assert body.rstrip().endswith("<!-- end CHECK handoff -->")
body=body.rstrip()[: -len("<!-- end CHECK handoff -->")].rstrip()+"\n"
round1_files=[
 "check-report-step44-r1.md",
 "scout-step44-batch0-caller-loop-round1.md",
 "step44-batch0-caller-loop-attribution-round1.md",
 "caller_loop_inspect44.py",
 "logs/callerloop-ilspy-host-il.log",
 "logs/callerloop-objdump-control-main.log",
 "logs/callerloop-nm-control.log",
 "logs/callerloop-inspection-summary.log",
]
header=f"""# CHECK packet — Step 44 evidence round 1 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the round-1 freeze checkpoint pair by primary.
Ready recheck receipt is issued only after that attestation; do not run recheck from
this pending packet. Sole writer Step 44: ses_d461e7536ffeOKdhfr61lILsX2,
N=44/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step44-boundary.md sha256 05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839.
Frozen candidate unchanged (evidence-only round 1, counters unchanged, no timing/product reruns or rebuild):
observation-step44.md {sha(S44+'/observation-step44.md')}; do-report-step44.md {sha(S44+'/do-report-step44.md')};
check-packet-step44-pending-attestation.md {sha(PENDING)}; check-receipt-step44-ready.md {sha(S44+'/check-receipt-step44-ready.md')}.

## Round-1 finding and evidence identity

- Finding: step44-batch0-caller-loop-attribution (105-TRANSITION-2 unverified at CHECK r1; arithmetic/headline confirmed, caller-loop work comparability not established).
- check-report-step44-r1.md {sha(S44+'/check-report-step44-r1.md')} (literal CHECK source pinned verbatim; verdict not accepted, route CHECK -> DO evidence-only round 1)
- scout-step44-batch0-caller-loop-round1.md {sha(S44+'/scout-step44-batch0-caller-loop-round1.md')} (literal scout source pinned verbatim)
- step44-batch0-caller-loop-attribution-round1.md {sha(S44+'/step44-batch0-caller-loop-attribution-round1.md')} (round-1 evidence observation: IL + objdump enumeration, denominators/hashes recomputed, residual bound, inseparable lump and unobservable JIT aspects explicit)
- caller_loop_inspect44.py {sha(S44+'/caller_loop_inspect44.py')} (read-only inspection driver; no candidate rebuild/reruns)
- logs/callerloop-ilspy-host-il.log {sha(S44+'/logs/callerloop-ilspy-host-il.log')} (IL of saved host.dll sha256 b4f7a11c402bca345a37c3f12ffa462a7bc3f69a3d08c1b4e26aa1bae9e858b5)
- logs/callerloop-objdump-control-main.log {sha(S44+'/logs/callerloop-objdump-control-main.log')} (objdump -d main of saved control sha256 bcf028630a2b9f3413e5d82145897aed791ae919e21bb49bdc1a7e2ce54484fe)
- logs/callerloop-nm-control.log {sha(S44+'/logs/callerloop-nm-control.log')}
- logs/callerloop-inspection-summary.log {sha(S44+'/logs/callerloop-inspection-summary.log')} (24 packet pins re-verified, denominators 61x2, batch0 kernel/headline recomputed, mempty-nativeempty quartile interval)

## Frozen candidate identity (re-emitted pins, recomputed at packet build)

""" + "".join(f"- {rel} {expected}\n" for rel, expected in pins) + f"""
## Proving route for recheck (CHECK owns the verdict)

- Finding step44-batch0-caller-loop-attribution: judge from preserved artifacts enumerated in the round-1 observation — IL of saved host.dll (path selection branches before loop heads, once per rep; pinvoke/mempty loop bodies identical outside call by opcode sequence/count, differing only in local slots and callee token; ManagedEmpty body ldarg.1/ret) and objdump of saved control main (selection cmp/je once per rep before loops; nativebatch/nativeempty loop bodies identical 6 outside-call instructions in same registers, differ only in callee and buffer-address materialization mov rdi,r12 vs lea rdi,[bufE]). Residual bound: per-rep dispatch amortized over 200000 calls/rep at batch0; native kernel_term interval [-0.422,+0.293] ns/call bounds native loop+kernel-entry difference; managed JIT machine code is NOT preserved and not claimed identical — stub/pinning/marshaling/GC-transition/call-site lump remains explicitly named inside headline. Candidate, counters and raw timing unchanged; verify the 24 pins and denominators above independently.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN — verbatim from frozen pending packet)

"""
text=header+body+"\n<!-- end CHECK handoff -->\n"
assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
open(OUT,"w",encoding="utf-8").write(text)
disk=open(OUT,encoding="utf-8").read()
assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} pins_verified={len(pins)} last_line_ok=True")
