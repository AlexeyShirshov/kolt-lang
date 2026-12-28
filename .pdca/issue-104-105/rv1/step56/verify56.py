#!/usr/bin/env python3
"""Step 56 verifier: pins predecessor and candidate artifacts, checks the
two-channel ABI in compiler/host/IR, and re-parses every run log (four
before/inline extreme-payload targets with registration/publication/ack
ordering and continuation-thread identity, after/fastcompleted/obtain
preservation controls, retired probes, first-failed runner preservation).
Writes logs/verify-step56.log. Exit 0 iff all checks pass."""
import hashlib
import os
import re
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S56 = WT + "/.pdca/issue-104-105/rv1/step56"
LOGS = S56 + "/logs"
S39 = WT + "/.pdca/issue-104-105/rv1/step39"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"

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


def line_of(out, prefix):
    return next((ln for ln in out.splitlines() if ln.startswith(prefix)), "")


def result_line(out):
    return line_of(out, "RESULT=")


# ---- predecessor pins ----
pin(S39 + "/compiler/kolt_repeat_native.py", "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504", "step39-compiler")
pin(S39 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step39-bridge")
pin(S39 + "/observation-step39.md", "e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0", "step39-observation")
pin(S55 + "/compiler/kolt_async_outcome.py", "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf", "step55-compiler")
pin(S55 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step55-bridge")
pin(S55 + "/observation-step55.md", "5a40eea03cbc9b39ed5c148b10e7953b209ab718128e16c64928a55b8802be9d", "step55-observation")
pin(S55 + "/samples/migrationawait.kolt", "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4", "step55-sample")
pin(S55 + "/fixture-pending/Reader.cs", "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91", "step55-fixture-pending")
pin(S55 + "/fixture-completed/Reader.cs", "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3", "step55-fixture-completed")
pin(S55 + "/evidence-round1/fixture-inline/Reader.cs", "f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27", "step55-fixture-inline")
pin(S55 + "/inspector/Program.cs", "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb", "step55-inspector")
pin(S55 + "/evidence-round1/host-handoff/Program.cs", "bd6249c48fc800cf126f31c1a07fe01b81ea65ff86ce576546a780c7c3558caa", "step55-round1-hosthandoff")
pin(S55 + "/build/libasyncoutcome.so", "c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a", "step55-lib")

# ---- step56 candidate pins ----
pin(S56 + "/compiler/kolt_async_outcome.py", "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf", "step56-compiler")
pin(S56 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step56-bridge")
pin(S56 + "/samples/migrationawait.kolt", "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4", "step56-sample")
pin(S56 + "/fixture-pending/Reader.cs", "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91", "step56-fixture-pending")
pin(S56 + "/fixture-inline/Reader.cs", "f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27", "step56-fixture-inline")
pin(S56 + "/fixture-completed/Reader.cs", "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3", "step56-fixture-completed")
pin(S56 + "/inspector/Program.cs", "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb", "step56-inspector")
pin(S56 + "/host-handoff/Program.cs", "5678eac4d7c86c1143459be924a324f8d2030f0fdabedc5d8dddbd6c8a664378", "step56-hosthandoff")
pin(S56 + "/transform56.py", "12b6d7149bbb9555d8ba3db5ab3b86f9e9ac8ea590e5f02d11c56f3bab8eb62b", "step56-transform")
pin(S56 + "/fix_runner56.py", "804b8000a80a348db481263cbeffe114cefc6b99afd17b2d9bb2c483fdcb2c28", "step56-fixrunner")
pin(S56 + "/run_step56.py", "c42b4e82119e0c1ccbd16fb4ab2ff38dcc91eacea2581a9a634596a5fdba08f0", "step56-runner")
pin(S56 + "/collect_compat56.py", "0318cd369f8937b1bca5ccd167f81536588fcb5ea925f91bb909b579ffc86e69", "step56-compat")
pin(S56 + "/build/migrationawait.ll", "eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57", "step56-pre-ir")
pin(S56 + "/build/migrationawait-lowered.ll", "9ed54f43fd4dddde54ac5ed162b05a3acac258e9f24ea738f7eda46e408ca4eb", "step56-lowered-ir")
pin(S56 + "/build/migrationawait.o", "cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5", "step56-obj")
pin(S56 + "/build/libasyncoutcome.so", "c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a", "step56-lib")
check("step56-lib-identical-step55", sha(S56 + "/build/libasyncoutcome.so") == sha(S55 + "/build/libasyncoutcome.so"))
check("step56-preir-identical-step55", sha(S56 + "/build/migrationawait.ll") == sha(S55 + "/build/migrationawait.ll"))

# lowered IR differs from step55 only in the ModuleID path comment line
low56 = open(S56 + "/build/migrationawait-lowered.ll", encoding="utf-8").read().splitlines()
low55 = open(S55 + "/build/migrationawait-lowered.ll", encoding="utf-8").read().splitlines()
check("lowered-differs-only-moduleid",
      len(low56) == len(low55) and low56[0].startswith("; ModuleID =") and low55[0].startswith("; ModuleID =")
      and low56[1:] == low55[1:])

# ---- compiler source shape ----
csrc = open(S56 + "/compiler/kolt_async_outcome.py", encoding="utf-8").read()
check("compiler-no-deferred-sentinel-return", "ret i32 -2147483647" not in csrc)
check("compiler-no-retired-sentinel-return", "ret i32 -2147483648" not in csrc)
check("compiler-resume-sig", "define void @kolt_resume_token(i8* %hnd, i32* %payload.out, i32* %outcome.out)" in csrc)
check("compiler-ack-sig", "define void @kolt_token_ack_yield(i8* %hnd, i32* %payload.out, i32* %outcome.out)" in csrc)
check("compiler-entry-init-outcome2-x2", csrc.count('store i32 2, i32* %outcome.out') == 2)

# ---- host source shape (gate parameterisation) ----
hsrc = open(S56 + "/host-handoff/Program.cs", encoding="utf-8").read()
check("host-delegate-out", "delegate void ResumeTokenFn(IntPtr token, out int payload, out int outcome)" in hsrc)
check("host-outcome-consts", "OutcomeSuccess = 0" in hsrc and "OutcomeDeferred = 1" in hsrc and "OutcomeRetired = 2" in hsrc)
check("host-classify-by-outcome", "if (rOutcome == OutcomeDeferred)" in hsrc and "else if (rOutcome == OutcomeRetired)" in hsrc)
check("host-no-sentinel-names", "DeferredSentinel" not in hsrc and "RetiredSentinel" not in hsrc)
check("host-gate-field", "private static int _gateValue = 35;" in hsrc)
check("host-gate-cli-parse", "needsGate && !int.TryParse(args[3], out _gateValue)" in hsrc)
check("host-gate-calls-x3", hsrc.count("Reader.CompletePending(_gateValue)") == 3, str(hsrc.count("Reader.CompletePending(_gateValue)")))
check("host-no-fixed-gate35-call", "CompletePending(35)" not in hsrc)
check("host-pending-seed-plus-gate", "seed + _gateValue" in hsrc)
check("host-inline-thread-expect", "inline continuation osTid={_continuationOsTid} expected same thread A=" in hsrc)
check("host-before-thread-expect", "before continuation osTid={_continuationOsTid} expected a pool thread distinct from A=" in hsrc)
check("host-result-gatevalue", "gateValue={_gateValue}" in hsrc)

# ---- IR segments ----
for irname in ("build/migrationawait.ll", "build/migrationawait-lowered.ll"):
    ir = open(S56 + "/" + irname, encoding="utf-8").read()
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

nm = open(LOGS + "/nm-lib-migrationawait.log", encoding="utf-8").read()
for sym in ("kolt_resume_token", "kolt_token_ack_yield", "caller"):
    check(f"nm-{sym}", sym in nm)

mb = open(LOGS + "/metadata-blob-compare.log", encoding="utf-8").read()
check("metadata-all-resolved-equal", "all_resolved_equal=True" in mb)

us = open(LOGS + "/unsupported-summary.log", encoding="utf-8").read()
check("probe-tampered-exit1", "tampered-descriptor exit=1 diag=True output_exists_after=False" in us)
check("probe-nodescriptor-exit1", "no-descriptor exit=1 diag=True output_exists_after=False" in us)

for cf in ("compat-step56.log", "task-start-compat-step56.log"):
    txt = open(LOGS + "/" + cf, encoding="utf-8").read()
    check(f"compat-{cf}", "RESULT=PASS" in txt)

summ = open(LOGS + "/summary.log", encoding="utf-8").read()
check("summary-lib-ids", "lib_sha256=c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a" in summ
      and "step55_lib_sha256=c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a" in summ)


def runlog(name):
    return open(LOGS + "/" + name, encoding="utf-8").read()


def check_target(logname, mode, seed, gate):
    out = runlog(logname)
    rl = result_line(out)
    expected = seed + gate
    tag = logname.replace("run-", "").replace(".log", "").replace("-", "_")
    check(f"{tag}-result-ok", rl.startswith("RESULT=OK ") and fld(rl, "mode") == mode)
    check(f"{tag}-payload-as-data", fld(rl, "result") == str(expected) and fld(rl, "seed") == str(seed)
          and fld(rl, "gateValue") == str(gate), fld(rl, "result") or "")
    check(f"{tag}-ack-success-payload", fld(rl, "ack_outcome") == "0" and fld(rl, "ack_payload") == str(expected))
    check(f"{tag}-cont-deferred-dummy", fld(rl, "cont_outcome") == "1" and fld(rl, "cont_payload") == "0")
    check(f"{tag}-claim-resume-once-origin2", fld(rl, "claim") == "1" and fld(rl, "resume_count") == "1" and fld(rl, "origin") == "2")
    check(f"{tag}-destroys-release-once", fld(rl, "destroys") == "2" and fld(rl, "tokenRelease") == "1/0")
    check(f"{tag}-retired-outcome2-dummy", fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredResume") == "0"
          and fld(rl, "retiredAck") == "2" and fld(rl, "retiredAckPayload") == "0" and fld(rl, "retiredClaim") == "1")
    check(f"{tag}-bridges-once-register1", fld(rl, "bridgeRead") == "1" and fld(rl, "bridgeIsCompleted") == "1"
          and fld(rl, "bridgeResult") == "1" and fld(rl, "bridgeRelease") == "1" and fld(rl, "bridgeRegister") == "1")
    ex = line_of(out, "TASK_RESULT_EXTRACT ")
    check(f"{tag}-extract-equals-gate", fld(ex, "result") == str(gate) and fld(ex, "completed_before_extract") == "True",
          fld(ex, "result") or "")
    check(f"{tag}-extract-once", out.count("TASK_RESULT_EXTRACT ") == 1 and out.count("CLR_CONTINUATION_ENTER ") == 1)
    st4 = line_of(out, "RESUME_TRACE stage=4 ")
    check(f"{tag}-stage4-deferred-no-resume", bool(st4) and fld(st4, "outcome") == "1" and fld(st4, "acked") == "0"
          and fld(st4, "claim") == "0" and fld(st4, "resume_count") == "0")
    check(f"{tag}-no-stage5", "RESUME_TRACE stage=5 " not in out)
    st6 = line_of(out, "RESUME_TRACE stage=6 ")
    check(f"{tag}-stage6-claim", bool(st6) and fld(st6, "claim") == "1" and fld(st6, "origin") == "2"
          and fld(st6, "resume_count") == "1" and fld(st6, "acked") == "1")
    st2 = line_of(out, "RESUME_TRACE stage=2 ")
    check(f"{tag}-stage2-result-boundary", bool(st2) and fld(st2, "result") == str(expected) and fld(st2, "origin") == "2")
    check(f"{tag}-claim-order-stage6-extract-stage2",
          0 <= out.find("RESUME_TRACE stage=6 ") < out.find("TASK_RESULT_EXTRACT ") < out.find("RESUME_TRACE stage=2 "))
    check(f"{tag}-stage13-retired-x2", out.count("RESUME_TRACE stage=13 ") == 2, str(out.count("RESUME_TRACE stage=13 ")))
    rp = line_of(out, "HOST_RETIRED_PROBE ")
    check(f"{tag}-retired-counters-unchanged", fld(rp, "resume_outcome") == "2" and fld(rp, "ack_result") == "2"
          and fld(rp, "retired_claim_before") == "1" and fld(rp, "retired_claim_after") == "1")
    q = line_of(out, "TASK_QUERY_COMPLETED ")
    check(f"{tag}-pending-branch-not-fastpath", fld(q, "completed") == "False", fld(q, "completed") or "")
    yld = line_of(out, "HOST_YIELD_OBSERVED ")
    cont = line_of(out, "CLR_CONTINUATION_ENTER ")
    ack = line_of(out, "HOST_ACK_RETURN ")
    check(f"{tag}-identity-yield-cont", fld(yld, "handle") == fld(cont, "handle") and fld(yld, "taskId") == fld(cont, "taskId")
          and fld(yld, "token") == fld(cont, "token"))
    check(f"{tag}-identity-yield-ack", fld(yld, "handle") == fld(ack, "handle") and fld(yld, "token") == fld(ack, "token"))
    pa = line_of(out, "CORO_PROBE_AFTER_OBSERVED ")
    check(f"{tag}-same-frame-probe-once", fld(pa, "beforeSeq") == "1" and fld(pa, "afterSeq") == "1"
          and fld(pa, "child") == fld(yld, "child") and fld(pa, "child") == fld(pa, "tokenChildNow"))
    check(f"{tag}-no-check-fail", "CHECK_FAIL" not in out and "Unhandled exception" not in out)
    check(f"{tag}-host-expect-inline-thread" if mode == "inline" else f"{tag}-host-expect-before-thread",
          ("inline continuation osTid=" in out and "CHECK_PASS inline continuation osTid=" in out) if mode == "inline"
          else ("before continuation osTid=" in out and "CHECK_PASS before continuation osTid=" in out))
    ta = line_of(out, "THREAD_A_ENTER ")
    a_tid = fld(ta, "osTid")
    if mode == "inline":
        gb = line_of(out, "REGISTER_INLINE_GATE_BEFORE ")
        gd = line_of(out, "REGISTER_INLINE_GATE_DONE ")
        reg = line_of(out, "CONTINUATION_REGISTERED ")
        check(f"{tag}-inline-gate-inside-registration", fld(gb, "taskCompletedBeforeGate") == "False"
              and fld(gb, "gateValue") == str(gate) and fld(gd, "gateRet") == "1"
              and fld(gd, "taskCompletedAfterGate") == "True" and fld(gd, "gateValue") == str(gate))
        check(f"{tag}-inline-same-thread-A", fld(gb, "osTid") == a_tid and fld(gd, "osTid") == a_tid
              and fld(cont, "osTid") == a_tid)
        check(f"{tag}-inline-cont-before-registered-mark", fld(reg, "continuationEnterSoFar") == "1"
              and fld(reg, "antecedentCompleted") == "True")
        seq = [out.find("TASK_QUERY_COMPLETED "), out.find("REGISTER_INLINE_GATE_BEFORE "),
               out.find("CLR_CONTINUATION_ENTER "), out.find("RESUME_TRACE stage=4 "),
               out.find("\nCONTINUATION_REGISTERED "), out.find("HOST_YIELD_OBSERVED "),
               out.find("HOST_DEFERRED_OBSERVED "), out.find("RESUME_TRACE stage=6 ")]
        check(f"{tag}-inline-ordering", all(x >= 0 for x in seq) and seq == sorted(seq), str(seq))
        check(f"{tag}-inline-yield-after-publication", fld(yld, "taskState") == "Completed" and fld(yld, "outcome") == "1"
              and fld(yld, "acked") == "0" and fld(yld, "claim") == "0")
        dfr = line_of(out, "HOST_DEFERRED_OBSERVED ")
        check(f"{tag}-inline-deferred-already", fld(dfr, "inlineAlready") == "True" and fld(dfr, "outcome") == "1")
    else:
        gl = line_of(out, "HOST_GATE_COMPLETED_BEFORE_ACK ")
        dfr = line_of(out, "HOST_DEFERRED_OBSERVED ")
        check(f"{tag}-before-yield-pending-unacked", fld(yld, "taskState") == "Pending" and fld(yld, "outcome") == "0"
              and fld(yld, "acked") == "0" and fld(yld, "claim") == "0")
        check(f"{tag}-before-gate-before-ack", fld(gl, "gateValue") == str(gate) and fld(gl, "completeRet") == "1"
              and fld(gl, "taskState") == "Completed" and fld(gl, "acked") == "0" and fld(gl, "osTid") == a_tid)
        check(f"{tag}-before-continuation-pool-thread", bool(fld(cont, "osTid")) and fld(cont, "osTid") != a_tid)
        check(f"{tag}-before-deferred-observed", fld(dfr, "outcome") == "1" and fld(dfr, "acked") == "0"
              and fld(dfr, "claim") == "0" and fld(dfr, "continuationOutcome") == "1")
        seq = [out.find("HOST_YIELD_OBSERVED "), out.find("HOST_GATE_COMPLETED_BEFORE_ACK "),
               out.find("CLR_CONTINUATION_ENTER "), out.find("RESUME_TRACE stage=4 "),
               out.find("HOST_DEFERRED_OBSERVED "), out.find("HOST_YIELD_ACK "),
               out.find("RESUME_TRACE stage=6 ")]
        check(f"{tag}-before-ordering", all(x >= 0 for x in seq) and seq == sorted(seq), str(seq))


check_target("run-before-minus2147483647.log", "before", -2147483640, -7)
check_target("run-before-minus2147483648.log", "before", -2147483648, 0)
check_target("run-inline-minus2147483647.log", "inline", -2147483640, -7)
check_target("run-inline-minus2147483648.log", "inline", -2147483648, 0)

# after preservation control
out = runlog("run-after-seed7-gate35.log")
rl = result_line(out)
check("after-control-ok", rl.startswith("RESULT=OK ") and fld(rl, "mode") == "after" and fld(rl, "result") == "42")
check("after-control-ack-deferred", fld(rl, "ack_outcome") == "1" and fld(rl, "ack_payload") == "0"
      and fld(rl, "cont_outcome") == "0" and fld(rl, "cont_payload") == "42" and fld(rl, "origin") == "1")
check("after-control-stage5-extract35", "RESUME_TRACE stage=5 " in out and fld(line_of(out, "TASK_RESULT_EXTRACT "), "result") == "35")

# fastcompleted preservation
out = runlog("run-fastcompleted-seed7.log")
rl = result_line(out)
check("fastcontrol-ok", rl.startswith("RESULT=OK ") and fld(rl, "mode") == "fastcompleted" and fld(rl, "result") == "42")
check("fastcontrol-no-register-claim0", fld(rl, "bridgeRegister") == "0" and fld(rl, "claim") == "0"
      and "CLR_CONTINUATION_ENTER" not in out)
check("fastcontrol-retired-outcome2", fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredAck") == "2")

# obtain preservation
out = runlog("run-obtain-001.log")
check("obtaincontrol-ok", "RESULT=OK" in result_line(out) and fld(result_line(out), "mode") == "obtain"
      and fld(result_line(out), "invocations") == "1")

# first-failed runner preservation: hosts had already delivered payloads; runner checks were wrong
ffdir = LOGS + "/first-failed-runner"
for fn in ("run-before-minus2147483647.log", "run-before-minus2147483648.log",
           "run-inline-minus2147483647.log", "run-inline-minus2147483648.log", "summary.log"):
    check(f"firstfailed-{fn}", os.path.isfile(os.path.join(ffdir, fn)))
ffout = open(os.path.join(ffdir, "run-before-minus2147483647.log"), encoding="utf-8").read()
check("firstfailed-host-already-delivered", fld(result_line(ffout), "result") == "-2147483647")
ffsumm = open(os.path.join(ffdir, "summary.log"), encoding="utf-8").read()
check("firstfailed-summary-okfalse", "ok=False" in ffsumm)

npass = sum(1 for _, ok in checks if ok)
lines.insert(0, f"# verify step56 recorded checks={len(checks)}")
with open(LOGS + "/verify-step56.log", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines) + f"\nRESULT {'PASS' if npass == len(checks) else 'FAIL'} {npass}/{len(checks)}\n")
print(f"verify56 {npass}/{len(checks)} PASS" if npass == len(checks) else f"verify56 {npass}/{len(checks)} FAIL")
sys.exit(0 if npass == len(checks) else 1)
