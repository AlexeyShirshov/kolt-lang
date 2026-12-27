#!/usr/bin/env python3
import sys
path = sys.argv[1]
marks = ["SUPERVISOR_START mode=after", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
         "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
         "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
         "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
         "HOST_YIELD_ACK", "RESUME_TRACE stage=11", "RESUME_TRACE stage=5",
         "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
         "HOST_COMPLETING_GATE", "HOST_GATE_COMPLETED", "CLR_CONTINUATION_ENTER",
         "RESUME_TRACE stage=1", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
         "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
         "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE",
         "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
text = open(path, encoding="utf-8", errors="replace").read()
idx = [text.find(m) for m in marks]
for m, i in zip(marks, idx):
    print(i, m)
print("ordered:", all(i >= 0 for i in idx) and idx == sorted(idx))
