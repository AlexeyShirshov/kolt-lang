#!/usr/bin/env python3
"""Build run_step28.py from the step27 runner copy by splicing/replacing
chunks: pending-coro build chain (verify -> legacy coro lowering ->
verify -> llc), canonical pending/fastcompleted/obtain runs, sensitivity
modes. The resulting runner is standalone."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step28/run_step28.py"
src=open(P,encoding="utf-8").read()

# header docstring: replace between first two triple quotes
i0=src.index('"""'); i1=src.index('"""', i0+3)+3
newdoc = '"""Step 28 runner: actual .kolt (readValue + direct caller + obtainTask)\n-> generated LLVM IR (coroutine pre-lowering) -> legacy LLVM 14 coroutine\nlowering -> native object -> native bridge -> managed adapter ->\nreal pending CLR Task<int> awaited from generated code.\n\nEvery run gets its own log under step28/logs/ with argv/cwd/exit/stdout/\nstderr and UTC start/end. Pinned user-local LLVM 14 tools invoked by\nabsolute path with LD_LIBRARY_PATH exactly as recorded in the plan.\nCanonical pending runs must exit 0 printing 42 (seed 7 + result 35)\nafter yield acknowledgement, loop progress while pending, and exactly\none trampoline resume; fastcompleted and obtain controls exit 0;\nunsupported samples exit 1 with no output file.\n\nExit 0 iff every required run behaved as above.\n"""'
src = src[:i0] + newdoc + src[i1:]

def rep(old,new,cnt=1):
    global src
    assert old in src, old[:160]
    src = src.replace(old,new,cnt)

rep('STEP = WT + "/.pdca/issue-104-105/rv1/step27"', 'STEP = WT + "/.pdca/issue-104-105/rv1/step28"')
rep('COMPILER = STEP + "/compiler/kolt_fastawait_native.py"', 'COMPILER = STEP + "/compiler/kolt_pending_native.py"')
rep('CAPREPORT = BUILD + "/fastawait-capability.json"', 'CAPREPORT = BUILD + "/pendingawait-capability.json"')
rep('COMPLETED_HOST = BUILD + "/host-completed-out/FastAwaitCompletedHost"', 'COMPLETED_HOST = BUILD + "/host-completed-out/PendingCompletedHost"')
rep('PENDING_HOST = BUILD + "/host-pending-out/FastAwaitPendingHost"', 'PENDING_HOST = BUILD + "/host-pending-out/PendingPendingHost"')
rep('STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"', 'STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"\nSTEP27 = WT + "/.pdca/issue-104-105/rv1/step27"')
rep('plan-step27-boundary.md', 'plan-step28-boundary.md')
rep('"/inspector/Step27Inspector.csproj"', '"/inspector/Step28Inspector.csproj"')
rep('INSPECTOR_EXE = BUILD + "/inspector-out/Step27Inspector"', 'INSPECTOR_EXE = BUILD + "/inspector-out/Step28Inspector"')
rep('"/host-completed/FastAwaitCompletedHost.csproj"', '"/host-completed/PendingCompletedHost.csproj"')
rep('"/host-pending/FastAwaitPendingHost.csproj"', '"/host-pending/PendingPendingHost.csproj"')

pins = '''STEP27_PINS = {
    "compiler/kolt_fastawait_native.py": "b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
    "observation-step27.md": "eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "host/Program.cs": "cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3",
    "bridge/bridge.c": "eb2b76bc80043ea6751779410f294550a98285d9d265007cfe075011549bcce9",
}
'''
rep('inv = os.path.join(LOGS, "env-tool-identity.log")', pins + 'inv = os.path.join(LOGS, "env-tool-identity.log")')
rep('''    for label, base, pins in [("step26-pin", STEP26, STEP26_PINS),
                              ("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS)]:''',
'''    for label, base, pins in [("step27-pin", STEP27, STEP27_PINS),
                              ("step26-pin", STEP26, STEP26_PINS),
                              ("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS)]:''')

BUILD_PEND = r'''def build_pend(src, ll, lowered, obj, lib, tag, metadata=DESCRIPTOR, capreport=None, timeout=120):
    ok = True
    argv = ["python3", COMPILER, src, ll]
    if metadata is not None:
        argv += ["--metadata", metadata]
    if capreport is not None:
        argv += ["--capability-report", capreport]
    rc, _, _ = run(argv, f"compile-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(ll):
        failures.append(f"compile-{tag}")
        return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
                   f"opt-verify-{tag}-pre.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"opt-verify-{tag}-pre")
        ok = False
    rc, _, _ = run([OPT, "--enable-new-pm=0", "-coro-early", "-coro-split",
                    "-coro-elide", "-coro-cleanup", ll, "-S", "-o", lowered],
                   f"opt-lower-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0 or not os.path.isfile(lowered):
        failures.append(f"opt-lower-{tag}")
        return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", lowered],
                   f"opt-verify-{tag}-lowered.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"opt-verify-{tag}-lowered")
        ok = False
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", lowered, "-o", obj], f"llc-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0 or not os.path.isfile(obj):
        failures.append(f"llc-{tag}")
        return False
    rc, _, _ = run([LLVM_NM, obj], f"nm-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"nm-{tag}")
        ok = False
    rc, _, _ = run([LLVM_OBJDUMP, "-d", obj], f"objdump-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-{tag}")
        ok = False
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    "-shared", "-fPIC", BRIDGE, obj, "-o", lib],
                   f"link-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(lib):
        failures.append(f"link-{tag}")
        return False
    rc, _, _ = run([LLVM_NM, "-D", lib], f"nm-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"nm-lib-{tag}")
        ok = False
    return ok

'''
i0 = src.index("# --- canonical fastawait build")
i1 = src.index("def result_line_of", i0)
src = src[:i0] + BUILD_PEND + src[i1:]

CANON = r'''XXPLACHOLDERXX'''
CANON = r'''# --- canonical pending build + runs -------------------------------------------
def pending_order_ok(out):
    marks = ["HOST_YIELD_OBSERVED", "HOST_YIELD_ACK", "LOOP_PROGRESS iter=1",
             "LOOP_PROGRESS iter=2", "LOOP_PROGRESS iter=3",
             "HOST_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
             "RESUME_TRACE stage=1", "RESUME_TRACE stage=2",
             "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
             "HOST_TRAMPOLINE_REPROBE", "RESUME_TRACE stage=9",
             "HOST_DESTROY_CHILD", "HOST_TOKEN_RELEASE", "RESULT="]
    idx = [out.find(m) for m in marks]
    return all(i >= 0 for i in idx) and idx == sorted(idx)


def loop_progress_pending(out):
    lines = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_PROGRESS")]
    return (len(lines) == 3
            and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln
                    for ln in lines))


LIB = BUILD + "/libpendingawait.so"
pend_summary = []
if not build_pend(SAMPLES + "/pendingawait.kolt", BUILD + "/pendingawait.ll",
                  BUILD + "/pendingawait-lowered.ll", BUILD + "/pendingawait.o",
                  LIB, "pendingawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for i in (1, 2, 3):
        rc, out, _ = run([PENDING_HOST, "pending", LIB, "7"],
                         f"run-pending-{i:03d}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical pending run {i} of 3 seed=7 expected_result=42\n")
        rl = result_line_of(out)
        ok_order = pending_order_ok(out)
        ok_loop = loop_progress_pending(out)
        pend_summary.append((f"pending-seed7-run{i}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or not ok_order or not ok_loop:
            failures.append(f"run-pending-{i:03d}")
    for label, seed, expected in [("seed0", "0", "result=35"), ("seed10", "10", "result=45")]:
        rc, out, _ = run([PENDING_HOST, "pending", LIB, seed],
                         f"run-pending-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical pending {label} seed={seed} expected {expected}\n")
        rl = result_line_of(out)
        ok_order = pending_order_ok(out)
        ok_loop = loop_progress_pending(out)
        pend_summary.append((f"pending-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl or not ok_order or not ok_loop:
            failures.append(f"run-pending-{label}")
    rc, out, _ = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                     "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                     extra="completed fast-path control: same canonical lib, completed fixture, no registration/trampoline\n")
    rl = result_line_of(out)
    pend_summary.append(("fastcompleted-seed7", rc, rl, True, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "bridgeRegister=0" not in rl or "claim=0" not in rl:
        failures.append("run-fastcompleted-001")
    rc, out, _ = run([PENDING_HOST, "obtain", LIB],
                     "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                     extra="Task-only obtain control in same module (pending fixture)\n")
    rl = result_line_of(out)
    pend_summary.append(("obtain", rc, rl, True, True))
    if rc != 0 or "RESULT=OK " not in (rl + " "):
        failures.append("run-obtain-001")

with open(os.path.join(LOGS, "pending-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical pending/fastcompleted/obtain runs recorded_utc={now()}\n")
    for label, rc, rl, ok_order, ok_loop in pend_summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\n")
    fh.write("note: pending order = yield observed < yield ack < loop progress x3 (Pending, tokenDone=0, claim=0) "
             "< gate completion < CLR continuation < resume traces 1/2/3 < resume observed < trampoline reprobe "
             "(stage 9 refused) < destroys < token release < RESULT. Continuation thread is recorded in each "
             "run log and is NOT credited as mandatory A->B migration.\n")
print("pending-summary.log: written")

'''
i0 = src.index('LIB = BUILD + "/libfastawait.so"')
i1 = src.index("# --- pending control:", i0)
src = src[:i0] + CANON + src[i1:]

i0 = src.index("# --- pending control:")
i1 = src.index("# --- same-path body sensitivity", i0)
src = src[:i0] + src[i1:]

rep('CALL_SRC = open(SAMPLES + "/fastawait.kolt", encoding="utf-8").read()',
    'CALL_SRC = open(SAMPLES + "/pendingawait.kolt", encoding="utf-8").read()')
rep('''    ok = build_fast(work_kolt, WORK + "/fast.ll", WORK + "/fast.o",
                    WORK + "/libfastawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")''',
'''    ok = build_pend(work_kolt, WORK + "/fast.ll", WORK + "/fast-lowered.ll",
                    WORK + "/fast.o", WORK + "/libpendingawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")''')
rep('''    rc, out, _ = run([COMPLETED_HOST, mode, WORK + "/libfastawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\\n")
    expected = "RESULT=OK " if mode == "fastawait" else "RESULT=OK_NO_CALL "''',
'''    rc, out, _ = run([PENDING_HOST, mode, WORK + "/libpendingawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\\n")
    expected = "RESULT=OK " if mode == "pending" else "RESULT=OK_NO_CALL "''')
rep('    for fn in ("fast.kolt", "fast.ll", "fast.o", "libfastawait.so", "fast-capability.json"):',
    '    for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libpendingawait.so", "fast-capability.json"):')
rep('sens_call_out = sens_variant("call", CALL_SRC, "fastawait")',
    'sens_call_out = sens_variant("call", CALL_SRC, "pending")')
src = src.replace('"opt/llc <work>/fast.ll -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "\n              "<work>/libfastawait.so; host <mode> <work>/libfastawait.so 7. "',
                  '"opt verify/lower <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "\n              "<work>/libpendingawait.so; host <mode> <work>/libpendingawait.so 7 (same pending-fixture host binary both variants). "')
src = src.replace('''        for fn in ("fast.kolt", "fast.ll", "fast.o", "libfastawait.so", "fast-capability.json"):''',
                  '''        for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libpendingawait.so", "fast-capability.json"):''')

rep('''    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
                   f"opt-verify-{variant}.log", env=ENV_LLVM)
    if rc != 0:
        failures.append(f"opt-verify-{variant}")
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", ll, "-o", obj], f"llc-{variant}.log", env=ENV_LLVM)''',
'''    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
                   f"opt-verify-{variant}.log", env=ENV_LLVM)
    if rc != 0:
        failures.append(f"opt-verify-{variant}")
    ll_lowered = f"{BUILD}/{variant}-lowered.ll"
    rc, _, _ = run([OPT, "--enable-new-pm=0", "-coro-early", "-coro-split",
                    "-coro-elide", "-coro-cleanup", ll, "-S", "-o", ll_lowered],
                   f"opt-lower-{variant}.log", env=ENV_LLVM)
    if rc != 0 or not os.path.isfile(ll_lowered):
        failures.append(f"opt-lower-{variant}")
        continue
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", ll_lowered, "-o", obj], f"llc-{variant}.log", env=ENV_LLVM)''')

rep('UNSUPPORTED = ["u-suspend", "u-task-as-int", "u-await-non-task",\n               "u-unknown-call", "u-await-in-return", "u-other-member"]',
    'UNSUPPORTED = ["u-suspend", "u-task-as-int", "u-await-non-task",\n               "u-unknown-call", "u-await-in-return", "u-other-member",\n               "u-two-awaits", "u-suspending-call"]')
rep('["python3", COMPILER, SAMPLES + "/fastawait.kolt",', '["python3", COMPILER, SAMPLES + "/pendingawait.kolt",')
rep('BUILD + "/fastawait-nometadata.ll"', 'BUILD + "/pendingawait-nometadata.ll"')
rep('BUILD + "/fastawait-tampered.ll"', 'BUILD + "/pendingawait-tampered.ll"')

open(P, "w", encoding="utf-8", newline="\n").write(src)
print("runner built sha256=" + hashlib.sha256(src.encode()).hexdigest() + " size=" + str(len(src.encode())))
