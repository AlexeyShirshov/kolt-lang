#!/usr/bin/env python3
"""Fix after first sequential runs (logs/first-failed-seq/): all 200
cycles and all 199 predecessor probes passed, but the pre-cleanup
bridge-deltas Expect wrongly required bridgeTokenReleaseCalls to
already be +1 -- the token release happens during cleanup after
that check. Correct the expectation (release delta 0 pre-cleanup,
+1 asserted in the cleanup Expect). Candidate bridge/source/IR
unchanged; host expectation only."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/host-sequential/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P); assert pre=="84f8c5cd75a9b3513b07c84126569b72d9a756fa8cb21ea7a9239ea130952a5d", pre
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    assert t.count(old)==1, (t.count(old), old[:160])
    t=t.replace(old,new,1)
rep("&& bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore + 1 && _resultExtractCount == extractBefore + 1,",
    "&& bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore && _resultExtractCount == extractBefore + 1,")
rep("faultCode/cancelCode deltas 0, token create/release deltas 1/1 (one pending operation through the generated path)",
    "faultCode/cancelCode deltas 0, token create delta 1 and token release delta 0 pre-cleanup (release counted in cleanup below; one pending operation through the generated path)")
rep("&& hrel2 == 0 && Table.Count == 0 && liveAfter == 0",
    "&& hrel2 == 0 && bridgeTokenReleaseCalls() == bTokRelBefore + 1 && Table.Count == 0 && liveAfter == 0")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_bridge_delta39 OK post_sha={sha(P)}")
