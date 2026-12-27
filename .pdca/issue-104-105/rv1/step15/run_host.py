#!/usr/bin/env python3
"""Step 15 runner: build (accepted Step 10 object + Step 15 successor
adapter/host, real libuv) once per run id (001..003), then per run SIX
calls of the same binary:
  (h1) hook-before [--hook-outcome-before-yield on a regular file,
       seed=63]: hook submit returns rc=0 SOURCE=HOOK with NO uv_fs_read
       call; generated ramp returns pending (done=0: actual yield);
       hook outcome published AFTER that return but BEFORE the host
       records yield_confirmed (snapshot yield=0/resume=0 in the publish
       event, no resume attempted); host rechecks/finds it in the
       confirmation point, then exactly one resume of the same frame
       (generated validate.success stores true); exit 0
       OK_HOOK_BEFORE_YIELD_FROM_GENERATED. No read callback exists.
  (h2) hook-after [--hook-outcome-after-yield, seed=63]: same hook
       submit; yield_confirmed recorded first, 0ms timer armed, frame
       held suspended across a loop iteration, timer callback publishes
       (snapshot yield=1/resume=0) and the single resume follows; exit 0
       OK_HOOK_AFTER_YIELD_FROM_GENERATED. No read callback exists.
  (a) cancel [--cancel-accepted-read on a regular file,
      UV_THREADPOOL_SIZE=1]: real uv_fs_read ACCEPTED (rc=0 LIBUV)
      inside the generated ramp behind the running blocker on the sole
      pool thread, ramp returns/yields to host BEFORE any callback,
      THEN uv_cancel of the SAME request is accepted (rc=0) on the
      loop-owner thread (acceptance is not completion: no cleanup or
      buffer reuse at that point), one callback of the SAME request on
      the loop-owner thread delivers UV_ECANCELED (-125), exactly-once
      cleanup, publish tag=2/error_rc=-125, exactly one resume of the
      same frame whose GENERATED validate.failure branch reads tag=2
      and stores false; host exit 1 expected-negative
      FAIL_READ_CANCELLED_FROM_GENERATED;
  (b) success control (regular file, no flag, seed=67): Step 11 path,
      exit 0 RESULT=OK;
  (c) reject control [--inject-read-submit-failure, regular file]:
      Step 12 injected submit rejection, exit 1 expected-negative, no
      callback/resume;
  (d) async-error control [--async-read-error on a DIRECTORY path]:
      Step 13 real UV_EISDIR callback error, exit 1 expected-negative.
Each run recorded separately with exact argv, exits, versions, input
hashes and a candidate-bound check set. Writes logs/run-step15-run-00X.log.
Exit 0 iff all three runs PASS."""
import datetime, errno, hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP15 = WT + "/.pdca/issue-104-105/rv1/step15"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST14 = WT + "/.pdca/issue-104-105/rv1/step14/src/host.cpp"
HOST5 = WT + "/.pdca/issue-104-105/rv1/step5/src/host.cpp"
HOST_SRC = STEP15 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step15-boundary.md"
EXPECTED_OBJ_SHA = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXPECTED_HEAD = "508c91a52389efb1ba2b86767f08878df860b7b4"
EXPECTED = b"libuv-host-step2-ok\n"
SEED = EXPECTED[0] - 41  # generated continuation recomputes trunc(seed+41)
HOOK_PAYLOAD = b"hook-step15-ok\n"
HOOK_SEED = HOOK_PAYLOAD[0] - 41  # 63; payload first byte 'h' != fixture 'l'
EISDIR_RC = -errno.EISDIR  # -21 on Linux
ECANCELED_RC = -125  # UV_ECANCELED (libuv <uv.h> value, observed in Step 5)
KIT_BIN = os.path.expanduser("~/.local/llvm-14/usr/lib/llvm-14/bin")
LD = os.path.expanduser("~/.local/llvm-14/usr/lib/llvm-14/lib") + ":" + \
     os.path.expanduser("~/.local/llvm-14/usr/lib/x86_64-linux-gnu")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def run_cmd(argv, env_extra=None, timeout=60, cwd=WT):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    try:
        p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True,
                           text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        return -999, out, err, True

def parse_events(text):
    events = {}
    for ln in text.splitlines():
        if not ln.startswith("EVENT "):
            continue
        toks = ln.split()
        d = {}
        for t in toks:
            if "=" in t:
                k, v = t.split("=", 1)
                d[k] = v
        name = d.get("name")
        if name:
            events.setdefault(name, []).append(d)
    return events

def parse_kv(text):
    kv = {}
    for ln in text.splitlines():
        m = re.match(r"^([A-Z_]+)=(.*)$", ln.strip())
        if m:
            kv[m.group(1)] = m.group(2).strip()
    return kv

def one(events, name):
    lst = events.get(name, [])
    return lst[0] if lst else {}

def seq_of(events, name):
    d = one(events, name)
    try:
        return int(d.get("seq", "-1"))
    except ValueError:
        return -1

def one_run(run_id):
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.join(STEP15, "logs"), exist_ok=True)
    build_dir = os.path.join(STEP15, "build", f"run-{run_id}")
    os.makedirs(build_dir, exist_ok=True)
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(EXPECTED)
    inputdir = os.path.join(build_dir, "inputdir")
    os.makedirs(inputdir, exist_ok=True)
    exe = os.path.join(build_dir, "host")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    inputs = {p: sha(p) for p in (OBJ, GEN, POST, HOST14, HOST5, HOST_SRC, PLAN)}
    check("accepted_object_sha256", inputs[OBJ] == EXPECTED_OBJ_SHA, inputs[OBJ])
    check("fixture_bytes", len(EXPECTED) == 20 and EXPECTED[0:1] == b"l", f"len={len(EXPECTED)} first={EXPECTED[0]} seed={SEED}")
    check("seed_matches_generated_expected", (SEED + 41) % 256 == EXPECTED[0], f"seed={SEED}")
    check("hook_seed_matches_payload_first_byte", (HOOK_SEED + 41) % 256 == HOOK_PAYLOAD[0], f"hook_seed={HOOK_SEED}")
    check("hook_payload_distinct_from_fixture_bytes", HOOK_PAYLOAD != EXPECTED and HOOK_PAYLOAD[0] != EXPECTED[0] and len(HOOK_PAYLOAD) == 15, f"payload={HOOK_PAYLOAD!r} fixture_first={EXPECTED[0]}")
    check("inputdir_is_directory", os.path.isdir(inputdir), inputdir)
    check("eisdir_rc_is_minus_21", EISDIR_RC == -21, f"EISDIR={errno.EISDIR} rc={EISDIR_RC}")
    check("ecanceled_rc_is_minus_125", ECANCELED_RC == -125, f"ECANCELED={ECANCELED_RC}")

    rc_gpp, out_gpp, err_gpp, _ = run_cmd(["g++", "--version"], timeout=30)
    gpp_first = out_gpp.splitlines()[0] if out_gpp else ""
    rc_uname, out_uname, _, _ = run_cmd(["uname", "-m"], timeout=30)
    rc_head, out_head, _, _ = run_cmd(["git", "rev-parse", "HEAD"], timeout=30)
    rc_branch, out_branch, _, _ = run_cmd(["git", "branch", "--show-current"], timeout=30)
    rc_top, out_top, _, _ = run_cmd(["git", "rev-parse", "--show-toplevel"], timeout=30)
    llvm_config = os.path.join(KIT_BIN, "llvm-config")
    rc_lc, out_lc, err_lc, _ = run_cmd([llvm_config, "--version"],
                                       env_extra={"LD_LIBRARY_PATH": LD}, timeout=30)

    build_argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
                  HOST_SRC, OBJ, "-o", exe, "-luv"]
    rc_build, out_build, err_build, to_build = run_cmd(build_argv, timeout=120)
    check("build_exit_0", rc_build == 0 and not to_build, f"exit={rc_build} timeout={to_build}")
    exe_sha = sha(exe) if os.path.exists(exe) else "ABSENT"
    exe_size = os.path.getsize(exe) if os.path.exists(exe) else -1
    check("exe_exists", exe_size > 0, f"size={exe_size} sha256={exe_sha}")

    # ---- (a) cancel invocation (real accepted cancellation, after yield) ----
    can_argv = [exe, fixture, str(SEED), "--cancel-accepted-read"]
    rc_can, out_can, err_can, to_can = run_cmd(
        can_argv, env_extra={"UV_THREADPOOL_SIZE": "1"}, timeout=30)
    ev = parse_events(out_can)
    kv = parse_kv(out_can)
    def cc_ok(name, ok, detail=""): check("can_" + name, ok, detail)
    cc_ok("host_exit_1_expected_negative", rc_can == 1 and not to_can, f"exit={rc_can} timeout={to_can}")
    cc_ok("result_cancelled_from_generated",
          kv.get("RESULT", "").startswith("FAIL_READ_CANCELLED_FROM_GENERATED")
          and sum(1 for ln in out_can.splitlines() if ln.startswith("RESULT=")) == 1,
          kv.get("RESULT", ""))
    cc_ok("libuv_version_1_43_0", "libuv_version=1.43.0" in out_can, "")
    cc_ok("mode_flags_cancel_not_inject_not_async",
          kv.get("MODE") == "native_cancel_generated_coroutine"
          and "cancel_accepted_read=1" in out_can
          and "async_read_error=0" in out_can and "inject_submit_failure=0" in out_can
          and kv.get("CANCEL_ACCEPTED_READ_MODE") == "1"
          and kv.get("ASYNC_READ_ERROR_MODE") == "0"
          and kv.get("THREADPOOL_ENV") == "1"
          and "threadpool_env=1" in out_can, kv.get("MODE", ""))
    cc_ok("submit_accepted_real_libuv_rc0",
          one(ev, "adapter_submit_read_returned").get("rc") == "0"
          and one(ev, "adapter_submit_read_returned").get("source") == "LIBUV"
          and one(ev, "adapter_submit_read_returned").get("libuv_called") == "1"
          and kv.get("SUBMIT_SOURCE") == "LIBUV" and kv.get("SUBMIT_RC") == "0"
          and kv.get("LIBUV_RC") == "0" and kv.get("INJECTED_RC") == "NOT_INJECTED", "")
    handle = one(ev, "suspend_read_returned").get("handle_ptr", "")
    cc_ok("blocker_occupies_sole_pool_thread_before_submit",
          one(ev, "blocker_submit_returned").get("rc") == "0"
          and len(ev.get("blocker_submit_returned", [])) == 1
          and len(ev.get("blocker_started_observed", [])) == 1
          and kv.get("BLOCKER_SUBMIT_RC") == "0"
          and seq_of(ev, "adapter_submit_read_begin") < seq_of(ev, "blocker_submit_returned")
          < seq_of(ev, "blocker_started_observed") < seq_of(ev, "adapter_submit_read_returned")
          and one(ev, "blocker_submit_returned").get("read_req_ptr")
              == one(ev, "adapter_submit_read_returned").get("req_ptr"), "")
    cc_ok("return_to_host_before_callback_pending_yield",
          one(ev, "suspend_read_returned").get("done") == "0"
          and kv.get("FRAME_DONE_BEFORE_RESUME") == "0"
          and kv.get("FRAME_DONE_AT_RAMP_RETURN") == "0"
          and kv.get("YIELD_CONFIRMED") == "1" and kv.get("TERMINAL_REJECT_DETECTED") == "0"
          and seq_of(ev, "adapter_submit_read_returned") < seq_of(ev, "suspend_read_returned")
          < seq_of(ev, "yield_confirmed") < seq_of(ev, "read_callback"), "")
    cc_ok("cancel_accepted_after_yield_before_callback",
          len(ev.get("cancel_requested", [])) == 1
          and len(ev.get("cancel_returned", [])) == 1
          and len(ev.get("blocker_released", [])) == 1
          and one(ev, "cancel_returned").get("rc") == "0"
          and kv.get("CANCEL_ATTEMPTED") == "1" and kv.get("CANCEL_RC") == "0"
          and kv.get("CANCEL_ACCEPTED") == "1"
          and seq_of(ev, "yield_confirmed") < seq_of(ev, "cancel_requested")
          < seq_of(ev, "cancel_returned") < seq_of(ev, "blocker_released")
          < seq_of(ev, "read_callback")
          and one(ev, "cancel_requested").get("req_ptr")
              == one(ev, "adapter_submit_read_returned").get("req_ptr")
          and one(ev, "cancel_returned").get("req_ptr")
              == one(ev, "adapter_submit_read_returned").get("req_ptr")
          and one(ev, "cancel_requested").get("handle_ptr") == handle, "")
    cc_ok("acceptance_is_not_completion_cleanup_reuse_only_after_callback",
          seq_of(ev, "cancel_returned") < seq_of(ev, "read_callback")
          < seq_of(ev, "read_cleanup") < seq_of(ev, "outcome_published")
          < seq_of(ev, "resume_begin") < seq_of(ev, "resume_end")
          < seq_of(ev, "buffer_reusable_after_completion")
          and kv.get("READ_CLEANUP_COUNT") == "1"
          and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
    cc_ok("real_callback_ecanceled_same_request",
          one(ev, "read_callback").get("result") == str(ECANCELED_RC)
          and kv.get("READ_CALLBACK_COUNT") == "1"
          and kv.get("READ_CALLBACK_RESULT") == str(ECANCELED_RC)
          and kv.get("READ_CALLBACK_ERROR") == "1"
          and kv.get("OUTCOME_ERROR_RC") == str(ECANCELED_RC)
          and kv.get("ASYNC_ERROR_NAME") == "ECANCELED"
          and kv.get("CANCEL_ERROR_NAME") == "ECANCELED"
          and kv.get("CANCEL_DETECTED") == "1"
          and one(ev, "read_callback").get("req_ptr") == one(ev, "adapter_submit_read_returned").get("req_ptr")
          and one(ev, "read_callback").get("req_ptr") == one(ev, "read_cleanup").get("req_ptr")
          and one(ev, "read_callback").get("req_ptr") == one(ev, "cancel_returned").get("req_ptr"), "")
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
    cseqs = {n: seq_of(ev, n) for n in can_chain}
    cc_ok("can_event_chain_once_strict",
          all(len(ev.get(n, [])) == 1 for n in can_chain)
          and all(cseqs[n] >= 0 for n in can_chain)
          and all(cseqs[can_chain[i]] < cseqs[can_chain[i + 1]] for i in range(len(can_chain) - 1))
          and cseqs["suspend_read_call_begin"] < cseqs["adapter_submit_read_begin"]
          and len(ev.get("blocker_after", [])) == 1
          and seq_of(ev, "blocker_after") > cseqs["cancel_returned"]
          and kv.get("BLOCKER_AFTER_COUNT") == "1"
          and kv.get("BLOCKER_AFTER_STATUS") == "0"
          and one(ev, "blocker_after").get("status") == "0",
          str({n: len(ev.get(n, [])) for n in can_chain if len(ev.get(n, [])) != 1}))
    cc_ok("cleanup_once_before_publish_binds_ecanceled_code",
          kv.get("READ_CLEANUP_COUNT") == "1"
          and one(ev, "read_cleanup").get("count") == "1"
          and one(ev, "outcome_published").get("tag") == "2"
          and one(ev, "outcome_published").get("error_rc") == str(ECANCELED_RC)
          and one(ev, "outcome_published").get("count") == "0"
          and cseqs["read_callback"] < cseqs["read_cleanup"] < cseqs["outcome_published"]
          and kv.get("GENERATED_CLEANUP_CALLS") == "0"
          and kv.get("PUBLISH_REJECTED_CALLS") == "0", "")
    cc_ok("exactly_one_resume_same_frame_loop_thread",
          bool(handle) and handle not in ("(nil)", "0x0", "0")
          and one(ev, "resume_begin").get("handle_ptr") == handle
          and one(ev, "resume_end").get("handle_ptr") == handle
          and kv.get("HANDLE_PTR") == handle
          and kv.get("RESUME_COUNT") == "1"
          and one(ev, "resume_end").get("done") == "1"
          and kv.get("FRAME_DONE_AFTER_RESUME") == "1", handle)
    cc_ok("generated_validate_failure_observed_after_resume",
          one(ev, "adapter_outcome_tag_call").get("value") == "2"
          and one(ev, "adapter_outcome_tag_call").get("call_count") == "1"
          and one(ev, "adapter_store_result_valid").get("value") == "0"
          and cseqs["outcome_published"] < cseqs["resume_begin"]
          < cseqs["adapter_outcome_tag_call"] < cseqs["adapter_store_result_valid"]
          < cseqs["resume_end"]
          and kv.get("TAG_GETTER_CALLS") == "1" and kv.get("COUNT_GETTER_CALLS") == "0"
          and kv.get("FIRST_GETTER_CALLS") == "0"
          and "adapter_outcome_count_call" not in ev
          and "adapter_copied_first_byte_call" not in ev
          and kv.get("STORE_VALID_COUNT") == "1"
          and kv.get("RESULT_VALID_STORED") == "0"
          and kv.get("OUTCOME_TAG") == "2", "")
    cc_ok("no_success_bytes_exactly_one_terminal_failure",
          kv.get("OUTCOME_COUNT") == "0" and kv.get("COPIED_COUNT") == "0"
          and kv.get("READ_N") == "-1" and kv.get("READ_HEX", "x") == ""
          and "read_bytes_copied" not in ev
          and kv.get("RESULT", "").startswith("FAIL_READ_CANCELLED_FROM_GENERATED"), "")
    cc_ok("destroy_once_after_resume_and_buffer_reuse_point",
          kv.get("DESTROY_COUNT") == "1"
          and one(ev, "destroy_begin").get("handle_ptr") == handle
          and one(ev, "destroy_begin").get("done") == "1"
          and cseqs["resume_end"] < cseqs["buffer_reusable_after_completion"]
          < cseqs["destroy_begin"] < cseqs["destroy_end"]
          and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
    cc_ok("cleanups_and_loop_clean_close_drains",
          kv.get("OPEN_CLEANUP_COUNT") == "1" and kv.get("READ_CLEANUP_COUNT") == "1"
          and kv.get("CLOSE_CLEANUP_COUNT") == "1" and kv.get("CLOSE_CALLBACK_COUNT") == "1"
          and one(ev, "close_submit_returned").get("rc") == "0"
          and one(ev, "close_callback").get("result") == "0"
          and kv.get("ORDER_OK") == "1" and kv.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and kv.get("LOOP_CLOSE_RC") == "0" and kv.get("UV_RUN_RC") == "0"
          and not to_can, "")
    m = re.search(r"HOST_START loop_owner_tid=(\d+)", out_can)
    owner = m.group(1) if m else ""
    thread_names = ["adapter_submit_read_begin", "blocker_submit_returned",
                    "blocker_started_observed", "adapter_submit_read_returned",
                    "suspend_read_returned", "yield_confirmed",
                    "cancel_requested", "cancel_returned", "blocker_released",
                    "read_callback", "read_cleanup", "outcome_published",
                    "resume_begin", "adapter_outcome_tag_call",
                    "adapter_store_result_valid", "blocker_after",
                    "resume_end", "destroy_begin", "close_callback"]
    cc_ok("all_key_events_on_loop_owner_tid",
          bool(owner) and all(one(ev, n).get("tid") == owner for n in thread_names),
          f"owner={owner}")
    hs = {}
    m2 = re.search(r"HOST_START .*buffer_ptr=(\S+) read_req_ptr=(\S+)", out_can)
    if m2:
        hs["buffer_ptr"], hs["read_req_ptr"] = m2.group(1), m2.group(2)
    cc_ok("submit_buf_is_host_buffer_and_req_identity",
          one(ev, "adapter_submit_read_begin").get("buf_is_buffer") == "1"
          and one(ev, "adapter_submit_read_begin").get("buf_ptr") == hs.get("buffer_ptr")
          and one(ev, "adapter_submit_read_returned").get("req_ptr") == hs.get("read_req_ptr")
          and one(ev, "cancel_returned").get("req_ptr") == hs.get("read_req_ptr")
          and one(ev, "suspend_read_call_begin").get("seed") == str(SEED), str(hs))
    cc_ok("no_cancel_attempted_in_summary_distinction",
          kv.get("CANCEL_ACCEPTED") == "1" and kv.get("CANCEL_RC") == "0"
          and kv.get("SUBMIT_RC") == "0" and kv.get("LIBUV_RC") == "0", "")

    # ---- (h1) hook-before invocation (seed=63, regular file) ----
    hb_argv = [exe, fixture, str(HOOK_SEED), "--hook-outcome-before-yield"]
    rc_hb, out_hb, err_hb, to_hb = run_cmd(hb_argv, timeout=30)
    hbv = parse_events(out_hb)
    hbk = parse_kv(out_hb)
    def hb_ok(name, ok, detail=""): check("hb_" + name, ok, detail)
    hb_ok("host_exit_0", rc_hb == 0 and not to_hb, f"exit={rc_hb} timeout={to_hb}")
    hb_ok("result_before_yield_from_generated",
          hbk.get("RESULT") == "OK_HOOK_BEFORE_YIELD_FROM_GENERATED"
          and sum(1 for ln in out_hb.splitlines() if ln.startswith("RESULT=")) == 1,
          hbk.get("RESULT", ""))
    hb_ok("mode_and_flags",
          hbk.get("MODE") == "native_hook_before_yield_generated_coroutine"
          and hbk.get("HOOK_BEFORE_YIELD_MODE") == "1"
          and hbk.get("HOOK_AFTER_YIELD_MODE") == "0"
          and "hook_before_yield=1" in out_hb and "hook_after_yield=0" in out_hb
          and "libuv_version=1.43.0" in out_hb, hbk.get("MODE", ""))
    hb_ok("submit_is_hook_no_libuv_read",
          one(hbv, "adapter_submit_read_returned").get("rc") == "0"
          and one(hbv, "adapter_submit_read_returned").get("source") == "HOOK"
          and one(hbv, "adapter_submit_read_returned").get("libuv_called") == "0"
          and hbk.get("SUBMIT_SOURCE") == "HOOK" and hbk.get("SUBMIT_RC") == "0"
          and hbk.get("LIBUV_RC") == "NOT_CALLED"
          and hbk.get("INJECTED_RC") == "NOT_INJECTED", "")
    hb_ok("no_real_read_callback_or_cleanup",
          hbk.get("READ_CALLBACK_COUNT") == "0" and hbk.get("READ_N") == "-1"
          and hbk.get("READ_HEX") == "" and hbk.get("READ_CLEANUP_COUNT") == "0"
          and "read_callback" not in hbv and "read_bytes_copied" not in hbv
          and "read_cleanup" not in hbv
          and hbk.get("GENERATED_CLEANUP_CALLS") == "0"
          and hbk.get("PUBLISH_REJECTED_CALLS") == "0", "")
    hb_ok("hook_payload_not_fixture_bytes",
          hbk.get("HOOK_PAYLOAD_HEX") == HOOK_PAYLOAD.hex()
          and HOOK_PAYLOAD.hex() != EXPECTED.hex()
          and hbk.get("COPIED_FIRST_BYTE") == str(HOOK_PAYLOAD[0])
          and hbk.get("OUTCOME_SOURCE") == "HOOK"
          and hbk.get("OUTCOME_TAG") == "1" and hbk.get("OUTCOME_COUNT") == "15"
          and hbk.get("OUTCOME_ERROR_RC") == "0", hbk.get("HOOK_PAYLOAD_HEX", ""))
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
    hb_seqs = {n: seq_of(hbv, n) for n in hb_chain}
    hb_ok("before_event_chain_once_strict_publish_before_confirm",
          all(len(hbv.get(n, [])) == 1 for n in hb_chain)
          and all(hb_seqs[n] >= 0 for n in hb_chain)
          and all(hb_seqs[hb_chain[i]] < hb_seqs[hb_chain[i + 1]] for i in range(len(hb_chain) - 1))
          and hb_seqs["suspend_read_returned"] < hb_seqs["hook_outcome_published"]
          < hb_seqs["yield_confirmed"] < hb_seqs["hook_yield_recheck"]
          < hb_seqs["resume_begin"],
          str({n: len(hbv.get(n, [])) for n in hb_chain if len(hbv.get(n, [])) != 1}))
    hb_pub = one(hbv, "hook_outcome_published")
    hb_ok("publish_snapshot_before_yield_no_resume_attempt",
          hb_pub.get("phase") == "before_yield" and hb_pub.get("source") == "HOOK"
          and hb_pub.get("libuv_called") == "0"
          and hb_pub.get("read_req_submitted") == "0"
          and hb_pub.get("yield_confirmed_at_publish") == "0"
          and hb_pub.get("resume_count_at_publish") == "0"
          and hb_pub.get("tag") == "1" and hb_pub.get("count") == "15"
          and hbk.get("HOOK_PHASE") == "before_yield"
          and hbk.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "0"
          and hbk.get("HOOK_PUBLISH_RESUME_COUNT") == "0"
          and hbk.get("HOOK_OUTCOME_SEQ") == str(hb_seqs["hook_outcome_published"]), str(hb_pub))
    hb_handle = one(hbv, "suspend_read_returned").get("handle_ptr", "")
    hb_ok("recheck_finds_published_outcome_no_lost_wakeup",
          one(hbv, "hook_yield_recheck").get("found") == "1"
          and one(hbv, "hook_yield_recheck").get("tag") == "1"
          and one(hbv, "hook_yield_recheck").get("resume_count") == "0"
          and one(hbv, "hook_yield_recheck").get("handle_ptr") == hb_handle
          and hbk.get("HOOK_RECHECK_FOUND") == "1"
          and hbk.get("HOOK_RECHECK_SEQ") == str(hb_seqs["hook_yield_recheck"]), "")
    hb_ok("exactly_one_resume_same_frame_generated_success",
          bool(hb_handle) and hb_handle not in ("(nil)", "0x0", "0")
          and one(hbv, "suspend_read_returned").get("done") == "0"
          and one(hbv, "resume_begin").get("handle_ptr") == hb_handle
          and one(hbv, "resume_end").get("handle_ptr") == hb_handle
          and one(hbv, "resume_end").get("done") == "1"
          and hbk.get("HANDLE_PTR") == hb_handle
          and hbk.get("RESUME_COUNT") == "1"
          and hbk.get("FRAME_DONE_BEFORE_RESUME") == "0"
          and hbk.get("FRAME_DONE_AFTER_RESUME") == "1"
          and one(hbv, "adapter_outcome_tag_call").get("value") == "1"
          and one(hbv, "adapter_outcome_count_call").get("value") == "15"
          and one(hbv, "adapter_copied_first_byte_call").get("value") == str(HOOK_PAYLOAD[0])
          and one(hbv, "adapter_store_result_valid").get("value") == "1"
          and hb_seqs["resume_begin"] < seq_of(hbv, "adapter_outcome_tag_call")
          and hbk.get("TAG_GETTER_CALLS") == "1"
          and hbk.get("COUNT_GETTER_CALLS") == "1"
          and hbk.get("FIRST_GETTER_CALLS") == "1"
          and hbk.get("STORE_VALID_COUNT") == "1"
          and hbk.get("RESULT_VALID_STORED") == "1", hb_handle)
    hb_ok("destroy_once_after_resume_no_timer_no_cancel_clean_loop",
          hbk.get("DESTROY_COUNT") == "1"
          and one(hbv, "destroy_begin").get("handle_ptr") == hb_handle
          and hb_seqs["resume_end"] < hb_seqs["buffer_reusable_after_completion"]
          < hb_seqs["destroy_begin"] < hb_seqs["destroy_end"]
          and hbk.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1"
          and hbk.get("HOOK_TIMER_CALLBACK_COUNT") == "0"
          and hbk.get("HOOK_TIMER_CLOSE_COUNT") == "0"
          and hbk.get("HOOK_TIMER_START_RC") == "NOT_USED"
          and hbk.get("CANCEL_RC") == "NOT_ATTEMPTED"
          and hbk.get("BLOCKER_SUBMIT_RC") == "NOT_USED"
          and hbk.get("OPEN_CLEANUP_COUNT") == "1"
          and hbk.get("CLOSE_CLEANUP_COUNT") == "1"
          and hbk.get("CLOSE_CALLBACK_COUNT") == "1"
          and hbk.get("ORDER_OK") == "1" and hbk.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and hbk.get("LOOP_CLOSE_RC") == "0", "")
    _m = re.search(r"HOST_START loop_owner_tid=(\d+)", out_hb)
    _owner = _m.group(1) if _m else ""
    hb_ok("all_key_events_on_loop_owner_tid",
          bool(_owner) and all(one(hbv, n).get("tid") == _owner for n in
              ("adapter_submit_read_returned", "suspend_read_returned",
               "hook_outcome_published", "yield_confirmed",
               "hook_yield_recheck", "resume_begin",
               "adapter_outcome_tag_call", "adapter_store_result_valid",
               "resume_end", "destroy_begin", "close_callback")),
          f"owner={_owner}")

    # ---- (h2) hook-after invocation (seed=63, regular file) ----
    ha_argv = [exe, fixture, str(HOOK_SEED), "--hook-outcome-after-yield"]
    rc_ha, out_ha, err_ha, to_ha = run_cmd(ha_argv, timeout=30)
    hav = parse_events(out_ha)
    hak = parse_kv(out_ha)
    def ha_ok(name, ok, detail=""): check("ha_" + name, ok, detail)
    ha_ok("host_exit_0", rc_ha == 0 and not to_ha, f"exit={rc_ha} timeout={to_ha}")
    ha_ok("result_after_yield_from_generated",
          hak.get("RESULT") == "OK_HOOK_AFTER_YIELD_FROM_GENERATED"
          and sum(1 for ln in out_ha.splitlines() if ln.startswith("RESULT=")) == 1,
          hak.get("RESULT", ""))
    ha_ok("mode_and_flags",
          hak.get("MODE") == "native_hook_after_yield_generated_coroutine"
          and hak.get("HOOK_BEFORE_YIELD_MODE") == "0"
          and hak.get("HOOK_AFTER_YIELD_MODE") == "1"
          and "hook_before_yield=0" in out_ha and "hook_after_yield=1" in out_ha
          and "libuv_version=1.43.0" in out_ha, hak.get("MODE", ""))
    ha_ok("submit_is_hook_no_libuv_read",
          one(hav, "adapter_submit_read_returned").get("rc") == "0"
          and one(hav, "adapter_submit_read_returned").get("source") == "HOOK"
          and one(hav, "adapter_submit_read_returned").get("libuv_called") == "0"
          and hak.get("SUBMIT_SOURCE") == "HOOK" and hak.get("SUBMIT_RC") == "0"
          and hak.get("LIBUV_RC") == "NOT_CALLED"
          and hak.get("INJECTED_RC") == "NOT_INJECTED", "")
    ha_ok("no_real_read_callback_or_cleanup",
          hak.get("READ_CALLBACK_COUNT") == "0" and hak.get("READ_N") == "-1"
          and hak.get("READ_HEX") == "" and hak.get("READ_CLEANUP_COUNT") == "0"
          and "read_callback" not in hav and "read_bytes_copied" not in hav
          and "read_cleanup" not in hav
          and hak.get("GENERATED_CLEANUP_CALLS") == "0"
          and hak.get("PUBLISH_REJECTED_CALLS") == "0", "")
    ha_ok("hook_payload_not_fixture_bytes",
          hak.get("HOOK_PAYLOAD_HEX") == HOOK_PAYLOAD.hex()
          and hak.get("COPIED_FIRST_BYTE") == str(HOOK_PAYLOAD[0])
          and hak.get("OUTCOME_SOURCE") == "HOOK"
          and hak.get("OUTCOME_TAG") == "1" and hak.get("OUTCOME_COUNT") == "15"
          and hak.get("OUTCOME_ERROR_RC") == "0", hak.get("HOOK_PAYLOAD_HEX", ""))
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
    ha_seqs = {n: seq_of(hav, n) for n in ha_chain}
    ha_ok("after_event_chain_once_strict_confirm_before_publish",
          all(len(hav.get(n, [])) == 1 for n in ha_chain)
          and all(ha_seqs[n] >= 0 for n in ha_chain)
          and all(ha_seqs[ha_chain[i]] < ha_seqs[ha_chain[i + 1]] for i in range(len(ha_chain) - 2))
          and ha_seqs["yield_confirmed"] < ha_seqs["hook_timer_started"]
          < ha_seqs["hook_timer_callback"] < ha_seqs["hook_outcome_published"]
          < ha_seqs["resume_begin"]
          and len(hav.get("hook_timer_closed", [])) == 1
          and seq_of(hav, "hook_timer_closed") > ha_seqs["hook_timer_close_requested"]
          and "hook_yield_recheck" not in hav,
          str({n: len(hav.get(n, [])) for n in ha_chain if len(hav.get(n, [])) != 1}))
    ha_pub = one(hav, "hook_outcome_published")
    ha_ok("publish_snapshot_after_yield_no_resume_at_publish",
          ha_pub.get("phase") == "after_yield" and ha_pub.get("source") == "HOOK"
          and ha_pub.get("libuv_called") == "0"
          and ha_pub.get("read_req_submitted") == "0"
          and ha_pub.get("yield_confirmed_at_publish") == "1"
          and ha_pub.get("resume_count_at_publish") == "0"
          and ha_pub.get("tag") == "1" and ha_pub.get("count") == "15"
          and hak.get("HOOK_PHASE") == "after_yield"
          and hak.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "1"
          and hak.get("HOOK_PUBLISH_RESUME_COUNT") == "0"
          and hak.get("HOOK_OUTCOME_SEQ") == str(ha_seqs["hook_outcome_published"]), str(ha_pub))
    ha_handle = one(hav, "suspend_read_returned").get("handle_ptr", "")
    ha_ok("frame_held_suspended_until_timer_callback",
          one(hav, "hook_timer_started").get("rc") == "0"
          and one(hav, "hook_timer_started").get("resume_count") == "0"
          and one(hav, "hook_timer_started").get("handle_ptr") == ha_handle
          and one(hav, "hook_timer_callback").get("count") == "1"
          and one(hav, "hook_timer_callback").get("yield_confirmed") == "1"
          and one(hav, "hook_timer_callback").get("resume_count") == "0"
          and one(hav, "hook_timer_callback").get("handle_ptr") == ha_handle
          and hak.get("HOOK_TIMER_START_RC") == "0"
          and hak.get("HOOK_TIMER_CALLBACK_COUNT") == "1"
          and hak.get("HOOK_TIMER_CLOSE_COUNT") == "1"
          and hak.get("HOOK_RECHECK_FOUND") == "0"
          and hak.get("HOOK_RECHECK_SEQ") == "-1", "")
    ha_ok("exactly_one_resume_same_frame_generated_success",
          bool(ha_handle) and ha_handle not in ("(nil)", "0x0", "0")
          and one(hav, "suspend_read_returned").get("done") == "0"
          and one(hav, "resume_begin").get("handle_ptr") == ha_handle
          and one(hav, "resume_end").get("handle_ptr") == ha_handle
          and one(hav, "resume_end").get("done") == "1"
          and hak.get("HANDLE_PTR") == ha_handle
          and hak.get("RESUME_COUNT") == "1"
          and hak.get("FRAME_DONE_BEFORE_RESUME") == "0"
          and hak.get("FRAME_DONE_AFTER_RESUME") == "1"
          and one(hav, "adapter_outcome_tag_call").get("value") == "1"
          and one(hav, "adapter_outcome_count_call").get("value") == "15"
          and one(hav, "adapter_copied_first_byte_call").get("value") == str(HOOK_PAYLOAD[0])
          and one(hav, "adapter_store_result_valid").get("value") == "1"
          and hak.get("TAG_GETTER_CALLS") == "1"
          and hak.get("COUNT_GETTER_CALLS") == "1"
          and hak.get("FIRST_GETTER_CALLS") == "1"
          and hak.get("STORE_VALID_COUNT") == "1"
          and hak.get("RESULT_VALID_STORED") == "1", ha_handle)
    ha_ok("destroy_once_after_resume_no_cancel_clean_loop",
          hak.get("DESTROY_COUNT") == "1"
          and one(hav, "destroy_begin").get("handle_ptr") == ha_handle
          and ha_seqs["resume_end"] < ha_seqs["buffer_reusable_after_completion"]
          < ha_seqs["destroy_begin"] < ha_seqs["destroy_end"]
          < ha_seqs["hook_timer_close_requested"]
          and hak.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1"
          and hak.get("CANCEL_RC") == "NOT_ATTEMPTED"
          and hak.get("BLOCKER_SUBMIT_RC") == "NOT_USED"
          and hak.get("OPEN_CLEANUP_COUNT") == "1"
          and hak.get("CLOSE_CLEANUP_COUNT") == "1"
          and hak.get("CLOSE_CALLBACK_COUNT") == "1"
          and hak.get("ORDER_OK") == "1" and hak.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and hak.get("LOOP_CLOSE_RC") == "0", "")
    _m2 = re.search(r"HOST_START loop_owner_tid=(\d+)", out_ha)
    _owner2 = _m2.group(1) if _m2 else ""
    ha_ok("all_key_events_on_loop_owner_tid",
          bool(_owner2) and all(one(hav, n).get("tid") == _owner2 for n in
              ("adapter_submit_read_returned", "suspend_read_returned",
               "yield_confirmed", "hook_timer_started",
               "hook_timer_callback", "hook_outcome_published",
               "resume_begin", "adapter_outcome_tag_call",
               "adapter_store_result_valid", "resume_end",
               "destroy_begin", "hook_timer_close_requested",
               "hook_timer_closed", "close_callback")),
          f"owner={_owner2}")
    check("hook_orderings_distinguished_by_seq",
          hb_seqs["hook_outcome_published"] < hb_seqs["yield_confirmed"]
          and ha_seqs["yield_confirmed"] < ha_seqs["hook_outcome_published"]
          and hbk.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "0"
          and hak.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "1", "")

    # ---- (b) success control invocation (same binary, regular file) ----
    suc_argv = [exe, fixture, str(SEED)]
    rc_suc, out_suc, err_suc, to_suc = run_cmd(suc_argv, timeout=30)
    sev = parse_events(out_suc)
    skv = parse_kv(out_suc)
    def sc_ok(name, ok, detail=""): check("suc_" + name, ok, detail)
    sc_ok("host_exit_0", rc_suc == 0 and not to_suc, f"exit={rc_suc} timeout={to_suc}")
    sc_ok("result_ok", skv.get("RESULT") == "OK", skv.get("RESULT", ""))
    sc_ok("submit_is_real_libuv_rc0",
          one(sev, "adapter_submit_read_returned").get("rc") == "0"
          and one(sev, "adapter_submit_read_returned").get("source") == "LIBUV"
          and skv.get("SUBMIT_SOURCE") == "LIBUV" and skv.get("LIBUV_RC") == "0"
          and skv.get("INJECTED_RC") == "NOT_INJECTED", "")
    sc_ok("yield_then_single_resume_same_frame",
          one(sev, "suspend_read_returned").get("done") == "0"
          and skv.get("FRAME_DONE_BEFORE_RESUME") == "0"
          and skv.get("FRAME_DONE_AFTER_RESUME") == "1"
          and skv.get("READ_CALLBACK_COUNT") == "1" and skv.get("RESUME_COUNT") == "1"
          and skv.get("DESTROY_COUNT") == "1"
          and skv.get("READ_HEX") == EXPECTED.hex()
          and skv.get("RESULT_VALID_STORED") == "1"
          and skv.get("OUTCOME_TAG") == "1" and skv.get("OUTCOME_ERROR_RC") == "0"
          and skv.get("TAG_GETTER_CALLS") == "1" and skv.get("COUNT_GETTER_CALLS") == "1"
          and skv.get("FIRST_GETTER_CALLS") == "1"
          and skv.get("GENERATED_CLEANUP_CALLS") == "0"
          and skv.get("PUBLISH_REJECTED_CALLS") == "0", "")
    sc_ok("no_cancel_in_success_mode",
          skv.get("CANCEL_RC") == "NOT_ATTEMPTED" and skv.get("CANCEL_ACCEPTED") == "0"
          and skv.get("CANCEL_ATTEMPTED") == "0" and skv.get("CANCEL_DETECTED") == "0"
          and skv.get("BLOCKER_SUBMIT_RC") == "NOT_USED", "")
    sc_ok("order_and_loop_clean",
          skv.get("ORDER_OK") == "1" and skv.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and skv.get("LOOP_CLOSE_RC") == "0", "")

    # ---- (c) reject control invocation (same binary, injected submit) ----
    rej_argv = [exe, fixture, str(SEED), "--inject-read-submit-failure"]
    rc_rej, out_rej, err_rej, to_rej = run_cmd(rej_argv, timeout=30)
    rev = parse_events(out_rej)
    rkv = parse_kv(out_rej)
    def rc_ok(name, ok, detail=""): check("rej_" + name, ok, detail)
    rc_ok("host_exit_1_expected_negative", rc_rej == 1 and not to_rej, f"exit={rc_rej} timeout={to_rej}")
    rc_ok("result_rejected_from_generated", rkv.get("RESULT", "").startswith("FAIL_SUBMIT_REJECTED_FROM_GENERATED"), rkv.get("RESULT", ""))
    rc_ok("injected_status_precise_not_libuv",
          one(rev, "adapter_submit_read_returned").get("rc") == "-22"
          and one(rev, "adapter_submit_read_returned").get("source") == "INJECTED"
          and one(rev, "adapter_submit_read_returned").get("libuv_called") == "0"
          and rkv.get("SUBMIT_SOURCE") == "INJECTED" and rkv.get("SUBMIT_RC") == "-22"
          and rkv.get("INJECTED_RC") == "-22" and rkv.get("LIBUV_RC") == "NOT_CALLED", "")
    rej_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "adapter_submit_read_returned",
                 "adapter_cleanup_request_once_from_generated", "read_cleanup",
                 "adapter_publish_submit_rejected_from_generated",
                 "adapter_store_result_valid", "suspend_read_returned",
                 "terminal_submit_rejected_detected", "destroy_begin",
                 "destroy_end", "buffer_reusable_after_completion",
                 "close_submit_returned", "close_callback", "close_cleanup"]
    rseqs = {n: seq_of(rev, n) for n in rej_chain}
    rc_ok("rej_events_present_once_strict",
          all(len(rev.get(n, [])) == 1 for n in rej_chain)
          and all(rseqs[n] >= 0 for n in rej_chain)
          and all(rseqs[rej_chain[i]] < rseqs[rej_chain[i + 1]] for i in range(len(rej_chain) - 1)), str(rseqs))
    rc_ok("generated_branch_inside_ramp_no_callback_no_resume",
          rseqs["adapter_submit_read_returned"] < rseqs["adapter_cleanup_request_once_from_generated"]
          < rseqs["read_cleanup"] < rseqs["adapter_publish_submit_rejected_from_generated"]
          < rseqs["adapter_store_result_valid"] < rseqs["suspend_read_returned"]
          and one(rev, "suspend_read_returned").get("done") == "1"
          and rkv.get("READ_CALLBACK_COUNT") == "0" and rkv.get("RESUME_COUNT") == "0"
          and rkv.get("TAG_GETTER_CALLS") == "0"
          and rkv.get("GENERATED_CLEANUP_CALLS") == "1" and rkv.get("DESTROY_COUNT") == "1"
          and rkv.get("ORDER_OK") == "1" and rkv.get("LOOP_CLOSE_RC") == "0", "")
    rc_ok("no_cancel_in_reject_mode",
          rkv.get("CANCEL_RC") == "NOT_ATTEMPTED" and rkv.get("CANCEL_ATTEMPTED") == "0"
          and rkv.get("CANCEL_DETECTED") == "0", "")

    # ---- (d) async-error control invocation (same binary, directory) ----
    asy_argv = [exe, inputdir, str(SEED), "--async-read-error"]
    rc_asy, out_asy, err_asy, to_asy = run_cmd(asy_argv, timeout=30)
    aev = parse_events(out_asy)
    akv = parse_kv(out_asy)
    def ac_ok(name, ok, detail=""): check("asy_" + name, ok, detail)
    ac_ok("host_exit_1_expected_negative", rc_asy == 1 and not to_asy, f"exit={rc_asy} timeout={to_asy}")
    ac_ok("result_async_from_generated",
          akv.get("RESULT", "").startswith("FAIL_ASYNC_READ_ERROR_FROM_GENERATED")
          and sum(1 for ln in out_asy.splitlines() if ln.startswith("RESULT=")) == 1,
          akv.get("RESULT", ""))
    ac_ok("submit_accepted_real_libuv_rc0_no_cancel",
          one(aev, "adapter_submit_read_returned").get("rc") == "0"
          and one(aev, "adapter_submit_read_returned").get("source") == "LIBUV"
          and akv.get("SUBMIT_SOURCE") == "LIBUV" and akv.get("LIBUV_RC") == "0"
          and akv.get("CANCEL_RC") == "NOT_ATTEMPTED"
          and akv.get("CANCEL_DETECTED") == "0", "")
    ac_ok("yield_then_callback_eisdir_same_request_one_resume",
          seq_of(aev, "yield_confirmed") < seq_of(aev, "read_callback")
          and one(aev, "read_callback").get("result") == str(EISDIR_RC)
          and one(aev, "read_callback").get("req_ptr") == one(aev, "adapter_submit_read_returned").get("req_ptr")
          and akv.get("OUTCOME_ERROR_RC") == str(EISDIR_RC)
          and akv.get("ASYNC_ERROR_NAME") == "EISDIR"
          and akv.get("RESUME_COUNT") == "1" and akv.get("DESTROY_COUNT") == "1"
          and one(aev, "adapter_outcome_tag_call").get("value") == "2"
          and akv.get("RESULT_VALID_STORED") == "0"
          and akv.get("COPIED_COUNT") == "0" and akv.get("ORDER_OK") == "1"
          and akv.get("LOOP_CLOSE_RC") == "0", "")

    # pinned-kit inspections of the linked executable
    nm_defined = os.path.join(KIT_BIN, "llvm-nm")
    rc_nm, out_nm, err_nm, to_nm = run_cmd([nm_defined, "-g", "--defined-only", exe],
                                           env_extra={"LD_LIBRARY_PATH": LD}, timeout=60)
    check("exe_inspection_nm_exit_0", rc_nm == 0 and not to_nm, f"exit={rc_nm}")
    for sym in ("suspend_read", "adapter_coro_done", "adapter_resume_or_destroy",
                "adapter_submit_read"):
        check(f"exe_defines_{sym}", re.search(rf"\bT {re.escape(sym)}\b", out_nm) is not None, "")
    rc_nm2, out_nm2, err_nm2, _ = run_cmd([nm_defined, "-u", exe],
                                          env_extra={"LD_LIBRARY_PATH": LD}, timeout=60)
    check("exe_undefined_uv_fs_read_resolved_at_link",
          rc_nm2 == 0 and "uv_fs_read" in out_nm2, f"exit={rc_nm2}")
    check("exe_undefined_uv_cancel_and_queue_work",
          "uv_cancel" in out_nm2 and "uv_queue_work" in out_nm2, "")

    inputs_after = {p: sha(p) for p in inputs}
    check("inputs_unchanged_after_run", inputs_after == inputs, "")
    check("environment_exits", rc_gpp == 0 and rc_uname == 0 and rc_head == 0
          and rc_branch == 0 and rc_top == 0 and rc_lc == 0,
          f"gpp={rc_gpp} uname={rc_uname} head={rc_head} branch={rc_branch} top={rc_top} llvmconfig={rc_lc}")
    check("worktree_and_head_binding",
          out_top.strip() == WT and out_head.strip() == EXPECTED_HEAD
          and out_branch.strip() == "experiment/104-105-native-async", "")

    passed = sum(1 for _, ok, _ in checks if ok)
    failed = len(checks) - passed
    result = "PASS" if failed == 0 else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP15, "logs", f"run-step15-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 15 run {run_id}: accepted object + successor adapter/host; hook outcome BEFORE and AFTER yield confirmation inside generated coroutine + same-binary real success, injected-reject, async-error and cancel controls\n")
        fh.write(f"run_id=step15-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"worktree={WT} (git rev-parse --show-toplevel exit {rc_top}: {out_top.strip()})\n")
        fh.write(f"head={out_head.strip()} (exit {rc_head}) branch={out_branch.strip()} (exit {rc_branch})\n")
        fh.write(f"gpp_version={gpp_first!r} (exit {rc_gpp})\nuname_m={out_uname.strip()!r} (exit {rc_uname})\n")
        fh.write(f"llvm_config_version={out_lc.strip()!r} (exit {rc_lc}) llvm_bin={KIT_BIN} LD_LIBRARY_PATH={LD}\n")
        fh.write("input_sha256:\n")
        for p, d in inputs.items():
            fh.write(f"  {p} sha256={d}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={sha(fixture)} hex={EXPECTED.hex()} seed={SEED} expected_byte={EXPECTED[0]}\n")
        fh.write(f"inputdir={inputdir} is_directory={os.path.isdir(inputdir)} eisdir_rc={EISDIR_RC} ecanceled_rc={ECANCELED_RC}\n")
        fh.write(f"hook_payload={HOOK_PAYLOAD!r} len={len(HOOK_PAYLOAD)} hex={HOOK_PAYLOAD.hex()} hook_seed={HOOK_SEED} hook_first_byte={HOOK_PAYLOAD[0]} (distinct from fixture first byte {EXPECTED[0]})\n")
        fh.write(f"BUILD argv={build_argv!r} exit={rc_build} timeout={to_build}\nstdout:\n{out_build or '(empty)'}\nstderr:\n{err_build or '(empty)'}\n")
        fh.write(f"exe={exe} size={exe_size} sha256={exe_sha}\n")
        fh.write(f"HOST_HOOK_BEFORE argv={hb_argv!r} exit={rc_hb} timeout={to_hb} kind=hook-outcome-before-yield-confirmation-no-libuv-read\nstdout:\n{out_hb or '(empty)'}\nstderr:\n{err_hb or '(empty)'}\n")
        fh.write(f"HOST_HOOK_AFTER argv={ha_argv!r} exit={rc_ha} timeout={to_ha} kind=hook-outcome-after-yield-confirmation-no-libuv-read\nstdout:\n{out_ha or '(empty)'}\nstderr:\n{err_ha or '(empty)'}\n")
        fh.write(f"HOST_CANCEL argv={can_argv!r} env={{'UV_THREADPOOL_SIZE': '1'}} exit={rc_can} timeout={to_can} kind=expected-negative-real-cancel-after-yield\nstdout:\n{out_can or '(empty)'}\nstderr:\n{err_can or '(empty)'}\n")
        fh.write(f"HOST_SUCCESS argv={suc_argv!r} exit={rc_suc} timeout={to_suc} kind=success-control-same-binary\nstdout:\n{out_suc or '(empty)'}\nstderr:\n{err_suc or '(empty)'}\n")
        fh.write(f"HOST_REJECT argv={rej_argv!r} exit={rc_rej} timeout={to_rej} kind=expected-negative-injected-reject-control\nstdout:\n{out_rej or '(empty)'}\nstderr:\n{err_rej or '(empty)'}\n")
        fh.write(f"HOST_ASYNC argv={asy_argv!r} exit={rc_asy} timeout={to_asy} kind=expected-negative-real-async-error-control\nstdout:\n{out_asy or '(empty)'}\nstderr:\n{err_asy or '(empty)'}\n")
        fh.write(f"INSPECT llvm-nm -g --defined-only exit={rc_nm} timeout={to_nm}\nstdout:\n{out_nm or '(empty)'}\nstderr:\n{err_nm or '(empty)'}\n")
        fh.write(f"INSPECT llvm-nm -u exit={rc_nm2}\nstdout:\n{out_nm2 or '(empty)'}\nstderr:\n{err_nm2 or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={failed}\n")
        fh.write(f"RESULT={result}\n")
    print(f"run-{run_id}: exit build={rc_build} hook_before={rc_hb} hook_after={rc_ha} cancel={rc_can} success={rc_suc} reject={rc_rej} async={rc_asy} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
