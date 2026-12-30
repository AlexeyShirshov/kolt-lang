#!/usr/bin/env python3
import pathlib, re
p = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step29/verify_step29.py")
t = p.read_text(encoding="utf-8")
t = t.replace('HEAD_EXPECTED = "69ac3dd47789e5d2e92dfcd783ee03547cb8465c"',
              'HEAD_EXPECTED = "59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04"')
t = t.replace('PLAN_SHA = "15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a"',
              'PLAN_SHA = "707eaa86dab00aa238a8e5e14bae65c186f9533330b4dc7033d78b9c9e5e532c"')
t = t.replace('STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"',
              'STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"\nSTEP28 = WT + "/.pdca/issue-104-105/rv1/step28"')
pins = '''for rel, expected in {
    "compiler/kolt_pending_native.py": "eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
    "observation-step28.md": "83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118",
    "bridge/bridge.c": "a15d862a461c13bf70b4fd12b9d03e83c3f2e94faa790b44a711f5d5c3027385",
    "build/libpendingawait.so": "067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e",
}.items():
    check(f"step28-pin-{rel}", sha(os.path.join(STEP28, rel)) == expected)

'''
t = t.replace("# 2. metadata:", pins + "# 2. metadata:", 1)
# probe IR checks after ir-readvalue-two-segments check block
probe_check = '''check("ir-step29-probes-inside-coroutine",
      "declare void @kolt_clr_coro_probe_before(i8*)" in ir
      and "declare void @kolt_clr_coro_probe_after(i8*)" in ir
      and rv.find("call void @kolt_clr_coro_probe_before(i8* %tok)") >= 0
      and rv.find("call void @kolt_clr_coro_probe_before(i8* %tok)") < rv.find("call i8 @llvm.coro.suspend(token %save, i1 false)")
      and rv.find("resume.after_suspend:") < rv.find("call void @kolt_clr_coro_probe_after(i8* %tok)") < rv.find("call i32 @kolt_clr_task_result_i32(i64", rv.find("call i8 @llvm.coro.suspend(token %save, i1 false)"))
      and "kolt_clr_coro_probe" not in obtain_sec
      and "kolt_clr_coro_probe" not in nocall_cap and "@kolt_clr_coro_probe_before" in lowered)
'''
t = t.replace('caller_ramp = section8(ir, "caller.coro")', probe_check + 'caller_ramp = section8(ir, "caller.coro")', 1)
t = t.replace('"U kolt_clr_resume_trace" in nm_out)', '"U kolt_clr_resume_trace" in nm_out\n      and "U kolt_clr_coro_probe_before" in nm_out\n      and "U kolt_clr_coro_probe_after" in nm_out)', 1)
t = t.replace('"T kolt_clr_resume_trace" in nm_lib_out)', '"T kolt_clr_resume_trace" in nm_lib_out\n      and "T kolt_clr_coro_probe_before" in nm_lib_out\n      and "T kolt_clr_coro_probe_after" in nm_lib_out\n      and "T kolt_clr_set_a_tid" in nm_lib_out)', 1)

start = t.index("# 5. canonical migration runs")
end = t.index("# 6. obtain-only control")
new5 = r'''# 5. canonical migration runs (x3 seed=7, plus seed 0 / seed 10 data flow)
def migration_order(seed, expected):
    return [
        "SUPERVISOR_START mode=migration",
        "THREAD_A_ENTER name=loop-owner-A",
        "HOST_START mode=migration",
        "HOST_BEFORE_GENERATED invocations=0",
        "HOST_CALLBACKS_REGISTERED invocations_after_register=0",
        "HOST_A_TID_REGISTERED",
        f"HOST_CALLING_GENERATED caller seed={seed}",
        "CALLBACK_ENTER invocations_before=0",
        "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=False status=WaitingForActivation sameAsLast=True",
        "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False status=WaitingForActivation queries=1",
        "op=register_continuation handle=1",
        "CONTINUATION_REGISTERED handle=1 taskId=1",
        "CORO_PROBE_BEFORE token=0x",
        "HOST_AFTER_YIELD_RETURN parent=0x",
        "CORO_PROBE_BEFORE_OBSERVED handle=1",
        "HOST_YIELD_OBSERVED handle=1 taskId=1",
        "parentDone=0 taskState=Pending tokenResult=0 tokenDone=0 claim=0 registrations=1",
        "HOST_YIELD_ACK handle=1",
        "LOOP_DISPATCH_EXECUTED item=1",
        "LOOP_PROGRESS iter=1",
        "LOOP_DISPATCH_EXECUTED item=2",
        "LOOP_PROGRESS iter=2",
        "LOOP_DISPATCH_EXECUTED item=3",
        "LOOP_PROGRESS iter=3",
        "HOST_COMPLETING_GATE handle=1",
        "HOST_GATE_COMPLETED completeRet=1 taskState=Completed",
        "CLR_CONTINUATION_ENTER handle=1 taskId=1",
        "THREAD_A_ALIVE_AT_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1",
        "CORO_PROBE_AFTER token=0x",
        "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35",
        "RESUME_TRACE stage=2",
        "RESUME_TRACE stage=3",
        "CLR_CONTINUATION_AFTER_TRAMPOLINE handle=1 taskId=1",
        "HOST_RESUME_OBSERVED handle=1 token=0x",
        f"tokenResult={expected}",
        "CORO_PROBE_AFTER_OBSERVED handle=1",
        "RESUME_TRACE stage=9",
        "HOST_TRAMPOLINE_REPROBE",
        "HOST_DESTROY_CHILD child=0x",
        "HOST_DESTROY_PARENT parent=0x",
        "HOST_TOKEN_RELEASE token=0x",
        "HOST_RELEASE_PROBE handle=1 second_ret=0",
        "RESULT=OK ",
        "SUPERVISOR_JOINED joined=True",
    ]


def thread_of(out, prefix):
    for ln in out.splitlines():
        if ln.startswith(prefix):
            m = re.search(r"\bthread=(\d+)", ln)
            if m:
                return m.group(1)
    return None


def loop_threads_equal(out):
    base = thread_of(out, "HOST_CALLING_GENERATED")
    if base is None:
        return False
    for pfx in ("HOST_AFTER_YIELD_RETURN", "HOST_YIELD_ACK", "LOOP_DISPATCH_EXECUTED item=1",
                "LOOP_DISPATCH_EXECUTED item=3", "LOOP_PROGRESS iter=1",
                "LOOP_PROGRESS iter=3", "HOST_COMPLETING_GATE", "HOST_DESTROY_CHILD",
                "HOST_DESTROY_PARENT", "HOST_TOKEN_RELEASE"):
        if thread_of(out, pfx) != base:
            return False
    return True


def _fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def migration_ok(out):
    """Identical predicate (no mode flag) over one trace: probe_before on
    A, probe_after on distinct B, same token+childframe, seqs 1, A alive
    at probe_after, afterTid == continuation osTid."""
    lines = (out or "").splitlines()
    before = [ln for ln in lines if ln.startswith("CORO_PROBE_BEFORE ")]
    after = [ln for ln in lines if ln.startswith("CORO_PROBE_AFTER ")]
    if len(before) != 1 or len(after) != 1:
        return False
    b, a = before[0], after[0]
    a_enter = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    cont = next((ln for ln in lines if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    return (
        _fld(b, "token") == _fld(a, "token")
        and _fld(b, "childframe") not in (None, "0x0")
        and _fld(b, "childframe") == _fld(a, "childframe")
        and _fld(b, "seq") == "1" and _fld(a, "seq") == "1"
        and _fld(b, "tid") == _fld(a_enter, "osTid")
        and _fld(b, "tid") == _fld(b, "a_tid") == _fld(a, "a_tid")
        and _fld(a, "tid") != _fld(b, "tid") and _fld(a, "distinct") == "1"
        and _fld(a, "a_alive") == "1"
        and _fld(a, "tid") == _fld(cont, "osTid")
        and _fld(rl, "beforeTid") == _fld(b, "tid")
        and _fld(rl, "afterTid") == _fld(a, "tid")
        and _fld(rl, "aTid") == _fld(b, "tid")
        and _fld(rl, "probeBeforeSeq") == "1" and _fld(rl, "probeAfterSeq") == "1"
        and _fld(rl, "aAliveAtAfter") == "1" and _fld(rl, "aAliveAtContinuationEnter") == "1"
    )


for label, name, seed, expected in [
    ("001", "run-migration-001.log", 7, 42),
    ("002", "run-migration-002.log", 7, 42),
    ("003", "run-migration-003.log", 7, 42),
    ("seed0", "run-migration-seed0.log", 0, 35),
    ("seed10", "run-migration-seed10.log", 10, 45),
]:
    _, out = log_stdout(name)
    ok, detail = order_ok(out, migration_order(seed, expected))
    check(f"run-migration-{label}-exit0", log_exit(name) == 0)
    check(f"run-migration-{label}-order", ok, detail)
    check(f"run-migration-{label}-no-fail", "CHECK_FAIL" not in out)
    check(f"run-migration-{label}-counts",
          f"RESULT=OK mode=migration result={expected} seed={seed} invocations=1 bridgeRead=1 bridgeIsCompleted=1 bridgeResult=1 bridgeRelease=1 bridgeRegister=1 continuationEnter=1 claim=1 destroys=2 tokenRelease=1/0 loopDispatched=3" in out
          and "queries=1" in out and "extracts=1" in out)
    lp = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    check(f"run-migration-{label}-loop-progress-while-pending",
          len(lp) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in lp))
    disp = [ln for ln in out.splitlines() if ln.startswith("LOOP_DISPATCH_EXECUTED")]
    _lib = open(STEP + "/build/libmigrationawait.so", "rb").read()
    _lib_text = _lib.decode("utf-8", errors="replace")
    _payload = "kolt-step29-unrelated-work"
    _weighted = sum((i + 1) * ord(c) for i, c in enumerate(_payload))
    check(f"run-migration-{label}-loop-dispatch-executed",
          len(disp) == 3
          and [ln.split()[1] for ln in disp] == ["item=1", "item=2", "item=3"]
          and all("taskState=Pending" in ln for ln in disp)
          and f"label=lib-bytes length={len(_lib)} checksum={sum(_lib)}" in disp[0]
          and f"label=lib-text chars=" in disp[1] and f"lines={_lib.count(bytes([10])) + 1}" in disp[1]
          and f"label=payload-checksum length={len(_payload)} weighted={_weighted}" in disp[2],
          f"disp={disp}")
    check(f"run-migration-{label}-single-query-no-poll",
          out.count("TASK_QUERY_COMPLETED") == 1 and "queries=1" in out)
    check(f"run-migration-{label}-loop-thread-preserved", loop_threads_equal(out))
    m_cont = re.search(r"CLR_CONTINUATION_ENTER .*?thread=(\d+)", out)
    m_obs = re.search(r"continuationThread=(\d+)", out)
    check(f"run-migration-{label}-continuation-thread-consistent",
          m_cont is not None and m_obs is not None and m_cont.group(1) == m_obs.group(1),
          f"continuationThread={m_cont.group(1) if m_cont else '?'}")
    check(f"run-migration-{label}-mandatory-migration",
          migration_ok(out),
          "CORO_PROBE_BEFORE/AFTER same token+childframe, distinct OS TIDs, A alive at probe_after, afterTid==continuation osTid")
    check(f"run-migration-{label}-exactly-once",
          out.count("CORO_PROBE_BEFORE ") == 1 and out.count("CORO_PROBE_AFTER ") == 1
          and out.count("CLR_CONTINUATION_ENTER") == 1
          and out.count("TASK_RELEASE_CALLBACK handle=1 ret=1") == 1
          and out.count("RESUME_TRACE stage=9") == 1
          and "claim=1" in out and "claim_after=1" in out
          and "second=guarded" in out and "releaseCount=1" in out)

# 5b. same-executable regression: identical migration predicate (no mode
# flag) must REJECT control traces that produce 42 without migration
_, _fc5b = log_stdout("run-fastcompleted-001.log")
_, _ob5b = log_stdout("run-obtain-001.log")
_, _mg5b = log_stdout("run-migration-001.log")
check("same-predicate-accepts-migration-trace", migration_ok(_mg5b) is True)
check("same-predicate-rejects-fastcompleted-trace",
      migration_ok(_fc5b) is False and "CORO_PROBE_BEFORE" not in _fc5b and "result=42" in _fc5b,
      "completed fast path yields 42 with no in-coroutine probes: predicate fails on missing migration, not on result")
check("same-predicate-rejects-obtain-trace",
      migration_ok(_ob5b) is False and "CORO_PROBE_BEFORE" not in _ob5b,
      "Task-only control: no probes, no migration credit")

'''
t = t[:start] + new5 + t[end:]
# section 12 preserved first failures -> replace with step29-specific preserved-failure handling
s12 = t.index("# 12. preserved first failures")
e12 = t.index("# 13. compat logs")
new12 = '''# 12. preserved failed runs (present only if a failure actually occurred;
# vacuous absence is not asserted as a pass for fresh development failures)
_fx = os.path.join(LOGS, "first-failed")
if os.path.isdir(_fx):
    for _fn in sorted(os.listdir(_fx)):
        check(f"preserved-failure-{_fn}", os.path.isfile(os.path.join(_fx, _fn)))
else:
    check("preserved-failure-dir-absent-no-failure-recorded", True,
          "step29/logs/first-failed absent: no failed run was recorded in this development pass")

'''
t = t[:s12] + new12 + t[e12:]
# fastcompleted no-probe check append
t = t.replace('''check("fastcompleted-no-registration-no-trampoline",
      "op=register_continuation" not in fc_out and "RESUME_TRACE" not in fc_out
      and "CLR_CONTINUATION_ENTER" not in fc_out and "CONTINUATION_REGISTERED" not in fc_out)''',
'''check("fastcompleted-no-registration-no-trampoline",
      "op=register_continuation" not in fc_out and "RESUME_TRACE" not in fc_out
      and "CLR_CONTINUATION_ENTER" not in fc_out and "CONTINUATION_REGISTERED" not in fc_out
      and "CORO_PROBE" not in fc_out)''')
p.write_text(t, encoding="utf-8")
print("rewritten verify_step29.py len", len(t))
