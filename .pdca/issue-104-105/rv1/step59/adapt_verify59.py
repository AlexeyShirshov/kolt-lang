#!/usr/bin/env python3
"""Adapt pristine step36 verifier copy to step59 (paths/pins/HEAD/plan,
step36 preservation pins, host gc-overlap statics, gc-overlap runtime
checks for both seeds, summary counts 15 accept/27 reject)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S36=WT+"/.pdca/issue-104-105/rv1/step36"
P=WT+"/.pdca/issue-104-105/rv1/step59/verify_step59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="bac7f161a8cbdb36ead587bfeac84238f7df218e2945f5b26d936bf7c18880f6", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
def repall(old,new):
    global t
    assert old in t, old[:220]
    t=t.replace(old,new)
repall("/rv1/step36", "/rv1/step59")
rep('HEAD_EXPECTED = "1bfac8f95ab788ebdbb5db333193346bb4626e38"',
    'HEAD_EXPECTED = "3213a1e1f9ebca838cc5398a1ec4518bf9353486"')
rep('PLAN_SHA = "96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"',
    'PLAN_SHA = "00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"')
repall("plan-step36-boundary.md", "plan-step59-boundary.md")
repall("verify-step36.log", "verify-step59.log")
repall("# verify step36 recorded", "# verify step59 recorded")
repall("verify-step36-firstpass.log", "verify-step59-firstpass.log")
rep('"""Step 36 independent verifier:', '"""Step 59 independent verifier:')
repall("compat-step36.log", "compat-step59.log")
# step36 pins entry before step35
pins = {
    "compiler/kolt_own_native.py": sha(S36+"/compiler/kolt_own_native.py"),
    "observation-step36.md": sha(S36+"/observation-step36.md"),
    "bridge/bridge.c": sha(S36+"/bridge/bridge.c"),
    "host/Program.cs": sha(S36+"/host/Program.cs"),
    "fixture-cancel/Reader.cs": sha(S36+"/fixture-cancel/Reader.cs"),
}
pin_lines = ",\n        ".join(f'"{k}": "{v}"' for k,v in pins.items())
pin_block = ('    "step36": (WT + "/.pdca/issue-104-105/rv1/step36", {\n        '
             + pin_lines + ',\n    }),\n')
rep('    "step35": (WT + "/.pdca/issue-104-105/rv1/step35", {',
    pin_block + '    "step35": (WT + "/.pdca/issue-104-105/rv1/step35", {')
# host gc-overlap statics before late-teardown host anchor
static = '''check("host-gcoverlap-mode",
      '"gc-own-resume"' in host.split("IsPendingMode")[1].split("ThreadId")[0]
      and "HOST_GCOVERLAP_OBSERVED" in host and "HOST_GCOVERLAP_FORCING" in host
      and "HOST_GCOVERLAP_COLLECT_RETURNED" in host and "HOST_GCOVERLAP_CONFIRMED" in host
      and "_gcOverlapRelease" in host and "_ownTeardownReturned" in host
      and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 2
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
'''
anchor = '_i_td = host.find("HOST_LATE_TEARDOWN_BEGIN")'
rep(anchor, static + anchor)
# runtime gc-own-resume section before section 5
section = r'''# 4g. step59 gc-own-resume runs (callback wins under forced GC inside overlap)
GC_OVERLAP_ORDER = ["HOST_YIELD_ACK", "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
            "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
            "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
            "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
            "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING",
            "OWNERSHIP_TEARDOWN_HELD", "OWN_TEARDOWN_CLOSE_RETURNED",
            "HOST_GCOVERLAP_OBSERVED", "HOST_GCOVERLAP_GARBAGE_ALLOCATED",
            "HOST_GCOVERLAP_FORCING", "HOST_GCOVERLAP_COLLECT_RETURNED", "HOST_GCOVERLAP_CONFIRMED",
            "OWN_RESUME_INSIDE_RELEASED",
            "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
            "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
            "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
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

'''
rep("# 5. success regression + controls", section + "# 5. success regression + controls")
rep('check("own-summary-runs", cancel_summary.count("run=gc-") == 2',
    'check("own-summary-runs", cancel_summary.count("run=gc-own-resume-") == 2\n      and cancel_summary.count("run=gc-") == 2')
rep('check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 21\n      and reg.count("exit=0 expected_exit=0") == 13)',
    'check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 27\n      and reg.count("exit=0 expected_exit=0") == 15)')
open(P,"w",encoding="utf-8").write(t)
print(f"adapted verifier59 pre={pre} post={sha(P)} pins36={pins}")
