#!/usr/bin/env python3
"""Step 19 semantic probe: wrong seed must make the GENERATED
continuation validate false (expected byte != hook first byte),
so a successful confirmed pair cannot be fabricated by the host.
Runs run-001 executables, seed=0, warmup=1, measured=1 on three
cells; host exit 1 is the expected-negative outcome. The single
iteration still executes entry/resume/destroy, so its three phase
depths are checked against the static chain values for the cell."""
import datetime, hashlib, os, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step19"
BDIR = STEP + "/build/run-001"
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def parse_tokens(ln):
    d = {}
    for t in ln.split():
        if "=" in t:
            k, v = t.split("=", 1); d[k] = v
    return d
def parse_kv(text):
    kv = {}
    for ln in text.splitlines():
        m = re_match(ln)
        if m: kv[m.group(1)] = m.group(2).strip()
    return kv
import re
def re_match(ln):
    return re.match(r"^([A-Z0-9_]+)=(.*)$", ln.strip())
# (variant, mode, target, entry_depth, resume_depth, destroy_depth)
CASES = [("o0", "direct", "large", 88, 120, 120),
         ("o2", "indirect", "small", 72, 56, 8),
         ("o2", "indirect", "large", 72, 120, 8)]
def main():
    checks = []
    def ck(name, ok, detail=""): checks.append((name, bool(ok), detail))
    recs = []
    for vn, mode, t, ed, rd, dd in CASES:
        exe = os.path.join(BDIR, f"host-{vn}")
        argv = [exe, "0", "1", "1", mode, t]
        p = subprocess.run(argv, cwd=WT, capture_output=True, text=True, timeout=120)
        recs.append((f"{vn} {mode} {t}", argv, p.returncode, p.stdout, p.stderr))
        kv = parse_kv(p.stdout)
        stack = [parse_tokens(ln) for ln in p.stdout.splitlines() if ln.startswith("STACK ")]
        P = f"case_{vn}_{mode}_{t}"
        ck(f"{P}_exit1_expected_negative", p.returncode == 1, f"exit={p.returncode}")
        ck(f"{P}_result_fail_no_success", kv.get("RESULT") == "FAIL_HOOK_STACK_PAIRS" and kv.get("SUCCESSFUL_WARMUP") == "0" and kv.get("SUCCESSFUL_MEASURED") == "0" and kv.get("CONFIRMED_PAIRS_MEASURED") == "0", repr({k: kv.get(k) for k in ("RESULT", "SUCCESSFUL_WARMUP", "SUCCESSFUL_MEASURED", "CONFIRMED_PAIRS_MEASURED")}))
        ck(f"{P}_one_stack_line_ok0", len(stack) == 1 and stack[0].get("ok") == "0" and stack[0].get("phase") == "warmup", repr(stack[:1]))
        if stack:
            d = stack[0]
            exp_word = "8" if t == "large" else "0"
            exp_sum = "1" if t == "large" else "0"
            ck(f"{P}_generated_validate_false_resume_once", d.get("result_valid") == "0" and d.get("done_before") == "0" and d.get("done_after") == "1" and d.get("resume_count") == "1" and d.get("destroy_count") == "1" and d.get("submit_source") == "3" and d.get("live_word_calls") == exp_word and d.get("live_checksum_calls") == exp_sum, repr(d))
            ck(f"{P}_depths_equal_static_points_ok", d.get("entry_depth") == str(ed) and d.get("resume_depth") == str(rd) and d.get("destroy_depth") == str(dd) and d.get("points_ok") == "1", f"depths={d.get('entry_depth')}/{d.get('resume_depth')}/{d.get('destroy_depth')} expected={ed}/{rd}/{dd} points_ok={d.get('points_ok')}")
        exp_word_total = "8" if t == "large" else "0"
        exp_sum_total = "1" if t == "large" else "0"
        ck(f"{P}_hook_no_libuv_point_counts", kv.get("LIBUV_CALLED_TOTAL") == "0" and kv.get("READ_CALLBACK_TOTAL") == "0" and kv.get("HOOK_SUBMIT_TOTAL") == "1" and kv.get("HOOK_PUBLISH_TOTAL") == "1" and kv.get("POINT_COUNT_MALLOC_WRAP") == "1" and kv.get("POINT_COUNT_FREE_WRAP") == "1" and kv.get("POINT_COUNT_SUBMIT") == "1" and kv.get("POINT_COUNT_LIVE_WORD") == exp_word_total and kv.get("POINT_COUNT_LIVE_CHECKSUM") == exp_sum_total and kv.get("POINT_COUNT_TAG") == "1" and kv.get("POINT_COUNT_COUNT") == "1" and kv.get("POINT_COUNT_FIRST") == "1" and kv.get("POINT_COUNT_STORE") == "1" and kv.get("POINT_COUNT_CLEANUP_ONCE") == "0" and kv.get("POINT_COUNT_PUBLISH_REJECTED") == "0", repr({k: kv.get(k) for k in ("POINT_COUNT_MALLOC_WRAP", "POINT_COUNT_FREE_WRAP", "POINT_COUNT_LIVE_WORD", "POINT_COUNT_LIVE_CHECKSUM", "HOOK_SUBMIT_TOTAL")}))
    passed = sum(1 for _, ok, _ in checks if ok)
    log = STEP + "/logs/probe-wrongseed-step19.log"
    with open(log, "w") as fh:
        fh.write("# Step 19 wrong-seed semantic probe (expected-negative)\n")
        fh.write(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
        fh.write("rationale=seed=0 -> generated expected=(0+41)&0xff=41 != hook first byte 'h'=104, so generated store_result_valid=false; host must report FAIL with zero confirmed pairs (success not fabricated); entry/resume/destroy still execute once, depths checked against the static chain for the cell\n")
        for vn in ("o0", "o2"):
            fh.write(f"exe host-{vn} sha256={sha(os.path.join(BDIR, f'host-{vn}'))}\n")
        fh.write("checks:\n")
        for n, ok, d in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {n} {d}\n")
        fh.write(f"checks_passed={passed}/{len(checks)}\n")
        fh.write("--- command records ---\n")
        for label, argv, rc, o, e in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={'PASS' if passed == len(checks) else 'FAIL'}\n")
    print(f"probe checks={passed}/{len(checks)} log={log}")
    for n, ok, d in checks:
        if not ok: print("FAIL", n, d)
    return 0 if passed == len(checks) else 1
if __name__ == "__main__":
    sys.exit(main())
