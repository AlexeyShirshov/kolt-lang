#!/usr/bin/env python3
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/run_step38.py"
t=open(P,encoding="utf-8").read()
t=t.replace('WARMUP = "200"\nBATCHES = "5"\nBATCH_SIZE = "1000"','PROCESSES_PER_MODE = 200\nCOST_DIR = "cost-runs"')
start=t.index("    # --- quiet repeated-operation cost series on the same library ---")
end=t.index("    # --- tampered / missing descriptor rejections (semantic probes) ---")
new=r'''    # --- quiet single-operation-per-process cost series on the same library ---
    # Accepted bridge envelope: one token cycle per process (step28 limit;
    # first in-process loop attempt preserved in logs/first-failed-loop/).
    cost_dir = os.path.join(LOGS, COST_DIR)
    os.makedirs(cost_dir, exist_ok=True)
    series = [
        ("await-completed", COST_COMPLETED_HOST,
         "completed fixture: generated caller over already-completed Task<int> (Task.FromResult(35)); no suspension/registration; seed=7 result 42; 30 obtain warmups + direct callback warmups before snapshot, excluded"),
        ("await-pending", COST_PENDING_HOST,
         "pending fixture (TCS gate): generated caller suspends genuinely on loop-owner A, ack, gate completes 35, direct CLR continuation->native trampoline resume on pool thread; seed=7 result 42; warmup as above, excluded"),
        ("obtain-completed", COST_COMPLETED_HOST,
         "obtain-only baseline, completed fixture: generated obtainTask + host-internal release; comparable obtaining segment"),
        ("obtain-pending", COST_PENDING_HOST,
         "obtain-only baseline, pending fixture: generated obtainTask (still pending) + host-internal release; comparable obtaining segment"),
    ]
    cost_rows = {}
    for mode, host, extra in series:
        vals = []
        confirmed = 0
        mode_failures = []
        for i in range(PROCESSES_PER_MODE):
            logname = f"cost-{mode}-{i:03d}.log"
            rc, out, err = run([host, mode, LIB, "7"], logname, timeout=120, env=ENV_DOTNET,
                               extra=f"cost single-op process {i} mode={mode} seed=7 expected RESULT=OK confirmed=1 ({extra})")
            # move log into cost-runs subdir (keep argv/evidence identical)
            src_log = os.path.join(LOGS, logname)
            dst_log = os.path.join(cost_dir, logname)
            if os.path.isfile(src_log):
                with open(src_log, encoding="utf-8") as fh:
                    content = fh.read()
                with open(dst_log, "w", encoding="utf-8") as fh:
                    fh.write(content)
                os.remove(src_log)
            rl = result_line_of(out)
            sl = next((ln for ln in (out or "").splitlines() if ln.startswith("SERIES ")), "")
            gv = fld(sl, "gcDeltaBytes")
            ok = (rc == 0 and rl.startswith("RESULT=OK ") and err == ""
                  and fld(sl, "confirmed") == "1" and fld(sl, "liveRootsEnd") == "0"
                  and fld(sl, "warmupConfirmed") == "30" and gv is not None
                  and "CHECK_FAIL" not in out and "Unhandled exception" not in out)
            if ok:
                confirmed += 1
                vals.append(int(gv))
            else:
                mode_failures.append((i, rc, rl))
        vals_sorted = sorted(vals)
        cost_rows[mode] = vals
        summary.append((f"cost-{mode}", 0 if confirmed == PROCESSES_PER_MODE else 1,
                        f"confirmed={confirmed}/{PROCESSES_PER_MODE} gcMin={vals_sorted[0] if vals else '-'} gcMedian={vals_sorted[len(vals_sorted)//2] if vals else '-'} gcMax={vals_sorted[-1] if vals else '-'}", confirmed == PROCESSES_PER_MODE))
        if confirmed != PROCESSES_PER_MODE:
            failures.append(f"cost-{mode}")
            for i, rc, rl in mode_failures[:5]:
                print(f"  cost failure mode={mode} i={i} exit={rc} {rl}")

    with open(os.path.join(LOGS, "cost-summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step38 canonical + cost summary recorded_utc={now()}\n")
        fh.write(f"processesPerMode={PROCESSES_PER_MODE} warmupObtainsPerProcess=30 (excluded by snapshot)\n")
        for name, rc, rl, ok in summary:
            fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
        fh.write("note: per-process logs under logs/cost-runs/; denominators are confirmed successful single operations after warmup; startup/compile excluded by in-process snapshot\n")
        for mode, vals in cost_rows.items():
            if vals:
                sv = sorted(vals)
                fh.write(f"costvals mode={mode} n={len(vals)} min={sv[0]} median={sv[len(sv)//2]} max={sv[-1]} mean={sum(sv)/len(sv):.3f} distinct={len(set(sv))}\n")

'''
t=t[:start]+new+t[end:]
open(P,"w",encoding="utf-8").write(t)
print("patched runner", len(t))
assert "PROCESSES_PER_MODE" in t and "cost-runs" in t
