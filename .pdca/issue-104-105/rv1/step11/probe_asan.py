#!/usr/bin/env python3
"""Step 11 sanitizer probe (exploratory, outside the candidate): host built
with ASan+UBSan linked against the same accepted object, correct seed.
ASan intercepts the libc malloc/free used by the generated ramp/destroy, so
frame double-free/use-after-free in the host+generated interaction would be
reported here. Writes logs/probe-asan-step11.log."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_host as R

def main():
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.join(R.STEP11, "logs"), exist_ok=True)
    build_dir = os.path.join(R.STEP11, "probes", "asan", "build")
    os.makedirs(build_dir, exist_ok=True)
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(R.EXPECTED)
    exe = os.path.join(build_dir, "host")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    build_argv = ["g++", "-std=c++20", "-O1", "-g", "-fsanitize=address,undefined",
                  "-fno-sanitize-recover=all", "-Wall", "-Wextra", "-Werror",
                  R.HOST_SRC, R.OBJ, "-o", exe, "-luv"]
    rc_build, out_build, err_build, to_build = R.run_cmd(build_argv, timeout=120)
    check("build_exit_0", rc_build == 0 and not to_build, f"exit={rc_build}")
    host_argv = [exe, fixture, str(R.SEED)]
    rc_host, out_host, err_host, to_host = R.run_cmd(
        host_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    kv = R.parse_kv(out_host)
    sanitizer_text = ("AddressSanitizer" in err_host or "runtime error:" in err_host
                      or "LeakSanitizer" in err_host)
    check("host_exit_0", rc_host == 0 and not to_host, f"exit={rc_host}")
    check("result_ok", kv.get("RESULT") == "OK", kv.get("RESULT", ""))
    check("no_sanitizer_diagnostics", not sanitizer_text and err_host.strip() == "",
          f"stderr_len={len(err_host)}")
    check("exactly_once_counts",
          kv.get("RESUME_COUNT") == "1" and kv.get("DESTROY_COUNT") == "1"
          and kv.get("READ_CLEANUP_COUNT") == "1" and kv.get("ORDER_OK") == "1"
          and kv.get("LOOP_CLOSE_RC") == "0", "")
    passed = sum(1 for _, ok, _ in checks if ok)
    result = "PASS" if passed == len(checks) else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(R.STEP11, "logs", "probe-asan-step11.log")
    with open(log, "w") as fh:
        fh.write("# Step 11 ASan/UBSan probe (exploratory, outside candidate)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"object={R.OBJ} sha256={R.sha(R.OBJ)}\nhost_src={R.HOST_SRC} sha256={R.sha(R.HOST_SRC)}\n")
        fh.write(f"BUILD argv={build_argv!r} exit={rc_build} timeout={to_build}\nstdout:\n{out_build or '(empty)'}\nstderr:\n{err_build or '(empty)'}\n")
        fh.write(f"HOST argv={host_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_host} timeout={to_host}\nstdout:\n{out_host or '(empty)'}\nstderr:\n{err_host or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={result}\n")
    print(f"probe-asan: build={rc_build} host={rc_host} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return 0 if result == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
