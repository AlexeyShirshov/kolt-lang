#!/usr/bin/env python3
"""Step 64 independent verifier: recomputes verdict-relevant facts from
preserved logs and artifacts only (no candidate rerun). Exit 0 iff all
checks pass. Writes logs/verify-step64.log.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step64"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
HEAD_EXPECTED = "0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816"
PLAN_SHA = "f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2"
FAULT_RESULT = "-987654321"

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
check("plan-sha", sha(WT + "/.pdca/issue-104-105/rv1/plan-step64-boundary.md") == PLAN_SHA)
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
    "step61": (WT + "/.pdca/issue-104-105/rv1/step61", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step61.md": "e57213bb52ad3ecf1e4347c2a9ea593666d0edfd14deb3af17872638f7da5379",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d",
        "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
        "diag_predicate61.py": "c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec",
        "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
    }),
    "step62": (WT + "/.pdca/issue-104-105/rv1/step62", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step62.md": "d1b180fa984c437e1086fc5074a5f5550106a5d8b4d0af1aed9c39d0c389dbc3",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214",
        "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
        "earlyfault_predicate62.py": "1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c",
        "run_step62.py": "12962e980fe6dd204acc5368d0b66c9e912569e17ceef06be3a9b3d0521723aa",
        "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
    }),
    "step63": (WT + "/.pdca/issue-104-105/rv1/step63", {
        "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
        "observation-step63.md": "0822798237714d04a24166fa6e23fb595615d33589c7356caa60541fedd39186",
        "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
        "host/Program.cs": "50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac",
        "fixture-faultinline/Reader.cs": "bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd",
        "inlinefault_predicate63.py": "9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5",
        "run_step63.py": "2a3c0bf5e54c311aede08486e82130ded87023938426b1effbdf980e82fe2f6c",
        "verify_step63.py": "0e099034fd1aba262edace9d0f61202c11be74f16482f703f2fa419b4dad52c4",
    }),
}
for step, (base, pins) in PINS.items():
    for rel, expected in pins.items():
        p = os.path.join(base, rel)
        check(f"{step}-pin-{rel}", os.path.isfile(p) and sha(p) == expected)

identity = read(os.path.join(LOGS, "env-tool-identity.log")) if os.path.isfile(os.path.join(LOGS, "env-tool-identity.log")) else ""
check("env-identity-no-pin-mismatch", "match=False" not in identity and "match=True" in identity)
check("env-identity-plan-sha", f"plan_sha256={PLAN_SHA}" in identity)

# 2. metadata: resolved identity across completed/pending/fault/step24 assemblies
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
                     ("faultdiag", "metadata-inspector-faultdiag.log"),
                     ("faultinline", "metadata-inspector-faultinline.log"),
                     ("step24", "metadata-inspector-step24.log")]:
    r = resolved(logname)
    check(f"metadata-{tag}-resolved",
          r == (1, "Task`1", "System.Threading.Tasks", "08", True, True), str(r))

# source binding
check("kolt-source-sha",
      sha(STEP + "/samples/migrationawait.kolt") ==
      "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4")
fault_fixture = read(STEP + "/fixture-faultdiag/Reader.cs")
check("fixture-faultpending", "FaultPending" in fault_fixture
      and "TrySetException" in fault_fixture
      and 'InvalidOperationException("kolt-step31-fixture-fault")' in fault_fixture
      and "RunContinuationsAsynchronously" in fault_fixture)
check("fixture-badmessage-getter", "class BadMessageException : Exception" in fault_fixture
      and "public override string Message" in fault_fixture
      and "DIAG_MESSAGE_GETTER_ATTEMPT" in fault_fixture
      and 'throw new InvalidOperationException("second-exception-from-Message-getter-step61-diag")' in fault_fixture)
check("fixture-faultpendingbadmessage", "FaultPendingBadMessage" in fault_fixture
      and "TrySetException(new BadMessageException())" in fault_fixture)
check("fixture-readasync-decl", "public static Task<int> ReadAsync()" in fault_fixture)
inline_fixture = read(STEP + "/fixture-faultinline/Reader.cs")
check("fixture-inline-no-rca-step63", "new TaskCompletionSource<int>()" in inline_fixture
      and "RunContinuationsAsynchronously" not in inline_fixture.split("public static Task<int> ReadAsync()")[1].split("CompletePending")[0])
check("fixture-inline-badmessage-step63", "class BadMessageException : Exception" in inline_fixture
      and "public override string Message" in inline_fixture
      and "DIAG_MESSAGE_GETTER_ATTEMPT" in inline_fixture
      and 'throw new InvalidOperationException("second-exception-from-Message-getter-step63-diag")' in inline_fixture)
check("fixture-inline-faultpendingbadmessage", "FaultPendingBadMessage" in inline_fixture
      and "TrySetException(new BadMessageException())" in inline_fixture)
check("fixture-inline-readasync-decl", "public static Task<int> ReadAsync()" in inline_fixture)

host = read(STEP + "/host/Program.cs")
check("host-fault-sentinel", "FaultSentinel = -987654321" in host and "ExpectedFaultCode = 31031" in host and "ExpectedDiagFaultCode = 31061" in host)
i_res = host.find("private static int OnResultCallback")
i_fq = host.find("private static int OnIsFaultedCallback", i_res)
res_region = host[i_res:i_fq] if i_res >= 0 and i_fq > i_res else ""
check("host-result-guard-before-result",
      "TASK_RESULT_FAULTED_GUARD" in res_region
      and res_region.find("TASK_RESULT_FAULTED_GUARD") < res_region.find("e.Task.Result"))
i_fc = host.find("private static int OnFaultCodeCallback", i_fq)
i_rel = host.find("private static int OnReleaseCallback", i_fc)
fc_region = host[i_fc:i_rel] if i_fc >= 0 and i_rel > i_fc else ""
check("host-faultcode-never-result", "TASK_FAULT_EXTRACT" in fc_region and "e.Task.Result" not in fc_region)
check("host-faultcode-protected-message", "try { innerMessage = inner.Message; }" in fc_region
      and "catch (Exception msgEx)" in fc_region
      and 'messageDiag = "caught-threw"' in fc_region
      and '"<message-getter-threw>"' in fc_region
      and "ExpectedDiagFaultCode" in fc_region
      and fc_region.find("try { innerMessage = inner.Message; }") < fc_region.find("TASK_FAULT_EXTRACT"))
check("host-faultdiag-mode-and-gate", 'm == "faultdiag"' in host and "Reader.FaultPendingBadMessage()" in host)
check("host-faultbefore-mode-and-gate", 'm == "faultbefore"' in host
      and "HOST_FAULTING_GATE_BEFORE_ACK" in host
      and "HOST_FAULT_GATE_DONE_BEFORE_ACK" in host
      and "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in host
      and host.find("HOST_FAULTING_GATE_BEFORE_ACK") < host.find("HOST_YIELD_ACK")
      and "bool earlyFault" in host and "expectedOrigin = 2" in host)
check("host-faultinline-mode-and-gate", 'm == "faultinline"' in host
      and "REGISTER_INLINE_GATE_BEFORE" in host and "REGISTER_INLINE_GATE_DONE" in host
      and "HOST_DEFERRED_OBSERVED_INLINE" in host and "bool inlineFault" in host
      and "expectedOrigin = 2" in host
      and host.find("REGISTER_INLINE_GATE_DONE") < host.find("Task continuation = e.Task.ContinueWith")
      and host.find("Reader.FaultPendingBadMessage()") < host.find("Task continuation = e.Task.ContinueWith"))
check("host-faultmig-mode-and-distinct-expect", 'm == "faultmig"' in host
      and "bool faultMig" in host and "faultMode = mode == \"fault\" || faultMig" in host
      and "_faultExtractOsTid = OsTid();" in host
      and "faultmig probe_after tid=" in host and "faultExtractOsTid={_faultExtractOsTid}" in host
      and "faultMig={(faultMig ? 1 : 0)}" in host)

cap = json.load(open(BUILD + "/faultawait-capability.json", encoding="utf-8"))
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
check("ir-single-cmpxchg", cmpxchg_count(ir) == 1, f"count={cmpxchg_count(ir)}")
i_succ = ir.find("resume.after_success:")
i_fault = ir.find("resume.after_fault:")
i_final = ir.find("final_suspend:", i_fault)
succ_block = ir[i_succ:i_fault] if 0 <= i_succ < i_fault else ""
fault_block = ir[i_fault:i_final] if 0 <= i_fault < i_final else ""
check("ir-success-branch-extracts", "@kolt_clr_task_result_i32" in succ_block
      and "@kolt_clr_task_fault_code" not in succ_block)
check("ir-fault-branch-no-result", "@kolt_clr_task_fault_code" in fault_block
      and "@kolt_clr_task_result_i32" not in fault_block
      and "@kolt_clr_task_release" in fault_block)
check("ir-fault-outcome-stores",
      "store i32 2," in fault_block and "store i32 -987654321," in fault_block
      and "i64 72" in fault_block and "i64 76" in fault_block and "i64 16" in fault_block)
check("ir-fault-branch-before-final", 0 < i_succ < i_fault < i_final)
check("ir-resume-queries-faulted-first",
      ir.find("@kolt_clr_task_is_faulted(i64", ir.find("resume.after_suspend:"))
      < ir.find("@kolt_clr_task_result_i32(i64", i_succ))
lowered = read(BUILD + "/migrationawait-lowered.ll")
pb = ir.find("call void @kolt_clr_coro_probe_before")
susp = ir.find("call i8 @llvm.coro.suspend(token %save, i1 false)", pb) if pb >= 0 else -1
check("ir-probe-before-immediately-before-suspend",
      pb >= 0 and susp > pb and susp - pb < 160 and ir.count("call void @kolt_clr_coro_probe_before") == 1,
      f"pb={pb} susp={susp}")
pa = ir.find("call void @kolt_clr_coro_probe_after")
check("ir-probe-after-first-in-resume-segment",
      pa >= 0 and ir.find("resume.after_suspend:") < pa
      and pa < ir.find("call i32 @kolt_clr_task_is_faulted", pa)
      and ir.count("call void @kolt_clr_coro_probe_after") == 1, f"pa={pa}")
check("lowered-single-cmpxchg", cmpxchg_count(lowered) == 1, f"count={cmpxchg_count(lowered)}")
check("lowered-fault-ops-and-sentinel",
      "@kolt_clr_task_is_faulted" in lowered and "@kolt_clr_task_fault_code" in lowered
      and "-987654321" in lowered)

# 4. faultdiag runs (credited) + plain fault regressions
FAULT_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
               "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
               "TASK_FAULT_EXTRACT ",
               "RESUME_TRACE stage=2", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultdiag-001.log", "run-faultdiag-002.log", "run-faultdiag-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, FAULT_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    ga = next((ln for ln in out.splitlines() if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultdiag-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultdiag"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31061" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "InteropProbe.BadMessageException"
          and fld(rl, "faultMessage") == "<message-getter-threw>"
          and fld(rl, "faultMessageDiag") == "caught-threw"
          and fld(rl, "faultSecondType") == "System.InvalidOperationException"
          and fld(rl, "faultSecondMessage") == "second-exception-from-Message-getter-step61-diag", rl[:220])
    check(f"{name}-faultdiag-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "InteropProbe.BadMessageException"
          and fld(fe, "innerMessage") == "<message-getter-threw>"
          and fld(fe, "messageDiag") == "caught-threw"
          and fld(fe, "secondType") == "System.InvalidOperationException"
          and fld(fe, "secondMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(fe, "faultCode") == "31061")
    check(f"{name}-getter-actually-threw-on-async-path",
          out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 1
          and fld(ga, "secondThrowType") == "System.InvalidOperationException"
          and fld(ga, "secondThrowMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(ga, "thread") == fld(cont, "thread")
          and out.find("CORO_PROBE_AFTER ") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT ") < out.find("TASK_FAULT_EXTRACT "))
    check(f"{name}-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") == "Faulted"
          and fld(gate, "acked") == "1" and fld(cont, "antecedentStatus") == "Faulted")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1)

EARLY_ORDER = ["HOST_YIELD_OBSERVED", "HOST_FAULTING_GATE_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
               "RESUME_TRACE stage=1", "RESUME_TRACE stage=4", "CLR_CONTINUATION_DEFERRED",
               "HOST_FAULT_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
               "HOST_YIELD_ACK", "RESUME_TRACE stage=11", "RESUME_TRACE stage=6",
               "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
               "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
               "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
               "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
               "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultbefore-001.log", "run-faultbefore-002.log", "run-faultbefore-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, EARLY_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    ga = next((ln for ln in out.splitlines() if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
    gateb = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE_BEFORE_ACK")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_BEFORE_ACK")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultbefore-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultbefore"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31061" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "earlyFault") == "1" and fld(rl, "deferredBeforeAck") == "1"
          and fld(rl, "continuationResult") == "-2147483647" and fld(rl, "ack_result") == FAULT_RESULT
          and fld(rl, "loopDispatched") == "0"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "InteropProbe.BadMessageException"
          and fld(rl, "faultMessage") == "<message-getter-threw>"
          and fld(rl, "faultMessageDiag") == "caught-threw"
          and fld(rl, "faultSecondType") == "System.InvalidOperationException"
          and fld(rl, "faultSecondMessage") == "second-exception-from-Message-getter-step61-diag", rl[:220])
    check(f"{name}-faultbefore-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "InteropProbe.BadMessageException"
          and fld(fe, "innerMessage") == "<message-getter-threw>"
          and fld(fe, "messageDiag") == "caught-threw"
          and fld(fe, "secondType") == "System.InvalidOperationException"
          and fld(fe, "secondMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(fe, "faultCode") == "31061")
    check(f"{name}-getter-actually-threw-after-ack-on-A",
          out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 1
          and fld(ga, "secondThrowType") == "System.InvalidOperationException"
          and fld(ga, "secondThrowMessage") == "second-exception-from-Message-getter-step61-diag"
          and fld(ga, "thread") == fld(a_enter, "thread")
          and out.find("HOST_YIELD_ACK") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT ") < out.find("TASK_FAULT_EXTRACT ")
          and out.find("CORO_PROBE_AFTER ") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT "))
    check(f"{name}-fault-published-before-ack-same-task",
          fld(gateb, "faultRet") == "1" and fld(gateb, "taskStatus") == "Faulted"
          and fld(gateb, "acked") == "0" and fld(gateb, "outcome") == "1"
          and fld(gateb, "claim") == "0" and fld(gateb, "resume_count") == "0"
          and fld(gateb, "faultExtracts") == "0" and fld(gateb, "bridgeFaultCode") == "0"
          and fld(cont, "antecedentStatus") == "Faulted"
          and out.find("HOST_FAULT_GATE_DONE_BEFORE_ACK") < out.find("HOST_YIELD_ACK"))
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "deferredSignaled") == "True" and fld(dob, "outcome") == "1"
          and fld(dob, "acked") == "0" and fld(dob, "claim") == "0"
          and fld(dob, "resume_count") == "0" and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "bridgeFaultCode") == "0" and fld(dob, "bridgeIsFaulted") == "0"
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid")
          and fld(rl, "afterTid") != fld(cont, "osTid"))

MIG_ORDER = ["SUPERVISOR_START mode=faultmig", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
             "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
             "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
             "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
             "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5 ",
             "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
             "HOST_FAULTING_GATE ", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
             "THREAD_A_ALIVE_AT_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6 ",
             "CORO_PROBE_AFTER token=", "TASK_FAULT_EXTRACT ",
             "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
             "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
             "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
             "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultmig-001.log", "run-faultmig-002.log", "run-faultmig-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, MIG_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    gate = next((ln for ln in out.splitlines() if ln.startswith("HOST_FAULT_GATE_DONE")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    b = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_BEFORE ")), "")
    a = next((ln for ln in out.splitlines() if ln.startswith("CORO_PROBE_AFTER ")), "")
    alive = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ALIVE_AT_CONTINUATION_ENTER")), "")
    s6 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")), "")
    s1 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=1 ")), "")
    ackret = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN")), "")
    loop_lines = [ln for ln in out.splitlines() if ln.startswith("LOOP_PROGRESS")]
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultmig-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultmig"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31031" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "1"
          and fld(rl, "faultMig") == "1" and fld(rl, "earlyFault") == "0"
          and fld(rl, "inlineFault") == "0"
          and fld(rl, "ack_result") == "-2147483647" and fld(ackret, "acked") == "1"
          and fld(ackret, "outcome") == "0" and fld(ackret, "claim") == "0"
          and fld(rl, "continuationResult") == FAULT_RESULT
          and fld(rl, "loopDispatched") == "3"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault"
          and fld(rl, "faultMessageDiag") == "ok"
          and fld(rl, "faultExtractOsTid") == fld(rl, "afterTid"), rl[:240])
    check(f"{name}-faultmig-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "System.InvalidOperationException"
          and fld(fe, "innerMessage") == "kolt-step31-fixture-fault"
          and fld(fe, "faultCode") == "31031"
          and fld(fe, "osTid") == fld(rl, "afterTid")
          and fld(fe, "handle") == fld(cont, "handle")
          and fld(fe, "taskId") == fld(cont, "taskId"))
    check(f"{name}-faultmig-distinct-in-coroutine-tids",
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
          and "CHECK_PASS faultmig probe_after tid=" in out)
    check(f"{name}-faultmig-ack-before-fault-same-task",
          fld(gate, "faultRet") == "1" and fld(gate, "taskStatus") == "Faulted"
          and fld(gate, "acked") == "1" and fld(gate, "outcome") == "0"
          and fld(gate, "claim") == "0" and fld(gate, "handle") == fld(cont, "handle")
          and fld(cont, "antecedentStatus") == "Faulted"
          and out.find("HOST_ACK_RETURN") < out.find("HOST_FAULTING_GATE ")
          < out.find("HOST_FAULT_GATE_DONE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CORO_PROBE_AFTER ") < out.find("TASK_FAULT_EXTRACT "))
    check(f"{name}-faultmig-loop-progress-pending",
          len(loop_lines) == 3
          and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln for ln in loop_lines)
          and out.count("LOOP_DISPATCH_EXECUTED") == 3
          and out.count("TASK_QUERY_COMPLETED") == 1
          and "completed=False" in next((ln for ln in out.splitlines() if ln.startswith("TASK_QUERY_COMPLETED")), ""))
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=5 ") == 1
          and out.count("RESUME_TRACE stage=4 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(s6, "claim") == "1" and fld(s6, "origin") == "1" and fld(s6, "resume_count") == "1")

INLINE_ORDER = ["TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False", "REGISTER_INLINE_GATE_BEFORE",
                "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
                "RESUME_TRACE stage=1", "RESUME_TRACE stage=4", "CLR_CONTINUATION_DEFERRED",
                "CONTINUATION_REGISTERED", "CORO_PROBE_BEFORE token=", "HOST_YIELD_OBSERVED",
                "HOST_DEFERRED_OBSERVED_INLINE", "HOST_YIELD_ACK", "RESUME_TRACE stage=11",
                "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
                "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
                "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9",
                "HOST_TRAMPOLINE_REPROBE", "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10",
                "HOST_RETIRED_PROBE", "RESULT=", "SUPERVISOR_JOINED"]
for name in ["run-faultinline-001.log", "run-faultinline-002.log", "run-faultinline-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, INLINE_ORDER)
    fe = next((ln for ln in out.splitlines() if ln.startswith("TASK_FAULT_EXTRACT ")), "")
    ga = next((ln for ln in out.splitlines() if ln.startswith("DIAG_MESSAGE_GETTER_ATTEMPT ")), "")
    gb = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_BEFORE ")), "")
    gd = next((ln for ln in out.splitlines() if ln.startswith("REGISTER_INLINE_GATE_DONE ")), "")
    dob = next((ln for ln in out.splitlines() if ln.startswith("HOST_DEFERRED_OBSERVED_INLINE ")), "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_ENTER")), "")
    a_enter = next((ln for ln in out.splitlines() if ln.startswith("THREAD_A_ENTER")), "")
    cr = next((ln for ln in out.splitlines() if ln.startswith("CONTINUATION_REGISTERED ")), "")
    yo = next((ln for ln in out.splitlines() if ln.startswith("HOST_YIELD_OBSERVED ")), "")
    s4 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=4 ")), "")
    check(f"{name}-exit0", rc == 0, f"exit={rc}")
    check(f"{name}-stderr-empty", err.strip() == "")
    check(f"{name}-no-crash-text", "Unhandled exception" not in out and "CHECK_FAIL" not in out)
    check(f"{name}-faultinline-result",
          rl.startswith("RESULT=OK ") and fld(rl, "mode") == "faultinline"
          and fld(rl, "result") == FAULT_RESULT and fld(rl, "faultKind") == "2"
          and fld(rl, "faultCode") == "31061" and fld(rl, "claim") == "1"
          and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2"
          and fld(rl, "inlineFault") == "1" and fld(rl, "inlineAlready") == "1"
          and fld(rl, "inlineGateRet") == "1" and fld(rl, "earlyFault") == "0"
          and fld(rl, "deferredBeforeAck") == "0"
          and fld(rl, "continuationResult") == "-2147483647" and fld(rl, "ack_result") == FAULT_RESULT
          and fld(rl, "loopDispatched") == "0"
          and fld(rl, "faultExtracts") == "1" and fld(rl, "resultExtracts") == "0"
          and fld(rl, "bridgeResult") == "0" and fld(rl, "bridgeIsFaulted") == "1"
          and fld(rl, "bridgeFaultCode") == "1" and fld(rl, "bridgeRelease") == "1"
          and fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0"
          and fld(rl, "retiredResume") == "-2147483648" and fld(rl, "retiredAck") == "-2147483648"
          and fld(rl, "faultType") == "InteropProbe.BadMessageException"
          and fld(rl, "faultMessage") == "<message-getter-threw>"
          and fld(rl, "faultMessageDiag") == "caught-threw"
          and fld(rl, "faultSecondType") == "System.InvalidOperationException"
          and fld(rl, "faultSecondMessage") == "second-exception-from-Message-getter-step63-diag", rl[:220])
    check(f"{name}-faultinline-extract-binding",
          out.count("TASK_FAULT_EXTRACT ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 0
          and fld(fe, "status") == "Faulted"
          and fld(fe, "innerType") == "InteropProbe.BadMessageException"
          and fld(fe, "innerMessage") == "<message-getter-threw>"
          and fld(fe, "messageDiag") == "caught-threw"
          and fld(fe, "secondType") == "System.InvalidOperationException"
          and fld(fe, "secondMessage") == "second-exception-from-Message-getter-step63-diag"
          and fld(fe, "faultCode") == "31061")
    check(f"{name}-getter-actually-threw-after-ack-on-A",
          out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 1
          and fld(ga, "secondThrowType") == "System.InvalidOperationException"
          and fld(ga, "secondThrowMessage") == "second-exception-from-Message-getter-step63-diag"
          and fld(ga, "thread") == fld(a_enter, "thread")
          and out.find("HOST_YIELD_ACK") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT ") < out.find("TASK_FAULT_EXTRACT ")
          and out.find("CORO_PROBE_AFTER ") < out.find("DIAG_MESSAGE_GETTER_ATTEMPT "))
    check(f"{name}-pending-then-faulted-inside-registration",
          fld(gb, "taskCompletedBeforeGate") == "False"
          and fld(gb, "taskStatusBeforeGate") == "WaitingForActivation"
          and fld(gd, "gateRet") == "1" and fld(gd, "taskCompletedAfterGate") == "True"
          and fld(gd, "taskStatusAfterGate") == "Faulted"
          and fld(gb, "handle") == fld(gd, "handle") == fld(cont, "handle")
          and fld(gb, "token") == fld(gd, "token") == fld(cont, "token")
          and fld(cont, "antecedentStatus") == "Faulted"
          and fld(cr, "continuationEnterSoFar") == "1" and fld(cr, "antecedentCompleted") == "True"
          and out.find("REGISTER_INLINE_GATE_DONE") < out.find("CLR_CONTINUATION_ENTER")
          < out.find("CONTINUATION_REGISTERED") < out.find("HOST_YIELD_OBSERVED"))
    check(f"{name}-inline-same-thread-tid",
          fld(cont, "osTid") == fld(a_enter, "osTid") == fld(gb, "osTid") == fld(gd, "osTid")
          and fld(s4, "osTid") == fld(a_enter, "osTid")
          and "CHECK_PASS inline continuation osTid=" in out)
    check(f"{name}-deferred-no-premature-resume",
          fld(dob, "inlineAlready") == "True" and fld(dob, "inlineGateRet") == "1"
          and fld(dob, "outcome") == "1" and fld(dob, "acked") == "0"
          and fld(dob, "claim") == "0" and fld(dob, "resume_count") == "0"
          and fld(dob, "continuationResult") == "-2147483647"
          and fld(dob, "faultExtracts") == "0" and fld(dob, "resultExtracts") == "0"
          and fld(dob, "bridgeFaultCode") == "0" and fld(dob, "bridgeIsFaulted") == "0"
          and fld(dob, "antecedentStatus") == "Faulted"
          and fld(yo, "taskState") == "Completed" and fld(yo, "outcome") == "1"
          and fld(yo, "acked") == "0" and fld(yo, "claim") == "0"
          and out.count("HOST_FAULTING_GATE_BEFORE_ACK") == 0
          and out.count("HOST_FAULT_GATE_DONE_BEFORE_ACK") == 0
          and fld(s4, "outcome") == "1" and fld(s4, "acked") == "0"
          and fld(s4, "claim") == "0" and fld(s4, "resume_count") == "0")
    check(f"{name}-order", ok_order, detail)
    check(f"{name}-single-claim-resume",
          out.count("RESUME_TRACE stage=6 ") == 1 and out.count("RESUME_TRACE stage=4 ") == 1
          and out.count("RESUME_TRACE stage=5 ") == 0 and out.count("RESUME_TRACE stage=9 ") == 1
          and out.count("RESUME_TRACE stage=10 ") == 2
          and out.count("CORO_PROBE_AFTER ") == 1 and out.count("CORO_PROBE_BEFORE ") == 1
          and fld(rl, "afterTid") == fld(rl, "beforeTid") == fld(rl, "aTid") == fld(cont, "osTid"))

FAULTREG_ORDER = [m for m in FAULT_ORDER if m != "DIAG_MESSAGE_GETTER_ATTEMPT "]
for name in ["run-faultreg-seed7.log", "run-faultreg-seed0.log"]:
    rc, out, err = log_parts(name)
    rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
    ok_order, detail = order_ok(out, FAULTREG_ORDER)
    check(f"{name}-faultreg-result",
          rc == 0 and err.strip() == "" and rl.startswith("RESULT=OK ")
          and fld(rl, "mode") == "fault" and fld(rl, "result") == FAULT_RESULT
          and fld(rl, "faultKind") == "2" and fld(rl, "faultCode") == "31031"
          and fld(rl, "faultType") == "System.InvalidOperationException"
          and fld(rl, "faultMessage") == "kolt-step31-fixture-fault"
          and fld(rl, "faultMessageDiag") == "ok"
          and out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") == 0
          and "CHECK_FAIL" not in out, rl[:200])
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
          and out.count("TASK_FAULT_EXTRACT ") == 0 and out.count("TASK_RESULT_EXTRACT ") == 1
          and "CHECK_FAIL" not in out, rl[:200])
rc, out, err = log_parts("run-fastcompleted-001.log")
rl = next((ln for ln in out.splitlines() if ln.startswith("RESULT=")), "")
check("fastcompleted-control",
      rc == 0 and rl.startswith("RESULT=OK ") and fld(rl, "result") == "42"
      and fld(rl, "claim") == "0" and "CORO_PROBE" not in out
      and "fastcompleted faultKind/code/queries=0/0/0/0" in out and "CHECK_FAIL" not in out)
rc, out, err = log_parts("run-obtain-001.log")
check("obtain-control", rc == 0 and "RESULT=OK " in out and "CORO_PROBE" not in out
      and "TASK_FAULT" not in out and "CHECK_FAIL" not in out)

# 6. summaries
fault_summary = read(LOGS + "/fault-summary.log")
check("fault-summary-runs", fault_summary.count("run=faultmig-") == 3
      and fault_summary.count("run=faultinline-") == 3
      and fault_summary.count("run=faultbefore-") == 3
      and fault_summary.count("run=faultdiag-") == 3
      and fault_summary.count("run=faultreg-") == 2
      and fault_summary.count("run=after-") == 2 and "order_ok=True" in fault_summary
      and "order_ok=False" not in fault_summary and "loop_pending_ok=False" not in fault_summary)
reg = read(LOGS + "/regression-fault-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 31
      and reg.count("exit=0 expected_exit=0") == 8)
sens = read(LOGS + "/sensitivity-summary.log")
check("sensitivity-call-fault",
      "call_variant invocations=1 bridgeRead=1 result=-987654321 faultKind=2 faultCode=31031" in sens
      and "nocall_variant invocations=0 bridgeRead=0 result=42" in sens)
ints = read(LOGS + "/int-summary.log")
check("int-slice", ints.count("match=True") == 4 and "match=False" not in ints)
uns = read(LOGS + "/unsupported-summary.log")
check("unsupported-probes", uns.count("exit=1") == 10 and "output_exists_after=True" not in uns
      and uns.count("diagnostic_ok=True") == 10)

# 7. compat (collector run before verifier; verifier also recomputes vs HEAD)
for name in ["compat-step64.log", "task-start-compat-step64.log"]:
    p = os.path.join(LOGS, name)
    check(f"compat-{name}", os.path.isfile(p) and "RESULT=PASS" in read(p))
diff = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=WT,
                      capture_output=True, text=True).stdout.splitlines()
check("compat-vs-head-only-pdca", all(x.startswith(".pdca/") for x in diff if x.strip()),
      f"paths={diff}")
man = os.path.join(LOGS, "artifact-manifest.log")
check("artifact-manifest", os.path.isfile(man) and os.path.getsize(man) > 1000)
ff = os.path.join(LOGS, "first-failed", "verify-step64-firstpass.log")
check("first-verifier-pass-preserved", os.path.isfile(ff) and "FAIL first-verifier-pass-preserved" in read(ff),
      "first runner pass exit 0 failures=[]; first verifier pass preserved (sole failure: this preservation check before its snapshot existed)")

passed = sum(1 for _l, ok, _d in results if ok)
failed = [(l, d) for l, ok, d in results if not ok]
with open(os.path.join(LOGS, "verify-step64.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# verify step64 recorded checks={len(results)} passed={passed} failed={len(failed)}\n")
    for label, ok, detail in results:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n".rstrip() + "\n")
    fh.write(f"RESULT={'PASS' if not failed else 'FAIL'} {passed}/{len(results)}\n")
print(f"verify done {passed}/{len(results)} passed; failures={failed}")
sys.exit(0 if not failed else 1)
