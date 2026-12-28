#!/usr/bin/env python3
"""Adapt step59 verifier -> step60 verifier: step60 paths/plan/HEAD pins,
Collect count 4, new gc-own-teardown source checks, and a gc-own-teardown
trace section (clone of the own-teardown loop plus GC-interval checks)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step60/verify_step60.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# global renames + pins
t=t.replace("step59", "step60")
t=t.replace("Step 59", "Step 60")
rep('HEAD_EXPECTED = "3213a1e1f9ebca838cc5398a1ec4518bf9353486"',
    'HEAD_EXPECTED = "4d27e92b15f1a932bd9c0fc2305a406193eaf0d5"')
rep('PLAN_SHA = "00292e88432df9afbcd116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"'.replace("00292e88432df9afbcd116bc0344e2de1c2f29c779309a761c68e9f98dcd9611","00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611"),
    'PLAN_SHA = "d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb"')
# Collect count now 4 (step35 gc + step59 gc-own-resume + step60 gc-own-teardown + obtain control)
rep('and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 3',
    'and host.count("GC.Collect(2, GCCollectionMode.Forced, true, true)") == 4')
# new source checks after host-gcoverlap-handle-release-after-join
rep("""check("host-gcoverlap-handle-release-after-join",
      0 < _i_join59 < _i_hrel59
      and "ReleaseHandle(handle)" in host[_i_join59:_i_hrel59 + 200],
      f"indices joined/handle_release={_i_join59}/{_i_hrel59}")""",
"""check("host-gcoverlap-handle-release-after-join",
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
      f"indices won/observed/collect/destroy/set={_i_won60}/{_i_obs60}/{_i_gcoll60}/{_i_dc60}/{_i_set60}")""")
# clone own-teardown trace loop -> gc-own-teardown loop
start=t.index('for name, seed in [("run-own-teardown-seed7.log", 7), ("run-own-teardown-seed0.log", 0)]:')
end=t.index("\n# 4g. step60 gc-own-resume runs", start)
clone=t[start:end].rstrip()+"\n"
clone=clone.replace("own-teardown", "gc-own-teardown")
clone=clone.replace("OWN_TEARDOWN_ORDER", "GC_TEARDOWN_ORDER")
# define GC lines after tok/child definitions
old_tok='    tok = fld(reg, "token"); child = fld(before, "childframe")'
assert clone.count(old_tok)==1, clone.count(old_tok)
clone=clone.replace(old_tok, old_tok+"""
    gres_obs = _tline("HOST_GCTEARDOWN_OBSERVED"); gres_garb = _tline("HOST_GCTEARDOWN_GARBAGE_ALLOCATED")
    gres_forcing = _tline("HOST_GCTEARDOWN_FORCING"); gres_ret = _tline("HOST_GCTEARDOWN_COLLECT_RETURNED")
    gres_conf = _tline("HOST_GCTEARDOWN_CONFIRMED"); gres_cbobs = _tline("OWN_CALLBACK_GC_OBSERVED")
    gres_outcome = _tline("HOST_GCTEARDOWN_OUTCOME")
    gb2, ga2, gd2 = _tiv(gres_ret, "gen2BeforeCollect"), _tiv(gres_ret, "gen2After"), _tiv(gres_ret, "gen2Delta")""",1)
# RESULT check gc binding
old_res='and fld(rl, "teardownOsTid") == fld(td, "osTid") and fld(rl, "continuationOsTid") == fld(cont, "osTid"), rl[:240])'
assert clone.count(old_res)==1, clone.count(old_res)
clone=clone.replace(old_res,
'''and fld(rl, "teardownOsTid") == fld(td, "osTid") and fld(rl, "continuationOsTid") == fld(cont, "osTid")
          and fld(rl, "gcCompleted") == "1" and gd2 is not None and gd2 >= 1
          and fld(rl, "gcGen2Delta") == fld(gres_ret, "gen2Delta")
          and fld(rl, "gcGen2BeforeCollect") == fld(gres_ret, "gen2BeforeCollect")
          and fld(rl, "gcGen2AfterCollect") == fld(gres_ret, "gen2After"), rl[:240])''',1)
# insert gc-inside-overlap check before final order check
old_order='    check(f"{name}-order", ok_order, detail)'
assert clone.count(old_order)==1, clone.count(old_order)
gc_check = '''    check(f"{name}-gc-inside-overlap",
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
'''
clone=clone.replace(old_order, gc_check+old_order,1)
order_list = '''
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
'''
anchor5="\n# 5. success regression + controls"
assert t.count(anchor5)==1
t=t.replace(anchor5, "\n"+order_list+clone+anchor5,1)
# summary counts
rep('check("own-summary-runs", cancel_summary.count("run=gc-own-resume-") == 2',
    'check("own-summary-runs", cancel_summary.count("run=gc-own-teardown-") == 2\n      and cancel_summary.count("run=gc-own-resume-") == 2')
rep('check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 27\n      and reg.count("exit=0 expected_exit=0") == 15)',
    'check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 33\n      and reg.count("exit=0 expected_exit=0") == 17)')
open(P,"w",encoding="utf-8").write(t)
print(f"adapted verify pre={pre} post={sha(P)} size={os.path.getsize(P)}")
