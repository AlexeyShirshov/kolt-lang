#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step35/run_step35.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
t=open(P,encoding="utf-8").read()
assert sha(P)=="a0b65faa9d53992c3edd9c6071c5551c63be205a08912d920cc6162dfa1af0f9", sha(P)
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
def repall(old,new,require=True):
    global t
    n=t.count(old)
    if require: assert n>=1, old[:200]
    t=t.replace(old,new); return n

rep('''"""Step 34 runner: actual .kolt (readValue + direct caller + obtainTask)''',
    '''"""Step 35 runner: actual .kolt (readValue + direct caller + obtainTask)''')
rep('''awaited from generated code, with the step-34 late-callback lifecycle.''',
    '''awaited from generated code, with the step-35 forced-GC lifetime
interval (mode=gc: after the proven yield acknowledgement and pending
loop dispatches, loop-owner A allocates unreachable garbage and runs
one forced blocking compacting gen2 GC.Collect while the SAME task is
still WaitingForActivation; CollectionCount(2) must actually rise and
the same Task/rooted handle/suspended frames must be re-observed valid
after the returned collection and before the gate; only then the same
Task completes and the direct continuation resumes the same frame
exactly once -- checked independently by gc_predicate35.py), retaining
the step-34 late-callback lifecycle as a regression.''')
rep("step34/logs/", "step35/logs/")
repall("/rv1/step34", "/rv1/step35")
repall("kolt_late_native.py", "kolt_gc_native.py")
repall("late_predicate34.py", "gc_predicate35.py")
repall("lateawait-capability.json", "gcawait-capability.json")
repall("liblateawait.so", "libgcawait.so")
repall("plan-step34-boundary.md", "plan-step35-boundary.md")
repall("Step34Inspector", "Step35Inspector")
repall("step34", "step35", require=False)  # remaining log-dir/path mentions (idempotent on paths already replaced)
repall("Step 34", "Step 35", require=False)  # headings/doc strings; late-mode historical text in late runs updated below where needed

# step34 preservation pins (accepted step34 artifacts used as basis)
rep('STEP33 = WT + "/.pdca/issue-104-105/rv1/step33"',
    'STEP34 = WT + "/.pdca/issue-104-105/rv1/step34"\nSTEP33 = WT + "/.pdca/issue-104-105/rv1/step33"')
rep("STEP33_PINS = {",
"""STEP34_PINS = {
    "compiler/kolt_late_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step34.md": "2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP33_PINS = {""")
rep('for label, base, pins in [("step33-pin", STEP33, STEP33_PINS),',
    'for label, base, pins in [("step34-pin", STEP34, STEP34_PINS), ("step33-pin", STEP33, STEP33_PINS),')

# gc order function after after_order_ok
gc_order_fn = '''

def gc_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=gc", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_GC_BEGIN", "HOST_GC_GARBAGE_ALLOCATED", "HOST_GC_FORCING",
        "HOST_GC_COLLECT_RETURNED", "HOST_GC_COMPLETE_CONFIRMED",
        "HOST_GC_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def _fld(line, key):
    import re as _re
    m = _re.search(rf"\\b{_re.escape(key)}=([^\\s]+)", line or "")
    return m.group(1) if m else None

'''
# insert before race_success_order_ok def
rep("\n\ndef race_success_order_ok(out):", gc_order_fn + "\ndef race_success_order_ok(out):")

# gc runs: insert before the late runs loop (first canonical run loop)
gc_runs = '''    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "gc", LIB, seed],
                         f"run-gc-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"forced-GC lifetime run {label} seed={seed} mode=gc expected {expected} gcCompleted=1 gcGen2Delta>=1 (forced blocking compacting gen2 collection completes inside the suspension interval after HOST_ACK_RETURN + 3 pending loop dispatches, same Task still WaitingForActivation / rooted handle liveRoots=1 / frames not done in HOST_GC_COLLECT_RETURNED, only then HOST_GC_COMPLETING_GATE completes the same Task and the direct continuation resumes the same frame exactly once; checked independently by gc_predicate35.py receipts)")
        rl = result_line_of(out)
        ok_order = gc_order_ok(out)
        gc_ret_line = next((ln for ln in out.splitlines() if ln.startswith("HOST_GC_COLLECT_RETURNED")), "")
        gc_delta = _fld(gc_ret_line, "gen2Delta")
        try:
            gc_delta_ok = int(gc_delta) >= 1
        except (TypeError, ValueError):
            gc_delta_ok = False
        summary.append((f"gc-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \\
                or "mode=gc" not in rl or "gcCompleted=1" not in rl or not gc_delta_ok \\
                or _fld(rl, "gcGen2Delta") != gc_delta \\
                or "claim=1" not in rl or "resume_count=1" not in rl or "origin=1" not in rl \\
                or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \\
                or "retiredResume=-2147483648" not in rl or "resultExtracts=1" not in rl \\
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \\
                or out.count("HOST_GC_BEGIN") != 1 or out.count("HOST_GC_FORCING") != 1 \\
                or out.count("HOST_GC_COLLECT_RETURNED") != 1 or out.count("HOST_GC_COMPLETE_CONFIRMED") != 1 \\
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CORO_PROBE_AFTER ") != 1 \\
                or out.count("TASK_RESULT_EXTRACT ") != 1 \\
                or "taskStatusAfterGc=WaitingForActivation" not in gc_ret_line \\
                or "sameTaskObject=True" not in gc_ret_line or "liveRoots=1" not in gc_ret_line \\
                or "rootAllocated=True" not in gc_ret_line or "childDone=0" not in gc_ret_line \\
                or "continuationEnter=0" not in gc_ret_line \\
                or "HOST_RELEASE_PROBE" not in out or "liveRoots=0" not in out \\
                or not (out.find("HOST_GC_COLLECT_RETURNED") < out.find("HOST_GC_COMPLETING_GATE") < out.find("CLR_CONTINUATION_ENTER") < out.find("TASK_RESULT_EXTRACT ")):
            failures.append(f"run-gc-{label}")
'''
rep('''    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],''',
gc_runs + '''    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],''')

# late runs extra text: restore Step 34 wording where the global replace hit it (cosmetic only)
t=t.replace("retained step-35 late", "retained step-34 late")
t=t.replace("Step 35 late-callback", "Step 34 late-callback")
t=t.replace("(teardown destroys/releases while the same Task is still pending, only then the same Task completes and actually invokes the earlier continuation; stage10 refusal bound by late_predicate34 receipts)",
            "(teardown destroys/releases while the same Task is still pending, only then the same Task completes and actually invokes the earlier continuation; stage10 refusal bound by gc_predicate35 receipts)")

# canonical summary file -> gc-summary.log (+ gc note prepended via note text replacement)
rep('"late-summary.log"', '"gc-summary.log"')
rep('fh.write(f"# canonical late + cancel/faultreg/after/race-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")',
    'fh.write(f"# canonical gc + late + cancel/faultreg/after/race-regression + fastcompleted/obtain runs recorded_utc={now()}\\n")')
rep('fh.write("note: late runs (mode=late, CancelHost)',
    'fh.write("note: gc runs (mode=gc, CancelHost) = HOST_ACK_RETURN acked=1 + 3 pending loop dispatches < HOST_GC_BEGIN (WaitingForActivation, acked=1, liveRoots=1, rootAllocated=True) < HOST_GC_GARBAGE_ALLOCATED < HOST_GC_FORCING (Forced blocking compacting gen2, still WaitingForActivation) < HOST_GC_COLLECT_RETURNED (gen2 CollectionCount strictly increased, taskStatusAfterGc=WaitingForActivation, sameTaskObject=True, liveRoots=1, rootAllocated=True, childDone=0/parentDone=0, tokenDone=0/claim=0, continuationEnter=0, bridgeRelease=0/bridgeResult=0 -- the collection actually completed inside the suspension interval BEFORE any gate/result/cleanup) < HOST_GC_COMPLETE_CONFIRMED gcCompleted=1 < HOST_GC_COMPLETING_GATE < same-Task CompletePending TrySetResult < CLR_CONTINUATION_ENTER (same token, RanToCompletion, sameAsGcSnapshot=True) < stage1/stage6 claim+resume of the SAME frame exactly once < CORO_PROBE_AFTER < TASK_RESULT_EXTRACT result=35 < tokenResult=seed+35 < HOST_TOKEN_RELEASE 1/0 + HOST_RETIRED_PROBE stage10 refusal + HOST_RELEASE_PROBE liveRoots=0/releaseCount=1 < RESULT mode=gc claim=1 resume_count=1 destroys=2 gcCompleted=1 gcGen2Delta>=1. HOST_GC_GATE_COMPLETED may print before or after pool ENTER (concurrent stdout); causal order gc-collect < gate-request < ENTER < extract is checked by indices. "\\n    "late runs (mode=late, CancelHost)')

# predicate receipts: add gc cases + rename summary file
rep('''    ("late-seed7", "late", "run-late-seed7.log", 0),''',
'''    ("gc-seed7", "gc", "run-gc-seed7.log", 0),
    ("gc-seed0", "gc", "run-gc-seed0.log", 0),
    ("late-seed7", "late", "run-late-seed7.log", 0),''')
rep('''    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),''',
'''    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
    ("gc-on-after", "gc", "run-after-seed7.log", 1),
    ("after-on-gc", "after", "run-gc-seed7.log", 1),
    ("cancel-on-gc", "cancel", "run-gc-seed7.log", 1),
    ("fault-on-gc", "fault", "run-gc-seed7.log", 1),
    ("late-on-gc", "late", "run-gc-seed7.log", 1),''')
rep('"regression-late-summary.log"', '"regression-gc-summary.log"')
rep('fh.write(f"# race predicate receipts recorded_utc={now()}\\n")',
    'fh.write(f"# gc predicate receipts recorded_utc={now()}\\n")')
rep('fh.write("note: late traces accepted (exit 0) under mode=late only,',
    'fh.write("note: gc traces accepted (exit 0) under mode=gc only, requiring HOST_GC_BEGIN/FORCING/COLLECT_RETURNED/COMPLETE_CONFIRMED each exactly once with gen2 CollectionCount strictly increasing inside the suspension interval (task still WaitingForActivation, same Task object, liveRoots=1/rootAllocated=True, frames not done, continuationEnter=0) strictly before HOST_GC_COMPLETING_GATE < CLR_CONTINUATION_ENTER (same token, sameAsGcSnapshot=True) < exactly one claimed resume of the same frame and result extraction, plus exactly-once cleanup (destroys=2, tokenRelease=1/0, retired refusal, liveRoots=0 before exit); gc traces rejected under after/cancel/fault/late, and after/late/cancel/race traces rejected under gc; late traces accepted (exit 0) under mode=late only,')

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"adapted runner sha256={sha(P)}")
