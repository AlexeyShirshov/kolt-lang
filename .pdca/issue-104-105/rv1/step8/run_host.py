#!/usr/bin/env python3
"""Build+run the isolated libuv Step 8 host in FIVE scenarios, separately logged.

Scenarios (each with its own fresh build, run record and log file):
  - success: host <fixture>                       (preserved Step 2/3 path)
  - reject:  host <fixture> --inject-read-submit-failure
             (immediate submission rejection; expected-negative host exit 1;
             preserved Step 3 path)
  - async:   host <fixture-dir> --async-read-error
             (real libuv async read error: a DIRECTORY is passed, open
             succeeds, uv_fs_read submission is accepted rc=0, and the
             error is delivered via the read callback req->result<0,
             UV_EISDIR; expected-negative host exit 1; preserved Step 4 path)
  - cancel:  UV_THREADPOOL_SIZE=1 host <fixture> --cancel-accepted-read
             (real cancellation of an already accepted uv_fs_read: the host
             occupies the sole threadpool thread with a blocker work item,
             submits the read (accepted rc=0, queued-not-started), then
             uv_cancel(rc=0) on the same request; the terminal callback
             arrives with UV_ECANCELED; request/buffer stay valid until
             that callback, buffer reuse only after completion+cleanup;
             expected-negative host exit 1; preserved Step 5 path)
  - late:    host <fixture> --late-cancel-read
             (real late cancellation attempt on an accepted uv_fs_read:
             the host submits the read (accepted rc=0), waits a managed
             100 ms delay still inside the open callback (before any read
             callback can be delivered), then uv_cancel on the same
             request is REFUSED by libuv with UV_EBUSY; exactly one real
             callback then delivers the original read's success (expected
             bytes); the refusal is not a second outcome; request/buffer
             stay valid until that callback, buffer reuse only after
             completion+cleanup; host exit 0 = the read's own outcome;
             no worker completion instant is inferred)

Each log (logs/run-<run-id>-success.log / -reject.log / -async.log / -cancel.log / -late.log) is source-bound:
source sha256, argv, worktree, UTC windows, exits, versions, counts,
full stdout/stderr, and a SOURCE-LINKED OBSERVATIONS section generated
from the actual host.cpp lines (ownership sites, last buffer use,
exactly-once cleanup sites, injection branch, input bounds) so the
ownership/bounds evidence travels with the run receipt.

Runner exits 0 only if every check in all five scenarios passes and at
least one check ran per scenario. Failed/timed-out runs are recorded
in their separate log, never hidden or merged into another scenario.
"""
import argparse
import datetime
import errno as errno_mod
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import types

EXPECTED = b"libuv-host-step2-ok\n"  # same known fixture as accepted Step 2
INJECT_FLAG = "--inject-read-submit-failure"
ASYNC_FLAG = "--async-read-error"
CANCEL_FLAG = "--cancel-accepted-read"
LATE_FLAG = "--late-cancel-read"
SCENARIOS = ("success", "reject", "async", "cancel", "late")


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_cmd(argv, cwd, env=None):
    started = utc_now()
    full_env = None
    if env is not None:
        full_env = dict(os.environ)
        full_env.update(env)
    try:
        proc = subprocess.run(argv, cwd=str(cwd), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, timeout=60,
                              env=full_env)
        return proc.returncode, proc.stdout, started, utc_now(), False
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return None, out, started, utc_now(), True


def source_observations(src_path, src_sha256):
    """Line-bound ownership/bounds anchors read from the actual source."""
    lines = open(src_path).read().splitlines()

    def last_with(sub):
        hits = [i for i, ln in enumerate(lines, 1) if sub in ln]
        return hits

    def nth_with(sub, n):
        hits = last_with(sub)
        return hits[n - 1] if len(hits) >= n else -1

    anchors = [
        ("op_owns_request_storage", "uv_fs_t open_req{};", nth_with("uv_fs_t open_req{};", 1)),
        ("buffer_storage_64_bytes", "static constexpr std::size_t kBufSize = 64;", nth_with("kBufSize = 64;", 1)),
        ("buf_view_init_before_submit", "uv_buf_init(op->buffer", nth_with("uv_buf_init(op->buffer", 1)),
        ("success_last_buffer_byte_read", "op->read_bytes.assign(op->buffer", nth_with("op->read_bytes.assign(op->buffer", 1)),
        ("read_cleanup_call_success_path", "cleanup_read_req_once(op);", nth_with("cleanup_read_req_once(op);", 1)),
        ("read_cleanup_call_reject_path", "cleanup_read_req_once(op);", nth_with("cleanup_read_req_once(op);", 2)),
        ("injection_branch_no_libuv_call", "if (op->inject_read_submit_failure) {", nth_with("if (op->inject_read_submit_failure) {", 1)),
        ("injected_immediate_return", "return op->injected_rc;", nth_with("return op->injected_rc;", 1)),
        ("real_libuv_read_call", "uv_fs_read(op->loop", nth_with("uv_fs_read(op->loop", 1)),
        ("close_submit_after_reject_cleanup", "submit_close(op);", nth_with("submit_close(op);", 2)),
        ("argv_path_bound_le_4096", "std::strlen(argv[1]) > 4096", nth_with("std::strlen(argv[1]) > 4096", 1)),
        ("open_readonly", "O_RDONLY", nth_with("uv_fs_open(&loop", 1)),
        ("op_deleted_after_loop_close", "delete op;", nth_with("delete op;", 2)),
        ("async_mode_field", "bool async_read_error = false;", nth_with("bool async_read_error = false;", 1)),
        ("async_real_libuv_call_marker", "ASYNC_READ_SUBMIT op_id=1 real_libuv_call=1", nth_with("ASYNC_READ_SUBMIT op_id=1 real_libuv_call=1", 1)),
        ("callback_error_from_req_result", "op->callback_error = req->result < 0;", nth_with("op->callback_error = req->result < 0;", 1)),
        ("callback_error_result_print", "READ_CALLBACK_ERROR_RESULT=%lld", nth_with("READ_CALLBACK_ERROR_RESULT=%lld", 1)),
        ("async_terminal_result", "RESULT=FAIL_ASYNC_READ_ERROR", nth_with("RESULT=FAIL_ASYNC_READ_ERROR failure=", 1)),
        ("async_expected_negative_branch", "} else if (op->async_read_error) {", nth_with("} else if (op->async_read_error) {", 1)),
        ("cancel_mode_field", "bool cancel_accepted_read = false;", nth_with("bool cancel_accepted_read = false;", 1)),
        ("blocker_work_wait", "blocker_cv.wait(lock", nth_with("blocker_cv.wait(lock", 1)),
        ("blocker_queue_work_call", "uv_queue_work(op->loop, &op->blocker_req", nth_with("uv_queue_work(op->loop, &op->blocker_req", 1)),
        ("blocker_started_observed_wait", "return op->blocker_started;", nth_with("return op->blocker_started;", 1)),
        ("real_uv_cancel_call", "uv_cancel(reinterpret_cast<uv_req_t*>", nth_with("uv_cancel(reinterpret_cast<uv_req_t*>", 2)),
        ("cancel_rc_recorded", "op->cancel_rc = crc;", nth_with("op->cancel_rc = crc;", 2)),
        ("cancelled_callback_result_check", "req->result == UV_ECANCELED", nth_with("req->result == UV_ECANCELED", 1)),
        ("buffer_reuse_memset_after_cleanup", "std::memset(op->buffer", nth_with("std::memset(op->buffer", 1)),
        ("buffer_reusable_event", "buffer_reusable_after_completion", nth_with("buffer_reusable_after_completion", 2)),
        ("threadpool_env_forced_1", "setenv(\"UV_THREADPOOL_SIZE\", \"1\", 1)", nth_with("setenv(\"UV_THREADPOOL_SIZE\"", 1)),
        ("cancel_terminal_result", "RESULT=FAIL_READ_CANCELLED", nth_with("RESULT=FAIL_READ_CANCELLED failure=", 1)),
        ("cancel_expected_negative_branch", "} else if (op->cancel_accepted_read) {", nth_with("} else if (op->cancel_accepted_read) {", 2)),
        ("late_mode_field", "bool late_cancel_read = false;", nth_with("bool late_cancel_read = false;", 1)),
        ("late_delay_const_100ms", "kLateCancelDelayUs = 100000", nth_with("kLateCancelDelayUs = 100000", 1)),
        ("late_delay_begin_event", "name=late_cancel_delay_begin", nth_with("name=late_cancel_delay_begin", 1)),
        ("late_delay_usleep_call", "::usleep(Op::kLateCancelDelayUs)", nth_with("::usleep(Op::kLateCancelDelayUs)", 1)),
        ("late_real_libuv_call_marker", "LATE_CANCEL_READ_SUBMIT op_id=1 real_libuv_call=1", nth_with("LATE_CANCEL_READ_SUBMIT op_id=1 real_libuv_call=1", 1)),
        ("late_uv_cancel_call", "uv_cancel(reinterpret_cast<uv_req_t*>", nth_with("uv_cancel(reinterpret_cast<uv_req_t*>", 1)),
        ("late_cancel_rc_recorded", "op->cancel_rc = crc;", nth_with("op->cancel_rc = crc;", 1)),
        ("late_expected_refusal_check", "op->cancel_rc == UV_EBUSY", nth_with("op->cancel_rc == UV_EBUSY", 1)),
        ("late_delay_summary_print", "LATE_CANCEL_DELAY_US=%u", nth_with("LATE_CANCEL_DELAY_US=%u", 1)),
    ]
    out = []
    out.append(f"# source={src_path} sha256={src_sha256}")
    out.append("# ownership (reported behaviour on the tested scenarios, not a static proof):")
    out.append("#   heap Op owns open/read/close uv_fs_t storage, the file handle and the")
    out.append("#   64-byte buffer; Op::buf is a view into that buffer. Op is deleted by")
    out.append("#   main only after uv_run drained and uv_loop_close ran (anchor below).")
    out.append("# defensive bounds in this candidate: exactly one nonempty path arg")
    out.append("#   (<=4096 chars, O_RDONLY) plus at most one exact mode flag")
    out.append("#   (--inject-read-submit-failure XOR --async-read-error XOR")
    out.append("#   --cancel-accepted-read XOR --late-cancel-read); one")
    out.append("#   64-byte buffer at offset 0; runner subprocess timeout 60s per command;")
    out.append("#   async trigger bound: the path argument names a runner-created")
    out.append("#   directory in async mode (open succeeds; pread fails EISDIR in")
    out.append("#   libuv's worker and is delivered via the read callback).")
    out.append("#   cancel trigger bound: UV_THREADPOOL_SIZE=1 (runner env and")
    out.append("#   host setenv before first pool use); host submits a blocking")
    out.append("#   uv_queue_work blocker, observes it started, then submits the")
    out.append("#   read (queued-not-started) and uv_cancel()s that same request;")
    out.append("#   buffer reuse (memset) only after the terminal callback and")
    out.append("#   exactly-once cleanup (buffer_reusable_after_completion).")
    out.append("#   late-cancel trigger bound: host submits the real read (rc=0),")
    out.append("#   waits a managed 100 ms delay still inside the open callback")
    out.append("#   on the loop-owner thread (before any read callback can be")
    out.append("#   delivered), then uv_cancel()s that same request and libuv")
    out.append("#   refuses it (UV_EBUSY, recorded real rc); exactly one real")
    out.append("#   callback then delivers the original read's success; buffer")
    out.append("#   reuse (memset) only after that callback and exactly-once")
    out.append("#   cleanup. The delay asserts no worker completion instant.")
    out.append("#   host emits only fixed-format lines (read hex is at most the 64-byte")
    out.append("#   buffer). The runner captures combined stdout/stderr without a byte")
    out.append("#   cap; with this fixed-format host that capture stays small, and a")
    out.append("#   timeout is recorded as a failed run, not hidden.")
    all_found = True
    for label, needle, lineno in anchors:
        if lineno > 0:
            text = lines[lineno - 1].strip()[:160]
            out.append(f"SOURCE_OBS {label}={src_path}:{lineno} needle={needle!r} text={text!r}")
        else:
            all_found = False
            out.append(f"SOURCE_OBS_MISSING {label} needle={needle!r}")
    return out, all_found


def parse_host(out):
    kv, events = {}, {}
    for line in out.splitlines():
        m = re.match(r"^EVENT seq=(\d+) name=(\S+)", line)
        if m:
            events[m.group(2)] = int(m.group(1))
        if "=" in line and not line.startswith("EVENT"):
            k, _, v = line.partition("=")
            kv.setdefault(k.strip(), v.strip())
    return kv, events


def scenario(name, run_id, ctx):
    step4, worktree, src, binary, fixture = ctx["step4"], ctx["worktree"], ctx["src"], ctx["binary"], ctx["fixture"]
    async_fixture = ctx["async_fixture"]
    records, checks = [], []

    def check(cname, ok, detail=""):
        checks.append({"name": cname, "ok": bool(ok), "detail": detail})

    if os.path.exists(binary):
        os.remove(binary)
    build_argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
                  src, "-o", binary, "-luv"]
    bexit, bout, bstart, bfinish, btimeout = run_cmd(build_argv, worktree)
    records.append({"id": f"{run_id}-{name}-build", "argv": build_argv, "cwd": worktree,
                    "started_utc": bstart, "finished_utc": bfinish, "exit": bexit,
                    "timeout": btimeout, "stdout": bout})
    check("build_exit_0", bexit == 0, f"exit={bexit} timeout={btimeout}")
    check("binary_exists", os.path.isfile(binary) and os.access(binary, os.X_OK))

    hexit, hout, rstart, rfinish, rtimeout = None, "", None, None, False
    run_env = {"UV_THREADPOOL_SIZE": "1"} if name == "cancel" else None
    if bexit == 0:
        if name == "reject":
            run_argv = [binary, fixture, INJECT_FLAG]
        elif name == "async":
            run_argv = [binary, async_fixture, ASYNC_FLAG]
        elif name == "cancel":
            run_argv = [binary, fixture, CANCEL_FLAG]
        elif name == "late":
            run_argv = [binary, fixture, LATE_FLAG]
        else:
            run_argv = [binary, fixture]
        hexit, hout, rstart, rfinish, rtimeout = run_cmd(run_argv, worktree, env=run_env)
        records.append({"id": f"{run_id}-{name}", "argv": run_argv, "cwd": worktree,
                        "env": run_env,
                        "started_utc": rstart, "finished_utc": rfinish, "exit": hexit,
                        "timeout": rtimeout, "stdout": hout})
    check("host_no_timeout", not rtimeout, f"timeout={rtimeout}")

    kv, events = parse_host(hout)
    obs_lines, anchors_ok = source_observations(src, ctx["src_sha256"])
    check("source_anchors_present", anchors_ok, "all ownership/bounds anchors found in source")

    if name == "success":
        check("host_exit_0", hexit == 0, f"exit={hexit}")
        check("mode_success", kv.get("MODE") == "success", f"MODE={kv.get('MODE')}")
        check("submit_source_libuv", kv.get("READ_SUBMIT_SOURCE") == "LIBUV" and
              kv.get("LIBUV_RC") == "0" and kv.get("INJECTED_RC") == "NOT_INJECTED" and
              kv.get("READ_SUBMIT_RC") == "0",
              f"source={kv.get('READ_SUBMIT_SOURCE')} libuv_rc={kv.get('LIBUV_RC')} injected={kv.get('INJECTED_RC')}")
        try:
            read_bytes = bytes.fromhex(kv.get("READ_HEX", ""))
        except ValueError:
            read_bytes = b""
        check("host1_read_len", kv.get("READ_LEN") == str(len(EXPECTED)),
              f"READ_LEN={kv.get('READ_LEN')} expected={len(EXPECTED)}")
        check("host1_bytes_equal_expected", read_bytes == EXPECTED,
              f"read_sha256={hashlib.sha256(read_bytes).hexdigest()}")
        check("host1_fixture_sha256_recorded",
              ctx["expected_sha256"] == hashlib.sha256(open(fixture, "rb").read()).hexdigest(),
              ctx["expected_sha256"])
        check("host2_submit_before_callback",
              events.get("read_submit_returned", -1) >= 0 and
              events.get("read_callback", -1) > events.get("read_submit_returned", -1),
              f"events={events}")
        check("host2_before_uv_run_before_callback",
              events.get("before_uv_run", 10**9) < events.get("read_callback", -1),
              f"events={events}")
        check("host2_thread_match", kv.get("THREAD_MATCH") == "1", f"THREAD_MATCH={kv.get('THREAD_MATCH')}")
        check("host2_read_callback_once", kv.get("READ_CALLBACK_COUNT") == "1",
              f"count={kv.get('READ_CALLBACK_COUNT')}")
        check("host_callback_result_nonnegative_no_error",
              kv.get("READ_CALLBACK_ERROR") == "0" and
              kv.get("READ_CALLBACK_RESULT") == str(len(EXPECTED)),
              f"READ_CALLBACK_RESULT={kv.get('READ_CALLBACK_RESULT')} READ_CALLBACK_ERROR={kv.get('READ_CALLBACK_ERROR')}")
        for key in ("READ_CLEANUP_COUNT", "OPEN_CLEANUP_COUNT", "CLOSE_CLEANUP_COUNT"):
            check(f"host3_{key.lower()}_eq_1", kv.get(key) == "1", f"{key}={kv.get(key)}")
        check("host3_loop_alive_after_run_0", kv.get("LOOP_ALIVE_AFTER_RUN") == "0",
              f"value={kv.get('LOOP_ALIVE_AFTER_RUN')}")
        check("host3_loop_close_rc_0", kv.get("LOOP_CLOSE_RC") == "0", f"value={kv.get('LOOP_CLOSE_RC')}")
        check("host3_order_cleanup_after_callback",
              events.get("read_cleanup", -1) > events.get("read_callback", -1) and
              events.get("close_callback", -1) > events.get("read_cleanup", -1),
              f"events={events}")
        check("result_ok", kv.get("RESULT") == "OK", f"RESULT={kv.get('RESULT')}")
        check("order_ok_flag", kv.get("ORDER_OK") == "1", f"ORDER_OK={kv.get('ORDER_OK')}")
    elif name == "reject":
        expected_einval = -errno_mod.EINVAL  # UV_EINVAL on Linux (-errno)
        check("host_exit_1_expected_negative", hexit == 1, f"exit={hexit} (expected-negative identity)")
        check("mode_inject", kv.get("MODE") == "inject_read_submit_failure", f"MODE={kv.get('MODE')}")
        check("reject1_submit_source_injected", kv.get("READ_SUBMIT_SOURCE") == "INJECTED",
              f"source={kv.get('READ_SUBMIT_SOURCE')}")
        check("reject1_injected_rc_is_uv_einvalid",
              kv.get("INJECTED_RC") == str(expected_einval) and
              kv.get("READ_SUBMIT_RC") == str(expected_einval),
              f"INJECTED_RC={kv.get('INJECTED_RC')} expected={expected_einval} READ_SUBMIT_RC={kv.get('READ_SUBMIT_RC')}")
        check("reject1_injected_distinguished_from_libuv",
              kv.get("LIBUV_RC") == "NOT_CALLED" and
              f"injected_rc={expected_einval}" in hout and
              "FAULT_INJECTION" in hout and "action=read_submit_rejected_without_libuv_call" in hout,
              f"LIBUV_RC={kv.get('LIBUV_RC')} fault_injection_line_present={'FAULT_INJECTION' in hout}")
        check("reject1_no_success_result",
              str(kv.get("RESULT", "")).startswith("FAIL_SUBMIT_REJECTED") and "RESULT=OK" not in hout and
              kv.get("READ_LEN") == "-1" and kv.get("READ_HEX", "x") == "",
              f"RESULT={kv.get('RESULT')} READ_LEN={kv.get('READ_LEN')} READ_HEX={kv.get('READ_HEX')!r}")
        check("reject2_read_callback_count_0", kv.get("READ_CALLBACK_COUNT") == "0",
              f"count={kv.get('READ_CALLBACK_COUNT')}")
        check("reject_callback_no_error_no_result",
              kv.get("READ_CALLBACK_ERROR") == "0" and
              kv.get("READ_CALLBACK_RESULT") == "0",
              f"READ_CALLBACK_RESULT={kv.get('READ_CALLBACK_RESULT')} READ_CALLBACK_ERROR={kv.get('READ_CALLBACK_ERROR')}")
        check("reject2_no_read_callback_event",
              "read_callback" not in events and "READ_CALLBACK_VALIDATED" not in hout,
              f"events={events}")
        check("reject2_cleanup_after_submit",
              events.get("read_submit_returned", -1) >= 0 and
              events.get("read_cleanup", -1) > events.get("read_submit_returned", -1),
              f"events={events}")
        check("reject2_close_callback_after_cleanup",
              events.get("close_callback", -1) > events.get("read_cleanup", -1) and
              events.get("close_callback", -1) > events.get("read_submit_returned", -1),
              f"events={events}")
        check("reject2_loop_alive_after_run_0", kv.get("LOOP_ALIVE_AFTER_RUN") == "0",
              f"value={kv.get('LOOP_ALIVE_AFTER_RUN')}")
        check("reject2_loop_close_rc_0", kv.get("LOOP_CLOSE_RC") == "0", f"value={kv.get('LOOP_CLOSE_RC')}")
        check("reject2_thread_match", kv.get("THREAD_MATCH") == "1",
              f"THREAD_MATCH={kv.get('THREAD_MATCH')} (close callback on loop-owner tid; read callback count 0)")
        for key in ("READ_CLEANUP_COUNT", "OPEN_CLEANUP_COUNT", "CLOSE_CLEANUP_COUNT"):
            check(f"reject3_{key.lower()}_eq_1", kv.get(key) == "1", f"{key}={kv.get(key)}")
        check("reject3_close_callback_once", kv.get("CLOSE_CALLBACK_COUNT") == "1",
              f"count={kv.get('CLOSE_CALLBACK_COUNT')}")
        check("reject3_no_double_cleanup", "read_cleanup_double" not in hout and
              hout.count("name=read_cleanup tid=") == 1,
              f"read_cleanup_events={hout.count('name=read_cleanup tid=')}")
        check("order_ok_flag", kv.get("ORDER_OK") == "1", f"ORDER_OK={kv.get('ORDER_OK')}")
    elif name == "async":
        expected_eisdir = -errno_mod.EISDIR  # UV_EISDIR on Linux (-errno)
        check("host_exit_1_expected_negative", hexit == 1, f"exit={hexit} (expected-negative identity)")
        check("mode_async", kv.get("MODE") == "async_read_error", f"MODE={kv.get('MODE')}")
        check("async_input_is_directory", os.path.isdir(async_fixture),
              f"async_fixture={async_fixture} is_dir={os.path.isdir(async_fixture)}")
        check("async1_submit_accepted_by_real_libuv",
              kv.get("READ_SUBMIT_SOURCE") == "LIBUV" and
              kv.get("LIBUV_RC") == "0" and kv.get("READ_SUBMIT_RC") == "0" and
              kv.get("INJECTED_RC") == "NOT_INJECTED",
              f"source={kv.get('READ_SUBMIT_SOURCE')} libuv_rc={kv.get('LIBUV_RC')} injected={kv.get('INJECTED_RC')} submit_rc={kv.get('READ_SUBMIT_RC')}")
        check("async1_real_call_no_fault_injection",
              "ASYNC_READ_SUBMIT" in hout and "real_libuv_call=1" in hout and
              "FAULT_INJECTION" not in hout and "NOT_CALLED" not in hout,
              f"async_submit_marker={'ASYNC_READ_SUBMIT' in hout} fault_injection_present={'FAULT_INJECTION' in hout}")
        check("async1_submit_before_callback",
              events.get("read_submit_returned", -1) >= 0 and
              events.get("read_callback", -1) > events.get("read_submit_returned", -1),
              f"events={events}")
        check("async1_before_uv_run_before_callback",
              events.get("before_uv_run", 10**9) < events.get("read_callback", -1),
              f"events={events}")
        check("async1_open_submit_and_callback_before_uv_run_return",
              events.get("open_callback", -1) < events.get("read_callback", -1) and
              events.get("before_uv_run", 10**9) < events.get("read_submit_returned", -1),
              f"events={events}")
        check("async1_thread_match", kv.get("THREAD_MATCH") == "1",
              f"THREAD_MATCH={kv.get('THREAD_MATCH')}")
        check("async1_read_callback_once", kv.get("READ_CALLBACK_COUNT") == "1",
              f"count={kv.get('READ_CALLBACK_COUNT')}")
        def _req_ptr(event_name):
            m = re.search(rf"name={event_name}\b[^\n]*req_ptr=(\S+)", hout)
            return m.group(1) if m else ""
        submit_ptr, callback_ptr, cleanup_ptr = (_req_ptr("read_submit_returned"),
                                                 _req_ptr("read_callback"),
                                                 _req_ptr("read_cleanup"))
        check("async1_same_request_submit_callback_cleanup",
              submit_ptr != "" and submit_ptr == callback_ptr == cleanup_ptr,
              f"submit_ptr={submit_ptr} callback_ptr={callback_ptr} cleanup_ptr={cleanup_ptr}")
        check("async1_callback_result_is_uv_eisdir",
              kv.get("READ_CALLBACK_RESULT") == str(expected_eisdir) and
              kv.get("READ_CALLBACK_ERROR") == "1" and
              f"READ_CALLBACK_ERROR_RESULT={expected_eisdir}" in hout and
              f"status={expected_eisdir} result={expected_eisdir}" in hout,
              f"READ_CALLBACK_RESULT={kv.get('READ_CALLBACK_RESULT')} expected={expected_eisdir} ERROR={kv.get('READ_CALLBACK_ERROR')}")
        check("async2_single_error_result_no_false_success",
              str(kv.get("RESULT", "")).startswith("FAIL_ASYNC_READ_ERROR") and
              "RESULT=OK" not in hout and
              kv.get("READ_LEN") == "-1" and kv.get("READ_HEX", "x") == "" and
              "READ_CALLBACK_VALIDATED" not in hout,
              f"RESULT={kv.get('RESULT')} READ_LEN={kv.get('READ_LEN')} READ_HEX={kv.get('READ_HEX')!r}")
        for key in ("READ_CLEANUP_COUNT", "OPEN_CLEANUP_COUNT", "CLOSE_CLEANUP_COUNT"):
            check(f"async3_{key.lower()}_eq_1", kv.get(key) == "1", f"{key}={kv.get(key)}")
        check("async3_close_callback_once", kv.get("CLOSE_CALLBACK_COUNT") == "1",
              f"count={kv.get('CLOSE_CALLBACK_COUNT')}")
        check("async3_loop_alive_after_run_0", kv.get("LOOP_ALIVE_AFTER_RUN") == "0",
              f"value={kv.get('LOOP_ALIVE_AFTER_RUN')}")
        check("async3_loop_close_rc_0", kv.get("LOOP_CLOSE_RC") == "0",
              f"value={kv.get('LOOP_CLOSE_RC')}")
        check("async3_order_cleanup_after_callback",
              events.get("read_cleanup", -1) > events.get("read_callback", -1) and
              events.get("close_callback", -1) > events.get("read_cleanup", -1) and
              events.get("read_callback", -1) > events.get("read_submit_returned", -1) and
              events.get("read_submit_returned", -1) > events.get("open_callback", -1),
              f"events={events}")
        check("async3_no_double_cleanup", "read_cleanup_double" not in hout and
              hout.count("name=read_cleanup tid=") == 1,
              f"read_cleanup_events={hout.count('name=read_cleanup tid=')}")
        check("order_ok_flag", kv.get("ORDER_OK") == "1", f"ORDER_OK={kv.get('ORDER_OK')}")
    elif name == "late":
        expected_ebusy = -errno_mod.EBUSY  # UV_EBUSY on Linux (-errno)
        check("host_exit_0_read_outcome", hexit == 0, f"exit={hexit} (original read's own success outcome)")
        check("mode_late", kv.get("MODE") == "late_cancel_read", f"MODE={kv.get('MODE')}")
        check("late1_submit_accepted_by_real_libuv",
              kv.get("READ_SUBMIT_SOURCE") == "LIBUV" and
              kv.get("LIBUV_RC") == "0" and kv.get("READ_SUBMIT_RC") == "0" and
              kv.get("INJECTED_RC") == "NOT_INJECTED",
              f"source={kv.get('READ_SUBMIT_SOURCE')} libuv_rc={kv.get('LIBUV_RC')} injected={kv.get('INJECTED_RC')} submit_rc={kv.get('READ_SUBMIT_RC')}")
        check("late1_real_call_no_fault_injection",
              "LATE_CANCEL_READ_SUBMIT" in hout and "real_libuv_call=1" in hout and
              "FAULT_INJECTION" not in hout and "NOT_CALLED" not in hout,
              f"late_submit_marker={'LATE_CANCEL_READ_SUBMIT' in hout} fault_injection_present={'FAULT_INJECTION' in hout}")
        check("late1_delay_separates_submit_and_cancel",
              kv.get("LATE_CANCEL_DELAY_US") == "100000" and
              events.get("read_submit_returned", -1) >= 0 and
              events.get("late_cancel_delay_begin", -1) > events.get("read_submit_returned", -1) and
              events.get("late_cancel_delay_end", -1) > events.get("late_cancel_delay_begin", -1) and
              events.get("cancel_requested", -1) > events.get("late_cancel_delay_end", -1),
              f"delay_us={kv.get('LATE_CANCEL_DELAY_US')} events={events}")
        check("late1_uv_cancel_refused_ebusy_before_callback",
              kv.get("CANCEL_ATTEMPTED") == "1" and kv.get("CANCEL_RC") == str(expected_ebusy) and
              kv.get("CANCEL_ACCEPTED") == "0" and
              events.get("cancel_returned", -1) > events.get("cancel_requested", -1) > events.get("late_cancel_delay_end", -1) and
              events.get("read_callback", -1) > events.get("cancel_returned", -1),
              f"CANCEL_RC={kv.get('CANCEL_RC')} expected={expected_ebusy} CANCEL_ACCEPTED={kv.get('CANCEL_ACCEPTED')} events={events}")
        check("late1_thread_match", kv.get("THREAD_MATCH") == "1",
              f"THREAD_MATCH={kv.get('THREAD_MATCH')}")
        check("late1_read_callback_once", kv.get("READ_CALLBACK_COUNT") == "1",
              f"count={kv.get('READ_CALLBACK_COUNT')}")
        def _req_ptr3(event_name):
            m = re.search(rf"name={event_name}\b[^\n]*req_ptr=(\S+)", hout)
            return m.group(1) if m else ""
        submit_ptr, cancel_ptr, cancel_ret_ptr, callback_ptr, cleanup_ptr = (
            _req_ptr3("read_submit_returned"), _req_ptr3("cancel_requested"),
            _req_ptr3("cancel_returned"), _req_ptr3("read_callback"),
            _req_ptr3("read_cleanup"))
        check("late1_same_request_submit_cancel_callback_cleanup",
              submit_ptr != "" and submit_ptr == cancel_ptr == cancel_ret_ptr == callback_ptr == cleanup_ptr,
              f"submit_ptr={submit_ptr} cancel_ptr={cancel_ptr} cancel_returned_ptr={cancel_ret_ptr} callback_ptr={callback_ptr} cleanup_ptr={cleanup_ptr}")
        try:
            read_bytes = bytes.fromhex(kv.get("READ_HEX", ""))
        except ValueError:
            read_bytes = b""
        check("late2_callback_is_original_read_success",
              kv.get("READ_CALLBACK_ERROR") == "0" and
              kv.get("READ_CALLBACK_RESULT") == str(len(EXPECTED)) and
              "READ_CALLBACK_VALIDATED" in hout and
              "READ_CALLBACK_ERROR_RESULT" not in hout and
              kv.get("READ_LEN") == str(len(EXPECTED)) and
              read_bytes == EXPECTED,
              f"READ_CALLBACK_RESULT={kv.get('READ_CALLBACK_RESULT')} READ_LEN={kv.get('READ_LEN')} read_sha256={hashlib.sha256(read_bytes).hexdigest()}")
        result_lines = [ln for ln in hout.splitlines() if ln.startswith("RESULT=")]
        check("late2_refusal_not_second_outcome",
              kv.get("RESULT") == "OK" and len(result_lines) == 1 and
              "RESULT=FAIL" not in hout and "FAIL_READ_CANCELLED" not in hout and
              "FAIL_ASYNC_READ_ERROR" not in hout and "FAIL_SUBMIT_REJECTED" not in hout and
              str(kv.get("READ_CALLBACK_RESULT")) != str(-errno_mod.ECANCELED),
              f"RESULT={kv.get('RESULT')} result_lines={result_lines}")
        check("late3_buffer_reusable_only_after_completion_and_cleanup",
              kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1" and
              events.get("buffer_reusable_after_completion", -1) > events.get("read_cleanup", -1) and
              events.get("read_cleanup", -1) > events.get("read_callback", -1) and
              events.get("buffer_reusable_after_completion", -1) > events.get("cancel_returned", -1) and
              events.get("close_callback", -1) > events.get("buffer_reusable_after_completion", -1),
              f"BUFFER_REUSABLE={kv.get('BUFFER_REUSABLE_AFTER_COMPLETION')} events={events}")
        for key in ("READ_CLEANUP_COUNT", "OPEN_CLEANUP_COUNT", "CLOSE_CLEANUP_COUNT"):
            check(f"late3_{key.lower()}_eq_1", kv.get(key) == "1", f"{key}={kv.get(key)}")
        check("late3_close_callback_once", kv.get("CLOSE_CALLBACK_COUNT") == "1",
              f"count={kv.get('CLOSE_CALLBACK_COUNT')}")
        check("late3_loop_alive_after_run_0", kv.get("LOOP_ALIVE_AFTER_RUN") == "0",
              f"value={kv.get('LOOP_ALIVE_AFTER_RUN')}")
        check("late3_loop_close_rc_0", kv.get("LOOP_CLOSE_RC") == "0",
              f"value={kv.get('LOOP_CLOSE_RC')}")
        check("late3_no_double_cleanup", "read_cleanup_double" not in hout and
              hout.count("name=read_cleanup tid=") == 1 and hout.count("name=read_callback tid=") == 1,
              f"read_cleanup_events={hout.count('name=read_cleanup tid=')} read_callback_events={hout.count('name=read_callback tid=')}")
        check("order_ok_flag", kv.get("ORDER_OK") == "1", f"ORDER_OK={kv.get('ORDER_OK')}")
    else:
        expected_ecanceled = -errno_mod.ECANCELED  # UV_ECANCELED on Linux (-errno)
        check("host_exit_1_expected_negative", hexit == 1, f"exit={hexit} (expected-negative identity)")
        check("mode_cancel", kv.get("MODE") == "cancel_accepted_read", f"MODE={kv.get('MODE')}")
        check("cancel_threadpool_env_1",
              "threadpool_env=1" in hout and run_env == {"UV_THREADPOOL_SIZE": "1"},
              f"env={run_env} host_start_env_present={'threadpool_env=1' in hout}")
        check("cancel1_submit_accepted_by_real_libuv",
              kv.get("READ_SUBMIT_SOURCE") == "LIBUV" and
              kv.get("LIBUV_RC") == "0" and kv.get("READ_SUBMIT_RC") == "0" and
              kv.get("INJECTED_RC") == "NOT_INJECTED",
              f"source={kv.get('READ_SUBMIT_SOURCE')} libuv_rc={kv.get('LIBUV_RC')} injected={kv.get('INJECTED_RC')} submit_rc={kv.get('READ_SUBMIT_RC')}")
        check("cancel1_real_call_no_fault_injection",
              "CANCEL_READ_SUBMIT" in hout and "real_libuv_call=1" in hout and
              "blocker_started=1" in hout and
              "FAULT_INJECTION" not in hout and "NOT_CALLED" not in hout,
              f"cancel_submit_marker={'CANCEL_READ_SUBMIT' in hout} fault_injection_present={'FAULT_INJECTION' in hout}")
        check("cancel1_uv_cancel_accepted_rc_0",
              kv.get("CANCEL_ATTEMPTED") == "1" and kv.get("CANCEL_RC") == "0" and
              kv.get("CANCEL_ACCEPTED") == "1" and
              events.get("cancel_returned", -1) > events.get("read_submit_returned", -1) >= 0,
              f"CANCEL_RC={kv.get('CANCEL_RC')} CANCEL_ACCEPTED={kv.get('CANCEL_ACCEPTED')} events={events}")
        check("cancel1_blocker_occupied_pool_before_submit",
              kv.get("BLOCKER_SUBMIT_RC") == "0" and
              events.get("blocker_submit_returned", -1) >= 0 and
              events.get("blocker_started_observed", -1) > events.get("blocker_submit_returned", -1) and
              events.get("read_submit_returned", -1) > events.get("blocker_started_observed", -1),
              f"BLOCKER_SUBMIT_RC={kv.get('BLOCKER_SUBMIT_RC')} events={events}")
        check("cancel1_thread_match", kv.get("THREAD_MATCH") == "1",
              f"THREAD_MATCH={kv.get('THREAD_MATCH')}")
        check("cancel1_read_callback_once", kv.get("READ_CALLBACK_COUNT") == "1",
              f"count={kv.get('READ_CALLBACK_COUNT')}")
        def _req_ptr2(event_name):
            m = re.search(rf"name={event_name}\b[^\n]*req_ptr=(\S+)", hout)
            return m.group(1) if m else ""
        submit_ptr, cancel_ptr, callback_ptr, cleanup_ptr = (
            _req_ptr2("read_submit_returned"), _req_ptr2("cancel_requested"),
            _req_ptr2("read_callback"), _req_ptr2("read_cleanup"))
        check("cancel1_same_request_submit_cancel_callback_cleanup",
              submit_ptr != "" and submit_ptr == cancel_ptr == callback_ptr == cleanup_ptr,
              f"submit_ptr={submit_ptr} cancel_ptr={cancel_ptr} callback_ptr={callback_ptr} cleanup_ptr={cleanup_ptr}")
        check("cancel1_callback_result_is_uv_ecanceled",
              kv.get("READ_CALLBACK_RESULT") == str(expected_ecanceled) and
              kv.get("READ_CALLBACK_ERROR") == "1" and
              f"READ_CALLBACK_ERROR_RESULT={expected_ecanceled}" in hout and
              f"status={expected_ecanceled} result={expected_ecanceled}" in hout,
              f"READ_CALLBACK_RESULT={kv.get('READ_CALLBACK_RESULT')} expected={expected_ecanceled} ERROR={kv.get('READ_CALLBACK_ERROR')}")
        check("cancel2_acceptance_is_not_completion_order",
              events.get("read_submit_returned", -1) >= 0 and
              events.get("cancel_requested", -1) > events.get("read_submit_returned", -1) and
              events.get("cancel_returned", -1) > events.get("cancel_requested", -1) and
              events.get("read_callback", -1) > events.get("cancel_returned", -1) and
              events.get("read_cleanup", -1) > events.get("read_callback", -1),
              f"events={events}")
        check("cancel2_buffer_reusable_only_after_completion_and_cleanup",
              kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1" and
              events.get("buffer_reusable_after_completion", -1) > events.get("read_cleanup", -1) and
              events.get("buffer_reusable_after_completion", -1) > events.get("read_callback", -1) and
              events.get("buffer_reusable_after_completion", -1) > events.get("cancel_returned", -1) and
              events.get("close_callback", -1) > events.get("buffer_reusable_after_completion", -1),
              f"BUFFER_REUSABLE={kv.get('BUFFER_REUSABLE_AFTER_COMPLETION')} events={events}")
        check("cancel2_single_cancelled_result_no_false_success",
              str(kv.get("RESULT", "")).startswith("FAIL_READ_CANCELLED") and
              "RESULT=OK" not in hout and
              kv.get("READ_LEN") == "-1" and kv.get("READ_HEX", "x") == "" and
              "READ_CALLBACK_VALIDATED" not in hout,
              f"RESULT={kv.get('RESULT')} READ_LEN={kv.get('READ_LEN')} READ_HEX={kv.get('READ_HEX')!r}")
        check("cancel3_blocker_after_once_rc0",
              kv.get("BLOCKER_AFTER_COUNT") == "1" and kv.get("BLOCKER_AFTER_STATUS") == "0" and
              events.get("blocker_after", -1) > events.get("cancel_returned", -1),
              f"BLOCKER_AFTER_COUNT={kv.get('BLOCKER_AFTER_COUNT')} STATUS={kv.get('BLOCKER_AFTER_STATUS')} events={events}")
        for key in ("READ_CLEANUP_COUNT", "OPEN_CLEANUP_COUNT", "CLOSE_CLEANUP_COUNT"):
            check(f"cancel3_{key.lower()}_eq_1", kv.get(key) == "1", f"{key}={kv.get(key)}")
        check("cancel3_close_callback_once", kv.get("CLOSE_CALLBACK_COUNT") == "1",
              f"count={kv.get('CLOSE_CALLBACK_COUNT')}")
        check("cancel3_loop_alive_after_run_0", kv.get("LOOP_ALIVE_AFTER_RUN") == "0",
              f"value={kv.get('LOOP_ALIVE_AFTER_RUN')}")
        check("cancel3_loop_close_rc_0", kv.get("LOOP_CLOSE_RC") == "0",
              f"value={kv.get('LOOP_CLOSE_RC')}")
        check("cancel3_no_double_cleanup", "read_cleanup_double" not in hout and
              hout.count("name=read_cleanup tid=") == 1 and hout.count("name=read_callback tid=") == 1,
              f"read_cleanup_events={hout.count('name=read_cleanup tid=')} read_callback_events={hout.count('name=read_callback tid=')}")
        check("order_ok_flag", kv.get("ORDER_OK") == "1", f"ORDER_OK={kv.get('ORDER_OK')}")

    passed = sum(1 for c in checks if c["ok"])
    failed = len(checks) - passed
    identity_ok = (hexit == 0) if name in ("success", "late") else (hexit == 1)
    overall = 0 if (failed == 0 and passed > 0 and identity_ok and not rtimeout) else 1

    log_path = os.path.join(step4, "logs", f"run-{run_id}-{name}.log")
    with open(log_path, "w") as fh:
        fh.write(f"# run record {run_id}-{name} (Step 8 scenario={name})\n")
        fh.write(f"run_id={run_id}-{name}\nscenario={name}\n")
        fh.write(f"worktree={worktree}\n")
        fh.write(f"source={src} sha256={ctx['src_sha256']}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={ctx['expected_sha256']}\n")
        if name == "async":
            fh.write(f"async_fixture_dir={async_fixture} is_dir={os.path.isdir(async_fixture)} trigger=directory_read_pread_eisdir_via_libuv_callback\n")
        if name == "cancel":
            fh.write("cancel_env=UV_THREADPOOL_SIZE=1 trigger=read_queued_behind_running_blocker_then_uv_cancel_same_request\n")
        if name == "late":
            fh.write("late_trigger=managed_100ms_delay_inside_open_callback_then_uv_cancel_same_request_refused_ebusy_before_callback\n")
        fh.write(f"gxx={ctx['gpp_version']}\nlibuv={ctx['libuv_version']}\ntarget={ctx['target']}\n")
        fh.write("selection=1 binary run (expected, this scenario), build=1 fresh\n")
        fh.write(f"checks_passed={passed} checks_failed={failed} overall_exit={overall}\n")
        fh.write(f"host_exit={hexit} host_timeout={rtimeout}\n")
        if name == "reject":
            fh.write("host_outcome_identity=expected-negative (FAIL_SUBMIT_REJECTED, host exit 1)\n")
        elif name == "async":
            fh.write("host_outcome_identity=expected-negative (FAIL_ASYNC_READ_ERROR via callback, host exit 1)\n")
        elif name == "cancel":
            fh.write("host_outcome_identity=expected-negative (FAIL_READ_CANCELLED via UV_ECANCELED callback after accepted uv_cancel, host exit 1)\n")
        elif name == "late":
            fh.write("host_outcome_identity=success (RESULT=OK original read after UV_EBUSY refusal, host exit 0; refusal is not a terminal outcome)\n")
        else:
            fh.write("host_outcome_identity=success (RESULT=OK, host exit 0)\n")
        for c in checks:
            fh.write(f"CHECK {'PASS' if c['ok'] else 'FAIL'} {c['name']} {c['detail']}\n")
        fh.write("\n--- source-linked observations (travels with this receipt) ---\n")
        fh.write("\n".join(obs_lines) + "\n")
        for rec in records:
            fh.write("\n--- record ---\n")
            fh.write(json.dumps({k: v for k, v in rec.items() if k != "stdout"}, indent=2) + "\n")
            fh.write("stdout+stderr:\n" + rec["stdout"] + "\n")
    print(f"run_id={run_id}-{name} build_exit={bexit} host_exit={hexit} "
          f"checks_passed={passed}/{len(checks)} overall_exit={overall} log={log_path}")
    return overall, log_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()

    step4 = os.path.dirname(os.path.abspath(__file__))
    worktree = os.path.abspath(os.path.join(step4, "..", "..", "..", ".."))
    src = os.path.join(step4, "src", "host.cpp")
    build_dir = os.path.join(step4, "build")
    os.makedirs(build_dir, exist_ok=True)
    os.makedirs(os.path.join(step4, "logs"), exist_ok=True)
    binary = os.path.join(build_dir, "host")
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(EXPECTED)
    async_fixture = os.path.join(build_dir, "inputdir")
    os.makedirs(async_fixture, exist_ok=True)
    ctx = {
        "step4": step4, "worktree": worktree, "src": src, "binary": binary,
        "fixture": fixture, "async_fixture": async_fixture,
        "expected_sha256": hashlib.sha256(EXPECTED).hexdigest(),
        "src_sha256": hashlib.sha256(open(src, "rb").read()).hexdigest(),
        "gpp_version": subprocess.run(["g++", "--version"], capture_output=True,
                                      text=True).stdout.splitlines()[0],
        "target": f"{platform.system()} {platform.machine()} ({platform.platform()})",
    }
    version_h = open("/usr/include/uv/version.h").read()

    def macro(nm):
        m = re.search(rf"#define {nm} (\d+)", version_h)
        return int(m.group(1)) if m else -1

    ctx["libuv_version"] = f"{macro('UV_VERSION_MAJOR')}.{macro('UV_VERSION_MINOR')}.{macro('UV_VERSION_PATCH')}"

    overalls, log_paths = [], []
    for name in SCENARIOS:
        overall, log_path = scenario(name, args.run_id, ctx)
        overalls.append(overall)
        log_paths.append(log_path)

    # Binary is reproducible runner output; logs above are the evidence.
    if os.path.exists(binary):
        os.remove(binary)
    for log_path in log_paths:
        with open(log_path, "a") as fh:
            fh.write("\nbinary_removed_after_run=true (rebuilt fresh per scenario by this runner)\n")

    print(f"run_id={args.run_id} scenarios={SCENARIOS} exits={overalls} "
          f"overall_exit={0 if all(e == 0 for e in overalls) else 1}")
    return 0 if all(e == 0 for e in overalls) else 1


if __name__ == "__main__":
    sys.exit(main())
