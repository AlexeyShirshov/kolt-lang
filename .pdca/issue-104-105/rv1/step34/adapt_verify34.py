#!/usr/bin/env python3
"""Derive verify_step34.py from the pristine accepted step33 verifier."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/issue-104-105/rv1/step33/verify_step33.py"
DST=WT+"/.pdca/issue-104-105/rv1/step34/verify_step34.py"
t=open(SRC,encoding="utf-8").read()
def must(old,new,cnt=1):
    global t
    n=t.count(old)
    assert n>=cnt,(n,old[:200])
    t=t.replace(old,new) if cnt<0 else t.replace(old,new,cnt)
def must_all(old,new,expected):
    global t
    n=t.count(old)
    assert n==expected,(n,expected,old[:200])
    t=t.replace(old,new)
def slice_replace(start,end,new,incl_end=True):
    global t
    i=t.find(start); assert i>=0,start[:120]
    j=t.find(end,i); assert j>=0,end[:120]
    if incl_end: j+=len(end)
    t=t[:i]+new+t[j:]

must_all("regression-race-summary.log","regression-late-summary.log",t.count("regression-race-summary.log"))
must_all("race-summary.log","late-summary.log",t.count("race-summary.log"))
must_all("step33","step34",t.count("step33"))
must_all("Step33","Step34",t.count("Step33"))
must("raceawait-capability.json","lateawait-capability.json",-1)
must('HEAD_EXPECTED = "fd42fd405389a8f172eee8d33a83ee6b0423d242"',
     'HEAD_EXPECTED = "3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"',1)
must('PLAN_SHA = "11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba"',
     'PLAN_SHA = "0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c"',1)

# pins: add step33 before step32
must('"step32": (WT + "/.pdca/issue-104-105/rv1/step32", {',
'''"step33": (WT + "/.pdca/issue-104-105/rv1/step33", {
        "compiler/kolt_race_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
        "observation-step33.md": "ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83",
        "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
        "host/Program.cs": "750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873",
        "fixture-race/Reader.cs": "ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
    }),
    "step32": (WT + "/.pdca/issue-104-105/rv1/step32", {''',1)

# causal-order fix in inherited order lists (gate-done stdout races pool ENTER)
must('"HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",',
     '"HOST_FAULTING_GATE", "CLR_CONTINUATION_ENTER",',1)
must('"HOST_CANCEL_REQUESTING", "HOST_CANCEL_REQUEST_RETURNED", "CLR_CONTINUATION_ENTER",',
     '"HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",',1)

LATE_SECTION = r'''# 4d. late-callback runs (step 34 credited runs) + static retired-first facts
check("host-late-mode",
      '"late"' in host and "HOST_LATE_TEARDOWN_BEGIN" in host
      and "HOST_LATE_COMPLETING_GATE" in host and "HOST_LATE_OBSERVED" in host
      and "_lateEvent" in host and "CLR_CONTINUATION_IDENTITY" in host
      and "Reader.CompletePending(35)" in host)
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
_seg_after = host[_i_gd:host.find("bool signaled;", _i_gd)] if _i_gd >= 0 else ""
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
_i_resume_fn = ir.find("define i32 @kolt_resume_token")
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
      and "@kolt_token_try_claim_resume" not in _ret_block)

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

'''

must("# 5. success regression + controls", LATE_SECTION + "# 5. success regression + controls",1)

# summaries section
slice_replace('cancel_summary = read(LOGS + "/late-summary.log")',
              'sens = read(LOGS + "/sensitivity-summary.log")',
'''cancel_summary = read(LOGS + "/late-summary.log")
check("late-summary-runs", cancel_summary.count("run=late-") == 2
      and cancel_summary.count("run=cancel-") == 2
      and cancel_summary.count("run=race-success-") == 2
      and cancel_summary.count("run=race-cancel-") == 2
      and cancel_summary.count("run=faultreg-") == 2
      and cancel_summary.count("run=after-") == 2 and "order_ok=True" in cancel_summary
      and "order_ok=False" not in cancel_summary and "loop_pending_ok=False" not in cancel_summary)
reg = read(LOGS + "/regression-late-summary.log")
check("predicate-receipts", reg.count("exit=1 expected_exit=1") == 8
      and reg.count("exit=0 expected_exit=0") == 7)
''', incl_end=False)

open(DST,"w",encoding="utf-8",newline="\n").write(t)
print("wrote",DST,"sha256",hashlib.sha256(open(DST,'rb').read()).hexdigest())
