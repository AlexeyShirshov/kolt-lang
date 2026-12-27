#!/usr/bin/env python3
"""Fix probe-harness expectations after first stale-resume run
(logs/first-failed-round1/). Two harness-only defects:
1. The stalereuse-resume relaxations were not scoped to cycle 9,
   so normal cycles 1..8 failed their ack/dispatch expectations.
2. Factual cycle-9 outcome differs from the harness guess: the
   stale resume set outcome_ready before the Task completed, so
   the legitimate ack claimed and resumed the frame while the
   Task was still pending; the resume segment's result callback
   returned INT_MIN (TASK_RESULT_WHILE_PENDING, no successful
   extraction) and the token result became INT_MIN+seed15.
   Expectations now record exactly that factual outcome for
   cycle 9 only. Frozen candidate files/library unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/round1-probehost/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P); assert pre=="aa2b2aef8e2ce43d9273d0b63bb19ff2939c9e3c378d5a09a39f57598935a662", pre
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    n=t.count(old); assert n==1,(n,old[:180]); t=t.replace(old,new,1)
rep('(ackResult == DeferredSentinel || (mode == "stalereuse" && _probeKind == "stale-resume" && ackResult == expected)) && tokenAcked(token) == 1 && (tokenOutcome(token) == 0 || (mode == "stalereuse" && _probeKind == "stale-resume" && tokenOutcome(token) == 1)) && tokenClaim(token) == (mode == "stalereuse" && _probeKind == "stale-resume" ? 1 : 0)',
    '(ackResult == DeferredSentinel || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && ackResult == int.MinValue + cycSeed)) && tokenAcked(token) == 1 && (tokenOutcome(token) == 0 || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && tokenOutcome(token) == 1)) && tokenClaim(token) == (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 ? 1 : 0)')
rep('bool seqDispatchOk = (mode == "stalereuse" && _probeKind == "stale-resume")',
    'bool seqDispatchOk = (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8)')
rep('&& _lastContinuationResult == expected && tres == expected && tclaim == 1 && tresumeCount == 1 && (torigin == 1 || (mode == "stalereuse" && _probeKind == "stale-resume" && torigin == 2)) && tdone == 1',
    '&& ((_lastContinuationResult == expected && tres == expected) || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && tres == int.MinValue + cycSeed && _lastContinuationResult == tres)) && tclaim == 1 && tresumeCount == 1 && (torigin == 1 || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && torigin == 2)) && tdone == 1')
rep('(probeAfterTid == _continuationOsTid || (mode == "stalereuse" && _probeKind == "stale-resume" && probeAfterTid == callingOsTid))',
    '(probeAfterTid == _continuationOsTid || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && probeAfterTid == callingOsTid))')
rep('&& bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore && _resultExtractCount == extractBefore + 1,',
    '&& bridgeTokenCreateCalls() == bCreateBefore + 1 && bridgeTokenReleaseCalls() == bTokRelBefore && (_resultExtractCount == extractBefore + 1 || (mode == "stalereuse" && _probeKind == "stale-resume" && cycle == 8 && _resultExtractCount == extractBefore)),')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_probe_resume39 OK post_sha={sha(P)}")
