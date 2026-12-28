#!/usr/bin/env python3
"""Adapt run_step67.py (copy of step66 runner) to step67: credited
cancelinline runs on the new cancelinline host/fixture, cancelbefore
kept as regression, step66 pins, cancelinline predicate receipts,
sensitivity on the cancelinline host (same binary both variants)."""
import hashlib, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step67/run_step67.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="eaadfb3d0193df46f23e18b7c14366830f4521c5ff59e3bc587dc25f05935464", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep('"""Step 66 runner (cancelbefore credited; step32 cancel protocol byte-identical):',
    '"""Step 67 runner (cancelinline credited; step32 cancel protocol byte-identical):')
rep("before the yield acknowledgement (cancelbefore), with ack-first regressions retained.",
    "inside the still-unreturned registration call (cancelinline), with before/ack-first regressions retained.")
t=t.replace("/rv1/step66", "/rv1/step67")
t=t.replace("plan-step66-boundary.md", "plan-step67-boundary.md")
rep('PREDICATE = STEP + "/earlycancel_predicate66.py"',
    'PREDICATE = STEP + "/inlinecancel_predicate67.py"')
rep('CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"',
    'CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"\nCANCELINLINE_HOST = BUILD + "/host-cancelinline-out/CancelInlineHost"')
# add the STEP66 path variable after the STEP65 line (step65 path is untouched by the global replace):
assert t.count('STEP65 = WT + "/.pdca/issue-104-105/rv1/step65"') == 1
t=t.replace('STEP65 = WT + "/.pdca/issue-104-105/rv1/step65"',
            'STEP65 = WT + "/.pdca/issue-104-105/rv1/step65"\nSTEP66 = WT + "/.pdca/issue-104-105/rv1/step66"', 1)
# STEP66 pins inserted before STEP30_PINS
rep("STEP30_PINS = {",
    """STEP66_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step66.md": "81ad68263913728bd32a5686a122ee136231d9b5f0d4622ed29a0532dbe12d2a",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "earlycancel_predicate66.py": "3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49",
    "run_step66.py": "eaadfb3d0193df46f23e18b7c14366830f4521c5ff59e3bc587dc25f05935464",
    "verify_step66.py": "fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262",
}
STEP30_PINS = {""")
rep('("step65-pin", STEP65, STEP65_PINS)]:',
    '("step65-pin", STEP65, STEP65_PINS),\n                               ("step66-pin", STEP66, STEP66_PINS)]:')
# fixtures: add cancelinline
rep('for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),\n                ("fault", "fixture-fault"), ("cancel", "fixture-cancel")]:',
    'for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),\n                ("fault", "fixture-fault"), ("cancel", "fixture-cancel"), ("cancelinline", "fixture-cancelinline")]:')
t=t.replace('for tag in ("completed", "pending", "fault", "cancel")',
            'for tag in ("completed", "pending", "fault", "cancel", "cancelinline")')
t=t.replace('for tag in ("completed", "pending", "fault", "cancel")',
            'for tag in ("completed", "pending", "fault", "cancel", "cancelinline")')
# (dict comprehension + compare loops already covered by the tuple replaces above)
rep('''    all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)
                 for t in ("completed", "pending", "fault"))''',
    '''    all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)
                 for t in ("completed", "pending", "fault", "cancel", "cancelinline"))''')
# inspector rename
t=t.replace("Step66Inspector", "Step67Inspector")
# cancelinline host build after cancel host build
rep("""if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \\
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")""",
    """if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \\
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")
if dotnet_build(STEP + "/host-cancelinline/CancelInlineHost.csproj",
                BUILD + "/host-cancelinline-out", "build-host-cancelinline.log") != 0 \\
        or not os.path.isfile(CANCELINLINE_HOST):
    failures.append("build-host-cancelinline")""")
# cancelinline order function before canonical build section
rep("# --- canonical cancel build + runs ----------------------------------------------",
    '''def cancelinline_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancelinline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
        "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
        "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_DEFERRED_OBSERVED_INLINE",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
        "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------''')
# credited cancelinline loop before cancelbefore loop
rep('''    for label, seed, logname in [("seed7-run1", "7", "run-cancelbefore-001.log"),''',
    '''    for label, seed, logname in [("seed7-run1", "7", "run-cancelinline-001.log"),
                                 ("seed7-run2", "7", "run-cancelinline-002.log"),
                                 ("seed0", "0", "run-cancelinline-seed0.log")]:
        rc, out, _ = run([CANCELINLINE_HOST, "cancelinline", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancelinline run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelCode=32031 origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647 ack_result={CANCEL_RESULT} (pending at await-path selection -> same Task Canceled inside the still-unreturned registration call on thread A -> ExecuteSynchronously continuation nested inline on A calls native trampoline stage1/stage4 deferred before CONTINUATION_REGISTERED/BRIDGE_EXIT registration, no resume/extraction/release -> probe_before -> genuine suspend/ramp return taskState=Completed outcome=1 acked=0 -> HOST_DEFERRED_OBSERVED_INLINE -> ack stage11/stage6 origin=2 -> same frame resumes on A -> cancellation extracted on A exactly once -> native canceled)\\n")
        rl = result_line_of(out)
        ok_order = cancelinline_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"cancelinline-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        m_bt = re.search(r"\\bbeforeTid=(\\d+)", rl)
        m_at = re.search(r"\\bafterTid=(\\d+)", rl)
        m_cx = re.search(r"\\bcancelExtractOsTid=(\\d+)", rl)
        m_cont = re.search(r"CLR_CONTINUATION_ENTER[^\\n]*\\bosTid=(\\d+)", out)
        tids_ok = bool(m_bt and m_at and m_cx and m_cont and m_at.group(1) == m_bt.group(1) == m_cx.group(1) == m_cont.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \\
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \\
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=2" not in rl \\
                or "inlineCancel=1" not in rl or "inlineAlready=1" not in rl or "inlineGateRet=1" not in rl \\
                or "earlyCancel=0" not in rl or "deferredBeforeAck=0" not in rl \\
                or "continuationResult=-2147483647" not in rl or f"ack_result={CANCEL_RESULT}" not in rl \\
                or "loopDispatched=0" not in rl \\
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "aAliveAtAfter=1" not in rl or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \\
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0 \\
                or out.count("REGISTER_INLINE_GATE_BEFORE") != 1 or out.count("REGISTER_INLINE_GATE_DONE") != 1 \\
                or "taskCompletedBeforeGate=False" not in out or "taskStatusBeforeGate=WaitingForActivation" not in out \\
                or "gateRet=1" not in out or "taskStatusAfterGate=Canceled" not in out \\
                or "HOST_CANCEL_REQUESTING_BEFORE_ACK" in out or "HOST_CANCEL_GATE_DONE_BEFORE_ACK" in out \\
                or "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in out \\
                or "CHECK_PASS inline continuation osTid=" not in out:
            failures.append(f"run-cancelinline-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-cancelbefore-001.log"),''')
# summary filenames + header
t=t.replace("earlycancel-summary.log", "inlinecancel-summary.log")
t=t.replace("regression-earlycancel-summary.log", "regression-inlinecancel-summary.log")
rep('    fh.write(f"# canonical cancelbefore (credited) + cancelmig/cancel/faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")',
    '    fh.write(f"# canonical cancelinline (credited) + cancelbefore/cancelmig/cancel/faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")')
# replace the long summary note block via regex
pat = re.compile(r'    fh\.write\("note: cancelbefore order \(credited, step 66\) =.*?no before/inline migration \(resume on the ack thread A\)\.\\n"\)\n', re.S)
assert pat.search(t), "summary note not found"
newnote = '''    fh.write("note: cancelinline order (credited, step 67) = TASK_QUERY_COMPLETED completed=False status=WaitingForActivation "
             "< BRIDGE_ENTER op=register_continuation < REGISTER_INLINE_GATE_BEFORE (taskCompletedBeforeGate=False) "
             "< same Task gate-cancelled (REGISTER_INLINE_GATE_DONE gateRet=1 taskStatusAfterGate=Canceled, thread A) "
             "< CLR_CONTINUATION_ENTER on A antecedentStatus=Canceled (same handle/taskId/token) < stage1/stage4 deferred "
             "(outcome=1 acked=0 claim=0 resume_count=0, trampoline DEFERRED, no extraction/release) "
             "< CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1 < BRIDGE_EXIT op=register_continuation "
             "< CORO_PROBE_BEFORE on A (same frame/token) < genuine suspend/ramp return "
             "HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 < HOST_DEFERRED_OBSERVED_INLINE "
             "(inlineAlready=True, zero extraction) < HOST_YIELD_ACK stage11/stage6 origin=2 (single synchronized claim) "
             "< CORO_PROBE_AFTER on A same frame < TASK_CANCEL_EXTRACT on A (32031, exactly once) < single handle release "
             "< stage2/3 < HOST_ACK_RETURN ack_result=-987654322 < reprobe stage9 < destroys < token release "
             "< retired stage10 x2 < RESULT (inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=DEFERRED). "
             "cancelbefore regression (step 66) = ramp return Pending/0/0 then HOST_CANCEL_REQUESTING_BEFORE_ACK, continuation on pool B "
             "stage4 deferred, ack origin=2 resumes on A (earlyCancel=1 deferredBeforeAck=1); cancelmig/cancel ack-first regressions "
             "(steps 65/32) and faultreg/after run on the same library without inline credit; fastcompleted/obtain controls earn no credit. "
             "Inline TID proves registration ordering on thread A, not coroutine transfer/migration.\\n")
'''
t=pat.sub(lambda m: newnote, t, count=1)
# predicate receipts: add cancelinline cases at head of list
rep('''for tag, mode, logname, expect_rc in [
    ("cancelbefore-001", "cancelbefore", "run-cancelbefore-001.log", 0),''',
    '''for tag, mode, logname, expect_rc in [
    ("cancelinline-001", "cancelinline", "run-cancelinline-001.log", 0),
    ("cancelinline-seed0", "cancelinline", "run-cancelinline-seed0.log", 0),
    ("cancelinline-on-cancelbefore", "cancelinline", "run-cancelbefore-001.log", 1),
    ("cancelinline-on-cancel", "cancelinline", "run-cancel-001.log", 1),
    ("cancelinline-on-cancelmig", "cancelinline", "run-cancelmig-001.log", 1),
    ("cancelinline-on-after", "cancelinline", "run-after-seed7.log", 1),
    ("cancelinline-on-fastcompleted", "cancelinline", "run-fastcompleted-001.log", 1),
    ("cancelinline-on-obtain", "cancelinline", "run-obtain-001.log", 1),
    ("cancelbefore-on-cancelinline", "cancelbefore", "run-cancelinline-001.log", 1),
    ("cancel-on-cancelinline", "cancel", "run-cancelinline-001.log", 1),
    ("cancelmig-on-cancelinline", "cancelmig", "run-cancelinline-001.log", 1),
    ("fault-on-cancelinline", "fault", "run-cancelinline-001.log", 1),
    ("after-on-cancelinline", "after", "run-cancelinline-001.log", 1),
    ("cancelbefore-001", "cancelbefore", "run-cancelbefore-001.log", 0),''')
# predicate summary note via regex
pat2 = re.compile(r'    fh\.write\("note: cancelbefore traces accepted.*?single value alone\.\\n"\)\n', re.S)
assert pat2.search(t), "predicate note not found"
newnote2 = '''    fh.write("note: cancelinline traces accepted (exit 0) only under cancelinline (inline gate inside the unreturned registration, "
             "continuation nested on thread A before CONTINUATION_REGISTERED, stage4 deferred, origin=2, inlineCancel/inlineAlready binding); "
             "cancelbefore traces accepted only under cancelbefore (stage4 after ramp return + origin=2 + earlyCancel); "
             "cancelmig only under cancelmig; cancel only under cancel; fault only under fault; after only under after; "
             "all cross-mode traces (incl. inline rejecting before/ack-first traces and vice versa) and fastcompleted/obtain controls "
             "rejected (exit 1) -- the traces print result=-987654322/outcomeKind=3 (cancel family), result=-987654321/faultKind=2 and "
             "result=42 respectively, so acceptance cannot be an artifact of any single value alone.\\n")
'''
t=pat2.sub(lambda m: newnote2, t, count=1)
# sensitivity: same cancelinline host binary both variants, call in cancelinline mode
rep('''    rc, out, _ = run([CANCEL_HOST, mode, WORK + "/libcancelawait.so", "7"],''',
    '''    rc, out, _ = run([CANCELINLINE_HOST, mode, WORK + "/libcancelawait.so", "7"],''')
rep('    expected = "RESULT=OK " if mode in ("cancel", "cancelmig", "cancelbefore") else "RESULT=OK_NO_CALL "',
    '    expected = "RESULT=OK " if mode in ("cancel", "cancelmig", "cancelbefore", "cancelinline") else "RESULT=OK_NO_CALL "')
rep('    if mode in ("cancel", "cancelmig", "cancelbefore") and f"result={CANCEL_RESULT}" not in (out or ""):',
    '    if mode in ("cancel", "cancelmig", "cancelbefore", "cancelinline") and f"result={CANCEL_RESULT}" not in (out or ""):')
rep('sens_call_out = sens_variant("call", CALL_SRC, "cancelbefore")',
    'sens_call_out = sens_variant("call", CALL_SRC, "cancelinline")')
rep('host <mode> <work>/libcancelawait.so 7 (same cancel-fixture host binary both variants)',
    'host <mode> <work>/libcancelawait.so 7 (same cancelinline host binary both variants)')
rep("""              f"cancelFlag={grab(sens_call_out, 'cancelFlag')} cancelMig={grab(sens_call_out, 'cancelMig')} cancelExtractOsTid={grab(sens_call_out, 'cancelExtractOsTid')} earlyCancel={grab(sens_call_out, 'earlyCancel')} deferredBeforeAck={grab(sens_call_out, 'deferredBeforeAck')}\\n")""",
    """              f"cancelFlag={grab(sens_call_out, 'cancelFlag')} cancelMig={grab(sens_call_out, 'cancelMig')} cancelExtractOsTid={grab(sens_call_out, 'cancelExtractOsTid')} earlyCancel={grab(sens_call_out, 'earlyCancel')} deferredBeforeAck={grab(sens_call_out, 'deferredBeforeAck')} inlineCancel={grab(sens_call_out, 'inlineCancel')} inlineAlready={grab(sens_call_out, 'inlineAlready')} inlineGateRet={grab(sens_call_out, 'inlineGateRet')}\\n")""")
# artifact manifest: cancelinline dll + skip dirs
rep('''                     ("fixture_fault_dll", FIXTURE_DLL["fault"]), ("fixture_cancel_dll", FIXTURE_DLL["cancel"]),''',
    '''                     ("fixture_fault_dll", FIXTURE_DLL["fault"]), ("fixture_cancel_dll", FIXTURE_DLL["cancel"]),
                     ("fixture_cancelinline_dll", FIXTURE_DLL["cancelinline"]),''')
rep('''    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-fault-out",
                 "host-completed-out", "host-fault-out", "host-cancel-out", "inspector-out")''',
    '''    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-fault-out",
                 "fixture-cancel-out", "fixture-cancelinline-out",
                 "host-completed-out", "host-fault-out", "host-cancel-out", "host-cancelinline-out", "inspector-out")''')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"runner adapted sha256={sha(P)}")
assert "cancelinline" in t and "CANCELINLINE_HOST" in t
print("adapt_runner67 PASS")
