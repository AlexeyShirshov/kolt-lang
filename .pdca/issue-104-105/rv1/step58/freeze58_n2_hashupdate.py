#!/usr/bin/env python3
"""Step 58 corrective freeze hash coherence update: freeze_correct58.py
anchor was fixed after the first packet build, changing its hash; the
packet/do-report were rebuilt (new shas below) and the already-frozen
status bindings (corrective DO paragraph + freeze progress row) are
updated to the rebuilt do-report/packet shas. No other status change.
After this write: external checkpoint copy only, then status unchanged."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
S58 = WT + "/.pdca/issue-104-105/rv1/step58"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
OLD_DO = "b7898e89c203ae3d60dfc0c27906a6b7e4a7b580ff4903a5e5dbb13d793e817f"
OLD_PKT = "e14a65440f69f01ea07bc63cd79938fc57c25f4578c13da6f36d318eee8eb9ee"
NEW_DO = sha(S58 + "/do-report-step58.md")
NEW_PKT = sha(S58 + "/check-packet-step58-pending-attestation.md")
assert NEW_DO == "7cbc4304ac1b6382c6d13f15dd8157cc45334ba2b28255f7152c7d06cf063f1a", NEW_DO
assert NEW_PKT == "9532f922d62fe8be43d9c5130e6e0e0123de75c9b24d24497913a984c383c419", NEW_PKT
t = open(STATUS, encoding="utf-8").read()
assert t.count(OLD_DO) == 2, t.count(OLD_DO)   # corrective DO paragraph + freeze row
assert t.count(OLD_PKT) == 2, t.count(OLD_PKT)
t = t.replace(OLD_DO, NEW_DO).replace(OLD_PKT, NEW_PKT)
open(STATUS, "w", encoding="utf-8").write(t)
print(f"hashupdate OK do {OLD_DO[:8]}->{NEW_DO[:8]} pkt {OLD_PKT[:8]}->{NEW_PKT[:8]} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
