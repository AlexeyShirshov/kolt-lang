#!/usr/bin/env python3
"""Derive run_step34.py from the pristine accepted step33 runner."""
import os, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/issue-104-105/rv1/step33/run_step33.py"
DST=WT+"/.pdca/issue-104-105/rv1/step34/run_step34.py"
t=open(SRC,encoding="utf-8").read()
def must(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n>=cnt,(n,old[:200])
    t=t.replace(old,new) if cnt<0 else t.replace(old,new,cnt)
def must_all(old,new,expected):
    global t
    n=t.count(old)
    assert n==expected,(n,expected,old[:200])
    t=t.replace(old,new)
def slice_replace(start,end,new,incl_end=True):
    global t
    i=t.find(start); assert i>=0,start[:120]
    j=t.find(end,i); assert j>=0,end[:120]
    if incl_end: j+=len(end)
    t=t[:i]+new+t[j:]

# 1. global renames (order matters for summary names)
must_all("regression-race-summary.log","regression-late-summary.log",t.count("regression-race-summary.log"))
must_all("race-summary.log","late-summary.log",t.count("race-summary.log"))
must_all("step33","step34",t.count("step33"))
must_all("Step33","Step34",t.count("Step33"))
must("kolt_race_native.py","kolt_late_native.py",-1)
must("race_predicate33.py","late_predicate34.py",-1)
must_all("libraceawait.so","liblateawait.so",t.count("libraceawait.so"))
must("raceawait-capability.json","lateawait-capability.json",-1)
must("race_predicate33 receipts","late_predicate34 receipts",-1)

# 2. docstring
slice_replace('"""Step 33 runner:','"""\nimport datetime','''"""Step 34 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (accepted step-32/33 compiler segment byte-identical:
synchronized claim protocol + cancel/fault/success branches; the
generated @kolt_resume_token trampoline already refuses retired tokens
before any dereference) -> legacy LLVM 14 coroutine lowering -> native
object -> native bridge -> managed adapter -> real CLR Task<int>
awaited from generated code, with the step-34 late-callback lifecycle.

Late runs (fixture-cancel, mode=late on the CancelHost executable, same
canonical library): after HOST_ACK_RETURN (acked=1) and three pending
loop dispatches, loop-owner A performs teardown while the SAME task is
still WaitingForActivation -- destroys the suspended child and parent
frames exactly once, releases the opaque token (bridge retired
registry snapshot separated from the freed token), releases the adapter
handle exactly once -- and ONLY THEN completes the same Task
(CompletePending(35)). The earlier registered continuation is actually
invoked on a CLR pool thread, passes the same token to the trampoline,
and is refused (stage 10, INT_MIN) before any access to destroyed
frame/state: no claim/resume, no extraction, no second outcome, no
repeat destroy (checked independently by late_predicate34.py).
Sequential cancel/fault/after/race regressions on the same library and
fastcompleted/obtain controls are preserved without late credit.
Unsupported samples exit 1 with no output file. Exit 0 iff every
required run behaved as above. Every run gets its own log under
step34/logs/ with argv/cwd/exit/stdout/stderr and UTC start/end; pinned
user-local LLVM 14 by absolute path with the recorded LD_LIBRARY_PATH.
"""
import datetime''')

# 3. constants: STEP33 root + pins
must('STEP32 = WT + "/.pdca/issue-104-105/rv1/step32"',
     'STEP33 = WT + "/.pdca/issue-104-105/rv1/step33"\nSTEP32 = WT + "/.pdca/issue-104-105/rv1/step32"',1)
must("STEP32_PINS = {",
     '''STEP33_PINS = {
    "compiler/kolt_race_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step33.md": "ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873",
    "fixture-race/Reader.cs": "ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
}
STEP32_PINS = {''',1)
must('for label, base, pins in [("step32-pin", STEP32, STEP32_PINS),',
     'for label, base, pins in [("step33-pin", STEP33, STEP33_PINS),\n                              ("step32-pin", STEP32, STEP32_PINS),',1)

# 4. late order helper before canonical build section
must("# --- canonical cancel build + runs ----------------------------------------------",
'''def late_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=late", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_LATE_TEARDOWN_BEGIN", "HOST_LATE_DESTROY_CHILD", "HOST_LATE_DESTROY_PARENT",
        "HOST_LATE_TOKEN_RELEASE", "HOST_LATE_HANDLE_RELEASE", "HOST_LATE_TEARDOWN_COMPLETE",
        "HOST_LATE_COMPLETING_GATE", "CLR_CONTINUATION_ENTER", "CLR_CONTINUATION_IDENTITY",
        "RESUME_TRACE stage=10 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
        "HOST_LATE_OUTCOME_WAIT", "HOST_LATE_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------''',1)

# 5. late runs first in canonical else block
must('''else:
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "cancel", LIB, seed],''',
'''else:
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],
                         f"run-late-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"late-callback run {label} seed={seed} mode=late expected result=none_retired trampolineResult=-2147483648 claim=0 destroys=2 (teardown destroys/releases while the same Task is still pending, only then the same Task completes and actually invokes the earlier continuation; stage10 refusal bound by late_predicate34.py receipts)")
        rl = result_line_of(out)
        ok_order = late_order_ok(out)
        summary.append((f"late-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=none_retired" not in rl \\
                or "trampolineResult=-2147483648" not in rl or "mode=late" not in rl or "claim=0" not in rl \\
                or "resume_count=0" not in rl or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \\
                or "handleRelease=1/0" not in rl or "retiredClaim=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeRelease=0" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "bridgeIsCanceled=0" not in rl or "sameTaskObject=True" not in rl \\
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \\
                or out.count("RESUME_TRACE stage=10 ") != 1 or out.count("RESUME_TRACE stage=6") != 0 \\
                or out.count("CORO_PROBE_AFTER ") != 0 or out.count("TASK_RESULT_EXTRACT") != 0 \\
                or out.count("TASK_FAULT_EXTRACT") != 0 or out.count("TASK_CANCEL_EXTRACT") != 0 \\
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CLR_CONTINUATION_RETIRED") != 1 \\
                or out.count("HOST_LATE_DESTROY_CHILD") != 1 or out.count("HOST_LATE_DESTROY_PARENT") != 1 \\
                or "HOST_TRAMPOLINE_REPROBE" in out or "HOST_RETIRED_PROBE" in out \\
                or "antecedentStatus=RanToCompletion" not in out:
            failures.append(f"run-late-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "cancel", LIB, seed],''',1)

# 6. canonical summary header + note
must('fh.write(f"# canonical cancel + faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")',
     'fh.write(f"# canonical late + cancel/faultreg/after/race-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")',1)
slice_replace('fh.write("note: sequential cancel regression',
              'no migration credit is claimed for any step-33 run.\\n")',
'''fh.write("note: late runs (mode=late, CancelHost) = accepted pending ordering (single is_completed completed=False, registration, probe_before, genuine suspension, ack stage11/stage5 -> HOST_ACK_RETURN acked=1 claim=0, 3 loop dispatches Pending claim=0) "
             "< HOST_LATE_TEARDOWN_BEGIN (WaitingForActivation, acked=1, outcome=0, claim=0, resumeCount=0, bridgeReleaseBefore=0) "
             "< HOST_LATE_DESTROY_CHILD/HOST_LATE_DESTROY_PARENT (destroyCountAfter=1/2, still WaitingForActivation, continuationEnter=0) "
             "< token release (bridge TOKEN_RELEASE ret=1, retiredClaim snapshot 0 separated in bridge registry) < handle release (liveRoots=0 releaseCount=1, fixture task still WaitingForActivation) "
             "< HOST_LATE_TEARDOWN_COMPLETE < HOST_LATE_COMPLETING_GATE < same-Task CompletePending TrySetResult "
             "< actual CLR_CONTINUATION_ENTER (same handle/taskId/token, antecedentStatus=RanToCompletion, antecedent identity = teardown snapshot Task object) "
             "< RESUME_TRACE stage10 entry=resume_token (retired refusal before any token/frame dereference) < CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483648 < CLR_CONTINUATION_RETIRED "
             "< HOST_LATE_OUTCOME_WAIT signaled=True < second token/handle release attempts ret=0 < HOST_LATE_OBSERVED (retiredClaim 0 before/after, destroys=2) < RESULT mode=late result=none_retired claim=0. "
             "No stage1/6/9, no probe_after, no result/fault/cancel extraction and no generated bridge release occur in late traces; HOST_LATE_GATE_COMPLETED may print before or after the pool continuation enter (completion call causally precedes entry; the request/teardown-before-entry indices are the credited ordering). "
             "sequential cancel = retained step-32 ack->cancel (no late credit); race-success/race-cancel = retained step-33 overlapping attempts on fixture-race (no late credit); faultreg = retained step-31 ack->fault; after = sequential CompletePending success on CancelHost (live operations keep the direct CLR->native path); "
             "fastcompleted/obtain controls have no probes/fault-or-cancel queries and earn no late credit; no migration credit is claimed for any step-34 run.\\n")''')

# 7. predicate receipts list (7 accept / 8 reject)
slice_replace("for tag, mode, logname, expect_rc in [", "]:",
'''for tag, mode, logname, expect_rc in [
    ("late-seed7", "late", "run-late-seed7.log", 0),
    ("late-seed0", "late", "run-late-seed0.log", 0),
    ("cancel-seed7", "cancel", "run-cancel-seed7.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("race-success-seed7", "race-success", "run-race-success-seed7.log", 0),
    ("race-cancel-seed7", "race-cancel", "run-race-cancel-seed7.log", 0),
    ("late-on-after", "late", "run-after-seed7.log", 1),
    ("late-on-cancel", "late", "run-cancel-seed7.log", 1),
    ("late-on-race-success", "late", "run-race-success-seed7.log", 1),
    ("after-on-late", "after", "run-late-seed7.log", 1),
    ("cancel-on-late", "cancel", "run-late-seed7.log", 1),
    ("fault-on-late", "fault", "run-late-seed7.log", 1),
    ("race-success-on-late", "race-success", "run-late-seed7.log", 1),
    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
]:''')
slice_replace('fh.write("note: race traces accepted',
              'so acceptance cannot be an artifact of a single outcome value or of a sequential second call.\\n")',
'''fh.write("note: late traces accepted (exit 0) under mode=late only, requiring teardown-before-completion indices, exactly one actual CLR_CONTINUATION_ENTER bound to the same handle/taskId/token and antecedent Task object, exactly one stage10 resume_token retired trace, zero stage1/6/9/probe_after/extractions and zero manual reprobe markers; "
             "sequential cancel/fault/after and race-success/race-cancel traces accepted only under their own modes; cross-mode traces (late on live traces, live modes on the late trace) and the fastcompleted control rejected (exit 1) -- late acceptance therefore cannot be an artifact of a single outcome value, of a manual trampoline probe, or of the mere absence of a callback.\\n")''')

# Instrumentation-order fix (preserved dev failure runner2): gate-done
# stdout prints on A race pool ENTER prints; causal order is the
# request print before the terminal call. Done markers stay field-checked
# by predicate/verifier, removed only from strict order lists.
must('"HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",',
     '"HOST_FAULTING_GATE", "CLR_CONTINUATION_ENTER",',1)
must('"HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",',
     '"HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",',1)
must('"HOST_COMPLETING_GATE", "HOST_GATE_COMPLETED", "CLR_CONTINUATION_ENTER",',
     '"HOST_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",',1)

open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
