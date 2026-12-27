#!/usr/bin/env python3
"""Derive run_step32.py from the accepted step31 runner copy in step32
(asserted textual transforms; the step31 runner itself is preserved)."""
import hashlib
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step32/run_step32.py"
t=open(DST,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new,cnt)
def repall(old,new):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new)
# --- global renames first ---
rep("fault_predicate31.py","cancel_predicate32.py")
repall("kolt_fault_native.py","kolt_cancel_native.py")
repall("faultawait","cancelawait")
repall("Step31","Step32")
repall("step31","step32")
repall("step-31","step-32")
# --- docstring ---
i=t.find('"""'); j=t.find('"""',i+3); assert i>=0 and j>i
DOC='"""Step 32 runner: actual .kolt (readValue + direct caller + obtainTask)\n-> generated LLVM IR (coroutine pre-lowering with the single\nsynchronized claim protocol + step-32 cancel branch (and the retained\nstep-31 fault branch) in the resume segment) -> legacy LLVM 14\ncoroutine lowering -> native object -> native bridge -> managed\nadapter -> real CLR Task<int> awaited from generated code, canceled\nafter the proven yield acknowledgement.\n\nEvery run gets its own log under step32/logs/ with argv/cwd/exit/stdout/\nstderr and UTC start/end. Pinned user-local LLVM 14 tools invoked by\nabsolute path with LD_LIBRARY_PATH exactly as recorded in the plan.\nCancel runs (mode=cancel) must exit 0 with RESULT=OK, the same frame\nresumed exactly once after the ack, result=-987654322 outcomeKind=3\noutcomeCode=32031 cancelFlag=1 bound to the observed terminal\nCanceled status of the same task, no result extraction, no fault\nextraction, no result=42, and the single handle release strictly\nafter the cancel extract; the fault regression (mode=fault on the\nfault-fixture host) and the after success regression (mode=after on\nthe cancel host) run on the same canonical library; fastcompleted/\nobtain controls exit 0 without the claim/cancel/fault paths; the\ncancel predicate accepts cancel traces under cancel, fault under\nfault and after under after, and rejects cross-mode traces and\ncontrols; unsupported samples exit 1 with no output file. Exit 0 iff\nevery required run behaved as above.\n"""'
t=t[:i]+DOC+t[j+3:]
# --- constants / hosts ---
rep('FAULT_HOST = BUILD + "/host-fault-out/FaultHost"',
    'FAULT_HOST = BUILD + "/host-fault-out/FaultHost"\nCANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"')
rep('FAULT_RESULT = "-987654321"',
    'FAULT_RESULT = "-987654321"\nCANCEL_RESULT = "-987654322"')
# --- step31 pins ---
rep('STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"',
    'STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"\nSTEP31 = WT + "/.pdca/issue-104-105/rv1/step31"')
rep('STEP30_PINS = {',
    '''STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
}
STEP30_PINS = {''')
rep('for label, base, pins in [("step30-pin", STEP30, STEP30_PINS),',
    'for label, base, pins in [("step31-pin", STEP31, STEP31_PINS),\n                              ("step30-pin", STEP30, STEP30_PINS),')
# --- fixtures: add cancel ---
rep('''for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),
                ("fault", "fixture-fault")]:''',
    '''for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),
                ("fault", "fixture-fault"), ("cancel", "fixture-cancel")]:''')
repall('for tag in ("completed", "pending", "fault"):', 'for tag in ("completed", "pending", "fault", "cancel"):')
rep('''resolved = {tag: inspect(FIXTURE_DLL[tag], f"metadata-inspector-{tag}.log")
            for tag in ("completed", "pending", "fault")}''',
    '''resolved = {tag: inspect(FIXTURE_DLL[tag], f"metadata-inspector-{tag}.log")
            for tag in ("completed", "pending", "fault", "cancel")}''')
# --- host-cancel build ---
rep('''if dotnet_build(STEP + "/host-fault/FaultHost.csproj",
                BUILD + "/host-fault-out", "build-host-fault.log") != 0 \\
        or not os.path.isfile(FAULT_HOST):
    failures.append("build-host-fault")''',
    '''if dotnet_build(STEP + "/host-fault/FaultHost.csproj",
                BUILD + "/host-fault-out", "build-host-fault.log") != 0 \\
        or not os.path.isfile(FAULT_HOST):
    failures.append("build-host-fault")
if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \\
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")''')
# --- cancel order function ---
rep('\ndef after_order_ok(out):',
    '''

def cancel_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancel", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def after_order_ok(out):''')
# --- canonical section wholesale ---
i=t.find("# --- canonical fault build + runs"); j=t.find('print("fault-summary.log: written")')
assert i>=0 and j>i, (i,j)
NEWBLOCK='''# --- canonical cancel build + runs ----------------------------------------------
LIB = BUILD + "/libcancelawait.so"
summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for label, seed in [("seed7-run1", "7"), ("seed7-run2", "7"),
                        ("seed0", "0"), ("seed10", "10")]:
        logname = {"seed7-run1": "run-cancel-001.log", "seed7-run2": "run-cancel-002.log",
                   "seed0": "run-cancel-seed0.log", "seed10": "run-cancel-seed10.log"}[label]
        rc, out, _ = run([CANCEL_HOST, "cancel", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancel run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 (ack proven before the cancellation request on the same task; terminal Canceled observed)")
        rl = result_line_of(out)
        ok_order = cancel_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"cancel-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \\
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \\
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \\
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out:
            failures.append(f"run-cancel-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([FAULT_HOST, "fault", LIB, seed],
                         f"run-faultreg-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"retained fault regression (fault-fixture host, same library) faultreg-{label} seed={seed} expected result={FAULT_RESULT} faultKind=2 faultCode=31031 outcomeKind=2 cancelFlag=0\\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out)
        summary.append((f"faultreg-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \\
                or "faultKind=2" not in rl or "faultCode=31031" not in rl or "origin=1" not in rl \\
                or "outcomeKind=2" not in rl or "cancelFlag=0" not in rl or "bridgeIsCanceled=1" not in rl \\
                or "CHECK_FAIL" in out or not ok_order:
            failures.append(f"run-faultreg-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "after", LIB, seed],
                         f"run-after-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"success regression (same executable/library as cancel runs) after-{label} seed={seed} expected {expected} outcomeKind=0 cancelFlag=0\\n")
        rl = result_line_of(out)
        ok_order = after_order_ok(out)
        summary.append((f"after-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \\
                or "faultKind=0" not in rl or "outcomeKind=0" not in rl or "cancelFlag=0" not in rl \\
                or "bridgeIsCanceled=1" not in rl or "origin=1" not in rl \\
                or "CHECK_FAIL" in out or not ok_order:
            failures.append(f"run-after-{label}")
    rc, out, _ = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                     "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                     extra="completed fast-path control: same canonical lib, completed fixture, no registration/claim/fault-or-cancel query\\n")
    rl = result_line_of(out)
    summary.append(("fastcompleted-seed7", rc, rl, "CORO_PROBE_BEFORE" not in out and "TASK_FAULT" not in out and "TASK_CANCEL_EXTRACT" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "bridgeRegister=0" not in rl \\
            or "claim=0" not in rl or "CORO_PROBE" in out or "CHECK_FAIL" in out \\
            or "TASK_CANCEL_EXTRACT" in out \\
            or "fastcompleted faultKind/code/queries=0/0/0/0" not in out:
        failures.append("run-fastcompleted-001")
    rc, out, _ = run([CANCEL_HOST, "obtain", LIB],
                     "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                     extra="Task-only obtain control in same module (cancel fixture), no cancel/fault-path credit\\n")
    rl = result_line_of(out)
    summary.append(("obtain", rc, rl, "CORO_PROBE_BEFORE" not in out and "TASK_FAULT" not in out and "TASK_CANCEL_EXTRACT" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "CORO_PROBE" in out or "CHECK_FAIL" in out \\
            or "TASK_CANCEL_EXTRACT" in out:
        failures.append("run-obtain-001")

with open(os.path.join(LOGS, "cancel-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical cancel + faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")
    for label, rc, rl, ok_order, ok_loop in summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\\n")
    fh.write("note: cancel order = ack (stage11) < ack deferred (stage5) < HOST_ACK_RETURN (acked=1) < loop dispatch x3 "
             "(Pending) < HOST_CANCEL_REQUESTING (WaitingForActivation, bridgeReleaseBefore=0) < "
             "HOST_CANCEL_REQUEST_RETURNED (same task terminally Canceled, cancelRet=1) < continuation "
             "(antecedentStatus=Canceled) < claim stage6 origin=1 < probe_after < TASK_CANCEL_EXTRACT "
             "(Status=Canceled -> 32031) < single handle release < stage2/3 < reprobe stage9 < destroys < token release "
             "< retired stage10 x2 < RESULT. faultreg = retained step-31 ack->fault ordering on the same library "
             "(faultKind=2, cancel query negative). after regression = same order with CompletePending and result "
             "extraction (outcomeKind=0). fastcompleted/obtain controls have no probes/fault-or-cancel queries and earn "
             "no cancel, fault or handoff credit; no migration credit is claimed for any step-32 run.\\n")
'''
t=t[:i]+NEWBLOCK+t[j:]
rep('print("fault-summary.log: written")','print("cancel-summary.log: written")')
# --- predicate receipts wholesale ---
i=t.find("# --- fault predicate receipts"); j=t.find('print("regression-fault-summary.log: written")')
assert i>=0 and j>i, (i,j)
NEWPRED='''# --- cancel predicate receipts ----------------------------------------------------
regression_summary = []
for tag, mode, logname, expect_rc in [
    ("cancel-001", "cancel", "run-cancel-001.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("cancel-on-after", "cancel", "run-after-seed7.log", 1),
    ("cancel-on-fault", "cancel", "run-faultreg-seed7.log", 1),
    ("fault-on-cancel", "fault", "run-cancel-001.log", 1),
    ("after-on-cancel", "after", "run-cancel-001.log", 1),
    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
    ("cancel-on-obtain", "cancel", "run-obtain-001.log", 1),
]:
    rc, out, _ = run(["python3", PREDICATE, mode, LOGS + "/" + logname],
                     f"regression-{tag}.log", timeout=60,
                     extra=f"predicate mode={mode} trace={logname} expected_exit={expect_rc}\\n")
    line = (out or "").strip().splitlines()[0] if (out or "").strip() else ""
    regression_summary.append((tag, mode, logname, rc, expect_rc, line))
    if rc != expect_rc:
        failures.append(f"predicate-{tag}")
with open(os.path.join(LOGS, "regression-cancel-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# cancel predicate receipts recorded_utc={now()}\\n")
    for tag, mode, logname, rc, expect_rc, line in regression_summary:
        fh.write(f"case={tag} mode={mode} trace={logname} exit={rc} expected_exit={expect_rc} {line}\\n")
    fh.write("note: cancel traces accepted (exit 0) under cancel; faultreg trace accepted under fault; after trace "
             "accepted under after; cross-mode traces and fastcompleted/obtain controls rejected (exit 1) -- the "
             "three traces print result=-987654322/outcomeKind=3, result=-987654321/faultKind=2 and result=42 "
             "respectively, so acceptance cannot be an artifact of any single value alone.\\n")
'''
t=t[:i]+NEWPRED+t[j:]
rep('print("regression-fault-summary.log: written")','print("regression-cancel-summary.log: written")')
# --- sensitivity ---
rep('sens_call_out = sens_variant("call", CALL_SRC, "fault")','sens_call_out = sens_variant("call", CALL_SRC, "cancel")')
rep('expected = "RESULT=OK " if mode == "fault" else "RESULT=OK_NO_CALL "','expected = "RESULT=OK " if mode == "cancel" else "RESULT=OK_NO_CALL "')
rep('''    if mode == "fault" and f"result={FAULT_RESULT}" not in (out or ""):
        failures.append(f"sens-run-{name}-fault-result")''',
    '''    if mode == "cancel" and f"result={CANCEL_RESULT}" not in (out or ""):
        failures.append(f"sens-run-{name}-cancel-result")''')
rep('run([FAULT_HOST, mode, WORK + "/libcancelawait.so", "7"]','run([CANCEL_HOST, mode, WORK + "/libcancelawait.so", "7"]')
rep('(same fault-fixture host binary both variants)','(same cancel-fixture host binary both variants)')
rep('''    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeRead={grab(sens_call_out, 'bridgeRead')} result={grab(sens_call_out, 'result')} "
             f"faultKind={grab(sens_call_out, 'faultKind')} faultCode={grab(sens_call_out, 'faultCode')}\\n")''',
    '''    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeRead={grab(sens_call_out, 'bridgeRead')} result={grab(sens_call_out, 'result')} "
             f"outcomeKind={grab(sens_call_out, 'outcomeKind')} outcomeCode={grab(sens_call_out, 'outcomeCode')} "
             f"cancelFlag={grab(sens_call_out, 'cancelFlag')}\\n")''')
rep('''    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libcancelawait.so; host <mode> <work>/libcancelawait.so 7 (same cancel-fixture host binary both variants). "''',
    '''    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libcancelawait.so; host <mode> <work>/libcancelawait.so 7 (same cancel-fixture host binary both variants). "''')
# --- artifact manifest ---
rep('("fixture_fault_dll", FIXTURE_DLL["fault"]),','("fixture_fault_dll", FIXTURE_DLL["fault"]), ("fixture_cancel_dll", FIXTURE_DLL["cancel"]),')
rep('"host-completed-out", "host-fault-out", "inspector-out")','"host-completed-out", "host-fault-out", "host-cancel-out", "inspector-out")')
open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
print("remaining step31 refs:", t.count("step31"), "fault_predicate31:", t.count("fault_predicate31"))
