#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S=WT+"/.pdca/issue-104-105/rv1/step28"
pkt=open(S+"/check-packet-step28-pending-attestation.md",encoding="utf-8").read()
check=open("/home/alex/.agents/skills/pdca/references/check.md",encoding="utf-8").read()
plan=open(WT+"/.pdca/issue-104-105/rv1/plan-step28-boundary.md",encoding="utf-8").read()
coder=open("/home/alex/.agents/skills/pdca-coder/SKILL.md",encoding="utf-8").read()
dotnet=open("/home/alex/.agents/skills/pdca-dotnet/SKILL.md",encoding="utf-8").read()
heads=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase — DO and CHECK)","### Security boundaries","## .NET toolchain and commands","### Semantic tooling for C# symbols","### Tests are judged on the applicable complete scope","### Coverage comparison and report reuse","### Freeze order and line endings","### Integration lane","### Test host safety (DO and CHECK)"]
def extract(text, heading):
    lines=text.splitlines(); lvl=len(heading)-len(heading.lstrip("#")); start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading: start=i; break
    assert start is not None, heading
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#") and len(ln)-len(ln.lstrip("#"))<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
ok=[]
ok.append(("check.md verbatim complete", check.rstrip() in pkt))
ok.append(("plan verbatim complete", plan.rstrip() in pkt))
for h in heads[:7]: ok.append((f"coder section {h}", extract(coder,h).rstrip() in pkt))
for h in heads[7:]: ok.append((f"dotnet section {h}", extract(dotnet,h).rstrip() in pkt))
ok.append(("last line marker", pkt.splitlines()[-1]=="<!-- end CHECK handoff -->"))
ok.append(("pending not ready wording", "NOT a ready receipt" in pkt and "PENDING primary attestation" in pkt))
ok.append(("no step27 packet title", "CHECK packet — Step 27" not in pkt))
ok.append(("no pending trap claim", "PENDING_UNSUPPORTED_BRIDGE exit" not in pkt))
for label,cond in ok: print(("PASS " if cond else "FAIL ")+label)
print(f"packet verify {sum(1 for _,c in ok if c)}/{len(ok)} PASS sha256={hashlib.sha256(pkt.encode()).hexdigest()} bytes={len(pkt.encode())}")
raise SystemExit(0 if all(c for _,c in ok) else 1)
