#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step35/verify_step35.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
assert sha(P)=="e43cb7f7dde70bad1d6439eadab046abc7aa08cd4d7e79819bd06b136def066b", sha(P)
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
def repall(old,new):
    global t
    n=t.count(old); assert n>=1, old[:200]; t=t.replace(old,new); return n

rep('"""Step 32 independent verifier:', '"""Step 35 independent verifier:')
repall("/rv1/step34", "/rv1/step35")
rep('HEAD_EXPECTED = "3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"',
    'HEAD_EXPECTED = "7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a"')
rep('PLAN_SHA = "0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c"',
    'PLAN_SHA = "217541f0c4fc9c678fe7856336b2efff910eac51095f468c27702b824da723e8"')
repall("plan-step34-boundary.md", "plan-step35-boundary.md")
repall("lateawait-capability.json", "gcawait-capability.json")
repall("verify-step34.log", "verify-step35.log")
repall("verify-step34-firstpass.log", "verify-step35-firstpass.log")
repall("compat-step34.log", "compat-step35.log")  # also rewrites task-start-compat-... substring
repall("# verify step34 recorded", "# verify step35 recorded")
# (verify log name / header already rewritten by the repall calls above)

# step34 pins as first PINS entry
rep('PINS = {\n    "step33":',
'''PINS = {
    "step34": (WT + "/.pdca/issue-104-105/rv1/step34", {
        "compiler/kolt_late_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step34.md": "2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421",
        "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    }),
    "step33":''')

# GC static host checks: insert after host-late-mode check block anchor (before _i_td)
gc_static = '''check("host-gc-mode",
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
_i_gcoll = host.find("GC.Collect(2, GCCollectionMode.Forced, true, true)")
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
'''
rep('_i_td = host.find("HOST_LATE_TEARDOWN_BEGIN")', gc_static + '_i_td = host.find("HOST_LATE_TEARDOWN_BEGIN")')

# GC credited runs section 4e: insert before "# 5. success regression + controls"
gc_runs = '''# 4e. forced-GC lifetime runs (step 35 credited runs)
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

'''
rep("# 5. success regression + controls", gc_runs + "# 5. success regression + controls")

# summary checks
rep('cancel_summary = read(LOGS + "/late-summary.log")',
    'cancel_summary = read(LOGS + "/gc-summary.log")')
rep('check("late-summary-runs", cancel_summary.count("run=late-") == 2',
    'check("gc-summary-runs", cancel_summary.count("run=gc-") == 2\n      and cancel_summary.count("run=late-") == 2')
rep('reg = read(LOGS + "/regression-late-summary.log")',
    'reg = read(LOGS + "/regression-gc-summary.log")')
rep('check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 8\n      and reg.count("exit=0 expected_exit=0") == 7)',
    'check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 13\n      and reg.count("exit=0 expected_exit=0") == 9)')

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"adapted verifier sha256={sha(P)}")
