#!/usr/bin/env python3
"""Step 13 independent verifier: re-parses the persisted run/probe logs in
place, recomputes candidate/exe/fixture hashes, and checks source anchors.
Writes its log to argv[1] (default logs/verify-step13.log). Exit 0 iff all pass."""
import datetime, errno, hashlib, os, re, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP13 = WT + "/.pdca/issue-104-105/rv1/step13"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST12 = WT + "/.pdca/issue-104-105/rv1/step12/src/host.cpp"
HOST_SRC = STEP13 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step13-boundary.md"
EXP_OBJ = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXP_GEN = "8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
EXP_POST = "7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
EXP_HOST12 = "2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c"
EXP_PLAN = "d06d890c334bc93a8c542fdeebb78d4cc0259c180e4e372ffb371cb2ce401648"
EXPECTED = b"libuv-host-step2-ok\n"
EISDIR_RC = str(-errno.EISDIR)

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
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(STEP13, "logs", "verify-step13.log")
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    check("obj_sha256_accepted", sha(OBJ) == EXP_OBJ, sha(OBJ))
    check("gen_sha256_accepted", sha(GEN) == EXP_GEN, sha(GEN))
    check("post_ir_sha256_accepted", sha(POST) == EXP_POST, sha(POST))
    check("step12_host_sha256_accepted_unchanged", sha(HOST12) == EXP_HOST12, sha(HOST12))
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
    check("src_resume_false_once_destroy_true_thrice_documented",
          src.count("adapter_resume_or_destroy(op->handle, false)") == 1
          and src.count("adapter_resume_or_destroy(op->handle, true)") == 3,
          f"false={src.count('adapter_resume_or_destroy(op->handle, false)')} true={src.count('adapter_resume_or_destroy(op->handle, true)')} (on_read unified + terminal reject + unexpected-done else)")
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
    check("src_async_flag_single_parse",
          src.count('std::strcmp(argv[3], "--async-read-error")') == 1, "")
    check("src_async_publishes_tag2_with_actual_result",
          src.count("op->outcome_tag = 2;") == 1
          and src.count("op->outcome_error_rc = static_cast<int32_t>(req->result);") == 1
          and src.find("cleanup_read_req_once(op);") < src.find("op->outcome_tag = 2;"), "")
    check("src_no_fabricated_callback_invocation",
          src.count("on_read(req") == 0 and "co_await" not in src, "")
    for fn in ("adapter_submit_read", "adapter_cleanup_request_once",
               "adapter_publish_submit_rejected", "adapter_outcome_tag",
               "adapter_outcome_count", "adapter_copied_first_byte",
               "adapter_store_result_valid"):
        check(f"src_defines_{fn}", f"extern \"C\"" in src and fn in src, "")

    asy_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "adapter_submit_read_returned", "suspend_read_returned",
                 "yield_confirmed", "read_callback", "read_cleanup",
                 "outcome_published", "resume_begin", "adapter_outcome_tag_call",
                 "adapter_store_result_valid", "resume_end",
                 "buffer_reusable_after_completion", "destroy_begin",
                 "destroy_end", "close_submit_returned", "close_callback",
                 "close_cleanup"]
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
        logp = os.path.join(STEP13, "logs", f"run-step13-run-{rid}.log")
        text = open(logp).read()
        pfx = f"run{rid}"
        check(f"{pfx}_log_result_pass", "checks_failed=0" in text and text.rstrip().endswith("RESULT=PASS"), "")
        #--- async section ---
        out = host_section(text, "HOST_ASYNC")
        ev = parse_events(out); kv = parse_kv(out)
        check(f"{pfx}_asy_exit1_result_identity",
              "HOST_ASYNC argv=" in text and " exit=1 " in text.split("HOST_ASYNC argv=")[1].split("\n")[0]
              and kv.get("RESULT", "").startswith("FAIL_ASYNC_READ_ERROR_FROM_GENERATED")
              and sum(1 for ln in out.splitlines() if ln.startswith("RESULT=")) == 1, "")
        check(f"{pfx}_asy_submit_accepted_real_libuv",
              kv.get("SUBMIT_SOURCE") == "LIBUV" and kv.get("SUBMIT_RC") == "0"
              and kv.get("LIBUV_RC") == "0" and kv.get("INJECTED_RC") == "NOT_INJECTED"
              and one(ev, "adapter_submit_read_returned").get("source") == "LIBUV"
              and one(ev, "adapter_submit_read_returned").get("libuv_called") == "1", "")
        check(f"{pfx}_asy_return_before_callback",
              one(ev, "suspend_read_returned").get("done") == "0"
              and kv.get("FRAME_DONE_AT_RAMP_RETURN") == "0" and kv.get("YIELD_CONFIRMED") == "1"
              and seq(ev, "adapter_submit_read_returned") < seq(ev, "suspend_read_returned")
              < seq(ev, "yield_confirmed") < seq(ev, "read_callback"), "")
        check(f"{pfx}_asy_real_callback_error_eisdir",
              one(ev, "read_callback").get("result") == EISDIR_RC
              and kv.get("READ_CALLBACK_RESULT") == EISDIR_RC
              and kv.get("READ_CALLBACK_ERROR") == "1"
              and kv.get("OUTCOME_ERROR_RC") == EISDIR_RC
              and kv.get("ASYNC_ERROR_NAME") == "EISDIR"
              and kv.get("READ_CALLBACK_COUNT") == "1"
              and one(ev, "read_callback").get("req_ptr") == one(ev, "adapter_submit_read_returned").get("req_ptr"), "")
        ok_chain = all(len(ev.get(n, [])) == 1 for n in asy_chain)
        seqs = [seq(ev, n) for n in asy_chain]
        check(f"{pfx}_asy_event_chain_once_strict",
              ok_chain and all(seqs[i] >= 0 and seqs[i] < seqs[i + 1] for i in range(len(seqs) - 1)), str(seqs))
        check(f"{pfx}_asy_cleanup_once_then_publish_binds_code",
              kv.get("READ_CLEANUP_COUNT") == "1"
              and one(ev, "outcome_published").get("tag") == "2"
              and one(ev, "outcome_published").get("error_rc") == EISDIR_RC
              and seq(ev, "read_callback") < seq(ev, "read_cleanup") < seq(ev, "outcome_published")
              and kv.get("GENERATED_CLEANUP_CALLS") == "0"
              and kv.get("PUBLISH_REJECTED_CALLS") == "0", "")
        check(f"{pfx}_asy_generated_validate_failure_after_resume",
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
        check(f"{pfx}_asy_loop_owner_threads",
              bool(owner) and all(one(ev, n).get("tid") == owner for n in
                  ("read_callback", "outcome_published", "resume_begin",
                   "adapter_outcome_tag_call", "adapter_store_result_valid",
                   "resume_end", "destroy_begin", "close_callback")), owner)
        handle = one(ev, "suspend_read_returned").get("handle_ptr", "")
        check(f"{pfx}_asy_same_frame_handle",
              bool(handle) and handle not in ("(nil)", "0x0")
              and one(ev, "resume_begin").get("handle_ptr") == handle
              and one(ev, "resume_end").get("handle_ptr") == handle
              and one(ev, "destroy_begin").get("handle_ptr") == handle
              and kv.get("HANDLE_PTR") == handle, handle)
        check(f"{pfx}_asy_no_success_bytes_loop_clean",
              kv.get("OUTCOME_COUNT") == "0" and kv.get("COPIED_COUNT") == "0"
              and kv.get("READ_N") == "-1" and kv.get("READ_HEX", "x") == ""
              and "read_bytes_copied" not in ev
              and kv.get("DESTROY_COUNT") == "1" and kv.get("ORDER_OK") == "1"
              and kv.get("LOOP_ALIVE_AFTER_RUN") == "0" and kv.get("LOOP_CLOSE_RC") == "0"
              and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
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
        check(f"{pfx}_suc_libuv_and_counts",
              skv.get("SUBMIT_SOURCE") == "LIBUV" and skv.get("LIBUV_RC") == "0"
              and skv.get("INJECTED_RC") == "NOT_INJECTED"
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
        check(f"{pfx}_rej_counts_no_callback_no_resume",
              rkv.get("SUBMIT_SOURCE") == "INJECTED" and rkv.get("LIBUV_RC") == "NOT_CALLED"
              and rkv.get("READ_CALLBACK_COUNT") == "0" and rkv.get("RESUME_COUNT") == "0"
              and rkv.get("TAG_GETTER_CALLS") == "0"
              and rkv.get("GENERATED_CLEANUP_CALLS") == "1" and rkv.get("DESTROY_COUNT") == "1"
              and rkv.get("ORDER_OK") == "1" and rkv.get("LOOP_CLOSE_RC") == "0", "")
        check(f"{pfx}_exe_symbols_in_log",
              re.search(r"\bT suspend_read\b", text) is not None
              and re.search(r"\bT adapter_resume_or_destroy\b", text) is not None
              and re.search(r"\bT adapter_submit_read\b", text) is not None, "")
        exe = os.path.join(STEP13, "build", f"run-{rid}", "host")
        m2 = re.search(rf"exe={re.escape(exe)} size=(\d+) sha256=([0-9a-f]{{64}})", text)
        check(f"{pfx}_exe_hash_matches_log",
              m2 is not None and int(m2.group(1)) == os.path.getsize(exe) and m2.group(2) == sha(exe), "")
        fx = os.path.join(STEP13, "build", f"run-{rid}", "input.txt")
        check(f"{pfx}_fixture_file", open(fx, "rb").read() == EXPECTED, "")
        check(f"{pfx}_inputdir_is_directory",
              os.path.isdir(os.path.join(STEP13, "build", f"run-{rid}", "inputdir")), "")

    atext = open(os.path.join(STEP13, "logs", "probe-asan-step13.log")).read()
    check("probe_asan_pass_three_modes_no_sanitizer_output",
          "checks_passed=10/10" in atext and "HOST_ASYNC" in atext and "HOST_SUCCESS" in atext
          and "HOST_REJECT" in atext
          and "AddressSanitizer" not in atext and "LeakSanitizer" not in atext
          and "runtime error:" not in atext, "")
    for nm in ("compat-step13.log", "task-start-compat-step13.log"):
        ct = open(os.path.join(STEP13, "logs", nm)).read()
        check(f"{nm}_pass", "COMPAT_RESULT=PASS" in ct, "")
    passed = sum(1 for _, ok, _ in checks if ok)
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(out_path, "w") as fh:
        fh.write("# Step 13 independent verification (re-parses persisted logs in place)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"host_src={HOST_SRC} sha256={sha(HOST_SRC)}\nobj={OBJ} sha256={sha(OBJ)}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        fh.write(f"RESULT={'PASS' if passed == len(checks) else 'FAIL'}\n")
    print(f"verify-step13: {passed}/{len(checks)} RESULT={'PASS' if passed == len(checks) else 'FAIL'} log={out_path}")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
