#!/usr/bin/env python3
"""Step 67 independent verifier: recomputes verdict-relevant facts from
preserved logs and artifacts only (no candidate rerun). Exit 0 iff all
checks pass. Writes logs/verify-step67.log.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step67"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
HEAD_EXPECTED = "fe57954d0e035feb68ee924eb078132fcbfe22a4"
PLAN_SHA = "e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c"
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
check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step67-boundary.md") == PLAN_SHA)
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.strip()
check("git-head", head == HEAD_EXPECTED, head)
branch = subprocess.run(["git", "branch", "--show-current"], cwd=WT,
                        capture_output=True, text=True).stdout.strip()
check("git-branch", branch == "experiment/104-105-native-async", branch)
PINS = {
    "step31": (WT + "/.pdca/issue-104-105/rv1/step31", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
        "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
    }),
    "step32": (WT + "/.pdca/issue-104-105/rv1/step32", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
        "cancel_predicate32.py": "473a12053616e94883dea7f7af5d2dbc1a5061778124c928cbf86d776ebd65c9",
        "run_step32.py": "69ef395293aa03717b108d8f0100d76991b2fe34684730af1a6e3c9e9dbd2470",
        "verify_step32.py": "04b8c4866bcb2775bae30d63bf0f885fa22e0682d3a5de31a5629f3f6a7f4306",
    }),
    "step64": (WT + "/.pdca/issue-104-105/rv1/step64", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step64.md": "db707fb1107397a23869e2ee8a545f03cae0dcb5720162a47d315b21ac3c38fc",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5",
        "faultmig_predicate64.py": "c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98",
        "run_step64.py": "1931828cfed23ca9ee70ec83327a4ba824494ffebcbc8f9254d2603b5c7b565f",
        "verify_step64.py": "ddb187d7271dfad8e3df55bb166fa5f16f020fda7964566d0eec5441b5fcf157",
    }),
    "step65": (WT + "/.pdca/issue-104-105/rv1/step65", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step65.md": "63c408641f868742e42297e0a3382002b21b168ce18b68edabf9bd7690b44155",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
        "cancelmig_predicate65.py": "82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b",
        "run_step65.py": "f74496bade22323acd4110d21de1fe56b1d6c64acec52d98d4b4b02c0530abdb",
        "verify_step65.py": "1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84",
    }),
    "step66": (WT + "/.pdca/issue-104-105/rv1/step66", {
        "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step66.md": "81ad68263913728bd32a5686a122ee136231d9b5f0d4622ed29a0532dbe12d2a",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
        "earlycancel_predicate66.py": "3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49",
        "run_step66.py": "eaadfb3d0193df46f23e18b7c14366830f4521c5ff59e3bc587dc25f05935464",
        "verify_step66.py": "fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262",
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
                     ("cancelinline", "metadata-inspector-cancelinline.log"),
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
inline_fixture = read(STEP + "/fixture-cancelinline/Reader.cs")
check("fixture-cancelinline-request", "RequestCancelPending" in inline_fixture
      and "cts.Cancel()" in inline_fixture
      and "TrySetCanceled(cts.Token)" in inline_fixture
      and "IsCanceled" in inline_fixture
      and "new TaskCompletionSource<int>()" in inline_fixture
      and "TaskCreationOptions.RunContinuationsAsynchronously" not in inline_fixture)
check("fixture-cancelinline-readasync-decl", "public static Task<int> ReadAsync()" in inline_fixture)
check("fixture-cancelinline-no-result-access", ".Result" not in inline_fixture)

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
check("host-cancelmig-mode-and-distinct-expect", 'm == "cancelmig"' in host
      and "bool cancelMig" in host and "cancelMode = mode == \"cancel\" || cancelMig || earlyCancel || inlineCancel" in host
      and "_cancelExtractOsTid = OsTid();" in host
      and "cancelmig probe_after tid=" in host and "cancelExtractOsTid={_cancelExtractOsTid}" in host
      and "cancelMig={(cancelMig ? 1 : 0)}" in host)
check("host-cancelbefore-mode-and-gate", 'm == "cancelbefore"' in host
      and "bool earlyCancel" in host and "HOST_CANCEL_REQUESTING_BEFORE_ACK" in host
      and "HOST_CANCEL_GATE_DONE_BEFORE_ACK" in host and "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in host
      and "cancelbefore probe_after tid=" in host and "cancelbefore deferred outcome/acked/claim/resume" in host
      and "earlyCancel={(earlyCancel ? 1 : 0)}" in host and "deferredBeforeAck={(deferredBeforeAck ? 1 : 0)}" in host
      and "expectedOrigin = 2" in host)
check("host-cancelinline-mode-and-gate", 'm == "cancelinline"' in host
      and "bool inlineCancel" in host and "REGISTER_INLINE_GATE_BEFORE" in host
      and "REGISTER_INLINE_GATE_DONE" in host and "HOST_DEFERRED_OBSERVED_INLINE" in host
      and "inline continuation osTid=" in host and "cancelinline deferred outcome/acked/claim/resume" in host
      and "cancelinline probe_after tid=" in host
      and "inlineCancel={(inlineCancel ? 1 : 0)}" in host and "inlineAlready={(inlineCancel ? 1 : 0)}" in host
      and "inlineGateRet={_inlineGateRet}" in host)

cap = json.load(open(BUILD + "/cancelawait-capability.json", encoding="utf-8"))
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
pb = ir.find("call void @kolt_clr_coro_probe_before")
susp = ir.find("call i8 @llvm.coro.suspend(token %save, i1 false)", pb) if pb >= 0 else -1
check("ir-probe-before-immediately-before-suspend",
      pb >= 0 and susp > pb and susp - pb < 160 and ir.count("call void @kolt_clr_coro_probe_before") == 1,
      f"pb={pb} susp={susp}")
pa = ir.find("call void @kolt_clr_coro_probe_after")
check("ir-probe-after-first-in-resume-segment",
      pa >= 0 and ir.find("resume.after_suspend:") < pa
      and pa < ir.find("call i32 @kolt_clr_task_is_canceled", pa)
      and ir.count("call void @kolt_clr_coro_probe_after") == 1, f"pa={pa}")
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
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") in ("Faulted", "Missing")
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Faulted"
          and out.find("HOST_FAULTING_GATE") < out.find("HOST_FAULT_GATE_DONE"))
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

# 4a. cancelmig runs (credited, step 65)
MIG_ORDER = ["SUPERVISOR_START mode=cancelmig", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5 ",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
             "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancelmig-001.log", "run-cancelmig-002.log", "run-cancelmig-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, MIG_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUEST_RETURNED")), "")
    req = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUESTING")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    alive = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    s1 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=1 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancelmig-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancelmig"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "cancelMig") == "1"
          and fld(rl, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and fld(rl, "loopDispatched") == "3"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "retiredClaim") == "1"
          and f"trampoline_result={CANCEL_RESULT}" in out
          and fld(rl, "cancelExtractOsTid") == fld(rl, "afterTid"), rl[:240])
    check(f"{name}-cancelmig-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(ce, "osTid") == fld(rl, "afterTid")
          and fld(ce, "handle") == fld(cont, "handle")
          and fld(ce, "taskId") == fld(cont, "taskId"))
    check(f"{name}-cancelmig-distinct-in-coroutine-tids",
          fld(b, "tid") == fld(a_enter, "osTid") == fld(rl, "aTid") == fld(rl, "beforeTid")
          and fld(a, "tid") == fld(rl, "afterTid")
          and fld(a, "tid") != fld(b, "tid")
          and fld(a, "distinct") == "1" and fld(b, "match_a") == "1"
          and fld(a, "a_alive") == "1" and fld(rl, "aAliveAtAfter") == "1"
          and fld(rl, "aAliveAtContinuationEnter") == "1"
          and fld(cont, "osTid") == fld(a, "tid")
          and fld(s6, "osTid") == fld(a, "tid") and fld(s1, "osTid") == fld(a, "tid")
          and fld(alive, "aThreadAlive") == "True"
          and fld(alive, "aOsTid") == fld(b, "tid")
          and fld(alive, "continuationOsTid") == fld(a, "tid")
          and fld(b, "token") == fld(a, "token") == fld(cont, "token") == fld(s6, "token")
          and fld(b, "childframe") == fld(a, "childframe")
          and fld(b, "seq") == "1" and fld(a, "seq") == "1"
          and fld(rl, "probeBeforeSeq") == "1" and fld(rl, "probeAfterSeq") == "1"
          and "CHECK_PASS cancelmig probe_after tid=" in out)
    check(f"{name}-cancelmig-ack-before-cancel-same-task",
          fld(req, "taskStatusBefore") == "WaitingForActivation"
          and fld(req, "bridgeReleaseBefore") == "0"
          and fld(req, "handle") == fld(cont, "handle")
          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") in ("Canceled", "Missing")
          and fld(gate, "acked") == "1"
          and ((fld(gate, "outcome") == "0" and fld(gate, "claim") == "0" and fld(gate, "taskStatus") == "Canceled")
               or (fld(gate, "outcome") == "1" and fld(gate, "claim") == "1" and fld(gate, "taskStatus") == "Missing" and fld(gate, "bridgeRelease") == "1"))
          and fld(gate, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_CANCEL_REQUESTING")
          < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CORO_PROBE_AFTER ") < out.find("TASK_CANCEL_EXTRACT ")
          and out.find("HOST_CANCEL_REQUESTING") < out.find("HOST_CANCEL_REQUEST_RETURNED"))
    check(f"{name}-cancelmig-loop-progress-pending",
          len(loop_lines) == 3
          and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.count("LOOP_DISPATCH_EXECUTED") == 3
          and out.count("TASK_QUERY_COMPLETED") == 1
          and "completed=False" in next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), ""))
    check(f"{name}-cancelmig-release-only-after-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "origin") == "1" and fld(s6, "resume_count") == "1")

# 4b. cancel runs (step32 regressions)
CANCEL_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
               "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
               "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancel-001.log", "run-cancel-002.log", "run-cancel-seed0.log", "run-cancel-seed10.log"]:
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
          and fld(gate, "cancelRet") == "1" and fld(gate, "taskStatus") in ("Canceled", "Missing")
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_CANCEL_REQUESTING") < out.find("HOST_CANCEL_REQUEST_RETURNED"))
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

# 4c. cancelbefore runs (step 66 regression, retained: Canceled published after ramp return, before ack)
EARLY_CANCEL_ORDER = ["SUPERVISOR_START mode=cancelbefore", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_CANCEL_REQUESTING_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
             "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
             "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancelbefore-001.log", "run-cancelbefore-002.log", "run-cancelbefore-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, EARLY_CANCEL_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gateb = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_GATE_DONE_BEFORE_ACK")), "")
    reqb = next((ln for ln in out.splitlines() if ln.startswith("HOST_CANCEL_REQUESTING_BEFORE_ACK")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancelbefore-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancelbefore"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "earlyCancel") == "1" and fld(rl, "deferredBeforeAck") == "1"
          and fld(rl, "continuationResult") == "-2147483647" and fld(rl, "ack_result") == CANCEL_RESULT
          and fld(ackret, "acked") == "1" and fld(ackret, "outcome") == "1" and fld(ackret, "claim") == "1"
          and fld(rl, "loopDispatched") == "0"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "retiredClaim") == "1"
          and "trampoline_result=-2147483647" in out
          and fld(rl, "cancelExtractOsTid") == fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid"), rl[:240])
    check(f"{name}-cancelbefore-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(ce, "osTid") == fld(rl, "afterTid")
          and fld(ce, "handle") == fld(cont, "handle")
          and fld(ce, "taskId") == fld(cont, "taskId"))
    check(f"{name}-cancel-published-before-ack-same-task",
          fld(reqb, "taskStatusBefore") == "WaitingForActivation"
          and fld(reqb, "acked") == "0" and fld(reqb, "bridgeReleaseBefore") == "0"
          and fld(reqb, "handle") == fld(cont, "handle")
          and fld(gateb, "cancelRet") == "1" and fld(gateb, "taskStatus") == "Canceled"
          and fld(gateb, "acked") == "0" and fld(gateb, "outcome") == "1"
          and fld(gateb, "claim") == "0" and fld(gateb, "resume_count") == "0"
          and fld(gateb, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Canceled"
          and out.find("HOST_YIELD_OBSERVED") < out.find("HOST_CANCEL_REQUESTING_BEFORE_ACK")
          < out.find("HOST_DEFERRED_OBSERVED_BEFORE_ACK") < out.find("HOST_YIELD_ACK"))
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "deferredSignaled") == "True" and fld(dob, "outcome") == "1"
          and fld(dob, "acked") == "0" and fld(dob, "claim") == "0"
          and fld(dob, "resume_count") == "0" and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "cancelExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "bridgeCancelCode") == "0"
          and fld(dob, "bridgeIsCanceled") == "0" and fld(dob, "bridgeRelease") == "0"
          and fld(dob, "antecedentStatus") == "Canceled"
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0"
          and out.find("HOST_YIELD_ACK") < out.find("CORO_PROBE_AFTER ")
          and out.find("HOST_YIELD_ACK") < out.find("TASK_CANCEL_EXTRACT "))
    check(f"{name}-cancelbefore-ackthread-resume",
          fld(b, "tid") == fld(a_enter, "osTid") == fld(rl, "aTid") == fld(rl, "beforeTid")
          and fld(a, "tid") == fld(rl, "afterTid") == fld(b, "tid")
          and fld(a, "distinct") == "0" and fld(b, "match_a") == "1"
          and fld(a, "a_alive") == "1" and fld(rl, "aAliveAtAfter") == "1"
          and fld(rl, "aAliveAtContinuationEnter") == "1"
          and fld(cont, "osTid") != fld(a, "tid")
          and fld(s6, "osTid") == fld(a, "tid") and fld(s6, "origin") == "2"
          and fld(b, "token") == fld(a, "token") == fld(cont, "token") == fld(s6, "token")
          and fld(b, "childframe") == fld(a, "childframe")
          and fld(b, "seq") == "1" and fld(a, "seq") == "1"
          and "CHECK_PASS cancelbefore probe_after tid=" in out)
    check(f"{name}-early-outcome-release-only-after-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1
          and out.find("HOST_DEFERRED_OBSERVED_BEFORE_ACK") < canc_i)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "resume_count") == "1"
          and out.count("LOOP_PROGRESS") == 0)

# 4d. cancelinline runs (credited, step 67: Canceled inside the still-unreturned registration call)
INLINE_CANCEL_ORDER = ["SUPERVISOR_START mode=cancelinline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
             "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
             "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_DEFERRED_OBSERVED_INLINE",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
             "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-cancelinline-001.log", "run-cancelinline-002.log", "run-cancelinline-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, INLINE_CANCEL_ORDER)
    ce = next((ln for ln in out.splitlines() if ln.startswith("TASK_CANCEL_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gateb = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_BEFORE")), "")
    gated = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_DONE")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE")), "")
    yieldobs = next((ln for ln in out.splitlines() if ln.startswith("HOST_YIELD_OBSERVED")), "")
    regmark = next((ln for ln in out.splitlines() if ln.startswith("CONTINUATION_REGISTERED")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    rel_i = out.find("BRIDGE_ENTER op=release ")
    canc_i = out.find("TASK_CANCEL_EXTRACT ")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-cancelinline-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "cancelinline"
          and fld(rl, "result") == CANCEL_RESULT and fld(rl, "outcomeKind") == "3"
          and fld(rl, "outcomeCode") == "32031" and fld(rl, "faultKind") == "3"
          and fld(rl, "faultCode") == "32031" and fld(rl, "cancelFlag") == "1"
          and fld(rl, "cancelCode") == "32031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "inlineCancel") == "1" and fld(rl, "inlineAlready") == "1"
          and fld(rl, "inlineGateRet") == "1" and fld(rl, "earlyCancel") == "0"
          and fld(rl, "deferredBeforeAck") == "0"
          and fld(rl, "continuationResult") == "-2147483647" and fld(rl, "ack_result") == CANCEL_RESULT
          and fld(ackret, "acked") == "1" and fld(ackret, "outcome") == "1" and fld(ackret, "claim") == "1"
          and fld(rl, "loopDispatched") == "0"
          and fld(rl, "cancelExtracts") == "1" and fld(rl, "faultExtracts") == "0"
          and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsCanceled") == "1"
          and fld(rl, "bridgeCancelCode") == "1" and fld(rl, "bridgeIsFaulted") == "0"
          and fld(rl, "bridgeFaultCode") == "0" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "retiredClaim") == "1"
          and "trampoline_result=-2147483647" in out
          and fld(rl, "cancelExtractOsTid") == fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid"), rl[:240])
    check(f"{name}-cancelinline-extract-binding",
          out.count("TASK_CANCEL_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("TASK_FAULT_EXTRACT ") == 0
          and fld(ce, "status") == "Canceled" and fld(ce, "isCanceled") == "True"
          and fld(ce, "cancelCode") == "32031"
          and fld(ce, "osTid") == fld(rl, "afterTid")
          and fld(ce, "handle") == fld(cont, "handle")
          and fld(ce, "taskId") == fld(cont, "taskId"))
    check(f"{name}-inline-pending-to-canceled-same-task",
          fld(gateb, "taskCompletedBeforeGate") == "False"
          and fld(gateb, "taskStatusBeforeGate") == "WaitingForActivation"
          and fld(gated, "gateRet") == "1" and fld(gated, "taskCompletedAfterGate") == "True"
          and fld(gated, "taskStatusAfterGate") == "Canceled"
          and fld(gateb, "handle") == fld(cont, "handle") == fld(gated, "handle")
          and fld(gateb, "taskId") == fld(cont, "taskId") == fld(gated, "taskId")
          and fld(gateb, "token") == fld(cont, "token") == fld(gated, "token")
          and fld(gateb, "osTid") == fld(a_enter, "osTid") == fld(gated, "osTid")
          and fld(cont, "antecedentStatus") == "Canceled"
          and fld(regmark, "antecedentCompleted") == "True"
          and fld(regmark, "continuationEnterSoFar") == "1"
          and out.find("BRIDGE_ENTER op=register_continuation") < out.find("REGISTER_INLINE_GATE_BEFORE")
          < out.find("REGISTER_INLINE_GATE_DONE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("RESUME_TRACE stage=4 ") < out.find("CONTINUATION_REGISTERED")
          < out.find("BRIDGE_EXIT op=register_continuation"))
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "inlineAlready") == "True" and fld(dob, "inlineGateRet") == "1"
          and fld(dob, "outcome") == "1" and fld(dob, "acked") == "0"
          and fld(dob, "claim") == "0" and fld(dob, "resume_count") == "0"
          and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "cancelExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "bridgeCancelCode") == "0"
          and fld(dob, "bridgeIsCanceled") == "0" and fld(dob, "bridgeRelease") == "0"
          and fld(dob, "antecedentStatus") == "Canceled"
          and fld(dob, "continuationOsTid") == fld(a_enter, "osTid")
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0"
          and fld(s4, "osTid") == fld(a_enter, "osTid")
          and fld(yieldobs, "taskState") == "Completed" and fld(yieldobs, "outcome") == "1"
          and fld(yieldobs, "acked") == "0"
          and out.count("HOST_CANCEL_REQUESTING_BEFORE_ACK") == 0
          and out.count("HOST_CANCEL_GATE_DONE_BEFORE_ACK") == 0
          and out.count("HOST_DEFERRED_OBSERVED_BEFORE_ACK") == 0
          and out.find("HOST_YIELD_ACK") < out.find("CORO_PROBE_AFTER ")
          and out.find("HOST_YIELD_ACK") < out.find("TASK_CANCEL_EXTRACT "))
    check(f"{name}-registrationthread-resume",
          fld(b, "tid") == fld(a_enter, "osTid") == fld(rl, "aTid") == fld(rl, "beforeTid")
          and fld(a, "tid") == fld(rl, "afterTid") == fld(b, "tid")
          and fld(cont, "osTid") == fld(a, "tid")
          and fld(a, "distinct") == "0" and fld(b, "match_a") == "1"
          and fld(a, "a_alive") == "1" and fld(rl, "aAliveAtAfter") == "1"
          and fld(rl, "aAliveAtContinuationEnter") == "1"
          and fld(s6, "osTid") == fld(a, "tid") and fld(s6, "origin") == "2"
          and fld(b, "token") == fld(a, "token") == fld(cont, "token") == fld(s6, "token")
          and fld(b, "childframe") == fld(a, "childframe")
          and fld(b, "seq") == "1" and fld(a, "seq") == "1"
          and "CHECK_PASS inline continuation osTid=" in out
          and "CHECK_PASS cancelinline probe_after tid=" in out)
    check(f"{name}-inline-outcome-release-only-after-extract",
          0 <= canc_i < rel_i and out.count("BRIDGE_ENTER op=release ") == 1
          and out.find("HOST_DEFERRED_OBSERVED_INLINE") < canc_i)
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "resume_count") == "1"
          and out.count("LOOP_PROGRESS") == 0)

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
cancel_summary = read(LOGS + "/inlinecancel-summary.log")
check("cancel-summary-runs", cancel_summary.count("run=cancelinline-") == 3
      and cancel_summary.count("run=cancelbefore-") == 3
      and cancel_summary.count("run=cancelmig-") == 3
      and cancel_summary.count("run=cancel-") == 4
      and cancel_summary.count("run=faultreg-") == 2
      and cancel_summary.count("run=after-") == 2 and "order_ok=True" in cancel_summary
      and "order_ok=False" not in cancel_summary and "loop_pending_ok=False" not in cancel_summary)
reg = read(LOGS + "/regression-inlinecancel-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 34
      and reg.count("exit=0 expected_exit=0") == 9)
sens = read(LOGS + "/sensitivity-summary.log")
check("sensitivity-call-cancel",
      "call_variant invocations=1 bridgeRead=1 result=-987654322 outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=0" in sens
      and "earlyCancel=0 deferredBeforeAck=0 inlineCancel=1 inlineAlready=1 inlineGateRet=1" in sens
      and "nocall_variant invocations=0 bridgeRead=0 result=42" in sens)
ints = read(LOGS + "/int-summary.log")
check("int-slice", ints.count("match=True") == 4 and "match=False" not in ints)
uns = read(LOGS + "/unsupported-summary.log")
check("unsupported-probes", uns.count("exit=1") == 10 and "output_exists_after=True" not in uns
      and uns.count("diagnostic_ok=True") == 10)

# 7. compat (collector run before verifier; verifier also recomputes vs HEAD)
for name in ["compat-step67.log", "task-start-compat-step67.log"]:
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))
diff = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.splitlines()
check("compat-vs-head-only-pdca", all(x.startswith(".pdca/") for x in diff if x.strip()),
      f"paths={diff}")
man = os.path.join(LOGS, "artifact-manifest.log")
check("artifact-manifest", os.path.isfile(man) and os.path.getsize(man) > 1000)
ff = os.path.join(LOGS, "first-failed", "verify-step67-firstpass.log")
ff_ok = os.path.isfile(ff) and "# verify step67 recorded checks=" in (read(ff) if os.path.isfile(ff) else "")
check("first-verifier-pass-preserved", ff_ok,
      "first verifier pass of this dispatch preserved verbatim under logs/first-failed/ (whatever its recorded outcome; final pass is the RESULT line of this log)")

passed = sum(1 for _l, ok, _d in results if ok)
failed = [(l, d) for l, ok, d in results if not ok]
with open(os.path.join(LOGS, "verify-step67.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# verify step67 recorded checks={len(results)} passed={passed} failed={len(failed)}\n")
    for label, ok, detail in results:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n".rstrip() + "\n")
    fh.write(f"RESULT={'PASS' if not failed else 'FAIL'} {passed}/{len(results)}\n")
print(f"verify done {passed}/{len(results)} passed; failures={failed}")
sys.exit(0 if not failed else 1)
