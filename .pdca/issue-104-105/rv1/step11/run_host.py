#!/usr/bin/env python3
"""Step 11 runner: build (accepted Step 10 object + src/host.cpp adapter/host,
real libuv) and run the generated coroutine once per run id (001..003).
Each run is recorded separately with exact argv, exits, versions, input
hashes and a candidate-bound check set. Writes logs/run-step11-run-00X.log.
Exit 0 iff all three runs PASS."""
import datetime, hashlib, json, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP11 = WT + "/.pdca/issue-104-105/rv1/step11"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST_SRC = STEP11 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step11-boundary.md"
EXPECTED_OBJ_SHA = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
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
        return -999, (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), \
               (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or ""), True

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
    os.makedirs(os.path.join(STEP11, "logs"), exist_ok=True)
    build_dir = os.path.join(STEP11, "build", f"run-{run_id}")
    os.makedirs(build_dir, exist_ok=True)
    fixture = os.path.join(build_dir, "input.txt")
    with open(fixture, "wb") as fh:
        fh.write(EXPECTED)
    exe = os.path.join(build_dir, "host")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    inputs = {p: sha(p) for p in (OBJ, GEN, POST, HOST_SRC, PLAN)}
    check("accepted_object_sha256", inputs[OBJ] == EXPECTED_OBJ_SHA, inputs[OBJ])
    check("fixture_bytes", len(EXPECTED) == 20 and EXPECTED[0:1] == b"l", f"len={len(EXPECTED)} first={EXPECTED[0]} seed={SEED}")
    check("seed_matches_generated_expected", (SEED + 41) % 256 == EXPECTED[0], f"seed={SEED}")

    # versions / environment (recorded, exits checked where applicable)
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

    host_argv = [exe, fixture, str(SEED)]
    rc_host, out_host, err_host, to_host = run_cmd(host_argv, timeout=30)
    events = parse_events(out_host)
    kv = parse_kv(out_host)
    check("host_exit_0", rc_host == 0 and not to_host, f"exit={rc_host} timeout={to_host}")
    check("host_result_ok", kv.get("RESULT") == "OK", kv.get("RESULT", ""))
    check("libuv_version_1_43_0", "libuv_version=1.43.0" in out_host, "")

    owner = kv.get("LOOP_OWNER_TID", "")
    # HOST_START carries owner tid; parse from line
    m = re.search(r"HOST_START loop_owner_tid=(\d+)", out_host)
    owner = m.group(1) if m else owner
    names = ["open_submit_returned", "open_callback", "open_cleanup",
             "suspend_read_call_begin", "adapter_submit_read_begin",
             "adapter_submit_read_returned", "suspend_read_returned",
             "yield_confirmed", "read_callback", "read_bytes_copied",
             "read_cleanup", "outcome_published", "resume_begin",
             "adapter_outcome_tag_call", "adapter_outcome_count_call",
             "adapter_copied_first_byte_call", "adapter_store_result_valid",
             "resume_end", "buffer_reusable_after_completion",
             "destroy_begin", "destroy_end", "close_submit_returned",
             "close_callback", "close_cleanup"]
    seqs = {n: seq_of(events, n) for n in names}
    check("all_events_present_once",
          all(len(events.get(n, [])) == 1 for n in names),
          str({n: len(events.get(n, [])) for n in names if len(events.get(n, [])) != 1}))
    chain = [seqs[n] for n in names]
    check("event_order_chain_strict",
          all(chain[i] >= 0 and chain[i] < chain[i + 1] for i in range(len(chain) - 1))
          and seqs["suspend_read_call_begin"] < seqs["adapter_submit_read_begin"],
          str(seqs))
    thread_names = ["open_callback", "suspend_read_call_begin",
                    "adapter_submit_read_begin", "adapter_submit_read_returned",
                    "suspend_read_returned", "yield_confirmed", "read_callback",
                    "resume_begin", "adapter_store_result_valid", "resume_end",
                    "destroy_begin", "close_callback"]
    check("all_key_events_on_loop_owner_tid",
          bool(owner) and all(one(events, n).get("tid") == owner for n in thread_names),
          f"owner={owner} tids=" + str({n: one(events, n).get('tid') for n in thread_names}))
    # submit identity
    hs = {}
    m2 = re.search(r"HOST_START .*buffer_ptr=(\S+) read_req_ptr=(\S+)", out_host)
    if m2:
        hs["buffer_ptr"], hs["read_req_ptr"] = m2.group(1), m2.group(2)
    check("submit_is_real_libuv_rc0",
          one(events, "adapter_submit_read_returned").get("rc") == "0"
          and one(events, "adapter_submit_read_returned").get("source") == "LIBUV"
          and kv.get("SUBMIT_RC") == "0" and kv.get("SUBMIT_SOURCE") == "LIBUV", "")
    check("read_callback_same_req_ptr",
          one(events, "read_callback").get("req_ptr") == hs.get("read_req_ptr")
          and one(events, "adapter_submit_read_returned").get("req_ptr") == hs.get("read_req_ptr"), str(hs))
    check("submit_buf_is_host_buffer",
          one(events, "adapter_submit_read_begin").get("buf_is_buffer") == "1"
          and one(events, "adapter_submit_read_begin").get("buf_ptr") == hs.get("buffer_ptr")
          and one(events, "suspend_read_call_begin").get("buf_ptr") == hs.get("buffer_ptr"), "")
    check("seed_passed_to_generated_ramp",
          one(events, "suspend_read_call_begin").get("seed") == str(SEED), "")
    # frame identity + yield + done transitions
    handle = one(events, "suspend_read_returned").get("handle_ptr", "")
    check("frame_handle_nonnull_same_everywhere",
          bool(handle) and handle not in ("(nil)", "0x0", "0")
          and one(events, "yield_confirmed").get("handle_ptr") == handle
          and one(events, "resume_begin").get("handle_ptr") == handle
          and one(events, "resume_end").get("handle_ptr") == handle
          and one(events, "destroy_begin").get("handle_ptr") == handle
          and kv.get("HANDLE_PTR") == handle, handle)
    check("yield_done_transitions",
          one(events, "suspend_read_returned").get("done") == "0"
          and one(events, "resume_end").get("done") == "1"
          and kv.get("FRAME_DONE_BEFORE_RESUME") == "0"
          and kv.get("FRAME_DONE_AFTER_RESUME") == "1"
          and kv.get("YIELD_CONFIRMED") == "1", "")
    # outcome publication + generated validation inside the single resume
    check("outcome_published_success",
          one(events, "outcome_published").get("tag") == "1"
          and one(events, "outcome_published").get("count") == "20"
          and one(events, "outcome_published").get("first_byte") == str(EXPECTED[0]), "")
    check("getters_inside_single_resume",
          one(events, "adapter_outcome_tag_call").get("value") == "1"
          and one(events, "adapter_outcome_count_call").get("value") == "20"
          and one(events, "adapter_copied_first_byte_call").get("value") == str(EXPECTED[0])
          and seqs["resume_begin"] < seqs["adapter_outcome_tag_call"] < seqs["resume_end"]
          and seqs["resume_begin"] < seqs["adapter_store_result_valid"] < seqs["resume_end"], "")
    check("generated_store_result_valid_true_once",
          one(events, "adapter_store_result_valid").get("value") == "1"
          and kv.get("RESULT_VALID_STORED") == "1"
          and kv.get("STORE_VALID_COUNT") == "1", "")
    check("read_bytes_exact",
          kv.get("READ_CALLBACK_RESULT") == "20" and kv.get("READ_N") == "20"
          and kv.get("COPIED_COUNT") == "20"
          and kv.get("READ_HEX") == EXPECTED.hex(), kv.get("READ_HEX", ""))
    check("exactly_once_counts",
          kv.get("READ_CALLBACK_COUNT") == "1" and kv.get("RESUME_COUNT") == "1"
          and kv.get("DESTROY_COUNT") == "1" and kv.get("OPEN_CLEANUP_COUNT") == "1"
          and kv.get("READ_CLEANUP_COUNT") == "1" and kv.get("CLOSE_CLEANUP_COUNT") == "1"
          and kv.get("CLOSE_CALLBACK_COUNT") == "1"
          and kv.get("GENERATED_CLEANUP_CALLS") == "0"
          and kv.get("PUBLISH_REJECTED_CALLS") == "0"
          and kv.get("TAG_GETTER_CALLS") == "1" and kv.get("COUNT_GETTER_CALLS") == "1"
          and kv.get("FIRST_GETTER_CALLS") == "1", "")
    check("buffer_reuse_after_cleanup_and_resume",
          seqs["buffer_reusable_after_completion"] > seqs["read_cleanup"]
          and seqs["buffer_reusable_after_completion"] > seqs["resume_end"]
          and kv.get("BUFFER_REUSABLE_AFTER_COMPLETION") == "1", "")
    check("close_after_destroy",
          one(events, "close_submit_returned").get("rc") == "0"
          and one(events, "close_callback").get("result") == "0"
          and seqs["close_submit_returned"] > seqs["destroy_end"]
          and seqs["close_callback"] > seqs["close_submit_returned"], "")
    check("loop_clean_close",
          kv.get("ORDER_OK") == "1" and kv.get("LOOP_ALIVE_AFTER_RUN") == "0"
          and kv.get("LOOP_CLOSE_RC") == "0" and kv.get("UV_RUN_RC") == "0", "")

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
          out_top.strip() == WT and out_head.strip() == "58bca482b469d0e58052be8b274abf2d73dfb277"
          and out_branch.strip() == "experiment/104-105-native-async", "")

    passed = sum(1 for _, ok, _ in checks if ok)
    failed = len(checks) - passed
    result = "PASS" if failed == 0 else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP11, "logs", f"run-step11-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 11 run {run_id}: accepted object + adapter/host, real uv_fs_read through generated coroutine\n")
        fh.write(f"run_id=step11-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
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
        fh.write(f"HOST argv={host_argv!r} exit={rc_host} timeout={to_host}\nstdout:\n{out_host or '(empty)'}\nstderr:\n{err_host or '(empty)'}\n")
        fh.write(f"INSPECT llvm-nm -g --defined-only exit={rc_nm} timeout={to_nm}\nstdout:\n{out_nm or '(empty)'}\nstderr:\n{err_nm or '(empty)'}\n")
        fh.write(f"INSPECT llvm-nm -u exit={rc_nm2}\nstdout:\n{out_nm2 or '(empty)'}\nstderr:\n{err_nm2 or '(empty)'}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={failed}\n")
        fh.write(f"RESULT={result}\n")
    print(f"run-{run_id}: exit build={rc_build} host={rc_host} checks={passed}/{len(checks)} RESULT={result} log={log}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
