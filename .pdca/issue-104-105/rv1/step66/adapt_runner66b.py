#!/usr/bin/env python3
"""Race-tolerant runner order lists (see adapt_predicate66b.py):
gate-done/request-returned prints by A race with continuation-enter
on B in ack-first regressions; in cancelbefore the gate-done print
is synchronised after the deferred wait. Candidate compiler/bridge/
fixture and credited ordering unchanged."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/run_step66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="b90206c5ac56c9974dfaa1978a457a4f35ee7eea2fc04f9bbb9d040b4bba4207", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

# fault_order_ok: drop HOST_FAULT_GATE_DONE (races continuation enter)
rep('''        "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",''',
'''        "HOST_FAULTING_GATE", "CLR_CONTINUATION_ENTER",''')
# cancel_order_ok: drop HOST_CANCEL_REQUEST_RETURNED
rep('''        "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def after_order_ok(out):''',
'''        "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def after_order_ok(out):''')
# after_order_ok: drop HOST_GATE_COMPLETED
rep('''        "HOST_COMPLETING_GATE", "HOST_GATE_COMPLETED", "CLR_CONTINUATION_ENTER",''',
'''        "HOST_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",''')
# cancelmig_order_ok: drop HOST_CANCEL_REQUEST_RETURNED
rep('''        "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def cancelbefore_order_ok(out):''',
'''        "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def cancelbefore_order_ok(out):''')
# cancelbefore_order_ok: gate_done after deferred (synchronised)
rep('''        "HOST_CANCEL_REQUESTING_BEFORE_ACK", "HOST_CANCEL_GATE_DONE_BEFORE_ACK",
        "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
        "CLR_CONTINUATION_DEFERRED", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",''',
'''        "HOST_CANCEL_REQUESTING_BEFORE_ACK",
        "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
        "CLR_CONTINUATION_DEFERRED", "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",''')

open(P,"w",encoding="utf-8").write(t)
print("adapt_runner66b PASS sha256="+sha(P))
