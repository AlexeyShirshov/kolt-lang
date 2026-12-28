#!/usr/bin/env python3
"""Step 20 semantic probes (expected-negative / positive controls).

1. worker-positive-control: a spawned thread mallocs during the
   INFLIGHT stage under alloctrace -> both events observed with a
   non-loop tid. Proves worker-thread coverage of the mechanism.
2. wrong-seed: seed=0 on run-001 host20 -> host exit 1, no successful
   iteration, but the frame allocation is still observed (40 bytes).
3. no-preload: host20 without LD_PRELOAD -> host exit 0, RESULT OK,
   trace file absent. Proves absence of a trace is unobservable,
   never a measured zero.
Protocol exit 0 iff every probe expectation holds."""
import datetime, hashlib, os, re, struct, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step20"
RUN1 = STEP + "/build/run-001"
HOST = RUN1 + "/host20"
FIXTURE = RUN1 + "/input.txt"
ALLOC_SRC = STEP + "/src/alloctrace.c"
WORKER_SRC = STEP + "/probes/worker_probe.cpp"
SO = STEP + "/probes/alloctrace.so"
WEXE = STEP + "/probes/worker_probe"
FMT = "<QIIQQQQqIIQQQQQ32s"; SZ = struct.calcsize(FMT)
MARK = {2: "ITER_BEGIN", 3: "SUBMIT_BEGIN", 4: "SUBMIT_END", 5: "RAMP_RETURN",
        6: "YIELD", 7: "CALLBACK_BEGIN", 15: "ITER_COMPLETE", 16: "HOST_END"}

def sha(p):
    try: return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def run(argv, env_extra=None, timeout=120):
    env = dict(os.environ); env.pop("LD_PRELOAD", None); env.pop("ALLOC_TRACE_PATH", None)
    env.pop("LD_LIBRARY_PATH", None)
    if env_extra: env.update(env_extra)
    p = subprocess.run(argv, cwd=WT, capture_output=True, text=True, env=env, timeout=timeout)
    return p.returncode, p.stdout, p.stderr
def parse_trace(path):
    data = open(path, "rb").read(); recs = []
    for off in range(0, len(data) - SZ + 1, SZ):
        (seq, kind, func, size, ptr, oldptr, tid, it, stage, mark, a1, a2, c0, c1, c2, mod) = \
            struct.unpack_from(FMT, data, off)
        recs.append({"seq": seq, "kind": kind, "func": func, "size": size, "ptr": ptr,
                     "tid": tid, "iter": it, "stage": stage, "mark": mark, "a1": a1, "a2": a2})
    return recs
def kv(text):
    d = {}
    for ln in text.splitlines():
        m = re.match(r"^([A-Z0-9_]+)=(.*)$", ln.strip())
        if m: d[m.group(1)] = m.group(2).strip()
    return d

def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks = []; recs = []
    def check(name, ok, detail=""): checks.append((name, bool(ok), detail))
    def rec(label, argv, env_extra, timeout=120):
        rc, o, e = run(argv, env_extra, timeout)
        recs.append((label, argv, rc, o, e)); return rc, o, e
    check("inputs_exist", all(os.path.exists(p) for p in (HOST, FIXTURE, ALLOC_SRC, WORKER_SRC)),
          f"host={sha(HOST)[:12]} alloc_src={sha(ALLOC_SRC)[:12]}")
    rc, o, e = rec("build alloctrace.so (probe copy)",
                   ["gcc", "-O2", "-g", "-fPIC", "-shared", "-fno-omit-frame-pointer", "-Wall", "-Wextra", "-Werror", ALLOC_SRC, "-o", SO, "-ldl", "-lpthread"], None, 180)
    check("probe_so_build_exit0", rc == 0, f"exit={rc} {e[:160]}")
    rc, o, e = rec("build worker_probe", ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", WORKER_SRC, "-o", WEXE, "-lpthread"], None, 180)
    check("worker_probe_build_exit0", rc == 0, f"exit={rc} {e[:160]}")
    # --- 1. worker positive control ---
    wtrace = STEP + "/probes/worker-trace.bin"
    if os.path.exists(wtrace): os.remove(wtrace)
    rc, o, e = rec("worker_probe run", [WEXE], {"LD_PRELOAD": SO, "ALLOC_TRACE_PATH": wtrace})
    wkv = kv(o)
    check("worker_probe_exit0", rc == 0, f"exit={rc}")
    wtid = int(wkv.get("WORKER_TID", -1)) if wkv.get("WORKER_TID", "").lstrip("-").isdigit() else -1
    check("worker_probe_prints", wtid > 0 and wkv.get("P1_SET") == "1" and wkv.get("P2_SET") == "1", repr(wkv))
    if os.path.exists(wtrace):
        wrecs = parse_trace(wtrace)
        loop_tids = {r["tid"] for r in wrecs if r["kind"] == 3}
        wallocs = [r for r in wrecs if r["kind"] == 1 and r["size"] in (1234, 77)]
        check("worker_allocs_observed_offloop", len(wallocs) == 2 and all(r["tid"] == wtid and r["tid"] not in loop_tids for r in wallocs),
              f"allocs={[(r['size'], r['tid']) for r in wallocs]} worker={wtid} mark_tids={sorted(loop_tids)}")
        check("worker_allocs_inflight_iter0", all(r["stage"] == 2 and r["iter"] == 0 for r in wallocs),
              repr([(r["stage"], r["iter"]) for r in wallocs]))
    else:
        check("worker_trace_exists", False, "missing")
    # --- 2. wrong seed (expected-negative) ---
    strace = STEP + "/probes/wrongseed-trace.bin"
    if os.path.exists(strace): os.remove(strace)
    rc, o, e = rec("wrongseed host20 seed=0", [HOST, FIXTURE, "0", "1", "1"],
                   {"LD_PRELOAD": SO, "ALLOC_TRACE_PATH": strace})
    skv = kv(o)
    check("wrongseed_host_exit1_expected_negative", rc == 1, f"exit={rc}")
    check("wrongseed_result_fail", skv.get("RESULT") == "FAIL_MEASURED_REPEATED_READS" and skv.get("SUCCESSFUL_READS_TOTAL") == "0", repr({k: skv.get(k) for k in ("RESULT", "SUCCESSFUL_READS_TOTAL")}))
    if os.path.exists(strace):
        srecs = parse_trace(strace)
        completes = [r for r in srecs if r["kind"] == 3 and MARK.get(r["mark"]) == "ITER_COMPLETE"]
        ramp = [r for r in srecs if r["kind"] == 3 and MARK.get(r["mark"]) == "RAMP_RETURN"]
        h = ramp[0]["a1"] if ramp else 0
        frames = [r for r in srecs if r["kind"] == 1 and r["size"] == 40 and r["ptr"] == h]
        check("wrongseed_iteration_not_ok", len(completes) == 1 and (completes[0]["a2"] & 1) == 0, repr([(r["a1"], r["a2"]) for r in completes]))
        check("wrongseed_frame_alloc_still_observed", len(frames) == 1, f"frames={len(frames)} handle={h:x}")
    else:
        check("wrongseed_trace_exists", False, "missing")
    # --- 3. no preload: unobservable != zero ---
    npath = STEP + "/probes/noload-trace.bin"
    if os.path.exists(npath): os.remove(npath)
    rc, o, e = rec("host20 without preload", [HOST, FIXTURE, "67", "2", "3"], None)
    nkv = kv(o)
    check("noload_host_exit0_ok", rc == 0 and nkv.get("RESULT") == "OK" and nkv.get("SUCCESSFUL_MEASURED_READS") == "3", f"exit={rc} result={nkv.get('RESULT')}")
    check("noload_trace_absent_means_unobservable_not_zero", not os.path.exists(npath) and nkv.get("TRACE_PRESENT") == "0", f"trace_exists={os.path.exists(npath)} present={nkv.get('TRACE_PRESENT')}")
    failed = [c for c in checks if not c[1]]
    log = STEP + "/logs/probe-semantics-step20.log"
    with open(log, "w") as fh:
        fh.write("# Step 20 semantic probes (worker positive control / wrong-seed expected-negative / no-preload unobservable)\n")
        fh.write(f"recorded_utc={now}\nhost20={HOST} sha256={sha(HOST)}\nalloctrace_so_probe={SO} sha256={sha(SO)}\nworker_probe={WEXE}\n")
        fh.write("checks:\n")
        for name, ok, detail in checks: fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={len(checks)-len(failed)}/{len(checks)}\n--- command records ---\n")
        for label, argv, rc2, o, e in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc2}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={'PASS' if not failed else 'FAIL'}\n")
    print(f"semantics: {len(checks)-len(failed)}/{len(checks)} RESULT={'PASS' if not failed else 'FAIL'} log={log}")
    for name, ok, detail in checks:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {detail}")
    return 0 if not failed else 1

if __name__ == "__main__":
    sys.exit(main())
