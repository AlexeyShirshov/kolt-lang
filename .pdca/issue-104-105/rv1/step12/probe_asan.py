#!/usr/bin/env python3
"""Step 12 sanitizer probe (exploratory, outside the candidate): host built
with ASan+UBSan linked against the same accepted object, run in BOTH modes
-- reject (injected submit failure; frame destroy + request cleanup inside
generated code) and success control. ASan intercepts the libc malloc/free
used by the generated ramp/destroy, so double-free/use-after-free in the
host+generated interaction on either path would be reported here.
Writes logs/probe-asan-step12.log."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_host as R

def main():
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.join(R.STEP12, "logs"), exist_ok=True)
    build_dir = os.path.join(R.STEP12, "probes", "asan", "build")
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

    rej_argv = [exe, fixture, str(R.SEED), "--inject-read-submit-failure"]
    rc_rej, out_rej, err_rej, to_rej = R.run_cmd(
        rej_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    rkv = R.parse_kv(out_rej)
    rej_san = ("AddressSanitizer" in err_rej or "runtime error:" in err_rej
               or "LeakSanitizer" in err_rej)
    check("rej_host_exit_1_expected_negative", rc_rej == 1 and not to_rej, f"exit={rc_rej}")
    check("rej_result_and_counts",
          rkv.get("RESULT", "").startswith("FAIL_SUBMIT_REJECTED_FROM_GENERATED")
          and rkv.get("RESUME_COUNT") == "0" and rkv.get("READ_CALLBACK_COUNT") == "0"
          and rkv.get("DESTROY_COUNT") == "1" and rkv.get("READ_CLEANUP_COUNT") == "1"
          and rkv.get("GENERATED_CLEANUP_CALLS") == "1"
          and rkv.get("PUBLISH_REJECTED_CALLS") == "1"
          and rkv.get("ORDER_OK") == "1" and rkv.get("LOOP_CLOSE_RC") == "0", "")
    check("rej_no_sanitizer_diagnostics", not rej_san and err_rej.strip() == "",
          f"stderr_len={len(err_rej)}")

    suc_argv = [exe, fixture, str(R.SEED)]
    rc_suc, out_suc, err_suc, to_suc = R.run_cmd(
        suc_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    skv = R.parse_kv(out_suc)
    suc_san = ("AddressSanitizer" in err_suc or "runtime error:" in err_suc
               or "LeakSanitizer" in err_suc)
    check("suc_host_exit_0", rc_suc == 0 and not to_suc, f"exit={rc_suc}")
    check("suc_result_ok_counts",
          skv.get("RESULT") == "OK" and skv.get("RESUME_COUNT") == "1"
          and skv.get("DESTROY_COUNT") == "1" and skv.get("READ_CLEANUP_COUNT") == "1"
          and skv.get("ORDER_OK") == "1" and skv.get("LOOP_CLOSE_RC") == "0", "")
    check("suc_no_sanitizer_diagnostics", not suc_san and err_suc.strip() == "",
          f"stderr_len={len(err_suc)}")

    passed = sum(1 for _, ok, _ in checks if ok)
    result = "PASS" if passed == len(checks) else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(R.STEP12, "logs", "probe-asan-step12.log")
    with open(log, "w") as fh:
        fh.write("# Step 12 ASan/UBSan probe (exploratory, outside candidate): reject + success modes\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"object={R.OBJ} sha256={R.sha(R.OBJ)}\nhost_src={R.HOST_SRC} sha256={R.sha(R.HOST_SRC)}\n")
        fh.write(f"BUILD argv={build_argv!r} exit={rc_build} timeout={to_build}\nstdout:\n{out_build or '(empty)'}\nstderr:\n{err_build or '(empty)'}\n")
        fh.write(f"HOST_REJECT argv={rej_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_rej} timeout={to_rej}\nstdout:\n{out_rej or '(empty)'}\nstderr:\n{err_rej or '(empty)'}\n")
        fh.write(f"HOST_SUCCESS argv={suc_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_suc} timeout={to_suc}\nstdout:\n{out_suc or '(empty)'}\nstderr:\n{err_suc or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={result}\n")
    print(f"probe-asan: build={rc_build} rej={rc_rej} suc={rc_suc} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return 0 if result == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
