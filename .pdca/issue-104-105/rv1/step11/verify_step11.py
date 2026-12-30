#!/usr/bin/env python3
"""Step 11 independent verifier: re-parses the persisted run/probe logs in
place, recomputes candidate/exe/fixture hashes, and checks source anchors.
Writes its log to argv[1] (default logs/verify-step11.log). Exit 0 iff all pass."""
import datetime, hashlib, os, re, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP11 = WT + "/.pdca/issue-104-105/rv1/step11"
OBJ = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
HOST_SRC = STEP11 + "/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step11-boundary.md"
EXP_OBJ = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXP_GEN = "8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
EXP_POST = "7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
EXP_PLAN = "2c77f32983c21b9ecc10e90b193a125e4fcb5027e2cf40c0ed154bd8122fbae2"
EXPECTED = b"libuv-host-step2-ok\n"

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def host_section(log_text):
    i = log_text.find("\nHOST argv=")
    if i < 0:
        return ""
    j = log_text.find("stdout:\n", i)
    k = log_text.find("\nstderr:\n", j)
    if j < 0 or k < 0:
        return ""
    return log_text[j + len("stdout:\n"):k]

def parse_events(text):
    events = {}
    for ln in text.splitlines():
        if not ln.startswith("EVENT "):
            continue
        d = {}
        for t in ln.split():
            if "=" in t:
                kk, vv = t.split("=", 1)
                d[kk] = vv
        if "name" in d:
            events.setdefault(d["name"], []).append(d)
    return events

def parse_kv(text):
    kv = {}
    for ln in text.splitlines():
        m = re.match(r"^([A-Z_]+)=(.*)$", ln.strip())
        if m:
            kv[m.group(1)] = m.group(2).strip()
    return kv

def one(ev, n):
    return ev.get(n, [{}])[0]

def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(STEP11, "logs", "verify-step11.log")
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))
    # input identity
    check("obj_sha256_accepted", sha(OBJ) == EXP_OBJ, sha(OBJ))
    check("gen_sha256_accepted", sha(GEN) == EXP_GEN, sha(GEN))
    check("post_ir_sha256_accepted", sha(POST) == EXP_POST, sha(POST))
    check("plan_sha256_frozen", sha(PLAN) == EXP_PLAN, sha(PLAN))
    post_text = open(POST).read()
    check("post_ir_generated_validation_anchors",
          "define internal fastcc void @suspend_read.resume" in post_text
          and "%expected5 = add i32 %.reload, 41" in post_text
          and "%expected.byte = trunc i32 %expected5 to i8" in post_text
          and "call void @adapter_store_result_valid" in post_text, "")
    src = open(HOST_SRC).read()
    check("src_suspend_read_call_once", src.count("suspend_read(op->seed") == 1, str(src.count("suspend_read(op->seed")))
    check("src_resume_false_once_destroy_true_once",
          src.count("adapter_resume_or_destroy(op->handle, false)") == 1
          and src.count("adapter_resume_or_destroy(op->handle, true)") == 1, "")
    check("src_uv_fs_read_once_in_adapter_submit",
          src.count("uv_fs_read(op->loop") == 1
          and src.find("extern \"C\" int32_t adapter_submit_read")
          < src.find("uv_fs_read(op->loop")
          < src.find("extern \"C\" void adapter_cleanup_request_once"), "")
    for fn in ("adapter_submit_read", "adapter_cleanup_request_once",
               "adapter_publish_submit_rejected", "adapter_outcome_tag",
               "adapter_outcome_count", "adapter_copied_first_byte",
               "adapter_store_result_valid"):
        check(f"src_defines_{fn}", f"extern \"C\"" in src and fn in src, "")
    check("src_no_fabricated_callback_invocation",
          src.count("on_read(req") == 0 and "co_await" not in src, "")

    chain_names = ["open_submit_returned", "open_callback", "open_cleanup",
                   "suspend_read_call_begin", "adapter_submit_read_begin",
                   "adapter_submit_read_returned", "suspend_read_returned",
                   "yield_confirmed", "read_callback", "read_bytes_copied",
                   "read_cleanup", "outcome_published", "resume_begin",
                   "adapter_outcome_tag_call", "adapter_outcome_count_call",
                   "adapter_copied_first_byte_call", "adapter_store_result_valid",
                   "resume_end", "buffer_reusable_after_completion",
                   "destroy_begin", "destroy_end", "close_submit_returned",
                   "close_callback", "close_cleanup"]
    for rid in ("001", "002", "003"):
        logp = os.path.join(STEP11, "logs", f"run-step11-run-{rid}.log")
        text = open(logp).read()
        out = host_section(text)
        ev = parse_events(out)
        kv = parse_kv(out)
        pfx = f"run{rid}"
        check(f"{pfx}_log_result_pass", "RESULT=PASS" in text and "checks_failed=0" in text, "")
        check(f"{pfx}_host_ok_counts",
              kv.get("RESULT") == "OK" and kv.get("RESUME_COUNT") == "1"
              and kv.get("DESTROY_COUNT") == "1" and kv.get("READ_CALLBACK_COUNT") == "1"
              and kv.get("STORE_VALID_COUNT") == "1" and kv.get("RESULT_VALID_STORED") == "1", "")
        seqs = []
        ok_chain = True
        for n in chain_names:
            lst = ev.get(n, [])
            if len(lst) != 1:
                ok_chain = False
                break
            try:
                seqs.append(int(lst[0]["seq"]))
            except Exception:
                ok_chain = False
                break
        check(f"{pfx}_event_chain_once_strict",
              ok_chain and all(seqs[i] < seqs[i + 1] for i in range(len(seqs) - 1)), str(seqs))
        m = re.search(r"HOST_START loop_owner_tid=(\d+)", out)
        owner = m.group(1) if m else ""
        check(f"{pfx}_loop_owner_threads",
              bool(owner) and all(one(ev, n).get("tid") == owner for n in
                  ("suspend_read_call_begin", "resume_begin", "read_callback",
                   "adapter_store_result_valid", "destroy_begin")), owner)
        handle = one(ev, "suspend_read_returned").get("handle_ptr", "")
        check(f"{pfx}_same_frame_handle",
              bool(handle) and handle not in ("(nil)", "0x0")
              and one(ev, "resume_begin").get("handle_ptr") == handle
              and one(ev, "destroy_begin").get("handle_ptr") == handle
              and kv.get("HANDLE_PTR") == handle, handle)
        check(f"{pfx}_submit_to_return_to_callback_order",
              int(one(ev, "adapter_submit_read_returned")["seq"])
              < int(one(ev, "suspend_read_returned")["seq"])
              < int(one(ev, "yield_confirmed")["seq"])
              < int(one(ev, "read_callback")["seq"]), "")
        # actually read it: seq keys exist only if events present; guarded by chain check above
        check(f"{pfx}_getters_and_store_inside_resume",
              int(one(ev, "resume_begin")["seq"]) < int(one(ev, "adapter_outcome_tag_call")["seq"])
              and int(one(ev, "adapter_copied_first_byte_call")["seq"]) < int(one(ev, "resume_end")["seq"])
              and int(one(ev, "adapter_store_result_valid")["seq"]) < int(one(ev, "resume_end")["seq"])
              and one(ev, "adapter_store_result_valid").get("value") == "1", "")
        check(f"{pfx}_bytes_and_cleanup",
              kv.get("READ_HEX") == EXPECTED.hex()
              and kv.get("READ_CALLBACK_RESULT") == "20"
              and kv.get("OPEN_CLEANUP_COUNT") == "1" and kv.get("READ_CLEANUP_COUNT") == "1"
              and kv.get("CLOSE_CLEANUP_COUNT") == "1" and kv.get("LOOP_CLOSE_RC") == "0", "")
        check(f"{pfx}_exe_symbols_in_log",
              re.search(r"\bT suspend_read\b", text) is not None
              and re.search(r"\bT adapter_resume_or_destroy\b", text) is not None
              and re.search(r"\bT adapter_coro_done\b", text) is not None, "")
        exe = os.path.join(STEP11, "build", f"run-{rid}", "host")
        m2 = re.search(rf"exe={re.escape(exe)} size=(\d+) sha256=([0-9a-f]{{64}})", text)
        check(f"{pfx}_exe_hash_matches_log",
              m2 is not None and int(m2.group(1)) == os.path.getsize(exe) and m2.group(2) == sha(exe), "")
        fx = os.path.join(STEP11, "build", f"run-{rid}", "input.txt")
        check(f"{pfx}_fixture_file", open(fx, "rb").read() == EXPECTED, "")

    # preserved failed attempts
    crash = open(os.path.join(STEP11, "logs", "run-step11-run-000-runner-crash.log")).read()
    check("run000_crash_preserved", "RESULT=FAIL_RUNNER_CRASH" in crash, "")
    first_failed = open(os.path.join(STEP11, "logs", "probe-wrong-seed-first-failed.log")).read()
    check("wrong_seed_first_failed_preserved", "checks_passed=7/8" in first_failed and "RESULT=FAIL" in first_failed, "")
    # wrong-seed probe (final)
    wtext = open(os.path.join(STEP11, "logs", "probe-wrong-seed.log")).read()
    wout = host_section(wtext)
    wev = parse_events(wout); wkv = parse_kv(wout)
    check("probe_wrong_seed_generated_validation_false",
          "checks_passed=8/8" in wtext
          and wkv.get("RESULT_VALID_STORED") == "0"
          and wkv.get("RESULT", "").startswith("FAIL_GENERATED_VALIDATION")
          and wkv.get("RESUME_COUNT") == "1" and wkv.get("READ_CALLBACK_RESULT") == "20", "")
    # asan probe
    atext = open(os.path.join(STEP11, "logs", "probe-asan-step11.log")).read()
    aout = host_section(atext)
    akv = parse_kv(aout)
    a_err_between = atext.split("stderr:\n")[-1] if "stderr:\n" in atext else ""
    check("probe_asan_pass_no_sanitizer_output",
          "checks_passed=5/5" in atext and akv.get("RESULT") == "OK"
          and "AddressSanitizer" not in atext and "LeakSanitizer" not in atext, "")
    # compat
    for nm in ("compat-step11.log", "task-start-compat-step11.log"):
        ct = open(os.path.join(STEP11, "logs", nm)).read()
        check(f"{nm}_pass", "COMPAT_RESULT=PASS" in ct, "")
    passed = sum(1 for _, ok, _ in checks if ok)
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(out_path, "w") as fh:
        fh.write("# Step 11 independent verification (re-parses persisted logs in place)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"host_src={HOST_SRC} sha256={sha(HOST_SRC)}\nobj={OBJ} sha256={sha(OBJ)}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        fh.write(f"RESULT={'PASS' if passed == len(checks) else 'FAIL'}\n")
    print(f"verify-step11: {passed}/{len(checks)} RESULT={'PASS' if passed == len(checks) else 'FAIL'} log={out_path}")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
