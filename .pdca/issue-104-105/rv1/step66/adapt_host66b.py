#!/usr/bin/env python3
"""Fix the ack-first regression gate observations in the step66 host
(race found in runner first pass, preserved in
logs/first-failed-runner/): in ack-first orderings the continuation
on B can extract the outcome and release the handle before loop
owner A prints HOST_CANCEL_REQUEST_RETURNED / HOST_FAULT_GATE_DONE,
so a post-gate QueryStatus can read Missing instead of the terminal
state. Capture the status once and accept Canceled/Faulted-or-Missing
there; terminal binding remains by the fixture return (1 only on
observed terminal transition), CLR_CONTINUATION_ENTER
antecedentStatus and TASK_*_EXTRACT, all still checked. The credited
cancelbefore block is unchanged (its deferred continuation releases
nothing, so its gate observation is race-free)."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/host/Program.cs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="c22b12cffa4bda1b992c8646c204ad48fde0bf1bcef7048ef25d7dc39668887d", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

rep('''                Console.WriteLine($"HOST_CANCEL_REQUEST_RETURNED handle={handle} cancelRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Canceled",
                    $"cancel gate ret/status={cret}/{QueryStatus(handle)} expected=1/Canceled (the SAME task terminally Canceled only after the yield acknowledgement above; the request alone without the observed terminal Canceled state would not be credited)");''',
'''                string cancelStatusAfter = QueryStatus(handle);
                string cancelStateAfter = QueryState(handle);
                Console.WriteLine($"HOST_CANCEL_REQUEST_RETURNED handle={handle} cancelRet={cret} taskStatus={cancelStatusAfter} taskState={cancelStateAfter} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} bridgeRelease={bridgeReleaseCalls()} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && (cancelStatusAfter == "Canceled" || cancelStatusAfter == "Missing"),
                    $"cancel gate ret/status={cret}/{cancelStatusAfter} expected=1/Canceled-or-Missing (fixture RequestCancelPending returned 1 only after observing IsCanceled on the SAME task after the yield acknowledgement; Missing means the continuation thread already extracted the canceled outcome and released the handle before this observation -- terminal binding is then by antecedentStatus=Canceled and TASK_CANCEL_EXTRACT below)");''')

rep('''                Console.WriteLine($"HOST_FAULT_GATE_DONE handle={handle} faultRet={cret} taskStatus={QueryStatus(handle)} taskState={QueryState(handle)} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && QueryStatus(handle) == "Faulted",
                    $"fault gate ret/status={cret}/{QueryStatus(handle)} expected=1/Faulted (the SAME task faulted only after the yield acknowledgement above)");''',
'''                string faultStatusAfter = QueryStatus(handle);
                string faultStateAfter = QueryState(handle);
                Console.WriteLine($"HOST_FAULT_GATE_DONE handle={handle} faultRet={cret} taskStatus={faultStatusAfter} taskState={faultStateAfter} acked={tokenAcked(token)} outcome={tokenOutcome(token)} claim={tokenClaim(token)} thread={ThreadId} osTid={OsTid()}");
                Console.Out.Flush();
                Expect(cret == 1 && (faultStatusAfter == "Faulted" || faultStatusAfter == "Missing"),
                    $"fault gate ret/status={cret}/{faultStatusAfter} expected=1/Faulted-or-Missing (the SAME task faulted only after the yield acknowledgement above; Missing means the continuation thread already extracted the fault and released the handle before this observation -- terminal binding is then by antecedentStatus=Faulted and TASK_FAULT_EXTRACT below)");''')

open(P,"w",encoding="utf-8").write(t)
print("adapt_host66b PASS sha256="+sha(P))
