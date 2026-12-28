#!/usr/bin/env python3
"""Step 55 verifier: pins predecessor artifacts, checks the two-channel
async ABI in compiler/host/IR, and re-parses every run log (deferred ack,
target payloads as success, fault/cancel/fast preservation, retired
sequential probes with unchanged counters). Writes logs/verify-step55.log.
Exit 0 iff all checks pass."""
import hashlib
import os
import re
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"
LOGS = S55 + "/logs"
S39 = WT + "/.pdca/issue-104-105/rv1/step39"
S52 = WT + "/.pdca/issue-104-105/rv1/step52"
S53 = WT + "/.pdca/issue-104-105/rv1/step53"
S54 = WT + "/.pdca/issue-104-105/rv1/step54"

checks = []
lines = []


def sha(p):
    if not os.path.isfile(p):
        return "MISSING"
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def check(name, cond, detail=""):
    checks.append((name, bool(cond)))
    lines.append(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())
    return cond


def pin(path, want, label):
    got = sha(path)
    return check(f"pin-{label}", got == want, f"sha256={got[:16]}… expected={want[:16]}…")


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def seg(text, start_marker):
    i = text.find(start_marker)
    if i < 0:
        return ""
    j = text.find("\ndefine ", i + 1)
    return text[i:] if j < 0 else text[i:j]


# ---- predecessor pins ----
pin(S39 + "/compiler/kolt_repeat_native.py", "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504", "step39-compiler")
pin(S39 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step39-bridge")
pin(S39 + "/observation-step39.md", "e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0", "step39-observation")
pin(S39 + "/host/Program.cs", "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0", "step39-host")
pin(S39 + "/fixture-pending/Reader.cs", "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91", "step39-fixture-pending")
pin(S39 + "/fixture-cancel/Reader.cs", "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5", "step39-fixture-cancel")
pin(S39 + "/fixture-completed/Reader.cs", "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3", "step39-fixture-completed")
pin(S39 + "/samples/migrationawait.kolt", "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4", "step39-sample")
pin(S52 + "/observation-step52.md", "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044", "step52-observation")
pin(S53 + "/observation-step53.md", "495d4356c5c3ce8567b7f9d581be2a64019865f647346d225267ca28e35da5b5", "step53-observation")
pin(S54 + "/observation-step54.md", "1cbdb2b0d112f51006033f20ce54aac2dd76ada22cee1649c0fe3d199f54eeff", "step54-observation")

# ---- step55 candidate pins ----
pin(S55 + "/observation-step55.md", "5a40eea03cbc9b39ed5c148b10e7953b209ab718128e16c64928a55b8802be9d", "step55-observation")
pin(S55 + "/compiler/kolt_async_outcome.py", "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf", "step55-compiler")
pin(S55 + "/host/Program.cs", "fce6d23cd07a1dff8809d6bc1be60cd0b4ba4cacfd4ce2825fefa0feb074d7e4", "step55-host")
pin(S55 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step55-bridge")
check("step55-bridge-identical-step39", sha(S55 + "/bridge/bridge.c") == sha(S39 + "/bridge/bridge.c"))
pin(S55 + "/run_step55.py", "4b27db3bdd81cc925a645c6f471f32d8cfa7d6f7531e06b52aa7b5ec1384789d", "step55-runner")
pin(S55 + "/collect_compat55.py", "559af26afe8b4ca39bada0907a62bc8c7df0bd6a477e3a06f37579e9c5d63a7d", "step55-compat-collector")
pin(S55 + "/transform55.py", "a43ae9617c91147f7faf12ad493d9fbcb9bc2e391682a477efdd94e50e936e9e", "step55-transform")
pin(S55 + "/samples/migrationawait.kolt", "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4", "step55-sample")
pin(S55 + "/build/migrationawait.ll", "eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57", "step55-pre-ir")
pin(S55 + "/build/libasyncoutcome.so", "c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a", "step55-lib")

# ---- compiler source shape ----
csrc = open(S55 + "/compiler/kolt_async_outcome.py", encoding="utf-8").read()
check("compiler-no-deferred-sentinel-return", "ret i32 -2147483647" not in csrc)
check("compiler-no-retired-sentinel-return", "ret i32 -2147483648" not in csrc)
check("compiler-resume-sig", "define void @kolt_resume_token(i8* %hnd, i32* %payload.out, i32* %outcome.out)" in csrc)
check("compiler-ack-sig", "define void @kolt_token_ack_yield(i8* %hnd, i32* %payload.out, i32* %outcome.out)" in csrc)
check("compiler-claim-sig", "define internal void @kolt_token_try_claim_resume(i8* %tok, i32 %origin, i32* %payload.out, i32* %outcome.out)" in csrc)
check("compiler-entry-init-outcome2-x2", csrc.count('store i32 2, i32* %outcome.out') == 2)
check("compiler-deferred-store-outcome1", 'store i32 1, i32* %outcome.out' in csrc)
check("compiler-finish-store-result-outcome0", 'store i32 %res, i32* %payload.out' in csrc and 'store i32 0, i32* %outcome.out' in csrc)

# ---- host source shape ----
hsrc = open(S55 + "/host/Program.cs", encoding="utf-8").read()
check("host-no-sentinel-names", "DeferredSentinel" not in hsrc and "RetiredSentinel" not in hsrc)
check("host-delegate-out", "delegate void ResumeTokenFn(IntPtr token, out int payload, out int outcome)" in hsrc)
check("host-classify-by-outcome", "if (rOutcome == OutcomeDeferred)" in hsrc and "else if (rOutcome == OutcomeRetired)" in hsrc)
check("host-outcome-consts", "OutcomeSuccess = 0" in hsrc and "OutcomeDeferred = 1" in hsrc and "OutcomeRetired = 2" in hsrc)

# ---- IR segments ----
for irname in ("build/migrationawait.ll", "build/migrationawait-lowered.ll"):
    ir = open(S55 + "/" + irname, encoding="utf-8").read()
    for fname in ("@kolt_token_try_claim_resume", "@kolt_resume_token", "@kolt_token_ack_yield"):
        s = seg(ir, "define void " + fname) or seg(ir, "define internal void " + fname)
        check(f"{irname}-{fname}-present", bool(s))
        check(f"{irname}-{fname}-no-sentinel-literals", "-2147483647" not in s and "-2147483648" not in s)
    s_resume = seg(ir, "define void @kolt_resume_token")
    s_ack = seg(ir, "define void @kolt_token_ack_yield")
    check(f"{irname}-resume-entry-init", "store i32 2, i32* %outcome.out" in s_resume)
    check(f"{irname}-ack-entry-init", "store i32 2, i32* %outcome.out" in s_ack)
    check(f"{irname}-resume-resolves-first", "kolt_clr_token_resolve_handle" in s_resume and "kolt_clr_token_stale_trace" in s_resume)
    check(f"{irname}-ack-resolves-first", "kolt_clr_token_resolve_handle" in s_ack and "kolt_clr_token_stale_trace" in s_ack)

# ---- nm symbols ----
nm = open(LOGS + "/nm-lib-migrationawait.log", encoding="utf-8").read()
for sym in ("kolt_resume_token", "kolt_token_ack_yield", "caller"):
    check(f"nm-{sym}", sym in nm)

# ---- descriptor identity ----
mb = open(LOGS + "/metadata-blob-compare.log", encoding="utf-8").read()
check("metadata-all-resolved-equal", "all_resolved_equal=True" in mb)

# ---- unsupported probes ----
us = open(LOGS + "/unsupported-summary.log", encoding="utf-8").read()
check("probe-tampered-exit1", "tampered-descriptor exit=1 diag=True output_exists_after=False" in us)
check("probe-nodescriptor-exit1", "no-descriptor exit=1 diag=True output_exists_after=False" in us)

# ---- compat ----
for cf in ("compat-step55.log", "task-start-compat-step55.log"):
    txt = open(LOGS + "/" + cf, encoding="utf-8").read()
    check(f"compat-{cf}", "RESULT=PASS" in txt)


def runlog(name):
    return open(LOGS + "/" + name, encoding="utf-8").read()


def result_line(out):
    for ln in out.splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


def check_pending(logname, seed, gate, mode="after"):
    out = runlog(logname)
    rl = result_line(out)
    expected = seed + gate
    tag = logname.replace("run-", "").replace(".log", "")
    check(f"{tag}-result-ok", rl.startswith("RESULT=OK ") and f"mode={mode}" in rl)
    check(f"{tag}-result-payload", fld(rl, "result") == str(expected), fld(rl, "result") or "")
    check(f"{tag}-seed-gate", fld(rl, "seed") == str(seed) and fld(rl, "gateValue") == str(gate))
    check(f"{tag}-cont-outcome0-payload", fld(rl, "cont_outcome") == "0" and fld(rl, "cont_payload") == str(expected))
    check(f"{tag}-ack-outcome1-dummy", fld(rl, "ack_outcome") == "1" and fld(rl, "ack_payload") == "0")
    check(f"{tag}-claim-resume-once", fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1")
    check(f"{tag}-destroys-release-once", fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0")
    check(f"{tag}-retired-outcome2-dummy", fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredResume") == "0"
          and fld(rl, "retiredAck") == "2" and fld(rl, "retiredAckPayload") == "0")
    ack = next((ln for ln in out.splitlines() if ln.startswith("HOST_ACK_RETURN ")), "")
    check(f"{tag}-ack-line-fields", fld(ack, "ack_outcome") == "1" and fld(ack, "ack_payload") == "0"
          and fld(ack, "acked") == "1" and fld(ack, "claim") == "0")
    ex = next((ln for ln in out.splitlines() if ln.startswith("TASK_RESULT_EXTRACT ")), "")
    check(f"{tag}-extract-equals-gate", fld(ex, "result") == str(gate), fld(ex, "result") or "")
    cont = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_AFTER_TRAMPOLINE ")), "")
    check(f"{tag}-trampoline-payload-outcome", fld(cont, "trampoline_result") == str(expected) and fld(cont, "trampoline_outcome") == "0")
    st2 = next((ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=2 ")), "")
    check(f"{tag}-stage2-result", fld(st2, "result") == str(expected), fld(st2, "result") or "")
    check(f"{tag}-stage5-deferred", "RESUME_TRACE stage=5 " in out)
    check(f"{tag}-stage6-claimed", "RESUME_TRACE stage=6 " in out and "claim=1" in next(ln for ln in out.splitlines() if ln.startswith("RESUME_TRACE stage=6 ")))
    check(f"{tag}-stage13-retired-x2", out.count("RESUME_TRACE stage=13 ") == 2, str(out.count("RESUME_TRACE stage=13 ")))
    rp = next((ln for ln in out.splitlines() if ln.startswith("HOST_RETIRED_PROBE ")), "")
    check(f"{tag}-retired-counters-unchanged", "contEnterSum_before_after=2/2" in rp and "bridgeCounters_before_after=3/3" in rp and "destroys_before_after=2/2" in rp, rp[:160])
    ia, ic, ie = out.find("HOST_ACK_RETURN "), out.find("CLR_CONTINUATION_ENTER "), out.find("TASK_RESULT_EXTRACT ")
    check(f"{tag}-ordering-ack-cont-extract", 0 <= ia < ic < ie, f"{ia}/{ic}/{ie}")
    check(f"{tag}-continuation-extract-once", out.count("CLR_CONTINUATION_ENTER ") == 1 and out.count("TASK_RESULT_EXTRACT ") == 1)
    check(f"{tag}-lib-loaded-once", out.count("HOST_LIB_LOADED") == 1)
    check(f"{tag}-no-check-fail", "CHECK_FAIL" not in out and "Unhandled exception" not in out)


check_pending("run-after-seed7.log", 7, 35)
check_pending("run-outcome-minus2147483647.log", -2147483640, -7)
check_pending("run-outcome-minus2147483648.log", -2147483648, 0)

# reprobe in canonical after run
out7 = runlog("run-after-seed7.log")
check("after-reprobe-outcome0-once", "HOST_TRAMPOLINE_REPROBE" in out7 and "second_outcome=0" in out7 and "resume_count_after=1" in out7)

# fastcompleted
out = runlog("run-fastcompleted-001.log")
rl = result_line(out)
check("fast-result-ok", rl.startswith("RESULT=OK ") and "mode=fastcompleted" in rl and fld(rl, "result") == "42")
check("fast-no-register-claim0", fld(rl, "bridgeRegister") == "0" and fld(rl, "claim") == "0")
check("fast-retired-outcome2", fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredResume") == "0" and fld(rl, "retiredAck") == "2")

# fault / cancel
for logname, mode, payload, kind in [("run-fault-seed7.log", "fault", "-987654321", "2"),
                                     ("run-cancel-seed7.log", "cancel", "-987654322", "3")]:
    out = runlog(logname)
    rl = result_line(out)
    check(f"{mode}-result-ok", rl.startswith("RESULT=OK ") and f"mode={mode}" in rl)
    check(f"{mode}-payload-kind", fld(rl, "result") == payload and fld(rl, "outcomeKind") == kind)
    check(f"{mode}-cont-outcome0", fld(rl, "cont_outcome") == "0" and fld(rl, "cont_payload") == payload)
    check(f"{mode}-ack-deferred", fld(rl, "ack_outcome") == "1" and fld(rl, "ack_payload") == "0")
    check(f"{mode}-no-result-extract", fld(rl, "bridgeResult") == "0")
    check(f"{mode}-retired-outcome2", fld(rl, "retiredResumeOutcome") == "2")

# obtain
out = runlog("run-obtain-001.log")
check("obtain-ok", "RESULT=OK" in result_line(out) and "mode=obtain" in result_line(out))

# first-failed preservation
for fn in ("build-host-cancel.log",):
    check(f"firstfailed-{fn}", os.path.isfile(LOGS + "/first-failed/" + fn))
for fn in ("run-outcome-minus2147483647.log",):
    check(f"firstfailed-runner-{fn}", os.path.isfile(LOGS + "/first-failed-runner-order/" + fn))

npass = sum(1 for _, ok in checks if ok)
lines.insert(0, f"# verify step55 recorded checks={len(checks)}")
with open(LOGS + "/verify-step55.log", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines) + f"\nRESULT {'PASS' if npass == len(checks) else 'FAIL'} {npass}/{len(checks)}\n")
print(f"verify55 {npass}/{len(checks)} PASS" if npass == len(checks) else f"verify55 {npass}/{len(checks)} FAIL")
sys.exit(0 if npass == len(checks) else 1)
