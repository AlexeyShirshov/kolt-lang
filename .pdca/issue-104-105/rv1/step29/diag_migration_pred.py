#!/usr/bin/env python3
import re
txt = open("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step29/logs/run-migration-001.log", encoding="utf-8").read()
m = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", txt, re.S)
out = m.group(1)
def fld(line, key):
    mm = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return mm.group(1) if mm else None
marks = ["SUPERVISOR_START", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
         "HOST_CALLING_GENERATED", "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN",
         "CORO_PROBE_BEFORE_OBSERVED", "HOST_YIELD_OBSERVED", "HOST_YIELD_ACK",
         "LOOP_DISPATCH_EXECUTED item=1", "LOOP_PROGRESS iter=1", "LOOP_DISPATCH_EXECUTED item=2",
         "LOOP_PROGRESS iter=2", "LOOP_DISPATCH_EXECUTED item=3", "LOOP_PROGRESS iter=3",
         "HOST_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
         "THREAD_A_ALIVE_AT_CONTINUATION_ENTER",
         "RESUME_TRACE stage=1", "CORO_PROBE_AFTER token=", "RESUME_TRACE stage=2",
         "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED", "CORO_PROBE_AFTER_OBSERVED",
         "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
         "HOST_DESTROY_CHILD", "HOST_TOKEN_RELEASE", "RESULT=", "SUPERVISOR_JOINED"]
idx = [out.find(x) for x in marks]
for x, i in zip(marks, idx):
    print(i, x)
lines = out.splitlines()
b = [ln for ln in lines if ln.startswith("CORO_PROBE_BEFORE ")][0]
a = [ln for ln in lines if ln.startswith("CORO_PROBE_AFTER ")][0]
ae = next(ln for ln in lines if ln.startswith("THREAD_A_ENTER"))
ct = next(ln for ln in lines if ln.startswith("CLR_CONTINUATION_ENTER"))
rl = next(ln for ln in lines if ln.startswith("RESULT="))
print("b token", fld(b,"token"), "a token", fld(a,"token"))
print("b child", fld(b,"childframe"), "a child", fld(a,"childframe"))
print("b seq", fld(b,"seq"), "a seq", fld(a,"seq"))
print("b tid", fld(b,"tid"), "ae osTid", fld(ae,"osTid"), "b a_tid", fld(b,"a_tid"), "a a_tid", fld(a,"a_tid"))
print("a tid", fld(a,"tid"), "distinct", fld(a,"distinct"), "alive", fld(a,"a_alive"), "cont osTid", fld(ct,"osTid"))
print("rl before", fld(rl,"beforeTid"), "after", fld(rl,"afterTid"), "aTid", fld(rl,"aTid"))
