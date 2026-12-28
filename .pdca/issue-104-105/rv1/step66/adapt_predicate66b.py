#!/usr/bin/env python3
"""Race-tolerant partial order for ack-first regression modes in the
step66 predicate: HOST_*_GATE_DONE/HOST_CANCEL_REQUEST_RETURNED
prints by loop owner A race with CLR_CONTINUATION_ENTER on B (both
after the gate request), and the gate status snapshot can read
Missing after B already extracted+released. Terminal binding stays
via fixture return, antecedentStatus and TASK_*_EXTRACT. Also fixes
the cancelbefore order list: HOST_CANCEL_GATE_DONE_BEFORE_ACK is
printed after the deferred wait, i.e. after CLR_CONTINUATION_DEFERRED."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/earlycancel_predicate66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="acd143a173a2615f2f728e95d4c73ad2fd8ff970399248944887d07f24accc3d", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

# cancelbefore order: gate_done after deferred (synchronised by _deferredEvent)
rep('''            order = ["HOST_YIELD_OBSERVED", "HOST_CANCEL_REQUESTING_BEFORE_ACK ", "HOST_CANCEL_GATE_DONE_BEFORE_ACK",
                     "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
                     "CLR_CONTINUATION_DEFERRED", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",''',
'''            order = ["HOST_YIELD_OBSERVED", "HOST_CANCEL_REQUESTING_BEFORE_ACK ",
                     "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
                     "CLR_CONTINUATION_DEFERRED", "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",''')

# ack-first cancel order: drop REQUEST_RETURNED from total order, partial check after
rep('''            order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                     "HOST_CANCEL_REQUESTING ", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]''',
'''            order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                     "HOST_CANCEL_REQUESTING ", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                     "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT "]
            if idx(out, "HOST_CANCEL_REQUESTING ") > idx(out, "HOST_CANCEL_REQUEST_RETURNED"):
                reasons.append("HOST_CANCEL_REQUEST_RETURNED precedes HOST_CANCEL_REQUESTING")''')

# ack-first cancel gate: accept Missing post-release snapshot
rep('''            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
            if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") != "Canceled" or fld(gate, "acked") != "1":
                reasons.append("HOST_CANCEL_REQUEST_RETURNED does not prove same-task terminal Canceled after ack")''',
'''            gate = next((ln for ln in lines if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
            if fld(gate, "cancelRet") != "1" or fld(gate, "taskStatus") not in ("Canceled", "Missing") or fld(gate, "acked") != "1":
                reasons.append("HOST_CANCEL_REQUEST_RETURNED does not prove same-task terminal Canceled after ack (Canceled, or Missing after the continuation already extracted+released)")
            if fld(gate, "taskStatus") == "Missing" and fld(gate, "bridgeRelease") != "1":
                reasons.append("HOST_CANCEL_REQUEST_RETURNED Missing without the single release (unexplained handle disappearance)")''')

# cancelmig gate outcome/claim: accept post-release snapshot outcome=1 claim=1 too
rep('''            if fld(gate, "outcome") != "0" or fld(gate, "claim") != "0":
                reasons.append("cancelmig HOST_CANCEL_REQUEST_RETURNED does not prove outcome held (outcome=0 claim=0) at the cancellation gate after ack")''',
'''            if not ((fld(gate, "outcome") == "0" and fld(gate, "claim") == "0" and fld(gate, "taskStatus") == "Canceled")
                    or (fld(gate, "outcome") == "1" and fld(gate, "claim") == "1" and fld(gate, "taskStatus") == "Missing")):
                reasons.append("cancelmig HOST_CANCEL_REQUEST_RETURNED snapshot is neither pre-claim (Canceled outcome=0 claim=0) nor post-release (Missing outcome=1 claim=1) at the cancellation gate after ack")''')

# fault order: drop GATE_DONE from total order, partial check
rep('''        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT "]''',
'''        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "LOOP_DISPATCH_EXECUTED item=1",
                 "HOST_FAULTING_GATE ", "CLR_CONTINUATION_ENTER",
                 "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
                 "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT "]
        if idx(out, "HOST_FAULTING_GATE ") > idx(out, "HOST_FAULT_GATE_DONE"):
            reasons.append("HOST_FAULT_GATE_DONE precedes HOST_FAULTING_GATE")''')
rep('''        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") != "Faulted" or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack")''',
'''        if fld(gate, "faultRet") != "1" or fld(gate, "taskStatus") not in ("Faulted", "Missing") or fld(gate, "acked") != "1":
            reasons.append("HOST_FAULT_GATE_DONE does not prove same-task Faulted after ack (Faulted, or Missing after the continuation already extracted+released)")''')

# after order: drop GATE_COMPLETED from total order, partial check
rep('''        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ", "HOST_GATE_COMPLETED ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 "]''',
'''        order = ["HOST_YIELD_ACK ", "HOST_ACK_RETURN ", "HOST_COMPLETING_GATE ",
                 "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 "]
        if idx(out, "HOST_COMPLETING_GATE ") > idx(out, "HOST_GATE_COMPLETED "):
            reasons.append("HOST_GATE_COMPLETED precedes HOST_COMPLETING_GATE")''')

open(P,"w",encoding="utf-8").write(t)
print("adapt_predicate66b PASS sha256="+sha(P))
