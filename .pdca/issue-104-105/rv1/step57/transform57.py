#!/usr/bin/env python3
"""Step 57 transform: build successor sources/runner/compat from accepted
Step 52 sources by asserted replacements. Step 52 files are only read.
Changes inside the contract only: containment exception type
InvalidOperationException (Steps 47/52) -> FormatException (Step 57),
fault seed 13 -> 29, separate outcome channel unchanged (fault=1)."""
import os, re, shutil, py_compile
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = WT + "/.pdca/issue-104-105/rv1"
S52 = RV1 + "/step52"
S57 = RV1 + "/step57"
for d in ["samples", "compiler", "bridge", "fixture", "host", "inspector"]:
    os.makedirs(os.path.join(S57, d), exist_ok=True)

def rd(p): return open(p, encoding="utf-8").read()
def wr(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(t)

def rep(t, old, new, cnt=None, label=""):
    n = t.count(old)
    assert n >= 1, (label, n, old[:200])
    if cnt is not None:
        assert n == cnt, (label, n, cnt, old[:200])
    return t.replace(old, new) if cnt is None else t.replace(old, new, cnt)

# ---- bridge: byte-identical successor (same stages/logic) ----
shutil.copyfile(S52 + "/bridge/bridge.c", S57 + "/bridge/bridge.c")

# ---- samples: main byte-identical to step52 outcomesync; probes identical ----
shutil.copyfile(S52 + "/samples/outcomesync.kolt", S57 + "/samples/otherfaultsync.kolt")
for fn in ["r-adjust-nested.kolt", "r-await.kolk", "r-managed-adjust.kolt", "r-stringtype.kolt",
           "r-unannotated.kolt", "r-unknown-call.kolt", "rejected-triple.kolt"]:
    if not os.path.isfile(S52 + "/samples/" + fn):
        fn = fn.replace(".kolk", ".kolt")
    shutil.copyfile(S52 + "/samples/" + fn, S57 + "/samples/" + fn)

# ---- fixture ----
fix = rd(S52 + "/fixture/SyncProbe.cs")
fix = rep(fix, "Step 52 managed environment fixture (not the Kolt kernel path).",
          "Step 57 managed environment fixture (successor of the Step 52 fixture; not the Kolt kernel path).", 1, "fix-head")
fix = rep(fix, "wrap, as in Steps 40/47/49), except for FaultSeed (13) where",
          "wrap, as in Steps 40/47/49/52), except for FaultSeed (29) where", 1, "fix-seeddoc")
fix = rep(fix, "controlled InvalidOperationException (the generated adapter\n    ///     catches it and reports the fault outcome code).",
          "controlled FormatException -- an ordinary application exception outside the\n    ///     InvalidOperationException type checked in Steps 47/52 (the generated\n    ///     adapter catches ONLY FormatException and reports fault outcome 1 on the\n    ///     separate outcome channel before returning through the C ABI).", 1, "fix-type-doc")
fix = rep(fix, "public const int FaultSeed = 13;", "public const int FaultSeed = 29;", 1, "fix-seed")
fix = rep(fix, '"controlled-fault-step52"', '"controlled-other-fault-step57"', 1, "fix-msg")
fix = rep(fix, "typeof(InvalidOperationException).FullName", "typeof(FormatException).FullName", 1, "fix-ttype")
fix = rep(fix, "throw new InvalidOperationException(FaultMessage);", "throw new FormatException(FaultMessage);", 1, "fix-throw")
assert "throw new InvalidOperationException" not in fix
assert "catch (" not in fix
wr(S57 + "/fixture/SyncProbe.cs", fix)
shutil.copyfile(S52 + "/fixture/InteropProbe.csproj", S57 + "/fixture/InteropProbe.csproj")

# ---- host ----
host = rd(S52 + "/host/Program.cs")
host = rep(host, "// Step 52 loader/owner host (handwritten loader only, like Steps 40/47/49).",
           "// Step 57 loader/owner host (successor of the Step 52 host; handwritten loader\n// only, like Steps 40/47/49/52; the fault seed is SyncProbe.FaultSeed=29).", 1, "host-head")
host = host.replace("OutcomeGenerated", "OtherFaultGenerated")
host = host.replace("liboutcome.so", "libotherfault.so")
host = host.replace("OutcomeHost", "OtherFaultHost")
host = host.replace("Step 52", "Step 57")
assert "catch (FormatException" not in host and "catch (InvalidOperationException" not in host
assert "liboutcome" not in host and "OutcomeGenerated" not in host
wr(S57 + "/host/Program.cs", host)
hproj = rd(S52 + "/host/OutcomeHost.csproj")
hproj = hproj.replace("OutcomeHost", "OtherFaultHost").replace("OutcomeGenerated.csproj", "OtherFaultGenerated.csproj")
wr(S57 + "/host/OtherFaultHost.csproj", hproj)

# ---- inspector ----
insp = rd(S52 + "/inspector/Program.cs")
insp = rep(insp, "// Step 52 inspector (read-only probe, not a compiler stage; successor of the Step 49 inspector).",
           "// Step 57 inspector (read-only probe, not a compiler stage; successor of the Step 52 inspector).", 1, "insp-head")
insp = rep(insp, "//   generated ContainedAdjust must call Body and catch\n//   InvalidOperationException; the host must call GetFunctionPointerForDelegate.",
           "//   generated ContainedAdjust must call Body and catch\n//   FormatException only (Step 57 containment scope); the host must call\n//   GetFunctionPointerForDelegate.", 1, "insp-catch")
insp = insp.replace("Step52Inspector", "Step57Inspector").replace("Step 52", "Step 57")
wr(S57 + "/inspector/Program.cs", insp)
iproj = rd(S52 + "/inspector/Step52Inspector.csproj").replace("Step52Inspector", "Step57Inspector").replace("Step52", "Step57")
wr(S57 + "/inspector/Step57Inspector.csproj", iproj)

# ---- compiler: successor of kolt_outcome_native.py ----
comp = rd(S52 + "/compiler/kolt_outcome_native.py")
comp = rep(comp, '"""Isolated Step 52 compiler: eligibility rule 105-S4 (unchanged from\nStep 48/49) applied to a two-region synchronous .kolt subset -> LLVM IR\n(native region) + generated C# managed caller/adapter, with an outcome\nABI that is unambiguous over the full Int range (successor of the Step 49\ncompiler; the Step 49 compiler and its payload-sentinel ABI are preserved\nunchanged in step49/).',
           '"""Isolated Step 57 compiler: eligibility rule 105-S4 (unchanged from\nSteps 48/49/52) applied to a two-region synchronous .kolt subset -> LLVM IR\n(native region) + generated C# managed caller/adapter, with the Step 52\nseparate-channel outcome ABI unchanged (successor of the Step 52\nkolt_outcome_native.py; Steps 49/52 compilers preserved unchanged in\nstep49/ and step52/).', 1, "comp-doc")
comp = rep(comp, "Subset (Step 52 shape, checked before emission):",
           "CONTAINMENT (the Step 57 change, scope explicit): the generated adapter\ncatches ONLY System.FormatException -- the ordinary application exception\nthrown by the Step 57 fixture body -- on the managed side of the reverse\nboundary, writes dummy payload 0 and returns outcome CallbackFault=1\nBEFORE returning through the C ABI. The InvalidOperationException type\nchecked in Steps 47/52 is neither thrown by the Step 57 fixture nor\ncaught here; every other exception type is outside this containment\nscope and is not exercised or claimed.\n\nSubset (Step 57 shape, checked before emission):", 1, "comp-contain-doc")
# capability: extend outcomeAbi dict
old_abi = '"outcomeAbi": {"success": OUTCOME_SUCCESS, "callbackFault": OUTCOME_CALLBACK_FAULT, "missingCallback": OUTCOME_MISSING_CALLBACK, "payloadChannel": "separate out-parameter on both boundaries; payload never compared with outcome codes; no successful payload value is excluded"},'
new_abi = ('"outcomeAbi": {"success": OUTCOME_SUCCESS, "callbackFault": OUTCOME_CALLBACK_FAULT, "missingCallback": OUTCOME_MISSING_CALLBACK, '
           '"containedException": "System.FormatException", '
           '"containmentScope": "generated CallbackAdapter.ContainedAdjust catch (FormatException only) on the managed side of the reverse boundary, before return through the C ABI; returns outcome CallbackFault=1 with dummy payload 0 on the separate channel; other exception types outside scope and not exercised", '
           '"previousCheckedException": "System.InvalidOperationException (Steps 47/52; neither thrown by the Step 57 fixture nor caught by the Step 57 adapter)", '
           '"payloadChannel": "separate out-parameter on both boundaries; payload never compared with outcome codes; no successful payload value is excluded"},')
comp = rep(comp, old_abi, new_abi, 1, "comp-capability")
comp = rep(comp, "catch (InvalidOperationException ex)", "catch (FormatException ex)", 1, "comp-catch")
comp = rep(comp, "// try/catch (InvalidOperationException only) and reports",
           "// try/catch (FormatException only -- Step 57 containment scope) and reports", 1, "comp-catch-comment")
comp = rep(comp, '    lines.append("// returns the missing outcome: code 2 is produced only by")',
           '    lines.append("// Containment scope: ONLY FormatException is caught, on the")\n'
           '    lines.append("// managed side, before any return through the C ABI; the")\n'
           '    lines.append("// InvalidOperationException type checked in Steps 47/52 is")\n'
           '    lines.append("// neither thrown by the Step 57 fixture nor caught here.")\n'
           '    lines.append("// returns the missing outcome: code 2 is produced only by")', 1, "comp-scope-comment")
comp = comp.replace("OutcomeGenerated", "OtherFaultGenerated")
comp = comp.replace("liboutcome.so", "libotherfault.so")
comp = comp.replace("kolt_outcome_native.py", "kolt_otherfault_native.py")
comp = comp.replace("kolt-step52.outcome", "kolt-step57.otherfault")
comp = comp.replace("Step 52", "Step 57").replace("Step52", "Step57").replace("step52", "step57")
comp = comp.replace("check_step57_shape", "check_step57_shape")  # already via globals
assert "catch (InvalidOperationException" not in comp
assert "catch (FormatException ex)" in comp
assert "def check_step57_shape" in comp and "check_step57_shape(funcs)" in comp
wr(S57 + "/compiler/kolt_otherfault_native.py", comp)

# ---- runner: transform run_step52.py ----
run = rd(S52 + "/run_step52.py")
# remove second extreme (-715827883) run block, keep fault run start
run, n = re.subn(r"    # extreme payload -2147483648 \(former missing sentinel\) as successful data:\n.*?    rc, out, err = run\(\[HOST_EXE, \"registered\", \"13\"\],",
                 '    rc, out, err = run([HOST_EXE, "registered", "13"],', run, count=1, flags=re.S)
assert n == 1, n
# fault check specifics (before globals)
run = rep(run, '(val("NATIVE_TRACE callId=1 stage=1 ", "value"), "13", "kernel-enter value")',
          '(val("NATIVE_TRACE callId=1 stage=1 ", "value"), "29", "kernel-enter value")', 1, "run-fault-seed1")
run = rep(run, '(val("NATIVE_TRACE callId=1 stage=10 ", "value"), "13", "transition-enter value")',
          '(val("NATIVE_TRACE callId=1 stage=10 ", "value"), "29", "transition-enter value")', 1, "run-fault-seed10")
run = rep(run, '(val("FIXTURE_ADJUST_THROW ", "exceptionMessage"), "controlled-fault-step52", "throw message"),',
          '(val("FIXTURE_ADJUST_THROW ", "exceptionMessage"), "controlled-other-fault-step57", "throw message"),\n'
          '        (val("FIXTURE_ADJUST_THROW ", "exceptionType"), "System.FormatException", "throw exceptionType (outside Step 47 InvalidOperationException)"),', 1, "run-throw-type")
run = rep(run, '(val("CALLBACK_ADAPTER_CATCH ", "exceptionMessage"), "controlled-fault-step52", "catch message"),',
          '(val("CALLBACK_ADAPTER_CATCH ", "exceptionMessage"), "controlled-other-fault-step57", "catch message"),\n'
          '        (val("CALLBACK_ADAPTER_CATCH ", "exceptionType"), "System.FormatException", "catch exceptionType (= thrown type, same call)"),', 1, "run-catch-type")
run = rep(run, '(val("LOADER_FAULT_RETURN ", "successResultWouldBe"), "40", "would-be success result")',
          '(val("LOADER_FAULT_RETURN ", "successResultWouldBe"), "88", "would-be success result")', 1, "run-wouldbe1")
run = rep(run, '("successResultWouldBe", "40")', '("successResultWouldBe", "88")', 1, "run-wouldbe2")
run = rep(run, 'problems.append("fault13: CHECK_FAIL/Unhandled marker present")',
          'problems.append("fault29: CHECK_FAIL/Unhandled marker present")\n'
          '    if "InvalidOperationException" in (out or ""):\n'
          '        problems.append("fault29: previous Step 47 exception type present in target run")\n'
          '    if "System.FormatException" not in (out or ""):\n'
          '        problems.append("fault29: FormatException type absent from target run")', 1, "run-fault-type-absent")
# fault run invocation phrases
run = rep(run, "seed=13 -> fixture throws controlled InvalidOperationException controlled-fault-step52 -> generated adapter catches (managed side only)",
          "seed=29 -> fixture throws ordinary application FormatException controlled-other-fault-step57 -> generated adapter catches FormatException only (managed side only, before returning through the C ABI)", 1, "run-fault-extra")
run = rep(run, "would-be 40 not delivered", "would-be 88 not delivered", 1, "run-fault-extra2")
# missing loop: single seed 7 entry
old_missing = """    for seed, logname, note in [
        (7, "run-missing-seed7.log", "would-be success 22 not delivered"),
        (-715827883, "run-missing-seed-715827883.log", "would-be success -2147483648 (former missing sentinel value) NOT delivered: outcome 2 on separate channel refuses even though the would-be payload equals the old sentinel; discrimination is by code, not value"),
    ]:"""
new_missing = """    for seed, logname, note in [
        (7, "run-missing-seed7.log", "would-be success 22 not delivered; outcome 2 (missing) is distinct from outcome 1 (other-fault) on the same separate channel"),
    ]:"""
run = rep(run, old_missing, new_missing, 1, "run-missing-list")
# globals / renames
run = run.replace("OutcomeGenerated", "OtherFaultGenerated")
run = run.replace("liboutcome", "libotherfault")
run = run.replace("OutcomeHost", "OtherFaultHost")
run = run.replace("kolt_outcome_native.py", "kolt_otherfault_native.py")
run = run.replace("outcomesync.kolt", "otherfaultsync.kolt")
run = run.replace('"outcome.ll"', '"otherfault.ll"').replace('"outcome.o"', '"otherfault.o"')
run = run.replace('"/outcome.ll"', '"/otherfault.ll"').replace('"/outcome.o"', '"/otherfault.o"')
run = run.replace("outcome-capability.json", "otherfault-capability.json")
for a, b in [("compile-outcomesync.log", "compile-otherfaultsync.log"), ("compile-outcomesync", "compile-otherfaultsync"),
             ("opt-verify-outcome.log", "opt-verify-otherfault.log"), ("llc-outcome.log", "llc-otherfault.log"),
             ("nm-outcome.log", "nm-otherfault.log"), ("objdump-outcome.log", "objdump-otherfault.log"),
             ("gcc-link-outcome.log", "gcc-link-otherfault.log"), ("nm-lib-outcome.log", "nm-lib-otherfault.log"),
             ("objdump-lib-outcome.log", "objdump-lib-otherfault.log"), ("outcome-summary.log", "otherfault-summary.log"),
             ("outcome_o_sha256=", "otherfault_o_sha256="), ("outcome_ll_sha256=", "otherfault_ll_sha256="),
             ("registered-seed13-fault", "registered-seed29-otherfault"), ("run-registered-seed13-fault.log", "run-registered-seed29-otherfault.log"),
             ("controlled-fault-step52", "controlled-other-fault-step57"), ("fault13", "fault29")]:
    run = run.replace(a, b)
run = run.replace('[HOST_EXE, "registered", "13"]', '[HOST_EXE, "registered", "29"]')
run = run.replace("Step 52", "Step 57").replace("Step52", "Step57").replace("step52", "step57")
# PINS block (inserted AFTER globals so step52 predecessor keys survive intact)
new_pins = '''PINS = {
    "plan-step57-boundary.md": "b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step56/observation-step56.md": "16bdea24dd1eb65132417637957b528ed88bb0de31b7b3adbf03fa291a649e2a",
    "step52/observation-step52.md": "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044",
    "step52/compiler/kolt_outcome_native.py": "ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d",
    "step52/fixture/SyncProbe.cs": "013d68e838e89a0450a8feac8a7fa1ee39f8f85ca45370a6c4e56e65d546d8eb",
    "step52/host/Program.cs": "c5999c43ad6a8927a74bad91f7aba4b954d08673890e06ec3237546f18307064",
    "step52/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
    "step52/samples/outcomesync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
}
'''
run, n = re.subn(r"PINS = \{.*?\n\}\n", new_pins, run, count=1, flags=re.S)
assert n == 1, n
# sample identity block (after globals; predecessor step52 paths intentional here)
new_sample_block = '''step57_sample = SAMPLES + "/otherfaultsync.kolt"
with open(os.path.join(LOGS, "step57-sample-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step57 sample identity recorded_utc={now()}\\n")
    fh.write(f"samples/otherfaultsync.kolt sha256={sha(step57_sample)}\\n")
    fh.write(f"step52/samples/outcomesync.kolt sha256={PINS['step52/samples/outcomesync.kolt']}\\n")
    fh.write(f"step57 sample byte-identical to step52 outcomesync sample: {open(step57_sample,'rb').read() == open(RV1 + '/step52/samples/outcomesync.kolt','rb').read()}\\n")
    fh.write("note: identity kernel 'return mid' (Steps 52 sample), adapter statement/regions/forwarding unchanged; Step 57 changes only the fixture exception type/seed and the generated adapter catch type/scope\\n")
    fh.write(f"contains_identity_return={'return mid' in open(step57_sample, encoding='utf-8').read()}\\n")
'''
run, n = re.subn(r"step57_sample = SAMPLES \+ \"/otherfaultsync\.kolt\"\nwith open\(os\.path\.join\(LOGS, \"step57-sample-identity\.log\"\).*?contains_identity_return.*?\n",
                 lambda m: new_sample_block, run, count=1, flags=re.S)
assert n == 1, n
# docstring (after globals; predecessor mentions intentional here)
new_doc = '''"""Step 57 runner: successor of the accepted Step 52 runner on the same
separate-channel outcome ABI (codes 0/1/2, payload via out-parameters).
Compile the eligible identity sample with the Step 57 successor compiler
(eligibility 105-S4 unchanged; generated adapter catches FormatException
only), build fixture/host/inspector, inspect executed metadata/IL, then
run one synchronous mixed call per fresh process:
  - registered seed 7: ordinary success (payload 22, outcome 0);
  - registered seed -2147483648: payload -2147483647 as successful data
    at both boundaries with outcome 0 (success path preserved);
  - registered seed 29 TARGET: fixture body actually entered through
    reverse P/Invoke throws System.FormatException
    (controlled-other-fault-step57, outside the InvalidOperationException
    type checked in Steps 47/52); generated adapter catches it on the
    managed side and returns outcome 1 with dummy payload 0 BEFORE
    returning through the C ABI; native stages 12/13 propagate code 1
    (no success stages 11/2/3); generated caller throws exactly one
    MixedFaultException after native return; would-be 88 not delivered;
  - missing seed 7 control: outcome 2, distinct from outcome 1.
Pinned LLVM 14 absolute paths, recorded LD_LIBRARY_PATH.
Exit 0 iff all required outcomes match."""'''
run, n = re.subn(r'"""Step 57 runner:.*?"""', new_doc, run, count=1, flags=re.S)
assert n == 1, n
# env-tool-identity notes: refresh context7/codegraph wording for step57
run = rep(run, '"note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts (csharp, FTS-only, no usable production symbols); "',
          '"note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts (csharp, FTS-only, no usable production symbols); "', 1, "run-cg-note-same")
run = rep(run, "(outcome code returned in-band as separate channel); GCHandle.Alloc/Free rooting and GC.KeepAlive as in accepted Steps 40/47/49",
          "(separate outcome channel; Step 57 generated adapter catches FormatException before any return through the C ABI); GCHandle.Alloc/Free rooting and GC.KeepAlive as in accepted Steps 40/47/49/52", 1, "run-context7-note")
assert "OtherFaultGenerated" in run and "libotherfault" in run and "kolt_otherfault_native.py" in run
assert 'run([HOST_EXE, "registered", "13"]' not in run
assert "OutcomeGenerated" not in run and "liboutcome" not in run
wr(S57 + "/run_step57.py", run)
py_compile.compile(S57 + "/run_step57.py", doraise=True)
py_compile.compile(S57 + "/compiler/kolt_otherfault_native.py", doraise=True)

# ---- compat collector ----
compat = rd(S52 + "/collect_compat52.py")
compat = compat.replace("step52", "step57").replace("Step 52", "Step 57").replace("Step52", "Step57")
wr(S57 + "/collect_compat57.py", compat)
py_compile.compile(S57 + "/collect_compat57.py", doraise=True)
print("transform57 OK: sources+runner+compat written from step52 predecessors")
