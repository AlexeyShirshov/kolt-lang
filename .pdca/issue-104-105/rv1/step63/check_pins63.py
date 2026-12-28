#!/usr/bin/env python3
import hashlib, os, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step63"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
packet=open(STEP+"/check-packet-step63-pending-attestation.md",encoding="utf-8").read()
pins=re.findall(r"^\s+- (\S+) sha256=([0-9a-f]{64})\s*$", packet, re.M)
print(f"pins={len(pins)} packet_sha={sha(STEP+'/check-packet-step63-pending-attestation.md')}")
bad=[]
for rel,exp in pins:
    p=os.path.join(STEP,rel)
    if not os.path.isfile(p): bad.append((rel,exp,"MISSING"))
    elif sha(p)!=exp: bad.append((rel,exp,sha(p)))
for rel,exp,act in bad:
    print(f"MISMATCH {rel} packet={exp} live={act}")
print(f"mismatches={len(bad)}")
sys.exit(1 if bad else 0)
