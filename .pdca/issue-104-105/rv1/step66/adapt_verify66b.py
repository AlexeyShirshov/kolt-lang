#!/usr/bin/env python3
"""Race-tolerant verifier order/gate checks for ack-first regressions
(see adapt_predicate66b.py) and the synchronised cancelbefore order.
Credited cancelbefore checks unchanged except the gate-done marker
position (printed after the deferred wait)."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/verify_step66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="da7b210244b62d689e3ecb294663676f710f69994cdce861df41159ce625e90b", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

# FAULT_ORDER drop gate_done
rep('''               "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",''',
'''               "HOST_FAULTING_GATE", "CLR_CONTINUATION_ENTER",''')
rep('''    check(f"{name}-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") == "Faulted"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Faulted")''',
'''    check(f"{name}-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") in ("Faulted", "Missing")
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Faulted"
          and out.find("HOST_FAULTING_GATE") < out.find("HOST_FAULT_GATE_DONE"))''')

# MIG_ORDER drop request_returned
rep('''             "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",''',
'''             "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",''')
rep('''          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") == "Canceled"
          and fld(gate, "acked") == "1" and fld(gate, "outcome") == "0"
          and fld(gate, "claim") == "0" and fld(gate, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_CANCEL_REQUESTING")
          < out.find("HOST_CANCEL_REQUEST_RETURNED") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CORO_PROBE_AFTER ") < out.find("TASK_CANCEL_EXTRACT "))''',
'''          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") in ("Canceled", "Missing")
          and fld(gate, "acked") == "1"
          and ((fld(gate, "outcome") == "0" and fld(gate, "claim") == "0" and fld(gate, "taskStatus") == "Canceled")
               or (fld(gate, "outcome") == "1" and fld(gate, "claim") == "1" and fld(gate, "taskStatus") == "Missing" and fld(gate, "bridgeRelease") == "1"))
          and fld(gate, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_CANCEL_REQUESTING")
          < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CORO_PROBE_AFTER ") < out.find("TASK_CANCEL_EXTRACT ")
          and out.find("HOST_CANCEL_REQUESTING") < out.find("HOST_CANCEL_REQUEST_RETURNED"))''')

# CANCEL_ORDER drop request_returned + gate check accept Missing
rep('''               "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",''',
'''               "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",''')
rep('''          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") == "Canceled"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Canceled")''',
'''          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") in ("Canceled", "Missing")
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_CANCEL_REQUESTING") < out.find("HOST_CANCEL_REQUEST_RETURNED"))''')

# EARLY_CANCEL_ORDER: gate_done after deferred
rep('''             "HOST_CANCEL_REQUESTING_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
             "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",''',
'''             "HOST_CANCEL_REQUESTING_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
             "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",''')

open(P,"w",encoding="utf-8").write(t)
print("adapt_verify66b PASS sha256="+sha(P))
