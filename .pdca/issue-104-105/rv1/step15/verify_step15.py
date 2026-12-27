#!/usr/bin/env python3
"""Step 15 independent verifier: re-parses the persisted run/probe logs in
place, recomputes candidate/exe/fixture hashes, and checks source anchors.
Writes its log to argv[1] (default logs/verify-step15.log). Exit 0 iff all pass."""
import datetime, errno, hashlib, os, re, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP15 = WT + "/.pdca/issue-104-105/rv1/step15"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST13 = WT + "/.pdca/issue-104-105/rv1/step13/src/host.cpp"
HOST14 = WT + "/.pdca/issue-104-105/rv1/step14/src/host.cpp"
HOST5 = WT + "/.pdca/issue-104-105/rv1/step5/src/host.cpp"
HOST_SRC = STEP15 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step15-boundary.md"
EXP_OBJ = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXP_GEN = "8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
EXP_POST = "7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
EXP_HOST13 = "7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7"
EXP_HOST14 = "93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b"
EXP_HOST5 = "d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169"
EXP_PLAN = "9052ef61b6462ad610b57fa264d72eb53dfa106e11ff22543c19a9bb86d543dc"
EXPECTED = b"libuv-host-step2-ok\n"
HOOK_PAYLOAD = b"hook-step15-ok\n"
EISDIR_RC = str(-errno.EISDIR)
ECANCELED_RC = "-125"

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def host_section(log_text, marker):
    i = log_text.find("\n" + marker + " argv=")
    if i < 0:
        return ""
    j = log_text.find("stdout:\n", i)
    k = log_text.find("\nstderr:\n", j)
    if j < 0 or k < 0:
        return ""
    return log_text[j + len("stdout:\n"):k]

def parse_events(text):
    events = {}
    for ln in text.splitlines():
        if not ln.startswith("EVENT "):
            continue
        toks = ln.split()
        d = {}
        for t in toks:
            if "=" in t:
                kk, vv = t.split("=", 1)
                d[kk] = vv
        if "name" in d:
            events.setdefault(d["name"], []).append(d)
    return events

def parse_kv(text):
    kv = {}
    for ln in text.splitlines():
        m = re.match(r"^([A-Z_]+)=(.*)$", ln.strip())
        if m:
            kv[m.group(1)] = m.group(2).strip()
    return kv

def one(ev, n):
    return ev.get(n, [{}])[0]

def seq(ev, n):
    try:
        return int(one(ev, n).get("seq", "-1"))
    except ValueError:
        return -1

def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(STEP15, "logs", "verify-step15.log")
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    check("obj_sha256_accepted", sha(OBJ) == EXP_OBJ, sha(OBJ))
    check("gen_sha256_accepted", sha(GEN) == EXP_GEN, sha(GEN))
    check("post_ir_sha256_accepted", sha(POST) == EXP_POST, sha(POST))
    check("step13_host_sha256_accepted_unchanged", sha(HOST13) == EXP_HOST13, sha(HOST13))
    check("step14_host_sha256_accepted_unchanged", sha(HOST14) == EXP_HOST14, sha(HOST14))
    check("step5_host_sha256_accepted_unchanged", sha(HOST5) == EXP_HOST5, sha(HOST5))
    check("plan_sha256_frozen", sha(PLAN) == EXP_PLAN, sha(PLAN))
    post_text = open(POST).read()
    check("post_ir_reject_branch_anchors",
          "submit.rejected:" in post_text
          and "call void @adapter_cleanup_request_once" in post_text
          and "call void @adapter_publish_submit_rejected" in post_text
          and "%rc = call i32 @adapter_submit_read" in post_text
          and "br i1 %rejected, label %submit.rejected" in post_text, "")
    # validate.failure in the RESUME function (first occurrence after resume.after_suspend in suspend_read.resume)
    res_idx = post_text.find("suspend_read.resume")
    fail_idx = post_text.find("validate.failure:", res_idx)
    fail_seg = post_text[fail_idx:fail_idx+500] if fail_idx >= 0 else ""
    check("post_ir_resume_validate_failure_branch",
          res_idx >= 0 and fail_idx > res_idx
          and "resume.after_suspend:" in post_text[res_idx:fail_idx]
          and "call i32 @adapter_outcome_tag" in post_text[res_idx:fail_idx]
          and "icmp eq i32 %tag, 1" in post_text[res_idx:fail_idx]
          and "label %validate.failure" in post_text[res_idx:fail_idx]
          and "call void @adapter_store_result_valid" in fail_seg
          and "i1 false" in fail_seg, "")
    src = open(HOST_SRC).read()
    check("src_suspend_read_call_once", src.count("suspend_read(op->seed") == 1, str(src.count("suspend_read(op->seed")))
    check("src_resume_false_twice_destroy_true_four_documented",
          src.count("adapter_resume_or_destroy(op->handle, false)") == 2
          and src.count("adapter_resume_or_destroy(op->handle, true)") == 4,
          f"false={src.count('adapter_resume_or_destroy(op->handle, false)')} true={src.count('adapter_resume_or_destroy(op->handle, true)')} (real-callback on_read + hook resume_hook_frame_once; destroy: on_read + terminal reject + unexpected-done else + hook finish)")
    check("src_uv_fs_read_once_in_adapter_submit",
          src.count("uv_fs_read(op->loop") == 1
          and src.find("extern \"C\" int32_t adapter_submit_read")
          < src.find("uv_fs_read(op->loop")
          < src.find("extern \"C\" void adapter_cleanup_request_once"), "")
    check("src_injection_single_before_libuv",
          src.count("const int rc = UV_EINVAL") == 1
          and src.count("source=INJECTED libuv_called=0") == 1
          and src.find("if (op->inject_submit_failure)")
          < src.find("uv_fs_read(op->loop"), "")
    check("src_cancel_flag_single_parse_and_threadpool_setenv",
          src.count('std::strcmp(argv[3], "--cancel-accepted-read")') == 1
          and src.count('::setenv("UV_THREADPOOL_SIZE", "1", 1)') == 1, "")
    check("src_uv_cancel_once_after_yield_no_cleanup_at_acceptance",
          src.count("uv_cancel(reinterpret_cast<uv_req_t *>") == 1
          and src.find('name=yield_confirmed') < src.find("uv_cancel(reinterpret_cast<uv_req_t *>")
          and src.find("uv_cancel(reinterpret_cast<uv_req_t *>")
          < src.find("op->blocker_release = true")
          and src.count("op->outcome_tag = 2;") == 1
          and src.count("op->outcome_error_rc = static_cast<int32_t>(req->result);") == 1
          and src.find("cleanup_read_req_once(op);") < src.find("op->outcome_tag = 2;"), "")
    check("src_hook_flags_single_parse",
          src.count('std::strcmp(argv[3], "--hook-outcome-before-yield")') == 1
          and src.count('std::strcmp(argv[3], "--hook-outcome-after-yield")') == 1, "")
    _hook_submit_idx = src.find("if (op->hook_before_yield || op->hook_after_yield)")
    _hook_submit_seg = src[_hook_submit_idx:src.find("if (op->cancel_accepted_read) {", _hook_submit_idx)] if _hook_submit_idx >= 0 else ""
    check("src_hook_submit_branch_returns0_hook_no_uv_fs_read_call",
          _hook_submit_idx >= 0
          and "op->submit_source = 3;" in _hook_submit_seg
          and "source=HOOK libuv_called=0" in _hook_submit_seg
          and "return 0;" in _hook_submit_seg
          and "uv_fs_read(op->loop" not in _hook_submit_seg
          and _hook_submit_idx < src.find("uv_fs_read(op->loop"), "")
    check("src_hook_publish_before_yield_call_between_return_and_confirm",
          src.count('publish_hook_outcome(op, "before_yield")') == 1
          and src.count('publish_hook_outcome(op, "after_yield")') == 1
          and src.find("name=suspend_read_returned")
          < src.find('publish_hook_outcome(op, "before_yield")')
          < src.find("op->yield_confirmed = true;"), "")
    check("src_hook_recheck_guards_resume_after_confirm",
          src.count("name=hook_yield_recheck") == 1
          and src.find("op->yield_confirmed = true;")
          < src.find("name=hook_yield_recheck")
          < src.find("resume_hook_frame_once(op)", src.find("name=hook_yield_recheck")), "")
    _timer_fn_idx = src.find("void on_hook_timer(uv_timer_t *timer)")
    _timer_fn_seg = src[_timer_fn_idx:src.find("void cleanup_read_req_once", _timer_fn_idx)] if _timer_fn_idx >= 0 else ""
    check("src_timer_callback_publishes_then_resumes",
          src.count("uv_timer_start(&op->hook_timer, on_hook_timer, 0, 0)") == 1
          and src.count("uv_timer_init(op->loop, &op->hook_timer)") == 1
          and src.count("uv_close(reinterpret_cast<uv_handle_t *>(&op->hook_timer)") == 1
          and _timer_fn_idx >= 0
          and _timer_fn_seg.find('publish_hook_outcome(op, "after_yield")')
          < _timer_fn_seg.find("resume_hook_frame_once(op)"), "")
    check("src_hook_resume_claim_guards",
          src.count("hook resume claim refused") == 1
          and "src_hook" not in src
          and src.count("void publish_hook_outcome(Op *op") == 1
          and src.count("bool resume_hook_frame_once(Op *op)") == 1, "")
    check("src_no_fabricated_callback_invocation",
          src.count("on_read(req") == 0 and "co_await" not in src, "")
    for fn in ("adapter_submit_read", "adapter_cleanup_request_once",
               "adapter_publish_submit_rejected", "adapter_outcome_tag",
               "adapter_outcome_count", "adapter_copied_first_byte",
               "adapter_store_result_valid"):
        check(f"src_defines_{fn}", f"extern \"C\"" in src and fn in src, "")

    can_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "blocker_submit_returned", "blocker_started_observed",
                 "adapter_submit_read_returned", "suspend_read_returned",
                 "yield_confirmed", "cancel_requested", "cancel_returned",
                 "blocker_released", "read_callback", "read_cleanup",
                 "outcome_published", "resume_begin", "adapter_outcome_tag_call",
                 "adapter_store_result_valid", "resume_end",
                 "buffer_reusable_after_completion", "destroy_begin",
                 "destroy_end", "close_submit_returned", "close_callback",
                 "close_cleanup"]
    hb_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                "suspend_read_call_begin", "adapter_submit_read_begin",
                "adapter_submit_read_returned", "suspend_read_returned",
                "hook_outcome_published", "yield_confirmed",
                "hook_yield_recheck", "resume_begin",
                "adapter_outcome_tag_call", "adapter_outcome_count_call",
                "adapter_copied_first_byte_call", "adapter_store_result_valid",
                "resume_end", "buffer_reusable_after_completion",
                "destroy_begin", "destroy_end", "close_submit_returned",
                "close_callback", "close_cleanup"]
    ha_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                "suspend_read_call_begin", "adapter_submit_read_begin",
                "adapter_submit_read_returned", "suspend_read_returned",
                "yield_confirmed", "hook_timer_started",
                "hook_timer_callback", "hook_outcome_published",
                "resume_begin", "adapter_outcome_tag_call",
                "adapter_outcome_count_call", "adapter_copied_first_byte_call",
                "adapter_store_result_valid", "resume_end",
                "buffer_reusable_after_completion", "destroy_begin",
                "destroy_end", "hook_timer_close_requested",
                "close_submit_returned", "close_callback", "close_cleanup"]
    suc_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "adapter_submit_read_returned", "suspend_read_returned",
                 "yield_confirmed", "read_callback", "read_bytes_copied",
                 "read_cleanup", "outcome_published", "resume_begin",
                 "adapter_outcome_tag_call", "adapter_outcome_count_call",
                 "adapter_copied_first_byte_call", "adapter_store_result_valid",
                 "resume_end", "buffer_reusable_after_completion",
                 "destroy_begin", "destroy_end", "close_submit_returned",
                 "close_callback", "close_cleanup"]
    rej_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "adapter_submit_read_returned",
                 "adapter_cleanup_request_once_from_generated", "read_cleanup",
                 "adapter_publish_submit_rejected_from_generated",
                 "adapter_store_result_valid", "suspend_read_returned",
                 "terminal_submit_rejected_detected", "destroy_begin",
                 "destroy_end", "buffer_reusable_after_completion",
                 "close_submit_returned", "close_callback", "close_cleanup"]
    for rid in ("001", "002", "003"):
        logp = os.path.join(STEP15, "logs", f"run-step15-run-{rid}.log")
        text = open(logp).read()
        pfx = f"run{rid}"
        check(f"{pfx}_log_result_pass", "checks_failed=0" in text and text.rstrip().endswith("RESULT=PASS"), "")
        #--- cancel section ---
        out = host_section(text, "HOST_CANCEL")
        ev = parse_events(out); kv = parse_kv(out)
        check(f"{pfx}_can_exit1_result_identity",
              "HOST_CANCEL argv=" in text and " exit=1 " in text.split("HOST_CANCEL argv=")[1].split("\n")[0]
              and "'UV_THREADPOOL_SIZE': '1'" in text.split("HOST_CANCEL argv=")[1].split("\n")[0]
              and kv.get("RESULT", "").startswith("FAIL_READ_CANCELLED_FROM_GENERATED")
              and sum(1 for ln in out.splitlines() if ln.startswith("RESULT=")) == 1, "")
        check(f"{pfx}_can_submit_accepted_real_libuv",
              kv.get("SUBMIT_SOURCE") == "LIBUV" and kv.get("SUBMIT_RC") == "0"
              and kv.get("LIBUV_RC") == "0" and kv.get("INJECTED_RC") == "NOT_INJECTED"
              and one(ev, "adapter_submit_read_returned").get("source") == "LIBUV"
              and one(ev, "adapter_submit_read_returned").get("libuv_called") == "1", "")
        check(f"{pfx}_can_blocker_before_submit",
              one(ev, "blocker_submit_returned").get("rc") == "0"
              and len(ev.get("blocker_started_observed", [])) == 1
              and kv.get("BLOCKER_SUBMIT_RC") == "0" and kv.get("THREADPOOL_ENV") == "1"
              and seq(ev, "adapter_submit_read_begin") < seq(ev, "blocker_submit_returned")
              < seq(ev, "blocker_started_observed") < seq(ev, "adapter_submit_read_returned"), "")
        check(f"{pfx}_can_return_before_callback",
              one(ev, "suspend_read_returned").get("done") == "0"
              and kv.get("FRAME_DONE_AT_RAMP_RETURN") == "0" and kv.get("YIELD_CONFIRMED") == "1"
              and seq(ev, "adapter_submit_read_returned") < seq(ev, "suspend_read_returned")
              < seq(ev, "yield_confirmed") < seq(ev, "read_callback"), "")
        check(f"{pfx}_can_cancel_accepted_after_yield",
              len(ev.get("cancel_requested", [])) == 1
              and len(ev.get("cancel_returned", [])) == 1
              and one(ev, "cancel_returned").get("rc") == "0"
              and kv.get("CANCEL_ATTEMPTED") == "1" and kv.get("CANCEL_RC") == "0"
              and kv.get("CANCEL_ACCEPTED") == "1"
              and seq(ev, "yield_confirmed") < seq(ev, "cancel_requested")
              < seq(ev, "cancel_returned") < seq(ev, "read_callback")
              and one(ev, "cancel_returned").get("req_ptr")
                  == one(ev, "adapter_submit_read_returned").get("req_ptr"), "")
        check(f"{pfx}_can_acceptance_not_completion_cleanup_reuse_after_callback",
              seq(ev, "cancel_returned") < seq(ev, "read_callback")
              < seq(ev, "read_cleanup") < seq(ev, "outcome_published")
              < seq(ev, "resume_end") < seq(ev, "buffer_reusable_after_completion")
              and kv.get("READ_CLEANUP_COUNT") == "1"
              and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
        check(f"{pfx}_can_real_callback_ecanceled",
              one(ev, "read_callback").get("result") == ECANCELED_RC
              and kv.get("READ_CALLBACK_RESULT") == ECANCELED_RC
              and kv.get("READ_CALLBACK_ERROR") == "1"
              and kv.get("OUTCOME_ERROR_RC") == ECANCELED_RC
              and kv.get("ASYNC_ERROR_NAME") == "ECANCELED"
              and kv.get("CANCEL_ERROR_NAME") == "ECANCELED"
              and kv.get("CANCEL_DETECTED") == "1"
              and kv.get("READ_CALLBACK_COUNT") == "1"
              and one(ev, "read_callback").get("req_ptr") == one(ev, "adapter_submit_read_returned").get("req_ptr")
              and one(ev, "read_callback").get("req_ptr") == one(ev, "cancel_returned").get("req_ptr"), "")
        ok_chain = all(len(ev.get(n, [])) == 1 for n in can_chain)
        seqs = [seq(ev, n) for n in can_chain]
        check(f"{pfx}_can_event_chain_once_strict",
              ok_chain and all(seqs[i] >= 0 and seqs[i] < seqs[i + 1] for i in range(len(seqs) - 1))
              and len(ev.get("blocker_after", [])) == 1
              and seq(ev, "blocker_after") > seq(ev, "cancel_returned")
              and kv.get("BLOCKER_AFTER_COUNT") == "1" and kv.get("BLOCKER_AFTER_STATUS") == "0", str(seqs))
        check(f"{pfx}_can_cleanup_once_then_publish_binds_code",
              kv.get("READ_CLEANUP_COUNT") == "1"
              and one(ev, "outcome_published").get("tag") == "2"
              and one(ev, "outcome_published").get("error_rc") == ECANCELED_RC
              and seq(ev, "read_callback") < seq(ev, "read_cleanup") < seq(ev, "outcome_published")
              and kv.get("GENERATED_CLEANUP_CALLS") == "0"
              and kv.get("PUBLISH_REJECTED_CALLS") == "0", "")
        check(f"{pfx}_can_generated_validate_failure_after_resume",
              one(ev, "adapter_outcome_tag_call").get("value") == "2"
              and one(ev, "adapter_store_result_valid").get("value") == "0"
              and seq(ev, "resume_begin") < seq(ev, "adapter_outcome_tag_call")
              < seq(ev, "adapter_store_result_valid") < seq(ev, "resume_end")
              and kv.get("TAG_GETTER_CALLS") == "1" and kv.get("COUNT_GETTER_CALLS") == "0"
              and kv.get("FIRST_GETTER_CALLS") == "0"
              and "adapter_outcome_count_call" not in ev
              and "adapter_copied_first_byte_call" not in ev
              and kv.get("STORE_VALID_COUNT") == "1" and kv.get("RESULT_VALID_STORED") == "0"
              and kv.get("OUTCOME_TAG") == "2" and kv.get("RESUME_COUNT") == "1", "")
        m = re.search(r"HOST_START loop_owner_tid=(\d+)", out)
        owner = m.group(1) if m else ""
        check(f"{pfx}_can_loop_owner_threads",
              bool(owner) and all(one(ev, n).get("tid") == owner for n in
                  ("cancel_requested", "cancel_returned", "blocker_released",
                   "read_callback", "outcome_published", "resume_begin",
                   "adapter_outcome_tag_call", "adapter_store_result_valid",
                   "resume_end", "blocker_after", "destroy_begin", "close_callback")), owner)
        handle = one(ev, "suspend_read_returned").get("handle_ptr", "")
        check(f"{pfx}_can_same_frame_handle",
              bool(handle) and handle not in ("(nil)", "0x0")
              and one(ev, "resume_begin").get("handle_ptr") == handle
              and one(ev, "resume_end").get("handle_ptr") == handle
              and one(ev, "destroy_begin").get("handle_ptr") == handle
              and one(ev, "cancel_requested").get("handle_ptr") == handle
              and kv.get("HANDLE_PTR") == handle, handle)
        check(f"{pfx}_can_no_success_bytes_loop_clean",
              kv.get("OUTCOME_COUNT") == "0" and kv.get("COPIED_COUNT") == "0"
              and kv.get("READ_N") == "-1" and kv.get("READ_HEX", "x") == ""
              and "read_bytes_copied" not in ev
              and kv.get("DESTROY_COUNT") == "1" and kv.get("ORDER_OK") == "1"
              and kv.get("LOOP_ALIVE_AFTER_RUN") == "0" and kv.get("LOOP_CLOSE_RC") == "0"
              and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
        #--- hook-before section ---
        hbout = host_section(text, "HOST_HOOK_BEFORE")
        hbev = parse_events(hbout); hbkv = parse_kv(hbout)
        check(f"{pfx}_hb_exit0_result_identity",
              "HOST_HOOK_BEFORE argv=" in text and " exit=0 " in text.split("HOST_HOOK_BEFORE argv=")[1].split("\n")[0]
              and hbkv.get("RESULT") == "OK_HOOK_BEFORE_YIELD_FROM_GENERATED"
              and sum(1 for ln in hbout.splitlines() if ln.startswith("RESULT=")) == 1, "")
        check(f"{pfx}_hb_submit_hook_no_libuv_no_read_callback",
              hbkv.get("SUBMIT_SOURCE") == "HOOK" and hbkv.get("SUBMIT_RC") == "0"
              and hbkv.get("LIBUV_RC") == "NOT_CALLED"
              and hbkv.get("INJECTED_RC") == "NOT_INJECTED"
              and one(hbev, "adapter_submit_read_returned").get("libuv_called") == "0"
              and hbkv.get("READ_CALLBACK_COUNT") == "0" and hbkv.get("READ_N") == "-1"
              and hbkv.get("READ_HEX") == "" and hbkv.get("READ_CLEANUP_COUNT") == "0"
              and "read_callback" not in hbev and "read_bytes_copied" not in hbev, "")
        ok_hbchain = all(len(hbev.get(n, [])) == 1 for n in hb_chain)
        hbseqs = [seq(hbev, n) for n in hb_chain]
        check(f"{pfx}_hb_event_chain_once_strict_publish_before_confirm",
              ok_hbchain and all(hbseqs[i] >= 0 and hbseqs[i] < hbseqs[i + 1] for i in range(len(hbseqs) - 1))
              and seq(hbev, "suspend_read_returned") < seq(hbev, "hook_outcome_published")
              < seq(hbev, "yield_confirmed") < seq(hbev, "hook_yield_recheck")
              < seq(hbev, "resume_begin"), str(hbseqs))
        check(f"{pfx}_hb_publish_snapshot_and_recheck_no_lost_wakeup",
              one(hbev, "hook_outcome_published").get("phase") == "before_yield"
              and one(hbev, "hook_outcome_published").get("source") == "HOOK"
              and one(hbev, "hook_outcome_published").get("yield_confirmed_at_publish") == "0"
              and one(hbev, "hook_outcome_published").get("resume_count_at_publish") == "0"
              and one(hbev, "hook_yield_recheck").get("found") == "1"
              and one(hbev, "hook_yield_recheck").get("resume_count") == "0"
              and hbkv.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "0"
              and hbkv.get("HOOK_RECHECK_FOUND") == "1"
              and hbkv.get("HOOK_TIMER_CALLBACK_COUNT") == "0", "")
        hbhandle = one(hbev, "suspend_read_returned").get("handle_ptr", "")
        check(f"{pfx}_hb_one_resume_same_frame_generated_success_hook_payload",
              bool(hbhandle) and hbhandle not in ("(nil)", "0x0")
              and one(hbev, "resume_begin").get("handle_ptr") == hbhandle
              and one(hbev, "resume_end").get("handle_ptr") == hbhandle
              and one(hbev, "destroy_begin").get("handle_ptr") == hbhandle
              and hbkv.get("HANDLE_PTR") == hbhandle
              and hbkv.get("HOOK_PAYLOAD_HEX") == HOOK_PAYLOAD.hex()
              and HOOK_PAYLOAD.hex() != EXPECTED.hex()
              and hbkv.get("COPIED_FIRST_BYTE") == str(HOOK_PAYLOAD[0])
              and hbkv.get("OUTCOME_SOURCE") == "HOOK"
              and one(hbev, "adapter_outcome_tag_call").get("value") == "1"
              and one(hbev, "adapter_outcome_count_call").get("value") == "15"
              and one(hbev, "adapter_copied_first_byte_call").get("value") == str(HOOK_PAYLOAD[0])
              and one(hbev, "adapter_store_result_valid").get("value") == "1"
              and seq(hbev, "resume_begin") < seq(hbev, "adapter_outcome_tag_call")
              < seq(hbev, "resume_end")
              and hbkv.get("RESUME_COUNT") == "1" and hbkv.get("DESTROY_COUNT") == "1"
              and hbkv.get("RESULT_VALID_STORED") == "1"
              and hbkv.get("ORDER_OK") == "1" and hbkv.get("LOOP_CLOSE_RC") == "0"
              and hbkv.get("CANCEL_RC") == "NOT_ATTEMPTED", hbhandle)
        mhb = re.search(r"HOST_START loop_owner_tid=(\d+)", hbout)
        check(f"{pfx}_hb_loop_owner_threads",
              bool(mhb) and all(one(hbev, n).get("tid") == mhb.group(1) for n in
                  ("hook_outcome_published", "yield_confirmed",
                   "hook_yield_recheck", "resume_begin",
                   "adapter_outcome_tag_call", "adapter_store_result_valid",
                   "resume_end", "destroy_begin", "close_callback")), "")
        #--- hook-after section ---
        haout = host_section(text, "HOST_HOOK_AFTER")
        haev = parse_events(haout); hakv = parse_kv(haout)
        check(f"{pfx}_ha_exit0_result_identity",
              "HOST_HOOK_AFTER argv=" in text and " exit=0 " in text.split("HOST_HOOK_AFTER argv=")[1].split("\n")[0]
              and hakv.get("RESULT") == "OK_HOOK_AFTER_YIELD_FROM_GENERATED"
              and sum(1 for ln in haout.splitlines() if ln.startswith("RESULT=")) == 1, "")
        check(f"{pfx}_ha_submit_hook_no_libuv_no_read_callback",
              hakv.get("SUBMIT_SOURCE") == "HOOK" and hakv.get("SUBMIT_RC") == "0"
              and hakv.get("LIBUV_RC") == "NOT_CALLED"
              and hakv.get("INJECTED_RC") == "NOT_INJECTED"
              and one(haev, "adapter_submit_read_returned").get("libuv_called") == "0"
              and hakv.get("READ_CALLBACK_COUNT") == "0" and hakv.get("READ_N") == "-1"
              and hakv.get("READ_HEX") == "" and hakv.get("READ_CLEANUP_COUNT") == "0"
              and "read_callback" not in haev and "read_bytes_copied" not in haev, "")
        ok_hachain = all(len(haev.get(n, [])) == 1 for n in ha_chain)
        haseqs = [seq(haev, n) for n in ha_chain]
        check(f"{pfx}_ha_event_chain_once_strict_confirm_before_publish",
              ok_hachain and all(haseqs[i] >= 0 and haseqs[i] < haseqs[i + 1] for i in range(len(haseqs) - 2))
              and seq(haev, "yield_confirmed") < seq(haev, "hook_timer_started")
              < seq(haev, "hook_timer_callback") < seq(haev, "hook_outcome_published")
              < seq(haev, "resume_begin")
              and len(haev.get("hook_timer_closed", [])) == 1
              and seq(haev, "hook_timer_closed") > seq(haev, "hook_timer_close_requested")
              and "hook_yield_recheck" not in haev, str(haseqs))
        check(f"{pfx}_ha_publish_snapshot_and_frame_held_suspended",
              one(haev, "hook_outcome_published").get("phase") == "after_yield"
              and one(haev, "hook_outcome_published").get("source") == "HOOK"
              and one(haev, "hook_outcome_published").get("yield_confirmed_at_publish") == "1"
              and one(haev, "hook_outcome_published").get("resume_count_at_publish") == "0"
              and one(haev, "hook_timer_callback").get("yield_confirmed") == "1"
              and one(haev, "hook_timer_callback").get("resume_count") == "0"
              and hakv.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "1"
              and hakv.get("HOOK_TIMER_START_RC") == "0"
              and hakv.get("HOOK_TIMER_CALLBACK_COUNT") == "1"
              and hakv.get("HOOK_TIMER_CLOSE_COUNT") == "1"
              and hakv.get("HOOK_RECHECK_SEQ") == "-1", "")
        hahandle = one(haev, "suspend_read_returned").get("handle_ptr", "")
        check(f"{pfx}_ha_one_resume_same_frame_generated_success_hook_payload",
              bool(hahandle) and hahandle not in ("(nil)", "0x0")
              and one(haev, "resume_begin").get("handle_ptr") == hahandle
              and one(haev, "resume_end").get("handle_ptr") == hahandle
              and one(haev, "destroy_begin").get("handle_ptr") == hahandle
              and hakv.get("HANDLE_PTR") == hahandle
              and hakv.get("HOOK_PAYLOAD_HEX") == HOOK_PAYLOAD.hex()
              and hakv.get("COPIED_FIRST_BYTE") == str(HOOK_PAYLOAD[0])
              and hakv.get("OUTCOME_SOURCE") == "HOOK"
              and one(haev, "adapter_outcome_tag_call").get("value") == "1"
              and one(haev, "adapter_outcome_count_call").get("value") == "15"
              and one(haev, "adapter_copied_first_byte_call").get("value") == str(HOOK_PAYLOAD[0])
              and one(haev, "adapter_store_result_valid").get("value") == "1"
              and seq(haev, "resume_begin") < seq(haev, "adapter_outcome_tag_call")
              < seq(haev, "resume_end")
              and hakv.get("RESUME_COUNT") == "1" and hakv.get("DESTROY_COUNT") == "1"
              and hakv.get("RESULT_VALID_STORED") == "1"
              and hakv.get("ORDER_OK") == "1" and hakv.get("LOOP_CLOSE_RC") == "0"
              and hakv.get("CANCEL_RC") == "NOT_ATTEMPTED", hahandle)
        check(f"{pfx}_ha_orderings_distinguished",
              seq(hbev, "hook_outcome_published") < seq(hbev, "yield_confirmed")
              and seq(haev, "yield_confirmed") < seq(haev, "hook_outcome_published")
              and hbkv.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "0"
              and hakv.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "1", "")
        mha = re.search(r"HOST_START loop_owner_tid=(\d+)", haout)
        check(f"{pfx}_ha_loop_owner_threads",
              bool(mha) and all(one(haev, n).get("tid") == mha.group(1) for n in
                  ("yield_confirmed", "hook_timer_started",
                   "hook_timer_callback", "hook_outcome_published",
                   "resume_begin", "adapter_outcome_tag_call",
                   "adapter_store_result_valid", "resume_end",
                   "destroy_begin", "hook_timer_closed", "close_callback")), "")
        #--- success section ---
        sout = host_section(text, "HOST_SUCCESS")
        sev = parse_events(sout); skv = parse_kv(sout)
        check(f"{pfx}_suc_exit0_result_ok",
              "HOST_SUCCESS argv=" in text and " exit=0 " in text.split("HOST_SUCCESS argv=")[1].split("\n")[0]
              and skv.get("RESULT") == "OK", "")
        ok_schain = all(len(sev.get(n, [])) == 1 for n in suc_chain)
        sseqs = [seq(sev, n) for n in suc_chain]
        check(f"{pfx}_suc_event_chain_once_strict",
              ok_schain and all(sseqs[i] >= 0 and sseqs[i] < sseqs[i + 1] for i in range(len(sseqs) - 1)), str(sseqs))
        check(f"{pfx}_suc_libuv_and_counts_no_cancel",
              skv.get("SUBMIT_SOURCE") == "LIBUV" and skv.get("LIBUV_RC") == "0"
              and skv.get("INJECTED_RC") == "NOT_INJECTED"
              and skv.get("CANCEL_RC") == "NOT_ATTEMPTED" and skv.get("CANCEL_DETECTED") == "0"
              and skv.get("RESUME_COUNT") == "1" and skv.get("READ_CALLBACK_COUNT") == "1"
              and skv.get("DESTROY_COUNT") == "1" and skv.get("READ_HEX") == EXPECTED.hex()
              and skv.get("RESULT_VALID_STORED") == "1"
              and skv.get("OUTCOME_TAG") == "1" and skv.get("OUTCOME_ERROR_RC") == "0"
              and skv.get("TAG_GETTER_CALLS") == "1" and skv.get("COUNT_GETTER_CALLS") == "1"
              and skv.get("FIRST_GETTER_CALLS") == "1"
              and skv.get("GENERATED_CLEANUP_CALLS") == "0"
              and skv.get("PUBLISH_REJECTED_CALLS") == "0", "")
        #--- reject section ---
        rout = host_section(text, "HOST_REJECT")
        rev = parse_events(rout); rkv = parse_kv(rout)
        check(f"{pfx}_rej_exit1_result_identity",
              "HOST_REJECT argv=" in text and " exit=1 " in text.split("HOST_REJECT argv=")[1].split("\n")[0]
              and rkv.get("RESULT", "").startswith("FAIL_SUBMIT_REJECTED_FROM_GENERATED"), "")
        ok_rchain = all(len(rev.get(n, [])) == 1 for n in rej_chain)
        rseqs = [seq(rev, n) for n in rej_chain]
        check(f"{pfx}_rej_event_chain_once_strict",
              ok_rchain and all(rseqs[i] >= 0 and rseqs[i] < rseqs[i + 1] for i in range(len(rseqs) - 1)), str(rseqs))
        check(f"{pfx}_rej_counts_no_callback_no_resume_no_cancel",
              rkv.get("SUBMIT_SOURCE") == "INJECTED" and rkv.get("LIBUV_RC") == "NOT_CALLED"
              and rkv.get("CANCEL_RC") == "NOT_ATTEMPTED" and rkv.get("CANCEL_DETECTED") == "0"
              and rkv.get("READ_CALLBACK_COUNT") == "0" and rkv.get("RESUME_COUNT") == "0"
              and rkv.get("TAG_GETTER_CALLS") == "0"
              and rkv.get("GENERATED_CLEANUP_CALLS") == "1" and rkv.get("DESTROY_COUNT") == "1"
              and rkv.get("ORDER_OK") == "1" and rkv.get("LOOP_CLOSE_RC") == "0", "")
        #--- async-error control section ---
        aout = host_section(text, "HOST_ASYNC")
        aev = parse_events(aout); akv = parse_kv(aout)
        check(f"{pfx}_asy_exit1_result_identity_no_cancel",
              "HOST_ASYNC argv=" in text and " exit=1 " in text.split("HOST_ASYNC argv=")[1].split("\n")[0]
              and akv.get("RESULT", "").startswith("FAIL_ASYNC_READ_ERROR_FROM_GENERATED")
              and akv.get("CANCEL_RC") == "NOT_ATTEMPTED" and akv.get("CANCEL_DETECTED") == "0", "")
        check(f"{pfx}_asy_real_callback_eisdir_one_resume",
              seq(aev, "yield_confirmed") < seq(aev, "read_callback")
              and one(aev, "read_callback").get("result") == EISDIR_RC
              and one(aev, "read_callback").get("req_ptr") == one(aev, "adapter_submit_read_returned").get("req_ptr")
              and akv.get("OUTCOME_ERROR_RC") == EISDIR_RC
              and akv.get("ASYNC_ERROR_NAME") == "EISDIR"
              and akv.get("RESUME_COUNT") == "1" and akv.get("DESTROY_COUNT") == "1"
              and one(aev, "adapter_outcome_tag_call").get("value") == "2"
              and akv.get("RESULT_VALID_STORED") == "0"
              and akv.get("COPIED_COUNT") == "0" and akv.get("ORDER_OK") == "1"
              and akv.get("LOOP_CLOSE_RC") == "0", "")
        check(f"{pfx}_exe_symbols_in_log",
              re.search(r"\bT suspend_read\b", text) is not None
              and re.search(r"\bT adapter_resume_or_destroy\b", text) is not None
              and re.search(r"\bT adapter_submit_read\b", text) is not None, "")
        exe = os.path.join(STEP15, "build", f"run-{rid}", "host")
        m2 = re.search(rf"exe={re.escape(exe)} size=(\d+) sha256=([0-9a-f]{{64}})", text)
        check(f"{pfx}_exe_hash_matches_log",
              m2 is not None and int(m2.group(1)) == os.path.getsize(exe) and m2.group(2) == sha(exe), "")
        fx = os.path.join(STEP15, "build", f"run-{rid}", "input.txt")
        check(f"{pfx}_fixture_file", open(fx, "rb").read() == EXPECTED, "")
        check(f"{pfx}_inputdir_is_directory",
              os.path.isdir(os.path.join(STEP15, "build", f"run-{rid}", "inputdir")), "")

    atext = open(os.path.join(STEP15, "logs", "probe-asan-step15.log")).read()
    check("probe_asan_pass_six_modes_no_sanitizer_output",
          "checks_passed=19/19" in atext and "HOST_CANCEL" in atext and "HOST_ASYNC" in atext and "HOST_SUCCESS" in atext
          and "HOST_REJECT" in atext and "HOST_HOOK_BEFORE" in atext and "HOST_HOOK_AFTER" in atext
          and "AddressSanitizer" not in atext and "LeakSanitizer" not in atext
          and "runtime error:" not in atext, "")
    for nm in ("compat-step15.log", "task-start-compat-step15.log"):
        ct = open(os.path.join(STEP15, "logs", nm)).read()
        check(f"{nm}_pass", "COMPAT_RESULT=PASS" in ct, "")
    passed = sum(1 for _, ok, _ in checks if ok)
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(out_path, "w") as fh:
        fh.write("# Step 15 independent verification (re-parses persisted logs in place)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"host_src={HOST_SRC} sha256={sha(HOST_SRC)}\nobj={OBJ} sha256={sha(OBJ)}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        fh.write(f"RESULT={'PASS' if passed == len(checks) else 'FAIL'}\n")
    print(f"verify-step15: {passed}/{len(checks)} RESULT={'PASS' if passed == len(checks) else 'FAIL'} log={out_path}")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
