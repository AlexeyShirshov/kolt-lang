#!/usr/bin/env python3
"""Adapt step65 runner (pristine copy in run_step66.py) to step 66:
step66 paths/predicate, credited cancelbefore runs first (mirror of
step62 faultbefore), step65 pins added, sensitivity call in
cancelbefore mode. cancelmig/cancel/faultreg/after regressions and
fastcompleted/obtain controls on the same library are preserved."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step66/run_step66.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="f74496bade22323acd4110d21de1fe56b1d6c64acec52d98d4b4b02c0530abdb", sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)

rep('STEP = WT + "/.pdca/issue-104-105/rv1/step65"',
    'STEP = WT + "/.pdca/issue-104-105/rv1/step66"')
rep('PREDICATE = STEP + "/cancelmig_predicate65.py"',
    'PREDICATE = STEP + "/earlycancel_predicate66.py"')
rep('STEP64 = WT + "/.pdca/issue-104-105/rv1/step64"',
    'STEP64 = WT + "/.pdca/issue-104-105/rv1/step64"\nSTEP65 = WT + "/.pdca/issue-104-105/rv1/step65"')
rep('''STEP30_PINS = {''',
'''STEP65_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step65.md": "63c408641f868742e42297e0a3382002b21b168ce18b68edabf9bd7690b44155",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "cancelmig_predicate65.py": "82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b",
    "run_step65.py": "f74496bade22323acd4110d21de1fe56b1d6c64acec52d98d4b4b02c0530abdb",
    "verify_step65.py": "1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84",
}
STEP30_PINS = {''')
rep('''                               ("step32-pin", STEP32, STEP32_PINS),
                               ("step64-pin", STEP64, STEP64_PINS)]:''',
'''                               ("step32-pin", STEP32, STEP32_PINS),
                               ("step64-pin", STEP64, STEP64_PINS),
                               ("step65-pin", STEP65, STEP65_PINS)]:''')
rep('plan-step65-boundary.md', 'plan-step66-boundary.md', cnt=2)
rep('if dotnet_build(STEP + "/inspector/Step65Inspector.csproj",',
    'if dotnet_build(STEP + "/inspector/Step66Inspector.csproj",')
rep('INSPECTOR_EXE = BUILD + "/inspector-out/Step65Inspector"',
    'INSPECTOR_EXE = BUILD + "/inspector-out/Step66Inspector"')

# cancelbefore order function after cancelmig_order_ok
rep('''# --- canonical cancel build + runs ----------------------------------------------''',
'''def cancelbefore_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancelbefore", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_CANCEL_REQUESTING_BEFORE_ACK", "HOST_CANCEL_GATE_DONE_BEFORE_ACK",
        "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
        "CLR_CONTINUATION_DEFERRED", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------''')

# credited cancelbefore runs before cancelmig runs
rep('''    for label, seed, logname in [("seed7-run1", "7", "run-cancelmig-001.log"),''',
'''    for label, seed, logname in [("seed7-run1", "7", "run-cancelbefore-001.log"),
                                 ("seed7-run2", "7", "run-cancelbefore-002.log"),
                                 ("seed0", "0", "run-cancelbefore-seed0.log")]:
        rc, out, _ = run([CANCEL_HOST, "cancelbefore", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancelbefore run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelCode=32031 origin=2 earlyCancel=1 deferredBeforeAck=1 continuationResult=-2147483647 ack_result={CANCEL_RESULT} (ramp return -> same Task Canceled BEFORE ack -> continuation stage1/stage4 deferred, no resume/extraction/release -> ack stage11/stage6 origin=2 -> same frame resumes on A -> cancellation extracted on A exactly once -> native canceled)\\n")
        rl = result_line_of(out)
        ok_order = cancelbefore_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"cancelbefore-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        m_bt = re.search(r"\\bbeforeTid=(\\d+)", rl)
        m_at = re.search(r"\\bafterTid=(\\d+)", rl)
        m_cx = re.search(r"\\bcancelExtractOsTid=(\\d+)", rl)
        tids_ok = bool(m_bt and m_at and m_cx and m_at.group(1) == m_bt.group(1) == m_cx.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \\
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \\
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=2" not in rl \\
                or "earlyCancel=1" not in rl or "deferredBeforeAck=1" not in rl \\
                or "continuationResult=-2147483647" not in rl or f"ack_result={CANCEL_RESULT}" not in rl \\
                or "loopDispatched=0" not in rl \\
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \\
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \\
                or "aAliveAtAfter=1" not in rl or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \\
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \\
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \\
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0:
            failures.append(f"run-cancelbefore-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-cancelmig-001.log"),''')

# summary log name + notes
rep('with open(os.path.join(LOGS, "cancelmig-summary.log"), "w", encoding="utf-8") as fh:',
    'with open(os.path.join(LOGS, "earlycancel-summary.log"), "w", encoding="utf-8") as fh:')
rep('fh.write(f"# canonical cancelmig (credited) + cancel/faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")',
    'fh.write(f"# canonical cancelbefore (credited) + cancelmig/cancel/faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")')
rep('''    fh.write("note: cancelmig order =''',
'''    fh.write("note: cancelbefore order (credited, step 66) = probe_before on A < suspend/ramp return < "
             "HOST_CANCEL_REQUESTING_BEFORE_ACK (acked=0) < same task terminally Canceled (HOST_CANCEL_GATE_DONE_BEFORE_ACK) "
             "< continuation on B (antecedentStatus=Canceled) stage1/stage4 deferred (acked=0 claim=0 resume=0, no extraction, "
             "no release) < HOST_DEFERRED_OBSERVED_BEFORE_ACK < HOST_YIELD_ACK stage11/stage6 origin=2 < probe_after on A "
             "< TASK_CANCEL_EXTRACT on A (32031) < single handle release < stage2/3 < HOST_ACK_RETURN ack_result="
             "-987654322 < reprobe stage9 < destroys < token release < retired stage10 x2 < RESULT "
             "(earlyCancel=1 deferredBeforeAck=1). cancelmig order =''')
rep('''             "no cancel, fault or handoff credit; cancelmig runs are the only credited migration runs of step 65 (step-32 cancel runs earn no migration credit).\\n")''',
'''              "no cancel, fault or handoff credit; cancelmig/cancel runs are ack-first regressions of steps 65/32 "
              "and earn no early-cancel credit; cancelbefore runs are the only credited runs of step 66 and claim "
              "no before/inline migration (resume on the ack thread A).\\n")''')
rep('print("cancelmig-summary.log: written")', 'print("earlycancel-summary.log: written")')

# predicate receipts: add cancelbefore cases
rep('''    ("cancelmig-001", "cancelmig", "run-cancelmig-001.log", 0),''',
'''    ("cancelbefore-001", "cancelbefore", "run-cancelbefore-001.log", 0),
    ("cancelbefore-seed0", "cancelbefore", "run-cancelbefore-seed0.log", 0),
    ("cancelmig-001", "cancelmig", "run-cancelmig-001.log", 0),''')
rep('''    ("after-on-cancelmig", "after", "run-cancelmig-001.log", 1),
]:''',
'''    ("after-on-cancelmig", "after", "run-cancelmig-001.log", 1),
    ("cancelbefore-on-cancel", "cancelbefore", "run-cancel-001.log", 1),
    ("cancel-on-cancelbefore", "cancel", "run-cancelbefore-001.log", 1),
    ("cancelmig-on-cancelbefore", "cancelmig", "run-cancelbefore-001.log", 1),
    ("cancelbefore-on-cancelmig", "cancelbefore", "run-cancelmig-001.log", 1),
    ("fault-on-cancelbefore", "fault", "run-cancelbefore-001.log", 1),
    ("after-on-cancelbefore", "after", "run-cancelbefore-001.log", 1),
    ("cancelbefore-on-after", "cancelbefore", "run-after-seed7.log", 1),
    ("cancelbefore-on-fastcompleted", "cancelbefore", "run-fastcompleted-001.log", 1),
    ("cancelbefore-on-obtain", "cancelbefore", "run-obtain-001.log", 1),
]:''')
rep('with open(os.path.join(LOGS, "regression-cancelmig-summary.log"), "w", encoding="utf-8") as fh:',
    'with open(os.path.join(LOGS, "regression-earlycancel-summary.log"), "w", encoding="utf-8") as fh:')
rep('''    fh.write("note: cancelmig traces accepted (exit 0) only under cancelmig''',
'''    fh.write("note: cancelbefore traces accepted (exit 0) only under cancelbefore (stage4 deferred before ack, "
             "origin=2, earlyCancel=1 required; ack-first cancel/cancelmig traces rejected under it and vice versa); "
             "cancelmig traces accepted (exit 0) only under cancelmig''')
rep('print("regression-cancelmig-summary.log: written")', 'print("regression-earlycancel-summary.log: written")')

# sensitivity call variant in cancelbefore mode
rep('    expected = "RESULT=OK " if mode in ("cancel", "cancelmig") else "RESULT=OK_NO_CALL "',
    '    expected = "RESULT=OK " if mode in ("cancel", "cancelmig", "cancelbefore") else "RESULT=OK_NO_CALL "')
rep('    if mode in ("cancel", "cancelmig") and f"result={CANCEL_RESULT}" not in (out or ""):',
    '    if mode in ("cancel", "cancelmig", "cancelbefore") and f"result={CANCEL_RESULT}" not in (out or ""):')
rep('sens_call_out = sens_variant("call", CALL_SRC, "cancelmig")',
    'sens_call_out = sens_variant("call", CALL_SRC, "cancelbefore")')
rep('''             f"cancelFlag={grab(sens_call_out, 'cancelFlag')} cancelMig={grab(sens_call_out, 'cancelMig')} cancelExtractOsTid={grab(sens_call_out, 'cancelExtractOsTid')}\\n")''',
'''              f"cancelFlag={grab(sens_call_out, 'cancelFlag')} cancelMig={grab(sens_call_out, 'cancelMig')} cancelExtractOsTid={grab(sens_call_out, 'cancelExtractOsTid')} earlyCancel={grab(sens_call_out, 'earlyCancel')} deferredBeforeAck={grab(sens_call_out, 'deferredBeforeAck')}\\n")''')

# docstring step numbers (cosmetic, keeps logs honest)
rep('"""Step 65 runner (cancelmig credited; step32 cancel protocol byte-identical):',
    '"""Step 66 runner (cancelbefore credited; step32 cancel protocol byte-identical):')
rep("under step65/logs/ with argv/cwd/exit/stdout/",
    "under step66/logs/ with argv/cwd/exit/stdout/")
rep("after the proven yield acknowledgement.",
    "before the yield acknowledgement (cancelbefore), with ack-first regressions retained.")

open(P,"w",encoding="utf-8").write(t)
print("adapt_runner66 PASS sha256="+sha(P))
assert "cancelbefore" in t and "step66" in t
