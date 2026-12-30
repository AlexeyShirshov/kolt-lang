#!/usr/bin/env python3
"""Step 18 semantic probe: wrong seed must make the GENERATED
continuation validate false (expected byte != hook first byte),
so a successful confirmed pair cannot be fabricated by the host.
Runs run-001 executables, seed=0, warmup=1, measured=1 on three
cells; host exit 1 is the expected-negative outcome."""
import datetime, hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step18"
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
        m = re.match(r"^([A-Z0-9_]+)=(.*)$", ln.strip())
        if m: kv[m.group(1)] = m.group(2).strip()
    return kv
CASES = [("o0", "direct", "large"), ("o2", "indirect", "small"), ("o2", "indirect", "large")]
def main():
    checks = []
    def ck(name, ok, detail=""): checks.append((name, bool(ok), detail))
    recs = []
    for vn, mode, t in CASES:
        exe = os.path.join(BDIR, f"host-{vn}")
        argv = [exe, "0", "1", "1", mode, t]
        p = subprocess.run(argv, cwd=WT, capture_output=True, text=True, timeout=120)
        recs.append((f"{vn} {mode} {t}", argv, p.returncode, p.stdout, p.stderr))
        kv = parse_kv(p.stdout)
        timing = [parse_tokens(ln) for ln in p.stdout.splitlines() if ln.startswith("TIMING ")]
        P = f"case_{vn}_{mode}_{t}"
        ck(f"{P}_exit1_expected_negative", p.returncode == 1, f"exit={p.returncode}")
        ck(f"{P}_result_fail_no_success", kv.get("RESULT") == "FAIL_HOOK_TIMING_PAIRS" and kv.get("SUCCESSFUL_WARMUP") == "0" and kv.get("SUCCESSFUL_MEASURED") == "0" and kv.get("CONFIRMED_PAIRS_MEASURED") == "0", repr({k: kv.get(k) for k in ("RESULT", "SUCCESSFUL_WARMUP", "SUCCESSFUL_MEASURED", "CONFIRMED_PAIRS_MEASURED")}))
        ck(f"{P}_one_timing_line_ok0", len(timing) == 1 and timing[0].get("ok") == "0" and timing[0].get("phase") == "warmup", repr(timing[:1]))
        if timing:
            d = timing[0]
            exp_word = "8" if t == "large" else "0"
            exp_sum = "1" if t == "large" else "0"
            ck(f"{P}_generated_validate_false_resume_once", d.get("result_valid") == "0" and d.get("done_before") == "0" and d.get("done_after") == "1" and d.get("resume_count") == "1" and d.get("destroy_count") == "1" and d.get("submit_source") == "3" and d.get("live_word_calls") == exp_word and d.get("live_checksum_calls") == exp_sum, repr(d))
        ck(f"{P}_hook_no_libuv", kv.get("LIBUV_CALLED_TOTAL") == "0" and kv.get("READ_CALLBACK_TOTAL") == "0" and kv.get("HOOK_PUBLISH_TOTAL") == "1", "")
    passed = sum(1 for _, ok, _ in checks if ok)
    log = STEP + "/logs/probe-wrongseed-step18.log"
    with open(log, "w") as fh:
        fh.write("# Step 18 wrong-seed semantic probe (expected-negative)\n")
        fh.write(f"recorded_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
        fh.write("rationale=seed=0 -> generated expected=(0+41)&0xff=41 != hook first byte 'h'=104, so generated store_result_valid=false; host must report FAIL with zero confirmed pairs (success not fabricated)\n")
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
