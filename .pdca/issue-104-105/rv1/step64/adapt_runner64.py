#!/usr/bin/env python3
"""Adapt step63 runner copy to step64 runner: credited mode faultmig
(3 runs on the fault host: ack-first plain fault 31031 with in-coroutine
probe_before on A / probe_after distinct on B, A alive, fault extracted
on B), faultinline/faultbefore/faultdiag/plain-fault/after regressions,
predicate 8 accept / 31 reject receipts (faultmig rejects same-thread
faultbefore/faultinline traces), sensitivity call in faultmig mode on
the fault host, Step63 pins, Step64 inspector."""
import os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step64/run_step64.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1,all_=False):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new) if all_ else t.replace(old,new,cnt)
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step63"','STEP = WT + "/.pdca/issue-104-105/rv1/step64"')
rep('PREDICATE = STEP + "/inlinefault_predicate63.py"','PREDICATE = STEP + "/faultmig_predicate64.py"')
rep("""STEP62 = WT + "/.pdca/issue-104-105/rv1/step62\"""",
"""STEP62 = WT + "/.pdca/issue-104-105/rv1/step62"
STEP63 = WT + "/.pdca/issue-104-105/rv1/step63\"""")
# docstring credited ordering
rep("""Credited ordering (mode=faultinline): the generated code observes the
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
host and the same library;""",
"""Credited ordering (mode=faultmig, step 64): the generated coroutine
runs on loop-owner thread A, observes the SAME real Task<int> pending
(completed=False), records probe_before (OS TID A) inside the
generated coroutine immediately before coro.suspend, and genuinely
suspends returning control to the loop. The native caller then
acknowledges the yield (stage11->stage5 deferred, outcome=0/claim=0),
the loop makes progress while the Task stays Pending, and only then
the fixture faults the SAME Task (FaultPending, code 31031). Its CLR
continuation runs on a distinct thread-pool thread B (fixture TCS
with RunContinuationsAsynchronously), calls the native C ABI
trampoline directly (stage1/stage6, origin=1, single cmpxchg claim),
and the SAME frame resumes on B: probe_after, the first
resume-segment instruction inside the generated coroutine, records
OS TID B != A with A still alive (bridge /proc check + managed
IsAlive at continuation enter), same token/child frame/seqs 1/1.
The resumed fault branch then extracts the terminal fault on B
exactly once (faultExtractOsTid == probe_after TID, no Task.Result
access, no managed unwinding through the C ABI) and the native
caller receives exactly one fault (kind=2, code=31031).
faultinline/faultbefore/faultdiag/plain-fault/after regressions run
on the same library;""")
# Step63 pins after STEP62_PINS
rep("""    "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
}""",
"""    "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
}
STEP63_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step63.md": "0822798237714d04a24166fa6e23fb595615d33589c7356caa60541fedd39186",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac",
    "fixture-faultinline/Reader.cs": "bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd",
    "inlinefault_predicate63.py": "9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5",
    "run_step63.py": "2a3c0bf5e54c311aede08486e82130ded87023938426b1effbdf980e82fe2f6c",
    "verify_step63.py": "0e099034fd1aba262edace9d0f61202c11be74f16482f703f2fa419b4dad52c4",
}""")
rep("""                              ("step62-pin", STEP62, STEP62_PINS)]:""",
"""                              ("step62-pin", STEP62, STEP62_PINS),
                               ("step63-pin", STEP63, STEP63_PINS)]:""")
assert t.count("plan-step63-boundary.md")>=1
t=t.replace("plan-step63-boundary.md","plan-step64-boundary.md")
t=t.replace("Step63Inspector","Step64Inspector")
# credited faultmig loop before faultinline loop
rep("""    for label, seed, logname in [("seed7-run1", "7", "run-faultinline-001.log"),""",
"""    for label, seed, logname in [("seed7-run1", "7", "run-faultmig-001.log"),
                                 ("seed7-run2", "7", "run-faultmig-002.log"),
                                 ("seed0", "0", "run-faultmig-seed0.log")]:
        rc, out, _ = run([FAULT_HOST, "faultmig", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultmig run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31031 origin=1 faultMig=1 (probe_before TID A -> suspend return -> ack stage5 deferred -> loop Pending -> same Task Faulted after ack -> continuation on distinct B stage1/stage6 -> probe_after distinct B same frame A alive -> fault extracted on B exactly once)\\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out, "faultmig")
        ok_loop = loop_progress_pending(out)
        summary.append((f"faultmig-{label}", rc, rl, ok_order, ok_loop))
        m_bt = re.search(r"\\bbeforeTid=(\\d+)", rl)
        m_at = re.search(r"\\bafterTid=(\\d+)", rl)
        m_fx = re.search(r"\\bfaultExtractOsTid=(\\d+)", rl)
        tids_ok = bool(m_bt and m_at and m_fx and m_at.group(1) != m_bt.group(1) and m_at.group(1) == m_fx.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \\
                or "faultKind=2" not in rl or "faultCode=31031" not in rl or "origin=1" not in rl \\
                or "faultMig=1" not in rl or "earlyFault=0" not in rl or "inlineFault=0" not in rl \\
                or "continuationResult=-987654321" not in rl or "ack_result=-2147483647" not in rl \\
                or "loopDispatched=3" not in rl \\
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \\
                or "bridgeResult=0" not in rl or "aAliveAtAfter=1" not in rl \\
                or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \\
                or "DIAG_MESSAGE_GETTER_ATTEMPT" in out \\
                or out.count("RESUME_TRACE stage=5 ") != 1 or out.count("RESUME_TRACE stage=4 ") != 0 \\
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultmig-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-faultinline-001.log"),""")
# fault-summary note
rep("""    fh.write("note: faultinline runs (credited) = pending query -> REGISTER_INLINE_GATE (same Task Faulted inside registration) -> inline continuation stage1/stage4 deferred on A -> CONTINUATION_REGISTERED -> suspend return -> HOST_DEFERRED_OBSERVED_INLINE -> ack stage11/stage6 origin=2 -> probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT (step63 secondary) -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> ack returns fault. faultbefore runs (regression) = ramp return -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted \"""",
"""    fh.write("note: faultmig runs (credited) = probe_before TID A inside generated coroutine -> suspend return -> ack stage11/stage5 deferred -> loop progress while Pending -> HOST_FAULTING_GATE same Task Faulted after ack -> CLR continuation on distinct B -> stage1/stage6 origin=1 -> CORO_PROBE_AFTER distinct TID B same frame A alive -> TASK_FAULT_EXTRACT on B code 31031 -> stage2/3. faultinline runs (regression) = pending query -> REGISTER_INLINE_GATE (same Task Faulted inside registration) -> inline continuation stage1/stage4 deferred on A -> CONTINUATION_REGISTERED -> suspend return -> HOST_DEFERRED_OBSERVED_INLINE -> ack stage11/stage6 origin=2 -> probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT (step63 secondary) -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> ack returns fault. faultbefore runs (regression) = ramp return -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted \"""")
rep("""fastcompleted/obtain controls earn no fault credit; no migration credit is claimed.""",
"""fastcompleted/obtain controls earn no fault credit; faultinline/faultbefore same-thread fault runs earn NO migration credit (faultmig credited only).""")
# predicate cases: faultmig accepts first
rep("""    ("faultinline-001", "faultinline", "run-faultinline-001.log", 0),""",
"""    ("faultmig-001", "faultmig", "run-faultmig-001.log", 0),
    ("faultmig-seed0", "faultmig", "run-faultmig-seed0.log", 0),
    ("faultinline-001", "faultinline", "run-faultinline-001.log", 0),""")
rep("""    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
]:""",
"""    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
    ("faultmig-on-faultinline", "faultmig", "run-faultinline-001.log", 1),
    ("faultmig-on-faultbefore", "faultmig", "run-faultbefore-001.log", 1),
    ("faultmig-on-faultdiag", "faultmig", "run-faultdiag-001.log", 1),
    ("faultmig-on-faultreg", "faultmig", "run-faultreg-seed7.log", 1),
    ("faultmig-on-after", "faultmig", "run-after-seed7.log", 1),
    ("faultmig-on-fastcompleted", "faultmig", "run-fastcompleted-001.log", 1),
    ("faultmig-on-obtain", "faultmig", "run-obtain-001.log", 1),
    ("faultinline-on-faultmig", "faultinline", "run-faultmig-001.log", 1),
    ("faultbefore-on-faultmig", "faultbefore", "run-faultmig-001.log", 1),
    ("faultdiag-on-faultmig", "faultdiag", "run-faultmig-001.log", 1),
    ("fault-on-faultmig", "fault", "run-faultmig-001.log", 1),
    ("after-on-faultmig", "after", "run-faultmig-001.log", 1),
]:""")
rep("""    fh.write("note: faultinline traces accepted (exit 0) only under faultinline; faultbefore traces only under faultbefore; faultdiag traces only under faultdiag; "
             "plain fault trace only under fault; after trace only under after; all other cross-mode traces (incl. inline<->before) and "
             "fastcompleted/obtain controls rejected (exit 1) -- acceptance cannot be an artifact of the shared \"""",
"""    fh.write("note: faultmig traces accepted (exit 0) only under faultmig (distinct in-coroutine TIDs A->B on the fault path required); faultinline traces only under faultinline; faultbefore traces only under faultbefore; faultdiag traces only under faultdiag; "
             "plain fault trace only under fault; after trace only under after; all other cross-mode traces (incl. faultmig rejecting same-thread inline/before fault traces) and "
             "fastcompleted/obtain controls rejected (exit 1) -- acceptance cannot be an artifact of the shared \"""")
# sensitivity in faultmig mode on fault host
assert t.count('mode in ("fault", "faultdiag", "faultbefore", "faultinline")')>=2
t=t.replace('mode in ("fault", "faultdiag", "faultbefore", "faultinline")','mode in ("fault", "faultdiag", "faultbefore", "faultinline", "faultmig")')
rep('sens_call_out = sens_variant("call", CALL_SRC, "faultinline", host=INLINE_HOST)','sens_call_out = sens_variant("call", CALL_SRC, "faultmig")')
rep("(same inline host binary both variants).","(same fault host binary both variants).")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print("adapted runner faultmig; size",os.path.getsize(P))
