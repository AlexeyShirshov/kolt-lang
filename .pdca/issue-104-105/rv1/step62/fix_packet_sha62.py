#!/usr/bin/env python3
"""Pre-attestation freeze repair (before any primary attestation of the
freeze pair): the freeze copy log header said Step 61 and the packet
builder initially pinned that log (written after the packet). Fixed the
copy script header, excluded the freeze log from packet pins, rebuilt
the packet; this script rebinds the frozen packet sha in status (same
length hex, 4 occurrences from freeze_status62.py) before recopying the
checkpoint. No candidate/evidence content changes."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
PKT=WT+"/.pdca/issue-104-105/rv1/step62/check-packet-step62-pending-attestation.md"
OLD="e25e35c51015dd356028fae233b52c5f9d083da0c46097b69f689803c2f9842f"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
new=sha(PKT)
t=open(STATUS,encoding="utf-8").read()
c=t.count(OLD)
assert c==4, c
t=t.replace(OLD,new)
open(STATUS,"w",encoding="utf-8").write(t)
print(f"packet sha rebound old={OLD} new={new} occurrences={c} status_sha256={sha(STATUS)}")
