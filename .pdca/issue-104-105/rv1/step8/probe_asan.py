#!/usr/bin/env python3
"""ASan/UBSan semantic probe for Step 8 (auxiliary; deliverable binary is the
runner's -O2 build). Builds the SAME source with sanitizers, runs success,
reject, async-error, cancel, late-cancel, and three argv-boundary cases, writes
logs/probe-asan-step8.log.

Purpose: show the exactly-once cleanup on both failure paths (injected reject,
which calls uv_fs_req_cleanup on a request libuv never queued, and the real
async callback error, which cleans up after the callback), the cancel path
(blocker-occupied single-thread pool, accepted uv_cancel, terminal
UV_ECANCELED callback, buffer reuse only after completion+cleanup), the
late-cancel path (managed delay, refused uv_cancel UV_EBUSY before the
callback, single original-read success callback, buffer reuse only after
completion+cleanup) and the argv bounds behave without sanitizer findings. Probe binary is removed after;
this log is the retained record, bound to the source sha256.
"""
import datetime
import errno as errno_mod
import hashlib
import json
import os
import subprocess
import sys


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(argv, cwd, env=None):
    started = utc_now()
    full_env = None
    if env is not None:
        full_env = dict(os.environ)
        full_env.update(env)
    try:
        p = subprocess.run(argv, cwd=cwd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, timeout=60,
                           env=full_env)
        return {"argv": argv, "cwd": cwd, "env": env, "started_utc": started,
                "finished_utc": utc_now(), "exit": p.returncode,
                "timeout": False, "stdout": p.stdout}
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return {"argv": argv, "cwd": cwd, "env": env, "started_utc": started,
                "finished_utc": utc_now(), "exit": None, "timeout": True, "stdout": out}


def main():
    step4 = os.path.dirname(os.path.abspath(__file__))
    worktree = os.path.abspath(os.path.join(step4, "..", "..", "..", ".."))
    src = os.path.join(step4, "src", "host.cpp")
    binary = os.path.join(step4, "build", "host-asan")
    fixture = os.path.join(step4, "build", "input.txt")
    async_fixture = os.path.join(step4, "build", "inputdir")
    os.makedirs(async_fixture, exist_ok=True)
    os.makedirs(os.path.join(step4, "build"), exist_ok=True)
    os.makedirs(os.path.join(step4, "logs"), exist_ok=True)
    src_sha = hashlib.sha256(open(src, "rb").read()).hexdigest()

    if os.path.exists(binary):
        os.remove(binary)
    build_argv = ["g++", "-std=c++20", "-O1", "-g", "-Wall", "-Wextra", "-Werror",
                  "-fsanitize=address,undefined", src, "-o", binary, "-luv"]
    records = [dict(id="probe-asan-build", **run(build_argv, worktree))]
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("build_exit_0", records[0]["exit"] == 0, f"exit={records[0]['exit']}")
    env_note = "ASAN_OPTIONS/UBSAN_OPTIONS default (host defaults); cancel case UV_THREADPOOL_SIZE=1; late case no env"
    results = {}
    if records[0]["exit"] == 0:
        pool1 = {"UV_THREADPOOL_SIZE": "1"}
        cases = [
            ("success", [binary, fixture], 0, "RESULT=OK", None),
            ("reject", [binary, fixture, "--inject-read-submit-failure"], 1,
             "RESULT=FAIL_SUBMIT_REJECTED", None),
            ("async", [binary, async_fixture, "--async-read-error"], 1,
             "RESULT=FAIL_ASYNC_READ_ERROR", None),
            ("cancel", [binary, fixture, "--cancel-accepted-read"], 1,
             "RESULT=FAIL_READ_CANCELLED", pool1),
            ("late", [binary, fixture, "--late-cancel-read"], 0,
             "RESULT=OK", None),
            ("bad_flag", [binary, fixture, "--bogus"], 2, "usage:", None),
            ("long_path", [binary, "a" * 4097], 2, "usage:", None),
            ("no_args", [binary], 2, "usage:", None),
        ]
        for label, argv, want_exit, want_text, case_env in cases:
            rec = dict(id=f"probe-asan-{label}", **run(argv, worktree, env=case_env))
            records.append(rec)
            results[label] = rec
            sanitizer_hit = ("ERROR: AddressSanitizer" in rec["stdout"] or
                             "runtime error:" in rec["stdout"])
            check(f"{label}_exit_{want_exit}", rec["exit"] == want_exit and not rec["timeout"],
                  f"exit={rec['exit']} timeout={rec['timeout']}")
            check(f"{label}_expected_text", want_text in rec["stdout"], f"seeking {want_text!r}")
            check(f"{label}_no_sanitizer_finding", not sanitizer_hit,
                  f"sanitizer_hit={sanitizer_hit}")
        rej = results.get("reject", {}).get("stdout", "")
        check("reject_callback_count_0", "READ_CALLBACK_COUNT=0" in rej)
        check("reject_cleanup_count_1", "READ_CLEANUP_COUNT=1" in rej and
              rej.count("name=read_cleanup tid=") == 1)
        check("reject_libuv_not_called", "LIBUV_RC=NOT_CALLED" in rej)
        asy = results.get("async", {}).get("stdout", "")
        check("async_callback_count_1", "READ_CALLBACK_COUNT=1" in asy)
        check("async_cleanup_count_1", "READ_CLEANUP_COUNT=1" in asy and
              asy.count("name=read_cleanup tid=") == 1)
        check("async_callback_error_eisdir", "READ_CALLBACK_ERROR=1" in asy and
              "READ_CALLBACK_RESULT=-21" in asy and "ASYNC_READ_SUBMIT" in asy and
              "FAULT_INJECTION" not in asy and "RESULT=OK" not in asy)
        can = results.get("cancel", {}).get("stdout", "")
        expected_ecanceled = -errno_mod.ECANCELED
        check("cancel_callback_count_1", "READ_CALLBACK_COUNT=1" in can)
        check("cancel_cleanup_count_1", "READ_CLEANUP_COUNT=1" in can and
              can.count("name=read_cleanup tid=") == 1)
        check("cancel_accepted_and_ecanceled",
              "CANCEL_RC=0" in can and "CANCEL_ACCEPTED=1" in can and
              f"READ_CALLBACK_RESULT={expected_ecanceled}" in can and
              "READ_CALLBACK_ERROR=1" in can and "CANCEL_READ_SUBMIT" in can and
              "FAULT_INJECTION" not in can and "RESULT=OK" not in can and
              "READ_LEN=-1" in can)
        check("cancel_blocker_and_reuse_after_completion",
              "BLOCKER_SUBMIT_RC=0" in can and "BLOCKER_AFTER_COUNT=1" in can and
              "BUFFER_REUSABLE_AFTER_COMPLETION=1" in can and
              can.find("name=cancel_returned") >= 0 and
              can.find("name=cancel_returned") < can.find("name=read_callback") and
              can.find("name=read_callback") < can.find("name=buffer_reusable_after_completion"))
        lat = results.get("late", {}).get("stdout", "")
        expected_ebusy = -errno_mod.EBUSY
        check("late_callback_count_1", "READ_CALLBACK_COUNT=1" in lat)
        check("late_cleanup_count_1", "READ_CLEANUP_COUNT=1" in lat and
              lat.count("name=read_cleanup tid=") == 1)
        check("late_refused_ebusy_then_original_success",
              f"CANCEL_RC={expected_ebusy}" in lat and "CANCEL_ACCEPTED=0" in lat and
              "READ_CALLBACK_ERROR=0" in lat and "READ_LEN=20" in lat and
              "LATE_CANCEL_READ_SUBMIT" in lat and "FAULT_INJECTION" not in lat and
              "RESULT=FAIL" not in lat and "LATE_CANCEL_DELAY_US=100000" in lat)
        check("late_refusal_before_callback_reuse_after_cleanup",
              "BUFFER_REUSABLE_AFTER_COMPLETION=1" in lat and
              lat.find("name=cancel_returned") >= 0 and
              lat.find("name=cancel_returned") < lat.find("name=read_callback") and
              lat.find("name=read_callback") < lat.find("name=read_cleanup") and
              lat.find("name=read_cleanup") < lat.find("name=buffer_reusable_after_completion"))
        check("cancel_env_pool1_recorded",
              results.get("cancel", {}).get("env") == {"UV_THREADPOOL_SIZE": "1"} and
              "threadpool_env=1" in can)

    passed = sum(1 for c in checks if c["ok"])
    failed = len(checks) - passed
    overall = 0 if (failed == 0 and passed > 0) else 1
    if os.path.exists(binary):
        os.remove(binary)
    log_path = os.path.join(step4, "logs", "probe-asan-step8.log")
    with open(log_path, "w") as fh:
        fh.write("# Step 8 ASan/UBSan probe record (auxiliary probe, not the deliverable build)\n")
        fh.write(f"recorded_utc={utc_now()}\nworktree={worktree}\n")
        fh.write(f"source={src} sha256={src_sha}\n")
        fh.write(f"env={env_note}\n")
        fh.write(f"checks_passed={passed} checks_failed={failed} overall_exit={overall}\n")
        for c in checks:
            fh.write(f"CHECK {'PASS' if c['ok'] else 'FAIL'} {c['name']} {c['detail']}\n")
        for rec in records:
            fh.write("\n--- record ---\n")
            fh.write(json.dumps({k: v for k, v in rec.items() if k != "stdout"}, indent=2) + "\n")
            fh.write("stdout+stderr:\n" + rec["stdout"] + "\n")
        fh.write("\nprobe_binary_removed_after_run=true\n")
    print(f"probe_asan checks={passed}/{len(checks)} overall_exit={overall} log={log_path}")
    return overall


if __name__ == "__main__":
    sys.exit(main())
