#!/usr/bin/env python3
"""Verify Step 32 pending packet completeness (read-only).
Checks: exact check.md verbatim, selected coder/dotnet sections verbatim
by heading extraction, boundary PLAN verbatim, end marker last line,
brief present, no ready-receipt claim as packet kind, pin hashes match
current files for the named candidate sources."""
import hashlib, os, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step32"
PKT=STEP+"/check-packet-step32-pending-attestation.md"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step32-boundary.md"
CODER_HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase — DO and CHECK)","### Security boundaries"]
DOTNET_HEADINGS=["## .NET toolchain and commands","### Semantic tooling for C# symbols","### Tests are judged on the applicable complete scope","### Coverage comparison and report reuse","### Freeze order and line endings","### Integration lane","### Test host safety (DO and CHECK)"]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(path, heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#")); start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading: start=i; break
    assert start is not None, (path,heading)
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#"):
            if len(ln)-len(ln.lstrip("#"))<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
text=open(PKT,encoding="utf-8").read()
fails=[]
check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
if check_md.rstrip() not in text: fails.append("check.md verbatim missing")
for h in CODER_HEADINGS:
    if extract(CODER,h).rstrip() not in text: fails.append("coder section missing: "+h)
for h in DOTNET_HEADINGS:
    if extract(DOTNET,h).rstrip() not in text: fails.append("dotnet section missing: "+h)
plan=open(PLAN,encoding="utf-8").read()
if plan.rstrip() not in text: fails.append("plan verbatim missing")
if text.splitlines()[-1]!="<!-- end CHECK handoff -->": fails.append("end marker not last line")
if "## Cycle brief" not in text or "mode: candidate" not in text: fails.append("cycle brief missing")
if "PENDING primary attestation" not in text.split("## Cycle brief")[0]: fails.append("pending-attestation header missing in pre-brief part")
for rel in ["compiler/kolt_cancel_native.py","bridge/bridge.c","host/Program.cs","fixture-cancel/Reader.cs","observation-step32.md","do-report-step32.md","run_step32.py","verify_step32.py","cancel_predicate32.py","logs/verify-step32.log","logs/cancel-summary.log","logs/regression-cancel-summary.log"]:
    h=sha(os.path.join(STEP,rel))
    if h not in text: fails.append("pin mismatch "+rel)
print("packet_sha256="+sha(PKT)+" bytes="+str(os.path.getsize(PKT)))
print("fails="+repr(fails))
sys.exit(1 if fails else 0)
