#!/usr/bin/env python3
"""Build verify_step28.py from the step27 verifier copy by splicing
pending-await sections. Resulting verifier is standalone (no reruns)."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step28/verify_step28.py"
src=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global src
    assert old in src, old[:160]
    src=src.replace(old,new,cnt)
rep('"""Step 27 independent verifier: recomputes verdict-relevant facts from\npreserved logs and artifacts only (no candidate rerun). Exit 0 iff all\nchecks pass. Writes logs/verify-step27.log.\n"""',
    '"""Step 28 independent verifier: recomputes verdict-relevant facts from\npreserved logs and artifacts only (no candidate rerun). Exit 0 iff all\nchecks pass. Writes logs/verify-step28.log.\n"""')
rep('STEP = WT + "/.pdca/issue-104-105/rv1/step27"', 'STEP = WT + "/.pdca/issue-104-105/rv1/step28"')
rep('STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"', 'STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"\nSTEP27 = WT + "/.pdca/issue-104-105/rv1/step27"')
rep('HEAD_EXPECTED = "f61ca1d8cb7c9216861c04741368175669532bd6"', 'HEAD_EXPECTED = "69ac3dd47789e5d2e92dfcd783ee03547cb8465c"')
rep('PLAN_SHA = "7e0b52d92cd7269367092399f4671b681933f9e9496e9cecc5b45abff2da8807"', 'PLAN_SHA = "15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a"')
rep("plan-step27-boundary.md", "plan-step28-boundary.md")
rep('''for rel, expected in {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",''',
'''for rel, expected in {
    "compiler/kolt_fastawait_native.py": "b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
    "observation-step27.md": "eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3",
    "bridge/bridge.c": "33fabb91fc9c9c903a5a9117c6ca3439ead63c8cce735043a02e020811a0e920",
}.items():
    check(f"step27-pin-{rel}", sha(os.path.join(STEP27, rel)) == expected)
for rel, expected in {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",''')

SEC3 = r'''# 3. source-driven capability + genuine coroutine IR (105-PENDING-1..3)
kolt = read(STEP + "/samples/pendingawait.kolt")
check("kolt-readvalue-await", "fun readValue(seed: Int): Int" in kolt
      and "val task = Reader.ReadAsync()" in kolt
      and "val value = task.await()" in kolt
      and "return seed + value" in kolt)
check("kolt-caller-direct-unmarked", "fun caller(seed: Int): Int" in kolt
      and "return readValue(seed)" in kolt
      and "suspend fun" not in kolt)
cap = json.load(open(STEP + "/build/pendingawait-capability.json", encoding="utf-8"))["functions"]
check("capability-readvalue-direct",
      cap["readValue"]["directAwait"] is True and cap["readValue"]["canSuspend"] is True)
check("capability-caller-propagated",
      cap["caller"]["directAwait"] is False and cap["caller"]["canSuspend"] is True
      and cap["caller"]["callees"] == ["readValue"])
check("capability-obtain-none",
      cap["obtainTask"]["directAwait"] is False and cap["obtainTask"]["canSuspend"] is False)
ir = read(STEP + "/build/pendingawait.ll")
check("ir-capability-comments",
      "; kolt.step28.capability readValue: canSuspend=true directAwait=true" in ir
      and "; kolt.step28.capability caller: canSuspend=true directAwait=false" in ir
      and "; kolt.step28.capability obtainTask: canSuspend=false directAwait=false" in ir)
check("ir-has-coro-intrinsics", "llvm.coro.suspend" in ir and "llvm.coro.resume" in ir
      and "llvm.coro.done" in ir and "llvm.coro.destroy" in ir
      and '"coroutine.presplit"' in ir)
check("ir-no-pending-trap", "pending_unsupported" not in ir and "PENDING_UNSUPPORTED" not in ir)


def section8(text, name):
    i = text.find(f"define i8* @{name}(")
    if i < 0:
        return ""
    j = text.find("\n}\n", i)
    return text[i:j] if j >= 0 else text[i:]


rv = section8(ir, "readValue.coro")
ok_rv, det_rv = order_ok(rv, [
    "call token @llvm.coro.save(i8* %hdl)",
    "call i64 @kolt_clr_reader_read_async()",
    "call i32 @kolt_clr_task_is_completed(i64",
    "call i32 @kolt_clr_task_register_continuation(i64",
    "call i8 @llvm.coro.suspend(token %save, i1 false)",
    "call i32 @kolt_clr_task_result_i32(i64",
])
check("ir-readvalue-register-suspend-order", ok_rv, det_rv)
check("ir-readvalue-two-segments",
      rv.count("call i32 @kolt_clr_task_result_i32(i64") == 2
      and rv.count("call i32 @kolt_clr_task_release(i64") == 2
      and rv.count("add i32 %seed") == 2
      and rv.count("call i32 @kolt_clr_task_is_completed(i64") == 1
      and "await1.Register:" in rv and "resume.after_suspend:" in rv
      and "store i32" in rv and "i64 16" in rv)
caller_ramp = section8(ir, "caller.coro")
check("ir-caller-ramp", "call i8* @readValue.coro(i32 %seed, i8* %tok)" in caller_ramp
      and "llvm.coro.done" in caller_ramp and "llvm.coro.suspend(token %save" in caller_ramp
      and "i64 20" in caller_ramp)
caller_wrap = section8(ir, "caller")
check("ir-caller-wrapper-token", "@kolt_clr_token_create()" in caller_wrap
      and "call i8* @caller.coro(i32 %seed, i8* %tok)" in caller_wrap)
tramp = section8(ir, "kolt_resume_token")
check("ir-trampoline", tramp.count("call void @llvm.coro.resume(i8*") == 2
      and "icmp ne i32 %rc, 0" in tramp and "store i32 1" in tramp
      and "@kolt_clr_resume_trace(i32 1" in tramp and "@kolt_clr_resume_trace(i32 9" in tramp)
lowered = read(STEP + "/build/pendingawait-lowered.ll")
check("lowered-frames", "@readValue.coro.resume" in lowered and "@readValue.coro.destroy" in lowered
      and "@caller.coro.resume" in lowered and "@caller.coro.destroy" in lowered
      and "%readValue.coro.Frame" in lowered and "%caller.coro.Frame" in lowered
      and "llvm.coro.suspend(token" not in lowered.split("declare")[0])
obtain_sec = section8(ir, "obtainTask") or section(ir, "obtainTask")
check("ir-obtain-task-only", "call i64 @kolt_clr_reader_read_async()" in obtain_sec
      and "kolt_clr_task_is_completed" not in obtain_sec
      and "kolt_clr_task_result" not in obtain_sec
      and "kolt_clr_task_release" not in obtain_sec
      and "llvm.coro" not in obtain_sec)
nocall_cap = json.load(open(STEP + "/sensitivity/preserved/nocall/fast-capability.json",
                            encoding="utf-8"))["functions"]
check("nocall-capability-all-false",
      all(v["canSuspend"] is False for v in nocall_cap.values())
      and nocall_cap["caller"]["callees"] == ["readValue"],
      "caller propagates from readValue in both variants; only readValue await differs")

'''
i0 = src.index("# 3. source-driven suspension capability inference")
i1 = src.index("# 4. object / library symbols", i0)
src = src[:i0] + SEC3 + src[i1:]

SEC4 = r'''# 4. object / library symbols
_, nm_out = log_stdout("nm-pendingawait.log")
check("nm-object", "T caller" in nm_out and "T obtainTask" in nm_out
      and "T readValue.coro" in nm_out and "T caller.coro" in nm_out
      and "T kolt_resume_token" in nm_out and "T kolt_coro_is_done" in nm_out
      and "T kolt_coro_destroy" in nm_out
      and "U kolt_clr_reader_read_async" in nm_out
      and "U kolt_clr_task_is_completed" in nm_out
      and "U kolt_clr_task_result_i32" in nm_out
      and "U kolt_clr_task_release" in nm_out
      and "U kolt_clr_task_register_continuation" in nm_out
      and "U kolt_clr_token_create" in nm_out
      and "U kolt_clr_resume_trace" in nm_out)
_, nm_lib_out = log_stdout("nm-lib-pendingawait.log")
check("nm-lib-exports", "T caller" in nm_lib_out and "T obtainTask" in nm_lib_out
      and "T kolt_resume_token" in nm_lib_out
      and "T kolt_clr_reader_read_async" in nm_lib_out
      and "T kolt_clr_task_register_continuation" in nm_lib_out
      and "T kolt_clr_token_create" in nm_lib_out
      and "T kolt_clr_token_release" in nm_lib_out
      and "T kolt_clr_resume_trace" in nm_lib_out)
_, od_out = log_stdout("objdump-pendingawait.log")
check("objdump-calls", "<caller>:" in od_out and "<kolt_resume_token>:" in od_out and "callq" in od_out)
for nm in ("compile-pendingawait.log", "opt-verify-pendingawait-pre.log",
           "opt-lower-pendingawait.log", "opt-verify-pendingawait-lowered.log",
           "llc-pendingawait.log", "link-pendingawait.log"):
    check(f"chain-{nm}-exit0", log_exit(nm) == 0)

'''
i0 = src.index("# 4. object / library symbols")
i1 = src.index("# 5. canonical fast-path runs", i0)
src = src[:i0] + SEC4 + src[i1:]

SEC5 = r'''# 5. canonical pending runs (x3 seed=7, plus seed 0 / seed 10 data flow)
def pending_order(seed, expected):
    return [
        "HOST_BEFORE_GENERATED invocations=0",
        "HOST_CALLBACKS_REGISTERED invocations_after_register=0",
        f"HOST_CALLING_GENERATED caller seed={seed}",
        "CALLBACK_ENTER invocations_before=0",
        "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=False status=WaitingForActivation sameAsLast=True",
        "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False status=WaitingForActivation queries=1",
        "op=register_continuation handle=1",
        "CONTINUATION_REGISTERED handle=1 taskId=1",
        "HOST_AFTER_YIELD_RETURN parent=0x",
        "HOST_YIELD_OBSERVED handle=1 taskId=1",
        "parentDone=0 taskState=Pending tokenResult=0 tokenDone=0 claim=0 registrations=1",
        "HOST_YIELD_ACK handle=1",
        "LOOP_PROGRESS iter=1",
        "LOOP_PROGRESS iter=2",
        "LOOP_PROGRESS iter=3",
        "HOST_COMPLETING_GATE handle=1",
        "HOST_GATE_COMPLETED completeRet=1 taskState=Completed",
        "CLR_CONTINUATION_ENTER handle=1 taskId=1",
        "RESUME_TRACE stage=1",
        "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35",
        "RESUME_TRACE stage=2",
        "RESUME_TRACE stage=3",
        "CLR_CONTINUATION_AFTER_TRAMPOLINE handle=1 taskId=1",
        f"HOST_RESUME_OBSERVED handle=1 token=0x",
        f"tokenResult={expected}",
        "RESUME_TRACE stage=9",
        "HOST_TRAMPOLINE_REPROBE",
        "HOST_DESTROY_CHILD child=0x",
        "HOST_DESTROY_PARENT parent=0x",
        "HOST_TOKEN_RELEASE token=0x",
        "HOST_RELEASE_PROBE handle=1 second_ret=0",
        "RESULT=OK ",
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
    for pfx in ("HOST_AFTER_YIELD_RETURN", "HOST_YIELD_ACK", "LOOP_PROGRESS iter=1",
                "LOOP_PROGRESS iter=3", "HOST_COMPLETING_GATE", "HOST_DESTROY_CHILD",
                "HOST_DESTROY_PARENT", "HOST_TOKEN_RELEASE"):
        if thread_of(out, pfx) != base:
            return False
    return True


for label, name, seed, expected in [
    ("001", "run-pending-001.log", 7, 42),
    ("002", "run-pending-002.log", 7, 42),
    ("003", "run-pending-003.log", 7, 42),
    ("seed0", "run-pending-seed0.log", 0, 35),
    ("seed10", "run-pending-seed10.log", 10, 45),
]:
    _, out = log_stdout(name)
    ok, detail = order_ok(out, pending_order(seed, expected))
    check(f"run-pending-{label}-exit0", log_exit(name) == 0)
    check(f"run-pending-{label}-order", ok, detail)
    check(f"run-pending-{label}-no-fail", "CHECK_FAIL" not in out)
    check(f"run-pending-{label}-counts",
          f"RESULT=OK mode=pending result={expected} seed={seed} invocations=1 bridgeRead=1 bridgeIsCompleted=1 bridgeResult=1 bridgeRelease=1 bridgeRegister=1 continuationEnter=1 claim=1 destroys=2 tokenRelease=1/0" in out
          and "queries=1" in out and "extracts=1" in out)
    lp = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    check(f"run-pending-{label}-loop-progress-while-pending",
          len(lp) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in lp))
    check(f"run-pending-{label}-single-query-no-poll",
          out.count("TASK_QUERY_COMPLETED") == 1 and "queries=1" in out)
    check(f"run-pending-{label}-loop-thread-preserved", loop_threads_equal(out))
    m_cont = re.search(r"CLR_CONTINUATION_ENTER .*?thread=(\d+)", out)
    m_obs = re.search(r"continuationThread=(\d+)", out)
    check(f"run-pending-{label}-continuation-thread-consistent",
          m_cont is not None and m_obs is not None and m_cont.group(1) == m_obs.group(1),
          f"continuationThread={m_cont.group(1) if m_cont else '?'} (recorded only; mandatory A->B migration NOT credited)")
    check(f"run-pending-{label}-exactly-once",
          out.count("CLR_CONTINUATION_ENTER") == 1
          and out.count("TASK_RELEASE_CALLBACK handle=1 ret=1") == 1
          and out.count("RESUME_TRACE stage=9") == 1
          and "claim=1" in out and "claim_after=1" in out
          and "second=guarded" in out and "releaseCount=1" in out)

'''
i0 = src.index("# 5. canonical fast-path runs")
i1 = src.index("# 6. obtain-only control", i0)
src = src[:i0] + SEC5 + src[i1:]

SEC6 = r'''# 6. obtain-only control in the same module (pending fixture; no query/extract/token)
_, ob_out = log_stdout("run-obtain-001.log")
ok_ob, det_ob = order_ok(ob_out, [
    "HOST_CALLING_GENERATED obtainTask",
    "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=False status=WaitingForActivation",
    "HOST_AFTER_GENERATED_RETURN handle=1",
    "bridgeRead=1 bridgeIsCompleted=0 bridgeResult=0 bridgeRelease=0 bridgeRegister=0 tokenCreate=0",
    "HOST_STATE_AFTER_RETURN state=Pending taskId=1 lastTaskId=1",
    "HOST_AFTER_GC state=Pending liveRoots=1",
    "HOST_RELEASE_FIRST ret=1",
    "HOST_RELEASE_SECOND ret=0",
    "HOST_STATE_AFTER_RELEASE state=Missing",
    "RESULT=OK ",
])
check("run-obtain-exit0", log_exit("run-obtain-001.log") == 0)
check("run-obtain-order", ok_ob, det_ob)
check("run-obtain-no-await-ops", "TASK_QUERY" not in ob_out and "TASK_RESULT" not in ob_out
      and "op=is_completed" not in ob_out and "op=result_i32" not in ob_out
      and "op=register_continuation" not in ob_out and "TOKEN_CREATE" not in ob_out)

'''
i0 = src.index("# 6. obtain-only control")
i1 = src.index("# 7. pending control:", i0)
src = src[:i0] + SEC6 + src[i1:]

SEC7 = r'''# 7. completed fast-path control: same module, no registration/trampoline
_, fc_out = log_stdout("run-fastcompleted-001.log")
ok_fc, det_fc = order_ok(fc_out, [
    "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=True status=RanToCompletion",
    "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True status=RanToCompletion queries=1",
    "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35",
    "HOST_AFTER_GENERATED_RETURN parent=0x",
    "HOST_FASTCOMPLETED_OBSERVED handle=1",
    "parentDone=1 childDone=1 tokenDone=1 claim=0 bridgeRegister=0 continuationEnter=0 tokenResult=42",
    "HOST_DESTROY_BOTH",
    "HOST_TOKEN_RELEASE",
    "RESULT=OK ",
])
check("fastcompleted-exit0", log_exit("run-fastcompleted-001.log") == 0)
check("fastcompleted-order", ok_fc, det_fc)
check("fastcompleted-no-registration-no-trampoline",
      "op=register_continuation" not in fc_out and "RESUME_TRACE" not in fc_out
      and "CLR_CONTINUATION_ENTER" not in fc_out and "CONTINUATION_REGISTERED" not in fc_out)

'''
i0 = src.index("# 7. pending control:")
i1 = src.index("# 8. single managed call site;", i0)
src = src[:i0] + SEC7 + src[i1:]

SEC8 = r'''# 8. glue shape: single Reader call site, one ContinueWith registration,
# direct native trampoline call, no wait/poll/scheduler constructs
host_src = read(STEP + "/host/Program.cs")
bridge_src = read(STEP + "/bridge/bridge.c")
check("single-managed-call-site",
      host_src.count("Task<int> task = Reader.ReadAsync();") == 1)
check("bridge-no-clr-call", "Reader.ReadAsync()" not in bridge_src
      and "InteropProbe" not in bridge_src)
check("one-continuewith-registration",
      host_src.count(".ContinueWith(") == 1
      and "TaskContinuationOptions.ExecuteSynchronously" in host_src
      and "TaskScheduler.Default" in host_src)
check("direct-trampoline-call",
      'NativeLibrary.GetExport(lib, "kolt_resume_token")' in host_src
      and "_resumeToken(token)" in host_src)
forbidden = ["GetAwaiter", "OnCompleted", "Thread.Sleep", "Task.Delay", "GetResult(", ".Wait()"]
check("no-wait-poll-tokens",
      all(tok not in host_src and tok not in bridge_src for tok in forbidden),
      str([t for t in forbidden if t in host_src or t in bridge_src]))
check("result-read-once-after-completed-check",
      host_src.count("e.Task.Result") == 1
      and host_src.find("bool completedBefore") < host_src.find("e.Task.Result")
      and "if (!completedBefore)" in host_src)
check("root-is-strong-gchandle-normal",
      "GCHandle.Alloc(task, GCHandleType.Normal)" in host_src
      and "e.Root.Free()" in host_src)
check("bridge-token-and-trace-ops",
      "kolt_clr_task_register_continuation" in bridge_src
      and "kolt_clr_token_create" in bridge_src
      and "kolt_clr_resume_trace" in bridge_src
      and "_Exit(87)" not in bridge_src)
check("no-libuv-or-scheduler-in-step28-glue",
      "uv_" not in host_src and "uv_" not in bridge_src
      and "Scheduler" not in bridge_src.replace("TaskScheduler", ""))

'''
i0 = src.index("# 8. single managed call site;")
i1 = src.index("# 9. same-path sensitivity", i0)
src = src[:i0] + SEC8 + src[i1:]

rep('''check("sens-ir", "kolt_clr_task_is_completed" in sens_call_ir
      and "kolt_clr_task_is_completed" not in sens_nocall_ir
      and "42" not in sens_nocall_ir.split("define")[0])''',
'''check("sens-ir", "kolt_clr_task_is_completed" in sens_call_ir
      and "kolt_clr_task_register_continuation" in sens_call_ir
      and "llvm.coro.suspend" in sens_call_ir
      and "kolt_clr_task_is_completed" not in sens_nocall_ir
      and "llvm.coro" not in sens_nocall_ir)''')

rep('''# 11. unsupported + binding failures recorded (6 samples + 2 binding)''',
    '''# 11. unsupported + binding failures recorded (8 samples + 2 binding)''')
rep('check("unsupported-count", len(rows) == 8, f"rows={len(rows)}")',
    'check("unsupported-count", len(rows) == 10, f"rows={len(rows)}")')

SEC12 = r'''# 12. preserved first failures (smoke host build + first runner pass)
check("first-smoke-failure-preserved",
      os.path.isfile(os.path.join(LOGS, "first-smoke-failed.log"))
      and "CS0136" in read(os.path.join(LOGS, "first-smoke-failed.log"))
      and "CompletePending" in read(os.path.join(LOGS, "first-smoke-failed.log")))
check("first-runner-failure-preserved",
      os.path.isfile(os.path.join(LOGS, "first-runner-failed", "pending-summary.log"))
      and "order_ok=False" in read(os.path.join(LOGS, "first-runner-failed", "pending-summary.log")))
check("first-opt-probe-preserved",
      os.path.isfile(os.path.join(LOGS, "probe-opt28.log"))
      and "unknown function pass 'coro-split'" in read(os.path.join(LOGS, "probe-opt28.log")))

'''
i0 = src.index("# 12. preserved first failures")
i1 = src.index("# 13. compat logs", i0)
src = src[:i0] + SEC12 + src[i1:]

rep('for name in ("compat-step27.log", "task-start-compat-step27.log"):',
    'for name in ("compat-step28.log", "task-start-compat-step28.log"):')
rep('with open(os.path.join(LOGS, "verify-step27.log"), "w", encoding="utf-8") as fh:',
    'with open(os.path.join(LOGS, "verify-step28.log"), "w", encoding="utf-8") as fh:')

open(P, "w", encoding="utf-8", newline="\n").write(src)
print("verifier built sha256=" + hashlib.sha256(src.encode()).hexdigest() + " size=" + str(len(src.encode())))
