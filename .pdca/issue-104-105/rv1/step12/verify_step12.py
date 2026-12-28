#!/usr/bin/env python3
"""Step 12 independent verifier: re-parses the persisted run/probe logs in
place, recomputes candidate/exe/fixture hashes, and checks source anchors.
Writes its log to argv[1] (default logs/verify-step12.log). Exit 0 iff all pass."""
import datetime, hashlib, os, re, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP12 = WT + "/.pdca/issue-104-105/rv1/step12"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST11 = WT + "/.pdca/issue-104-105/rv1/step11/src/host.cpp"
HOST_SRC = STEP12 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step12-boundary.md"
EXP_OBJ = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXP_GEN = "8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
EXP_POST = "7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
EXP_HOST11 = "fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59"
EXP_PLAN = "508cf808765dd60edc9110057d0de3c5c9c544466c2db60acc32518bd8c53a3d"
EXPECTED = b"libuv-host-step2-ok\n"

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
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(STEP12, "logs", "verify-step12.log")
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    # input identity
    check("obj_sha256_accepted", sha(OBJ) == EXP_OBJ, sha(OBJ))
    check("gen_sha256_accepted", sha(GEN) == EXP_GEN, sha(GEN))
    check("post_ir_sha256_accepted", sha(POST) == EXP_POST, sha(POST))
    check("step11_host_sha256_accepted_unchanged", sha(HOST11) == EXP_HOST11, sha(HOST11))
    check("plan_sha256_frozen", sha(PLAN) == EXP_PLAN, sha(PLAN))
    post_text = open(POST).read()
    check("post_ir_generated_reject_branch_anchors",
          "submit.rejected:" in post_text
          and "call void @adapter_cleanup_request_once" in post_text
          and "call void @adapter_publish_submit_rejected" in post_text
          and "call void @adapter_store_result_valid(i8* %.reload14, i1 false)" in post_text
          and "%rc = call i32 @adapter_submit_read" in post_text
          and "br i1 %rejected, label %submit.rejected" in post_text, "")
    src = open(HOST_SRC).read()
    check("src_suspend_read_call_once", src.count("suspend_read(op->seed") == 1, str(src.count("suspend_read(op->seed")))
    check("src_resume_false_once_destroy_true_thrice_documented",
          src.count("adapter_resume_or_destroy(op->handle, false)") == 1
          and src.count("adapter_resume_or_destroy(op->handle, true)") == 3,
          f"false={src.count('adapter_resume_or_destroy(op->handle, false)')} true={src.count('adapter_resume_or_destroy(op->handle, true)')} (success on_read + terminal reject + unexpected-done else)")
    check("src_uv_fs_read_once_in_adapter_submit",
          src.count("uv_fs_read(op->loop") == 1
          and src.find("extern \"C\" int32_t adapter_submit_read")
          < src.find("uv_fs_read(op->loop")
          < src.find("extern \"C\" void adapter_cleanup_request_once"), "")
    check("src_injection_is_single_and_before_libuv_call",
          src.count("const int rc = UV_EINVAL") == 1
          and src.count("source=INJECTED libuv_called=0") == 1
          and src.find("if (op->inject_submit_failure)")
          < src.find("uv_fs_read(op->loop"), "")
    check("src_injected_status_never_labelled_libuv",
          "LIBUV_RC=NOT_CALLED" in src and "submit_source = 2" in src
          and "submit_source = 1" in src, "")
    for fn in ("adapter_submit_read", "adapter_cleanup_request_once",
               "adapter_publish_submit_rejected", "adapter_outcome_tag",
               "adapter_outcome_count", "adapter_copied_first_byte",
               "adapter_store_result_valid"):
        check(f"src_defines_{fn}", f"extern \"C\"" in src and fn in src, "")
    check("src_no_fabricated_callback_invocation",
          src.count("on_read(req") == 0 and "co_await" not in src, "")

    rej_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "adapter_submit_read_returned",
                 "adapter_cleanup_request_once_from_generated", "read_cleanup",
                 "adapter_publish_submit_rejected_from_generated",
                 "adapter_store_result_valid", "suspend_read_returned",
                 "terminal_submit_rejected_detected", "destroy_begin",
                 "destroy_end", "buffer_reusable_after_completion",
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
    for rid in ("001", "002", "003"):
        logp = os.path.join(STEP12, "logs", f"run-step12-run-{rid}.log")
        text = open(logp).read()
        pfx = f"run{rid}"
        check(f"{pfx}_log_result_pass", "checks_failed=0" in text and text.rstrip().endswith("RESULT=PASS"), "")
        #--- reject section ---
        out = host_section(text, "HOST_REJECT")
        ev = parse_events(out); kv = parse_kv(out)
        check(f"{pfx}_rej_exit_and_result",
              "HOST_REJECT argv=" in text and " exit=1 " in text.split("HOST_REJECT argv=")[1].split("\n")[0]
              and kv.get("RESULT", "").startswith("FAIL_SUBMIT_REJECTED_FROM_GENERATED"), "")
        check(f"{pfx}_rej_injected_precise",
              kv.get("SUBMIT_SOURCE") == "INJECTED" and kv.get("SUBMIT_RC") == "-22"
              and kv.get("INJECTED_RC") == "-22" and kv.get("LIBUV_RC") == "NOT_CALLED"
              and one(ev, "adapter_submit_read_returned").get("source") == "INJECTED"
              and one(ev, "adapter_submit_read_returned").get("libuv_called") == "0", "")
        ok_chain = all(len(ev.get(n, [])) == 1 for n in rej_chain)
        seqs = [seq(ev, n) for n in rej_chain]
        check(f"{pfx}_rej_event_chain_once_strict",
              ok_chain and all(seqs[i] >= 0 and seqs[i] < seqs[i + 1] for i in range(len(seqs) - 1)), str(seqs))
        check(f"{pfx}_rej_generated_branch_inside_ramp",
              seq(ev, "adapter_submit_read_returned") < seq(ev, "adapter_cleanup_request_once_from_generated")
              and seq(ev, "adapter_cleanup_request_once_from_generated") < seq(ev, "read_cleanup")
              and seq(ev, "read_cleanup") < seq(ev, "adapter_publish_submit_rejected_from_generated")
              and seq(ev, "adapter_publish_submit_rejected_from_generated") < seq(ev, "adapter_store_result_valid")
              and seq(ev, "adapter_store_result_valid") < seq(ev, "suspend_read_returned")
              and one(ev, "adapter_store_result_valid").get("value") == "0", "")
        check(f"{pfx}_rej_final_suspend_not_pending",
              one(ev, "suspend_read_returned").get("done") == "1"
              and kv.get("FRAME_DONE_AT_RAMP_RETURN") == "1"
              and kv.get("YIELD_CONFIRMED") == "0" and "yield_confirmed" not in ev
              and kv.get("TERMINAL_REJECT_DETECTED") == "1", "")
        check(f"{pfx}_rej_no_callback_no_resume_no_getters",
              kv.get("READ_CALLBACK_COUNT") == "0" and kv.get("RESUME_COUNT") == "0"
              and kv.get("TAG_GETTER_CALLS") == "0" and kv.get("COUNT_GETTER_CALLS") == "0"
              and kv.get("FIRST_GETTER_CALLS") == "0"
              and "read_callback" not in ev and "resume_begin" not in ev, "")
        check(f"{pfx}_rej_exactly_once_cleanup_destroy",
              kv.get("GENERATED_CLEANUP_CALLS") == "1" and kv.get("PUBLISH_REJECTED_CALLS") == "1"
              and kv.get("PUBLISH_REJECTED_RC") == "-22" and kv.get("READ_CLEANUP_COUNT") == "1"
              and kv.get("OPEN_CLEANUP_COUNT") == "1" and kv.get("CLOSE_CLEANUP_COUNT") == "1"
              and kv.get("DESTROY_COUNT") == "1" and kv.get("STORE_VALID_COUNT") == "1"
              and kv.get("RESULT_VALID_STORED") == "0", "")
        m = re.search(r"HOST_START loop_owner_tid=(\d+)", out)
        owner = m.group(1) if m else ""
        check(f"{pfx}_rej_loop_owner_threads",
              bool(owner) and all(one(ev, n).get("tid") == owner for n in
                  ("adapter_cleanup_request_once_from_generated",
                   "adapter_publish_submit_rejected_from_generated",
                   "adapter_store_result_valid", "terminal_submit_rejected_detected",
                   "destroy_begin", "close_callback")), owner)
        handle = one(ev, "suspend_read_returned").get("handle_ptr", "")
        check(f"{pfx}_rej_same_frame_handle",
              bool(handle) and handle not in ("(nil)", "0x0")
              and one(ev, "terminal_submit_rejected_detected").get("handle_ptr") == handle
              and one(ev, "destroy_begin").get("handle_ptr") == handle
              and kv.get("HANDLE_PTR") == handle, handle)
        check(f"{pfx}_rej_no_success_bytes_loop_clean",
              kv.get("OUTCOME_TAG") == "0" and kv.get("COPIED_COUNT") == "0"
              and kv.get("READ_N") == "-1" and kv.get("ORDER_OK") == "1"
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
              and skv.get("GENERATED_CLEANUP_CALLS") == "0"
              and skv.get("PUBLISH_REJECTED_CALLS") == "0", "")
        check(f"{pfx}_exe_symbols_in_log",
              re.search(r"\bT suspend_read\b", text) is not None
              and re.search(r"\bT adapter_resume_or_destroy\b", text) is not None
              and re.search(r"\bT adapter_submit_read\b", text) is not None, "")
        exe = os.path.join(STEP12, "build", f"run-{rid}", "host")
        m2 = re.search(rf"exe={re.escape(exe)} size=(\d+) sha256=([0-9a-f]{{64}})", text)
        check(f"{pfx}_exe_hash_matches_log",
              m2 is not None and int(m2.group(1)) == os.path.getsize(exe) and m2.group(2) == sha(exe), "")
        fx = os.path.join(STEP12, "build", f"run-{rid}", "input.txt")
        check(f"{pfx}_fixture_file", open(fx, "rb").read() == EXPECTED, "")

    # preserved first-failed runner runs (parser bug only; traces correct)
    for rid in ("001", "002", "003"):
        ff = open(os.path.join(STEP12, "logs", f"run-step12-run-{rid}-first-failed.log")).read()
        check(f"run{rid}_first_failed_preserved_parser_bug_only",
              "checks_passed=37/38" in ff and "FAIL rej_exactly_one_failure_no_success_bytes" in ff
              and "terminal_submit_rejected_detected" in ff
              and "RESULT=FAIL_SUBMIT_REJECTED_FROM_GENERATED" in ff, "")
    vff = open(os.path.join(STEP12, "logs", "verify-step12-first-failed.log")).read()
    check("verify_first_failed_preserved_anchor_bug_only",
          "checks_passed=75/76" in vff and "FAIL src_injection_is_single_and_before_libuv_call" in vff, "")
    # asan probe
    atext = open(os.path.join(STEP12, "logs", "probe-asan-step12.log")).read()
    check("probe_asan_pass_both_modes_no_sanitizer_output",
          "checks_passed=7/7" in atext and "HOST_REJECT" in atext and "HOST_SUCCESS" in atext
          and "AddressSanitizer" not in atext and "LeakSanitizer" not in atext
          and "runtime error:" not in atext, "")
    # compat
    for nm in ("compat-step12.log", "task-start-compat-step12.log"):
        ct = open(os.path.join(STEP12, "logs", nm)).read()
        check(f"{nm}_pass", "COMPAT_RESULT=PASS" in ct, "")
    passed = sum(1 for _, ok, _ in checks if ok)
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(out_path, "w") as fh:
        fh.write("# Step 12 independent verification (re-parses persisted logs in place)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"host_src={HOST_SRC} sha256={sha(HOST_SRC)}\nobj={OBJ} sha256={sha(OBJ)}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        fh.write(f"RESULT={'PASS' if passed == len(checks) else 'FAIL'}\n")
    print(f"verify-step12: {passed}/{len(checks)} RESULT={'PASS' if passed == len(checks) else 'FAIL'} log={out_path}")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
