#!/usr/bin/env python3
"""Step 60 independent verifier: recomputes verdict-relevant facts from
preserved logs and artifacts only (no candidate rerun). Exit 0 iff all
checks pass. Writes logs/verify-step60.log.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step60"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
HEAD_EXPECTED = "4d27e92b15f1a932bd9c0fc2305a406193eaf0d5"
PLAN_SHA = "d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb"
FAULT_RESULT = "-987654321"
CANCEL_RESULT = "-987654322"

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


def log_parts(name):
    text = read(os.path.join(LOGS, name))
    m = re.search(r"^exit=(\d+)$", text, re.M)
    rc = int(m.group(1)) if m else None
    ms = re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
    out = ms.group(1) if ms else ""
    err = text.split("--- stderr ---\n", 1)[1] if "--- stderr ---\n" in text else ""
    return rc, out, err


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def order_ok(text, markers):
    idx = []
    for mk in markers:
        i = text.find(mk)
        if i < 0:
            return False, f"missing {mk!r}"
        idx.append(i)
    return idx == sorted(idx), f"indices={idx}"


def cmpxchg_count(ir):
    n = 0
    for ln in ir.splitlines():
        s = ln.strip()
        if s.startswith(";"):
            continue
        if "cmpxchg i32*" in s:
            n += 1
    return n


# 1. identity / preservation pins
check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step60-boundary.md") == PLAN_SHA)
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.strip()
check("git-head", head == HEAD_EXPECTED, head)
branch = subprocess.run(["git", "branch", "--show-current"], cwd=WT,
                        capture_output=True, text=True).stdout.strip()
check("git-branch", branch == "experiment/104-105-native-async", branch)
PINS = {
    "step36": (WT + "/.pdca/issue-104-105/rv1/step36", {
        "compiler/kolt_own_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
        "observation-step36.md": "3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73",
        "bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
        "host/Program.cs": "1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    }),
    "step35": (WT + "/.pdca/issue-104-105/rv1/step35", {
        "compiler/kolt_gc_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step35.md": "62ff445c5754751d68317855f22c729da25f1ea3488653d4dbe69dff3c8ed9a7",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    }),
    "step34": (WT + "/.pdca/issue-104-105/rv1/step34", {
        "compiler/kolt_late_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step34.md": "2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    }),
    "step33": (WT + "/.pdca/issue-104-105/rv1/step33", {
        "compiler/kolt_race_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step33.md": "ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873",
        "fixture-race/Reader.cs": "ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
    }),
    "step32": (WT + "/.pdca/issue-104-105/rv1/step32", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    }),
    "step31": (WT + "/.pdca/issue-104-105/rv1/step31", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
        "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
    }),
    "step30": (WT + "/.pdca/issue-104-105/rv1/step30", {
        "compiler/kolt_handoff_native.py": "333996acd993391860449edae7c8d0665f88ce262b0bea19400478ab060f786b",
        "observation-step30.md": "5745cdafd8e270ced0f056e872bbeb353c4aee7fe497f71d692051002f39f24e",
        "bridge/bridge.c": "8a802f9a3c70ad13f0a5cbc760ec04260e7faa7273d3ba0fa80e1a686e2d55d8",
        "host/Program.cs": "8ca39b8373641ee65e0d6d0a7696a05712c0d78146d25f15927994bab02d0de5",
        "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
        "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
        "fixture-inline/Reader.cs": "f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27",
    }),
    "step29": (WT + "/.pdca/issue-104-105/rv1/step29", {
        "compiler/kolt_migration_native.py": "e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306",
        "observation-step29.md": "68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875",
    }),
    "step28": (WT + "/.pdca/issue-104-105/rv1/step28", {
        "compiler/kolt_pending_native.py": "eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
        "observation-step28.md": "83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
    }),
    "step27": (WT + "/.pdca/issue-104-105/rv1/step27", {
        "compiler/kolt_fastawait_native.py": "b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
        "observation-step27.md": "eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
    }),
    "step26": (WT + "/.pdca/issue-104-105/rv1/step26", {
        "compiler/kolt_task_native.py": "0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537",
        "observation-step26.md": "688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
    }),
    "step25": (WT + "/.pdca/issue-104-105/rv1/step25", {
        "compiler/kolt_native.py": "55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
        "observation-step25.md": "9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
    }),
    "step24": (WT + "/.pdca/issue-104-105/rv1/step24", {
        "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
        "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
    }),
}
for step, (base, pins) in PINS.items():
    for rel, expected in pins.items():
        p = os.path.join(base, rel)
        check(f"{step}-pin-{rel}", os.path.isfile(p) and sha(p) == expected)

identity = read(os.path.join(LOGS, "env-tool-identity.log")) if os.path.isfile(os.path.join(LOGS, "env-tool-identity.log")) else ""
check("env-identity-no-pin-mismatch", "match=False" not in identity and "match=True" in identity)
check("env-identity-plan-sha", f"plan_sha256={PLAN_SHA}" in identity)

# 2. metadata: resolved identity across completed/pending/fault/cancel/step24 assemblies
def resolved(logname):
    _, out, _ = log_parts(logname)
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
    return (kind, name, ns, blob[12:14],
            "MethodIsStatic=True" in out, "MethodGenericParameterCount=0" in out)


for tag, logname in [("completed", "metadata-inspector-completed.log"),
                     ("pending", "metadata-inspector-pending.log"),
                     ("fault", "metadata-inspector-fault.log"),
                     ("cancel", "metadata-inspector-cancel.log"),
                     ("race", "metadata-inspector-race.log"),
                     ("step24", "metadata-inspector-step24.log")]:
    r = resolved(logname)
    check(f"metadata-{tag}-resolved",
          r == (1, "Task`1", "System.Threading.Tasks", "08", True, True), str(r))

# source binding
check("kolt-source-sha",
      sha(STEP + "/samples/migrationawait.kolt") ==
      "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4")
fault_fixture = read(STEP + "/fixture-fault/Reader.cs")
check("fixture-faultpending", "FaultPending" in fault_fixture
      and "TrySetException" in fault_fixture
      and 'InvalidOperationException("kolt-step31-fixture-fault")' in fault_fixture
      and "RunContinuationsAsynchronously" in fault_fixture)
check("fixture-readasync-decl", "public static Task<int> ReadAsync()" in fault_fixture)
cancel_fixture = read(STEP + "/fixture-cancel/Reader.cs")
check("fixture-cancel-request", "RequestCancelPending" in cancel_fixture
      and "cts.Cancel()" in cancel_fixture
      and "TrySetCanceled(cts.Token)" in cancel_fixture
      and "IsCanceled" in cancel_fixture
      and "RunContinuationsAsynchronously" in cancel_fixture)
check("fixture-cancel-readasync-decl", "public static Task<int> ReadAsync()" in cancel_fixture)
check("fixture-cancel-no-result-access", ".Result" not in cancel_fixture)
race_fixture = read(STEP + "/fixture-race/Reader.cs")
check("fixture-race-readasync-decl", "public static Task<int> ReadAsync()" in race_fixture)
check("fixture-race-attempts",
      "RaceCompletePending" in race_fixture and "RaceCancelPending" in race_fixture
      and "ArmRace" in race_fixture and "TrySetResult" in race_fixture
      and "TrySetCanceled(cts.Token)" in race_fixture and "cts.Cancel()" in race_fixture
      and "RunContinuationsAsynchronously" in race_fixture)
check("fixture-race-gates",
      "_successEntered" in race_fixture and "_cancelCallbackEntered" in race_fixture
      and "_cancelCallbackRelease" in race_fixture and "_successGateRelease" in race_fixture
      and "RACE_ATTEMPT_ENTER" in race_fixture and "Interlocked.Increment(ref _raceSeq)" in race_fixture
      and 'gate=blocked_before_try' in race_fixture)
check("fixture-race-no-result-access", ".Result" not in race_fixture)

host = read(STEP + "/host/Program.cs")
check("host-fault-sentinel", "FaultSentinel = -987654321" in host and "ExpectedFaultCode = 31031" in host)
check("host-cancel-sentinel", "CancelSentinel = -987654322" in host and "ExpectedCancelCode = 32031" in host)
i_res = host.find("private static int OnResultCallback")
i_fq = host.find("private static int OnIsFaultedCallback", i_res)
res_region = host[i_res:i_fq] if i_res >= 0 and i_fq > i_res else ""
check("host-result-guard-before-result",
      "TASK_RESULT_FAULTED_GUARD" in res_region
      and res_region.find("TASK_RESULT_FAULTED_GUARD") < res_region.find("e.Task.Result"))
check("host-result-cancel-guard-before-result",
      "TASK_RESULT_CANCELED_GUARD" in res_region
      and res_region.find("TASK_RESULT_CANCELED_GUARD") < res_region.find("e.Task.Result"))
i_fc = host.find("private static int OnFaultCodeCallback", i_fq)
i_rel = host.find("private static int OnReleaseCallback", i_fc)
fc_region = host[i_fc:i_rel] if i_fc >= 0 and i_rel > i_fc else ""
check("host-faultcode-never-result", "TASK_FAULT_EXTRACT" in fc_region and "e.Task.Result" not in fc_region)
i_cc = host.find("private static int OnCancelCodeCallback", i_fc)
cc_region = host[i_cc:i_rel] if 0 <= i_fc < i_cc < i_rel else ""
check("host-cancelcode-never-result", "TASK_CANCEL_EXTRACT" in cc_region and "e.Task.Result" not in cc_region and "e.Task.Exception" not in cc_region)
check("host-no-inline-before-modes", '"before"' not in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and '"inline"' not in host.split("IsPendingMode")[1].split("ThreadId")[0])
check("host-cancel-mode-pending", '"cancel"' in host.split("IsPendingMode")[1].split("ThreadId")[0])
check("host-race-modes", '"race-success"' in host and '"race-cancel"' in host
      and "HOST_RACE_REQUESTING" in host and "HOST_RACE_JOINED" in host
      and "Reader.RaceCompletePending(35)" in host and "Reader.RaceCancelPending()" in host
      and "#if RACE_FIXTURE" in host and "race-success-thread" in host and "race-cancel-thread" in host)

cap = json.load(open(BUILD + "/ownawait-capability.json", encoding="utf-8"))
check("capability-direct-await",
      cap["functions"]["readValue"]["directAwait"] is True
      and cap["functions"]["readValue"]["canSuspend"] is True
      and cap["functions"]["caller"]["canSuspend"] is True
      and cap["functions"]["obtainTask"]["canSuspend"] is False)

# 3. IR static facts (pre-lowering and lowered)
ir = read(BUILD + "/migrationawait.ll")
check("ir-declares-fault-ops",
      "declare i32 @kolt_clr_task_is_faulted(i64)" in ir
      and "declare i32 @kolt_clr_task_fault_code(i64)" in ir)
check("ir-declares-cancel-ops",
      "declare i32 @kolt_clr_task_is_canceled(i64)" in ir
      and "declare i32 @kolt_clr_task_cancel_code(i64)" in ir)
check("ir-single-cmpxchg", cmpxchg_count(ir) == 1, f"count={cmpxchg_count(ir)}")
i_succ = ir.find("resume.after_success:")
i_fault = ir.find("resume.after_fault:")
i_cancel = ir.find("resume.after_cancel:")
i_final = ir.find("final_suspend:", i_cancel)
succ_block = ir[i_succ:i_fault] if 0 <= i_succ < i_fault else ""
fault_block = ir[i_fault:i_cancel] if 0 <= i_fault < i_cancel else ""
cancel_block = ir[i_cancel:i_final] if 0 <= i_cancel < i_final else ""
check("ir-success-branch-extracts", "@kolt_clr_task_result_i32" in succ_block
      and "@kolt_clr_task_fault_code" not in succ_block)
check("ir-fault-branch-no-result", "@kolt_clr_task_fault_code" in fault_block
      and "@kolt_clr_task_result_i32" not in fault_block
      and "@kolt_clr_task_release" in fault_block)
check("ir-fault-outcome-stores",
      "store i32 2," in fault_block and "store i32 -987654321," in fault_block
      and "i64 72" in fault_block and "i64 76" in fault_block and "i64 80" in fault_block and "i64 16" in fault_block)
check("ir-cancel-branch-no-result", "@kolt_clr_task_cancel_code" in cancel_block
      and "@kolt_clr_task_result_i32" not in cancel_block
      and "@kolt_clr_task_fault_code" not in cancel_block
      and "@kolt_clr_task_release" in cancel_block)
check("ir-cancel-outcome-stores",
      "store i32 3," in cancel_block and "store i32 -987654322," in cancel_block
      and "store i32 1," in cancel_block
      and "i64 72" in cancel_block and "i64 76" in cancel_block
      and "i64 80" in cancel_block and "i64 16" in cancel_block)
check("ir-fault-branch-before-final", 0 < i_succ < i_fault < i_cancel < i_final)
check("ir-resume-queries-canceled-first",
      ir.find("@kolt_clr_task_is_canceled(i64", ir.find("resume.after_suspend:"))
      < ir.find("@kolt_clr_task_is_faulted(i64", ir.find("resume.after_suspend:"))
      < ir.find("@kolt_clr_task_result_i32(i64", i_succ))
lowered = read(BUILD + "/migrationawait-lowered.ll")
check("lowered-single-cmpxchg", cmpxchg_count(lowered) == 1, f"count={cmpxchg_count(lowered)}")
check("lowered-fault-ops-and-sentinel",
      "@kolt_clr_task_is_faulted" in lowered and "@kolt_clr_task_fault_code" in lowered
      and "-987654321" in lowered)
check("lowered-cancel-ops-and-sentinel",
      "@kolt_clr_task_is_canceled" in lowered and "@kolt_clr_task_cancel_code" in lowered
      and "-987654322" in lowered)

# 4. fault runs
FAULT_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
               "HOST_FAULTING_GATE", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT ",
               "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultreg-seed7.log", "run-faultreg-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, FAULT_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-fault-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "fault"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault"
          and fld(rl, "outcomeKind") == "2" and fld(rl, "cancelFlag") == "0"
          and fld(rl, "cancelExtracts") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "0", rl[:220])
    check(f"{name}-fault-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "System.InvalidOperationException"
          and fld(fe, "innerMessage") == "kolt-step31-fixture-fault"
          and fld(fe, "faultCode") == "31031")
    check(f"{name}-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") == "Faulted"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Faulted")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

# 4b. cancel runs
CANCEL_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
               "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
               "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancel-seed7.log", "run-cancel-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, CANCEL_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUESTING")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancel-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancel"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648", rl[:220])
    check(f"{name}-cancel-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031")
    check(f"{name}-ack-before-cancel-same-task",
          fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0"
          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") == "Canceled"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Canceled")
    check(f"{name}-loop-retention-before-request",
          len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln
          and "claim=0" in ln and "bridgeRelease=0" in ln for ln in loop_lines))
    check(f"{name}-release-only-after-cancel-extract",
          0 <= canc_i < rel_i and out.find("HOST_CANCEL_REQUESTING") < rel_i
          and out.count("BRIDGE_ENTER op=release ") == 1)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

# 4c. race runs (step 33 credited runs)
def _race_overlap(out, winner, loser):
    lines = out.splitlines()
    bad = []
    def get(tag, who):
        lst = [ln for ln in lines if ln.startswith(tag + " ") and fld(ln, "who") == who]
        if len(lst) != 1:
            bad.append(f"{tag} who={who} count={len(lst)}")
        return lst[0] if lst else ""
    es = get("RACE_ATTEMPT_ENTER", "success")
    ec = get("RACE_ATTEMPT_ENTER", "cancel")
    ws = get("RACE_SUCCESS_TRY_RETURN" if winner == "success" else "RACE_CANCEL_TRY_RETURN", winner)
    ls = get("RACE_CANCEL_TRY_RETURN" if winner == "success" else "RACE_SUCCESS_TRY_RETURN", loser)
    def iv(line, key, tag):
        try:
            return int(fld(line, key))
        except (TypeError, ValueError):
            bad.append(f"{tag} {key} unparseable")
            return -1
    seq_es, seq_ec = iv(es, "seq", "enter-success"), iv(ec, "seq", "enter-cancel")
    seq_w, seq_l = iv(ws, "seq", "winner-try"), iv(ls, "seq", "loser-try")
    if not (seq_es < seq_w and seq_ec < seq_w):
        bad.append(f"both ENTER seqs ({seq_es},{seq_ec}) not < winner TRY_RETURN seq {seq_w}")
    if not (seq_l > seq_w):
        bad.append(f"loser TRY_RETURN seq {seq_l} not > winner seq {seq_w}")
    if fld(ws, "tryOk") != "True" or fld(ls, "tryOk") != "False":
        bad.append(f"tryOk winner={fld(ws, 'tryOk')} loser={fld(ls, 'tryOk')}")
    a_line = next((ln for ln in lines if ln.startswith("THREAD_A_ENTER")), "")
    a_tid = fld(a_line, "osTid")
    tid_s, tid_c = fld(es, "osTid"), fld(ec, "osTid")
    if len({tid_s, tid_c, a_tid}) != 3:
        bad.append(f"ENTER tids success/cancel/A={tid_s}/{tid_c}/{a_tid} not pairwise distinct")
    if fld(ws, "osTid") != fld(es if winner == "success" else ec, "osTid"):
        bad.append("winner TRY_RETURN tid != winner ENTER tid")
    if fld(ls, "osTid") != fld(ec if winner == "success" else es, "osTid"):
        bad.append("loser TRY_RETURN tid != loser ENTER tid")
    req_i = out.find("HOST_RACE_REQUESTING ")
    if req_i < 0 or out.find(es) < req_i or out.find(ec) < req_i:
        bad.append("a race ENTER precedes HOST_RACE_REQUESTING")
    return (not bad), ("; ".join(bad) if bad else f"enterSeqs={seq_es}/{seq_ec} winnerSeq={seq_w} loserSeq={seq_l} tids={tid_s}/{tid_c} aTid={a_tid}")

RACE_SUCCESS_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
                      "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
                      "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_RESULT_EXTRACT ",
                      "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
                      "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
                      "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-race-success-seed7.log", 7), ("run-race-success-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, RACE_SUCCESS_ORDER)
    ok_ov, ov_detail = _race_overlap(out, "success", "cancel")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_REQUESTING")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    ae = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    res_i = out.find("TASK_RESULT_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-success-win-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "race-success"
          and fld(rl, "result") == str(seed + 35) and fld(rl, "outcomeKind") == "0"
          and fld(rl, "outcomeCode") == "0" and fld(rl, "cancelFlag") == "0" and fld(rl, "cancelCode") == "0"
          and fld(rl, "raceSuccessRet") == "1" and fld(rl, "raceCancelRet") == "0"
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "resultExtracts") == "1" and fld(rl, "cancelExtracts") == "0" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "bridgeResult") == "1" and fld(rl, "bridgeCancelCode") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648", rl[:220])
    check(f"{name}-race-overlap", ok_ov, ov_detail)
    check(f"{name}-ack-before-race-same-task",
          fld(ae, "acked") == "1" and fld(ae, "outcome") == "0" and fld(ae, "claim") == "0"
          and fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0" and fld(req, "acked") == "1"
          and fld(req, "intendedWinner") == "success"
          and fld(gate, "winnerRet") == "1" and fld(gate, "loserRet") == "0"
          and fld(gate, "taskStatus") == "RanToCompletion"
          and fld(cont, "antecedentStatus") == "RanToCompletion")
    check(f"{name}-cancel-callback-gate-evidence",
          out.count("RACE_CANCEL_CALLBACK_ENTER ") == 1
          and "callbackReleased=True" in out
          and out.count("RACE_SUCCESS_GATE_RELEASED ") == 1)
    check(f"{name}-result-extract-binding",
          out.count("TASK_RESULT_EXTRACT ") == 1 and "result=35" in out
          and out.count("TASK_CANCEL_EXTRACT ") == 0 and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(rl, "raceSuccessOsTid") not in (None, fld(rl, "raceCancelOsTid"), fld(rl, "aTid")))
    check(f"{name}-release-only-after-result-extract",
          0 <= res_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

RACE_CANCEL_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
                     "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
                     "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
                     "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
                     "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
                     "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-race-cancel-seed7.log", 7), ("run-race-cancel-seed10.log", 10)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, RACE_CANCEL_ORDER)
    ok_ov, ov_detail = _race_overlap(out, "cancel", "success")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_REQUESTING")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_RACE_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    ae = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancel-win-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "race-cancel"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3" and fld(rl, "faultCode") == "32031"
          and fld(rl, "cancelFlag") == "1" and fld(rl, "cancelCode") == "32031"
          and fld(rl, "raceSuccessRet") == "0" and fld(rl, "raceCancelRet") == "1"
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648", rl[:220])
    check(f"{name}-race-overlap", ok_ov, ov_detail)
    check(f"{name}-ack-before-race-same-task",
          fld(ae, "acked") == "1" and fld(ae, "outcome") == "0" and fld(ae, "claim") == "0"
          and fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0" and fld(req, "acked") == "1"
          and fld(req, "intendedWinner") == "cancel"
          and fld(gate, "winnerRet") == "1" and fld(gate, "loserRet") == "0"
          and fld(gate, "taskStatus") == "Canceled"
          and fld(cont, "antecedentStatus") == "Canceled")
    check(f"{name}-success-gate-evidence",
          out.count("RACE_SUCCESS_GATE_RELEASED ") == 1
          and "gateReleased=True" in out
          and out.count("RACE_CANCEL_GATE_RELEASED ") == 1
          and "successEntered=True" in out)
    check(f"{name}-cancel-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(rl, "raceSuccessOsTid") not in (None, fld(rl, "raceCancelOsTid"), fld(rl, "aTid")))
    check(f"{name}-release-only-after-cancel-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1
          and out.find("HOST_RACE_REQUESTING ") < rel_i)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

# 4d. late-callback runs (step 34 credited runs) + static retired-first facts
check("host-late-mode",
      '"late"' in host and "HOST_LATE_TEARDOWN_BEGIN" in host
      and "HOST_LATE_COMPLETING_GATE" in host and "HOST_LATE_OBSERVED" in host
      and "_lateEvent" in host and "CLR_CONTINUATION_IDENTITY" in host
      and "Reader.CompletePending(35)" in host)
check("host-gc-mode",
      '"gc"' in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and "HOST_GC_BEGIN" in host and "HOST_GC_COLLECT_RETURNED" in host
      and "HOST_GC_COMPLETE_CONFIRMED" in host and "HOST_GC_COMPLETING_GATE" in host
      and "GC.Collect(2, GCCollectionMode.Forced, true, true)" in host
      and "GC.WaitForPendingFinalizers()" in host
      and "GC.CollectionCount(2)" in host and "GC.GetTotalMemory(false)" in host
      and "AllocateGcGarbage" in host and "_gcTaskObj" in host
      and "Reader.CompletePending(35)" in host)
_i_gb = host.find("HOST_GC_BEGIN")
_i_gf = host.find("HOST_GC_FORCING")
_i_gcoll = host.find("GC.Collect(2, GCCollectionMode.Forced, true, true)", _i_gb)
_i_gret = host.find("HOST_GC_COLLECT_RETURNED")
_i_ggc = host.find("HOST_GC_COMPLETING_GATE")
_i_gcomp = host.find("cret = Reader.CompletePending(35);", _i_gb)
_i_acksrc = host.find("ackResult = _ackYield(token);")
_i_loopsrc = host.find("LOOP_DISPATCH_EXECUTED")
check("host-gc-source-order",
      0 < _i_acksrc < _i_loopsrc < _i_gb < _i_gf < _i_gcoll < _i_gret < _i_ggc < _i_gcomp,
      f"indices ack/loop/gcbegin/forcing/collect/returned/gate/complete={_i_acksrc}/{_i_loopsrc}/{_i_gb}/{_i_gf}/{_i_gcoll}/{_i_gret}/{_i_ggc}/{_i_gcomp}")
_gseg = host[_i_gb:_i_gcomp] if 0 < _i_gb < _i_gcomp else ""
check("host-gc-no-gate-or-cleanup-before-collect-returns",
      "CompletePending" not in host[_i_gb:_i_gcoll]
      and "coroDestroy" not in _gseg and "tokenRelease(token)" not in _gseg
      and "ReleaseHandle(handle)" not in _gseg)
check("host-own-mode",
      '"own-resume"' in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and '"own-teardown"' in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and "HOST_OWN_BEGIN" in host and "OWN_TEARDOWN_ATTEMPT_ENTER" in host
      and "OWN_CALLBACK_ATTEMPT_ENTER" in host and "OWN_RESUME_INSIDE_ENTER" in host
      and "HOST_OWN_TEARDOWN_JOINED" in host and "HOST_OWN_OBSERVED" in host
      and "kolt_clr_token_ownership_close_for_teardown" in host
      and "kolt_clr_token_ownership_wait_resume_done" in host
      and "kolt_clr_token_ownership_state" in host
      and "_ownTeardownComplete" in host and "_ownCallbackInside" in host)
_i_ic = host.find("private static int OnIsCanceledCallback")
_i_irel = host.find("private static int OnReleaseCallback", _i_ic)
_icseg = host[_i_ic:_i_irel] if 0 <= _i_ic < _i_irel else ""
check("host-own-resume-inside-gate",
      '"own-resume"' in _icseg and "OWN_RESUME_INSIDE_ENTER" in _icseg
      and 0 < _icseg.find("OWN_RESUME_INSIDE_ENTER") < _icseg.find("_ownTeardownWaiting.Wait")
      and 0 < _icseg.find("_ownCallbackInside?.Set()") < _icseg.find("_ownTeardownWaiting.Wait"))
_i_regc = host.find("private static int OnRegisterContinuationCallback")
_i_regc_end = host.find("private static string QueryState", _i_regc)
_regseg = host[_i_regc:_i_regc_end] if 0 <= _i_regc < _i_regc_end else ""
check("host-own-teardown-callback-hold-before-trampoline",
      '"own-teardown"' in _regseg and "OWN_CALLBACK_ATTEMPT_ENTER" in _regseg
      and 0 < _regseg.find("OWN_CALLBACK_ATTEMPT_ENTER") < _regseg.find("_ownTeardownComplete.Wait")
      < _regseg.find("int r = _resumeToken(token);"))
_i_ob = host.find("HOST_OWN_BEGIN")
_i_tdstart = host.find("ownTeardownThread.Start();", _i_ob)
_i_owncomp = host.find("cret = Reader.CompletePending(35);", _i_ob)
_i_owndc = host.find("HOST_OWN_DESTROY_CHILD")
_i_owntc = host.find("HOST_OWN_TEARDOWN_COMPLETE")
_i_ownset = host.find("_ownTeardownComplete?.Set();", _i_ob)
_ownseg = host[_i_ob:_i_ownset] if 0 < _i_ob < _i_ownset else ""
check("host-own-branch-source-order",
      0 < _i_ob < _i_tdstart < _i_owncomp < _i_owndc < _i_owntc < _i_ownset
      and "kolt_clr_token_ownership_close_for_teardown" in host
      and "_ownershipCloseFn(token)" in _ownseg
      and "_ownershipWaitFn(token)" in _ownseg
      and "coroDestroy(childHdl)" in _ownseg and "coroDestroy(parentHdl)" in _ownseg
      and "tokenRelease(token)" in _ownseg and "ReleaseHandle(handle)" in _ownseg
      and "_ownTeardownWon?.Set();" in _ownseg,
      f"indices ownbegin/tdstart/complete/destroy/teardowncomplete/set={_i_ob}/{_i_tdstart}/{_i_owncomp}/{_i_owndc}/{_i_owntc}/{_i_ownset}")
check("host-gcoverlap-mode",
      '"gc-own-resume"' in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and "HOST_GCOVERLAP_OBSERVED" in host and "HOST_GCOVERLAP_FORCING" in host
      and "HOST_GCOVERLAP_COLLECT_RETURNED" in host and "HOST_GCOVERLAP_CONFIRMED" in host
      and "_gcOverlapRelease" in host and "_ownTeardownReturned" in host
      and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 4
      and host.count("AllocateGcGarbage()") >= 2)
_i_ic59 = host.find("private static int OnIsCanceledCallback")
_i_irel59 = host.find("private static int OnReleaseCallback", _i_ic59)
_icseg59 = host[_i_ic59:_i_irel59] if 0 <= _i_ic59 < _i_irel59 else ""
check("host-gcoverlap-callback-hold",
      '"gc-own-resume"' in _icseg59 and "_gcOverlapRelease.Wait" in _icseg59
      and 0 < _icseg59.find("OWN_RESUME_INSIDE_ENTER") < _icseg59.find("_gcOverlapRelease.Wait")
      and 0 < _icseg59.find("_ownCallbackInside?.Set()") < _icseg59.find("_gcOverlapRelease.Wait")
      and "_overlapGcCompleted" in _icseg59)
_i_go59 = host.find("HOST_GCOVERLAP_OBSERVED")
_i_gcoll59 = host.find("GC.Collect(2, GCCollectionMode.Forced, true, true)", _i_go59)
_i_gset59 = host.find("_gcOverlapRelease?.Set();", _i_go59)
check("host-gcoverlap-source-order",
      0 < _i_go59 < _i_gcoll59 < _i_gset59
      and "HOST_GCOVERLAP_COLLECT_RETURNED" in host[_i_go59:_i_gset59],
      f"indices observed/collect/set={_i_go59}/{_i_gcoll59}/{_i_gset59}")
_i_relcb59 = host.find("private static int OnReleaseCallback")
_i_reg59 = host.find("private static int OnRegisterContinuationCallback", _i_relcb59)
_relseg59 = host[_i_relcb59:_i_reg59] if 0 <= _i_relcb59 < _i_reg59 else ""
check("host-gcoverlap-deferred-release-callback",
      '"gc-own-resume"' in _relseg59 and "TASK_RELEASE_CALLBACK_DEFERRED" in _relseg59
      and "_gcOverlapHandleDeferred = true;" in _relseg59
      and 0 < _relseg59.find("TASK_RELEASE_CALLBACK_DEFERRED") < _relseg59.find("int ret = ReleaseHandle(id);"))
_i_join59 = host.find("HOST_OWN_TEARDOWN_JOINED")
_i_hrel59 = host.find("HOST_GCOVERLAP_HANDLE_RELEASE", _i_join59)
check("host-gcoverlap-handle-release-after-join",
      0 < _i_join59 < _i_hrel59
      and "ReleaseHandle(handle)" in host[_i_join59:_i_hrel59 + 200],
      f"indices joined/handle_release={_i_join59}/{_i_hrel59}")
check("host-gctown-mode",
      '"gc-own-teardown"' in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and "HOST_GCTEARDOWN_OBSERVED" in host and "HOST_GCTEARDOWN_FORCING" in host
      and "HOST_GCTEARDOWN_COLLECT_RETURNED" in host and "HOST_GCTEARDOWN_CONFIRMED" in host
      and "HOST_GCTEARDOWN_OUTCOME" in host and "OWN_CALLBACK_GC_OBSERVED" in host
      and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 4)
_i_reg60 = host.find("private static int OnRegisterContinuationCallback")
_i_reg60_end = host.find("private static string QueryState", _i_reg60)
_regseg60 = host[_i_reg60:_i_reg60_end] if 0 <= _i_reg60 < _i_reg60_end else ""
check("host-gctown-callback-hold-and-gc-observed-before-trampoline",
      '"gc-own-teardown"' in _regseg60 and "OWN_CALLBACK_ATTEMPT_ENTER" in _regseg60
      and "OWN_CALLBACK_GC_OBSERVED" in _regseg60
      and 0 < _regseg60.find("OWN_CALLBACK_ATTEMPT_ENTER") < _regseg60.find("_ownTeardownComplete.Wait")
      < _regseg60.find("OWN_CALLBACK_GC_OBSERVED") < _regseg60.find("int r = _resumeToken(token);")
      and "_overlapGcCompleted" in _regseg60)
_i_won60 = host.find("HOST_OWN_TEARDOWN_WON_OBSERVED")
_i_obs60 = host.find("HOST_GCTEARDOWN_OBSERVED", _i_won60)
_i_gcoll60 = host.find("GC.Collect(2, GCCollectionMode.Forced, true, true)", _i_obs60)
_i_dc60 = host.find("HOST_OWN_DESTROY_CHILD", _i_obs60)
_i_set60 = host.find("_ownTeardownComplete?.Set();", _i_obs60)
check("host-gctown-source-order",
      0 < _i_won60 < _i_obs60 < _i_gcoll60 < _i_dc60 < _i_set60
      and "HOST_GCTEARDOWN_COLLECT_RETURNED" in host[_i_obs60:_i_dc60]
      and "HOST_GCTEARDOWN_CONFIRMED" in host[_i_obs60:_i_dc60]
      and "coroDestroy" not in host[_i_obs60:_i_gcoll60]
      and "tokenRelease(token)" not in host[_i_obs60:_i_gcoll60]
      and 0 < host.find("_ownershipCloseFn(token)") < _i_obs60
      and "_ownTeardownReturned = 1;" in host,
      f"indices won/observed/collect/destroy/set={_i_won60}/{_i_obs60}/{_i_gcoll60}/{_i_dc60}/{_i_set60}")
_i_td = host.find("HOST_LATE_TEARDOWN_BEGIN")
_i_dc = host.find("HOST_LATE_DESTROY_CHILD")
_i_dp = host.find("HOST_LATE_DESTROY_PARENT")
_i_trel = host.find("int trelLate = tokenRelease(token);")
_i_hrel = host.find("int hrelLate = ReleaseHandle(handle);")
_i_comp = host.find("cret = Reader.CompletePending(35);", _i_td)
check("host-late-teardown-order",
      0 < _i_td < _i_dc < _i_dp < _i_trel < _i_hrel < _i_comp,
      f"indices={_i_td}/{_i_dc}/{_i_dp}/{_i_trel}/{_i_hrel}/{_i_comp}")
_i_gd = host.find("HOST_LATE_GATE_COMPLETED", _i_comp)
_seg_end = host.find("else if (gcMode)", _i_gd)
if _seg_end < 0:
    _seg_end = host.find("bool signaled;", _i_gd)
_seg_after = host[_i_gd:_seg_end] if _i_gd >= 0 and _seg_end > _i_gd else ""
check("host-late-no-destroy-or-deref-after-completion",
      _i_gd > _i_comp > 0 and "coroDestroy" not in _seg_after
      and "tokenResult(token)" not in _seg_after and "tokenClaim(token)" not in _seg_after)
check("fixture-cancel-completepending",
      "TrySetResult(value)" in cancel_fixture
      and "RunContinuationsAsynchronously" in cancel_fixture)

def _fn_body(src, sig):
    i = src.find(sig)
    if i < 0:
        return ""
    j = src.find("\n}\n", i)
    return src[i:j] if j > i else ""

bridge_src = read(STEP + "/bridge/bridge.c")
_b_ret = _fn_body(bridge_src, "int kolt_clr_token_is_retired(void *token)")
check("bridge-retired-check-pointer-only",
      "kolt_token_is_live_ptr" in _b_ret and "kolt_token_retired_index" in _b_ret
      and "->" not in _b_ret)
_b_claim = _fn_body(bridge_src, "int kolt_clr_token_retired_claim(void *token)")
check("bridge-retired-claim-pointer-only",
      "kolt_token_retired_index" in _b_claim and "->" not in _b_claim)
_b_trace = _fn_body(bridge_src, "void kolt_clr_token_retired_trace(void *token, int entry_kind)")
check("bridge-retired-trace-pointer-only",
      "RESUME_TRACE stage=10" in _b_trace and "->" not in _b_trace)
_b_rel = _fn_body(bridge_src, "int kolt_clr_token_release(void *token)")
check("bridge-token-release-retire-before-free",
      0 < _b_rel.find("kolt_token_registry_retire") < _b_rel.find("free(token)"))
_b_try = _fn_body(bridge_src, "int kolt_clr_token_ownership_try_resume(void *token)")
check("bridge-ownership-try-resume-pointer-only",
      "pthread_mutex_lock(&g_ownership_mutex)" in _b_try
      and "OWNERSHIP_RESUME_ACQUIRED" in _b_try and "OWNERSHIP_RESUME_REFUSED_CLOSED" in _b_try
      and "->" not in _b_try)
_b_rtrace = _fn_body(bridge_src, "void kolt_clr_token_ownership_refused_trace(void *token)")
check("bridge-ownership-refused-trace-pointer-only",
      "RESUME_TRACE stage=12" in _b_rtrace and "->" not in _b_rtrace)
_b_state = _fn_body(bridge_src, "int kolt_clr_token_ownership_state(void *token)")
check("bridge-ownership-state-pointer-only", "kolt_ownership_index_locked" in _b_state and "->" not in _b_state)
_b_close = _fn_body(bridge_src, "int kolt_clr_token_ownership_close_for_teardown(void *token)")
check("bridge-ownership-close-states",
      "OWNERSHIP_TEARDOWN_WON" in _b_close and "OWNERSHIP_TEARDOWN_HELD" in _b_close
      and "KOLT_OWNERSHIP_TEARDOWN_CLOSED" in _b_close and "KOLT_OWNERSHIP_RESUME_HELD" in _b_close)
_b_wait = _fn_body(bridge_src, "int kolt_clr_token_ownership_wait_resume_done(void *token)")
check("bridge-ownership-wait-cond",
      "pthread_cond_wait(&g_ownership_cond, &g_ownership_mutex)" in _b_wait
      and "OWNERSHIP_TEARDOWN_WAIT_ENTER" in _b_wait and "waited=1" in _b_wait)
_b_ownrel = _fn_body(bridge_src, "int kolt_clr_token_ownership_release_resume(void *token)")
check("bridge-ownership-release-broadcast",
      "KOLT_OWNERSHIP_RESUME_DONE" in _b_ownrel and "pthread_cond_broadcast" in _b_ownrel
      and "OWNERSHIP_RESUME_RELEASED" in _b_ownrel)
check("bridge-ownership-globals",
      "PTHREAD_RECURSIVE_MUTEX_INITIALIZER_NP" in bridge_src
      and "g_ownership_cond" in bridge_src and "g_ownership_seq" in bridge_src
      and "struct KoltOwnershipRecord" in bridge_src)
check("ir-declares-ownership-ops",
      "declare i32 @kolt_clr_token_ownership_try_resume(i8*)" in ir
      and "declare void @kolt_clr_token_ownership_refused_trace(i8*)" in ir
      and "declare i32 @kolt_clr_token_ownership_release_resume(i8*)" in ir)
_i_resume_fn = ir.find("define i32 @kolt_resume_token")
_i_ack_fn = ir.find("define i32 @kolt_token_ack_yield", _i_resume_fn)
_resume_fn = ir[_i_resume_fn:_i_ack_fn] if 0 <= _i_resume_fn < _i_ack_fn else ""
_i_owncall = _resume_fn.find("@kolt_clr_token_ownership_try_resume")
check("ir-resume-ownership-check-first",
      _i_owncall > 0 and _resume_fn.find("getelementptr") > _i_owncall
      and _resume_fn.find("load", 0, _i_owncall) < 0
      and _resume_fn.find("@kolt_token_try_claim_resume") > _i_owncall
      and _resume_fn.find("@kolt_clr_token_is_retired") < 0)
_closed_block = _resume_fn[_resume_fn.find("own.refused.closed:"):_resume_fn.find("is.retired:")] if "own.refused.closed:" in _resume_fn else ""
check("ir-resume-closed-branch-refuses-before-deref",
      "@kolt_clr_token_ownership_refused_trace" in _closed_block
      and "ret i32 -2147483648" in _closed_block
      and "@kolt_token_try_claim_resume" not in _closed_block
      and "getelementptr" not in _closed_block and "load" not in _closed_block)
_ret_block = _resume_fn[_resume_fn.find("is.retired:"):_resume_fn.find("live:")] if "is.retired:" in _resume_fn else ""
check("ir-resume-retired-branch-refuses",
      "@kolt_clr_token_retired_trace" in _ret_block
      and "ret i32 -2147483648" in _ret_block
      and "@kolt_token_try_claim_resume" not in _ret_block)
_i_claim_fn = ir.find("define internal i32 @kolt_token_try_claim_resume")
_i_claim_end = ir.find("define i32 @kolt_resume_token", _i_claim_fn)
_claim_fn = ir[_i_claim_fn:_i_claim_end] if 0 <= _i_claim_fn < _i_claim_end else ""
_fexit = _claim_fn[_claim_fn.find("finish.exit:"):_claim_fn.find("finish.result:")] if "finish.exit:" in _claim_fn else ""
_refused_block = _claim_fn[_claim_fn.find("refused:"):_claim_fn.find("claimed:")] if "refused:" in _claim_fn else ""
check("ir-claimed-path-releases-ownership",
      "@kolt_clr_token_ownership_release_resume" in _fexit
      and _fexit.find("@kolt_clr_resume_trace(i32 3") < _fexit.find("@kolt_clr_token_ownership_release_resume")
      and "@kolt_clr_token_ownership_release_resume" not in _refused_block)

LATE_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
              "HOST_LATE_TEARDOWN_BEGIN", "HOST_LATE_DESTROY_CHILD", "HOST_LATE_DESTROY_PARENT",
              "HOST_LATE_TOKEN_RELEASE", "HOST_LATE_HANDLE_RELEASE", "HOST_LATE_TEARDOWN_COMPLETE",
              "HOST_LATE_COMPLETING_GATE", "CLR_CONTINUATION_ENTER", "CLR_CONTINUATION_IDENTITY",
              "RESUME_TRACE stage=10 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
              "HOST_LATE_OUTCOME_WAIT", "HOST_LATE_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-late-seed7.log", 7), ("run-late-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, LATE_ORDER)
    def _line(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    tb = _line("HOST_LATE_TEARDOWN_BEGIN")
    dc = _line("HOST_LATE_DESTROY_CHILD")
    dp = _line("HOST_LATE_DESTROY_PARENT")
    cg = _line("HOST_LATE_COMPLETING_GATE")
    gd = _line("HOST_LATE_GATE_COMPLETED")
    cont = _line("CLR_CONTINUATION_ENTER")
    ident = _line("CLR_CONTINUATION_IDENTITY")
    s10 = _line("RESUME_TRACE stage=10 ")
    aft = _line("CLR_CONTINUATION_AFTER_TRAMPOLINE")
    obs = _line("HOST_LATE_OBSERVED")
    reg = _line("CONTINUATION_REGISTERED")
    before = _line("CORO_PROBE_BEFORE ")
    yobs = _line("HOST_YIELD_OBSERVED")
    ackret = _line("HOST_ACK_RETURN")
    tok = fld(reg, "token")
    child = fld(before, "childframe")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    trel_lines = [ln for ln in out.splitlines() if ln.startswith("TOKEN_RELEASE ")]
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-late-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "late"
          and fld(rl, "result") == "none_retired" and fld(rl, "seed") == str(seed)
          and fld(rl, "trampolineResult") == "-2147483648" and fld(rl, "claim") == "0"
          and fld(rl, "resume_count") == "0" and fld(rl, "origin") == "0"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "handleRelease") == "1/0" and fld(rl, "retiredClaim") == "0"
          and fld(rl, "continuationEnter") == "1" and fld(rl, "continuationAfter") == "1"
          and fld(rl, "invocations") == "1" and fld(rl, "bridgeRead") == "1"
          and fld(rl, "bridgeIsCompleted") == "1" and fld(rl, "bridgeResult") == "0"
          and fld(rl, "bridgeRelease") == "0" and fld(rl, "bridgeRegister") == "1"
          and fld(rl, "bridgeIsFaulted") == "0" and fld(rl, "bridgeFaultCode") == "0"
          and fld(rl, "bridgeIsCanceled") == "0" and fld(rl, "bridgeCancelCode") == "0"
          and fld(rl, "bridgeTokenCreate") == "1" and fld(rl, "bridgeTokenRelease") == "1"
          and fld(rl, "allocRoots") == "1" and fld(rl, "releaseCount") == "1"
          and fld(rl, "loopDispatched") == "3" and fld(rl, "sameTaskObject") == "True"
          and fld(rl, "antecedentStatus") == "RanToCompletion"
          and fld(rl, "aAliveAtContinuationEnter") == "1", rl[:220])
    check(f"{name}-identity-binding",
          tok not in (None, "0x0") and child not in (None, "0x0")
          and fld(before, "token") == tok and fld(yobs, "token") == tok
          and fld(tb, "token") == tok and fld(tb, "child") == child
          and fld(dc, "token") == tok and fld(dc, "child") == child
          and fld(dp, "token") == tok and fld(cont, "token") == tok
          and fld(ident, "token") == tok and fld(s10, "token") == tok
          and fld(aft, "token") == tok and fld(obs, "token") == tok
          and fld(tb, "handle") == "1" and fld(tb, "taskId") == "1"
          and fld(cont, "handle") == "1" and fld(cont, "taskId") == "1"
          and fld(tb, "taskObjectId") not in (None, "-1")
          and fld(ident, "antecedentTaskObjectId") == fld(tb, "taskObjectId")
          and fld(rl, "taskObjectId") == fld(tb, "taskObjectId")
          and fld(ident, "sameAsLateSnapshot") == "True"
          and fld(cont, "antecedentStatus") == "RanToCompletion")
    check(f"{name}-teardown-before-completion",
          fld(tb, "taskStatusBefore") == "WaitingForActivation" and fld(tb, "acked") == "1"
          and fld(tb, "outcome") == "0" and fld(tb, "claim") == "0" and fld(tb, "resumeCount") == "0"
          and fld(tb, "bridgeReleaseBefore") == "0" and fld(tb, "continuationEnter") == "0"
          and fld(dc, "destroyCountAfter") == "1" and fld(dc, "taskStatus") == "WaitingForActivation"
          and fld(dp, "destroyCountAfter") == "2" and fld(dp, "taskStatus") == "WaitingForActivation"
          and fld(cg, "taskStatusBefore") == "WaitingForActivation" and fld(cg, "continuationEnter") == "0"
          and fld(gd, "completeRet") == "1" and fld(gd, "taskStatus") == "RanToCompletion"
          and fld(gd, "sameTaskObject") == "True" and fld(gd, "retiredClaim") == "0"
          and out.find("HOST_LATE_TEARDOWN_COMPLETE") < out.find("HOST_LATE_COMPLETING_GATE")
          < out.find("CLR_CONTINUATION_ENTER"))
    check(f"{name}-single-late-delivery-refusal",
          out.count("CLR_CONTINUATION_ENTER") == 1 and out.count("CLR_CONTINUATION_IDENTITY") == 1
          and out.count("RESUME_TRACE stage=10 ") == 1 and fld(s10, "entry") == "resume_token"
          and fld(s10, "retired") == "1"
          and fld(aft, "trampoline_result") == "-2147483648"
          and out.count("CLR_CONTINUATION_RETIRED") == 1
          and out.count("RESUME_TRACE stage=1 ") == 0 and out.count("RESUME_TRACE stage=6") == 0
          and out.count("RESUME_TRACE stage=9") == 0 and out.count("CORO_PROBE_AFTER ") == 0
          and out.count("TASK_RESULT_EXTRACT") == 0 and out.count("TASK_FAULT_EXTRACT") == 0
          and out.count("TASK_CANCEL_EXTRACT") == 0
          and out.count("BRIDGE_ENTER op=release") == 0 and out.count("BRIDGE_ENTER op=result_i32") == 0
          and out.count("HOST_TRAMPOLINE_REPROBE") == 0 and out.count("HOST_RETIRED_PROBE") == 0
          and out.count("RACE_ATTEMPT_ENTER") == 0)
    check(f"{name}-exactly-once-teardown",
          out.count("HOST_LATE_DESTROY_CHILD") == 1 and out.count("HOST_LATE_DESTROY_PARENT") == 1
          and len(trel_lines) == 2 and fld(trel_lines[0], "ret") == "1"
          and fld(trel_lines[1], "ret") == "0"
          and fld(trel_lines[0], "token") == tok and fld(trel_lines[1], "token") == tok
          and fld(obs, "retiredClaimAtTeardown") == "0" and fld(obs, "retiredClaimAfterLate") == "0"
          and fld(obs, "destroys") == "2" and fld(obs, "tokenReleaseSecond") == "0"
          and fld(obs, "handleReleaseSecond") == "0" and fld(obs, "bridgeTokenRelease") == "1"
          and fld(obs, "releaseCount") == "1" and fld(obs, "liveRoots") == "0"
          and fld(obs, "sameTaskObject") == "True")
    check(f"{name}-ack-and-loop-before-teardown",
          fld(ackret, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln
          and "claim=0" in ln for ln in loop_lines)
          and out.count("CORO_PROBE_BEFORE ") == 1
          and "completed=False" in (next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), "")))
    check(f"{name}-order", ok_order, detail)

# 4e. forced-GC lifetime runs (step 35 credited runs)
GC_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
            "HOST_GC_BEGIN", "HOST_GC_GARBAGE_ALLOCATED", "HOST_GC_FORCING",
            "HOST_GC_COLLECT_RETURNED", "HOST_GC_COMPLETE_CONFIRMED",
            "HOST_GC_COMPLETING_GATE", "CLR_CONTINUATION_ENTER", "CLR_CONTINUATION_IDENTITY",
            "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
            "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
            "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
            "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
            "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-gc-seed7.log", 7), ("run-gc-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, GC_ORDER)
    def _gline(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    gb = _gline("HOST_GC_BEGIN")
    garb = _gline("HOST_GC_GARBAGE_ALLOCATED")
    forcing = _gline("HOST_GC_FORCING")
    ret = _gline("HOST_GC_COLLECT_RETURNED")
    conf = _gline("HOST_GC_COMPLETE_CONFIRMED")
    cg = _gline("HOST_GC_COMPLETING_GATE")
    cont = _gline("CLR_CONTINUATION_ENTER")
    ident = _gline("CLR_CONTINUATION_IDENTITY")
    reg = _gline("CONTINUATION_REGISTERED")
    before = _gline("CORO_PROBE_BEFORE ")
    afterp = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    yobs = _gline("HOST_YIELD_OBSERVED")
    ackret = _gline("HOST_ACK_RETURN")
    extract = _gline("TASK_RESULT_EXTRACT ")
    relprobe = _gline("HOST_RELEASE_PROBE")
    trel_lines = [ln for ln in out.splitlines() if ln.startswith("HOST_TOKEN_RELEASE")]
    retired_probe = _gline("HOST_RETIRED_PROBE")
    tok = fld(reg, "token")
    child = fld(before, "childframe")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    def _iv(line, key):
        try: return int(fld(line, key))
        except (TypeError, ValueError): return None
    _d = _iv(ret, "gen2Delta"); _b2 = _iv(ret, "gen2BeforeCollect"); _a2 = _iv(ret, "gen2After")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-gc-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "gc"
          and fld(rl, "result") == str(seed + 35) and fld(rl, "seed") == str(seed)
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "retiredClaim") == "1" and fld(rl, "continuationEnter") == "1"
          and fld(rl, "invocations") == "1" and fld(rl, "bridgeRead") == "1"
          and fld(rl, "bridgeIsCompleted") == "1" and fld(rl, "bridgeResult") == "1"
          and fld(rl, "bridgeRelease") == "1" and fld(rl, "bridgeRegister") == "1"
          and fld(rl, "bridgeIsFaulted") == "1" and fld(rl, "bridgeFaultCode") == "0"
          and fld(rl, "bridgeIsCanceled") == "1" and fld(rl, "bridgeCancelCode") == "0"
          and fld(rl, "allocRoots") == "1" and fld(rl, "releaseCount") == "1"
          and fld(rl, "loopDispatched") == "3" and fld(rl, "resultExtracts") == "1"
          and fld(rl, "gcCompleted") == "1" and _d is not None and _d >= 1
          and fld(rl, "gcGen2Delta") == fld(ret, "gen2Delta")
          and fld(rl, "gcGen2BeforeCollect") == fld(ret, "gen2BeforeCollect")
          and fld(rl, "gcGen2AfterCollect") == fld(ret, "gen2After"), rl[:240])
    check(f"{name}-gc-completed-inside-interval",
          _d is not None and _b2 is not None and _a2 is not None and _d >= 1 and _a2 - _b2 == _d
          and fld(forcing, "gen2BeforeCollect") == fld(ret, "gen2BeforeCollect")
          and fld(forcing, "generation") == "2" and fld(forcing, "mode") == "Forced"
          and fld(forcing, "blocking") == "True" and fld(forcing, "compacting") == "True"
          and fld(forcing, "taskStatusBeforeCollect") == "WaitingForActivation"
          and fld(garb, "taskStatus") == "WaitingForActivation" and fld(garb, "continuationEnter") == "0"
          and (_iv(garb, "garbageBytes") or 0) > 0
          and fld(conf, "gcCompleted") == "1" and fld(conf, "gen2Delta") == fld(ret, "gen2Delta")
          and out.count("HOST_GC_BEGIN") == 1 and out.count("HOST_GC_FORCING") == 1
          and out.count("HOST_GC_COLLECT_RETURNED") == 1 and out.count("HOST_GC_COMPLETE_CONFIRMED") == 1
          and out.count("HOST_GC_GARBAGE_ALLOCATED") == 1)
    check(f"{name}-gc-retention-after-collection",
          fld(gb, "taskStatusBefore") == "WaitingForActivation" and fld(gb, "acked") == "1"
          and fld(gb, "outcome") == "0" and fld(gb, "claim") == "0" and fld(gb, "resumeCount") == "0"
          and fld(gb, "bridgeReleaseBefore") == "0" and fld(gb, "continuationEnter") == "0"
          and fld(gb, "liveRoots") == "1" and fld(gb, "rootAllocated") == "True"
          and fld(ret, "taskStatusAfterGc") == "WaitingForActivation" and fld(ret, "sameTaskObject") == "True"
          and fld(ret, "liveRoots") == "1" and fld(ret, "rootAllocated") == "True" and fld(ret, "releaseCount") == "0"
          and fld(ret, "childDone") == "0" and fld(ret, "parentDone") == "0" and fld(ret, "tokenChildSame") == "True"
          and fld(ret, "tokenDone") == "0" and fld(ret, "outcome") == "0" and fld(ret, "acked") == "1"
          and fld(ret, "claim") == "0" and fld(ret, "resumeCount") == "0" and fld(ret, "continuationEnter") == "0"
          and fld(ret, "bridgeRelease") == "0" and fld(ret, "bridgeResult") == "0"
          and fld(ret, "gcCompleted") == "1"
          and fld(conf, "taskStatus") == "WaitingForActivation" and fld(conf, "sameTaskObject") == "True"
          and fld(conf, "liveRoots") == "1" and fld(conf, "continuationEnter") == "0")
    check(f"{name}-gc-before-gate-result-cleanup",
          0 < out.find("HOST_GC_COLLECT_RETURNED") < out.find("HOST_GC_COMPLETE_CONFIRMED")
          < out.find("HOST_GC_COMPLETING_GATE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("TASK_RESULT_EXTRACT ") < out.find("HOST_TOKEN_RELEASE")
          and fld(cg, "taskStatusBefore") == "WaitingForActivation" and fld(cg, "gcCompleted") == "1"
          and fld(cg, "continuationEnter") == "0"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_GC_BEGIN"))
    check(f"{name}-identity-binding",
          tok not in (None, "0x0") and child not in (None, "0x0")
          and fld(before, "token") == tok and fld(yobs, "token") == tok
          and fld(gb, "token") == tok and fld(gb, "child") == child
          and fld(ret, "token") == tok and fld(ret, "child") == child
          and fld(afterp, "childframe") == child and fld(afterp, "token") == tok
          and fld(cont, "token") == tok and fld(cont, "handle") == "1" and fld(cont, "taskId") == "1"
          and fld(ident, "token") == tok and fld(ident, "antecedentTaskObjectId") == fld(gb, "taskObjectId")
          and fld(ret, "taskObjectId") == fld(gb, "taskObjectId")
          and fld(ident, "sameAsGcSnapshot") == "True"
          and fld(cont, "antecedentStatus") == "RanToCompletion"
          and fld(extract, "result") == "35" and fld(extract, "completed_before_extract") == "True")
    check(f"{name}-single-resume-same-frame",
          out.count("CLR_CONTINUATION_ENTER") == 1 and out.count("RESUME_TRACE stage=6 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 1 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and out.count("TASK_RESULT_EXTRACT ") == 1 and out.count("TASK_FAULT_EXTRACT ") == 0
          and out.count("TASK_CANCEL_EXTRACT ") == 0 and out.count("HOST_LATE_") == 0
          and out.count("RACE_ATTEMPT_ENTER") == 0
          and fld(afterp, "seq") == "1" and fld(before, "seq") == "1")
    check(f"{name}-exactly-once-cleanup-before-exit",
          out.count("HOST_DESTROY_CHILD ") == 1 and out.count("HOST_DESTROY_PARENT ") == 1
          and len(trel_lines) == 1 and fld(trel_lines[0], "first") == "1" and fld(trel_lines[0], "second") == "0"
          and fld(retired_probe, "resume_result") == "-2147483648" and fld(retired_probe, "ack_result") == "-2147483648"
          and fld(retired_probe, "retired_claim_before") == "1" and fld(retired_probe, "retired_claim_after") == "1"
          and fld(relprobe, "second_ret") == "0" and fld(relprobe, "liveRoots") == "0"
          and fld(relprobe, "releaseCount") == "1" and fld(relprobe, "state_after_release") == "Missing")
    check(f"{name}-ack-and-loop-before-gc",
          fld(ackret, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln
          and "claim=0" in ln for ln in loop_lines)
          and "completed=False" in (next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), "")))
    check(f"{name}-order", ok_order, detail)

# 4f. step36 ownership-race runs (both winning orders, overlapping attempts)
OWN_RESUME_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
            "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
            "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
            "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
            "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING",
            "OWNERSHIP_TEARDOWN_HELD", "OWNERSHIP_TEARDOWN_WAIT_ENTER", "OWN_RESUME_INSIDE_RELEASED",
            "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
            "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
            "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
            "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
            "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-own-resume-seed7.log", 7), ("run-own-resume-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, OWN_RESUME_ORDER)
    def _oline(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    def _oiv(line, key):
        try: return int(fld(line, key))
        except (TypeError, ValueError): return None
    ob = _oline("HOST_OWN_BEGIN"); td = _oline("OWN_TEARDOWN_ATTEMPT_ENTER")
    acq = _oline("OWNERSHIP_RESUME_ACQUIRED"); inside = _oline("OWN_RESUME_INSIDE_ENTER")
    held = _oline("OWNERSHIP_TEARDOWN_HELD"); went = _oline("OWNERSHIP_TEARDOWN_WAIT_ENTER")
    wret = _oline("OWNERSHIP_TEARDOWN_WAIT_RETURNED"); orel = _oline("OWNERSHIP_RESUME_RELEASED")
    joined = _oline("HOST_OWN_TEARDOWN_JOINED"); cont = _oline("CLR_CONTINUATION_ENTER")
    ident = _oline("CLR_CONTINUATION_IDENTITY"); reg = _oline("CONTINUATION_REGISTERED")
    before = _oline("CORO_PROBE_BEFORE "); afterp = _oline("CORO_PROBE_AFTER ")
    yobs = _oline("HOST_YIELD_OBSERVED"); ackret = _oline("HOST_ACK_RETURN")
    a_enter = _oline("THREAD_A_ENTER"); extract = _oline("TASK_RESULT_EXTRACT ")
    relprobe = _oline("HOST_RELEASE_PROBE")
    trel_lines = [ln for ln in out.splitlines() if ln.startswith("HOST_TOKEN_RELEASE")]
    tok = fld(reg, "token"); child = fld(before, "childframe")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    seqs = [_oiv(acq, "seq"), _oiv(held, "seq"), _oiv(went, "seq"), _oiv(orel, "seq"), _oiv(wret, "seq")]
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-own-resume-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "own-resume"
          and fld(rl, "result") == str(seed + 35) and fld(rl, "seed") == str(seed)
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredClaim") == "1"
          and fld(rl, "resultExtracts") == "1" and fld(rl, "continuationEnter") == "1"
          and fld(rl, "ownTeardownRet") == "2" and fld(rl, "ownTeardownJoined") == "True"
          and fld(rl, "ownTeardownOsTid") == fld(td, "osTid")
          and fld(rl, "ownershipStateAfterResume") == "3" and fld(rl, "beforeTid") == fld(a_enter, "osTid")
          and fld(rl, "afterTid") == fld(cont, "osTid") and fld(rl, "resultExtracts") == "1", rl[:240])
    check(f"{name}-identity-binding",
          tok not in (None, "0x0") and child not in (None, "0x0")
          and fld(before, "token") == tok and fld(yobs, "token") == tok
          and fld(ob, "token") == tok and fld(ob, "child") == child and fld(ob, "handle") == "1" and fld(ob, "taskId") == "1"
          and fld(cont, "token") == tok and fld(cont, "handle") == "1" and fld(cont, "taskId") == "1"
          and fld(ident, "token") == tok and fld(ident, "antecedentTaskObjectId") == fld(ob, "taskObjectId")
          and fld(acq, "token") == tok and fld(inside, "token") == tok and fld(held, "token") == tok
          and fld(went, "token") == tok and fld(orel, "token") == tok and fld(joined, "token") == tok
          and fld(joined, "taskId") == fld(ob, "taskObjectId")
          and fld(afterp, "token") == tok and fld(afterp, "childframe") == child
          and fld(cont, "antecedentStatus") == "RanToCompletion"
          and fld(extract, "result") == "35" and fld(extract, "completed_before_extract") == "True")
    check(f"{name}-overlap-and-wait",
          fld(ob, "ownershipState") == "0" and fld(ob, "intendedWinner") == "callback"
          and fld(ob, "taskStatusBefore") == "WaitingForActivation" and fld(ob, "acked") == "1"
          and fld(ob, "continuationEnter") == "0" and fld(ob, "bridgeReleaseBefore") == "0"
          and fld(td, "osTid") not in (None, fld(a_enter, "osTid"), fld(cont, "osTid"))
          and fld(acq, "osTid") == fld(cont, "osTid") and fld(acq, "state_before") == "OPEN" and fld(acq, "state_after") == "RESUME_HELD"
          and fld(inside, "osTid") == fld(cont, "osTid") and fld(inside, "ownershipState") == "1"
          and fld(held, "osTid") == fld(td, "osTid") and fld(held, "ret") == "2" and fld(held, "state") == "RESUME_HELD"
          and fld(went, "osTid") == fld(td, "osTid") and fld(went, "state") == "RESUME_HELD"
          and fld(wret, "osTid") == fld(td, "osTid") and fld(wret, "waited") == "1" and fld(wret, "state") == "RESUME_DONE"
          and fld(orel, "osTid") == fld(cont, "osTid") and fld(orel, "state_after") == "RESUME_DONE" and fld(orel, "ret") == "1"
          and all(v is not None for v in seqs) and seqs[0] < seqs[1] < seqs[2] < seqs[3] and seqs[4] == seqs[2]
          and out.find("OWN_TEARDOWN_ATTEMPT_ENTER") < out.find("OWNERSHIP_RESUME_ACQUIRED")
          < out.find("OWN_RESUME_INSIDE_ENTER") < out.find("OWN_TEARDOWN_CLOSE_CALLING")
          < out.find("OWNERSHIP_TEARDOWN_HELD") < out.find("OWNERSHIP_TEARDOWN_WAIT_ENTER")
          < out.find("OWN_RESUME_INSIDE_RELEASED") < out.find("TASK_RESULT_EXTRACT ")
          < out.find("OWNERSHIP_RESUME_RELEASED") < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED")
          < out.find("HOST_OWN_TEARDOWN_JOINED") < out.find("HOST_DESTROY_CHILD "),
          f"seqs acq/held/wait_enter/release/wait_returned={seqs}")
    check(f"{name}-single-resume-same-frame",
          out.count("CLR_CONTINUATION_ENTER") == 1 and out.count("OWNERSHIP_RESUME_ACQUIRED") == 1
          and out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2 and out.count("RESUME_TRACE stage=12 ") == 0
          and out.count("OWNERSHIP_TEARDOWN_WON") == 0 and out.count("OWNERSHIP_RESUME_REFUSED_CLOSED") == 0
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and out.count("TASK_RESULT_EXTRACT ") == 1 and out.count("TASK_FAULT_EXTRACT ") == 0
          and out.count("TASK_CANCEL_EXTRACT ") == 0 and out.count("HOST_LATE_") == 0
          and out.count("HOST_OWN_DESTROY_") == 0 and out.count("OWN_CALLBACK_ATTEMPT_ENTER") == 0
          and fld(afterp, "seq") == "1" and fld(before, "seq") == "1")
    check(f"{name}-exactly-once-cleanup",
          out.count("HOST_DESTROY_CHILD ") == 1 and out.count("HOST_DESTROY_PARENT ") == 1
          and len(trel_lines) == 1 and fld(trel_lines[0], "first") == "1" and fld(trel_lines[0], "second") == "0"
          and fld(joined, "joined") == "True" and fld(joined, "closeRet") == "2" and fld(joined, "ownershipState") == "3"
          and fld(relprobe, "second_ret") == "0" and fld(relprobe, "liveRoots") == "0"
          and fld(relprobe, "releaseCount") == "1" and fld(relprobe, "state_after_release") == "Missing")
    check(f"{name}-ack-and-loop-before-attempts",
          fld(ackret, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.find("HOST_ACK_RETURN") < out.find("HOST_OWN_BEGIN")
          and "completed=False" in (next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), "")))
    check(f"{name}-order", ok_order, detail)

OWN_TEARDOWN_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
            "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
            "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
            "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
            "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
            "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
            "OWN_CALLBACK_ATTEMPT_RELEASED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
            "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
            "HOST_OWN_OUTCOME_WAIT", "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-own-teardown-seed7.log", 7), ("run-own-teardown-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, OWN_TEARDOWN_ORDER)
    def _tline(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    def _tiv(line, key):
        try: return int(fld(line, key))
        except (TypeError, ValueError): return None
    ob = _tline("HOST_OWN_BEGIN"); td = _tline("OWN_TEARDOWN_ATTEMPT_ENTER")
    cb = _tline("OWN_CALLBACK_ATTEMPT_ENTER"); won = _tline("OWNERSHIP_TEARDOWN_WON")
    refused = _tline("OWNERSHIP_RESUME_REFUSED_CLOSED"); s12 = _tline("RESUME_TRACE stage=12 ")
    cont = _tline("CLR_CONTINUATION_ENTER"); ident = _tline("CLR_CONTINUATION_IDENTITY")
    reg = _tline("CONTINUATION_REGISTERED"); before = _tline("CORO_PROBE_BEFORE ")
    yobs = _tline("HOST_YIELD_OBSERVED"); ackret = _tline("HOST_ACK_RETURN")
    a_enter = _tline("THREAD_A_ENTER"); aft = _tline("CLR_CONTINUATION_AFTER_TRAMPOLINE")
    dc = _tline("HOST_OWN_DESTROY_CHILD"); dp = _tline("HOST_OWN_DESTROY_PARENT")
    obs = _tline("HOST_OWN_OBSERVED"); ow = _tline("HOST_OWN_OUTCOME_WAIT")
    tok = fld(reg, "token"); child = fld(before, "childframe")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    trel_lines = [ln for ln in out.splitlines() if ln.startswith("TOKEN_RELEASE ")]
    won_seq, ref_seq = _tiv(won, "seq"), _tiv(refused, "seq")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-own-teardown-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "own-teardown"
          and fld(rl, "result") == "none_closed" and fld(rl, "seed") == str(seed)
          and fld(rl, "claim") == "0" and fld(rl, "resume_count") == "0" and fld(rl, "origin") == "0"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0" and fld(rl, "handleRelease") == "1/0"
          and fld(rl, "retiredClaim") == "0" and fld(rl, "ownershipState") == "2"
          and fld(rl, "ownTeardownRet") == "1" and fld(rl, "ownTeardownJoined") == "True"
          and fld(rl, "trampolineResult") == "-2147483648" and fld(rl, "continuationEnter") == "1"
          and fld(rl, "continuationAfter") == "1" and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeRelease") == "0"
          and fld(rl, "bridgeIsCanceled") == "0" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "teardownOsTid") == fld(td, "osTid") and fld(rl, "continuationOsTid") == fld(cont, "osTid"), rl[:240])
    check(f"{name}-identity-binding",
          tok not in (None, "0x0") and child not in (None, "0x0")
          and fld(before, "token") == tok and fld(yobs, "token") == tok
          and fld(ob, "token") == tok and fld(ob, "child") == child and fld(ob, "handle") == "1" and fld(ob, "taskId") == "1"
          and fld(cont, "token") == tok and fld(cont, "handle") == "1" and fld(cont, "taskId") == "1"
          and fld(ident, "token") == tok and fld(ident, "antecedentTaskObjectId") == fld(ob, "taskObjectId")
          and fld(cb, "token") == tok and fld(cb, "osTid") == fld(cont, "osTid")
          and fld(won, "token") == tok and fld(refused, "token") == tok and fld(s12, "token") == tok
          and fld(obs, "token") == tok and fld(obs, "taskObjectId") == fld(ob, "taskObjectId")
          and fld(cont, "antecedentStatus") == "RanToCompletion" and fld(obs, "sameTaskObject") == "True")
    check(f"{name}-overlap-and-close-wins",
          fld(ob, "ownershipState") == "0" and fld(ob, "intendedWinner") == "teardown"
          and fld(ob, "taskStatusBefore") == "WaitingForActivation" and fld(ob, "acked") == "1"
          and fld(ob, "continuationEnter") == "0"
          and fld(td, "osTid") not in (None, fld(a_enter, "osTid"), fld(cont, "osTid"))
          and fld(cont, "osTid") not in (None, fld(a_enter, "osTid"), fld(td, "osTid"))
          and fld(cb, "beforeTrampoline") == "True" and fld(cb, "osTid") == fld(cont, "osTid")
          and fld(won, "osTid") == fld(td, "osTid") and fld(won, "ret") == "1" and fld(won, "state_after") == "TEARDOWN_CLOSED"
          and fld(refused, "osTid") == fld(cont, "osTid") and fld(refused, "result") == "refused_closed"
          and won_seq is not None and ref_seq is not None and won_seq < ref_seq
          and fld(dc, "osTid") == fld(a_enter, "osTid") and fld(dp, "osTid") == fld(a_enter, "osTid")
          and out.find("OWN_TEARDOWN_ATTEMPT_ENTER") < out.find("OWN_CALLBACK_ATTEMPT_ENTER")
          < out.find("OWN_TEARDOWN_CLOSE_CALLING") < out.find("OWNERSHIP_TEARDOWN_WON")
          < out.find("HOST_OWN_DESTROY_CHILD") < out.find("HOST_OWN_TEARDOWN_COMPLETE")
          < out.find("OWN_CALLBACK_ATTEMPT_RELEASED") < out.find("OWNERSHIP_RESUME_REFUSED_CLOSED"),
          f"seqs won/refused={won_seq}/{ref_seq}")
    check(f"{name}-refusal-before-freed-access",
          out.count("CLR_CONTINUATION_ENTER") == 1 and out.count("OWN_CALLBACK_ATTEMPT_ENTER") == 1
          and out.count("RESUME_TRACE stage=12 ") == 1 and fld(s12, "entry") == "resume_token"
          and fld(s12, "ownership") == "teardown_closed"
          and out.count("OWNERSHIP_RESUME_ACQUIRED") == 0 and out.count("OWNERSHIP_TEARDOWN_HELD") == 0
          and out.count("RESUME_TRACE stage=1 ") == 0 and out.count("RESUME_TRACE stage=6") == 0
          and out.count("RESUME_TRACE stage=9") == 0 and out.count("RESUME_TRACE stage=10 ") == 0
          and out.count("CORO_PROBE_AFTER ") == 0 and out.count("TASK_RESULT_EXTRACT") == 0
          and out.count("TASK_FAULT_EXTRACT") == 0 and out.count("TASK_CANCEL_EXTRACT") == 0
          and out.count("BRIDGE_ENTER op=release") == 0 and out.count("BRIDGE_ENTER op=result_i32") == 0
          and out.count("BRIDGE_ENTER op=is_canceled") == 0 and out.count("BRIDGE_ENTER op=is_faulted") == 0
          and fld(aft, "trampoline_result") == "-2147483648" and out.count("CLR_CONTINUATION_RETIRED") == 1
          and out.count("HOST_TRAMPOLINE_REPROBE") == 0 and out.count("HOST_RETIRED_PROBE") == 0
          and out.count("HOST_LATE_") == 0 and fld(ow, "signaled") == "True")
    check(f"{name}-exactly-once-teardown",
          out.count("HOST_OWN_DESTROY_CHILD") == 1 and out.count("HOST_OWN_DESTROY_PARENT") == 1
          and fld(dc, "destroyCountAfter") == "1" and fld(dp, "destroyCountAfter") == "2"
          and out.count("HOST_DESTROY_CHILD ") == 0 and out.count("HOST_DESTROY_PARENT ") == 0
          and len(trel_lines) == 2 and fld(trel_lines[0], "ret") == "1" and fld(trel_lines[1], "ret") == "0"
          and fld(trel_lines[0], "token") == tok and fld(trel_lines[1], "token") == tok
          and fld(obs, "teardownRet") == "1" and fld(obs, "teardownJoined") == "True"
          and fld(obs, "retiredClaimAtTeardown") == "0" and fld(obs, "retiredClaimAfterRefusal") == "0"
          and fld(obs, "ownershipStateAtTeardown") == "2" and fld(obs, "ownershipStateAfterRefusal") == "2"
          and fld(obs, "destroys") == "2" and fld(obs, "tokenReleaseSecond") == "0" and fld(obs, "handleReleaseSecond") == "0"
          and fld(obs, "bridgeTokenRelease") == "1" and fld(obs, "releaseCount") == "1" and fld(obs, "liveRoots") == "0")
    check(f"{name}-ack-and-loop-before-attempts",
          fld(ackret, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.find("HOST_ACK_RETURN") < out.find("HOST_OWN_BEGIN")
          and "completed=False" in (next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), "")))
    check(f"{name}-order", ok_order, detail)

# 4g. step60 gc-own-resume runs (callback wins under forced GC inside overlap)
GC_OVERLAP_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
            "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
            "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
            "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
            "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING",
            "OWNERSHIP_TEARDOWN_HELD", "OWN_TEARDOWN_CLOSE_RETURNED",
            "HOST_GCOVERLAP_OBSERVED", "HOST_GCOVERLAP_GARBAGE_ALLOCATED",
            "HOST_GCOVERLAP_FORCING", "HOST_GCOVERLAP_COLLECT_RETURNED", "HOST_GCOVERLAP_CONFIRMED",
            "OWN_RESUME_INSIDE_RELEASED",
            "TASK_RESULT_EXTRACT ", "TASK_RELEASE_CALLBACK_DEFERRED", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
            "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
            "HOST_OWN_TEARDOWN_JOINED", "HOST_GCOVERLAP_HANDLE_RELEASE", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
            "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
            "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-gc-own-resume-seed7.log", 7), ("run-gc-own-resume-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, GC_OVERLAP_ORDER)
    def _wline(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    def _wiv(line, key):
        try: return int(fld(line, key))
        except (TypeError, ValueError): return None
    ob = _wline("HOST_OWN_BEGIN"); td = _wline("OWN_TEARDOWN_ATTEMPT_ENTER")
    acq = _wline("OWNERSHIP_RESUME_ACQUIRED"); inside = _wline("OWN_RESUME_INSIDE_ENTER")
    held = _wline("OWNERSHIP_TEARDOWN_HELD"); went = _wline("OWNERSHIP_TEARDOWN_WAIT_ENTER")
    wret = _wline("OWNERSHIP_TEARDOWN_WAIT_RETURNED"); orel = _wline("OWNERSHIP_RESUME_RELEASED")
    joined = _wline("HOST_OWN_TEARDOWN_JOINED"); cont = _wline("CLR_CONTINUATION_ENTER")
    ident = _wline("CLR_CONTINUATION_IDENTITY"); reg = _wline("CONTINUATION_REGISTERED")
    before = _wline("CORO_PROBE_BEFORE "); afterp = _wline("CORO_PROBE_AFTER ")
    yobs = _wline("HOST_YIELD_OBSERVED"); ackret = _wline("HOST_ACK_RETURN")
    a_enter = _wline("THREAD_A_ENTER"); extract = _wline("TASK_RESULT_EXTRACT ")
    relprobe = _wline("HOST_RELEASE_PROBE"); rel_inside = _wline("OWN_RESUME_INSIDE_RELEASED")
    obs = _wline("HOST_GCOVERLAP_OBSERVED"); garb = _wline("HOST_GCOVERLAP_GARBAGE_ALLOCATED")
    forcing = _wline("HOST_GCOVERLAP_FORCING"); ret = _wline("HOST_GCOVERLAP_COLLECT_RETURNED")
    conf = _wline("HOST_GCOVERLAP_CONFIRMED")
    trel_lines = [ln for ln in out.splitlines() if ln.startswith("HOST_TOKEN_RELEASE")]
    tok = fld(reg, "token"); child = fld(before, "childframe"); parent = fld(ob, "parent")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    seqs = [_wiv(acq, "seq"), _wiv(held, "seq"), _wiv(went, "seq"), _wiv(orel, "seq"), _wiv(wret, "seq")]
    gb2, ga2, gd2 = _wiv(ret, "gen2BeforeCollect"), _wiv(ret, "gen2After"), _wiv(ret, "gen2Delta")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-gc-overlap-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "gc-own-resume"
          and fld(rl, "result") == str(seed + 35) and fld(rl, "seed") == str(seed)
          and fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredClaim") == "1"
          and fld(rl, "resultExtracts") == "1" and fld(rl, "continuationEnter") == "1"
          and fld(rl, "ownTeardownRet") == "2" and fld(rl, "ownTeardownJoined") == "True"
          and fld(rl, "ownTeardownOsTid") == fld(td, "osTid")
          and fld(rl, "ownershipStateAfterResume") == "3" and fld(rl, "beforeTid") == fld(a_enter, "osTid")
          and fld(rl, "afterTid") == fld(cont, "osTid")
          and fld(rl, "gcCompleted") == "1" and gd2 is not None and gd2 >= 1
          and fld(rl, "gcGen2Delta") == fld(ret, "gen2Delta")
          and fld(rl, "gcGen2BeforeCollect") == fld(ret, "gen2BeforeCollect")
          and fld(rl, "gcGen2AfterCollect") == fld(ret, "gen2After"), rl[:240])
    check(f"{name}-identity-binding",
          tok not in (None, "0x0") and child not in (None, "0x0") and parent not in (None, "0x0", child)
          and fld(before, "token") == tok and fld(yobs, "token") == tok
          and fld(ob, "token") == tok and fld(ob, "child") == child and fld(ob, "parent") == parent
          and fld(ob, "handle") == "1" and fld(ob, "taskId") == "1"
          and fld(cont, "token") == tok and fld(cont, "handle") == "1" and fld(cont, "taskId") == "1"
          and fld(ident, "token") == tok and fld(ident, "antecedentTaskObjectId") == fld(ob, "taskObjectId")
          and fld(acq, "token") == tok and fld(inside, "token") == tok and fld(held, "token") == tok
          and fld(went, "token") == tok and fld(orel, "token") == tok
          and fld(obs, "token") == tok and fld(obs, "child") == child and fld(obs, "parent") == parent
          and fld(obs, "taskObjectId") == fld(ob, "taskObjectId")
          and fld(forcing, "token") == tok and fld(ret, "token") == tok and fld(ret, "child") == child
          and fld(ret, "parent") == parent and fld(ret, "taskObjectId") == fld(ob, "taskObjectId")
          and fld(conf, "token") == tok and fld(joined, "token") == tok
          and fld(joined, "taskId") == fld(ob, "taskObjectId") and fld(joined, "mode") == "gc-own-resume"
          and fld(afterp, "token") == tok and fld(afterp, "childframe") == child
          and fld(cont, "antecedentStatus") == "RanToCompletion"
          and fld(extract, "result") == "35" and fld(extract, "completed_before_extract") == "True")
    check(f"{name}-overlap-at-gc-start",
          fld(ob, "ownershipState") == "0" and fld(ob, "intendedWinner") == "callback"
          and fld(ob, "taskStatusBefore") == "WaitingForActivation" and fld(ob, "acked") == "1"
          and fld(ob, "continuationEnter") == "0" and fld(ob, "bridgeReleaseBefore") == "0"
          and fld(td, "osTid") not in (None, fld(a_enter, "osTid"), fld(cont, "osTid"))
          and fld(acq, "osTid") == fld(cont, "osTid") and fld(acq, "state_before") == "OPEN" and fld(acq, "state_after") == "RESUME_HELD"
          and fld(inside, "osTid") == fld(cont, "osTid") and fld(inside, "ownershipState") == "1"
          and fld(held, "osTid") == fld(td, "osTid") and fld(held, "ret") == "2" and fld(held, "state") == "RESUME_HELD"
          and fld(went, "osTid") == fld(td, "osTid") and fld(went, "state") == "RESUME_HELD"
          and fld(wret, "osTid") == fld(td, "osTid") and fld(wret, "waited") == "1" and fld(wret, "state") == "RESUME_DONE"
          and fld(orel, "osTid") == fld(cont, "osTid") and fld(orel, "state_after") == "RESUME_DONE" and fld(orel, "ret") == "1"
          and all(v is not None for v in seqs) and seqs[0] < seqs[1] < seqs[2] < seqs[3] and seqs[4] == seqs[2]
          and fld(obs, "callbackInsideSignaled") == "True" and fld(obs, "teardownWaitingSignaled") == "True"
          and fld(obs, "teardownReturned") == "0" and fld(obs, "teardownAlive") == "True"
          and fld(obs, "ownershipState") == "1" and fld(obs, "taskStatus") == "RanToCompletion"
          and fld(obs, "sameTaskObject") == "True"
          and fld(obs, "continuationEnter") == "1" and fld(obs, "continuationAfter") == "0"
          and fld(obs, "liveRoots") == "1" and fld(obs, "rootAllocated") == "True" and fld(obs, "releaseCount") == "0"
          and fld(obs, "claim") == "1" and fld(obs, "resumeCount") == "1" and fld(obs, "tokenDone") == "0"
          and fld(obs, "childDone") == "0" and fld(obs, "parentDone") == "0" and fld(obs, "tokenChildSame") == "True"
          and fld(obs, "bridgeRelease") == "0" and fld(obs, "bridgeResult") == "0",
          f"seqs acq/held/wait_enter/release/wait_returned={seqs}")
    check(f"{name}-gc-inside-overlap",
          (_wiv(garb, "garbageBytes") or 0) > 0
          and fld(garb, "ownershipState") == "1" and fld(garb, "continuationAfter") == "0" and fld(garb, "teardownReturned") == "0"
          and fld(forcing, "generation") == "2" and fld(forcing, "mode") == "Forced"
          and fld(forcing, "blocking") == "True" and fld(forcing, "compacting") == "True"
          and fld(forcing, "ownershipState") == "1" and fld(forcing, "continuationAfter") == "0" and fld(forcing, "teardownReturned") == "0"
          and fld(forcing, "gen2BeforeCollect") == fld(ret, "gen2BeforeCollect")
          and fld(garb, "gen2BeforeCollect") == fld(ret, "gen2BeforeCollect")
          and gb2 is not None and ga2 is not None and gd2 is not None and gd2 >= 1 and ga2 - gb2 == gd2
          and fld(ret, "ownershipState") == "1" and fld(ret, "teardownReturned") == "0" and fld(ret, "teardownAlive") == "True"
          and fld(ret, "taskStatusAfterGc") == "RanToCompletion" and fld(ret, "sameTaskObject") == "True"
          and fld(ret, "liveRoots") == "1" and fld(ret, "rootAllocated") == "True" and fld(ret, "releaseCount") == "0"
          and fld(ret, "childDone") == "0" and fld(ret, "parentDone") == "0" and fld(ret, "tokenChildSame") == "True"
          and fld(ret, "tokenDone") == "0" and fld(ret, "claim") == "1" and fld(ret, "resumeCount") == "1"
          and fld(ret, "continuationEnter") == "1" and fld(ret, "continuationAfter") == "0"
          and fld(ret, "bridgeRelease") == "0" and fld(ret, "bridgeResult") == "0" and fld(ret, "gcCompleted") == "1"
          and fld(conf, "gcCompleted") == "1" and fld(conf, "gen2Delta") == fld(ret, "gen2Delta")
          and fld(conf, "ownershipState") == "1" and fld(conf, "continuationAfter") == "0" and fld(conf, "teardownReturned") == "0"
          and fld(rel_inside, "gcOverlapCompleted") == "1" and fld(rel_inside, "gcGen2Delta") == fld(ret, "gen2Delta")
          and fld(rel_inside, "teardownWaitingSignaled") == "True"
          and 0 <= out.find("OWN_RESUME_INSIDE_ENTER") < out.find("OWN_TEARDOWN_CLOSE_CALLING")
          < out.find("HOST_GCOVERLAP_OBSERVED") < out.find("HOST_GCOVERLAP_FORCING")
          < out.find("HOST_GCOVERLAP_COLLECT_RETURNED") < out.find("HOST_GCOVERLAP_CONFIRMED")
          < out.find("OWN_RESUME_INSIDE_RELEASED") < out.find("TASK_RESULT_EXTRACT "),
          f"gen2 before/after/delta={gb2}/{ga2}/{gd2}")
    def _wline2(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    deferred = _wline2("TASK_RELEASE_CALLBACK_DEFERRED")
    hrel = _wline2("HOST_GCOVERLAP_HANDLE_RELEASE")
    check(f"{name}-handle-released-after-both-attempts",
          out.count("TASK_RELEASE_CALLBACK_DEFERRED") == 1 and out.count("TASK_RELEASE_CALLBACK ") == 0
          and out.count("HOST_GCOVERLAP_HANDLE_RELEASE") == 1
          and fld(deferred, "handle") == "1" and fld(deferred, "ret") == "1" and fld(deferred, "deferred") == "true"
          and fld(deferred, "bridge_release_callbacks") == "1" and fld(deferred, "liveRoots") == "1"
          and fld(deferred, "releaseCount") == "0"
          and fld(hrel, "handle") == "1" and fld(hrel, "taskId") == fld(ob, "taskObjectId") and fld(hrel, "token") == tok
          and fld(hrel, "first") == "1" and fld(hrel, "deferredCallbackSeen") == "1"
          and fld(hrel, "joined") == "True" and fld(hrel, "closeRet") == "2" and fld(hrel, "ownershipState") == "3"
          and fld(hrel, "continuationEnter") == "1" and fld(hrel, "continuationAfter") == "1"
          and fld(hrel, "liveRoots") == "0" and fld(hrel, "releaseCount") == "1"
          and fld(rl, "releaseCount") == "1"
          and 0 <= out.find("TASK_RELEASE_CALLBACK_DEFERRED") < out.find("OWNERSHIP_RESUME_RELEASED")
          < out.find("CLR_CONTINUATION_AFTER_TRAMPOLINE") < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED")
          < out.find("HOST_OWN_TEARDOWN_JOINED") < out.find("HOST_GCOVERLAP_HANDLE_RELEASE")
          < out.find("HOST_DESTROY_CHILD "))
    check(f"{name}-single-resume-same-frame",
          out.count("CLR_CONTINUATION_ENTER") == 1 and out.count("OWNERSHIP_RESUME_ACQUIRED") == 1
          and out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2 and out.count("RESUME_TRACE stage=12 ") == 0
          and out.count("OWNERSHIP_TEARDOWN_WON") == 0 and out.count("OWNERSHIP_RESUME_REFUSED_CLOSED") == 0
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and out.count("TASK_RESULT_EXTRACT ") == 1 and out.count("TASK_FAULT_EXTRACT ") == 0
          and out.count("TASK_CANCEL_EXTRACT ") == 0 and out.count("HOST_LATE_") == 0
          and out.count("HOST_OWN_DESTROY_") == 0 and out.count("OWN_CALLBACK_ATTEMPT_ENTER") == 0
          and out.count("HOST_GC_BEGIN") == 0 and out.count("HOST_GC_COLLECT_RETURNED") == 0
          and out.count("HOST_GCOVERLAP_OBSERVED") == 1 and out.count("HOST_GCOVERLAP_FORCING") == 1
          and out.count("HOST_GCOVERLAP_COLLECT_RETURNED") == 1 and out.count("HOST_GCOVERLAP_CONFIRMED") == 1
          and fld(afterp, "seq") == "1" and fld(before, "seq") == "1")
    check(f"{name}-exactly-once-cleanup",
          out.count("HOST_DESTROY_CHILD ") == 1 and out.count("HOST_DESTROY_PARENT ") == 1
          and len(trel_lines) == 1 and fld(trel_lines[0], "first") == "1" and fld(trel_lines[0], "second") == "0"
          and fld(joined, "joined") == "True" and fld(joined, "closeRet") == "2" and fld(joined, "ownershipState") == "3"
          and fld(joined, "gcCompleted") == "1" and fld(joined, "gcGen2Delta") == fld(ret, "gen2Delta")
          and fld(relprobe, "second_ret") == "0" and fld(relprobe, "liveRoots") == "0"
          and fld(relprobe, "releaseCount") == "1" and fld(relprobe, "state_after_release") == "Missing")
    check(f"{name}-ack-and-loop-before-attempts",
          fld(ackret, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.find("HOST_ACK_RETURN") < out.find("HOST_OWN_BEGIN")
          and "completed=False" in (next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), "")))
    check(f"{name}-order", ok_order, detail)


# 4h. step60 gc-own-teardown runs (teardown wins under forced GC inside overlap)
GC_TEARDOWN_ORDER = ["SUPERVISOR_START mode=gc-own-teardown", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
            "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
            "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
            "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
            "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
            "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
            "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
            "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
            "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
            "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_GCTEARDOWN_OBSERVED", "HOST_GCTEARDOWN_GARBAGE_ALLOCATED",
            "HOST_GCTEARDOWN_FORCING", "HOST_GCTEARDOWN_COLLECT_RETURNED", "HOST_GCTEARDOWN_CONFIRMED",
            "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
            "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
            "OWN_CALLBACK_ATTEMPT_RELEASED", "OWN_CALLBACK_GC_OBSERVED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
            "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
            "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "HOST_GCTEARDOWN_OUTCOME", "RESULT=", "SUPERVISOR_JOINED"]
for name, seed in [("run-gc-own-teardown-seed7.log", 7), ("run-gc-own-teardown-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, GC_TEARDOWN_ORDER)
    def _tline(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    def _tiv(line, key):
        try: return int(fld(line, key))
        except (TypeError, ValueError): return None
    ob = _tline("HOST_OWN_BEGIN"); td = _tline("OWN_TEARDOWN_ATTEMPT_ENTER")
    cb = _tline("OWN_CALLBACK_ATTEMPT_ENTER"); won = _tline("OWNERSHIP_TEARDOWN_WON")
    refused = _tline("OWNERSHIP_RESUME_REFUSED_CLOSED"); s12 = _tline("RESUME_TRACE stage=12 ")
    cont = _tline("CLR_CONTINUATION_ENTER"); ident = _tline("CLR_CONTINUATION_IDENTITY")
    reg = _tline("CONTINUATION_REGISTERED"); before = _tline("CORO_PROBE_BEFORE ")
    yobs = _tline("HOST_YIELD_OBSERVED"); ackret = _tline("HOST_ACK_RETURN")
    a_enter = _tline("THREAD_A_ENTER"); aft = _tline("CLR_CONTINUATION_AFTER_TRAMPOLINE")
    dc = _tline("HOST_OWN_DESTROY_CHILD"); dp = _tline("HOST_OWN_DESTROY_PARENT")
    obs = _tline("HOST_OWN_OBSERVED"); ow = _tline("HOST_OWN_OUTCOME_WAIT")
    tok = fld(reg, "token"); child = fld(before, "childframe")
    gres_obs = _tline("HOST_GCTEARDOWN_OBSERVED"); gres_garb = _tline("HOST_GCTEARDOWN_GARBAGE_ALLOCATED")
    gres_forcing = _tline("HOST_GCTEARDOWN_FORCING"); gres_ret = _tline("HOST_GCTEARDOWN_COLLECT_RETURNED")
    gres_conf = _tline("HOST_GCTEARDOWN_CONFIRMED"); gres_cbobs = _tline("OWN_CALLBACK_GC_OBSERVED")
    gres_outcome = _tline("HOST_GCTEARDOWN_OUTCOME")
    gb2, ga2, gd2 = _tiv(gres_ret, "gen2BeforeCollect"), _tiv(gres_ret, "gen2After"), _tiv(gres_ret, "gen2Delta")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    trel_lines = [ln for ln in out.splitlines() if ln.startswith("TOKEN_RELEASE ")]
    won_seq, ref_seq = _tiv(won, "seq"), _tiv(refused, "seq")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-gc-own-teardown-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "gc-own-teardown"
          and fld(rl, "result") == "none_closed" and fld(rl, "seed") == str(seed)
          and fld(rl, "claim") == "0" and fld(rl, "resume_count") == "0" and fld(rl, "origin") == "0"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0" and fld(rl, "handleRelease") == "1/0"
          and fld(rl, "retiredClaim") == "0" and fld(rl, "ownershipState") == "2"
          and fld(rl, "ownTeardownRet") == "1" and fld(rl, "ownTeardownJoined") == "True"
          and fld(rl, "trampolineResult") == "-2147483648" and fld(rl, "continuationEnter") == "1"
          and fld(rl, "continuationAfter") == "1" and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeRelease") == "0"
          and fld(rl, "bridgeIsCanceled") == "0" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "teardownOsTid") == fld(td, "osTid") and fld(rl, "continuationOsTid") == fld(cont, "osTid")
          and fld(rl, "gcCompleted") == "1" and gd2 is not None and gd2 >= 1
          and fld(rl, "gcGen2Delta") == fld(gres_ret, "gen2Delta")
          and fld(rl, "gcGen2BeforeCollect") == fld(gres_ret, "gen2BeforeCollect")
          and fld(rl, "gcGen2AfterCollect") == fld(gres_ret, "gen2After"), rl[:240])
    check(f"{name}-identity-binding",
          tok not in (None, "0x0") and child not in (None, "0x0")
          and fld(before, "token") == tok and fld(yobs, "token") == tok
          and fld(ob, "token") == tok and fld(ob, "child") == child and fld(ob, "handle") == "1" and fld(ob, "taskId") == "1"
          and fld(cont, "token") == tok and fld(cont, "handle") == "1" and fld(cont, "taskId") == "1"
          and fld(ident, "token") == tok and fld(ident, "antecedentTaskObjectId") == fld(ob, "taskObjectId")
          and fld(cb, "token") == tok and fld(cb, "osTid") == fld(cont, "osTid")
          and fld(won, "token") == tok and fld(refused, "token") == tok and fld(s12, "token") == tok
          and fld(obs, "token") == tok and fld(obs, "taskObjectId") == fld(ob, "taskObjectId")
          and fld(cont, "antecedentStatus") == "RanToCompletion" and fld(obs, "sameTaskObject") == "True")
    check(f"{name}-overlap-and-close-wins",
          fld(ob, "ownershipState") == "0" and fld(ob, "intendedWinner") == "teardown"
          and fld(ob, "taskStatusBefore") == "WaitingForActivation" and fld(ob, "acked") == "1"
          and fld(ob, "continuationEnter") == "0"
          and fld(td, "osTid") not in (None, fld(a_enter, "osTid"), fld(cont, "osTid"))
          and fld(cont, "osTid") not in (None, fld(a_enter, "osTid"), fld(td, "osTid"))
          and fld(cb, "beforeTrampoline") == "True" and fld(cb, "osTid") == fld(cont, "osTid")
          and fld(won, "osTid") == fld(td, "osTid") and fld(won, "ret") == "1" and fld(won, "state_after") == "TEARDOWN_CLOSED"
          and fld(refused, "osTid") == fld(cont, "osTid") and fld(refused, "result") == "refused_closed"
          and won_seq is not None and ref_seq is not None and won_seq < ref_seq
          and fld(dc, "osTid") == fld(a_enter, "osTid") and fld(dp, "osTid") == fld(a_enter, "osTid")
          and out.find("OWN_TEARDOWN_ATTEMPT_ENTER") < out.find("OWN_CALLBACK_ATTEMPT_ENTER")
          < out.find("OWN_TEARDOWN_CLOSE_CALLING") < out.find("OWNERSHIP_TEARDOWN_WON")
          < out.find("HOST_OWN_DESTROY_CHILD") < out.find("HOST_OWN_TEARDOWN_COMPLETE")
          < out.find("OWN_CALLBACK_ATTEMPT_RELEASED") < out.find("OWNERSHIP_RESUME_REFUSED_CLOSED"),
          f"seqs won/refused={won_seq}/{ref_seq}")
    check(f"{name}-refusal-before-freed-access",
          out.count("CLR_CONTINUATION_ENTER") == 1 and out.count("OWN_CALLBACK_ATTEMPT_ENTER") == 1
          and out.count("RESUME_TRACE stage=12 ") == 1 and fld(s12, "entry") == "resume_token"
          and fld(s12, "ownership") == "teardown_closed"
          and out.count("OWNERSHIP_RESUME_ACQUIRED") == 0 and out.count("OWNERSHIP_TEARDOWN_HELD") == 0
          and out.count("RESUME_TRACE stage=1 ") == 0 and out.count("RESUME_TRACE stage=6") == 0
          and out.count("RESUME_TRACE stage=9") == 0 and out.count("RESUME_TRACE stage=10 ") == 0
          and out.count("CORO_PROBE_AFTER ") == 0 and out.count("TASK_RESULT_EXTRACT") == 0
          and out.count("TASK_FAULT_EXTRACT") == 0 and out.count("TASK_CANCEL_EXTRACT") == 0
          and out.count("BRIDGE_ENTER op=release") == 0 and out.count("BRIDGE_ENTER op=result_i32") == 0
          and out.count("BRIDGE_ENTER op=is_canceled") == 0 and out.count("BRIDGE_ENTER op=is_faulted") == 0
          and fld(aft, "trampoline_result") == "-2147483648" and out.count("CLR_CONTINUATION_RETIRED") == 1
          and out.count("HOST_TRAMPOLINE_REPROBE") == 0 and out.count("HOST_RETIRED_PROBE") == 0
          and out.count("HOST_LATE_") == 0 and fld(ow, "signaled") == "True")
    check(f"{name}-exactly-once-teardown",
          out.count("HOST_OWN_DESTROY_CHILD") == 1 and out.count("HOST_OWN_DESTROY_PARENT") == 1
          and fld(dc, "destroyCountAfter") == "1" and fld(dp, "destroyCountAfter") == "2"
          and out.count("HOST_DESTROY_CHILD ") == 0 and out.count("HOST_DESTROY_PARENT ") == 0
          and len(trel_lines) == 2 and fld(trel_lines[0], "ret") == "1" and fld(trel_lines[1], "ret") == "0"
          and fld(trel_lines[0], "token") == tok and fld(trel_lines[1], "token") == tok
          and fld(obs, "teardownRet") == "1" and fld(obs, "teardownJoined") == "True"
          and fld(obs, "retiredClaimAtTeardown") == "0" and fld(obs, "retiredClaimAfterRefusal") == "0"
          and fld(obs, "ownershipStateAtTeardown") == "2" and fld(obs, "ownershipStateAfterRefusal") == "2"
          and fld(obs, "destroys") == "2" and fld(obs, "tokenReleaseSecond") == "0" and fld(obs, "handleReleaseSecond") == "0"
          and fld(obs, "bridgeTokenRelease") == "1" and fld(obs, "releaseCount") == "1" and fld(obs, "liveRoots") == "0")
    check(f"{name}-ack-and-loop-before-attempts",
          fld(ackret, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and len(loop_lines) == 3 and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.find("HOST_ACK_RETURN") < out.find("HOST_OWN_BEGIN")
          and "completed=False" in (next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), "")))
    check(f"{name}-gc-inside-overlap",
          (_tiv(gres_garb, "garbageBytes") or 0) > 0
          and fld(gres_garb, "ownershipState") == "2" and fld(gres_garb, "continuationAfter") == "0" and fld(gres_garb, "teardownReturned") == "0"
          and fld(gres_forcing, "generation") == "2" and fld(gres_forcing, "mode") == "Forced"
          and fld(gres_forcing, "blocking") == "True" and fld(gres_forcing, "compacting") == "True"
          and fld(gres_forcing, "ownershipState") == "2" and fld(gres_forcing, "continuationAfter") == "0" and fld(gres_forcing, "teardownReturned") == "0"
          and fld(gres_forcing, "gen2BeforeCollect") == fld(gres_ret, "gen2BeforeCollect")
          and fld(gres_garb, "gen2BeforeCollect") == fld(gres_ret, "gen2BeforeCollect")
          and gb2 is not None and ga2 is not None and gd2 is not None and gd2 >= 1 and ga2 - gb2 == gd2
          and fld(gres_ret, "ownershipState") == "2" and fld(gres_ret, "teardownReturned") == "0" and fld(gres_ret, "teardownAlive") == "True"
          and fld(gres_ret, "taskStatusAfterGc") == "RanToCompletion" and fld(gres_ret, "sameTaskObject") == "True"
          and fld(gres_ret, "liveRoots") == "1" and fld(gres_ret, "rootAllocated") == "True" and fld(gres_ret, "releaseCount") == "0"
          and fld(gres_ret, "childDone") == "0" and fld(gres_ret, "parentDone") == "0" and fld(gres_ret, "tokenChildSame") == "True"
          and fld(gres_ret, "tokenDone") == "0" and fld(gres_ret, "claim") == "0" and fld(gres_ret, "resumeCount") == "0"
          and fld(gres_ret, "continuationEnter") == "1" and fld(gres_ret, "continuationAfter") == "0"
          and fld(gres_ret, "bridgeRelease") == "0" and fld(gres_ret, "bridgeResult") == "0" and fld(gres_ret, "gcCompleted") == "1"
          and fld(gres_conf, "gcCompleted") == "1" and fld(gres_conf, "gen2Delta") == fld(gres_ret, "gen2Delta")
          and fld(gres_conf, "ownershipState") == "2" and fld(gres_conf, "continuationAfter") == "0" and fld(gres_conf, "teardownReturned") == "0"
          and fld(gres_obs, "teardownWonSignaled") == "True" and fld(gres_obs, "closeRet") == "1"
          and fld(gres_obs, "ownershipState") == "2" and fld(gres_obs, "continuationEnter") == "1" and fld(gres_obs, "continuationAfter") == "0"
          and fld(gres_obs, "teardownReturned") == "0" and fld(gres_obs, "teardownAlive") == "True"
          and fld(gres_obs, "claim") == "0" and fld(gres_obs, "resumeCount") == "0" and fld(gres_obs, "liveRoots") == "1"
          and fld(gres_obs, "rootAllocated") == "True" and fld(gres_obs, "releaseCount") == "0"
          and fld(gres_obs, "token") == tok and fld(gres_obs, "child") == child
          and fld(gres_ret, "token") == tok and fld(gres_ret, "child") == child
          and fld(gres_cbobs, "token") == tok and fld(gres_cbobs, "osTid") == fld(cont, "osTid")
          and fld(gres_cbobs, "gcCompleted") == "1" and fld(gres_cbobs, "gcGen2Delta") == fld(gres_ret, "gen2Delta")
          and fld(gres_cbobs, "teardownCompleteSignaled") == "True" and fld(gres_cbobs, "beforeTrampoline") == "True"
          and fld(gres_outcome, "gcCompleted") == "1" and fld(gres_outcome, "gcGen2Delta") == fld(gres_ret, "gen2Delta")
          and fld(gres_outcome, "teardownJoined") == "True" and fld(gres_outcome, "closeRet") == "1"
          and fld(gres_outcome, "ownershipState") == "2" and fld(gres_outcome, "trampolineResult") == "-2147483648"
          and out.count("HOST_GCTEARDOWN_OBSERVED") == 1 and out.count("HOST_GCTEARDOWN_FORCING") == 1
          and out.count("HOST_GCTEARDOWN_COLLECT_RETURNED") == 1 and out.count("HOST_GCTEARDOWN_CONFIRMED") == 1
          and out.count("OWN_CALLBACK_GC_OBSERVED") == 1 and out.count("HOST_GCTEARDOWN_OUTCOME") == 1
          and out.count("HOST_GCOVERLAP_") == 0 and out.count("HOST_GC_BEGIN") == 0
          and out.count("TASK_RELEASE_CALLBACK_DEFERRED") == 0 and out.count("TASK_RELEASE_CALLBACK ") == 0
          and 0 <= out.find("OWN_CALLBACK_ATTEMPT_ENTER") < out.find("OWNERSHIP_TEARDOWN_WON")
          < out.find("HOST_GCTEARDOWN_OBSERVED") < out.find("HOST_GCTEARDOWN_FORCING")
          < out.find("HOST_GCTEARDOWN_COLLECT_RETURNED") < out.find("HOST_GCTEARDOWN_CONFIRMED")
          < out.find("HOST_OWN_DESTROY_CHILD") < out.find("OWN_CALLBACK_ATTEMPT_RELEASED")
          < out.find("OWN_CALLBACK_GC_OBSERVED") < out.find("OWNERSHIP_RESUME_REFUSED_CLOSED"),
          f"gen2 before/after/delta={gb2}/{ga2}/{gd2}")
    check(f"{name}-order", ok_order, detail)

# 5. success regression + controls
for name, seed in [("run-after-seed7.log", 7), ("run-after-seed0.log", 0)]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    check(f"{name}-after-regression",
          rc == 0 and err.strip() == "" and rl.startswith("RESULT=OK ")
          and fld(rl, "result") == str(seed + 35) and fld(rl, "faultKind") == "0"
          and fld(rl, "faultCode") == "0" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "1" and fld(rl, "bridgeFaultCode") == "0"
          and fld(rl, "outcomeKind") == "0" and fld(rl, "cancelFlag") == "0"
          and fld(rl, "cancelExtracts") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "0"
          and out.count("TASK_FAULT_EXTRACT ") == 0 and out.count("TASK_RESULT_EXTRACT ") == 1
          and out.count("TASK_CANCEL_EXTRACT ") == 0
          and "CHECK_FAIL" not in out, rl[:200])
rc, out, err = log_parts("run-fastcompleted-001.log")
rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
check("fastcompleted-control",
      rc == 0 and rl.startswith("RESULT=OK ") and fld(rl, "result") == "42"
      and fld(rl, "claim") == "0" and "CORO_PROBE" not in out
      and "fastcompleted faultKind/code/queries=0/0/0/0" in out
      and "cancelFlag/code/queries=0/0/0/0" in out
      and "TASK_CANCEL_EXTRACT" not in out and "CHECK_FAIL" not in out)
rc, out, err = log_parts("run-obtain-001.log")
check("obtain-control", rc == 0 and "RESULT=OK " in out and "CORO_PROBE" not in out
      and "TASK_FAULT" not in out and "TASK_CANCEL_EXTRACT" not in out and "CHECK_FAIL" not in out)

# 6. summaries
cancel_summary = read(LOGS + "/own-summary.log")
check("own-summary-runs", cancel_summary.count("run=gc-own-teardown-") == 2
      and cancel_summary.count("run=gc-own-resume-") == 2
      and cancel_summary.count("run=gc-seed") == 2
      and cancel_summary.count("run=own-resume-") == 2
      and cancel_summary.count("run=own-teardown-") == 2
      and cancel_summary.count("run=late-") == 2
      and cancel_summary.count("run=cancel-") == 2
      and cancel_summary.count("run=race-success-") == 2
      and cancel_summary.count("run=race-cancel-") == 2
      and cancel_summary.count("run=faultreg-") == 2
      and cancel_summary.count("run=after-") == 2 and "order_ok=True" in cancel_summary
      and "order_ok=False" not in cancel_summary and "loop_pending_ok=False" not in cancel_summary)
reg = read(LOGS + "/regression-own-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 33
      and reg.count("exit=0 expected_exit=0") == 17)
sens = read(LOGS + "/sensitivity-summary.log")
check("sensitivity-call-cancel",
      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1" in sens
      and "nocall_variant invocations=0 bridgeRead=0 result=42" in sens)
ints = read(LOGS + "/int-summary.log")
check("int-slice", ints.count("match=True") == 4 and "match=False" not in ints)
uns = read(LOGS + "/unsupported-summary.log")
check("unsupported-probes", uns.count("exit=1") == 10 and "output_exists_after=True" not in uns
      and uns.count("diagnostic_ok=True") == 10)

# 7. compat (collector run before verifier; verifier also recomputes vs HEAD)
for name in ["compat-step60.log", "task-start-compat-step60.log"]:
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))
diff = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.splitlines()
check("compat-vs-head-only-pdca", all(x.startswith(".pdca/") for x in diff if x.strip()),
      f"paths={diff}")
man = os.path.join(LOGS, "artifact-manifest.log")
check("artifact-manifest", os.path.isfile(man) and os.path.getsize(man) > 1000)
ff = os.path.join(LOGS, "first-failed", "verify-step60-firstpass.log")
ff_ok = os.path.isfile(ff) and "# verify step60 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")
check("first-verifier-pass-preserved", ff_ok,
      "first verifier pass of this dispatch preserved verbatim under logs/first-failed/ (whatever its recorded outcome; final pass is the RESULT line of this log)")

passed = sum(1 for _l, ok, _d in results if ok)
failed = [(l, d) for l, ok, d in results if not ok]
with open(os.path.join(LOGS, "verify-step60.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# verify step60 recorded checks={len(results)} passed={passed} failed={len(failed)}\n")
    for label, ok, detail in results:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n".rstrip() + "\n")
    fh.write(f"RESULT={'PASS' if not failed else 'FAIL'} {passed}/{len(results)}\n")
print(f"verify done {passed}/{len(results)} passed; failures={failed}")
sys.exit(0 if not failed else 1)
