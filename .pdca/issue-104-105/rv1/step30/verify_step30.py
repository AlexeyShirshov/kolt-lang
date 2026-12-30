#!/usr/bin/env python3
"""Step 30 independent verifier: recomputes verdict-relevant facts from
preserved logs and artifacts only (no candidate rerun). Exit 0 iff all
checks pass. Writes logs/verify-step30.log.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step30"
STEP29 = WT + "/.pdca/issue-104-105/rv1/step29"
LOGS = STEP + "/logs"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"
STEP28 = WT + "/.pdca/issue-104-105/rv1/step28"
HEAD_EXPECTED = "23821e10b73408c46caf888862addb9f81aade60"
PLAN_SHA = "3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab"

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
check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step30-boundary.md") == PLAN_SHA)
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
    "compiler/kolt_fastawait_native.py": "b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
    "observation-step27.md": "eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3",
    "bridge/bridge.c": "33fabb91fc9c9c903a5a9117c6ca3439ead63c8cce735043a02e020811a0e920",
}.items():
    check(f"step27-pin-{rel}", sha(os.path.join(STEP27, rel)) == expected)
for rel, expected in {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
    "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
}.items():
    check(f"step24-pin-{rel}", sha(os.path.join(STEP24, rel)) == expected)

for rel, expected in {
    "compiler/kolt_pending_native.py": "eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
    "observation-step28.md": "83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118",
    "bridge/bridge.c": "a15d862a461c13bf70b4fd12b9d03e83c3f2e94faa790b44a711f5d5c3027385",
    "build/libpendingawait.so": "067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e",
}.items():
    check(f"step28-pin-{rel}", sha(os.path.join(STEP28, rel)) == expected)

for rel, expected in {
    "compiler/kolt_migration_native.py": "e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306",
    "observation-step29.md": "68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "a204f24e839eaaefeb652c1c876f1b4867d2f69860ed7499b79942fa918eddb2",
    "bridge/bridge.c": "522e6f079d257287025990471302d14622cad7a44e6546fb745b420b0ba9bd9d",
    "build/libmigrationawait.so": "6593949f2df11e55b447c1b1658ecc922ddd6017b91e7018a15b36c295e4fa99",
}.items():
    check(f"step29-pin-{rel}", sha(os.path.join(STEP29, rel)) == expected)

# 2. metadata: resolved identity across completed/pending/inline/step24 assemblies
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
ri = resolved("metadata-inspector-inline.log")
r24 = resolved("metadata-inspector-step24.log")
check("metadata-completed-resolved", rc_ is not None and rc_[1:] == (1, 14, "Task`1", "System.Threading.Tasks", "08", True, True), str(rc_))
check("metadata-pending-resolved", rp is not None and rp[1:] == (1, 15, "Task`1", "System.Threading.Tasks", "08", True, True), str(rp))
check("metadata-inline-resolved", ri is not None and ri[1:] == (1, 15, "Task`1", "System.Threading.Tasks", "08", True, True), str(ri))
check("metadata-step24-resolved", r24 is not None and r24[1:] == (1, 14, "Task`1", "System.Threading.Tasks", "08", True, True), str(r24))
check("metadata-resolved-identity-equal",
      rc_ is not None and rp is not None and ri is not None and r24 is not None
      and rc_[1] == rp[1] == ri[1] == r24[1] and rc_[3:] == rp[3:] == ri[3:] == r24[3:])
desc = json.load(open(STEP + "/build/metadata-descriptor.json", encoding="utf-8"))
check("descriptor-fields",
      desc.get("returnTypeRefName") == "Task`1"
      and desc.get("returnTypeRefNamespace") == "System.Threading.Tasks"
      and desc.get("returnGenericArgElementType") == "08"
      and desc.get("signatureBlobHex") == rc_[0]
      and desc.get("returnTypeRefRow") == 14)

# 3. source-driven capability + genuine coroutine IR (105-PENDING-1..3)
kolt = read(STEP + "/samples/migrationawait.kolt")
check("kolt-readvalue-await", "fun readValue(seed: Int): Int" in kolt
      and "val task = Reader.ReadAsync()" in kolt
      and "val value = task.await()" in kolt
      and "return seed + value" in kolt)
check("kolt-caller-direct-unmarked", "fun caller(seed: Int): Int" in kolt
      and "return readValue(seed)" in kolt
      and "suspend fun" not in kolt)
cap = json.load(open(STEP + "/build/handoffawait-capability.json", encoding="utf-8"))["functions"]
check("capability-readvalue-direct",
      cap["readValue"]["directAwait"] is True and cap["readValue"]["canSuspend"] is True)
check("capability-caller-propagated",
      cap["caller"]["directAwait"] is False and cap["caller"]["canSuspend"] is True
      and cap["caller"]["callees"] == ["readValue"])
check("capability-obtain-none",
      cap["obtainTask"]["directAwait"] is False and cap["obtainTask"]["canSuspend"] is False)
ir = read(STEP + "/build/migrationawait.ll")
check("ir-capability-comments",
      "; kolt.step30.capability readValue: canSuspend=true directAwait=true" in ir
      and "; kolt.step30.capability caller: canSuspend=true directAwait=false" in ir
      and "; kolt.step30.capability obtainTask: canSuspend=false directAwait=false" in ir)
check("ir-has-coro-intrinsics", "llvm.coro.suspend" in ir and "llvm.coro.resume" in ir
      and "llvm.coro.done" in ir and "llvm.coro.destroy" in ir
      and '"coroutine.presplit"' in ir)
check("ir-no-pending-trap", "pending_unsupported" not in ir and "PENDING_UNSUPPORTED" not in ir)


def section8(text, name):
    i = text.find(f"define i8* @{name}(")
    if i < 0:
        i = text.find(f"define i32 @{name}(")
    if i < 0:
        i = text.find(f"define internal i32 @{name}(")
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
])
_susp = rv.find("call i8 @llvm.coro.suspend(token %save, i1 false)")
_res2 = rv.find("call i32 @kolt_clr_task_result_i32(i64", _susp) if _susp >= 0 else -1
check("ir-readvalue-register-suspend-order", ok_rv and _res2 > _susp,
      det_rv + f" resume_result_after_suspend_idx={_res2}")
check("ir-readvalue-two-segments",
      rv.count("call i32 @kolt_clr_task_result_i32(i64") == 2
      and rv.count("call i32 @kolt_clr_task_release(i64") == 2
      and rv.count("add i32 %seed") == 2
      and rv.count("call i32 @kolt_clr_task_is_completed(i64") == 1
      and "await1.Register:" in rv and "resume.after_suspend:" in rv
      and "store i32" in rv and "i64 16" in rv)
check("ir-step30-probes-inside-coroutine",
      "declare void @kolt_clr_coro_probe_before(i8*)" in ir
      and "declare void @kolt_clr_coro_probe_after(i8*)" in ir
      and rv.find("call void @kolt_clr_coro_probe_before(i8* %tok)") >= 0
      and rv.find("call void @kolt_clr_coro_probe_before(i8* %tok)") < rv.find("call i8 @llvm.coro.suspend(token %save, i1 false)")
      and rv.find("resume.after_suspend:") < rv.find("call void @kolt_clr_coro_probe_after(i8* %tok)") < rv.find("call i32 @kolt_clr_task_result_i32(i64", rv.find("call i8 @llvm.coro.suspend(token %save, i1 false)")))
caller_ramp = section8(ir, "caller.coro")
check("ir-caller-ramp", "call i8* @readValue.coro(i32 %seed, i8* %tok)" in caller_ramp
      and "llvm.coro.done" in caller_ramp and "llvm.coro.suspend(token %save" in caller_ramp
      and "i64 20" in caller_ramp)
caller_wrap = section8(ir, "caller")
check("ir-caller-wrapper-token", "@kolt_clr_token_create()" in caller_wrap
      and "call i8* @caller.coro(i32 %seed, i8* %tok)" in caller_wrap)
def _cmpxchg_instructions(text):
    return [ln for ln in text.splitlines() if "= cmpxchg " in ln]


claim = section8(ir, "kolt_token_try_claim_resume")
check("ir-single-cmpxchg-instruction", len(_cmpxchg_instructions(ir)) == 1,
      f"count={len(_cmpxchg_instructions(ir))}")
check("ir-claim-function-shape",
      "define internal i32 @kolt_token_try_claim_resume(i8* %tok, i32 %origin)" in ir
      and claim.count("load atomic i32") == 2
      and "i64 32" in claim and "i64 36" in claim
      and len(_cmpxchg_instructions(claim)) == 1
      and "cmpxchg i32* %rcq, i32 0, i32 1 seq_cst seq_cst" in claim
      and claim.count("call void @llvm.coro.resume(i8*") == 2
      and "i64 24" in claim and "i64 40" in claim and "i64 44" in claim
      and "@kolt_clr_resume_trace(i32 4" in claim and "@kolt_clr_resume_trace(i32 5" in claim
      and "@kolt_clr_resume_trace(i32 6" in claim and "@kolt_clr_resume_trace(i32 9" in claim
      and "ret i32 -2147483647" in claim)
tramp = section8(ir, "kolt_resume_token")
check("ir-completion-entry",
      "call i32 @kolt_token_try_claim_resume(i8* %tok, i32 1)" in tramp
      and "store atomic i32 1" in tramp and "i64 32" in tramp and "fence seq_cst" in tramp
      and tramp.find("call i1 @kolt_clr_token_is_retired(i8* %tok)") >= 0
      and tramp.find("call i1 @kolt_clr_token_is_retired(i8* %tok)") < tramp.find("@kolt_clr_resume_trace(i32 1")
      and "ret i32 -2147483648" in tramp
      and tramp.count("call void @llvm.coro.resume(i8*") == 0)
ack = section8(ir, "kolt_token_ack_yield")
check("ir-ack-entry",
      "call i32 @kolt_token_try_claim_resume(i8* %tok, i32 2)" in ack
      and "store atomic i32 1" in ack and "i64 36" in ack and "fence seq_cst" in ack
      and ack.find("call i1 @kolt_clr_token_is_retired(i8* %tok)") >= 0
      and ack.find("call i1 @kolt_clr_token_is_retired(i8* %tok)") < ack.find("@kolt_clr_resume_trace(i32 11")
      and "ret i32 -2147483648" in ack
      and ack.count("call void @llvm.coro.resume(i8*") == 0)
lowered = read(STEP + "/build/migrationawait-lowered.ll")
check("lowered-probes-survive", "@kolt_clr_coro_probe_before" in lowered and "@kolt_clr_coro_probe_after" in lowered)
check("lowered-claim-protocol-survives",
      len(_cmpxchg_instructions(lowered)) == 1
      and "@kolt_token_try_claim_resume" in lowered
      and "define i32 @kolt_token_ack_yield" in lowered
      and "define i32 @kolt_token_ack_yield" in lowered.replace("define internal", "define")
      and "@kolt_clr_token_is_retired" in lowered
      and "@kolt_clr_token_retired_trace" in lowered)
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
check("ir-obtain-no-probes", "kolt_clr_coro_probe" not in obtain_sec)
nocall_cap = json.load(open(STEP + "/sensitivity/preserved/nocall/fast-capability.json",
                            encoding="utf-8"))["functions"]
check("nocall-capability-all-false",
      all(v["canSuspend"] is False for v in nocall_cap.values())
      and nocall_cap["caller"]["callees"] == ["readValue"],
      "caller propagates from readValue in both variants; only readValue await differs")

# 4. object / library symbols
_, nm_out = log_stdout("nm-migrationawait.log")
check("nm-object", "T caller" in nm_out and "T obtainTask" in nm_out
      and "T readValue.coro" in nm_out and "T caller.coro" in nm_out
      and "T kolt_resume_token" in nm_out and "T kolt_token_ack_yield" in nm_out
      and "T kolt_coro_is_done" in nm_out
      and "T kolt_coro_destroy" in nm_out
      and "U kolt_clr_reader_read_async" in nm_out
      and "U kolt_clr_task_is_completed" in nm_out
      and "U kolt_clr_task_result_i32" in nm_out
      and "U kolt_clr_task_release" in nm_out
      and "U kolt_clr_task_register_continuation" in nm_out
      and "U kolt_clr_token_create" in nm_out
      and "U kolt_clr_resume_trace" in nm_out
      and "U kolt_clr_coro_probe_before" in nm_out
      and "U kolt_clr_token_is_retired" in nm_out
      and "U kolt_clr_token_retired_trace" in nm_out
      and "U kolt_clr_coro_probe_after" in nm_out)
_, nm_lib_out = log_stdout("nm-lib-migrationawait.log")
check("nm-lib-exports", "T caller" in nm_lib_out and "T obtainTask" in nm_lib_out
      and "T kolt_resume_token" in nm_lib_out and "T kolt_token_ack_yield" in nm_lib_out
      and "T kolt_clr_token_is_retired" in nm_lib_out
      and "T kolt_clr_token_retired_trace" in nm_lib_out
      and "T kolt_clr_token_retired_claim" in nm_lib_out
      and "T kolt_clr_reader_read_async" in nm_lib_out
      and "T kolt_clr_task_register_continuation" in nm_lib_out
      and "T kolt_clr_token_create" in nm_lib_out
      and "T kolt_clr_token_release" in nm_lib_out
      and "T kolt_clr_resume_trace" in nm_lib_out
      and "T kolt_clr_coro_probe_before" in nm_lib_out
      and "T kolt_clr_coro_probe_after" in nm_lib_out
      and "T kolt_clr_set_a_tid" in nm_lib_out)
_, od_out = log_stdout("objdump-migrationawait.log")
check("objdump-calls", "<caller>:" in od_out and "<kolt_resume_token>:" in od_out and "callq" in od_out)
for nm in ("compile-migrationawait.log", "opt-verify-migrationawait-pre.log",
           "opt-lower-migrationawait.log", "opt-verify-migrationawait-lowered.log",
           "llc-migrationawait.log", "link-migrationawait.log"):
    check(f"chain-{nm}-exit0", log_exit(nm) == 0)

# 5. canonical handoff runs: after x5 (seed7 x3, seed0, seed10),
# before x3 (seed7 x2, seed0), inline x3 (seed7 x2, seed10)
def _fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def _result_field(out, key):
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    return _fld(rl, key)


def _line_starting(out, prefix):
    return next((ln for ln in out.splitlines() if ln.startswith(prefix)), "")


def _common_pending_checks(tag, name, mode, seed, expected):
    _, out = log_stdout(name)
    check(f"run-{tag}-exit0", log_exit(name) == 0)
    check(f"run-{tag}-no-fail", "CHECK_FAIL" not in out)
    check(f"run-{tag}-result",
          _result_field(out, "result") == str(expected)
          and _result_field(out, "seed") == str(seed)
          and _result_field(out, "mode") == mode
          and _result_field(out, "claim") == "1"
          and _result_field(out, "resume_count") == "1"
          and _result_field(out, "retiredResume") == "-2147483648"
          and _result_field(out, "retiredAck") == "-2147483648"
          and _result_field(out, "retiredClaim") == "1",
          _line_starting(out, "RESULT=")[:240])
    check(f"run-{tag}-exactly-once",
          out.count("CORO_PROBE_BEFORE ") == 1 and out.count("CORO_PROBE_AFTER ") == 1
          and out.count("CLR_CONTINUATION_ENTER") == 1
          and out.count("TASK_RESULT_EXTRACT ") == 1
          and out.count("TASK_QUERY_COMPLETED") == 1
          and out.count("RESUME_TRACE stage=6 ") == 1
          and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("TASK_RELEASE_CALLBACK handle=1 ret=1") == 1
          and "second=guarded" in out and "releaseCount=1" in out)
    b = _line_starting(out, "CORO_PROBE_BEFORE ")
    a = _line_starting(out, "CORO_PROBE_AFTER ")
    a_enter = _line_starting(out, "THREAD_A_ENTER")
    check(f"run-{tag}-probes-same-frame",
          _fld(b, "token") == _fld(a, "token") and _fld(b, "token") not in (None, "0x0")
          and _fld(b, "childframe") not in (None, "0x0")
          and _fld(b, "childframe") == _fld(a, "childframe")
          and _fld(b, "seq") == "1" and _fld(a, "seq") == "1"
          and _fld(b, "tid") == _fld(a_enter, "osTid")
          and _fld(a, "a_alive") == "1"
          and _result_field(out, "probeBeforeSeq") == "1"
          and _result_field(out, "probeAfterSeq") == "1"
          and _result_field(out, "aAliveAtAfter") == "1"
          and _result_field(out, "aAliveAtContinuationEnter") == "1")
    check(f"run-{tag}-bridges-single-query",
          _result_field(out, "bridgeRead") == "1"
          and _result_field(out, "bridgeIsCompleted") == "1"
          and _result_field(out, "bridgeResult") == "1"
          and _result_field(out, "bridgeRelease") == "1"
          and _result_field(out, "bridgeRegister") == "1"
          and _result_field(out, "invocations") == "1")
    check(f"run-{tag}-claim-after-ack",
          0 <= out.find("HOST_YIELD_ACK ") < out.find("RESUME_TRACE stage=6 ")
          and out.find("HOST_YIELD_ACK ") < out.find("CORO_PROBE_AFTER "))
    check(f"run-{tag}-retired-tail",
          out.find("HOST_TOKEN_RELEASE") < out.find("RESUME_TRACE stage=10 ")
          and out.find("RESUME_TRACE stage=10 ") < out.find("HOST_RETIRED_PROBE")
          and "retired_claim_before=1" in out and "retired_claim_after=1" in out
          and out.count("CORO_PROBE_AFTER ") == 1)
    return out


def _loop_checks(tag, out):
    lp = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS") and not ln.startswith("LOOP_PROGRESS_BEFORE_ACK")]
    check(f"run-{tag}-loop-progress-while-pending",
          len(lp) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in lp))
    disp = [ln for ln in out.splitlines() if ln.startswith("LOOP_DISPATCH_EXECUTED")]
    _lib = open(STEP + "/build/libhandoffawait.so", "rb").read()
    _lib_text = _lib.decode("utf-8", errors="replace")
    _payload = "kolt-step30-unrelated-work"
    _weighted = sum((i + 1) * ord(c) for i, c in enumerate(_payload))
    check(f"run-{tag}-loop-dispatch-executed",
          len(disp) == 3
          and [ln.split()[1] for ln in disp] == ["item=1", "item=2", "item=3"]
          and all("taskState=Pending" in ln for ln in disp)
          and f"label=lib-bytes length={len(_lib)} checksum={sum(_lib)}" in disp[0]
          and f"label=lib-text chars=" in disp[1] and f"lines={_lib.count(bytes([10])) + 1}" in disp[1]
          and f"label=payload-checksum length={len(_payload)} weighted={_weighted}" in disp[2],
          f"disp={disp}")


AFTER_ORDER = [
    "SUPERVISOR_START mode=after", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
    "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
    "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
    "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
    "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5 ",
    "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
    "HOST_COMPLETING_GATE", "HOST_GATE_COMPLETED", "CLR_CONTINUATION_ENTER",
    "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ", "CORO_PROBE_AFTER token=",
    "RESUME_TRACE stage=2 ", "RESUME_TRACE stage=3 ", "HOST_RESUME_OBSERVED",
    "RESUME_TRACE stage=9 ", "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE",
    "RESUME_TRACE stage=10 ", "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
BEFORE_ORDER = [
    "SUPERVISOR_START mode=before", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
    "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
    "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
    "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
    "HOST_COMPLETING_GATE_BEFORE_ACK", "HOST_GATE_COMPLETED_BEFORE_ACK",
    "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
    "CLR_CONTINUATION_DEFERRED", "HOST_DEFERRED_OBSERVED", "LOOP_PROGRESS_BEFORE_ACK",
    "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
    "CORO_PROBE_AFTER token=", "RESUME_TRACE stage=2 ", "RESUME_TRACE stage=3 ",
    "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9 ", "HOST_TRAMPOLINE_REPROBE",
    "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10 ", "HOST_RETIRED_PROBE",
    "RESULT=", "SUPERVISOR_JOINED"]
INLINE_ORDER = [
    "SUPERVISOR_START mode=inline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
    "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
    "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
    "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
    "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
    "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
    "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
    "HOST_DEFERRED_OBSERVED", "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ",
    "RESUME_TRACE stage=6 ", "CORO_PROBE_AFTER token=",
    "RESUME_TRACE stage=2 ", "RESUME_TRACE stage=3 ", "HOST_RESUME_OBSERVED",
    "RESUME_TRACE stage=9 ", "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE",
    "RESUME_TRACE stage=10 ", "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]

for label, name, seed, expected in [
    ("after-001", "run-after-001.log", 7, 42),
    ("after-002", "run-after-002.log", 7, 42),
    ("after-003", "run-after-003.log", 7, 42),
    ("after-seed0", "run-after-seed0.log", 0, 35),
    ("after-seed10", "run-after-seed10.log", 10, 45),
]:
    out = _common_pending_checks(label, name, "after", seed, expected)
    ok, detail = order_ok(out, AFTER_ORDER)
    check(f"run-{label}-order", ok, detail)
    check(f"run-{label}-origin1-deferred-ack",
          _result_field(out, "origin") == "1"
          and _result_field(out, "ack_result") == "-2147483647"
          and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0)
    _loop_checks(label, out)
    _cont = _line_starting(out, "CLR_CONTINUATION_ENTER ")
    _after = _line_starting(out, "CORO_PROBE_AFTER ")
    _before = _line_starting(out, "CORO_PROBE_BEFORE ")
    check(f"run-{label}-completion-claim-thread",
          _fld(_after, "tid") == _fld(_cont, "osTid") and _fld(_after, "tid") != _fld(_before, "tid"))

for label, name, seed, expected in [
    ("before-001", "run-before-001.log", 7, 42),
    ("before-002", "run-before-002.log", 7, 42),
    ("before-seed0", "run-before-seed0.log", 0, 35),
]:
    out = _common_pending_checks(label, name, "before", seed, expected)
    ok, detail = order_ok(out, BEFORE_ORDER)
    check(f"run-{label}-order", ok, detail)
    check(f"run-{label}-origin2-deferred-completion",
          _result_field(out, "origin") == "2"
          and _result_field(out, "ack_result") == str(expected)
          and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0
          and _fld(_line_starting(out, "HOST_DEFERRED_OBSERVED"), "continuationResult") == "-2147483647"
          and _fld(_line_starting(out, "HOST_DEFERRED_OBSERVED"), "outcome") == "1"
          and _fld(_line_starting(out, "HOST_DEFERRED_OBSERVED"), "acked") == "0"
          and _fld(_line_starting(out, "HOST_DEFERRED_OBSERVED"), "claim") == "0")

for label, name, seed, expected in [
    ("inline-001", "run-inline-001.log", 7, 42),
    ("inline-002", "run-inline-002.log", 7, 42),
    ("inline-seed10", "run-inline-seed10.log", 10, 45),
]:
    out = _common_pending_checks(label, name, "inline", seed, expected)
    ok, detail = order_ok(out, INLINE_ORDER)
    check(f"run-{label}-order", ok, detail)
    _gate = _line_starting(out, "REGISTER_INLINE_GATE_BEFORE")
    _cont = _line_starting(out, "CLR_CONTINUATION_ENTER ")
    check(f"run-{label}-inline-distinguished",
          _result_field(out, "origin") == "2"
          and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0
          and _fld(_gate, "taskCompletedBeforeGate") == "False"
          and _fld(_cont, "osTid") == _fld(_gate, "osTid")
          and out.find("TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False")
              < out.find("BRIDGE_ENTER op=register_continuation")
              < out.find("CLR_CONTINUATION_ENTER")
              < out.find("BRIDGE_EXIT op=register_continuation")
          and _fld(_line_starting(out, "HOST_YIELD_OBSERVED"), "taskState") == "Completed"
          and _fld(_line_starting(out, "HOST_YIELD_OBSERVED"), "outcome") == "1"
          and _fld(_line_starting(out, "HOST_YIELD_OBSERVED"), "acked") == "0",
          "continuation entered inline on the registration thread during the unreturned registration call")

# 5b. same-executable predicate receipts: pending traces accepted under
# their mode; fastcompleted/obtain controls rejected (exit 1)
for _tag, _expect in [("after-001", 0), ("after-seed0", 0), ("before-001", 0),
                      ("before-seed0", 0), ("inline-001", 0), ("inline-seed10", 0),
                      ("fastcompleted-001", 1), ("obtain-001", 1)]:
    check(f"predicate-receipt-{_tag}-exit{_expect}",
          log_exit(f"regression-{_tag}.log") == _expect)
_reg_summary = read(os.path.join(LOGS, "regression-handoff-summary.log"))
check("predicate-receipt-summary",
      "case=after-001 mode=after trace=run-after-001.log exit=0 expected_exit=0" in _reg_summary
      and "case=before-001 mode=before trace=run-before-001.log exit=0 expected_exit=0" in _reg_summary
      and "case=inline-001 mode=inline trace=run-inline-001.log exit=0 expected_exit=0" in _reg_summary
      and "case=fastcompleted-001 mode=after trace=run-fastcompleted-001.log exit=1 expected_exit=1" in _reg_summary
      and "case=obtain-001 mode=after trace=run-obtain-001.log exit=1 expected_exit=1" in _reg_summary)
_, _fc5b = log_stdout("run-fastcompleted-001.log")
check("predicate-rejects-fastcompleted-result42",
      "CORO_PROBE_BEFORE" not in _fc5b and "result=42" in _fc5b,
      "completed fast path yields 42 with no probes/claim: predicate fails on structure, not result")

# 6. obtain-only control in the same module (pending fixture; no query/extract/token)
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

# 7. completed fast-path control: same module, no registration/trampoline
_, fc_out = log_stdout("run-fastcompleted-001.log")
ok_fc, det_fc = order_ok(fc_out, [
    "CALLBACK_AFTER_READER invocations=1 handle=1 taskId=1 completed=True status=RanToCompletion",
    "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=True status=RanToCompletion queries=1",
    "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35",
    "HOST_AFTER_GENERATED_RETURN parent=0x",
    "HOST_FASTCOMPLETED_OBSERVED handle=1",
    "parentDone=1 childDone=1 tokenDone=1",
    "outcome=0 acked=0 claim=0 bridgeRegister=0 continuationEnter=0 tokenResult=42",
    "HOST_DESTROY_BOTH",
    "HOST_TOKEN_RELEASE",
    "RESUME_TRACE stage=10 ",
    "HOST_RETIRED_PROBE",
    "retired_claim_before=0 retired_claim_after=0",
    "RESULT=OK ",
])
check("fastcompleted-exit0", log_exit("run-fastcompleted-001.log") == 0)
check("fastcompleted-order", ok_fc, det_fc)
check("fastcompleted-no-registration-no-claim",
      "op=register_continuation" not in fc_out
      and "RESUME_TRACE stage=1 " not in fc_out and "RESUME_TRACE stage=4 " not in fc_out
      and "RESUME_TRACE stage=5 " not in fc_out and "RESUME_TRACE stage=6 " not in fc_out
      and "RESUME_TRACE stage=9 " not in fc_out and "RESUME_TRACE stage=11 " not in fc_out
      and fc_out.count("RESUME_TRACE stage=10 ") == 2
      and "CLR_CONTINUATION_ENTER" not in fc_out and "CONTINUATION_REGISTERED" not in fc_out
      and "CORO_PROBE" not in fc_out)

# 8. glue shape: single Reader call site, one ContinueWith registration,
# direct native trampoline call, no wait/poll/scheduler constructs
host_src = read(STEP + "/host/Program.cs")
bridge_src = read(STEP + "/bridge/bridge.c")
check("single-managed-call-site",
      host_src.count("Task<int> task = Reader.ReadAsync();") == 1)
check("bridge-no-clr-call", "Reader.ReadAsync()" not in bridge_src
      and "InteropProbe" not in bridge_src)
check("loop-dispatch-queue-pump-in-host-source",
      "workQueue.Dequeue()" in host_src and "LOOP_DISPATCH_EXECUTED" in host_src
      and "File.ReadAllBytes(libPath)" in host_src
      and host_src.find("HOST_ACK_RETURN") < host_src.find("workQueue.Dequeue()")
      and host_src.find("workQueue.Dequeue()") < host_src.find("HOST_GATE_COMPLETED"))
check("one-continuewith-registration",
      host_src.count(".ContinueWith(") == 1
      and "TaskContinuationOptions.ExecuteSynchronously" in host_src
      and "TaskScheduler.Default" in host_src)
check("direct-trampoline-call",
      'NativeLibrary.GetExport(lib, "kolt_resume_token")' in host_src
      and 'NativeLibrary.GetExport(lib, "kolt_token_ack_yield")' in host_src
      and "_resumeToken(token)" in host_src and "_ackYield(token)" in host_src
      and "DeferredSentinel" in host_src and "RetiredSentinel" in host_src)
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
      and "kolt_clr_token_is_retired" in bridge_src
      and "kolt_clr_token_retired_trace" in bridge_src
      and "kolt_clr_token_retired_claim" in bridge_src
      and "g_retired_tokens" in bridge_src
      and "_Exit(87)" not in bridge_src)
check("bridge-retired-trace-never-dereferences",
      "never dereferences" in bridge_src
      and "RESUME_TRACE stage=10" in bridge_src)
check("no-libuv-or-scheduler-in-step30-glue",
      "uv_" not in host_src and "uv_" not in bridge_src
      and "Scheduler" not in bridge_src.replace("TaskScheduler", ""))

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
      and "kolt_clr_task_register_continuation" in sens_call_ir
      and "llvm.coro.suspend" in sens_call_ir
      and "kolt_clr_task_is_completed" not in sens_nocall_ir
      and "llvm.coro" not in sens_nocall_ir)

# 10. integer slice through new compiler
int_summary = read(os.path.join(LOGS, "int-summary.log"))
for frag in ["result='19' expected='19' match=True",
             "result='-7' expected='-7' match=True",
             "result='51' expected='51' match=True",
             "result='11' expected='11' match=True"]:
    check(f"int-{frag[:18]}", frag in int_summary)

# 11. unsupported + binding failures recorded (8 samples + 2 binding)
unsup = read(os.path.join(LOGS, "unsupported-summary.log"))
rows = [ln for ln in unsup.splitlines() if ln.startswith("sample=")]
check("unsupported-count", len(rows) == 10, f"rows={len(rows)}")
check("unsupported-all-rejected",
      all("exit=1" in r and "diagnostic_ok=True" in r and "output_exists_after=False" in r for r in rows))

# 12. preserved failed runs (present only if a failure actually occurred;
# vacuous absence is not asserted as a pass for fresh development failures)
_fx = os.path.join(LOGS, "first-failed")
if os.path.isdir(_fx):
    for _fn in sorted(os.listdir(_fx)):
        check(f"preserved-failure-{_fn}", os.path.isfile(os.path.join(_fx, _fn)))
else:
    check("preserved-failure-dir-absent-no-failure-recorded", True,
          "step30/logs/first-failed absent: no failed run was recorded in this development pass")

# 13. compat logs
for name in ("compat-step30.log", "task-start-compat-step30.log"):
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))

passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
with open(os.path.join(LOGS, "verify-step30.log"), "w", encoding="utf-8") as fh:
    for label, ok, detail in results:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"verify {passed}/{total} PASS\n")
print(f"verify {passed}/{total} PASS")
sys.exit(0 if passed == total else 1)
