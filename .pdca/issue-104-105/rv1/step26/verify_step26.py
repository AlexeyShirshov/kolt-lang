#!/usr/bin/env python3
"""Step 26 independent verifier: recomputes verdict-relevant facts from
preserved logs and artifacts only (no candidate rerun). Exit 0 iff all
checks pass. Writes logs/verify-step26.log.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step26"
LOGS = STEP + "/logs"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
HEAD_EXPECTED = "84ab475fca4be204e7c899d75e1e1676336166f1"
PLAN_SHA = "9a8c5eb17c04d44b385f30709684544b8c2386eeda1926f29cef87c2e28b08ee"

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


# 1. identity / preservation pins
check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step26-boundary.md") == PLAN_SHA)
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.strip()
check("git-head", head == HEAD_EXPECTED, head)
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

# 2. metadata: resolved identity, both assemblies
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


rp = resolved("metadata-inspector-pending.log")
r24 = resolved("metadata-inspector-step24.log")
check("metadata-pending-resolved", rp is not None and rp[1:] == (1, 15, "Task`1", "System.Threading.Tasks", "08", True, True), str(rp))
check("metadata-step24-resolved", r24 is not None and r24[1:] == (1, 14, "Task`1", "System.Threading.Tasks", "08", True, True), str(r24))
check("metadata-resolved-identity-equal",
      rp is not None and r24 is not None and rp[1] == r24[1] and rp[3:] == r24[3:])
desc_path = STEP + "/build/metadata-descriptor.json"
desc = json.load(open(desc_path, encoding="utf-8"))
check("descriptor-fields",
      desc.get("returnTypeRefName") == "Task`1"
      and desc.get("returnTypeRefNamespace") == "System.Threading.Tasks"
      and desc.get("returnGenericArgElementType") == "08"
      and desc.get("signatureBlobHex") == rp[0]
      and desc.get("returnTypeRefRow") == 15)

# 3. generated IR structure
ir = read(STEP + "/build/obtain-task.ll")
check("ir-call", "declare i64 @kolt_clr_reader_read_async()" in ir
      and "%v1 = call i64 @kolt_clr_reader_read_async()" in ir
      and "define i64 @obtainTask()" in ir)
check("ir-no-suspension", "llvm.coro" not in ir and "await" not in ir.lower().replace("@kolt_clr_reader_read_async", ""))
sens_call_ir = read(STEP + "/sensitivity/preserved/call/task.ll")
sens_nocall_ir = read(STEP + "/sensitivity/preserved/nocall/task.ll")
check("sens-ir-call-vs-nocall",
      "call i64 @kolt_clr_reader_read_async()" in sens_call_ir
      and "call i64 @kolt_clr_reader_read_async()" not in sens_nocall_ir
      and "ret i64 0" in sens_nocall_ir)
call_kolt = read(STEP + "/sensitivity/preserved/call/task.kolt")
nocall_kolt = read(STEP + "/sensitivity/preserved/nocall/task.kolt")
check("sens-kolt-body-only",
      "Reader.ReadAsync()" in call_kolt and "Reader.ReadAsync()" not in nocall_kolt
      and "fun obtainTask(): OpaqueTask" in call_kolt
      and "fun obtainTask(): OpaqueTask" in nocall_kolt
      and "return 0" in nocall_kolt)
# same compile argv for both variants (paths identical)
def argv_of(logname):
    text = read(os.path.join(LOGS, logname))
    m = re.search(r"^argv=(.*)$", text, re.M)
    return m.group(1) if m else ""
check("sens-compile-argv-identical",
      argv_of("compile-sens-call.log") == argv_of("compile-sens-nocall.log")
      and argv_of("compile-sens-call.log") != "")

# 4. object / library symbols
_, nm_out = log_stdout("nm-obtain-task.log")
check("nm-object", "T obtainTask" in nm_out and "U kolt_clr_reader_read_async" in nm_out)
_, nm_lib_out = log_stdout("nm-lib-obtain-task.log")
check("nm-lib-exports", "T kolt_clr_reader_read_async" in nm_lib_out
      and "T obtainTask" in nm_lib_out)
_, od_out = log_stdout("objdump-obtain-task.log")
# in a relocatable .o the call target is a relocation (resolved by nm above
# as U kolt_clr_reader_read_async), so objdump shows callq to a placeholder
check("objdump-call", "<obtainTask>:" in od_out and "callq" in od_out)

# 5. canonical runs: ordering return-before-completion, pending, release
ORDER = [
    "HOST_BEFORE_GENERATED invocations=0",
    "HOST_CALLBACK_REGISTERED invocations_after_register=0",
    "HOST_CALLING_GENERATED obtainTask",
    "BRIDGE_ENTER calls=1",
    "CALLBACK_ENTER invocations_before=0",
    "CALLBACK_AFTER_READER invocations=1",
    "BRIDGE_EXIT handle=1",
    "HOST_AFTER_GENERATED_RETURN handle=1",
    "HOST_STATE_AFTER_RETURN state=Pending",
    "HOST_AFTER_GC state=Pending",
    "HOST_COMPLETING_GATE",
    "HOST_STATE_AFTER_COMPLETION state=Completed result=35",
    "HOST_RELEASE_FIRST ret=1",
    "HOST_RELEASE_SECOND ret=0",
    "HOST_STATE_AFTER_RELEASE state=Missing",
    "RESULT=OK ",
]
for i in (1, 2, 3):
    name = f"run-task-{i:03d}.log"
    _, out = log_stdout(name)
    ok, detail = order_ok(out, ORDER)
    check(f"run-{i:03d}-exit0", log_exit(name) == 0)
    check(f"run-{i:03d}-order", ok, detail)
    check(f"run-{i:03d}-pending-same-task",
          "pending=True sameAsLast=True" in out
          and "taskId=1 lastTaskId=1" in out)
    check(f"run-{i:03d}-exactly-once-release",
          "releaseCount=1" in out and out.count("HOST_RELEASE_FIRST ret=1") == 1
          and out.count("HOST_RELEASE_SECOND ret=0") == 1)
    check(f"run-{i:03d}-no-check-fail", "CHECK_FAIL" not in out)

# adaptation is the only Reader.ReadAsync() call site in host/bridge/compiler
host_src = read(STEP + "/host/Program.cs")
bridge_src = read(STEP + "/bridge/bridge.c")
comp_src = read(STEP + "/compiler/kolt_task_native.py")
check("single-managed-call-site",
      host_src.count("Task<int> task = Reader.ReadAsync();") == 1)
check("bridge-no-clr-call", "Reader.ReadAsync()" not in bridge_src
      and "InteropProbe" not in bridge_src)
check("compiler-no-host-logic", "CompletePending" not in comp_src
      and "Task.FromResult" not in comp_src)

# 6. sensitivity runs
_, sc_out = log_stdout("run-sens-call.log")
_, sn_out = log_stdout("run-sens-nocall.log")
check("sens-call-run", log_exit("run-sens-call.log") == 0
      and "RESULT=OK " in sc_out and "invocations=1 bridgeCalls=1" in sc_out)
check("sens-nocall-run", log_exit("run-sens-nocall.log") == 0
      and "RESULT=OK_NO_CALL" in sn_out and "invocations=0 bridgeCalls=0" in sn_out
      and "BRIDGE_ENTER" not in sn_out)
sens_summary = read(os.path.join(LOGS, "sensitivity-summary.log"))
check("sens-summary-counts", "call_variant invocations=1 bridgeCalls=1" in sens_summary
      and "nocall_variant invocations=0 bridgeCalls=0" in sens_summary)

# 7. integer slice through new compiler
int_summary = read(os.path.join(LOGS, "int-summary.log"))
for frag in ["result='19' expected='19' match=True",
             "result='-7' expected='-7' match=True",
             "result='51' expected='51' match=True",
             "result='11' expected='11' match=True"]:
    check(f"int-{frag[:18]}", frag in int_summary)

# 8. unsupported + binding failures recorded
unsup = read(os.path.join(LOGS, "unsupported-summary.log"))
rows = [ln for ln in unsup.splitlines() if ln.startswith("sample=")]
check("unsupported-count", len(rows) == 6, f"rows={len(rows)}")
check("unsupported-all-rejected",
      all("exit=1" in r and "diagnostic_ok=True" in r and "output_exists_after=False" in r for r in rows))

# 9. preserved first failures
ff_dir = os.path.join(LOGS, "first-runner-failed")
ff = os.path.join(ff_dir, "compile-obtain-task.log")
check("first-failed-preserved", os.path.isfile(ff)
      and "metadata descriptor mismatch" in read(ff))

# 10. compat logs
for name in ("compat-step26.log", "task-start-compat-step26.log"):
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))

passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
with open(os.path.join(LOGS, "verify-step26.log"), "w", encoding="utf-8") as fh:
    for label, ok, detail in results:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"verify {passed}/{total} PASS\n")
print(f"verify {passed}/{total} PASS")
sys.exit(0 if passed == total else 1)
