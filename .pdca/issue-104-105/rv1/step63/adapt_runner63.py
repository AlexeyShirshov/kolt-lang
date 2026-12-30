#!/usr/bin/env python3
"""Adapt step62 runner copy to step63 runner: credited mode faultinline
(3 runs on the inline host built against fixture-faultinline), faultbefore/
faultdiag/plain-fault/after regressions on the fault host (faultdiag
fixture), predicate 6 accept / 18 reject receipts, sensitivity call in
faultinline mode, Step62 pins, Step63 inspector, metadata identity incl.
faultinline fixture."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step63/run_step63.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1,all_=False):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new) if all_ else t.replace(old,new,cnt)
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step62"','STEP = WT + "/.pdca/issue-104-105/rv1/step63"')
rep('PREDICATE = STEP + "/earlyfault_predicate62.py"','PREDICATE = STEP + "/inlinefault_predicate63.py"')
rep("""FAULT_HOST = BUILD + "/host-fault-out/FaultHost\"""",
"""FAULT_HOST = BUILD + "/host-fault-out/FaultHost"
INLINE_HOST = BUILD + "/host-inline-out/FaultInlineHost\"""")
rep("""STEP61 = WT + "/.pdca/issue-104-105/rv1/step61\"""",
"""STEP61 = WT + "/.pdca/issue-104-105/rv1/step61"
STEP62 = WT + "/.pdca/issue-104-105/rv1/step62\"""")
# docstring credited ordering
rep("""Credited ordering (mode=faultbefore): after native ramp return but
BEFORE yield acknowledgement the SAME task is faulted with
InteropProbe.BadMessageException; its CLR continuation publishes the
outcome through the native C ABI trampoline (stage=4 deferred,
ack=0/claim=0/resume=0, no extraction yet); only then yield ack claims
(origin=2) and resumes the same frame on thread A, where the
protected Message read actually throws, is caught, and exactly one
terminal native fault (kind=2, code=31061) is delivered with no result
extraction and no managed unwinding through the C ABI.
faultdiag/plain-fault/after regressions run on the same library;""",
"""Credited ordering (mode=faultinline): the generated code observes the
SAME real task pending at its is_completed query; inside the still-
unreturned registration callback on thread A that task is faulted
with InteropProbe.BadMessageException (faultinline fixture, TCS
without RunContinuationsAsynchronously); the ExecuteSynchronously
CLR continuation runs inline during ContinueWith on A and publishes
the outcome through the native C ABI trampoline (stage=4 deferred,
ack=0/claim=0/resume=0, no claim/resume/extraction of the active
frame); only after the genuine suspension returns and yield is
acknowledged does the single ack claim (origin=2) resume the same
frame on A, where the protected Message read actually throws (step63
secondary), is caught, and exactly one terminal native fault
(kind=2, code=31061) is delivered with no result extraction and no
managed unwinding through the C ABI.
faultbefore/faultdiag/plain-fault/after regressions run on the fault
host and the same library;""")
# Step62 pins after STEP61_PINS
rep("""    "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
}""",
"""    "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
}
STEP62_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step62.md": "d1b180fa984c437e1086fc5074a5f5550106a5d8b4d0af1aed9c39d0c389dbc3",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214",
    "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
    "earlyfault_predicate62.py": "1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c",
    "run_step62.py": "12962e980fe6dd204acc5368d0b66c9e912569e17ceef06be3a9b3d0521723aa",
    "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
}""")
rep("""                              ("step61-pin", STEP61, STEP61_PINS)]:""",
"""                              ("step61-pin", STEP61, STEP61_PINS),
                              ("step62-pin", STEP62, STEP62_PINS)]:""")
assert t.count("plan-step62-boundary.md")==2
t=t.replace("plan-step62-boundary.md","plan-step63-boundary.md")
# inspector rename
t=t.replace("Step62Inspector","Step63Inspector")
# fixtures
rep("""for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),
                ("faultdiag", "fixture-faultdiag")]:""",
"""for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),
                ("faultdiag", "fixture-faultdiag"), ("faultinline", "fixture-faultinline")]:""")
# metadata tuples replaceAll
assert t.count('("completed", "pending", "faultdiag")')>=3
t=t.replace('("completed", "pending", "faultdiag")','("completed", "pending", "faultdiag", "faultinline")')
# inline host build after fault host build
rep("""if dotnet_build(STEP + "/host-fault/FaultHost.csproj",
                BUILD + "/host-fault-out", "build-host-fault.log") != 0 \\
        or not os.path.isfile(FAULT_HOST):
    failures.append("build-host-fault")""",
"""if dotnet_build(STEP + "/host-fault/FaultHost.csproj",
                BUILD + "/host-fault-out", "build-host-fault.log") != 0 \\
        or not os.path.isfile(FAULT_HOST):
    failures.append("build-host-fault")
if dotnet_build(STEP + "/host-inline/FaultInlineHost.csproj",
                BUILD + "/host-inline-out", "build-host-inline.log") != 0 \\
        or not os.path.isfile(INLINE_HOST):
    failures.append("build-host-inline")""")
# faultinline order function before canonical build
rep("""# --- canonical fault build + runs ----------------------------------------------""",
"""def faultinline_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=faultinline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
        "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
        "CONTINUATION_REGISTERED", "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN",
        "HOST_YIELD_OBSERVED", "HOST_DEFERRED_OBSERVED_INLINE",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical fault build + runs ----------------------------------------------""")
# faultinline runs before faultbefore loop
rep("""    for label, seed, logname in [("seed7-run1", "7", "run-faultbefore-001.log"),""",
"""    for label, seed, logname in [("seed7-run1", "7", "run-faultinline-001.log"),
                                 ("seed7-run2", "7", "run-faultinline-002.log"),
                                 ("seed0", "0", "run-faultinline-seed0.log")]:
        rc, out, _ = run([INLINE_HOST, "faultinline", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultinline run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31061 origin=2 inlineAlready=1 (pending query -> same Task Faulted inside active registration -> inline continuation stage4 deferred on A -> suspend return -> HOST_DEFERRED_OBSERVED_INLINE -> ack claim resumes same frame; Message getter step63 throws after ack and is caught protected)\\n")
        rl = result_line_of(out)
        ok_order = faultinline_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"faultinline-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \\
                or "faultKind=2" not in rl or "faultCode=31061" not in rl or "origin=2" not in rl \\
                or "inlineFault=1" not in rl or "inlineAlready=1" not in rl or "inlineGateRet=1" not in rl \\
                or "earlyFault=0" not in rl or "deferredBeforeAck=0" not in rl \\
                or "continuationResult=-2147483647" not in rl or "ack_result=-987654321" not in rl \\
                or "loopDispatched=0" not in rl \\
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \\
                or "bridgeResult=0" not in rl or "faultMessageDiag=caught-threw" not in rl \\
                or "faultSecondType=System.InvalidOperationException" not in rl \\
                or "faultSecondMessage=second-exception-from-Message-getter-step63-diag" not in rl \\
                or out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1 \\
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0 \\
                or "HOST_FAULTING_GATE_BEFORE_ACK" in out or "HOST_FAULT_GATE_DONE_BEFORE_ACK" in out \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultinline-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-faultbefore-001.log"),""")
# fault-summary note
rep("""    fh.write("note: faultbefore runs (credited) = ramp return -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted \"""",
"""    fh.write("note: faultinline runs (credited) = pending query -> REGISTER_INLINE_GATE (same Task Faulted inside registration) -> inline continuation stage1/stage4 deferred on A -> CONTINUATION_REGISTERED -> suspend return -> HOST_DEFERRED_OBSERVED_INLINE -> ack stage11/stage6 origin=2 -> probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT (step63 secondary) -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> ack returns fault. faultbefore runs (regression) = ramp return -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted \"""")
# predicate cases
rep("""for tag, mode, logname, expect_rc in [
    ("faultbefore-001", "faultbefore", "run-faultbefore-001.log", 0),
    ("faultbefore-seed0", "faultbefore", "run-faultbefore-seed0.log", 0),
    ("faultdiag-001", "faultdiag", "run-faultdiag-001.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("faultbefore-on-faultdiag", "faultbefore", "run-faultdiag-001.log", 1),
    ("faultdiag-on-faultbefore", "faultdiag", "run-faultbefore-001.log", 1),
    ("faultbefore-on-after", "faultbefore", "run-after-seed7.log", 1),
    ("faultdiag-on-fault", "faultdiag", "run-faultreg-seed7.log", 1),
    ("fault-on-faultdiag", "fault", "run-faultdiag-001.log", 1),
    ("faultdiag-on-after", "faultdiag", "run-after-seed7.log", 1),
    ("after-on-faultdiag", "after", "run-faultdiag-001.log", 1),
    ("faultdiag-on-fastcompleted", "faultdiag", "run-fastcompleted-001.log", 1),
    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
]:""",
"""for tag, mode, logname, expect_rc in [
    ("faultinline-001", "faultinline", "run-faultinline-001.log", 0),
    ("faultinline-seed0", "faultinline", "run-faultinline-seed0.log", 0),
    ("faultbefore-001", "faultbefore", "run-faultbefore-001.log", 0),
    ("faultdiag-001", "faultdiag", "run-faultdiag-001.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("faultinline-on-faultdiag", "faultinline", "run-faultdiag-001.log", 1),
    ("faultinline-on-faultbefore", "faultinline", "run-faultbefore-001.log", 1),
    ("faultinline-on-after", "faultinline", "run-after-seed7.log", 1),
    ("faultinline-on-faultreg", "faultinline", "run-faultreg-seed7.log", 1),
    ("faultinline-on-fastcompleted", "faultinline", "run-fastcompleted-001.log", 1),
    ("faultinline-on-obtain", "faultinline", "run-obtain-001.log", 1),
    ("faultbefore-on-faultinline", "faultbefore", "run-faultinline-001.log", 1),
    ("faultdiag-on-faultinline", "faultdiag", "run-faultinline-001.log", 1),
    ("fault-on-faultinline", "fault", "run-faultinline-001.log", 1),
    ("after-on-faultinline", "after", "run-faultinline-001.log", 1),
    ("faultbefore-on-faultdiag", "faultbefore", "run-faultdiag-001.log", 1),
    ("faultdiag-on-faultbefore", "faultdiag", "run-faultbefore-001.log", 1),
    ("faultbefore-on-after", "faultbefore", "run-after-seed7.log", 1),
    ("faultdiag-on-fault", "faultdiag", "run-faultreg-seed7.log", 1),
    ("fault-on-faultdiag", "fault", "run-faultdiag-001.log", 1),
    ("faultdiag-on-after", "faultdiag", "run-after-seed7.log", 1),
    ("after-on-faultdiag", "after", "run-faultdiag-001.log", 1),
    ("faultdiag-on-fastcompleted", "faultdiag", "run-fastcompleted-001.log", 1),
    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
]:""")
rep("""    fh.write("note: faultbefore traces accepted (exit 0) only under faultbefore; faultdiag traces only under faultdiag; "
             "plain fault trace only under fault; after trace only under after; all other cross-mode traces and "
             "fastcompleted/obtain controls rejected (exit 1) -- acceptance cannot be an artifact of the shared \"""",
"""    fh.write("note: faultinline traces accepted (exit 0) only under faultinline; faultbefore traces only under faultbefore; faultdiag traces only under faultdiag; "
             "plain fault trace only under fault; after trace only under after; all other cross-mode traces (incl. inline<->before) and "
             "fastcompleted/obtain controls rejected (exit 1) -- acceptance cannot be an artifact of the shared \"""")
# sensitivity host param
rep("def sens_variant(name, source_text, mode):","def sens_variant(name, source_text, mode, host=None):")
rep("""    rc, out, _ = run([FAULT_HOST, mode, WORK + "/libfaultawait.so", "7"],""",
"""    rc, out, _ = run([(host or FAULT_HOST), mode, WORK + "/libfaultawait.so", "7"],""")
t=t.replace('mode in ("fault", "faultdiag", "faultbefore")','mode in ("fault", "faultdiag", "faultbefore", "faultinline")')
rep('sens_call_out = sens_variant("call", CALL_SRC, "faultbefore")','sens_call_out = sens_variant("call", CALL_SRC, "faultinline", host=INLINE_HOST)')
rep('host <mode> <work>/libfaultawait.so 7 (same fault-fixture host binary both variants).',
    'host <mode> <work>/libfaultawait.so 7 (same inline host binary both variants).')
# manifest
rep("""                     ("fixture_faultdiag_dll", FIXTURE_DLL["faultdiag"]),""",
"""                     ("fixture_faultdiag_dll", FIXTURE_DLL["faultdiag"]),
                     ("fixture_faultinline_dll", FIXTURE_DLL["faultinline"]),""")
rep("""    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-faultdiag-out",
                 "host-completed-out", "host-fault-out", "inspector-out")""",
"""    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-faultdiag-out",
                 "fixture-faultinline-out", "host-completed-out", "host-fault-out",
                 "host-inline-out", "inspector-out")""")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted runner; size",os.path.getsize(P))
