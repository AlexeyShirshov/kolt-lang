#!/usr/bin/env python3
"""Step 12 runner: build (accepted Step 10 object + Step 12 successor
adapter/host, real libuv) once per run id (001..003), then per run:
  (a) reject invocation [--inject-read-submit-failure]: injected UV_EINVAL
      at adapter_submit_read (no libuv call), handled by the GENERATED
      submit.rejected branch; host must exit 1 expected-negative with
      exactly one terminal failure, final-suspend done at ramp return,
      no read callback, no resume;
  (b) success control invocation (no flag, seed=67): the Step 11 success
      path preserved in the same binary; host must exit 0 RESULT=OK.
Each run recorded separately with exact argv, exits, versions, input
hashes and a candidate-bound check set. Writes logs/run-step12-run-00X.log.
Exit 0 iff all three runs PASS."""
import datetime, hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP12 = WT + "/.pdca/issue-104-105/rv1/step12"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST11 = WT + "/.pdca/issue-104-105/rv1/step11/src/host.cpp"
HOST_SRC = STEP12 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step12-boundary.md"
EXPECTED_OBJ_SHA = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXPECTED_HEAD = "f6abf62f592da1db4dcd8d1cca9b652aaf845290"
EXPECTED = b"libuv-host-step2-ok\n"
SEED = EXPECTED[0] - 41  # generated continuation recomputes trunc(seed+41)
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
    os.makedirs(os.path.join(STEP12, "logs"), exist_ok=True)
    build_dir = os.path.join(STEP12, "build", f"run-{run_id}")
    os.makedirs(build_dir, exist_ok=True)
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(EXPECTED)
    exe = os.path.join(build_dir, "host")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    inputs = {p: sha(p) for p in (OBJ, GEN, POST, HOST11, HOST_SRC, PLAN)}
    check("accepted_object_sha256", inputs[OBJ] == EXPECTED_OBJ_SHA, inputs[OBJ])
    check("fixture_bytes", len(EXPECTED) == 20 and EXPECTED[0:1] == b"l", f"len={len(EXPECTED)} first={EXPECTED[0]} seed={SEED}")
    check("seed_matches_generated_expected", (SEED + 41) % 256 == EXPECTED[0], f"seed={SEED}")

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

    # ---- (a) reject invocation (injected submit failure) ----
    rej_argv = [exe, fixture, str(SEED), "--inject-read-submit-failure"]
    rc_rej, out_rej, err_rej, to_rej = run_cmd(rej_argv, timeout=30)
    ev = parse_events(out_rej)
    kv = parse_kv(out_rej)
    def rc_ok(name, ok, detail=""): check("rej_" + name, ok, detail)
    rc_ok("host_exit_1_expected_negative", rc_rej == 1 and not to_rej, f"exit={rc_rej} timeout={to_rej}")
    rc_ok("result_rejected_from_generated", kv.get("RESULT", "").startswith("FAIL_SUBMIT_REJECTED_FROM_GENERATED"), kv.get("RESULT", ""))
    rc_ok("libuv_version_1_43_0", "libuv_version=1.43.0" in out_rej, "")
    rc_ok("injected_status_precise_not_libuv",
          one(ev, "adapter_submit_read_returned").get("rc") == "-22"
          and one(ev, "adapter_submit_read_returned").get("source") == "INJECTED"
          and one(ev, "adapter_submit_read_returned").get("libuv_called") == "0"
          and kv.get("SUBMIT_SOURCE") == "INJECTED" and kv.get("SUBMIT_RC") == "-22"
          and kv.get("INJECTED_RC") == "-22" and kv.get("LIBUV_RC") == "NOT_CALLED", "")
    m = re.search(r"HOST_START loop_owner_tid=(\d+)", out_rej)
    owner = m.group(1) if m else ""
    hs = {}
    m2 = re.search(r"HOST_START .*buffer_ptr=(\S+) read_req_ptr=(\S+)", out_rej)
    if m2:
        hs["buffer_ptr"], hs["read_req_ptr"] = m2.group(1), m2.group(2)
    rej_chain = ["open_submit_returned", "open_callback", "open_cleanup",
                 "suspend_read_call_begin", "adapter_submit_read_begin",
                 "adapter_submit_read_returned",
                 "adapter_cleanup_request_once_from_generated", "read_cleanup",
                 "adapter_publish_submit_rejected_from_generated",
                 "adapter_store_result_valid", "suspend_read_returned",
                 "terminal_submit_rejected_detected", "destroy_begin",
                 "destroy_end", "buffer_reusable_after_completion",
                 "close_submit_returned", "close_callback", "close_cleanup"]
    rseqs = {n: seq_of(ev, n) for n in rej_chain}
    rc_ok("rej_events_present_once",
          all(len(ev.get(n, [])) == 1 for n in rej_chain),
          str({n: len(ev.get(n, [])) for n in rej_chain if len(ev.get(n, [])) != 1}))
    rc_ok("rej_order_chain_strict",
          all(rseqs[n] >= 0 for n in rej_chain)
          and all(rseqs[rej_chain[i]] < rseqs[rej_chain[i + 1]] for i in range(len(rej_chain) - 1))
          and rseqs["suspend_read_call_begin"] < rseqs["adapter_submit_read_begin"], str(rseqs))
    rc_ok("generated_branch_inside_ramp_before_host_regains_control",
          rseqs["adapter_submit_read_returned"] < rseqs["adapter_cleanup_request_once_from_generated"]
          and rseqs["adapter_cleanup_request_once_from_generated"] < rseqs["adapter_publish_submit_rejected_from_generated"]
          and rseqs["adapter_publish_submit_rejected_from_generated"] < rseqs["adapter_store_result_valid"]
          and rseqs["adapter_store_result_valid"] < rseqs["suspend_read_returned"]
          and one(ev, "adapter_publish_submit_rejected_from_generated").get("rc") == "-22"
          and one(ev, "adapter_store_result_valid").get("value") == "0"
          and one(ev, "adapter_cleanup_request_once_from_generated").get("call_count") == "1", "")
    rc_ok("generated_counts_exactly_once",
          kv.get("GENERATED_CLEANUP_CALLS") == "1" and kv.get("PUBLISH_REJECTED_CALLS") == "1"
          and kv.get("PUBLISH_REJECTED_RC") == "-22" and kv.get("READ_CLEANUP_COUNT") == "1"
          and kv.get("STORE_VALID_COUNT") == "1" and kv.get("RESULT_VALID_STORED") == "0", "")
    rc_ok("final_suspend_distinguished_from_pending",
          one(ev, "suspend_read_returned").get("done") == "1"
          and kv.get("FRAME_DONE_AT_RAMP_RETURN") == "1"
          and kv.get("FRAME_DONE_BEFORE_RESUME") == "1"
          and kv.get("YIELD_CONFIRMED") == "0" and "yield_confirmed" not in ev
          and kv.get("TERMINAL_REJECT_DETECTED") == "1"
          and one(ev, "terminal_submit_rejected_detected").get("done") == "1"
          and one(ev, "terminal_submit_rejected_detected").get("yield_confirmed") == "0", "")
    rc_ok("no_read_callback_no_resume_no_getters",
          kv.get("READ_CALLBACK_COUNT") == "0" and kv.get("RESUME_COUNT") == "0"
          and kv.get("TAG_GETTER_CALLS") == "0" and kv.get("COUNT_GETTER_CALLS") == "0"
          and kv.get("FIRST_GETTER_CALLS") == "0"
          and "read_callback" not in ev and "resume_begin" not in ev
          and "adapter_outcome_tag_call" not in ev
          and "adapter_outcome_count_call" not in ev
          and "adapter_copied_first_byte_call" not in ev, "")
    rc_ok("exactly_one_failure_no_success_bytes",
          kv.get("OUTCOME_TAG") == "0" and kv.get("COPIED_COUNT") == "0"
          and kv.get("READ_N") == "-1" and kv.get("READ_HEX", "x") == ""
          and kv.get("FRAME_DONE_AFTER_RESUME") == "0"
          and sum(1 for ln in out_rej.splitlines() if ln.startswith("RESULT=")) == 1, "")
    handle = one(ev, "suspend_read_returned").get("handle_ptr", "")
    rc_ok("same_frame_handle_everywhere",
          bool(handle) and handle not in ("(nil)", "0x0", "0")
          and one(ev, "terminal_submit_rejected_detected").get("handle_ptr") == handle
          and one(ev, "destroy_begin").get("handle_ptr") == handle
          and kv.get("HANDLE_PTR") == handle, handle)
    rc_ok("destroy_exactly_once_after_terminal",
          kv.get("DESTROY_COUNT") == "1"
          and one(ev, "destroy_begin").get("done") == "1"
          and rseqs["destroy_begin"] > rseqs["terminal_submit_rejected_detected"]
          and rseqs["destroy_end"] > rseqs["destroy_begin"], "")
    rc_ok("buffer_reuse_after_cleanup_and_destroy",
          rseqs["buffer_reusable_after_completion"] > rseqs["destroy_end"]
          and rseqs["buffer_reusable_after_completion"] > rseqs["read_cleanup"]
          and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
    rc_ok("cleanups_exactly_once",
          kv.get("OPEN_CLEANUP_COUNT") == "1" and kv.get("CLOSE_CLEANUP_COUNT") == "1"
          and kv.get("CLOSE_CALLBACK_COUNT") == "1", "")
    rc_ok("close_after_destroy_and_loop_drained_by_close_not_timeout",
          one(ev, "close_submit_returned").get("rc") == "0"
          and one(ev, "close_callback").get("result") == "0"
          and rseqs["close_submit_returned"] > rseqs["destroy_end"]
          and kv.get("ORDER_OK") == "1" and kv.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and kv.get("LOOP_CLOSE_RC") == "0" and kv.get("UV_RUN_RC") == "0"
          and not to_rej, "")
    thread_names = ["adapter_submit_read_begin", "adapter_submit_read_returned",
                    "adapter_cleanup_request_once_from_generated", "read_cleanup",
                    "adapter_publish_submit_rejected_from_generated",
                    "adapter_store_result_valid", "suspend_read_returned",
                    "terminal_submit_rejected_detected", "destroy_begin",
                    "close_callback"]
    rc_ok("all_key_events_on_loop_owner_tid",
          bool(owner) and all(one(ev, n).get("tid") == owner for n in thread_names),
          f"owner={owner}")
    rc_ok("submit_buf_is_host_buffer_and_req_identity",
          one(ev, "adapter_submit_read_begin").get("buf_is_buffer") == "1"
          and one(ev, "adapter_submit_read_begin").get("buf_ptr") == hs.get("buffer_ptr")
          and one(ev, "adapter_submit_read_returned").get("req_ptr") == hs.get("read_req_ptr")
          and one(ev, "suspend_read_call_begin").get("seed") == str(SEED), str(hs))
    rc_ok("mode_is_injected_reject",
          kv.get("MODE") == "native_reject_generated_coroutine_injected_submit", kv.get("MODE", ""))

    # ---- (b) success control invocation (same binary, no flag) ----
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
          and skv.get("GENERATED_CLEANUP_CALLS") == "0"
          and skv.get("PUBLISH_REJECTED_CALLS") == "0", "")
    sc_ok("order_and_loop_clean",
          skv.get("ORDER_OK") == "1" and skv.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and skv.get("LOOP_CLOSE_RC") == "0", "")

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
    log = os.path.join(STEP12, "logs", f"run-step12-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 12 run {run_id}: accepted object + successor adapter/host; injected submit rejection inside generated coroutine + same-binary success control\n")
        fh.write(f"run_id=step12-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"worktree={WT} (git rev-parse --show-toplevel exit {rc_top}: {out_top.strip()})\n")
        fh.write(f"head={out_head.strip()} (exit {rc_head}) branch={out_branch.strip()} (exit {rc_branch})\n")
        fh.write(f"gpp_version={gpp_first!r} (exit {rc_gpp})\nuname_m={out_uname.strip()!r} (exit {rc_uname})\n")
        fh.write(f"llvm_config_version={out_lc.strip()!r} (exit {rc_lc}) llvm_bin={KIT_BIN} LD_LIBRARY_PATH={LD}\n")
        fh.write("input_sha256:\n")
        for p, d in inputs.items():
            fh.write(f"  {p} sha256={d}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={sha(fixture)} hex={EXPECTED.hex()} seed={SEED} expected_byte={EXPECTED[0]}\n")
        fh.write(f"BUILD argv={build_argv!r} exit={rc_build} timeout={to_build}\nstdout:\n{out_build or '(empty)'}\nstderr:\n{err_build or '(empty)'}\n")
        fh.write(f"exe={exe} size={exe_size} sha256={exe_sha}\n")
        fh.write(f"HOST_REJECT argv={rej_argv!r} exit={rc_rej} timeout={to_rej} kind=expected-negative-injected-reject\nstdout:\n{out_rej or '(empty)'}\nstderr:\n{err_rej or '(empty)'}\n")
        fh.write(f"HOST_SUCCESS argv={suc_argv!r} exit={rc_suc} timeout={to_suc} kind=success-control-same-binary\nstdout:\n{out_suc or '(empty)'}\nstderr:\n{err_suc or '(empty)'}\n")
        fh.write(f"INSPECT llvm-nm -g --defined-only exit={rc_nm} timeout={to_nm}\nstdout:\n{out_nm or '(empty)'}\nstderr:\n{err_nm or '(empty)'}\n")
        fh.write(f"INSPECT llvm-nm -u exit={rc_nm2}\nstdout:\n{out_nm2 or '(empty)'}\nstderr:\n{err_nm2 or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={failed}\n")
        fh.write(f"RESULT={result}\n")
    print(f"run-{run_id}: exit build={rc_build} reject={rc_rej} success={rc_suc} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
