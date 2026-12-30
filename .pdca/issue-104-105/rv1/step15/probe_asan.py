#!/usr/bin/env python3
"""Step 15 sanitizer probe (exploratory, outside the candidate): host built
with ASan+UBSan linked against the same accepted object, run in all SIX
modes -- hook-before and hook-after (seed=63; hook outcome published on
either side of yield confirmation, single resume + validate.success,
frame destroy, timer close on the after path), cancel (regular file,
UV_THREADPOOL_SIZE=1; real accepted cancellation after yield,
UV_ECANCELED callback, single resume + validate.failure, blocker
released, frame destroy), success control, reject control, and
async-error control.
ASan intercepts the libc malloc/free used by the generated ramp/destroy,
so double-free/use-after-free in the host+generated interaction on any
path would be reported here. Writes logs/probe-asan-step15.log."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_host as R

def san_diag(err):
    return ("AddressSanitizer" in err or "runtime error:" in err
            or "LeakSanitizer" in err)

def main():
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.join(R.STEP15, "logs"), exist_ok=True)
    build_dir = os.path.join(R.STEP15, "probes", "asan", "build")
    os.makedirs(build_dir, exist_ok=True)
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(R.EXPECTED)
    inputdir = os.path.join(build_dir, "inputdir")
    os.makedirs(inputdir, exist_ok=True)
    exe = os.path.join(build_dir, "host")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    build_argv = ["g++", "-std=c++20", "-O1", "-g", "-fsanitize=address,undefined",
                  "-fno-sanitize-recover=all", "-Wall", "-Wextra", "-Werror",
                  R.HOST_SRC, R.OBJ, "-o", exe, "-luv"]
    rc_build, out_build, err_build, to_build = R.run_cmd(build_argv, timeout=120)
    check("build_exit_0", rc_build == 0 and not to_build, f"exit={rc_build}")

    hb_argv = [exe, fixture, str(R.HOOK_SEED), "--hook-outcome-before-yield"]
    rc_hb, out_hb, err_hb, to_hb = R.run_cmd(hb_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    check("hb_host_exit_0", rc_hb == 0 and not to_hb, f"exit={rc_hb}")
    hbk = R.parse_kv(out_hb)
    check("hb_result_and_counts",
          hbk.get("RESULT") == "OK_HOOK_BEFORE_YIELD_FROM_GENERATED"
          and hbk.get("RESUME_COUNT") == "1" and hbk.get("DESTROY_COUNT") == "1"
          and hbk.get("READ_CALLBACK_COUNT") == "0"
          and hbk.get("SUBMIT_SOURCE") == "HOOK"
          and hbk.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "0"
          and hbk.get("HOOK_RECHECK_FOUND") == "1"
          and hbk.get("RESULT_VALID_STORED") == "1"
          and hbk.get("ORDER_OK") == "1" and hbk.get("LOOP_CLOSE_RC") == "0", "")
    check("hb_no_sanitizer_diagnostics", not san_diag(err_hb) and err_hb.strip() == "", f"stderr_len={len(err_hb)}")

    ha_argv = [exe, fixture, str(R.HOOK_SEED), "--hook-outcome-after-yield"]
    rc_ha, out_ha, err_ha, to_ha = R.run_cmd(ha_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    check("ha_host_exit_0", rc_ha == 0 and not to_ha, f"exit={rc_ha}")
    hak = R.parse_kv(out_ha)
    check("ha_result_and_counts",
          hak.get("RESULT") == "OK_HOOK_AFTER_YIELD_FROM_GENERATED"
          and hak.get("RESUME_COUNT") == "1" and hak.get("DESTROY_COUNT") == "1"
          and hak.get("READ_CALLBACK_COUNT") == "0"
          and hak.get("SUBMIT_SOURCE") == "HOOK"
          and hak.get("HOOK_PUBLISH_YIELD_CONFIRMED") == "1"
          and hak.get("HOOK_TIMER_CALLBACK_COUNT") == "1"
          and hak.get("HOOK_TIMER_CLOSE_COUNT") == "1"
          and hak.get("RESULT_VALID_STORED") == "1"
          and hak.get("ORDER_OK") == "1" and hak.get("LOOP_CLOSE_RC") == "0", "")
    check("ha_no_sanitizer_diagnostics", not san_diag(err_ha) and err_ha.strip() == "", f"stderr_len={len(err_ha)}")

    can_argv = [exe, fixture, str(R.SEED), "--cancel-accepted-read"]
    rc_can, out_can, err_can, to_can = R.run_cmd(
        can_argv,
        env_extra={"ASAN_OPTIONS": "detect_leaks=1", "UV_THREADPOOL_SIZE": "1"},
        timeout=60)
    ckv = R.parse_kv(out_can)
    check("can_host_exit_1_expected_negative", rc_can == 1 and not to_can, f"exit={rc_can}")
    check("can_result_and_counts",
          ckv.get("RESULT", "").startswith("FAIL_READ_CANCELLED_FROM_GENERATED")
          and ckv.get("RESUME_COUNT") == "1" and ckv.get("READ_CALLBACK_COUNT") == "1"
          and ckv.get("READ_CALLBACK_RESULT") == str(R.ECANCELED_RC)
          and ckv.get("OUTCOME_TAG") == "2" and ckv.get("OUTCOME_ERROR_RC") == str(R.ECANCELED_RC)
          and ckv.get("CANCEL_RC") == "0" and ckv.get("CANCEL_ACCEPTED") == "1"
          and ckv.get("CANCEL_DETECTED") == "1"
          and ckv.get("BLOCKER_AFTER_COUNT") == "1" and ckv.get("BLOCKER_AFTER_STATUS") == "0"
          and ckv.get("DESTROY_COUNT") == "1" and ckv.get("READ_CLEANUP_COUNT") == "1"
          and ckv.get("TAG_GETTER_CALLS") == "1" and ckv.get("COUNT_GETTER_CALLS") == "0"
          and ckv.get("FIRST_GETTER_CALLS") == "0"
          and ckv.get("ORDER_OK") == "1" and ckv.get("LOOP_CLOSE_RC") == "0", "")
    check("can_no_sanitizer_diagnostics", not san_diag(err_can) and err_can.strip() == "",
          f"stderr_len={len(err_can)}")

    suc_argv = [exe, fixture, str(R.SEED)]
    rc_suc, out_suc, err_suc, to_suc = R.run_cmd(
        suc_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    skv = R.parse_kv(out_suc)
    check("suc_host_exit_0", rc_suc == 0 and not to_suc, f"exit={rc_suc}")
    check("suc_result_ok_counts",
          skv.get("RESULT") == "OK" and skv.get("RESUME_COUNT") == "1"
          and skv.get("DESTROY_COUNT") == "1" and skv.get("READ_CLEANUP_COUNT") == "1"
          and skv.get("ORDER_OK") == "1" and skv.get("LOOP_CLOSE_RC") == "0", "")
    check("suc_no_sanitizer_diagnostics", not san_diag(err_suc) and err_suc.strip() == "",
          f"stderr_len={len(err_suc)}")

    rej_argv = [exe, fixture, str(R.SEED), "--inject-read-submit-failure"]
    rc_rej, out_rej, err_rej, to_rej = R.run_cmd(
        rej_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    rkv = R.parse_kv(out_rej)
    check("rej_host_exit_1_expected_negative", rc_rej == 1 and not to_rej, f"exit={rc_rej}")
    check("rej_result_and_counts",
          rkv.get("RESULT", "").startswith("FAIL_SUBMIT_REJECTED_FROM_GENERATED")
          and rkv.get("RESUME_COUNT") == "0" and rkv.get("READ_CALLBACK_COUNT") == "0"
          and rkv.get("DESTROY_COUNT") == "1" and rkv.get("READ_CLEANUP_COUNT") == "1"
          and rkv.get("GENERATED_CLEANUP_CALLS") == "1"
          and rkv.get("ORDER_OK") == "1" and rkv.get("LOOP_CLOSE_RC") == "0", "")
    check("rej_no_sanitizer_diagnostics", not san_diag(err_rej) and err_rej.strip() == "",
          f"stderr_len={len(err_rej)}")

    asy_argv = [exe, inputdir, str(R.SEED), "--async-read-error"]
    rc_asy, out_asy, err_asy, to_asy = R.run_cmd(
        asy_argv, env_extra={"ASAN_OPTIONS": "detect_leaks=1"}, timeout=60)
    akv = R.parse_kv(out_asy)
    check("asy_host_exit_1_expected_negative", rc_asy == 1 and not to_asy, f"exit={rc_asy}")
    check("asy_result_and_counts",
          akv.get("RESULT", "").startswith("FAIL_ASYNC_READ_ERROR_FROM_GENERATED")
          and akv.get("RESUME_COUNT") == "1" and akv.get("READ_CALLBACK_COUNT") == "1"
          and akv.get("READ_CALLBACK_RESULT") == str(R.EISDIR_RC)
          and akv.get("OUTCOME_TAG") == "2" and akv.get("OUTCOME_ERROR_RC") == str(R.EISDIR_RC)
          and akv.get("DESTROY_COUNT") == "1" and akv.get("READ_CLEANUP_COUNT") == "1"
          and akv.get("TAG_GETTER_CALLS") == "1" and akv.get("COUNT_GETTER_CALLS") == "0"
          and akv.get("FIRST_GETTER_CALLS") == "0"
          and akv.get("ORDER_OK") == "1" and akv.get("LOOP_CLOSE_RC") == "0", "")
    check("asy_no_sanitizer_diagnostics", not san_diag(err_asy) and err_asy.strip() == "",
          f"stderr_len={len(err_asy)}")

    passed = sum(1 for _, ok, _ in checks if ok)
    result = "PASS" if passed == len(checks) else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(R.STEP15, "logs", "probe-asan-step15.log")
    with open(log, "w") as fh:
        fh.write("# Step 15 ASan/UBSan probe (exploratory, outside candidate): hook-before + hook-after + cancel + success + reject + async-error modes\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"object={R.OBJ} sha256={R.sha(R.OBJ)}\nhost_src={R.HOST_SRC} sha256={R.sha(R.HOST_SRC)}\n")
        fh.write(f"BUILD argv={build_argv!r} exit={rc_build} timeout={to_build}\nstdout:\n{out_build or '(empty)'}\nstderr:\n{err_build or '(empty)'}\n")
        fh.write(f"HOST_HOOK_BEFORE argv={hb_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_hb} timeout={to_hb}\nstdout:\n{out_hb or '(empty)'}\nstderr:\n{err_hb or '(empty)'}\n")
        fh.write(f"HOST_HOOK_AFTER argv={ha_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_ha} timeout={to_ha}\nstdout:\n{out_ha or '(empty)'}\nstderr:\n{err_ha or '(empty)'}\n")
        fh.write(f"HOST_CANCEL argv={can_argv!r} env ASAN_OPTIONS=detect_leaks=1 UV_THREADPOOL_SIZE=1 exit={rc_can} timeout={to_can}\nstdout:\n{out_can or '(empty)'}\nstderr:\n{err_can or '(empty)'}\n")
        fh.write(f"HOST_SUCCESS argv={suc_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_suc} timeout={to_suc}\nstdout:\n{out_suc or '(empty)'}\nstderr:\n{err_suc or '(empty)'}\n")
        fh.write(f"HOST_REJECT argv={rej_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_rej} timeout={to_rej}\nstdout:\n{out_rej or '(empty)'}\nstderr:\n{err_rej or '(empty)'}\n")
        fh.write(f"HOST_ASYNC argv={asy_argv!r} env ASAN_OPTIONS=detect_leaks=1 exit={rc_asy} timeout={to_asy}\nstdout:\n{out_asy or '(empty)'}\nstderr:\n{err_asy or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={result}\n")
    print(f"probe-asan: build={rc_build} hb={rc_hb} ha={rc_ha} can={rc_can} suc={rc_suc} rej={rc_rej} asy={rc_asy} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return 0 if result == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
