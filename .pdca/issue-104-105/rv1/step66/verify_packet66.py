#!/usr/bin/env python3
"""Verify Step 66 pending packet completeness against frozen sources:
prefix inherited verbatim from accepted Step 65 packet (title only),
full check.md section equals base file, PLAN section verbatim, all
pins recompute, end marker is last line."""
import hashlib, os, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S66=WT+"/.pdca/issue-104-105/rv1/step66"
PKT=S66+"/check-packet-step66-pending-attestation.md"
P65=WT+"/.pdca/issue-104-105/rv1/step65/check-packet-step65-pending-attestation.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step66-boundary.md"
CHECKMD="/home/alex/.agents/skills/pdca/references/check.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def read(p): return open(p,encoding="utf-8").read()
fails=[]
def ck(label,cond,detail=""):
    print(("PASS " if cond else "FAIL ")+label+(" "+detail if detail else ""))
    if not cond: fails.append(label)
pkt=read(PKT); p65=read(P65)
ck("packet-title", pkt.startswith("# CHECK packet — Step 66 PENDING primary attestation (NOT a ready receipt)"))
m65="## PLAN Step 65 boundary (complete, verbatim)"
prefix65=p65.split(m65,1)[0].replace("# CHECK packet — Step 65 PENDING primary attestation (NOT a ready receipt)",
                                     "# CHECK packet — Step 66 PENDING primary attestation (NOT a ready receipt)",1)
m66="## PLAN Step 66 boundary (complete, verbatim)"
ck("plan-marker", m66 in pkt)
prefix=pkt.split(m66,1)[0] if m66 in pkt else ""
ck("prefix-verbatim-from-step65", prefix==prefix65, f"prefix_len={len(prefix)} expected={len(prefix65)}")
# check.md section verbatim
h="## Contract: pdca/references/check.md (complete, verbatim)"
nxt="## Overlay contract: pdca-coder selected sections (verbatim, exact headings)"
checkmd=read(CHECKMD)
if h in pkt and nxt in pkt:
    section=pkt.split(h,1)[1].split(nxt,1)[0]
    # section should contain the full check.md text (modulo surrounding blank lines)
    ck("checkmd-complete-verbatim", checkmd.strip() in section, f"section_len={len(section)} check_len={len(checkmd)}")
else:
    ck("checkmd-section-present", False)
for needle in ["## Existing-test compatibility","## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)",
               "## .NET toolchain and commands","### Freeze order and line endings","### Test host safety (DO and CHECK)",
               "check-receipt-step1-ready.md","scout-issue-104.md","scout-issue-105.md",
               "105-EARLY-CANCEL-1","105-EARLY-CANCEL-2","105-EARLY-CANCEL-3"]:
    ck(f"contains:{needle[:40]}", needle in pkt)
plan=read(PLAN)
ck("plan-sha", sha(PLAN)=="1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb")
ck("plan-verbatim-in-packet", plan.strip() in pkt)
lines=[ln for ln in pkt.splitlines() if ln.strip()]
ck("end-marker-last-line", lines and lines[-1].strip()=="<!-- end CHECK handoff -->", lines[-1] if lines else "EMPTY")
ck("not-ready-receipt", "NOT a ready receipt" in pkt.splitlines()[0] and "check-receipt-step66-ready" not in pkt)
# pins
pin_lines=re.findall(r"^  - (\S+) sha256=([0-9a-f]{64})$", pkt, re.M)
ck("pins-present", len(pin_lines)>=200, f"pins={len(pin_lines)}")
bad=[]
for rel,exp in pin_lines:
    p=os.path.join(S66,rel)
    if not os.path.isfile(p) or sha(p)!=exp:
        bad.append(rel)
ck("pins-recompute", not bad, f"bad={bad[:10]}")
for rel in ["observation-step66.md","do-report-step66.md","host/Program.cs","compiler/kolt_cancel_native.py",
            "bridge/bridge.c","fixture-cancel/Reader.cs","run_step66.py","verify_step66.py","earlycancel_predicate66.py",
            "logs/verify-step66.log","logs/earlycancel-summary.log"]:
    ck(f"pin:{rel}", any(r==rel for r,_ in pin_lines))
print(f"packet sha256={sha(PKT)} size={os.path.getsize(PKT)} pins={len(pin_lines)} failures={fails}")
sys.exit(1 if fails else 0)
