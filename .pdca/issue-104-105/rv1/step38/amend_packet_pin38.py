#!/usr/bin/env python3
"""Amend status packet-sha references after packet rebuild (pin refresh
for freeze_round3_38.py anchor fix). Bookkeeping only: candidate,
counters and measurements unchanged. Appends one progress row."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
OLD="4da2efa5fc11c0467d95265d931cb58a5833ac5bd78e608e98fd99a9f9afaa21"
NEW=hashlib.sha256(open(STEP+"/check-packet-step38-pending-attestation.md","rb").read()).hexdigest()
assert NEW!=OLD
t=open(STATUS,encoding="utf-8").read()
n=t.count(OLD)
assert n>=1, n
t=t.replace(OLD,NEW)
row=f"{NOW} | DO | r1 | n=3 | packet pin refresh (bookkeeping only): freeze_round3_38.py anchor corrected after first packet build (defect-history anchor stale), packet rebuilt pinning the corrected script (931 pins, exit 0); status packet-sha references amended {OLD[:8]}…->{NEW[:8]}…; candidate/source/IR/raw measurements unchanged, no reruns, counters unchanged | step38/check-packet-step38-pending-attestation.md (sha256 {NEW})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
import hashlib as h
print(f"amended occurrences={n} new_pkt={NEW} post_sha={h.sha256(open(STATUS,'rb').read()).hexdigest()} size={os.path.getsize(STATUS)}")
