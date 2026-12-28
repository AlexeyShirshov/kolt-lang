#!/usr/bin/env python3
"""Build+run the isolated libuv host and verify 104-HOST-1..3 (success path).

Writes a source-bound run record (argv, versions, target, exits, counts,
full stdout/stderr) to logs/run-<run-id>.log under step2/ and exits 0 only
if every check passes. Failed/incomplete runs are recorded, never hidden.
"""
import argparse
import datetime
import hashlib
import json
import os
import platform
import re
import subprocess
import sys

EXPECTED = b"libuv-host-step2-ok\n"  # 20 bytes, known fixture content


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_cmd(argv, cwd):
    started = utc_now()
    proc = subprocess.run(argv, cwd=str(cwd), stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=60)
    return proc, started, utc_now()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()

    step2 = os.path.dirname(os.path.abspath(__file__))
    worktree = os.path.abspath(os.path.join(step2, "..", "..", "..", ".."))
    src = os.path.join(step2, "src", "host.cpp")
    build_dir = os.path.join(step2, "build")
    os.makedirs(build_dir, exist_ok=True)
    os.makedirs(os.path.join(step2, "logs"), exist_ok=True)
    binary = os.path.join(build_dir, "host")
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(EXPECTED)
    expected_sha256 = hashlib.sha256(EXPECTED).hexdigest()
    src_sha256 = hashlib.sha256(open(src, "rb").read()).hexdigest()

    # Versions / target (recorded, not asserted from memory).
    gpp_version = subprocess.run(["g++", "--version"], capture_output=True,
                                 text=True).stdout.splitlines()[0]
    version_h = open("/usr/include/uv/version.h").read()
    def macro(name):
        m = re.search(rf"#define {name} (\d+)", version_h)
        return int(m.group(1)) if m else -1
    libuv_version = f"{macro('UV_VERSION_MAJOR')}.{macro('UV_VERSION_MINOR')}.{macro('UV_VERSION_PATCH')}"
    target = f"{platform.system()} {platform.machine()} ({platform.platform()})"

    records = []
    checks = []  # (name, ok, detail)

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # Fresh build every run (no stale binary accepted as evidence).
    if os.path.exists(binary):
        os.remove(binary)
    build_argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
                  src, "-o", binary, "-luv"]
    bproc, bstart, bfinish = run_cmd(build_argv, worktree)
    records.append({"id": f"{args.run_id}-build", "argv": build_argv,
                    "cwd": worktree, "started_utc": bstart, "finished_utc": bfinish,
                    "exit": bproc.returncode, "stdout": bproc.stdout})
    check("build_exit_0", bproc.returncode == 0, f"exit={bproc.returncode}")
    check("binary_exists", os.path.isfile(binary) and os.access(binary, os.X_OK))

    run_exit = None
    host_out = ""
    if bproc.returncode == 0:
        run_argv = [binary, fixture]
        rproc, rstart, rfinish = run_cmd(run_argv, worktree)
        run_exit = rproc.returncode
        host_out = rproc.stdout
        records.append({"id": args.run_id, "argv": run_argv, "cwd": worktree,
                        "started_utc": rstart, "finished_utc": rfinish,
                        "exit": rproc.returncode, "stdout": rproc.stdout})
        check("host_exit_0", rproc.returncode == 0, f"exit={rproc.returncode}")

    kv = {}
    events = {}
    for line in host_out.splitlines():
        m = re.match(r"^EVENT seq=(\d+) name=(\S+)", line)
        if m:
            events[m.group(2)] = int(m.group(1))
        if "=" in line and not line.startswith("EVENT"):
            k, _, v = line.partition("=")
            kv.setdefault(k.strip(), v.strip())

    # 104-HOST-1: bytes read equal the known fixture.
    read_hex = kv.get("READ_HEX", "")
    try:
        read_bytes = bytes.fromhex(read_hex)
    except ValueError:
        read_bytes = b""
    check("host1_read_len", kv.get("READ_LEN") == str(len(EXPECTED)),
          f"READ_LEN={kv.get('READ_LEN')} expected={len(EXPECTED)}")
    check("host1_bytes_equal_expected", read_bytes == EXPECTED,
          f"read_sha256={hashlib.sha256(read_bytes).hexdigest()}")
    check("host1_fixture_sha256_recorded", expected_sha256 ==
          hashlib.sha256(open(fixture, "rb").read()).hexdigest(), expected_sha256)
    # 104-HOST-2: submit returned before callback delivery; callback on loop thread.
    check("host2_submit_before_callback",
          events.get("read_submit_returned", -1) >= 0 and
          events.get("read_callback", -1) > events.get("read_submit_returned", -1),
          f"events={events}")
    check("host2_before_uv_run_before_callback",
          events.get("before_uv_run", 10**9) < events.get("read_callback", -1),
          f"events={events}")
    check("host2_thread_match", kv.get("THREAD_MATCH") == "1",
          f"THREAD_MATCH={kv.get('THREAD_MATCH')}")
    check("host2_read_callback_once", kv.get("READ_CALLBACK_COUNT") == "1",
          f"count={kv.get('READ_CALLBACK_COUNT')}")
    # 104-HOST-3: exactly-once cleanup, clean loop close (success path only).
    for key in ("READ_CLEANUP_COUNT", "OPEN_CLEANUP_COUNT", "CLOSE_CLEANUP_COUNT"):
        check(f"host3_{key.lower()}_eq_1", kv.get(key) == "1", f"{key}={kv.get(key)}")
    check("host3_loop_alive_after_run_0", kv.get("LOOP_ALIVE_AFTER_RUN") == "0",
          f"value={kv.get('LOOP_ALIVE_AFTER_RUN')}")
    check("host3_loop_close_rc_0", kv.get("LOOP_CLOSE_RC") == "0",
          f"value={kv.get('LOOP_CLOSE_RC')}")
    check("host3_order_cleanup_after_callback",
          events.get("read_cleanup", -1) > events.get("read_callback", -1) and
          events.get("close_callback", -1) > events.get("read_cleanup", -1),
          f"events={events}")
    check("result_ok", kv.get("RESULT") == "OK", f"RESULT={kv.get('RESULT')}")
    check("order_ok_flag", kv.get("ORDER_OK") == "1", f"ORDER_OK={kv.get('ORDER_OK')}")

    passed = sum(1 for c in checks if c["ok"])
    failed = len(checks) - passed
    overall_exit = 0 if (failed == 0 and passed > 0 and run_exit == 0) else 1

    log_path = os.path.join(step2, "logs", f"run-{args.run_id}.log")
    with open(log_path, "w") as fh:
        fh.write(f"# run record {args.run_id}\n")
        fh.write(f"run_id={args.run_id}\n")
        fh.write(f"worktree={worktree}\n")
        fh.write(f"source={src} sha256={src_sha256}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={expected_sha256}\n")
        fh.write(f"gxx={gpp_version}\nlibuv={libuv_version}\ntarget={target}\n")
        fh.write(f"selection=1 binary run (expected), build=1\n")
        fh.write(f"checks_passed={passed} checks_failed={failed} overall_exit={overall_exit}\n")
        for c in checks:
            fh.write(f"CHECK {'PASS' if c['ok'] else 'FAIL'} {c['name']} {c['detail']}\n")
        for rec in records:
            fh.write("\n--- record ---\n")
            fh.write(json.dumps({k: v for k, v in rec.items() if k != "stdout"}, indent=2) + "\n")
            fh.write("stdout+stderr:\n" + rec["stdout"] + "\n")

    print(f"run_id={args.run_id} build_exit={bproc.returncode} host_exit={run_exit} "
          f"checks_passed={passed}/{len(checks)} overall_exit={overall_exit} log={log_path}")
    return overall_exit


if __name__ == "__main__":
    sys.exit(main())
