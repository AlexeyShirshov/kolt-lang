#!/usr/bin/env python3
"""Adapt pristine step35 verifier copy to step36 (paths/pins/HEAD/plan,
ownership-first IR+bridge statics, host own-mode statics, own runtime
checks for both scenarios, summary counts)."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S35=WT+"/.pdca/issue-104-105/rv1/step35"
P=WT+"/.pdca/issue-104-105/rv1/step36/verify_step36.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
def repall(old,new):
    global t
    assert old in t, old[:220]
    t=t.replace(old,new)
repall("/rv1/step35", "/rv1/step36")
rep('HEAD_EXPECTED = "7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a"',
    'HEAD_EXPECTED = "1bfac8f95ab788ebdbb5db333193346bb4626e38"')
rep('PLAN_SHA = "217541f0c4fc9c678fe7856336b2efff910eac51095f468c27702b824da723e8"',
    'PLAN_SHA = "96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"')
repall("plan-step35-boundary.md", "plan-step36-boundary.md")
repall("verify-step35.log", "verify-step36.log")
repall("# verify step35 recorded", "# verify step36 recorded")
repall("verify-step35-firstpass.log", "verify-step36-firstpass.log")
repall("gcawait-capability.json", "ownawait-capability.json")
rep('"""Step 35 independent verifier:', '"""Step 36 independent verifier:')
# step35 pins entry
pins = {
    "compiler/kolt_gc_native.py": sha(S35+"/compiler/kolt_gc_native.py"),
    "observation-step35.md": sha(S35+"/observation-step35.md"),
    "bridge/bridge.c": sha(S35+"/bridge/bridge.c"),
    "host/Program.cs": sha(S35+"/host/Program.cs"),
    "fixture-cancel/Reader.cs": sha(S35+"/fixture-cancel/Reader.cs"),
}
pin_lines = ",\n        ".join(f'"{k}": "{v}"' for k,v in pins.items())
pin_block = ('    "step35": (WT + "/.pdca/issue-104-105/rv1/step35", {\n        '
             + pin_lines + ',\n    }),\n')
rep('    "step34": (WT + "/.pdca/issue-104-105/rv1/step34", {',
    pin_block + '    "step34": (WT + "/.pdca/issue-104-105/rv1/step34", {')
# host own-mode + source-order statics after host-gc-no-gate check
own_host_static = '''check("host-own-mode",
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
'''
anchor = '_i_td = host.find("HOST_LATE_TEARDOWN_BEGIN")'
rep(anchor, own_host_static + anchor)
# bridge ownership statics + IR ownership-first (replace retired-first checks)
old_bridge_ir = '''_i_resume_fn = ir.find("define i32 @kolt_resume_token")
_i_ack_fn = ir.find("define i32 @kolt_token_ack_yield", _i_resume_fn)
_resume_fn = ir[_i_resume_fn:_i_ack_fn] if 0 <= _i_resume_fn < _i_ack_fn else ""
_i_retcall = _resume_fn.find("@kolt_clr_token_is_retired")
check("ir-resume-retired-check-first",
      _i_retcall > 0 and _resume_fn.find("getelementptr") > _i_retcall
      and _resume_fn.find("load", 0, _i_retcall) < 0
      and _resume_fn.find("@kolt_token_try_claim_resume") > _i_retcall)
_ret_block = _resume_fn[_resume_fn.find("is.retired:"):_resume_fn.find("live:")] if "is.retired:" in _resume_fn else ""
check("ir-resume-retired-branch-refuses",
      "@kolt_clr_token_retired_trace" in _ret_block
      and "ret i32 -2147483648" in _ret_block
      and "@kolt_token_try_claim_resume" not in _ret_block)'''
new_bridge_ir = '''_b_try = _fn_body(bridge_src, "int kolt_clr_token_ownership_try_resume(void *token)")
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
      and "@kolt_clr_token_ownership_release_resume" not in _refused_block)'''
rep(old_bridge_ir, new_bridge_ir)
# own runtime section before section 5
own_section = r'''# 4f. step36 ownership-race runs (both winning orders, overlapping attempts)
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

'''
rep("# 5. success regression + controls", own_section + "# 5. success regression + controls")
# summaries
rep('cancel_summary = read(LOGS + "/gc-summary.log")', 'cancel_summary = read(LOGS + "/own-summary.log")')
rep('check("gc-summary-runs", cancel_summary.count("run=gc-") == 2',
    'check("own-summary-runs", cancel_summary.count("run=gc-") == 2\n      and cancel_summary.count("run=own-resume-") == 2\n      and cancel_summary.count("run=own-teardown-") == 2')
rep('reg = read(LOGS + "/regression-gc-summary.log")', 'reg = read(LOGS + "/regression-own-summary.log")')
rep('check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 13\n      and reg.count("exit=0 expected_exit=0") == 9)',
    'check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 21\n      and reg.count("exit=0 expected_exit=0") == 13)')
repall("compat-step35.log", "compat-step36.log")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted verifier36 pins35={pins}")
