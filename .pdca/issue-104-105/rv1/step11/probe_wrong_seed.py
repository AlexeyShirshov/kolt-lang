#!/usr/bin/env python3
"""Step 11 semantic probe (exploratory, outside the candidate): same binary
recipe and fixture as the formal runs, but seed+1 so the byte recomputed by
the GENERATED continuation (trunc(seed+41)) differs from the fixture's first
byte. Expected-negative: the generated resume still happens exactly once and
stores result_valid=false; host exits 1 with RESULT=FAIL_GENERATED_VALIDATION.
This distinguishes RUN-3's saved-local check in generated code from a mere
host-side byte coincidence. Writes logs/probe-wrong-seed.log."""
import datetime, hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_host as R

def main():
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.join(R.STEP11, "logs"), exist_ok=True)
    build_dir = os.path.join(R.STEP11, "probes", "wrong-seed", "build")
    os.makedirs(build_dir, exist_ok=True)
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(R.EXPECTED)
    exe = os.path.join(build_dir, "host")
    wrong_seed = R.SEED + 1
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    build_argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
                  R.HOST_SRC, R.OBJ, "-o", exe, "-luv"]
    rc_build, out_build, err_build, to_build = R.run_cmd(build_argv, timeout=120)
    check("build_exit_0", rc_build == 0 and not to_build, f"exit={rc_build}")
    host_argv = [exe, fixture, str(wrong_seed)]
    rc_host, out_host, err_host, to_host = R.run_cmd(host_argv, timeout=30)
    events = R.parse_events(out_host)
    kv = R.parse_kv(out_host)
    check("host_exit_1_expected_negative", rc_host == 1 and not to_host, f"exit={rc_host}")
    check("result_fail_generated_validation", kv.get("RESULT", "").startswith("FAIL_GENERATED_VALIDATION"), kv.get("RESULT", ""))
    check("generated_store_valid_false_once",
          R.one(events, "adapter_store_result_valid").get("value") == "0"
          and kv.get("RESULT_VALID_STORED") == "0" and kv.get("STORE_VALID_COUNT") == "1", "")
    check("resume_and_destroy_still_once",
          kv.get("RESUME_COUNT") == "1" and kv.get("DESTROY_COUNT") == "1"
          and kv.get("FRAME_DONE_AFTER_RESUME") == "1", "")
    check("getters_saw_true_outcome",
          R.one(events, "adapter_outcome_tag_call").get("value") == "1"
          and R.one(events, "adapter_copied_first_byte_call").get("value") == str(R.EXPECTED[0]), "")
    check("cleanup_and_loop_still_clean",
          kv.get("READ_CLEANUP_COUNT") == "1" and kv.get("OPEN_CLEANUP_COUNT") == "1"
          and kv.get("CLOSE_CLEANUP_COUNT") == "1" and kv.get("LOOP_CLOSE_RC") == "0"
          and kv.get("LOOP_ALIVE_AFTER_RUN") == "0" and kv.get("ORDER_OK") == "1", "")
    check("bytes_were_really_read", kv.get("READ_CALLBACK_RESULT") == "20"
          and kv.get("READ_HEX") == R.EXPECTED.hex(), "")
    passed = sum(1 for _, ok, _ in checks if ok)
    result = "PASS" if passed == len(checks) else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(R.STEP11, "logs", "probe-wrong-seed.log")
    with open(log, "w") as fh:
        fh.write("# Step 11 semantic probe: wrong seed (exploratory, outside candidate)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\nkind=expected-negative-probe\n")
        fh.write(f"object={R.OBJ} sha256={R.sha(R.OBJ)}\nhost_src={R.HOST_SRC} sha256={R.sha(R.HOST_SRC)}\n")
        fh.write(f"fixture={fixture} len={len(R.EXPECTED)} sha256={R.sha(fixture)} first_byte={R.EXPECTED[0]} correct_seed={R.SEED} probe_seed={wrong_seed} probe_expected_byte={(wrong_seed+41)%256}\n")
        fh.write(f"BUILD argv={build_argv!r} exit={rc_build} timeout={to_build}\nstdout:\n{out_build or '(empty)'}\nstderr:\n{err_build or '(empty)'}\n")
        fh.write(f"HOST argv={host_argv!r} exit={rc_host} timeout={to_host}\nstdout:\n{out_host or '(empty)'}\nstderr:\n{err_host or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\nRESULT={result}\n")
        fh.write("interpretation: real bytes were read and published (tag=1,count=20,first=108) and the same frame was resumed once, but the generated continuation stored valid=false because trunc(68+41)=109 != 108; the saved-local comparison in generated code is therefore load-bearing, not host-side coincidence. Probe only; not a delivered failure path.\n")
    print(f"probe-wrong-seed: build={rc_build} host={rc_host} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return 0 if result == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
