#!/usr/bin/env python3
"""Step 27 independent verifier: recomputes verdict-relevant facts from
preserved logs and artifacts only (no candidate rerun). Exit 0 iff all
checks pass. Writes logs/verify-step27.log.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step27"
LOGS = STEP + "/logs"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
HEAD_EXPECTED = "f61ca1d8cb7c9216861c04741368175669532bd6"
PLAN_SHA = "7e0b52d92cd7269367092399f4671b681933f9e9496e9cecc5b45abff2da8807"

results = []


def check(label, cond, detail=""):
    results.append((label, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'} {label} {detail}".rstrip())


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def log_stdout(name):
    text = read(os.path.join(LOGS, name))
    m = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    return text, (m.group(1) if m else "")


def log_exit(name):
    text = read(os.path.join(LOGS, name))
    m = re.search(r"^exit=(\d+)$", text, re.M)
    return int(m.group(1)) if m else None


def order_ok(text, markers):
    idx = []
    for mk in markers:
        i = text.find(mk)
        if i < 0:
            return False, f"missing {mk!r}"
        idx.append(i)
    return idx == sorted(idx), f"indices={idx}"


def section(ir, name):
    i = ir.find(f"define i32 @{name}(")
    if i < 0:
        i = ir.find(f"define i64 @{name}(")
    if i < 0:
        return ""
    j = ir.find("\n}\n", i)
    return ir[i:j] if j >= 0 else ir[i:]


# 1. identity / preservation pins
check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step27-boundary.md") == PLAN_SHA)
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.strip()
check("git-head", head == HEAD_EXPECTED, head)
for rel, expected in {
    "compiler/kolt_task_native.py": "0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537",
    "observation-step26.md": "688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
    "fixture-pending/Reader.cs": "2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5",
    "host/Program.cs": "9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7",
    "bridge/bridge.c": "eb2b76bc80043ea6751779410f294550a98285d9d265007cfe075011549bcce9",
}.items():
    check(f"step26-pin-{rel}", sha(os.path.join(STEP26, rel)) == expected)
for rel, expected in {
    "compiler/kolt_native.py": "55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
    "observation-step25.md": "9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
    "samples/v1-compute.kolt": "c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626",
}.items():
    check(f"step25-pin-{rel}", sha(os.path.join(STEP25, rel)) == expected)
for rel, expected in {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
    "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
}.items():
    check(f"step24-pin-{rel}", sha(os.path.join(STEP24, rel)) == expected)

# 2. metadata: resolved identity across completed/pending/step24 assemblies
def resolved(logname):
    _, out = log_stdout(logname)
    m = re.search(r"SignatureBlobHex=([0-9A-Fa-f]{14})", out)
    if not m:
        return None
    blob = m.group(1).lower()
    coded = int(blob[8:10], 16)
    kind, row = coded & 3, coded >> 2
    refs = {}
    for rm in re.finditer(r"TypeRefRow=(\d+) Name=(\S+) Namespace=(\S+)", out):
        refs[int(rm.group(1))] = (rm.group(2), rm.group(3))
    name, ns = refs.get(row, (None, None))
    static = "MethodIsStatic=True" in out
    generic0 = "MethodGenericParameterCount=0" in out
    return (blob, kind, row, name, ns, blob[12:14], static, generic0)


rc_ = resolved("metadata-inspector-completed.log")
rp = resolved("metadata-inspector-pending.log")
r24 = resolved("metadata-inspector-step24.log")
check("metadata-completed-resolved", rc_ is not None and rc_[1:] == (1, 14, "Task`1", "System.Threading.Tasks", "08", True, True), str(rc_))
check("metadata-pending-resolved", rp is not None and rp[1:] == (1, 15, "Task`1", "System.Threading.Tasks", "08", True, True), str(rp))
check("metadata-step24-resolved", r24 is not None and r24[1:] == (1, 14, "Task`1", "System.Threading.Tasks", "08", True, True), str(r24))
check("metadata-resolved-identity-equal",
      rc_ is not None and rp is not None and r24 is not None
      and rc_[1] == rp[1] == r24[1] and rc_[3:] == rp[3:] == r24[3:])
desc = json.load(open(STEP + "/build/metadata-descriptor.json", encoding="utf-8"))
check("descriptor-fields",
      desc.get("returnTypeRefName") == "Task`1"
      and desc.get("returnTypeRefNamespace") == "System.Threading.Tasks"
      and desc.get("returnGenericArgElementType") == "08"
      and desc.get("signatureBlobHex") == rc_[0]
      and desc.get("returnTypeRefRow") == 14)

# 3. source-driven suspension capability inference (105-FAST-AWAIT-1)
kolt = read(STEP + "/samples/fastawait.kolt")
check("kolt-readvalue-await", "fun readValue(seed: Int): Int" in kolt
      and "val task = Reader.ReadAsync()" in kolt
      and "val value = task.await()" in kolt
      and "return seed + value" in kolt)
check("kolt-caller-direct-unmarked", "fun caller(seed: Int): Int" in kolt
      and "return readValue(seed)" in kolt
      and "suspend fun" not in kolt)
cap = json.load(open(STEP + "/build/fastawait-capability.json", encoding="utf-8"))["functions"]
check("capability-readvalue-direct",
      cap["readValue"]["directAwait"] is True and cap["readValue"]["canSuspend"] is True)
check("capability-caller-propagated",
      cap["caller"]["directAwait"] is False and cap["caller"]["canSuspend"] is True
      and cap["caller"]["callees"] == ["readValue"])
check("capability-obtain-none",
      cap["obtainTask"]["directAwait"] is False and cap["obtainTask"]["canSuspend"] is False)
ir = read(STEP + "/build/fastawait.ll")
check("ir-capability-comments",
      "; kolt.step27.capability readValue: canSuspend=true directAwait=true" in ir
      and "; kolt.step27.capability caller: canSuspend=true directAwait=false" in ir
      and "; kolt.step27.capability obtainTask: canSuspend=false directAwait=false" in ir)
check("ir-no-coro-intrinsics", "llvm.coro" not in ir)
rv = section(ir, "readValue")
ok_rv_order, det_rv = order_ok(rv, [
    "call i64 @kolt_clr_reader_read_async()",
    "call i32 @kolt_clr_task_is_completed(i64",
    "icmp eq i32",
    "call i32 @kolt_clr_task_result_i32(i64",
    "call i32 @kolt_clr_task_release(i64",
    "add i32 %seed",
    "ret i32",
])
check("ir-readvalue-fastpath-order", ok_rv_order, det_rv)
check("ir-readvalue-pending-trap", "await1.Pending:" in rv
      and "call void @kolt_clr_pending_unsupported(i64" in rv and "unreachable" in rv)
check("ir-readvalue-seed-plus-value", "add i32 %seed, %v3" in rv)
caller_sec = section(ir, "caller")
check("ir-caller-calls-readvalue", "call i32 @readValue(i32 %seed)" in caller_sec
      and "kolt_clr" not in caller_sec)
obtain_sec = section(ir, "obtainTask")
check("ir-obtain-task-only", "call i64 @kolt_clr_reader_read_async()" in obtain_sec
      and "kolt_clr_task_is_completed" not in obtain_sec
      and "kolt_clr_task_result" not in obtain_sec
      and "kolt_clr_task_release" not in obtain_sec
      and "pending_unsupported" not in obtain_sec)
nocall_cap = json.load(open(STEP + "/sensitivity/preserved/nocall/fast-capability.json",
                            encoding="utf-8"))["functions"]
check("nocall-capability-all-false",
      all(v["canSuspend"] is False for v in nocall_cap.values())
      and nocall_cap["caller"]["callees"] == ["readValue"],
      "caller propagates from readValue in both variants; only readValue await differs")

# 4. object / library symbols
_, nm_out = log_stdout("nm-fastawait.log")
check("nm-object", "T readValue" in nm_out and "T caller" in nm_out
      and "T obtainTask" in nm_out
      and "U kolt_clr_reader_read_async" in nm_out
      and "U kolt_clr_task_is_completed" in nm_out
      and "U kolt_clr_task_result_i32" in nm_out
      and "U kolt_clr_task_release" in nm_out
      and "U kolt_clr_pending_unsupported" in nm_out)
_, nm_lib_out = log_stdout("nm-lib-fastawait.log")
check("nm-lib-exports", "T readValue" in nm_lib_out and "T caller" in nm_lib_out
      and "T obtainTask" in nm_lib_out
      and "T kolt_clr_reader_read_async" in nm_lib_out
      and "T kolt_clr_task_is_completed" in nm_lib_out
      and "T kolt_clr_task_result_i32" in nm_lib_out
      and "T kolt_clr_task_release" in nm_lib_out
      and "T kolt_clr_pending_unsupported" in nm_lib_out)
_, od_out = log_stdout("objdump-fastawait.log")
check("objdump-calls", "<readValue>:" in od_out and "<caller>:" in od_out and "callq" in od_out)

# 5. canonical fast-path runs (x3 seed=7, plus seed 0 / seed 10 data flow)
def fast_order(seed, expected):
    return [
        "HOST_BEFORE_GENERATED invocations=0",
        "HOST_CALLBACKS_REGISTERED invocations_after_register=0",
        f"HOST_CALLING_GENERATED caller seed={seed}",
        "CALLBACK_ENTER invocations_before=0",
        "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=True status=RanToCompletion sameAsLast=True",
        "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True status=RanToCompletion queries=1",
        "TASK_RESULT_ENTER handle=1 taskId=1 completed_before_extract=True",
        "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35",
        "TASK_RELEASE_CALLBACK handle=1 ret=1",
        f"HOST_AFTER_GENERATED_RETURN result={expected}",
        "HOST_RELEASE_PROBE handle=1 second_ret=0",
        "state_after_release=Missing",
        "RESULT=OK ",
    ]


def threads_equal(out):
    vals = []
    for ln in out.splitlines():
        if ln.startswith(("HOST_CALLING_GENERATED", "CALLBACK_AFTER_READER",
                          "TASK_QUERY_COMPLETED", "TASK_RESULT_ENTER",
                          "TASK_RELEASE_CALLBACK", "HOST_AFTER_GENERATED_RETURN")):
            m = re.search(r"\bthread=(\d+)", ln)
            if m:
                vals.append(m.group(1))
    return vals, len(set(vals)) == 1 and len(vals) >= 5


for label, name, seed, expected in [
    ("001", "run-fastawait-001.log", 7, 42),
    ("002", "run-fastawait-002.log", 7, 42),
    ("003", "run-fastawait-003.log", 7, 42),
    ("seed0", "run-fastawait-seed0.log", 0, 35),
    ("seed10", "run-fastawait-seed10.log", 10, 45),
]:
    _, out = log_stdout(name)
    ok, detail = order_ok(out, fast_order(seed, expected))
    check(f"run-fastawait-{label}-exit0", log_exit(name) == 0)
    check(f"run-fastawait-{label}-order", ok, detail)
    check(f"run-fastawait-{label}-no-fail-no-pending",
          "CHECK_FAIL" not in out and "PENDING_UNSUPPORTED" not in out)
    check(f"run-fastawait-{label}-counts",
          "bridgeRead=1 bridgeIsCompleted=1 bridgeResult=1 bridgeRelease=1 bridgePending=0" in out
          and "queries=1 lastQueryCompleted=True extracts=1 lastExtracted=35 extractCompletedBefore=True" in out,
          )
    vals, teq = threads_equal(out)
    check(f"run-fastawait-{label}-single-thread", teq, f"threads={vals}")
    check(f"run-fastawait-{label}-exactly-once",
          out.count("TASK_RELEASE_CALLBACK handle=1 ret=1") == 1
          and "releaseCount=1" in out
          and "second_release ret=0" in out)

# 6. obtain-only control in the same module (no query/extract/generated release)
_, ob_out = log_stdout("run-obtain-001.log")
ok_ob, det_ob = order_ok(ob_out, [
    "HOST_CALLING_GENERATED obtainTask",
    "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=True",
    "HOST_AFTER_GENERATED_RETURN handle=1",
    "bridgeRead=1 bridgeIsCompleted=0 bridgeResult=0 bridgeRelease=0 bridgePending=0",
    "HOST_STATE_AFTER_RETURN state=Completed taskId=1 lastTaskId=1",
    "HOST_AFTER_GC state=Completed liveRoots=1",
    "HOST_RELEASE_FIRST ret=1",
    "HOST_RELEASE_SECOND ret=0",
    "HOST_STATE_AFTER_RELEASE state=Missing",
    "RESULT=OK ",
])
check("run-obtain-exit0", log_exit("run-obtain-001.log") == 0)
check("run-obtain-order", ok_ob, det_ob)
check("run-obtain-no-await-ops", "TASK_QUERY" not in ob_out and "TASK_RESULT" not in ob_out
      and "op=is_completed" not in ob_out and "op=result_i32" not in ob_out)

# 7. pending control: explicit unsupported trap, exit 87, no extraction/return
_, pd_out = log_stdout("run-pending-control.log")
ok_pd, det_pd = order_ok(pd_out, [
    "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=False status=WaitingForActivation sameAsLast=True",
    "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False status=WaitingForActivation queries=1",
    "PENDING_UNSUPPORTED_BRIDGE handle=1 pending_calls=1 exit_code=87",
])
check("pending-control-exit87", log_exit("run-pending-control.log") == 87)
check("pending-control-order", ok_pd, det_pd)
check("pending-control-no-extraction-no-return",
      "TASK_RESULT" not in pd_out and "op=result_i32" not in pd_out
      and "HOST_AFTER_GENERATED_RETURN" not in pd_out and "RESULT=" not in pd_out)

# 8. single managed call site; no registration/wait/poll constructs in glue
host_src = read(STEP + "/host/Program.cs")
bridge_src = read(STEP + "/bridge/bridge.c")
check("single-managed-call-site",
      host_src.count("Task<int> task = Reader.ReadAsync();") == 1)
check("bridge-no-clr-call", "Reader.ReadAsync()" not in bridge_src
      and "InteropProbe" not in bridge_src)
forbidden = ["ContinueWith", "GetAwaiter", "OnCompleted", ".Wait(",
             "Thread.Sleep", "Task.Delay", "GetResult("]
check("no-registration-wait-poll-tokens",
      all(tok not in host_src and tok not in bridge_src for tok in forbidden),
      str([t for t in forbidden if t in host_src or t in bridge_src]))
check("result-read-once-after-completed-check",
      host_src.count("e.Task.Result") == 1
      and host_src.find("bool completedBefore") < host_src.find("e.Task.Result")
      and "if (!completedBefore)" in host_src)
check("root-is-strong-gchandle-normal",
      "GCHandle.Alloc(task, GCHandleType.Normal)" in host_src
      and "e.Root.Free()" in host_src)
check("bridge-pending-trap-exit87", "_Exit(87)" in bridge_src
      and "PENDING_UNSUPPORTED_BRIDGE" in bridge_src)

# 9. same-path sensitivity
def argv_of(logname):
    text = read(os.path.join(LOGS, logname))
    m = re.search(r"^argv=(.*)$", text, re.M)
    return m.group(1) if m else ""


check("sens-compile-argv-identical",
      argv_of("compile-sens-call.log") == argv_of("compile-sens-nocall.log")
      and argv_of("compile-sens-call.log") != "")
_, sc_out = log_stdout("run-sens-call.log")
_, sn_out = log_stdout("run-sens-nocall.log")
check("sens-call-run", log_exit("run-sens-call.log") == 0
      and "RESULT=OK " in sc_out and "result=42" in sc_out
      and "invocations=1" in sc_out and "bridgeRead=1" in sc_out)
check("sens-nocall-run", log_exit("run-sens-nocall.log") == 0
      and "RESULT=OK_NO_CALL" in sn_out and "result=42" in sn_out
      and "invocations=0" in sn_out and "bridgeRead=0" in sn_out
      and "BRIDGE_ENTER" not in sn_out)
sens_summary = read(os.path.join(LOGS, "sensitivity-summary.log"))
check("sens-summary-counts",
      "call_variant invocations=1 bridgeRead=1 result=42" in sens_summary
      and "nocall_variant invocations=0 bridgeRead=0 result=42" in sens_summary)
sens_call_ir = read(STEP + "/sensitivity/preserved/call/fast.ll")
sens_nocall_ir = read(STEP + "/sensitivity/preserved/nocall/fast.ll")
check("sens-ir", "kolt_clr_task_is_completed" in sens_call_ir
      and "kolt_clr_task_is_completed" not in sens_nocall_ir
      and "42" not in sens_nocall_ir.split("define")[0])

# 10. integer slice through new compiler
int_summary = read(os.path.join(LOGS, "int-summary.log"))
for frag in ["result='19' expected='19' match=True",
             "result='-7' expected='-7' match=True",
             "result='51' expected='51' match=True",
             "result='11' expected='11' match=True"]:
    check(f"int-{frag[:18]}", frag in int_summary)

# 11. unsupported + binding failures recorded (6 samples + 2 binding)
unsup = read(os.path.join(LOGS, "unsupported-summary.log"))
rows = [ln for ln in unsup.splitlines() if ln.startswith("sample=")]
check("unsupported-count", len(rows) == 8, f"rows={len(rows)}")
check("unsupported-all-rejected",
      all("exit=1" in r and "diagnostic_ok=True" in r and "output_exists_after=False" in r for r in rows))

# 12. preserved first failures
ff_dir = os.path.join(LOGS, "first-runner-failed")
check("first-opt-failure-preserved",
      os.path.isfile(os.path.join(ff_dir, "opt-verify-fastawait-first.log"))
      and "expected value token" in read(os.path.join(ff_dir, "opt-verify-fastawait-first.log")))
check("first-obtain-usage-failure-preserved",
      os.path.isfile(os.path.join(ff_dir, "run-obtain-001-usage-failed.log"))
      and "exit=2" in read(os.path.join(ff_dir, "run-obtain-001-usage-failed.log")))

# 13. compat logs
for name in ("compat-step27.log", "task-start-compat-step27.log"):
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))

passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
with open(os.path.join(LOGS, "verify-step27.log"), "w", encoding="utf-8") as fh:
    for label, ok, detail in results:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"verify {passed}/{total} PASS\n")
print(f"verify {passed}/{total} PASS")
sys.exit(0 if passed == total else 1)
